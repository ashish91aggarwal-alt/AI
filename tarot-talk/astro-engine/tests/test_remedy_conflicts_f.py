"""
Batch F (13 Dec 2026): conflict checks on the REAL client output (problem_reading.reading), not only on the
balance table. Every remedy line that names a planet must agree with that planet's balance decision.
Run: python3 tests/test_remedy_conflicts_f.py   (N_CHARTS env var, default 30)
"""
import os, re, sys, random, json
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine"), os.path.join(HERE, "..", "rules")]
from chart import BirthData
import problem_reading as PR

N = int(os.environ.get("N_CHARTS", "30"))
AREAS = [["money_income", "debt_loans"], ["career_job"], ["marriage_timing"], ["health_physical"], ["children_conception"], ["business"], ["property_home"], ["legal_disputes"], ["mental_health"], ["marital_harmony", "in_laws"]]
import remedy_audit as _RA
GIVE = _RA.GIVE  # shared patterns (batch F round 2)
_OLD_GIVE = re.compile(r"\b(donat\w*|daan|give away|giving away)\b", re.I)
BUILD_OBJ = _RA.KEEP
_OLD_BUILD = re.compile(r"\b(wear\w*|rudraksha|yantra|keep (a|an|the)? ?\w+ (in|on) the (north|south|east|west)|colour|color)\b", re.I)
FAST = _RA.FAST
_OLD_FAST = re.compile(r"\b(fast\w*|vrat|upvas)\b", re.I)
fails, checked = [], 0


def walk(o, path=""):
    if isinstance(o, dict):
        if isinstance(o.get("text"), str):
            yield path, o
        for k, v in o.items():
            if k in ("held_back", "why_not", "no_daan", "research", "note", "guide", "chart_faults", "tried"):
                continue                    # explanations of what is left out, never advice
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")


random.seed(13)
for n in range(N):
    b = BirthData(random.randint(1950, 2008), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23),
                  random.randint(0, 59), 5.5, random.uniform(8, 32), random.uniform(70, 90))
    keys = [k for k in random.choice(AREAS) if k in __import__("domain_model").DOMAINS] or ["career_job"]
    health = random.random() < 0.4
    profile = {"debt": "yes" if "debt_loans" in keys else "no"}
    if health:
        profile["health"] = random.choice(["diabetes", "pregnant", "on medicine"])
    r = PR.reading(b, keys, datetime(2026, 12, 13), None, "", profile)
    bal = r["balance"]
    # faults: a planet card's daan only for a calmed planet
    for c in r["faults"]:
        d = c.get("balance") or bal.get(c.get("planet")) or {}
        if c.get("daan") and d and d.get("action") != "calm" and c["planet"] in _RA._planet_items(c["daan"].lower()):   # service is fine; the planet's own things are not
            fails.append(f"chart {n} {c['planet']}: fault card gives daan while action is {d.get('action')}")
    lk = 0
    for path, x in walk({k: r[k] for k in ("start_with", "areas", "life_plan", "must")}):
        p = x.get("planet"); d = bal.get(p) if p else None; t = x["text"]; checked += 1
        if ".lal_kitab[" in path:
            lk += 1
        if not d:
            continue
        if (x.get("kind") == "devotional" or x.get("dim") == "worship") and not d["prayer_ok"] and "optional" not in path:
            fails.append(f"chart {n} {p} {path}: prayer shown though prayer_ok is False: {t[:60]}")
        if GIVE.search(t) and d["action"] != "calm" and x.get("direction") != "strengthen":
            fails.append(f"chart {n} {p} {path}: giving away {p}'s things while action is {d['action']}: {t[:60]}")
        if x.get("direction") == "strengthen" and d["action"] == "calm":
            fails.append(f"chart {n} {p} {path}: strengthening line for a calmed planet: {t[:60]}")
        if BUILD_OBJ.search(t) and d["action"] == "calm" and x.get("direction") != "calm":
            fails.append(f"chart {n} {p} {path}: object/colour that builds up a calmed planet: {t[:60]}")
    if health:
        for path, x in walk(r["start_with"]):
            if FAST.search(x["text"]) and "doctor" not in x["text"].lower():
                fails.append(f"chart {n} ({profile['health']}): fasting advised without a doctor note: {x['text'][:60]}")
    if lk > 3:
        fails.append(f"chart {n}: {lk} Lal Kitab lines in one reading (rule: few at a time)")

print(f"checked {checked} remedy lines on {N} charts")
if fails:
    from collections import Counter
    kinds = Counter(re.sub(r"chart \d+ ", "", f).split(":")[0].split(" ")[-1] for f in fails)
    print("FAIL", len(fails)); [print(" ", f) for f in fails[:25]]
    sys.exit(1)
print("PASS: every remedy line agrees with its planet's balance decision")


# batch F re-review: both conflict tests share remedy_audit's patterns, and readings with excess text are included
import remedy_audit as RA
random.seed(41); more = []
TEXTS = ["I get angry very fast and I took loans", "I love shopping, perfume and sweets", "I overthink and gossip", "I am a workaholic and stingy", ""]
for n in range(int(os.environ.get("N_CHARTS", "30")) // 2):
    b = BirthData(random.randint(1950, 2008), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23), random.randint(0, 59), 5.5, random.uniform(8, 32), random.uniform(70, 90))
    r = PR.reading(b, AREAS[n % len(AREAS)], datetime(2026, 12, 13), None, TEXTS[n % len(TEXTS)])
    more += [f"chart {n}: {v}" for v in RA.audit(r)]
    more += [f"chart {n}: empty area {a['key']}" for a in r["areas"] if a.get("jyotish") is not None and not a["jyotish"].get("remedies")]
if more:
    print("FAIL shared audit", len(more)); [print(" ", v) for v in more[:20]]; sys.exit(1)
print("PASS shared audit with excess texts; no empty area")

# round 3 regression: the reviewer's seeds 313 and 4242 (empty area after A5, Ketu dog line, children-only duplicate)
REG_AREAS = [["money_income"], ["debt_loans"], ["legal_disputes"], ["marital_harmony"], ["children_conception"], ["career_job"],
             ["money_income", "debt_loans", "legal_disputes"], ["marital_harmony", "children_conception", "career_job"]]
REG_TEXTS = ["I over-shop and love perfume", "I get angry very fast and I took loans", ""]
reg = []
for seed in (313, 4242):
    random.seed(seed)
    for n in range(int(os.environ.get("N_REG", "40"))):
        b = BirthData(random.randint(1955, 2005), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23), random.randint(0, 59), 5.5, random.uniform(10, 30), random.uniform(72, 88))
        k = REG_AREAS[n % len(REG_AREAS)]; tx = REG_TEXTS[n % len(REG_TEXTS)]
        r = PR.reading(b, k, datetime(2026, 12, 13), random.choice(["male", "female", None]), tx)
        reg += [f"seed {seed} reading {n}: {v}" for v in RA.audit(r)]
if reg:
    print("FAIL regression", len(reg)); [print(" ", v) for v in reg[:20]]; sys.exit(1)
print("PASS regression seeds 313 and 4242")
