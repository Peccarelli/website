import argparse
import json
import os
import re
import subprocess
import sys
import time
import tkinter as tk
import urllib.error
import urllib.request

from enum import Enum
from tkinter import filedialog
from urllib.parse import urlparse

import pdfplumber

from selenium import webdriver
from selenium.common.exceptions import (
    NoAlertPresentException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait


# =========================================================
# SETTINGS
# =========================================================

STORE_URL = (
    "https://signshop.publix.com/"
    "AccessViaWeb/Web_dSignShop/StoreList.asp"
)

BATCH_URL = (
    "https://signshop.publix.com/"
    "AccessViaWeb/Web_dSignShop/"
    "BCreate.asp?Tab=Batches&View=Batches"
)

EXPECTED_HOST = "signshop.publix.com"

EDGE_DEBUG_PORT = 9222
EDGE_DEBUG_ADDRESS = f"127.0.0.1:{EDGE_DEBUG_PORT}"

EDGE_USER_DATA_DIR = os.path.join(
    os.environ.get(
        "LOCALAPPDATA",
        os.path.expanduser("~"),
    ),
    "PublixAutoTagCreatorEdgeProfile",
)

MIN_ITEM_CODE_DIGITS = 5
MAX_ITEM_CODE_DIGITS = 7

PAGE_LOAD_TIMEOUT_SECONDS = 30
ELEMENT_TIMEOUT_SECONDS = 30
ITEM_RESULT_TIMEOUT_SECONDS = 5
PROMPT_TIMEOUT_SECONDS = 3
BETWEEN_ITEM_DELAY_SECONDS = 0.05
SUCCESS_CONFIRMATION_DELAY_SECONDS = 0.5

# This website does not display a success message.
# A code is considered successful when no failure prompt
# appears during the confirmation window.
FAILURE_ONLY_MODE = True


# =========================================================
# WEBSITE SELECTORS
# =========================================================

# Not required when FAILURE_ONLY_MODE is True.
ITEM_SUCCESS_SELECTORS = []

# Add confirmed failure selectors here if the website uses
# a visible failure element besides the dialog or alert.
ITEM_FAILURE_SELECTORS = []

NO_BUTTON_SELECTORS = [
    "#myDialogId_content input.cancel_button",
    "#myDialogId_content input[value='No']",
    "#myDialogId_content .cancel_button",
]

LOGIN_PAGE_INDICATORS = [
    "input[type='password']",
    "input[name*='user' i]",
    "input[name*='login' i]",
]

ITEM_CODE_HEADERS = {
    "itemcode",
    "itemnumber",
    "itemno",
    "itemnum",
    "sku",
    "productcode",
}


class ItemResult(Enum):
    SUCCESS = "success"
    NOT_FOUND = "not_found"
    REJECTED = "rejected"
    TIMEOUT = "timeout"


BATCH_READY = "ready"
BATCH_NOT_SUBMITTED = "not_submitted"
BATCH_UNKNOWN = "unknown"


# =========================================================
# DISPLAY
# =========================================================

def print_header():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

    # ANSI true-color values.
    teal = "\033[38;2;0;150;150m"
    gold = "\033[38;2;212;175;55m"
    reset = "\033[0m"

    # Enable ANSI processing in many Windows terminals.
    if os.name == "nt":
        os.system("")

    logo = r"""
                                 ████████████████████████████
                      ██████████░░░░██░░░░░░░░██░░░░░░██████
        ████████████████░░░░░░░░██░░░░░░████░░░░██░░░░░░░░██░░░░████
        ██  ██████░░░░░░██░░░░░░██░░░░░░░░░░░░░░░░░░████░░░░░░░░░░██████
        ██      ████░░░░░░░░░░░░░░░░██░░░░██░░░░██  ██░░░░██░░██░░██░░████
        ████      ██████████████░░░░██░░░░██░░    ████░░░░░░░░░░░░░░░░░░██
          ████          ░░░░████░░░░░░░░░░░░░░░██████████░░░░░░██░░░░░░████
            ████      ░░░░██░░░░██░░░░██░░░░░░    ░░░░██████████░░░░░░░░████
              ████░░░░░░░░░░░░░░████░░░░░░████░░░░░░░░██░░░░░░░░██░░░░░░░░████
              ████░░░░██░░░░░░░░░░░░░░░░░░░░██████████░░░░░░░░░░░░░░░░░░░░░░████
              ██████░░████░░██░░                  ░░████████░░░░████████░░░░████
                ████░░██░░░░████            ████        ░░░░██░░    ██░░████  ████
                ████░░░░          ██      ████████████      ░░░░    ██░░██    ████
                ████░░░░██████  ██████  ████░░░░██████                ██    ████
                  ████░░████            ██████░░████████        ██    ██  ████
                    ████      ██████    ██████░░░░██░░██████    ██████  ████
                      ██████      ████    ████░░░░██░░████████████  ██████
                          ██████          ████░░░░██░░████████      ██
                              ██████      ████░░░░██░░██████
                                  ████      ████░░░░░░░░  ██  ██
                                    ████    ████░░░░░░░░  ██████
                                      ████    ████░░░░        ██
                                        ██      ██████████████████
                                        ████                  ██
                                          ████              ████
                                            ██████      ██████
                                                ██████████
"""

    # Normalize line widths so the artwork perimeter stays aligned.
    logo_lines = [
        line.rstrip()
        for line in logo.splitlines()
    ]

    logo_width = max(
        len(line)
        for line in logo_lines
    )

    logo = "\n".join(
        line.ljust(logo_width)
        for line in logo_lines
    )

    # Teal outline/trim.
    logo = logo.replace(
        "█",
        f"{teal}█{reset}",
    )

    # Gold interior.
    logo = logo.replace(
        "░",
        f"{gold}░{reset}",
    )

    print(logo)

    title_lines = [
        "Jacksonville Division Merchandiser",
        "Auto Tag Creator",
        "Created by Joseph Peccarelli",
    ]

    title_width = 78

    print()
    print("╔" + "═" * title_width + "╗")

    for line in title_lines:
        print(
            "║"
            + line.center(title_width)
            + "║"
        )

    print("╚" + "═" * title_width + "╝")
    print()


# =========================================================
# PDF EXTRACTION
# =========================================================

def normalize_text(value):
    if value is None:
        return ""

    text = str(value)
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)

    return text.strip().lower()


