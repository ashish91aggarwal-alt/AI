"""Put the lists of conditions into the chapters: python3 lists.py en|hi <target folder>.
Source: conditions/NN.txt (English) and conditions/hi/NN.txt (Hinglish), format in conditions/README.md."""
import sys, pathlib
HERE = pathlib.Path(__file__).parent
W = {"en": dict(head="## Conditions and their meaning", c="Condition", m="Meaning",
                plus="### Special combinations", p1="Combination", p2="Meaning",
                eq="### When the signs disagree", e1="Situation", e2="What you do"),
     "hi": dict(head="## Condition aur uska meaning", c="Condition", m="Matlab",
                plus="### Special combinations", p1="Combination", p2="Matlab",
                eq="### Jab signs alag baat kahein", e1="Situation", e2="Aap kya karein")}


def block(text, lang):
    w, out, mode, title = W[lang], [W[lang]["head"]], None, None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            out.append("### " + line[3:]); mode = None
        elif line.startswith("^"):
            out.append(line); mode = None if mode == "row" else mode
        elif " :: " in line:
            kind = {"+": "plus", "=": "eq"}.get(line[0], "row")
            a, b = line.lstrip("+= ").split(" :: ", 1)
            if kind != mode or out[-1].startswith("^"):
                if kind == "plus": out += [w["plus"], f"| {w['p1']} | {w['p2']} |"]
                elif kind == "eq": out += [w["eq"], f"| {w['e1']} | {w['e2']} |"]
                else: out.append(f"| {w['c']} | {w['m']} |")
                mode = kind
            out.append(f"| {a.strip()} | {b.strip()} |")
        else:
            out.append(line); mode = None
    return out


def insert(chapter, new):
    lines = chapter.splitlines()
    at = next((i for i, l in enumerate(lines) if l.startswith("## Practice")), None)
    if at is None:
        at = next(i for i, l in enumerate(lines) if l.startswith("?? "))
    while lines[at - 1].startswith("==="):
        at -= 1
    return "\n".join(lines[:at] + new + ["==="] + [l for l in lines[at:] if True]) + "\n"


if __name__ == "__main__":
    lang, target = sys.argv[1], HERE / sys.argv[2]
    src = HERE / "conditions" / ("" if lang == "en" else "hi")
    for f in sorted(src.glob("[0-9][0-9].txt")):
        ch = target / f.name
        ch.write_text(insert(ch.read_text(), block(f.read_text(), lang)))
