"""Print the CVs in tools/cv/ to the PDFs in assets/ with headless Chrome (or Edge).

Run from the repository root:  python tools/cv/build_cv.py
Pass file names to build only some of them:  python tools/cv/build_cv.py pt-br.html
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent.parent / "assets"

CVS = {
    "gamedev-en.html": "Renan_Macedo_GameDev_CV_EN.pdf",
    "gamedev-ats-en.html": "Renan_Macedo_GameDesign_CV_ATS_EN.pdf",
    "international-en.html": "Renan_Macedo_CV_International.pdf",
    "pt-br.html": "Renan_Macedo_CV_PTBR.pdf",
    "flutter-en.html": "Renan_Macedo_Flutter_CV_EN.pdf",
}

BROWSERS = [
    os.environ.get("CHROME", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome",
    "chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_browser():
    for candidate in BROWSERS:
        if candidate and (Path(candidate).is_file() or shutil.which(candidate)):
            return candidate
    sys.exit("Chrome or Edge not found. Set the CHROME environment variable to its path.")


def run(browser, profile, *args):
    return subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--no-first-run",
         f"--user-data-dir={profile}", *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
    )


def build(browser, html_name, pdf_name):
    source = HERE / html_name
    url = source.as_uri()
    target = ASSETS / pdf_name
    with tempfile.TemporaryDirectory() as profile:
        dom = run(browser, profile, "--virtual-time-budget=5000", "--dump-dom", url).stdout
        result = run(browser, profile, "--no-pdf-header-footer", f"--print-to-pdf={target}", url)
    if not target.is_file():
        sys.exit(f"{html_name}: Chrome made no PDF.\n{result.stderr}")

    pages = len(re.findall(rb"/Type\s*/Page[^s]", target.read_bytes()))
    expected = len(re.findall(r'<section class="page"', source.read_text(encoding="utf-8")))
    overflow = re.search(r'data-overflow="([^"]*)"', dom)
    problems = []
    if pages != expected:
        problems.append(f"{pages} pages instead of {expected}")
    if overflow is None:
        problems.append("overflow check did not run")
    elif overflow.group(1) != "none":
        problems.append(f"text runs into the footer on page {overflow.group(1)}")
    status = "; ".join(problems) if problems else "ok"
    print(f"{html_name:24} -> assets/{pdf_name}  ({pages} pages, {status})")
    return not problems


def main():
    names = sys.argv[1:] or list(CVS)
    unknown = [n for n in names if n not in CVS]
    if unknown:
        sys.exit(f"Unknown CV: {', '.join(unknown)}. Known: {', '.join(CVS)}")
    browser = find_browser()
    results = [build(browser, name, CVS[name]) for name in names]
    if not all(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