def is_valid_item_code(value):
    if value is None:
        return False

    value = str(value).strip()

    pattern = (
        rf"\d{{{MIN_ITEM_CODE_DIGITS},"
        rf"{MAX_ITEM_CODE_DIGITS}}}"
    )

    return re.fullmatch(pattern, value) is not None


def clean_item_code_value(value):
    """
    Accept only a cell containing exactly one item code.

    Rejects visual-planogram cells such as:

        329491 3
        29490 3
        329491 3 PIRUCREAM
    """

    if value is None:
        return None

    text = str(value).strip()
    text = re.sub(r"\s+", " ", text)

    pattern = (
        rf"\d{{{MIN_ITEM_CODE_DIGITS},"
        rf"{MAX_ITEM_CODE_DIGITS}}}"
    )

    if re.fullmatch(pattern, text):
        return text

    return None


def select_pdf_file():
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    try:
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[
                ("PDF files", "*.pdf"),
                ("All files", "*.*"),
            ],
        )
    finally:
        root.destroy()

    return file_path


def find_item_code_column(table):
    if not table:
        return None, None

    for row_index, row in enumerate(table):
        if not row:
            continue

        cells = [
            normalize_text(cell)
            for cell in row
        ]

        for column_index, cell in enumerate(cells):
            compact_cell = re.sub(
                r"[^a-z0-9]",
                "",
                cell,
            )

            if compact_cell in ITEM_CODE_HEADERS:
                return row_index, column_index

        for column_index in range(len(cells) - 1):
            first = re.sub(
                r"[^a-z0-9]",
                "",
                cells[column_index],
            )

            second = re.sub(
                r"[^a-z0-9]",
                "",
                cells[column_index + 1],
            )

            if first + second in ITEM_CODE_HEADERS:
                return row_index, column_index

    return None, None


def get_table_quality(table):
    if not table:
        return 0

    count = 0

    for row in table:
        if not row:
            continue

        for cell in row:
            if cell is not None and str(cell).strip():
                count += 1

    return count


def get_ordered_tables_from_page(page):
    settings_list = [
        {},
        {
            "vertical_strategy": "lines",
            "horizontal_strategy": "lines",
        },
        {
            "vertical_strategy": "text",
            "horizontal_strategy": "text",
        },
        {
            "vertical_strategy": "text",
            "horizontal_strategy": "lines",
        },
        {
            "vertical_strategy": "lines",
            "horizontal_strategy": "text",
        },
    ]

    tables_by_position = {}

    for settings in settings_list:
        try:
            found_tables = page.find_tables(
                table_settings=settings,
            )
        except Exception:
            found_tables = []

        for table_object in found_tables:
            try:
                table = table_object.extract()
                bbox = table_object.bbox

                if not table:
                    continue

                if not bbox or len(bbox) != 4:
                    continue

                position_key = tuple(
                    round(float(value), 1)
                    for value in bbox
                )

                quality = get_table_quality(table)
                previous = tables_by_position.get(
                    position_key
                )

                if (
                    previous is None
                    or quality > previous["quality"]
                ):
                    tables_by_position[position_key] = {
                        "bbox": bbox,
                        "table": table,
                        "quality": quality,
                    }

            except Exception:
                continue

    ordered = list(
        tables_by_position.values()
    )

    ordered.sort(
        key=lambda item: (
            round(float(item["bbox"][1]), 1),
            round(float(item["bbox"][0]), 1),
        )
    )

    return [
        (
            item["bbox"],
            item["table"],
        )
        for item in ordered
    ]


