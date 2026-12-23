#!/usr/bin/env python3
"""Puts the condition lists into the pages: python3 conditions/place.py en|hi
Reads conditions/<lang>/NN.txt (one line is one condition) and writes the block between the marks in <lang>/NN.txt. Run it again after every change."""
import json, re, sys
from pathlib import Path
H = Path(__file__).parent
L = sys.argv[1]
hi = L == "hi"
T = json.loads((H / "words.json").read_text())[L]
AB = dict(l.split("|") for l in (H / "abbr.txt").read_text().split("\n") if l)
CHART = json.loads((H / "charts-for-cases.json").read_text())


def rows(f):
    out, sec = [], None
    for l in f.read_text().split("\n"):
        if not l:
            continue
        if l[0] in "#=":
            sec = {"t": l[2:], "r": []}
            out.append(sec)
        else:
            sec["r"].append(l.split(" | "))
    return out


def source(s):
    by = {}
    for r in s.split("; "):
        if r == "MOD":
            by["Modern practice"] = []
            continue
        k, _, rest = r.removeprefix("ENG ").partition(" ")
        k = AB.get(k, k)
        if k == "Uttara":
            k, rest = "Uttara Kalamrita", rest.removeprefix("Kalamrita ")
        rest = re.sub(r"^(\d+)\.([A-Z]\w+)[. ](\d+)$", r"\1, \2 \3", rest)      # 12.Mars 4 -> 12, Mars 4
        m = re.match(r"(.*) (\d+)$", rest)
        old = by.setdefault(k, [])
        if m and any(o.startswith(m[1] + " ") for o in old):
            rest = m[2]
        old.append(rest)
    return "; ".join((k + " " + ", ".join(v)).strip() for k, v in by.items())


def cancel(e, h):
    """a code after ~x in the English note also belongs to the Hinglish line"""
    m = re.search(r" ~x \{.*?\}", e[2])
    return m[0] if m and m[0] not in h[2] else ""


cases = {c[0]: c[1:] for c in (l.split("|") for l in (H / ("cases-hi.txt" if hi else "cases.txt")).read_text().split("\n") if l)}
spec = {l.split("|")[0]: l.split("|")[1] for l in (H / "cases.txt").read_text().split("\n") if l}
START, END = "// conditions start", "// conditions end"
for f in sorted((H / "en").glob("*.txt")):
    n = f.stem
    en = rows(f)
    tr = rows(H / "hi" / f.name) if hi else en
    out, names = [START, "===", "## " + T["head"], T["first"]], []
    for i, (se, st) in enumerate(zip(en, tr)):
        if hi and len(se["r"]) != len(st["r"]):
            sys.exit(f"{n} section {i + 1}: {len(se['r'])} English rows and {len(st['r'])} Hinglish rows")
        if "isagree" in se["t"]:
            out += ["### " + st["t"], f"| {T['both']}{{29}} | {T['say']}{{32}} | {T['why']} |"]
            for e, h in zip(se["r"], st["r"]):
                s = "" if e[3] == "MOD" else " (" + source(e[3]) + ")"
                out.append(f"| {h[0]} | {h[1]} | {h[2].rstrip('.')}{s}. |" if s else f"| {h[0]} | {h[1]} | {h[2]} |")
            continue
        combo = se["t"].startswith("Special combinations")
        name = f"l2-{n}-{'abcdefgh'[i]}"
        names.append(name)
        out.append(f"%list {name} | {st['t']}")
        for e, h in zip(se["r"], st["r"]):
            code = re.match(r"\{[^{}]+\}", e[0])
            own = e[0][code.end():].strip() if code else e[0]
            c = (code[0] if code else "") + ((" " + (h[0] if hi else own)) if own else "")
            many = not code or len(re.findall(r"&", code[0])) or code[0].count("+") > 0 and False
            kind = "combo" if combo and many else "if"
            out.append(f"!{kind} {c.strip()} :: {h[1]} ~n {h[2]}{cancel(e, h)} ^ {source(e[3])} ={e[4]}")
    how = spec[n]
    out.append("### " + T["case"])
    if how == "chart":
        who = CHART[n]
        out += [f"%kundli s=250 chart={who} || {T['chart'].format(who.capitalize())}", f"%reading chart={who} list={','.join(names)}"]
    else:
        out += [T["words"], f"%reading list={','.join(names)} {how}"]
    say = cases[n][1] if not hi else cases[n][0]
    out += [f"**{T['tell']}** {say}", END]
    p = H.parent / L / f.name
    s = p.read_text()
    s = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n", "", s, flags=re.S)
    block = "\n".join(out) + "\n"
    m = re.search(r"^## (Practice|Quick guide|Look back|The one page sheet)", s, re.M)
    q = re.search(r"^\?\? ", s, re.M)
    at = m.start() if m else q.start() if q else len(s)
    if at == len(s) and not s.endswith("\n"):
        s += "\n"
        at += 1
    p.write_text(s[:at] + block + s[at:])
