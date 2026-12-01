if (!requireLogin()) {
  /* redirected to login */
} else {
  const PAGES = [
    { id: "home", name: "Home", url: "index.html" },
    { id: "shelf", name: "Shelf", url: "projects.html" },
    { id: "auto-tag", name: "Auto tag", url: "auto-tag.html" },
    { id: "login", name: "Login", url: "login.html" }
  ];
  const GATES = [
    { id: "auto-tag-py", name: "Auto tag file", url: "downloads/auto_tag1029.py" },
    { id: "shelf-py", name: "Shelf file", url: "downloads/ShelfCounter10.28.py" }
  ];
  const GROUPS = ["Site", "Projects", "GitHub", "Personal"];
  const LINK_KEY = "jp-desk-links-v1";
  const PLACE_KEY = "jp-desk-place";
  const DEFAULT_LINKS = [
    { id: "home", label: "Home", href: "index.html", group: "Site" },
    { id: "login", label: "Login", href: "login.html", group: "Site" },
    { id: "shelf", label: "Shelf", href: "projects.html", group: "Projects" },
    { id: "auto-tag", label: "Auto tag", href: "auto-tag.html", group: "Projects" },
    { id: "store-visits", label: "Store visits", href: "store-visitation.html", group: "Projects" },
    { id: "raspberry-pi", label: "Raspberry Pi", href: "raspberry-pi.html", group: "Projects" },
    { id: "home-automation", label: "Home automation", href: "home-automation.html", group: "Projects" },
    { id: "future-projects", label: "Future projects", href: "future-projects.html", group: "Projects" },
    { id: "website", label: "Website repo", href: "https://github.com/Peccarelli/website", group: "GitHub" },
    { id: "tools", label: "Tools repo", href: "https://github.com/Peccarelli/retail-tools", group: "GitHub" }
  ];

  const summary = document.getElementById("summary");
  const summaryDetail = document.getElementById("summary-detail");
  let links = loadLinks();
  let place = localStorage.getItem(PLACE_KEY) || "Jacksonville";
  document.getElementById("place").value = place;

  function loadLinks() {
    try {
      const parsed = JSON.parse(localStorage.getItem(LINK_KEY) || "");
      if (Array.isArray(parsed) && parsed.length) return parsed;
    } catch (e) {}
    return DEFAULT_LINKS.map(function (item) { return Object.assign({}, item); });
  }

  function saveLinks() {
    localStorage.setItem(LINK_KEY, JSON.stringify(links));
  }

  function tone(ok, detail) {
    if (ok && detail === "Protected") return "warn";
    if (ok) return "ok";
    if (detail && detail.indexOf("Open") === 0) return "warn";
    return "bad";
  }

  function speedWord(ms) {
    if (ms < 250) return "Quick";
    if (ms < 700) return "Steady";
    return "Slow";
  }

  function row(result) {
    return '<div class="row"><div><div class="name">' + result.name +
      '</div><div class="tiny ' + tone(result.ok, result.detail) + '">' + result.detail +
      (result.status ? " \u00b7 " + result.status : "") +
      '</div></div><div class="tiny muted">' + result.ms + " ms</div></div>";
  }

  async function probe(target, kind) {
    const started = performance.now();
    try {
      const response = await fetch(target.url, { cache: "no-store", redirect: "manual", signal: AbortSignal.timeout(8000) });
      const ms = Math.round(performance.now() - started);
      if (kind === "gate") {
        if (response.type === "opaqueredirect" || (response.status >= 300 && response.status < 400)) {
          return { name: target.name, ok: true, detail: "Protected", status: response.status || 302, ms: ms };
        }
        if (response.status >= 200 && response.status < 300) {
          return { name: target.name, ok: false, detail: "Open, not gated", status: response.status, ms: ms };
        }
      } else if (response.ok || response.type === "opaqueredirect") {
        return { name: target.name, ok: true, detail: "Up", status: response.status || 200, ms: ms };
      }
      return { name: target.name, ok: false, detail: response.status ? "HTTP " + response.status : "Unreachable", status: response.status, ms: ms };
    } catch (e) {
      return { name: target.name, ok: false, detail: "Unreachable", status: 0, ms: Math.round(performance.now() - started) };
    }
  }

  function weatherLabel(code) {
    if (code === 0) return "Clear";
    if (code <= 3) return "Cloudy";
    if (code <= 48) return "Fog";
    if (code <= 67) return "Rain";
    if (code <= 77) return "Snow";
    if (code <= 82) return "Showers";
    if (code >= 95) return "Thunderstorm";
    return "Weather";
  }

  async function loadWeather(city) {
    const label = document.getElementById("wlabel");
    const temp = document.getElementById("wtemp");
    try {
      const geoRes = await fetch("https://geocoding-api.open-meteo.com/v1/search?name=" + encodeURIComponent(city) + "&count=1&language=en&format=json");
      const geo = await geoRes.json();
      const hit = geo.results && geo.results[0];
      if (!hit) { temp.textContent = "\u2014"; label.textContent = "Place not found"; return; }
      const wxRes = await fetch("https://api.open-meteo.com/v1/forecast?latitude=" + hit.latitude + "&longitude=" + hit.longitude + "&current=temperature_2m,weather_code,wind_speed_10m&temperature_unit=fahrenheit&wind_speed_unit=mph");
      const wx = await wxRes.json();
      const current = wx.current || {};
      temp.textContent = Math.round(current.temperature_2m) + "\u00b0F";
      label.textContent = weatherLabel(current.weather_code) + (current.wind_speed_10m != null ? " \u00b7 wind " + Math.round(current.wind_speed_10m) + " mph" : "");
    } catch (e) {
      temp.textContent = "\u2014";
      label.textContent = "Weather unavailable";
    }
  }

  async function loadHardware() {
    const note = document.getElementById("hw-note");
    const extra = document.getElementById("extra");
    try {
      const response = await fetch("pi-status.json", { cache: "no-store", signal: AbortSignal.timeout(8000) });
      if (!response.ok) throw new Error("missing");
      const data = await response.json();
      if (typeof data.temp_c === "number") {
        document.getElementById("tempf").textContent = Math.round(data.temp_c * 9 / 5 + 32) + "\u00b0F";
        document.getElementById("tempc").textContent = (Math.round(data.temp_c * 10) / 10) + "\u00b0C";
        note.textContent = "Reported by the Pi.";
      } else {
        note.textContent = "Pi file is there, but it has no temperature yet.";
      }
      const bits = [];
      if (typeof data.uptime_sec === "number") bits.push("Up " + (Math.round(data.uptime_sec / 360) / 10) + " h");
      if (typeof data.load1 === "number") bits.push("Load " + data.load1);
      extra.textContent = bits.join(" \u00b7 ");
    } catch (e) {
      document.getElementById("tempf").textContent = "\u2014";
      document.getElementById("tempc").textContent = "Not reporting";
      extra.textContent = "";
      note.textContent = "Online through the site. Temperature shows up after the Pi writes pi-status.json.";
    }
  }

  function esc(value) {
    return String(value).replace(/[&<>"']/g, function (ch) {
      return "&#" + ch.charCodeAt(0) + ";";
    });
  }

  function renderLinks() {
    const root = document.getElementById("links");
    root.innerHTML = GROUPS.map(function (group) {
      const items = links.filter(function (item) { return item.group === group; });
      if (!items.length) return "";
      return '<div class="group muted">' + esc(group) + "</div>" + items.map(function (item) {
        return '<div class="link"><a href="' + esc(item.href) + '" target="_blank" rel="noreferrer"><span>' +
          esc(item.label) + '</span><span class="tiny muted">' + esc(item.href) +
          '</span></a><button class="icon-btn" type="button" data-id="' + esc(item.id) + '" aria-label="Remove ' +
          esc(item.label) + '">\u00d7</button></div>';
      }).join("");
    }).join("");
    root.querySelectorAll("button").forEach(function (button) {
      button.addEventListener("click", function () {
        links = links.filter(function (item) { return item.id !== button.getAttribute("data-id"); });
        saveLinks();
        renderLinks();
      });
    });
  }

  async function refresh() {
    const button = document.getElementById("refresh");
    button.disabled = true;
    summary.textContent = "Checking the homeserver";
    summary.className = "muted";
    const pageResults = await Promise.all(PAGES.map(function (item) { return probe(item, "page"); }));
    const gateResults = await Promise.all(GATES.map(function (item) { return probe(item, "gate"); }));
    const home = pageResults[0];
    document.getElementById("pages").innerHTML = pageResults.map(row).join("");
    document.getElementById("gates").innerHTML = gateResults.map(row).join("");
    const connected = home && home.ok;
    const conn = document.getElementById("conn");
    conn.textContent = connected ? "Connected" : "No connection";
    conn.className = connected ? "ok" : "bad";
    document.getElementById("latency").textContent = (home ? home.ms : "\u2014") + " ms";
    document.getElementById("speed").textContent = home ? speedWord(home.ms) : "\u2014";
    const all = pageResults.concat(gateResults);
    const okCount = all.filter(function (item) { return item.ok; }).length;
    const pageDown = pageResults.some(function (item) { return !item.ok; });
    const gateIssue = gateResults.some(function (item) { return !item.ok; });
    summaryDetail.textContent = okCount + " of " + all.length + " checks ok \u00b7 " + new Date().toLocaleString(undefined, { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
    if (pageDown) { summary.textContent = "Something is down"; summary.className = "bad"; }
    else if (gateIssue) { summary.textContent = "A download is not gated"; summary.className = "warn"; }
    else { summary.textContent = "Everything looks healthy"; summary.className = "ok"; }
    await Promise.all([loadHardware(), loadWeather(place)]);
    button.disabled = false;
  }

  document.getElementById("refresh").addEventListener("click", refresh);
  document.getElementById("reset").addEventListener("click", function () {
    links = DEFAULT_LINKS.map(function (item) { return Object.assign({}, item); });
    saveLinks();
    renderLinks();
  });
  document.getElementById("place-form").addEventListener("submit", function (event) {
    event.preventDefault();
    place = document.getElementById("place").value.trim() || "Jacksonville";
    document.getElementById("place").value = place;
    localStorage.setItem(PLACE_KEY, place);
    loadWeather(place);
  });
  document.getElementById("add-form").addEventListener("submit", function (event) {
    event.preventDefault();
    const label = document.getElementById("label").value.trim();
    const href = document.getElementById("href").value.trim();
    const error = document.getElementById("form-error");
    let url;
    try { url = new URL(href, window.location.href); }
    catch (e) { error.textContent = "Use a full link."; return; }
    if (url.protocol !== "http:" && url.protocol !== "https:") { error.textContent = "Use an http or https link."; return; }
    links.push({ id: String(Date.now()), label: label, href: url.href, group: document.getElementById("group").value });
    saveLinks();
    renderLinks();
    event.target.reset();
    document.getElementById("group").value = "Personal";
    error.textContent = "";
  });

  renderLinks();
  refresh();
}
