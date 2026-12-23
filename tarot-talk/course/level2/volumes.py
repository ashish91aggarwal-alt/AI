#!/usr/bin/env python3
"""Splits the Level 2 pages into two volumes: python3 volumes.py en|hi
Writes build/<lang>-1 and build/<lang>-2. Build each with: cd ../kit; node make.js ../level2/build/<lang>-1
In the pages, {c26} is a chapter number. It becomes "Chapter 26", or names the volume when the chapter is in the other one."""
import json, re, shutil, sys
from pathlib import Path
H = Path(__file__).parent
L = sys.argv[1]
W = json.loads((H / L / "volumes.json").read_text())
LAST = 21                                   # last chapter of Volume 1
book = json.loads((H / L / "book.json").read_text())
lex = json.loads((H / L / "lexicon.json").read_text())
text = {int(p.stem): p.read_text() for p in sorted((H / L).glob("[0-9][0-9].txt"))}


def refs(s, vol):
    s = re.sub(r"^// conditions (start|end)\n", "", s, flags=re.M)   # marks of conditions/place.py

    def one(m):
        n = int(m[1])
        other = 1 if n <= LAST else 2
        return f"Chapter {n}" + ("" if other == vol else W["in"].format(other))
    return re.sub(r"\{c(\d+)\}", one, s)


def write(vol, pages):
    d = H / "build" / f"{L}-{vol}"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for n, s in pages.items():
        (d / f"{n:02}.txt").write_text(refs(s, vol))
    (d / "facts.js").write_text(f'module.exports=require("../../{L}/facts.js");\n')
    for f in ("lexicon.json", "style.json"):
        shutil.copy(H / L / f, d / f)
    b = {**book, **W["book"][vol - 1], "charts": "../.."}
    (d / "book.json").write_text(json.dumps(b, ensure_ascii=False))


def note(s):
    """%guide leaves out the small notes (~n) of a condition, so in the copy for the quick notes they follow the meaning."""
    return re.sub(r"^(!(?:if|combo) .*? :: .*?) ~n ", r"\1 ", s, flags=re.M)


def quick():
    """python3 volumes.py en quick: the quick notes. {v26} becomes the volume and the page of Chapter 26, taken from the built volumes."""
    page = {}
    for v in (1, 2):
        html = (H / "build/out" / (W["book"][v - 1]["file"] + ".html")).read_text()
        for c, p in re.findall(r'data-toc="ch(\d+)"[^>]*>(\d+)<', html):
            page.setdefault(int(c), f"V{v}, {W['page']} {int(p)}")
    src, d = H / f"{L}-quick", H / "build" / f"{L}-quick"
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(src, d)
    # the main book in one piece, so that %guide finds every chapter and its page
    m = H / "build" / f"{L}-main"
    shutil.rmtree(m, ignore_errors=True)
    m.mkdir(parents=True)
    for n, x in text.items():
        (m / f"{n:02}.txt").write_text(note(refs(x, 1 if n <= LAST else 2)))
    (m / "pages.json").write_text(json.dumps({c: [int(p[1]), int(p.split()[-1])] for c, p in page.items()}))
    b = json.loads((d / "book.json").read_text())
    b.update(mainBook=f"../{L}-main", guideSkip=[c for c in page if c > 46])
    (d / "book.json").write_text(json.dumps(b, ensure_ascii=False))
    f = d / "00.txt"
    f.write_text(re.sub(r"\{v(\d+)\}", lambda m: page[int(m[1])], f.read_text()))


if sys.argv[2:] == ["quick"]:
    quick()
    sys.exit()

one = {n: s for n, s in text.items() if n <= LAST}
one[LAST] += "\n" + W["end1"]
two = {n: s for n, s in text.items() if n > LAST}
# words of Volume 1 that Volume 2 uses
body = "\n".join(two.values()).lower()
mean = {}
for s in one.values():
    for t, m in re.findall(r"\[\[([^|\]]+)\|([^\]]+)\]\]", s):
        mean.setdefault(t, m)
own = {t.lower() for t in re.findall(r"\[\[([^|\]]+)\|", "\n".join(two.values()))}
used = []
for t, m in sorted(mean.items(), key=lambda x: x[0].lower()):
    pat = next((r for k, r in lex if re.fullmatch(r, t, re.I)), re.escape(t))
    if t.lower() not in own and re.search(r"\b(" + pat + r")\b", body, re.I):
        used.append(f"- [[{t[0].upper() + t[1:]}|{m}]].")
two[0] = W["front2"].replace("%words", "\n".join(used))
write(1, one)
write(2, two)
print("words of Volume 1 used in Volume 2:", len(used))
