"""Old (part 3, commit a4f3a2a) against new (part 4) occupation verdicts on the same 150 unseen charts (seed 77).

  git worktree add /tmp/old a4f3a2a
  python3 tools/part4_old_vs_new.py /tmp/old/tarot-talk/astro-engine
Writes data/public/work_profile_old_vs_new.json (aggregates only)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "engine"))
ON, N = "2026-12-19", 150
OLD = r'''
import sys, json
sys.path.insert(0, sys.argv[1] + "/engine"); sys.path.insert(0, sys.argv[1] + "/tools")
from random_charts import chart
import career_fit as CF
print(json.dumps([{w["key"]: w["verdict"] for w in CF.career_fit(chart(i, seed=77), "%s")["work"]} for i in range(%d)]))
''' % (ON, N)

if __name__ == "__main__":
    old = json.loads(subprocess.run([sys.executable, "-c", OLD, sys.argv[1]], capture_output=True, text=True, check=True).stdout)
    from random_charts import chart
    import work_profile as WP
    from work_ontology import canonical
    same = flips = tot = 0
    for i, ob in enumerate(old):
        A, info, _ = WP.families(chart(i, seed=77), ON)
        r = WP.read(A, info)["occupations"]
        for k, v in ob.items():
            n = r[canonical(k)]["verdict"]
            tot += 1; same += v == n; flips += {v, n} == {"good", "avoid"}
    out = {"charts": N, "seed": 77, "pairs": tot, "same_verdict": round(same / tot, 3), "good_avoid_flips": round(flips / tot, 3),
           "old": "commit a4f3a2a (part 3, formula .10)", "new": WP.VERSION}
    json.dump(out, open(os.path.join(HERE, "..", "data", "public", "work_profile_old_vs_new.json"), "w"), indent=1)
    print(out)
