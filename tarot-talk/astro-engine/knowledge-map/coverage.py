"""Honest coverage: chapters whose rules are in the engine / all chapters of the corpus.
python3 coverage.py            -> totals by branch and the next chapters the daily run should read"""
import json, os
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus.json")))
tot = rd = 0; by = {}
for t in D["texts"]:
    n, r = t["chapters"], len(t["read"]); tot += n; rd += r
    b = by.setdefault(t["branch"], [0, 0]); b[0] += r; b[1] += n
print("Corpus coverage: %d of %d chapters (%.0f%%) across %d texts" % (rd, tot, 100 * rd / tot, len(D["texts"])))
for k, (r, n) in sorted(by.items(), key=lambda x: x[1][0] / x[1][1]):
    print("  %-9s %3d / %4d  %3.0f%%" % (k, r, n, 100 * r / n))
def queue(k=5):
    out = []
    for t in sorted(D["texts"], key=lambda t: (t["priority"], len(t["read"]) / t["chapters"])):
        first = t.get("first", 1)
        for c in t.get("order", []) + list(range(first, first + t["chapters"])):
            if c not in t["read"]:
                out.append((t["text"], c)); break
    return out[:k]
print("Next to read:"); [print("  -", a, "ch.", c) for a, c in queue()]
