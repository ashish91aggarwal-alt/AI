#!/usr/bin/env python3
"""Splits the Level 2 pages into three volumes: python3 volumes.py en|hi
Writes build/<lang>-1, build/<lang>-2 and build/<lang>-3. Build each with: cd ../kit; node make.js ../level2/build/<lang>-1
python3 volumes.py en quick: the quick notes. Build the three volumes first, because the notes print their pages.
In the pages, {c26} is a chapter number. It becomes "Chapter 26", or names the volume when the chapter is in another one.
{r:name} is the number of a remedy (!rem) in any volume."""
import json, re, shutil, sys
from pathlib import Path
H = Path(__file__).parent
L = sys.argv[1]
W = json.loads((H / L / "volumes.json").read_text())
LAST = [21, 42, 99]                         # last chapter of each volume
NOGUIDE = [47, 48, 58, 59, 60, 61]          # practice charts, forms, final test and reference pages have no conditions
ALSO = {2: ["kakshya"]}                      # words that stand only in a calculated table (%data)
book = json.loads((H / L / "book.json").read_text())
lex = json.loads((H / L / "lexicon.json").read_text())
text = {int(p.stem): p.read_text() for p in sorted((H / L).glob("[0-9][0-9].txt"))}
vol_of = lambda n: next(i + 1 for i, x in enumerate(LAST) if n <= x)
REM = {m: f"{n}.{i}" for n, s in text.items() for i, m in enumerate(re.findall(r"^!rem ([\w-]+) ", s, re.M), 1)}


def refs(s, vol):
    s = re.sub(r"^// conditions (start|end)\n", "", s, flags=re.M)   # marks of conditions/place.py
    s = re.sub(r"\{r:([\w-]+)\}", lambda m: REM[m[1]], s)

    def one(m):
        n = int(m[1])
        return f"Chapter {n}" + ("" if vol_of(n) == vol else W["in"].format(vol_of(n)))
    return re.sub(r"\{c(\d+)\}", one, s)


def charts():
    """the people of the course and the clients of the consultations in one place"""
    d = H / "build" / "charts"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("charts.json", "score.json"):
        a, b = (json.loads((x / f).read_text()) for x in (H, H / "consult"))
        assert not (set(a) & set(b)) - {k for k in a if k[0] == "_"}, "two people have the same name"
        (d / f).write_text(json.dumps({**b, **a}, ensure_ascii=False))
    return "../charts"


def write(vol, pages):
    d = H / "build" / f"{L}-{vol}"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for n, s in pages.items():
        (d / f"{n:02}.txt").write_text(refs(s, vol))
    (d / "facts.js").write_text(f'module.exports=require("../../{L}/facts.js");\n')
    for f in ("lexicon.json", "style.json"):
        shutil.copy(H / L / f, d / f)
    b = {**book, **W["book"][vol - 1], "charts": charts()}
    (d / "book.json").write_text(json.dumps(b, ensure_ascii=False))


def quick():
    """{v26} becomes the volume and the page of Chapter 26, taken from the built volumes."""
    page, client = {}, {}
    for v in (1, 2, 3):
        html = (H / "build/out" / (W["book"][v - 1]["file"] + ".html")).read_text()
        for c, p in re.findall(r'data-toc="ch(\d+)"[^>]*>(\d+)<', html):
            page.setdefault(int(c), f"V{v}, {W['page']} {int(p)}")
        built = H / "build" / f"{L}-{v}" / "pages.json"
        if v == 3 and built.exists():       # the pages of the clients, c1 to c9
            client = {k: [3, x[-1]] for k, x in json.loads(built.read_text()).items() if k[0] == "c"}
    src, d = H / f"{L}-quick", H / "build" / f"{L}-quick"
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(src, d)
    # the main book in one piece, so that %guide finds every chapter and its page
    m = H / "build" / f"{L}-main"
    shutil.rmtree(m, ignore_errors=True)
    m.mkdir(parents=True)
    for n, x in text.items():
        (m / f"{n:02}.txt").write_text(refs(x, vol_of(n)))
    (m / "pages.json").write_text(json.dumps({**{c: [int(p[1]), int(p.split()[-1])] for c, p in page.items()}, **client}))
    b = json.loads((d / "book.json").read_text())
    b.update(mainBook=f"../{L}-main", guideSkip=NOGUIDE, charts=charts())
    (d / "book.json").write_text(json.dumps(b, ensure_ascii=False))
    f = d / "00.txt"
    f.write_text(re.sub(r"\{v(\d+)\}", lambda m: page[int(m[1])], f.read_text()))


if sys.argv[2:] == ["quick"]:
    quick()
    sys.exit()

part = [{n: s for n, s in text.items() if vol_of(n) == v} for v in (1, 2, 3)]
part[0][LAST[0]] += "\n" + W["end1"]
part[1][LAST[1]] += "\n" + W["end2"]
for v in (2, 3):                            # words of the earlier volumes that this volume uses
    now, before = part[v - 1], [s for p in part[:v - 1] for s in p.values()]
    body = "\n".join(now.values()).lower()
    mean = {}
    for s in before:
        for t, m in re.findall(r"\[\[([^|\]]+)\|([^\]]+)\]\]", s):
            if t.lower() not in {x.lower() for x in mean}:
                mean[t] = m
    own = {t.lower() for t in re.findall(r"\[\[([^|\]]+)\|", "\n".join(now.values()))}
    used, found = [], None
    while found != len(used):                # again, because an explanation can use another word of the list
        found, body, used = len(used), body + " " + " ".join(u[1] for u in used).lower(), []
        for t, m in sorted(mean.items(), key=lambda x: x[0].lower()):
            pat = next((r for k, r in lex if re.fullmatch(r, t, re.I)), re.escape(t))
            if t.lower() not in own and (t.lower() in ALSO.get(v, ()) or re.search(r"\b(" + pat + r")\b", body, re.I)):
                used.append((pat, f"- [[{t[0].upper() + t[1:]}|{m}]]."))
    inside = lambda u: any(re.search(r"\b(" + u[0] + r")\b", x[1].split("|", 1)[1], re.I) for x in used if x is not u)
    used = [u[1] for u in sorted(used, key=lambda u: not inside(u))]    # a word that explains another word comes first
    step, out = 18, []                      # short lists under a small heading, because a very long list does not break over pages
    for i in range(0, len(used), step):
        g = used[i:i + step]
        out += ([f"### {i + 1} {W['to']} {i + len(g)}"] if len(used) > 40 else []) + g
    now[0] = W[f"front{v}"].replace("%words", "\n".join(out))
    print(f"words of earlier volumes used in Volume {v}:", len(used))
for v in (1, 2, 3):
    write(v, part[v - 1])
