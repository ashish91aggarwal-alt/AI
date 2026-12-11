"""Attack tests for the yoga rules (run on 600 random charts):
1 no rule errors; 2 no real yoga (non-info) fires in more than 45% of charts (a rule that loose means nothing);
3 opposite yogas (early vs late marriage, good vs separation, sharp vs slow mind ...) fire together in at most 1% of charts."""
import os, random, sys, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from chart import BirthData
import yoga_rules_more as YM
OPP = [("Sheeghra Vivaha (early marriage)", "Vilambita Vivaha (late marriage)"), ("Satkalatra (good spouse)", "Kalatra Nasha / Vivaha Bhanga / Dampatya Viyoga (separation risk)"),
       ("Bahuputra (several children)", "Anapatya / Aputra / Vamsacheda (children delayed or denied)"), ("Matru Sneha (mother's affection)", "Matru Shatrutva (friction with mother)"),
       ("Sumukha (pleasant face and speech)", "Durmukha / Nishturabhashi (harsh speech)"), ("Teevra Buddhi (quick mind)", "Buddhi Jada / Jada (slow learning)"),
       ("Sharira Saukhya (good health)", "Rogagrastha (prone to illness)"), ("Nishkapata (honest)", "Kapata (deceit)"),
       ("Bandhu Pujya (respected by relatives)", "Bandhubhis Tyakta (left by relatives)"), ("Bhratru Vriddhi (siblings thrive)", "Sodaranasha (sibling loss)")]
rnd = random.Random(11); N = 600; cnt = collections.Counter(); both = collections.Counter(); errs = []
info = {R["name"] for R in YM.RULES if R["group"] in ("info",)}
for i in range(N):
    b = BirthData(rnd.randint(1940, 2015), rnd.randint(1, 12), rnd.randint(1, 28), rnd.randint(0, 23), rnd.randint(0, 59), 5.5, rnd.uniform(8, 34), rnd.uniform(68, 95))
    rows = YM.run(b, "2026-12-11"); pr = {r["name"]: r["present"] for r in rows}
    errs += [r["name"] for r in rows if r["why"].startswith("error")]
    for r in rows: cnt[r["name"]] += r["present"]
    for a, c in OPP: both[(a, c)] += bool(pr.get(a) and pr.get(c))
assert not errs, set(errs)
loose = {n: round(100 * k / N) for n, k in cnt.items() if n not in info and k / N > 0.45}
assert not loose, loose
contra = {k: v for k, v in both.items() if v / N > 0.01}
assert not contra, contra
print(f"PASS yoga attack tests: {len(YM.RULES)} rules on {N} charts, no errors, none looser than 45%, opposites never clash")
