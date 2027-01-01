"""full_check: 22 rows always, a broken check is visible and stops a report, one fact counts once, clients never see the table."""
import os, re, sys, tempfile
from datetime import datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData
import full_check as F, ask as A, report_pack as R

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

B1, B2 = BirthData(1985, 3, 10, 9, 20, 5.5, 19.07, 72.88), BirthData(1972, 11, 3, 22, 5, 5.5, 28.6, 77.2)
ON, T = "2027-01-01", datetime(2027, 1, 1)

check("list is 22", F.N == 22 and len({k for k, _ in F.CHECKS}) == 22)
for area in F.DM.DOMAINS:
    r = F.run(B1, ON, area)
    check(f"{area} complete", r["complete"] and [c["key"] for c in r["checks"]] == [k for k, _ in F.CHECKS], r["failed"])
    txt = " ".join(c["result"] for c in r["checks"])
    check(f"{area} no fear words", not re.search(r"\b(death|die|dies|kills?)\b", txt, re.I), txt[:200])
r = F.run(B1, ON, "career_job")
by = {c["key"]: c for c in r["checks"]}
check("dispositor", by["dispositor"]["data"]["chain"] == ["Saturn", "Mars"], by["dispositor"])
check("one fact once", sum(r["tally"][k] for k in ("for", "against", "split")) == len({c["rests_on"] for c in r["checks"] if c["lean"]}))
check("events asked for, never guessed", r["needs_input"] and "Needs the person's past events" in by["reality"]["result"])
check("no other person unless given", "other_person" not in r and F.run(B1, ON, "marital_harmony", other=B2)["other_person"]["done"] == 22)
check("clash", F.clash(dict(r, lean=-1), 0.3) and not F.clash(dict(r, lean=1), 0.3) and not F.clash(dict(r, lean=0), 0.3))

# a broken check is shown and the report is refused
keep = F.FN["yogas"]
def boom(x): raise ValueError("x")
F.FN["yogas"] = boom
bad = F.for_report(B1, ON, ("career_job",)); F.FN["yogas"] = keep
check("broken is visible", "yogas" in bad["failed"]["career_job"] and not bad["complete"], bad["failed"])
for x in (bad, None, {}):
    try: F.require(x); check("gate refuses", False, x)
    except SystemExit: pass
good = F.for_report(B1, ON, ("career_job",)); check("gate passes", F.require(good) is good)
with tempfile.TemporaryDirectory() as d:
    s = open(F.write_sheet(good, os.path.join(d, "r.pdf"))).read(); check("sheet has all rows", all(f"| {n} |" in s for _, n in F.CHECKS))

# ask: attached to every chart question; the table only for the astrologer
for q in ("will I get a job", "meri shaadi kab hogi", "sade sati kab hai", "which yogas are in my chart", "namaste"):
    a = A.ask(q, B1, T); check(f"ask '{q}'", a["full_check"]["complete"] and "| Dispositor |" not in a["text"], a["full_check"].get("failed"))
check("astrologer sees it", "| Dispositor |" in A.ask("will I get a job", B1, T, audience="astrologer")["text"])
check("milan reads both charts", "other_person" in list(A.ask("kundli milan", B1, T, partner=B2)["full_check"]["areas"].values())[0])
check("no birth, no check", "full_check" not in A.ask("will I get a job", None, T))

check("yogas_only is the same list", R.pack(B2, T)["yogas"] == R.pack(B2, T, yogas_only=True)["yogas"])
print("FAIL" if fails else "OK", len(fails)); [print(" -", f[:400]) for f in fails]
sys.exit(bool(fails))
