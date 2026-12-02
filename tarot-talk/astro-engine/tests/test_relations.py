"""Invariants for the relationship graph, chains, network and pair view."""
import os, random, sys
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData, SIGN_LORD, OWN
from analysis import analyse
from relations import POS_PAIR, NINE

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

# positional pairs symmetric: if B is d from A, A is (14-d)%12 from B
for d in range(1, 13):
    back = (14 - d) % 12 or 12
    check("pos symmetric", POS_PAIR[d][1] == POS_PAIR[back][1], (d, back))

random.seed(5)
wars = 0
for n in range(120):
    b = BirthData(random.randint(1950, 2020), random.randint(1, 12), random.randint(1, 28),
                  random.randint(0, 23), random.randint(0, 59), 5.5,
                  random.uniform(8, 34), random.uniform(68, 96))
    r = analyse(b, on="2026-12-02")
    R, P = r["relations"], r["planets"]
    sign = {p: ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio",
                "Sagittarius","Capricorn","Aquarius","Pisces"].index(P[p]["sign"]) for p in NINE}
    asp = {(e["a"], e["b"]) for e in R["edges"] if e["type"] == "aspect"}
    for e in R["edges"]:
        t = e["type"]
        if t == "mutual_aspect":
            check("mutual aspect both ways", (e["a"], e["b"]) in asp and (e["b"], e["a"]) in asp, e)
        if t.startswith("exchange"):
            check("exchange real", sign[e["a"]] in OWN[e["b"]] and sign[e["b"]] in OWN[e["a"]], e)
        if t == "dispositor":
            check("dispositor = sign lord", SIGN_LORD[sign[e["b"]]] == e["a"], e)
        if t == "conjunction":
            check("conjunction same sign", sign[e["a"]] == sign[e["b"]], e)
        if t == "graha_yuddha":
            wars += 1
            check("war loser weakened",
                  any("planetary war" in x for x in P[e["detail"]["loser"]]["strength_notes"]), e)
    for p, c in R["dispositor_chains"].items():
        check("chain ends in loop", c["path"][-1] in c["ends_in"] or
              SIGN_LORD[sign[c["path"][-1]]] in c["ends_in"], c)
        check("chain length <= 9", len(c["path"]) <= 9, c)
    for f in R["final_dispositors"]:
        check("final dispositor in own sign", sign[f] in OWN[f], f)
    check("network converges", r["network"]["spectral_radius"] < 1, r["network"])
    for d in r["planet_pairs"]:
        check("bond >= 0", d["bond"] >= 0, d)
        if set(d["pair"]) == {"Rahu", "Ketu"}:   # only star-lord links are real
            check("no Rahu-Ketu aspect link", all("star_lord" in l for l in d["links"]), d)
    for p, d in P.items():
        if d["F"]:
            check("direction never flips", (d["E"] > 0) == (d["F"] > 0), (p, d["F"], d["E"]))
    check("6 axes", len(r["axes"]) == 6)
print(f"charts: 120, planetary wars seen: {wars}")
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:20]: print(" -", f)
sys.exit(1 if fails else 0)
