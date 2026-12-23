"""Write the condition sheets of the practice book: python3 practice_conds.py en|hi. It makes <lang>-practice/01c.txt to 08c.txt
from conditions/practice-lists.txt (meaning drills) and conditions/practice-cases.txt (weighing). Run lists.py first."""
import re, sys, pathlib
HERE = pathlib.Path(__file__).parent
C = HERE / "conditions"
L = sys.argv[1]
hi = L == "hi"
rows = lambda f: [[x.strip() for x in l.split("|")] for l in (C / f).read_text().splitlines() if l.strip()]
name = lambda k: f"c{k[:2]}-{k[2:].replace('+', 'p')}"
size = {}
for f in sorted((HERE / L).glob("[0-9][0-9].txt")):
    for l in f.read_text().splitlines():
        if l.startswith("%list "): cur = l.split()[1]; size[cur] = 0
        elif re.match(r"!(if|combo) ", l): size[cur] += 1
sets = {}
for s, ch, keys, n, en, hn in rows("practice-lists.txt"):
    t = f"Iska kya matlab hai: {hn}" if hi else f"What does it mean: {en}"
    sets.setdefault(s, []).append(f"%sheet medium | {ch} | {15 if int(n) < 12 else 18} | {t}\n%drill condmean list={','.join(map(name, keys.split(',')))} n={n} seed={len(sets[s]) + 3 if s in sets else 2}")
cases = {}
for s, ch, pick, opt, ten, thi, en, hn in rows("practice-cases.txt"):
    ids, nos, base = [], [], 0
    for p in pick.split():
        g, r = p.split(":"); k = f"c{int(ch):02d}-{g}"
        ids.append(k); nos += [base + int(x) for x in r.split(",")]; base += size[k]
    opt = re.sub(r"=([\d,]+)", lambda m: "=" + ",".join(str(nos[int(x) - 1]) for x in m[1].split(",")), opt)
    head = f"### {thi if hi else ten}"
    use = f"Chapter {ch} ki condition lists se kaam kijiye." if hi else f"Work with the condition lists of Chapter {ch}."
    table = ("| Condition{42} | Iska matlab | Points{14} |\n" if hi else "| Condition{42} | It means | Points{14} |\n") + "| | | |\n" * len(nos)
    end = "**Client ke liye mera answer:**" if hi else "**My answer for the client:**"
    cases.setdefault(s, []).append((int(ch), f"{head}\n{hn if hi else en} **{use}**\n{table}**Support:** ______ **Pressure:** ______\n{end}\n%blank 2",
                                    f"@@ {head}\n@@ %reading list={','.join(ids)} rows={','.join(map(str, nos))} {opt}".rstrip()))
THEME = {"01": ("Jaimini", "Jaimini"), "02": ("a running sign", "chalta hua sign"), "03": ("Krishnamurti", "Krishnamurti"), "04": ("Nadi", "Nadi"),
         "05": ("Lal Kitab", "Lal Kitab"), "06": ("Vastu", "Vastu"), "07": ("a question", "ek question"), "08": ("small arts", "small arts")}
for s, x in cases.items():
    for i in range(0, len(x), 2):
        part = x[i:i + 2]; chs = ", ".join(str(c) for c in sorted({p[0] for p in part}))
        no = "" if len(x) < 3 else f", part {i // 2 + 1}"
        t = f"Weigh kijiye: {THEME[s][1]}{no}" if hi else f"Weigh the conditions: {THEME[s][0]}{no}"
        do = ("Jo conditions yahan hain unhe likhiye, unke points likhiye, aur Zyada asar, Kam asar ya Cancel ka mark dekhiye. Phir dono sides ka alag total kijiye."
              if hi else "Write the conditions that are present and their points, and look for the marks Stronger, Weaker and Cancelled. Then add each side.")
        sets[s].append(f"%sheet hard | {chs} | {15 * len(part)} | {t}\n{do}\n" + "\n".join(p[1] for p in part) + "\n" + "\n".join(p[2] for p in part))
for s, x in sets.items(): (HERE / f"{L}-practice" / f"{s}c.txt").write_text("\n".join(x) + "\n")
print(len(rows("practice-lists.txt")), "meaning sheets,", len(rows("practice-cases.txt")), "weighing cases")