def get_table_column_count(table):
    if not table:
        return 0

    lengths = [
        len(row)
        for row in table
        if row
    ]

    return max(lengths) if lengths else 0


def add_item_code(
    item_codes,
    codes_seen,
    page_number,
    value,
):
    code = clean_item_code_value(value)

    if code is None:
        return False

    if code in codes_seen:
        return False

    codes_seen.add(code)

    item_codes.append(
        {
            "page": page_number,
            "item_code": code,
        }
    )

    return True


def find_best_continuation_column(
    table,
    reference_column_index,
    reference_column_count,
):
    if not table:
        return None, []

    maximum_columns = get_table_column_count(table)

    if maximum_columns == 0:
        return None, []

    reference_position = (
        (reference_column_index + 0.5)
        / max(reference_column_count, 1)
    )

    candidates = []

    for column_index in range(maximum_columns):
        codes = []

        for row in table:
            if not row:
                continue

            if column_index >= len(row):
                continue

            code = clean_item_code_value(
                row[column_index],
            )

            if code is not None:
                codes.append(code)

        if not codes:
            continue

        candidate_position = (
            (column_index + 0.5)
            / maximum_columns
        )

        position_distance = abs(
            candidate_position - reference_position
        )

        candidates.append(
            {
                "column": column_index,
                "codes": codes,
                "count": len(codes),
                "position_distance": position_distance,
            }
        )

    if not candidates:
        return None, []

    candidates.sort(
        key=lambda item: (
            item["position_distance"],
            -item["count"],
        )
    )

    best = candidates[0]

    if best["position_distance"] > 0.35:
        return None, []

    return best["column"], best["codes"]


def debug_print_tables(page_number, tables):
    print()
    print(
        f"DEBUG - Page {page_number}: "
        f"{len(tables)} tables found"
    )

    for table_index, (bbox, table) in enumerate(
        tables,
        start=1,
    ):
        print(
            f"  Table {table_index}: "
            f"bbox={bbox}, "
            f"rows={len(table)}, "
            f"columns={get_table_column_count(table)}"
        )

        for row_index, row in enumerate(table):
            print(
                f"    Row {row_index}: {row}"
            )


def extract_item_codes(pdf_path, debug=False):
    item_codes = []
    codes_seen = set()

    first_data_page = None
    reference_column_index = None
    reference_column_count = None

    pages_without_usable_data = []
    header_tables_used = 0
    continuation_tables_used = 0

    print()
    print(
        f"Starting a fresh extraction for: {pdf_path}"
    )

    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        page_tables = []

        # -----------------------------------------------------
        # PASS 1: Find the authoritative Item Code header.
        # -----------------------------------------------------

        for page_number, page in enumerate(
            pdf.pages,
            start=1,
        ):
            print(
                f"Reading page {page_number} "
                f"of {total_pages}...",
                flush=True,
            )

            tables = get_ordered_tables_from_page(page)

            page_tables.append(
                (
                    page_number,
                    tables,
                )
            )

            if debug:
                debug_print_tables(
                    page_number,
                    tables,
                )

            if reference_column_index is None:
                for _, table in tables:
                    if not table:
                        continue

                    header_row, item_column = (
                        find_item_code_column(table)
                    )

                    if item_column is None:
                        continue

                    reference_column_index = item_column
                    reference_column_count = (
                        get_table_column_count(table)
                    )
                    first_data_page = page_number
                    break

        if reference_column_index is None:
            print()
            print(
                "No recognized Item Code header was found."
            )
            print()
            print("Recognized headers are:")
            print(
                ", ".join(sorted(ITEM_CODE_HEADERS))
            )
            return [], None

        print()
        print(
            "Reference Item Code column found on "
            f"page {first_data_page}."
        )
        print(
            f"Reference column index: "
            f"{reference_column_index}"
        )
        print(
            f"Reference column count: "
            f"{reference_column_count}"
        )

        # -----------------------------------------------------
        # PASS 2: Process authoritative pages only.
        # -----------------------------------------------------

        for page_number, tables in page_tables:
            page_found_data = False

            # Page 1 in this PDF is a visual planogram page.
            if page_number < first_data_page:
                print(
                    f"Skipping page {page_number}: "
                    "before the first Item Code header."
                )
                continue

            processed_table_indexes = set()

            # Process explicit Item Code tables.
            for table_index, (_, table) in enumerate(tables):
                if not table:
                    continue

                header_row, item_column = (
                    find_item_code_column(table)
                )

                if item_column is None:
                    continue

                processed_table_indexes.add(table_index)
                header_tables_used += 1

                codes_added = 0

                for row in table[header_row + 1:]:
                    if not row:
                        continue

                    if item_column >= len(row):
                        continue

                    added = add_item_code(
                        item_codes,
                        codes_seen,
                        page_number,
                        row[item_column],
                    )

                    if added:
                        codes_added += 1

                if codes_added > 0:
                    page_found_data = True

            # Process continuation tables only if the page
            # did not already provide authoritative data.
            if not page_found_data:
                for table_index, (_, table) in enumerate(tables):
                    if not table:
                        continue

                    if table_index in processed_table_indexes:
                        continue

                    continuation_column, candidate_codes = (
                        find_best_continuation_column(
                            table=table,
                            reference_column_index=(
                                reference_column_index
                            ),
                            reference_column_count=(
                                reference_column_count
                            ),
                        )
                    )

                    if continuation_column is None:
                        continue

                    if not candidate_codes:
                        continue

                    codes_added = 0

                    for row in table:
                        if not row:
                            continue

                        if continuation_column >= len(row):
                            continue

                        added = add_item_code(
                            item_codes,
                            codes_seen,
                            page_number,
                            row[continuation_column],
                        )

                        if added:
                            codes_added += 1

                    if codes_added > 0:
                        page_found_data = True
                        continuation_tables_used += 1

            if not page_found_data:
                pages_without_usable_data.append(
                    page_number
                )

    print()
    print(
        f"Header tables used: {header_tables_used}"
    )
    print(
        "Continuation tables used: "
        f"{continuation_tables_used}"
    )
    print(
        "Total item codes found: "
        f"{len(item_codes)}"
    )

    if pages_without_usable_data:
        print()
        print(
            "No usable Item Code table data was found on "
            f"pages: {pages_without_usable_data}"
        )

    return item_codes, first_data_page


