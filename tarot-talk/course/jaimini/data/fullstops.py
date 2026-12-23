"""Tidy the tables of one language folder: a table cell of four or more words is a sentence and needs a full stop,
and a column that has full stops has them in every cell (numbers, single words and cells with | markup are left alone)."""
import glob, re, sys
def words(c): return len([w for w in re.split(r"\s+", c) if re.search("[A-Za-z]", w)])
for path in sorted(glob.glob(sys.argv[1] + "/*.txt")):
    lines = open(path).read().split("\n"); out = []; i = 0; n = 0
    while i < len(lines):
        if not lines[i].startswith("|"): out.append(lines[i]); i += 1; continue
        j = i
        while j < len(lines) and lines[j].startswith("|"): j += 1
        rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines[i:j]]
        for k in range(1, len(rows[0])):
            col = [r[k] if k < len(r) else "" for r in rows[1:]]
            need = any(words(c) >= 4 or re.search(r"[.?!]\**$", c) for c in col)
            for r in rows[1:]:
                if need and k < len(r) and words(r[k]) >= 1 and not re.search(r'[.?!:…]["”]?\**$', r[k]): r[k] += "."; n += 1
        out += ["| " + " | ".join(r) + " |" for r in rows]; i = j
    if n: open(path, "w").write("\n".join(out)); print(path, n)
