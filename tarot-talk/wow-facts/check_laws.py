"""Proves the 337-class facts: exact laws that hold for every kundli, with no exceptions and no sampling.

Run: /tmp/venv/bin/python tarot-talk/wow-facts/check_laws.py     (venv setup is in check_facts.py; writes laws.json)
"""
import json, os, sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
from av_reduced import AV_BPHS
from chart import DASHA_ORDER, DASHA_YEARS, EXALT, SIGNS
from strength import AV

GIVERS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Lagna"]


def ashtakavarga_laws(tables):
    received = {p: sum(len(v) for v in t.values()) for p, t in tables.items()}
    given = {g: sum(len(tables[p][g]) for p in tables) for g in GIVERS}
    good, cells = sum(received.values()), len(tables) * len(GIVERS) * 12
    # Points a giver sends to the sign at each distance; the sum of the extremes bounds every possible chart.
    by_distance = {g: [sum(d in tables[p][g] for p in tables) for d in range(1, 13)] for g in GIVERS}
    return {"cells": cells, "good": good, "bad": cells - good, "good_minus_bad": 2 * good - cells,
            "received_by_planet": received, "given_by": given,
            "no_sign_can_be_below": sum(min(v) for v in by_distance.values()),
            "no_sign_can_be_above": sum(max(v) for v in by_distance.values()), "most_possible": 7 * 8}


def swaps():
    fall = {p: (s + 6) % 12 for p, s in EXALT.items()}
    return [{"sign": SIGNS[EXALT[p]], "highest": p, "lowest": q}
            for p in EXALT for q in EXALT if EXALT[p] == fall[q] and not {p, q} & {"Rahu", "Ketu"}]


def birth_date_nine():
    """Digits of DDMMYYYY rearranged, larger minus smaller: always divisible by 9 (checked for 1930 to 2026)."""
    d, tested, bad, zero = date(1930, 1, 1), 0, 0, 0
    while d <= date(2026, 12, 31):
        s = d.strftime("%d%m%Y")
        for t in (s[::-1], "".join(sorted(s)), "".join(sorted(s, reverse=True)), s[2:] + s[:2]):
            diff = abs(int(s) - int(t)); tested += 1; zero += diff == 0; bad += diff % 9 != 0
        d += timedelta(days=1)
    return {"tested": tested, "not_divisible_by_9": bad, "difference_zero": zero}


def main():
    out = {"ashtakavarga_brihat_jataka": ashtakavarga_laws(AV),
           "ashtakavarga_bphs": ashtakavarga_laws({**AV, **AV_BPHS}),
           "exaltation_swaps": swaps(),
           "dasha": {"order": DASHA_ORDER, "years": DASHA_YEARS, "total": sum(DASHA_YEARS.values())},
           "padas": {"27 nakshatras x 4": 27 * 4, "12 signs x 9 navamsas": 12 * 9},
           "birth_date_nine": birth_date_nine()}
    json.dump(out, open(os.path.join(HERE, "laws.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
