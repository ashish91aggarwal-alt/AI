#!/usr/bin/env python3
"""Turn a kundli report HTML file into an A4 PDF with real text. Needs Playwright: pip install playwright && playwright install chromium"""
import os, sys
from playwright.sync_api import sync_playwright
src, out = os.path.abspath(sys.argv[1]), sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None); pg = b.new_page()
    pg.goto("file://" + src, wait_until="domcontentloaded")
    try: pg.wait_for_load_state("networkidle", timeout=20000)
    except Exception: pass
    try: pg.wait_for_function("document.fonts.status === 'loaded' && document.fonts.check('16px Mukta') && document.fonts.check('16px \"Rozha One\"')", timeout=20000)
    except Exception: print("warning: web fonts did not load", file=sys.stderr)
    pg.pdf(path=out, format="A4", print_background=True, prefer_css_page_size=True, scale=float(os.environ.get("KR_PDF_SCALE", "1")))   # text size is set by zoom in render.js print CSS
    b.close()
print("Wrote " + out)