def save_item_codes(item_codes, output_path):
    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as output_file:
        for item in item_codes:
            output_file.write(
                f"{item['item_code']}\n"
            )


def confirm_item_codes(item_codes):
    print()
    print(
        f"Found {len(item_codes)} item codes."
    )

    answer = input(
        "Submit these codes to the batch? (Y/N): "
    ).strip().lower()

    return answer in ("y", "yes")


# =========================================================
# EDGE FUNCTIONS
# =========================================================

def get_edge_executable():
    possible_paths = [
        os.path.join(
            os.environ.get(
                "PROGRAMFILES(X86)",
                r"C:\Program Files (x86)",
            ),
            "Microsoft",
            "Edge",
            "Application",
            "msedge.exe",
        ),
        os.path.join(
            os.environ.get(
                "PROGRAMFILES",
                r"C:\Program Files",
            ),
            "Microsoft",
            "Edge",
            "Application",
            "msedge.exe",
        ),
        os.path.join(
            os.environ.get(
                "LOCALAPPDATA",
                "",
            ),
            "Microsoft",
            "Edge",
            "Application",
            "msedge.exe",
        ),
    ]

    for path in possible_paths:
        if os.path.isfile(path):
            return path

    return None


def get_edge_debug_info():
    url = (
        f"http://127.0.0.1:"
        f"{EDGE_DEBUG_PORT}/json/version"
    )

    try:
        with urllib.request.urlopen(
            url,
            timeout=1,
        ) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

        browser_name = str(
            data.get("Browser", "")
        )

        if "Edg/" not in browser_name:
            return None

        return data

    except (
        urllib.error.URLError,
        urllib.error.HTTPError,
        TimeoutError,
        ConnectionError,
        OSError,
        json.JSONDecodeError,
    ):
        return None


def edge_debug_port_is_ready():
    return get_edge_debug_info() is not None


def start_edge_in_debug_mode():
    edge_path = get_edge_executable()

    if edge_path is None:
        raise FileNotFoundError(
            "Microsoft Edge executable was not found."
        )

    os.makedirs(
        EDGE_USER_DATA_DIR,
        exist_ok=True,
    )

    command = [
        edge_path,
        f"--remote-debugging-port={EDGE_DEBUG_PORT}",
        f"--user-data-dir={EDGE_USER_DATA_DIR}",
        "--no-first-run",
        "--no-default-browser-check",
        "--new-window",
        "about:blank",
    ]

    creation_flags = 0

    if os.name == "nt":
        creation_flags = (
            subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.DETACHED_PROCESS
        )

    return subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creation_flags,
    )


def wait_for_edge_debug_port(timeout_seconds=30):
    print(
        "Waiting for Microsoft Edge..."
    )

    start_time = time.time()

    while (
        time.time() - start_time
        < timeout_seconds
    ):
        if edge_debug_port_is_ready():
            return True

        time.sleep(0.5)

    return False


def is_expected_host(url):
    try:
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower()

        return hostname == EXPECTED_HOST

    except Exception:
        return False


