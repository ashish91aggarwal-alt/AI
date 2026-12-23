#!/usr/bin/env python3
"""python3 consult/expand.py en|hi : writes <lang>/42.txt from consult/<lang>-42.src.

@@weigh c03-b.2- c04-c.10   lines of the condition lists: list, then the row inside that list as the big book prints it.
                            A mark at the end: + stronger, - weaker, x cancelled. Becomes the kit line %reading.
@@sum Basic method=Medium;Jaimini=High   the answers of the schools. Becomes the table with weights and the final answer.
                            Any answer other than High, Medium and Low counts as one half.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
COURSE = HERE.parent
WEIGHTS = {"Basic": 1.0, "Jaimini": .8, "Krishnamurti": .8, "Nadi": .8, "Lal": .7}
VALUES = {"High": 1, "Medium": .5, "Low": 0}
TEXT = {
    "en": ("| School | Its answer | Number | Weight | Result |", "{b:.2f} divided by {a:.1f} is {q:.2f}. The answer is {ans}."),
    "hi": ("| School | Iska answer | Number | Weight | Result |", "{b:.2f} ko {a:.1f} se divide kijiye. Result {q:.2f} hai, yani answer {ans} hai."),
}


def rows_in(lang, key):
    """How many conditions stand in one list of a chapter, such as c03-b."""
    count, inside = 0, False
    for line in (COURSE / lang / f"{key[1:3]}.txt").read_text().splitlines():
        if line.startswith("%list"):
            inside = line.split()[1] == key
        elif inside and re.match(r"!(if|combo) ", line):
            count += 1
    return count


def weigh(lang, spec):
    """The kit counts the rows through all lists in the order of the book."""
    items = [x.split(".") for x in spec.split()]
    lists = sorted({key for key, _ in items})
    first, total = {}, 0
    for key in lists:
        first[key] = total
        total += rows_in(lang, key)
    marked = {"": [], "+": [], "-": [], "x": []}
    for key, row in items:
        number = first[key] + int(row.rstrip("+-x"))
        marked[""].append(number)
        if row[-1] in "+-x":
            marked[row[-1]].append(number)
    names = {"": "rows", "+": "up", "-": "down", "x": "off"}
    parts = [f"{names[m]}={','.join(map(str, sorted(v)))}" for m, v in marked.items() if v]
    return f"%reading list={','.join(lists)} {' '.join(parts)}"


def school_sum(lang, spec):
    head, sentence = TEXT[lang]
    table, a, b = [head], 0, 0
    for part in spec.split(";"):
        school, value = part.split("=")
        weight, number = WEIGHTS[school.split()[0]], VALUES.get(value, .5)
        a, b = a + weight, b + weight * number
        table.append(f"| {school} | {value} | {number:g} | {weight:.1f} | {weight * number:.2f} |")
    q = b / a
    ans = "High" if round(q, 2) >= .7 else "Medium" if q >= .35 else "Low"
    print(lang, spec, round(q, 3), ans)
    return "\n".join(table + [f"| Total | | | {a:.1f} | {b:.2f} |", sentence.format(a=a, b=b, q=q, ans=ans)])


def main(lang):
    text = (HERE / f"{lang}-42.src").read_text()
    text = re.sub(r"^@@weigh (.+)$", lambda m: weigh(lang, m[1]), text, flags=re.M)
    text = re.sub(r"^@@sum (.+)$", lambda m: school_sum(lang, m[1]), text, flags=re.M)
    assert "@@" not in text
    (COURSE / lang / "42.txt").write_text(text)


if __name__ == "__main__":
    main(sys.argv[1])
