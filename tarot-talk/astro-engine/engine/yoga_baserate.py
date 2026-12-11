"""How common is each yoga? Runs every rule on N random charts (1940-2015, India) and writes rules/yoga_base_rates.json.
A yoga present in most charts says little on its own; reports show the rate and scoring weights rare yogas more."""
import json, os, random, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from chart import BirthData
import yoga_rules_more as YM

OUT = os.path.join(os.path.dirname(__file__), "..", "rules", "yoga_base_rates.json")


def compute(n=2000, seed=42):
    rnd = random.Random(seed); cnt = collections.Counter(); errs = collections.Counter()
    for _ in range(n):
        b = BirthData(rnd.randint(1940, 2015), rnd.randint(1, 12), rnd.randint(1, 28), rnd.randint(0, 23), rnd.randint(0, 59), 5.5, rnd.uniform(8, 34), rnd.uniform(68, 95))
        for r in YM.run(b, "2026-12-11"):
            cnt[r["name"]] += r["present"]; errs[r["name"]] += r["why"].startswith("error")
    names = {R["name"] for R in YM.RULES}
    return {"charts": n, "rates": {k: round(100 * cnt[k] / n, 1) for k in sorted(names)}, "errors": {k: v for k, v in errs.items() if v}}


def rate(name):
    try: return json.load(open(OUT))["rates"].get(name)
    except Exception: return None


if __name__ == "__main__":
    d = compute(int(sys.argv[1]) if len(sys.argv) > 1 else 2000)
    json.dump(d, open(OUT, "w"), indent=1)
    common = {k: v for k, v in d["rates"].items() if v > 45}
    print("rules", len(d["rates"]), "| errors", d["errors"], "| common (>45%)", len(common), "| never seen", [k for k, v in d["rates"].items() if v == 0])
