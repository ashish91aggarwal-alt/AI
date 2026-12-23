#!/usr/bin/env python3
"""python3 quick.py en|hi : writes <lang>-quick/00.txt from notes.src. {c7} becomes the page of Chapter 7 in the full book.
Build the full book first (kit: node make.js ../level3/en 0-44 full, ../level3/hi 0-44 fullhi), because the pages are read from its html."""
import re,sys
from pathlib import Path
H=Path(__file__).parent;L=sys.argv[1];html=(H/"out"/("full.html" if L=="en" else "fullhi.html")).read_text()
page={}
for n,sec in enumerate(re.split(r'<section class="page',html)[1:],1):
    for c in re.findall(r'id="ch(\d+)"',sec): page.setdefault(int(c),n)
src=(H/f"{L}-quick"/"notes.src").read_text();print(len(page),"chapters")
(H/f"{L}-quick"/"00.txt").write_text(re.sub(r"\{c(\d+)\}",lambda m:f"page {page[int(m[1])]}",src))
