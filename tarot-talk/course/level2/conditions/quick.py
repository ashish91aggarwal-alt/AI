#!/usr/bin/env python3
"""Writes the condition pages at the end of the quick notes: python3 conditions/quick.py en|hi
The old condition pages are taken out first, so it can be run again. The lines come from the main book through %listtop."""
import re, sys
from pathlib import Path
H = Path(__file__).parent
L = sys.argv[1]
hi = L == "hi"
t = lambda e, h: h if hi else e
f = H.parent / f"{L}-quick" / "00.txt"
FIRST = t("@sec How to weigh conditions", "@sec Conditions ko kaise tauliye")
PAGES = [(5, 1, 2, 3), (5, 4, 5, 6), (5, 7, 8, 9), (5, 10, 11, 12), (5, 13, 14, 15), (5, 16, 17, 18), (5, 19, 20, 21), (7, 22, 23), (5, 24, 25, 26), (5, 27, 28, 29), (4, 30, 31, 32), (5, 33, 34, 35),
         (7, 36, 37), (4, 38, 39, 40), (7, 41, 42), (7, 43, 44), (7, 45, 46)]
BOTH = [(1, 0), (3, 0), (4, 0), (8, 3), (11, 0), (15, 0), (17, 0), (19, 0), (20, 0), (24, 0), (25, 0), (29, 0), (33, 0), (36, 0), (46, 0)]
name = lambda n: re.search(r"^@ch \d+ \| ([^|]+?) *(\||$)", (H.parent / L / f"{n:02}.txt").read_text(), re.M)[1]


def both(ch, i):
    en = (H / "en" / f"{ch:02}.txt").read_text().split("\n")
    k = next(j for j, l in enumerate(en) if re.match(r"= .*isagree", l))
    before = sum(" | " in l for l in en[:k])
    return [l for l in (H / L / f"{ch:02}.txt").read_text().split("\n") if " | " in l][before + i].split(" | ")


def one_each(ch):
    """the first line of every section, with its points"""
    r = []
    for x in re.split(r"^%list [^\n]*\n", (H.parent / L / f"{ch:02}.txt").read_text(), flags=re.M)[1:]:
        m = re.match(r"!if (?:\{.*?\} )?(.+?) :: (.+?) ~n .* =([+\-~])(\d)", x)
        r.append(f"| {m[1]} | {m[2]} | {'±' if m[3] == '~' else '−' if m[3] == '-' else m[3]}{m[4]} |")
    return r


o = [FIRST, t("The next pages hold the most important conditions of every chapter. The complete lists, the notes and the books stand in the two volumes.",
              "Agle pages par har chapter ki sabse important conditions hain. Poori lists, notes aur books ke naam dono volumes mein hain."),
     "%steps " + t("Find :: Write every condition that is present in the chart. || Join :: When a special combination is present, do not count its single parts again. || Correct :: A strong planet gives 1 point more of support or 1 point less of pressure. A weak planet does the opposite. || Add :: Add the support and add the pressure. Points with ± count on both sides. || Answer :: When one side is double the other, it is the answer. Otherwise say both, and begin with the bigger side.",
                   "Dhoondhiye :: Kundli mein jo bhi condition hai, use likhiye. || Jodiye :: Special combination ho to uske single parts dobara mat ginye. || Theek kijiye :: Strong planet support mein 1 point jodta hai ya pressure mein 1 point kam karta hai. Weak planet iska ulta karta hai. || Total :: Support jodiye aur pressure jodiye. ± wale points dono sides mein count hote hain. || Answer :: Ek side doosri se double ho to wahi answer hai. Nahi to dono boliye, aur badi side se shuru kijiye."),
     *t(["| Points | What gives them |", "| 1 | An aspect, a natural ruler, a sign, a nakshatra or a transit gives this. |", "| 2 | A planet in the house or two planets together give this. |", "| 3 | The lord of the house of the question gives this. |", "| 4 or 5 | A special combination gives this. |"],
        ["| Points | Yeh kisse milte hain |", "| 1 | Yeh nazar, natural ruler, sign, nakshatra ya transit se milta hai. |", "| 2 | Yeh house ke planet ya do planets ke saath hone se milte hain. |", "| 3 | Yeh question ke house ke lord se milte hain. |", "| 4 ya 5 | Yeh special combination se milte hain. |"]),
     t("!remember Two different planets do not cancel each other. Each one gives its result in its own dasha. With fewer than 3 points in all, the chart shows too little for an answer.",
       "!remember Do alag planets ek doosre ko cancel nahi karte. Har ek apni dasha mein apna result deta hai. Total 3 points se kam ho to kundli answer ke liye bahut kam batati hai.")]
for n, *chs in PAGES:
    o += (["===="] if n == PAGES[0][0] and chs == list(PAGES[0][1:]) else []) + ["## " + t(f"If this, then this: Chapters {chs[0]} to {chs[-1]}", f"Agar yeh, to yeh: Chapter {chs[0]} se {chs[-1]}")]
    for c in chs:
        if c == 22:                                    # one line for each planet, not only the Sun
            o += [f"### {name(c)} ({{v{c}}})", t("| If{36} | Then | Points{12} |", "| Agar{36} | To | Points{12} |")] + one_each(c)
            continue
        o += [f"### {name(c)} ({{v{c}}})", f"%listtop ch={c} n={n}"]
o += ["====", t("@sec When two signs disagree", "@sec Jab do signals alag baat bolein"), t("| Both are present{45} | The answer |", "| Dono saath mein hain{45} | Answer |")]
o += [f"| {a} | {b} |" for a, b, *_ in (both(*x) for x in BOTH)]
s = f.read_text().rstrip("\n")
s = s.split("\n====\n" + FIRST)[0]
f.write_text(s + "\n====\n" + "\n".join(o) + "\n")
