"""Build hi/NAME.txt from en/NAME.txt and a line-by-line Hinglish draft.

usage: hinglish.py DRAFT_DIR NAME...
In a draft, line n translates line n of the English file. "=" keeps the English line. "@@" stands for the head of the
English line (everything up to and including its first " || ", or " :: " in a rule). "@p" stands for the pictures of a
%plans line: write only "Title :: caption" for each picture, split by " || ".
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).parent
PLANETS = {"Sun": "Surya", "Moon": "Chandra", "Mars": "Mangal", "Mercury": "Budh", "Jupiter": "Guru", "Venus": "Shukra", "Saturn": "Shani"}


def kind(line):
    if line.startswith(("@", "!", "%")):
        return line.split(" ")[0]
    for mark in ("====", "===", "## ", "### ", ">> ", "- ", "|", "?? ", "^ "):
        if line.startswith(mark):
            return mark
    return "text" if line.strip() else ""


def merge(en, hi):
    if hi == "=":
        return en
    if hi.startswith("@p "):
        head, *items = en.split(" || ")
        titles = hi[3:].split(" || ")
        if len(items) != len(titles):
            raise ValueError("different number of pictures")
        return " || ".join([head] + [i.split(" :: ")[0] + " :: " + t for i, t in zip(items, titles)])
    if hi.startswith("@@"):
        sep = " :: " if en.startswith("!rule") else " || "
        head = en.split(sep)[0]
        if en.startswith("%kundli "):  # planets typed into an empty chart
            head = re.sub(r"\b(" + "|".join(PLANETS) + r")\b", lambda m: PLANETS[m[1]], head)
            # the Hindi names are wider, so every chart is a little larger with a smaller font
            head = re.sub(r"s=(\d+)", lambda m: f"s={330 if ' t=' in head else int(m[1]) + 15} f={13 if ' t=' in head else 12.5}", head)
        return head + sep + hi[2:].strip()
    return hi


def main(folder, names):
    bad = 0
    for name in names:
        en = (HERE / "en" / f"{name}.txt").read_text().rstrip("\n").split("\n")
        hi = (Path(folder) / f"{name}.txt").read_text().rstrip("\n").split("\n")
        out = []
        for n, (e, h) in enumerate(zip(en, hi), 1):
            try:
                line = merge(e, h)
            except ValueError as err:
                print(f"{name}:{n} {err}"); bad += 1; continue
            if kind(line) != kind(e) or line.count(" || ") != e.count(" || ") or (e.startswith("|") and line.count("|") != e.count("|")):
                print(f"{name}:{n} does not match\n  en {e[:110]}\n  hi {line[:110]}"); bad += 1
            out.append(line)
        if len(en) != len(hi):
            print(f"{name}: {len(en)} English lines, {len(hi)} Hinglish lines"); bad += 1
        (HERE / "hi" / f"{name}.txt").write_text("\n".join(out) + "\n")
    print("done", len(names), "files,", bad, "to fix")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
