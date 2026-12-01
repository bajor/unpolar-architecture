#!/usr/bin/env python3
"""Render slide images (PNG) with a headless Chromium.

Usage:
  snap.py svg <chart.svg> <out.png>              rasterize a chart at 2x
  snap.py block <file.md> <n> <out.png>          the n-th (1-based) ```text block of a Markdown file
  snap.py text <file.txt|-> <out.png> [title]    plain text, e.g. command output, in monospace

Images are always light-themed, so every slide looks the same.
The browser is $DSS_BROWSER, else the newest Playwright chrome-headless-shell,
else chromium, chromium-browser or google-chrome on PATH. Standard library only.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

SCALE = 2
PADDING = 32
FONT_PX = 16
LINE_HEIGHT = 1.35
TITLE_BLOCK_PX = 34
TITLE_FONT_PX = 20
# A generous average advance for DejaVu Sans at the title size, so a long title widens the image.
TITLE_CHAR_EM = 0.62
# DejaVu Sans Mono advances 1233/2048 em per character; the slack covers fallback fonts.
CHAR_EM = 1233 / 2048
SIZE_SLACK = 1.04
RENDER_TIMEOUT_SECONDS = 60
PLAYWRIGHT_SHELLS = "~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
PATH_BROWSERS = ("chromium", "chromium-browser", "google-chrome")
TEXT_FENCE = re.compile(r"^```text[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
SVG_SIZE = re.compile(r'<svg[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"', re.DOTALL)
PAGE = """<!doctype html><meta charset="utf-8"><meta name="color-scheme" content="light">
<style>
body{{margin:0;background:#ffffff;color:#191919}}
pre{{margin:0;padding:{pad}px;font:{font}px/{lh} 'DejaVu Sans Mono','Noto Sans Mono',monospace;white-space:pre}}
h1{{margin:0 0 4px;font:600 {title_font}px system-ui,'DejaVu Sans',sans-serif}}
</style>
<pre>{title}{text}</pre>
"""


def find_browser() -> str:
    candidates = [os.environ.get("DSS_BROWSER", "")]
    candidates += sorted(glob.glob(os.path.expanduser(PLAYWRIGHT_SHELLS)), reverse=True)
    candidates += [shutil.which(name) or "" for name in PATH_BROWSERS]
    found = next((str(c) for c in candidates if c and Path(c).is_file()), None)
    if found is None:
        sys.exit("no headless browser: set DSS_BROWSER or install chromium")
    return found


def screenshot(url: str, width: int, height: int, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        # --no-sandbox: Ubuntu 23.10+ blocks the user namespaces Chromium's sandbox needs.
        # Acceptable only because every page is a local file this script wrote or escaped;
        # never pass a network URL here.
        subprocess.run(
            [find_browser(), "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={profile}",
             "--hide-scrollbars",
             f"--window-size={width},{height}", f"--force-device-scale-factor={SCALE}",
             f"--screenshot={out.resolve()}", url],
            check=True, capture_output=True, timeout=RENDER_TIMEOUT_SECONDS,
        )
    if not out.is_file():
        sys.exit(f"browser exited without writing {out}")


def snap_svg(chart: Path, out: Path) -> None:
    size = SVG_SIZE.search(chart.read_text())
    if size is None:
        sys.exit(f"{chart} has no width and height attributes on <svg>")
    screenshot(chart.resolve().as_uri(), int(size.group(1)), int(size.group(2)), out)


def snap_text(text: str, out: Path, title: str = "") -> None:
    lines = text.expandtabs().rstrip("\n").splitlines() or [""]
    columns = max(len(line) for line in lines)
    content = max(columns * FONT_PX * CHAR_EM, len(title) * TITLE_FONT_PX * TITLE_CHAR_EM)
    width = int((content + 2 * PADDING) * SIZE_SLACK)
    height = int((len(lines) * FONT_PX * LINE_HEIGHT + 2 * PADDING + (TITLE_BLOCK_PX if title else 0)) * SIZE_SLACK)
    heading = f"<h1>{escape(title)}</h1>" if title else ""
    page = PAGE.format(pad=PADDING, font=FONT_PX, lh=LINE_HEIGHT, title_font=TITLE_FONT_PX,
                       title=heading, text=escape("\n".join(lines)))
    with tempfile.TemporaryDirectory() as folder:
        html = Path(folder) / "page.html"
        html.write_text(page)
        screenshot(html.as_uri(), width, height, out)


def text_block(markdown: Path, number: int) -> str:
    blocks = TEXT_FENCE.findall(markdown.read_text())
    if not 1 <= number <= len(blocks):
        sys.exit(f"{markdown} has {len(blocks)} text blocks; asked for block {number}")
    return blocks[number - 1]


def main(argv: list[str]) -> None:
    mode, args = (argv[0], argv[1:]) if argv else ("", [])
    if mode == "svg" and len(args) == 2:
        snap_svg(Path(args[0]), Path(args[1]))
    elif mode == "block" and len(args) == 3:
        snap_text(text_block(Path(args[0]), int(args[1])), Path(args[2]))
    elif mode == "text" and len(args) in (2, 3):
        text = sys.stdin.read() if args[0] == "-" else Path(args[0]).read_text()
        snap_text(text, Path(args[1]), args[2] if len(args) == 3 else "")
    else:
        sys.exit(__doc__)
    print(f"wrote {argv[-1] if mode != 'text' or len(args) == 2 else args[1]}")


if __name__ == "__main__":
    main(sys.argv[1:])
