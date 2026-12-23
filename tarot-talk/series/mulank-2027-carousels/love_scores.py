"""2027 Love Meter scores for every Mulank + Bhagyank pair (v2, after 3 reviews). Method: see LOVE_METER.md."""
import json, os, re
YEAR = 2  # 2027 -> 2+0+2+7 = 11 -> 2 (Moon): the year's mood is feelings and bonding
# love weight of each number's planet (karaka view: Venus love, Moon feelings, Jupiter marriage), out of 10
NATURE = {1: 5, 2: 7, 3: 7, 4: 5, 5: 6, 6: 9, 7: 4, 8: 4, 9: 6}
# planet friendships: read straight from the engine's numerology table (kundli-report/src/numero.js NUM_REL), so it cannot drift
_js = open(os.path.join(os.path.dirname(__file__), "..", "..", "kundli-report", "src", "numero.js")).read()
REL = {int(k): ([int(x) for x in f.split(",") if x.strip()], [int(x) for x in e.split(",") if x.strip()])
       for k, f, e in re.findall(r"(\d): \{ f: \[([\d, ]*)\], e: \[([\d, ]*)\] \}", _js)}
assert len(REL) == 9, "NUM_REL not found in numero.js"
def rel(a, b):
    """Enemy only when BOTH sides are hostile (one-sided dislike = neutral, as the Moon itself has no enemies); friend when one lists the other and neither is hostile."""
    if a == b: return "same"
    ha, hb = b in REL[a][1], a in REL[b][1]; fa, fb = b in REL[a][0], a in REL[b][0]
    if ha and hb: return "enemy"
    if (fa or fb) and not (ha or hb): return "friend"
    return "neutral"
YEAR_FIT = {"same": 1, "friend": 1, "neutral": 0, "enemy": -1}
PAIR_FIT = {"same": 0, "friend": 1, "neutral": 0, "enemy": -1}
def num_score(n): return NATURE[n] + YEAR_FIT[rel(n, YEAR)]
def love(m, b):
    raw = (num_score(m) + num_score(b)) / 2 + PAIR_FIT[rel(m, b)]
    return max(3, min(10, int(raw + 0.5)))   # floor 3: no "no love" verdicts (no-fear rule)
def band(s):
    return "Very High" if s >= 9 else "High" if s >= 7 else "Medium" if s >= 5 else "Low"
TABLE = {m: {b: love(m, b) for b in range(1, 10)} for m in range(1, 10)}
if __name__ == "__main__":
    print({m: (num_score(m), rel(m, YEAR)) for m in range(1, 10)})
    for m in range(1, 10): print(m, [TABLE[m][b] for b in range(1, 10)])
    from collections import Counter; print(Counter(band(s) for r in TABLE.values() for s in r.values()))
