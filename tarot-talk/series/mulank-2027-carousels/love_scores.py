"""2027 Love Meter scores for every Mulank + Bhagyank pair. Method: see LOVE_METER.md."""
import json
YEAR = 2  # 2027 -> 2+0+2+7 = 11 -> 2 (Moon): a year of feelings, bonding, partnership
# love nature of each number's planet (1 Sun .. 9 Mars), out of 10
NATURE = {1: 5, 2: 8, 3: 6, 4: 4, 5: 6, 6: 9, 7: 4, 8: 3, 9: 6}
# planet friendships, same table as kundli-report/src/numero.js (classical + Cheiro 1-4, 2-7)
REL = {1: ([2, 3, 4, 9], [6, 8]), 2: ([1, 5, 7], []), 3: ([1, 2, 9], [5, 6]), 4: ([1, 5, 6, 8], [2, 9]),
       5: ([1, 6], [2]), 6: ([5, 8], [1, 2]), 7: ([2, 3, 9], []), 8: ([5, 6, 4], [1, 2, 9]), 9: ([1, 2, 3, 7], [5])}
def rel(a, b):
    if a == b: return "same"
    en = b in REL[a][1] or a in REL[b][1]; fr = b in REL[a][0] or a in REL[b][0]
    return "enemy" if en else "friend" if fr else "neutral"
YEAR_BONUS = {"same": 2, "friend": 1, "neutral": 0, "enemy": -1}
PAIR_BONUS = {"same": 0, "friend": 1, "neutral": 0, "enemy": -1}
def num_score(n): return NATURE[n] + YEAR_BONUS[rel(n, YEAR)]
def love(m, b):
    raw = (num_score(m) + num_score(b)) / 2 + PAIR_BONUS[rel(m, b)]
    return max(1, min(10, int(raw + 0.5)))
def band(s):
    return "Very High" if s >= 9 else "High" if s >= 7 else "Medium" if s >= 5 else "Low" if s >= 3 else "Very Low"
TABLE = {m: {b: love(m, b) for b in range(1, 10)} for m in range(1, 10)}
if __name__ == "__main__":
    print(json.dumps({m: num_score(m) for m in range(1, 10)}))
    for m in range(1, 10): print(m, [TABLE[m][b] for b in range(1, 10)])
    from collections import Counter; print(Counter(band(s) for r in TABLE.values() for s in r.values()))
