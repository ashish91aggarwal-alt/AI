#!/usr/bin/env python3
"""python3 quick.py en|hi : writes <lang>-quick/00.txt from notes.src and the main book. {c7} becomes the page of Chapter 7 in the full book.
%topics becomes one part for each chapter: tables without points from conditions/, then the kit line %guide, which prints conditions,
special combinations, combined results, common mistakes and points to remember.
Order: build the full book (kit: node make.js ../level3/en 0-99 full, ../level3/hi 0-99 fullhi), run this, build the notes."""
import json,re,sys
from pathlib import Path
import lists
H=Path(__file__).parent;L=sys.argv[1];hi=L=="hi"
page={int(k):v[1] for k,v in json.loads((H/L/"pages.json").read_text()).items() if k.isdigit()}
title={int(m[1]):m[2].strip() for f in sorted((H/L).glob("*.txt")) if (m:=re.search(r"^@ch (\d+) \| ([^|]+)",f.read_text(),re.M))}
W=("Agar yeh ho","To iska matlab","Bina points wali conditions","Chapter","page") if hi else ("If this is present","It means","Conditions without points","Chapter","page")
def plain(n):
    f=lists.DIR[L]/f"{n:02d}.txt"
    if not f.exists(): return []
    out,letter=[],0
    for head,kind,rows,_ in lists.blocks(f.read_text()):
        if kind: continue
        key=f"{n:02d}{chr(97+letter)}";letter+=1
        if lists.MARKS[key][0]=="T": out+=["#"+head[0]]+head[1:]+[f"| {W[0]}{{36}} | {W[1]} |"]+[f"| {a} | {b} |" for a,b in rows]+[""]
    return [f"%lesson {W[3]} {n}, {W[4]} {page[n]}","### "+W[2]]+out if out else []
topics="\n".join("\n".join([f"@sec {n}. {title[n]}",*plain(n),f"%guide ch={n}","===="]) for n in range(1,43)).removesuffix("\n====")
src=(H/f"{L}-quick"/"notes.src").read_text().replace("%topics",topics)
(H/f"{L}-quick"/"00.txt").write_text(re.sub(r"\{c(\d+)\}",lambda m:f"page {page[int(m[1])]}",src));print(len(page),"chapters,")
