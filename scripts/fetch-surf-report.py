#!/usr/bin/env python3
"""Fetch the Surf Station surf report overview and write surf-report.json.

Run on the Raspberry Pi from the website folder, or on a timer:
  python3 scripts/fetch-surf-report.py

Options:
  --dump          print the page text it sees (use this to adjust MARKER/STOP_MARKERS)
  --file PATH     read a saved HTML file instead of fetching (for testing)

The site serves surf-report.json next to webcams.html. If the fetch or the
parsing fails, the previous surf-report.json is left alone so the page keeps
showing the last good report.

Only a short excerpt is kept, and the page always links back to the source.
"""

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "surf-report.json"

SOURCE_URL = "https://www.surf-station.com/"
USER_AGENT = "HomeServerSurfReport/1.0 (personal site; one request every few hours)"

# The report text sits under this heading and ends at the next of these.
MARKER = "report overview"
STOP_MARKERS = (
    "surf report comments",
    "surf reporters",
    "long range forecast",
    "left up from yesterday",
)

MAX_CHARS = 500

# The report is a set of "Label: value" fields. Shown in this order.
LABELS = (
    "Report Title",
    "Reporter",
    "Report Of The Day",
    "Change From Yesterday",
    "Change From Last Report",
    "Current Wave Size",
    "Surface Conditions",
    "Surf Station Surf Factor",
)
LABEL_RE = re.compile(r"(" + "|".join(re.escape(label) for label in LABELS) + r")\s*:", re.I)
CANONICAL = {label.lower(): label for label in LABELS}
HIDE_LABELS = {"Report Title"}
TITLE_RE = re.compile(
    r"^(mon|tues?|wed(nes)?|thu(rs)?|fri|sat(ur)?|sun)(day)?\b.*\d{1,2}/\d{1,2}",
    re.I,
)


class TextLines(HTMLParser):
    """Collect visible text, one entry per block of text."""

    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__()
        self.lines = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._skip:
            return
        text = re.sub(r"\s+", " ", data).strip()
        if text:
            self.lines.append(text)


def page_lines(html):
    parser = TextLines()
    parser.feed(html)
    return parser.lines


def fetch_html():
    robots = urllib.robotparser.RobotFileParser(SOURCE_URL.rstrip("/") + "/robots.txt")
    try:
        robots.read()
        if not robots.can_fetch(USER_AGENT, SOURCE_URL):
            sys.exit("robots.txt does not allow fetching this page; not fetching.")
    except (urllib.error.URLError, OSError):
        pass  # no robots.txt reachable; carry on with a single polite request

    request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=20) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def trim(text):
    if len(text) <= MAX_CHARS:
        return text
    cut = text[:MAX_CHARS]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    if end > MAX_CHARS * 0.5:
        return cut[: end + 1]
    return cut.rsplit(" ", 1)[0] + "…"


def parse_fields(text):
    """Split "Label: value Label: value" text into [(label, value), ...]."""
    text = re.split(r"what'?s this\?", text, flags=re.I)[0].strip()
    parts = LABEL_RE.split(text)
    fields = []
    for label, value in zip(parts[1::2], parts[2::2]):
        label = CANONICAL.get(label.lower(), label)
        value = value.strip(" \u00a0*")
        if value and label not in HIDE_LABELS:
            fields.append([label, value])
    return fields


def extract(lines):
    """Return (title, summary, fields) from the lines after the Report Overview heading."""
    start = None
    for i, line in enumerate(lines):
        if line.lower().strip(": ") == MARKER:
            start = i + 1
            break
    if start is None:
        return None

    title = None
    body = []
    for line in lines[start:]:
        low = line.lower()
        if any(low.startswith(stop) for stop in STOP_MARKERS):
            break
        if title is None and TITLE_RE.match(line) and len(line) < 60:
            title = line
            continue
        body.append(line)
        if sum(len(part) for part in body) > 3000:
            break

    text = " ".join(body).strip()
    fields = parse_fields(text)
    if fields:
        summary = trim("; ".join(f"{label}: {value}" for label, value in fields))
    else:
        summary = trim(re.split(r"what'?s this\?", text, flags=re.I)[0].strip())
    if not summary:
        return None
    return title, summary, fields


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--dump", action="store_true")
    args.add_argument("--file")
    opts = args.parse_args()

    try:
        html = Path(opts.file).read_text(encoding="utf-8", errors="replace") if opts.file else fetch_html()
    except (urllib.error.URLError, OSError) as error:
        sys.exit(f"Could not fetch the surf report ({error}); keeping the previous file.")

    lines = page_lines(html)
    if opts.dump:
        print("\n".join(lines))
        return

    found = extract(lines)
    if not found:
        sys.exit(
            "Could not find the Report Overview text. The page may load its report with "
            "JavaScript or have changed. Run with --dump to see what the script sees. "
            "Keeping the previous file."
        )

    title, summary, fields = found
    payload = {
        "title": title,
        "summary": summary,
        "fields": fields,
        "source_name": "Surf Station",
        "source_url": SOURCE_URL,
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False) + "\n", encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