def page_appears_to_require_login(driver):
    try:
        current_url = (
            driver.current_url or ""
        ).lower()
    except WebDriverException:
        return True

    login_terms = (
        "login",
        "signin",
        "sign-in",
        "authenticate",
    )

    if any(
        term in current_url
        for term in login_terms
    ):
        return True

    for selector in LOGIN_PAGE_INDICATORS:
        try:
            elements = driver.find_elements(
                By.CSS_SELECTOR,
                selector,
            )

            for element in elements:
                try:
                    if element.is_displayed():
                        return True
                except (
                    StaleElementReferenceException,
                    WebDriverException,
                ):
                    continue

        except WebDriverException:
            continue

    return False


def validate_edge_context(
    driver,
    require_authenticated=False,
):
    try:
        current_url = driver.current_url or ""
    except WebDriverException as error:
        print(
            "Could not read the current Edge page:"
        )
        print(error)
        return False

    if not is_expected_host(current_url):
        print()
        print(
            "The connected Edge session is not on the "
            "expected website."
        )
        print(
            f"Current URL: {current_url}"
        )
        print(
            f"Expected host: {EXPECTED_HOST}"
        )
        return False

    if (
        require_authenticated
        and page_appears_to_require_login(driver)
    ):
        print()
        print(
            "The Edge session appears to require sign-in."
        )
        return False

    return True


def connect_to_edge():
    edge_process = None

    if not edge_debug_port_is_ready():
        try:
            edge_process = start_edge_in_debug_mode()
        except Exception as error:
            print(
                "Microsoft Edge could not be started:"
            )
            print(error)
            return None

        if not wait_for_edge_debug_port():
            print(
                "Microsoft Edge did not become ready."
            )

            if edge_process is not None:
                try:
                    edge_process.terminate()
                except Exception:
                    pass

            return None

    debug_info = get_edge_debug_info()

    if debug_info is None:
        print(
            "The debug port is not connected to Edge."
        )
        return None

    options = Options()

    options.add_experimental_option(
        "debuggerAddress",
        EDGE_DEBUG_ADDRESS,
    )

    try:
        driver = webdriver.Edge(
            options=options,
        )

        driver.set_page_load_timeout(
            PAGE_LOAD_TIMEOUT_SECONDS
        )

        print(
            "Connected to Microsoft Edge:"
            f" {debug_info.get('Browser', 'unknown version')}"
        )

        return driver

    except WebDriverException as error:
        print(
            "Could not connect to Microsoft Edge:"
        )
        print(error)
        return None


def open_url_in_current_tab(driver, url):
    driver.get(url)

    WebDriverWait(
        driver,
        PAGE_LOAD_TIMEOUT_SECONDS,
    ).until(
        lambda current_driver:
        current_driver.execute_script(
            "return document.readyState"
        ) == "complete"
    )


def save_current_page_html(driver, output_path):
    try:
        with open(
            output_path,
            "w",
            encoding="utf-8",
        ) as output_file:
            output_file.write(
                driver.page_source
            )

        print()
        print(
            f"Saved current page HTML to: {output_path}"
        )
        return True

    except Exception as error:
        print()
        print(
            "Could not save the current page HTML:"
        )
        print(error)
        return False


# =========================================================
# ELEMENT FUNCTIONS
# =========================================================

def find_visible_element_by_selectors(
    driver,
    selectors,
):
    for selector in selectors:
        try:
            elements = driver.find_elements(
                By.CSS_SELECTOR,
                selector,
            )
        except Exception:
            continue

        for element in elements:
            try:
                if (
                    element.is_displayed()
                    and element.is_enabled()
                ):
                    return element
            except (
                StaleElementReferenceException,
                WebDriverException,
            ):
                continue

    return None


def get_element_text(element):
    try:
        return element.text.strip()
    except Exception:
        return ""


def find_batch_name_field(driver):
    return find_visible_element_by_selectors(
        driver,
        [
            "input[name*='Batch' i]",
            "input[id*='Batch' i]",
            "input[placeholder*='Batch' i]",
            "input[title*='Batch' i]",
        ],
    )


def find_build_batch_button(driver):
    return find_visible_element_by_selectors(
        driver,
        [
            (
                "input[type='image']"
                "[name='Submit_MakeSignLabel']"
            ),
        ],
    )


def find_library_key_field(driver):
    return find_visible_element_by_selectors(
        driver,
        [
            "input#LibraryKey[name='LibraryKey']",
            "input#LibraryKey",
            "input[name='LibraryKey']",
        ],
    )


# =========================================================
# STORE AND BATCH FUNCTIONS
# =========================================================

