"""Writes COVERAGE_MAP.md from rules/factors.py"""
import sys
sys.path.insert(0, "rules")
from factors import FACTORS, coverage
ORDER = ["built", "partial", "next", "later", "needs_book", "not_computable", "outside_astrology"]
st, sc = coverage()
L = ["# Coverage map: everything that can affect a person", "",
     f"Total factors: {len(FACTORS)}. " + ", ".join(f"{k}: {st.get(k,0)}" for k in ORDER), "",
     "By time scale:"]
for s in ["life", "year", "month", "day", "hour", "moment"]:
    c = sc.get(s, {})
    L.append(f"- {s}: " + ", ".join(f"{k} {c[k]}" for k in ORDER if c.get(k)))
for status in ORDER:
    L += ["", f"## {status}"]
    for f in FACTORS:
        if f["status"] == status:
            note = f" — {f['note']}" if f["note"] else ""
            L.append(f"- {f['name']} / {f['name_hi']} [{', '.join(f['scope'])}] ({f['source']}; needs {f['needs']}){note}")
open("COVERAGE_MAP.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[:12]))
