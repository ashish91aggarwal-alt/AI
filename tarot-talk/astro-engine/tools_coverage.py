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
from factors import IN_REPORT, NOT_IN_REPORT_ON_PURPOSE
built = [f for f in FACTORS if f["status"] == "built"]
L += ["", "## Reaches the client kundli report", "",
      f"{sum(f['id'] in IN_REPORT for f in built)} of {len(built)} built factors reach the report; "
      f"{sum(f['id'] in NOT_IN_REPORT_ON_PURPOSE for f in built)} are kept out on purpose; "
      f"{sum(f['id'] not in IN_REPORT and f['id'] not in NOT_IN_REPORT_ON_PURPOSE for f in built)} have no decision.", ""]
for f in built:
    if f["id"] in NOT_IN_REPORT_ON_PURPOSE:
        L.append(f"- kept out: {f['name']} ({NOT_IN_REPORT_ON_PURPOSE[f['id']]})")
open("COVERAGE_MAP.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[:12]))
