#!/usr/bin/env python3
"""Turn a kundli report HTML file into an A4 PDF with real text. Needs Playwright: pip install playwright && playwright install chromium"""
import os, sys
from playwright.sync_api import sync_playwright
src, out = os.path.abspath(sys.argv[1]), sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None); pg = b.new_page()
    pg.goto("file://" + src, wait_until="domcontentloaded")
    try: pg.wait_for_function("document.fonts.status === 'loaded'", timeout=8000)
    except Exception: pass
    pg.pdf(path=out, format="A4", print_background=True, prefer_css_page_size=True)
    b.close()
print("Wrote " + out)