def select_store_manually(driver):
    print()
    print(
        "Opening the store-selection page..."
    )

    try:
        open_url_in_current_tab(
            driver,
            STORE_URL,
        )
    except Exception as error:
        print(
            "Could not open the store-selection page:"
        )
        print(error)
        return False

    if not validate_edge_context(driver):
        return False

    print()
    print(
        "Select the correct store manually in Edge."
    )
    print(
        "Complete any required sign-in steps."
    )

    input(
        "Press Enter after the correct store "
        "has been selected..."
    )

    if not validate_edge_context(
        driver,
        require_authenticated=True,
    ):
        print()
        print(
            "The store-selection step could not "
            "be verified."
        )
        return False

    return True


def click_build_batch_button(driver, button):
    driver.execute_script(
        "arguments[0].scrollIntoView({"
        "block: 'center'"
        "});",
        button,
    )

    time.sleep(0.5)

    try:
        button.click()
    except Exception:
        driver.execute_script(
            "arguments[0].click();",
            button,
        )


def create_batch(driver):
    print()
    print(
        "Navigating to the Batches page..."
    )

    if not validate_edge_context(
        driver,
        require_authenticated=True,
    ):
        return BATCH_NOT_SUBMITTED

    try:
        open_url_in_current_tab(
            driver,
            BATCH_URL,
        )
    except Exception as error:
        print(
            "Could not open the Batches page:"
        )
        print(error)
        return BATCH_NOT_SUBMITTED

    if not validate_edge_context(
        driver,
        require_authenticated=True,
    ):
        return BATCH_NOT_SUBMITTED

    batch_submitted = False

    try:
        wait = WebDriverWait(
            driver,
            ELEMENT_TIMEOUT_SECONDS,
        )

        batch_name = input(
            "Enter the batch name: "
        ).strip()

        if not batch_name:
            print(
                "No batch name was entered."
            )
            return BATCH_NOT_SUBMITTED

        batch_field = wait.until(
            lambda current_driver:
            find_batch_name_field(current_driver)
        )

        batch_field.clear()
        batch_field.send_keys(batch_name)

        build_batch_button = wait.until(
            lambda current_driver:
            find_build_batch_button(current_driver)
        )

        print(
            "Submitting the batch..."
        )

        click_build_batch_button(
            driver,
            build_batch_button,
        )

        batch_submitted = True

        print(
            "Batch submitted."
        )
        print(
            "Waiting for the item-entry page..."
        )

        wait.until(
            lambda current_driver:
            find_library_key_field(current_driver)
            is not None
        )

        print(
            "Item-entry page is ready."
        )

        return BATCH_READY

    except TimeoutException:
        if batch_submitted:
            print(
                "The batch may have been created, but "
                "the item-entry page was not detected."
            )
            print(
                "Stopping to avoid creating a duplicate batch."
            )
            return BATCH_UNKNOWN

        print(
            "The batch was not submitted."
        )
        return BATCH_NOT_SUBMITTED

    except Exception as error:
        print(error)

        if batch_submitted:
            return BATCH_UNKNOWN

        return BATCH_NOT_SUBMITTED


# =========================================================
# ITEM RESULT FUNCTIONS
# =========================================================

def get_visible_failure_dialog(driver):
    for selector in NO_BUTTON_SELECTORS:
        try:
            elements = driver.find_elements(
                By.CSS_SELECTOR,
                selector,
            )
        except WebDriverException:
            continue

        for element in elements:
            try:
                if (
                    element.is_displayed()
                    and element.is_enabled()
                ):
                    return element
            except (
                StaleElementReferenceException,
                WebDriverException,
            ):
                continue

    return None


def dismiss_html_failure_dialog(driver):
    button = get_visible_failure_dialog(driver)

    if button is None:
        return False

    print(
        "Item Not Found dialog detected."
    )
    print(
        "Automatically selecting No."
    )

    try:
        try:
            button.click()
        except WebDriverException:
            driver.execute_script(
                "arguments[0].click();",
                button,
            )

        WebDriverWait(
            driver,
            ELEMENT_TIMEOUT_SECONDS,
            poll_frequency=0.1,
        ).until(
            lambda current_driver:
            get_visible_failure_dialog(
                current_driver
            ) is None
        )

        return True

    except Exception as error:
        print(
            "Could not dismiss the Item Not Found dialog:"
        )
        print(error)
        return False


def dismiss_javascript_failure_alert(driver):
    try:
        alert = driver.switch_to.alert
    except NoAlertPresentException:
        return False

    print(
        "JavaScript failure prompt detected."
    )

    try:
        if alert.text:
            print(
                f"Prompt text: {alert.text}"
            )

        print(
            "Automatically selecting No."
        )

        alert.dismiss()
        return True

    except WebDriverException as error:
        print(
            "Could not dismiss the JavaScript prompt:"
        )
        print(error)
        return False


def find_result_element(driver, selectors):
    return find_visible_element_by_selectors(
        driver,
        selectors,
    )


