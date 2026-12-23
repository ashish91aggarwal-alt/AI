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
name = lambda n: re.search(r"^@ch \d+ \| ([^|]+?) *(\||$)", (H.parent / L / f"{n:02}.txt").read_text(), re.M)[1]


def tables(ch, first):
    """the plain tables of a chapter that are lists of meanings, under small headings"""
    t = (H.parent / L / f"{ch:02}.txt").read_text()
    out = []
    for m in re.finditer(r"^##+ ([^\n]+)\n((?:(?!##)[^\n]*\n)*?)((?:\|[^\n]*\n){6,})", t.split("// conditions start")[0], re.M):
        if m[3].startswith("| " + first):
            out += ["#### " + m[1], m[3].rstrip("\n"), ""]
    return out


o = [FIRST, t("The next pages hold the most important conditions of every chapter. The complete lists, the notes and the books stand in the two volumes.",
              "Agle pages par har chapter ki sabse important conditions hain. Poori lists, notes aur books ke naam dono volumes mein hain."),
     "%steps " + t("Find :: Write every condition that is present in the chart. || Join :: When a special combination is present, do not count its single parts again. || Correct :: A strong planet gives 1 point more of support or 1 point less of pressure. A weak planet does the opposite. || Add :: Add the support and add the pressure. Points with ± count on both sides. || Answer :: When one side is double the other, it is the answer. Otherwise say both, and begin with the bigger side.",
                   "Dhoondhiye :: Kundli mein jo bhi condition hai, use likhiye. || Jodiye :: Special combination ho to uske single parts dobara mat ginye. || Theek kijiye :: Strong planet support mein 1 point jodta hai ya pressure mein 1 point kam karta hai. Weak planet iska ulta karta hai. || Total :: Support jodiye aur pressure jodiye. ± wale points dono sides mein count hote hain. || Answer :: Ek side doosri se double ho to wahi answer hai. Nahi to dono boliye, aur badi side se shuru kijiye."),
     *t(["| Points | What gives them |", "| 1 | An aspect, a natural ruler, a sign, a nakshatra or a transit gives this. |", "| 2 | A planet in the house or two planets together give this. |", "| 3 | The lord of the house of the question gives this. |", "| 4 or 5 | A special combination gives this. |"],
        ["| Points | Yeh kisse milte hain |", "| 1 | Yeh nazar, natural ruler, sign, nakshatra ya transit se milta hai. |", "| 2 | Yeh house ke planet ya do planets ke saath hone se milte hain. |", "| 3 | Yeh question ke house ke lord se milte hain. |", "| 4 ya 5 | Yeh special combination se milte hain. |"]),
     t("!remember Two different planets do not cancel each other. Each one gives its result in its own dasha. With fewer than 3 points in all, the chart shows too little for an answer.",
       "!remember Do alag planets ek doosre ko cancel nahi karte. Har ek apni dasha mein apna result deta hai. Total 3 points se kam ho to kundli answer ke liye bahut kam batati hai.")]
o[1] = t("After this page every chapter of the two volumes has its own part, always in the same order: conditions with meaning and points, special combinations, combined results, common mistakes and points to remember. The notes and the books stand in the full lesson.",
         "Is page ke baad dono volumes ke har chapter ka apna part hai, hamesha isi order mein: conditions matlab aur points ke saath, special combinations, combined results, common mistakes aur yaad rakhne wale points. Notes aur books ke naam poore lesson mein hain.")
for c in range(1, 47):
    o += (["===="] if c == 1 else []) + ["@sec " + name(c)]
    if c in (22, 23):
        o += (["### " + t("Conditions and their meaning", "Conditions aur unka matlab")] if c == 22 else []) + tables(c, "Sign" if c == 22 else t("Pair", "Pair"))
    o.append(f"%guide ch={c}")
s = f.read_text().rstrip("\n")
s = s.split("\n====\n" + FIRST)[0]
f.write_text(s + "\n====\n" + "\n".join(o) + "\n")
