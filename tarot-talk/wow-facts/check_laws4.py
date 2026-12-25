"""Ideas 41-43: laws hidden inside the system itself. Exact arithmetic, no ephemeris.

Run: python check_laws4.py   (writes laws4.json)
"""
import json
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

DASHA = {"Ketu": 7, "Shukra": 20, "Surya": 6, "Chandra": 10, "Mangal": 7,
         "Rahu": 18, "Guru": 16, "Shani": 19, "Budh": 17}
GOOD = {"Chandra", "Budh", "Guru", "Shukra"}  # gentle by nature; a waning Moon or afflicted Budh is counted otherwise
OWNER = ["Mangal", "Shukra", "Budh", "Chandra", "Surya", "Budh",
         "Shukra", "Mangal", "Guru", "Shani", "Shani", "Guru"]
WEEK = ["Surya", "Chandra", "Mangal", "Budh", "Guru", "Shukra", "Shani"]
SURYA_YANTRA = [[6, 1, 8], [7, 5, 3], [2, 9, 4]]


def split(items):
    items = list(items)
    good = sum(w for p, w in items if p in GOOD)
    return [good, sum(w for _, w in items) - good]


def good_share(depth):
    """Share of gentle grahas inside each period chain of this depth; one value means it never varies."""
    out = set()
    for chain in product(DASHA, repeat=depth):
        length = F(1)
        for p in chain:
            length *= F(DASHA[p], 120)
        out.add(sum(length * F(DASHA[p], 120) for p in GOOD) / length)
    return sorted(map(str, out))


def lines(sq):
    return [sum(r) for r in sq] + [sum(c) for c in zip(*sq)] + [sum(sq[i][i] for i in range(3)), sum(sq[i][2 - i] for i in range(3))]


def main():
    sub = {(a, b): F(DASHA[a] * DASHA[b], 120) for a, b in product(DASHA, repeat=2)}
    pairs = list(combinations(DASHA, 2))
    order = WEEK + ["Rahu", "Ketu"]
    yantra = {p: sorted(set(lines([[c + k for c in r] for r in SURYA_YANTRA]))) for k, p in enumerate(order)}
    out = {
        "good_vs_hard": {
            "dasha years of 120": split(DASHA.items()),
            "signs owned": split((p, 1) for p in OWNER),
            "navamsas of 108": split((OWNER[i % 12], 1) for i in range(108)),
            "weekdays": split((p, 1) for p in WEEK),
            "counter-examples": {"grahas": split((p, 1) for p in DASHA), "nakshatras ruled": split((p, 3) for p in DASHA)},
            "share inside every mahadasha, antardasha, pratyantar": [good_share(d) for d in (1, 2, 3)],
            "gentle years inside each mahadasha": {p: round(float(sum(sub[p, g] for g in GOOD)), 2) for p in DASHA},
        },
        "exchange": {"pairs": len(pairs), "equal pairs": sum(sub[a, b] == sub[b, a] for a, b in pairs),
                     "Shani-Shukra years": float(sub["Shani", "Shukra"]), "Rahu-Guru years": float(sub["Rahu", "Guru"]),
                     "Shani-Rahu years": float(sub["Shani", "Rahu"])},
        "yantra line sums": yantra,
    }
    (Path(__file__).parent / "laws4.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