def wait_for_item_result(driver, item_code):
    wait = WebDriverWait(
        driver,
        ITEM_RESULT_TIMEOUT_SECONDS,
        poll_frequency=0.1,
    )

    result = {
        "value": None,
        "message": None,
    }

    start_time = time.monotonic()

    def check_result(current_driver):
        if dismiss_html_failure_dialog(
            current_driver
        ):
            result["value"] = ItemResult.NOT_FOUND
            result["message"] = (
                f"Item was not found: {item_code}"
            )
            return True

        if dismiss_javascript_failure_alert(
            current_driver
        ):
            result["value"] = ItemResult.NOT_FOUND
            result["message"] = (
                f"Item was not found: {item_code}"
            )
            return True

        failure = find_result_element(
            current_driver,
            ITEM_FAILURE_SELECTORS,
        )

        if failure is not None:
            result["value"] = ItemResult.REJECTED
            result["message"] = get_element_text(
                failure
            )
            return True

        if not FAILURE_ONLY_MODE:
            success = find_result_element(
                current_driver,
                ITEM_SUCCESS_SELECTORS,
            )

            if success is not None:
                result["value"] = ItemResult.SUCCESS
                return True

            return False

        elapsed = (
            time.monotonic() - start_time
        )

        if (
            elapsed
            >= SUCCESS_CONFIRMATION_DELAY_SECONDS
        ):
            result["value"] = ItemResult.SUCCESS
            result["message"] = (
                "No failure prompt appeared."
            )
            return True

        return False

    try:
        wait.until(check_result)

        return (
            result["value"],
            result["message"],
        )

    except TimeoutException:
        return (
            ItemResult.TIMEOUT,
            (
                "No failure or success result was "
                f"detected for {item_code}."
            ),
        )


def enter_item_codes_in_library(driver, item_codes):
    if not item_codes:
        print(
            "No item codes are available."
        )
        return False, [], False

    if (
        not FAILURE_ONLY_MODE
        and not ITEM_SUCCESS_SELECTORS
    ):
        print()
        print(
            "No success selector has been configured."
        )
        print(
            "Processing did not start."
        )
        return False, [], False

    print()

    if FAILURE_ONLY_MODE:
        print(
            "Failure-only mode enabled."
        )
        print(
            "An item is successful when no failure "
            "prompt appears."
        )

    wait = WebDriverWait(
        driver,
        ELEMENT_TIMEOUT_SECONDS,
    )

    rejected_codes = []
    total_codes = len(item_codes)

    print()
    print(
        f"Processing {total_codes} item codes..."
    )

    for index, item in enumerate(
        item_codes,
        start=1,
    ):
        item_code = str(
            item["item_code"]
        ).strip()

        try:
            field = wait.until(
                lambda current_driver:
                find_library_key_field(current_driver)
            )

            driver.execute_script(
                "arguments[0].scrollIntoView({"
                "block: 'center'"
                "});",
                field,
            )

            field.click()
            field.send_keys(
                Keys.CONTROL,
                "a",
            )
            field.send_keys(
                item_code,
                Keys.ENTER,
            )

            result, message = wait_for_item_result(
                driver,
                item_code,
            )

            if result == ItemResult.SUCCESS:
                print(
                    f"[{index}/{total_codes}] "
                    f"Processed item code: {item_code}"
                )

            elif result == ItemResult.NOT_FOUND:
                print(
                    f"[{index}/{total_codes}] "
                    f"Item not found; selected No: "
                    f"{item_code}"
                )
                rejected_codes.append(item_code)

            elif result == ItemResult.REJECTED:
                print(
                    f"[{index}/{total_codes}] "
                    f"Website rejected {item_code}: "
                    f"{message or 'unknown error'}"
                )
                rejected_codes.append(item_code)

            else:
                print(
                    f"[{index}/{total_codes}] "
                    f"Timed out waiting for a result: "
                    f"{item_code}"
                )
                print(message or "")
                rejected_codes.append(item_code)

                print()
                print(
                    "Stopping because the item result "
                    "could not be confirmed."
                )
                break

            time.sleep(
                BETWEEN_ITEM_DELAY_SECONDS
            )

        except TimeoutException:
            print(
                f"[{index}/{total_codes}] "
                f"Timed out locating the item field: "
                f"{item_code}"
            )
            rejected_codes.append(item_code)

        except Exception as error:
            print(
                f"[{index}/{total_codes}] "
                f"Failed: {item_code}"
            )
            print(error)
            rejected_codes.append(item_code)

    print()

    if rejected_codes:
        print(
            f"{len(rejected_codes)} item codes failed."
        )
    else:
        print(
            "All item codes were processed."
        )

    return (
        len(rejected_codes) == 0,
        rejected_codes,
        True,
    )


# =========================================================
# MAIN
# =========================================================

