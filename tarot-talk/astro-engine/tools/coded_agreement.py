"""Part 6 check: where a work verse has BOTH an exact-parser condition (engine/work_verses.py) and a coded condition
(rules/coded, engine/coded_eval.py), how often do the two agree on random charts? Disagreement marks verses where one
of the two readings is wrong; the list goes to the classical reviewer. Seeded random charts only (no real person).
    python3 tools/coded_agreement.py [n_charts]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine"), HERE]
import coded_eval as CE, birth_facts as BF
from evidence import ChartFacts
from work_verses import fires
from random_charts import chart

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
E = json.load(open(os.path.join(HERE, "..", "rules", "work_evidence.json")))
C = CE.coded()
pairs = {}
for t, v in E["evidence"].items():
    for e in v["class1"]:
        a = e.get("atoms")
        if a and a[0] not in ("coded", "facts", "livelihood_planet") and C.get(e["src"], {}).get("domain") == "natal" and C[e["src"]].get("cond"):
            pairs[(e["src"], json.dumps(a))] = e
print(len(pairs), "verses with both readings")
agree, dis = {k: 0 for k in pairs}, {k: [] for k in pairs}
fired = {k: 0 for k in pairs}; seen_n = {k: 0 for k in pairs}
for i in range(N):
    b = chart(i, 61)
    try:
        cf = ChartFacts(b, "in10")
    except Exception:
        continue
    fc, _ = BF.full_chart(b)
    for k, e in pairs.items():
        x, y = fires(cf, e["atoms"]), CE.evaluate(C[e["src"]], chart=fc)
        if y is None:
            continue
        seen_n[k] += 1
        fired[k] += bool(y)
        if bool(x) == bool(y):
            agree[k] += 1
        else:
            dis[k].append((i, bool(x), bool(y)))
tot_a = sum(agree.values()); tot_d = sum(len(v) for v in dis.values())
print(f"chart-verse readings: agree {tot_a}, disagree {tot_d}, rate {tot_a / max(1, tot_a + tot_d):.3f}")
bad = sorted(((len(dis[k]), k) for k in pairs if dis[k]), reverse=True)
out = []
for n, k in bad:
    e = pairs[k]
    out.append({"src": e["src"], "ref": e.get("ref"), "words": e["words"], "parser_condition": e["condition"],
                "coded": C[e["src"]]["cond"], "disagree": n, "agree": agree[k]})
print(len(bad), "verses disagree at least once")
nontriv = sum(1 for k in pairs if 0 < fired[k] < seen_n[k])
print(f"{nontriv} of {len(pairs)} verses fire on some but not all charts (the rest agree trivially: never or always true)")
print("this is a consistency check of two code paths reading the same verse, NOT a validation of the interpretation")
for o in out[:25]:
    print(o["disagree"], o["ref"], "|", o["parser_condition"], "|", json.dumps(o["coded"])[:160])
json.dump({"n_charts": N, "verses": len(pairs), "nontrivial": nontriv, "agree": tot_a, "disagree": tot_d, "disagreeing": out},
          open("/tmp/p6/coded_agreement.json", "w"), indent=1)
