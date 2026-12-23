#!/usr/bin/env python3
"""Puts one condition sheet per chapter (two where charts can be tested) into the practice book: python3 conditions/practice.py en|hi
The old sheets are taken out first, so it can be run again. The drills condboth and condrows are in ../practice-drills.js."""
import re, sys
from pathlib import Path
H = Path(__file__).parent
L = sys.argv[1]
hi = L == "hi"
P = "Agar yeh, to yeh: " if hi else "If this, then this: "
F = "Is kundli mein kya sach hai? " if hi else "What is true in this chart? "
SETS = {2: range(1, 5), 3: [5, 6, 7, 8, 9, 14], 4: range(10, 14), 5: range(15, 19), 6: range(19, 22), 7: range(22, 29), 8: range(29, 33), 9: range(33, 38), 10: range(38, 45), 21: [45, 46]}
# numbers of lines that can be true together, for a weighing in free words
ROWS = {1: "4,7,10", 2: "4,11", 3: "2,4,13", 4: "3,9,12", 5: "3,10,21", 6: "5,9,16", 7: "2,5,13", 8: "2,9,13", 9: "5,10", 10: "1,3,12", 11: "3,11,21", 12: "3,6,8", 13: "2,6,11", 14: "3,8,18",
        15: "5,8,16", 16: "3,8,12", 17: "2,5,11", 18: "4,5,6", 19: "4,6,20", 20: "3,14,15", 21: "2,3,6", 24: "14,18,20", 27: "7", 28: "3,9", 29: "4,5,8", 31: "4,7,8", 32: "7,9", 33: "8,11,15", 34: "2,9,11",
        35: "2,4,12", 36: "2,7,11", 37: "5,8,11", 38: "2,7,9", 39: "1,4,9", 40: "2,8,12", 41: "1,4,6", 42: "2,10,13", 43: "3,9,12", 44: "3,6,12", 46: "3,6"}
CHART = {22: ("hitesh", "tarun"), 23: ("aditi", "lalit"), 25: ("naveen", "vikram"), 26: ("aditi", "yamini"), 30: ("aditi", "hitesh"), 31: ("gauri", None), 42: ("jatin", "aditi"), 45: ("komal", "lalit")}
name = lambda n: re.search(r"^@ch \d+ \| ([^|]+?) *(\||$)", (H.parent / L / f"{n:02}.txt").read_text(), re.M)[1]
for s, chs in SETS.items():
    f = H.parent / f"{L}-practice" / f"{s:02}.txt"
    t = re.sub(r"^%sheet [^\n]*\| (?:" + re.escape(P) + "|" + re.escape(F) + r")[^\n]*\n(?:(?!%sheet |@ch |@level )[^\n]*\n)*", "", f.read_text().rstrip("\n") + "\n", flags=re.M)
    for c in chs:
        t += f"%sheet medium | {c} | 25 | {P}{name(c)}\n%drill condmean ch={c} n={7 if c == 28 else 10} seed={c}\n" + ("" if c == 14 else f"%drill condboth ch={c} n=4 seed={c}\n")
        if c in ROWS:
            t += f"%drill condrows ch={c} rows={ROWS[c]}\n"
        if c in CHART:
            a, b = CHART[c]
            t += f"%sheet hard | {c} | 35 | {F}{name(c)}\n%drill condfind ch={c} chart={a} n={6 if c == 26 else 8} seed={c}\n" + (f"%drill condweigh ch={c} chart={b} rows=6\n" if b else "")
    f.write_text(t)
