"""Write the condition lists into the chapters: python3 lists.py en|hi [target folder]. See conditions/README.md.
It can run again: the old lists between their heading and the practice part are replaced."""
import re, sys, pathlib
HERE = pathlib.Path(__file__).parent
C = HERE / "conditions"
W = {"en": dict(head="## Conditions and their meaning", c="Condition", m="Meaning", plus="### Special combinations",
                eq="### When the signs disagree", e1="Situation", e2="What you do", case="### One case, weighed", below="Books below"),
     "hi": dict(head="## Conditions aur unka matlab", c="Condition", m="Matlab", plus="### Special combinations",
                eq="### Jab signs alag baat kahein", e1="Situation", e2="Aap kya karein", case="### Ek case, weigh karke", below="Books neeche")}
MARKS = {l.split()[0]: l.split()[1:] for l in (C / "marks.txt").read_text().splitlines() if l.strip()}
EXTRA, CASES = {}, {}
for l in (C / "extras.txt").read_text().splitlines():
    key, en, hi = [x.strip() for x in l.split(" | ")]
    k, m = key.split()
    EXTRA.setdefault(k, []).append((m, {"en": en, "hi": hi}))
for l in (C / "cases.txt").read_text().splitlines():
    a, o, en, hi = [x.strip() for x in l.split("|")]
    CASES[a[:2]] = (a[3:].split(), o, {"en": en, "hi": hi})


def blocks(text):
    """groups of rows with the source under them: [heading lines, kind, rows, source]"""
    out, head, rows, kind = [], [], [], None
    for line in filter(None, (x.strip() for x in text.splitlines())):
        if line[0] == "^":
            out.append([head, kind, rows, line[1:].strip()]); head, rows, kind = [], [], None
        elif " :: " in line and not line.startswith("## "):
            k = {"+": "+", "=": "="}.get(line[0], "")
            if rows and k != kind:
                out.append([head, kind, rows, None]); head, rows = [], []
            kind = k
            rows.append([x.strip() for x in line.lstrip("+= ").split(" :: ", 1)])
        else:
            head.append("### " + line[3:] if line.startswith("## ") else line)
    return out


def chapter(n, text, lang):
    w, out, letter, sizes, seen = W[lang], [W[lang]["head"]], 0, {}, set()
    for head, kind, rows, src in blocks(text):
        out += head
        if kind == "=":
            out += [w["eq"], f"| {w['e1']}{{36}} | {w['e2']} |"] + [f"| {a} | {b} |" for a, b in rows] + ([f"^ {src}"] if src else [])
            continue
        if kind == "+":
            if "+" in seen: raise SystemExit(f"{n}: two groups of combinations")
            seen.add("+"); key, name = n + "+", f"c{n}-p"; out.append(w["plus"])
        else:
            key, name = n + chr(97 + letter), f"c{n}-{chr(97 + letter)}"; letter += 1
        mark = MARKS[key]
        if mark[0] == "T":
            out += [f"| {w['c']}{{36}} | {w['m']} |"] + [f"| {a} | {b} |" for a, b in rows] + ([f"^ {src}"] if src else [])
            continue
        if len(mark[1]) != len(rows): raise SystemExit(f"{key}: {len(rows)} rows, {len(mark[1])} signs")
        short = src and len(src) < 64 and "." not in re.sub(r"\d\.\d|\b[A-Z]\.", "", src)
        out.append(f"%list {name}")
        for i, (a, b) in enumerate(rows, 1):
            x = " ".join(f"{m} {t[lang]}" for m, t in EXTRA.pop(f"{key}.{i}", []))
            out.append(f"!{'combo' if kind == '+' else 'if'} {a.rstrip('.')} :: {b} {x + ' ' if x else ''}^ {src if short else w['below']} ={mark[1][i - 1]}{mark[0]}")
        sizes[key[2:].replace("+", "p")] = (name, len(rows))
        if src and not short: out.append(f"^ {src}")
    if n in CASES:
        pick, opt, say = CASES[n]
        ids, nos, base = [], [], 0
        for p in pick:
            g, r = p.split(":")
            name, size = sizes[g]
            ids.append(name); nos += [base + int(x) for x in r.split(",")]; base += size
        opt = re.sub(r"=([\d,]+)", lambda m: "=" + ",".join(str(nos[int(x) - 1]) for x in m[1].split(",")), opt)
        out += [w["case"], say[lang], f"%reading list={','.join(ids)} rows={','.join(map(str, nos))} {opt}".strip()]
    return out


def insert(old, new):
    lines = old.splitlines()
    if new[0] in lines:
        a = lines.index(new[0]); b = next(i for i in range(a, len(lines)) if lines[i].startswith("===") and lines[i + 1].startswith("## P") or lines[i + 1].startswith("??"))
        lines = lines[:a] + lines[b + 1:]
    at = next((i for i, l in enumerate(lines) if l.startswith("## Practice") or re.match(r"## .*practice", l)), None)
    if at is None: at = next(i for i, l in enumerate(lines) if l.startswith("?? "))
    while lines[at - 1].startswith("==="): at -= 1
    rest = lines[at:]
    while rest[0].startswith("==="): rest = rest[1:]
    return "\n".join(lines[:at] + new + ["==="] + rest) + "\n"


if __name__ == "__main__":
    lang = sys.argv[1]
    target = HERE / (sys.argv[2] if len(sys.argv) > 2 else lang)
    for f in sorted((C if lang == "en" else C / "hi").glob("[0-9][0-9].txt")):
        ch = target / f.name
        ch.write_text(insert(ch.read_text(), chapter(f.stem, f.read_text(), lang)))
    if EXTRA: print("extras without a row:", list(EXTRA))