def main():
    print_header()

    parser = argparse.ArgumentParser(
        description=(
            "Extract item codes from PDF files, create "
            "batches, and process item codes using "
            "Microsoft Edge."
        )
    )

    parser.add_argument(
        "-o",
        "--output",
        help=(
            "Optional output file for extracted "
            "item codes."
        ),
    )

    parser.add_argument(
        "--debug-pdf",
        action="store_true",
        help=(
            "Print every detected table and row while "
            "processing the PDF."
        ),
    )

    parser.add_argument(
        "--save-item-html",
        action="store_true",
        help=(
            "Save the item-entry page HTML after the "
            "batch page is ready."
        ),
    )

    args = parser.parse_args()

    driver = None
    store_selected = False

    while True:
        print()
        print("=" * 60)
        print("SELECT PDF")
        print("=" * 60)
        print()

        pdf_path = select_pdf_file()

        if not pdf_path:
            print(
                "No PDF was selected."
            )
            return

        print()
        print(
            f"Selected PDF: {pdf_path}"
        )

        try:
            item_codes, first_data_page = (
                extract_item_codes(
                    pdf_path,
                    debug=args.debug_pdf,
                )
            )

        except Exception as error:
            print()
            print(
                "The PDF could not be processed:"
            )
            print(error)

            retry = input(
                "Select another PDF? (Y/N): "
            ).strip().lower()

            if retry in ("y", "yes"):
                continue

            return

        if not item_codes:
            print()
            print(
                "No valid item codes were found."
            )

            retry = input(
                "Select another PDF? (Y/N): "
            ).strip().lower()

            if retry in ("y", "yes"):
                continue

            return

        print()
        print("=" * 50)
        print("EXTRACTED ITEM CODES")
        print("=" * 50)
        print()

        if first_data_page is not None:
            print(
                "Reference Item Code column found on "
                f"page {first_data_page}"
            )
            print()

        for item in item_codes:
            print(
                f"Page {item['page']}: "
                f"{item['item_code']}"
            )

        print()
        print(
            f"Total item codes found: "
            f"{len(item_codes)}"
        )

        if not confirm_item_codes(item_codes):
            print(
                "Submission cancelled."
            )
            continue

        if args.output:
            try:
                save_item_codes(
                    item_codes,
                    args.output,
                )
                print(
                    f"Saved item codes to: {args.output}"
                )

            except Exception as error:
                print(
                    "Could not save item codes:"
                )
                print(error)

        if driver is None:
            driver = connect_to_edge()

            if driver is None:
                return

        else:
            print(
                "Reusing the existing Edge session."
            )

        if not store_selected:
            if not select_store_manually(driver):
                return

            store_selected = True

        else:
            print(
                "Reusing the previously selected store."
            )

            if not validate_edge_context(
                driver,
                require_authenticated=True,
            ):
                return

        batch_status = create_batch(driver)

        if batch_status == BATCH_UNKNOWN:
            print(
                "Batch status could not be confirmed."
            )
            print(
                "Stopping to avoid creating a duplicate batch."
            )
            return

        if batch_status != BATCH_READY:
            print(
                "The batch was not created."
            )

            retry = input(
                "Select another PDF? (Y/N): "
            ).strip().lower()

            if retry in ("y", "yes"):
                continue

            return

        if args.save_item_html:
            save_current_page_html(
                driver,
                "item_entry_page.html",
            )

        (
            processing_completed,
            rejected_codes,
            processing_started,
        ) = enter_item_codes_in_library(
            driver,
            item_codes,
        )

        print()
        print("=" * 60)

        if not processing_started:
            print(
                "PROCESSING NOT STARTED"
            )
            print()
            print(
                f"Unprocessed item codes: "
                f"{len(item_codes)}"
            )

        elif processing_completed:
            print(
                "PROCESSING COMPLETE"
            )

        else:
            print(
                "PROCESSING COMPLETED WITH FAILURES"
            )

            print(
                f"Rejected or failed codes: "
                f"{len(rejected_codes)}"
            )

            if rejected_codes:
                print()
                print(
                    "Rejected or failed item codes:"
                )

                for code in rejected_codes:
                    print(f"  {code}")

        print("=" * 60)
        print()

        another_pdf = input(
            "Would you like to select another PDF "
            "and build another batch? (Y/N): "
        ).strip().lower()

        if another_pdf not in ("y", "yes"):
            print(
                "Finished processing."
            )
            print(
                "The Edge session will remain open."
            )
            return


# =========================================================
# ENTRY POINT
# =========================================================

if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print()
        print(
            "Program stopped by the user."
        )

    except Exception as error:
        print()
        print(
            "An unexpected error occurred:"
        )
        print(error)

    finally:
        print()
        print(
            "Program finished."
        )

        try:
            input(
                "Press Enter to close..."
            )
        except EOFError:
            pass
