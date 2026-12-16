"""KP timing (engine/kp_timing.py), Tajika depth (engine/tajika_more.py), Jaimini sign-dasha votes
(engine/jaimini_score.py) and ashtakavarga reductions (engine/av_reduced.py). Fictional charts only.
python3 tests/test_timing_depth.py"""
import os, re, sys
from datetime import datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData, SIGNS
import kp as KP, kp_timing as KT, tajika_more as TM, jaimini_score as JS, av_reduced as AR, summary_engine as SE
from classical import trikona_shodhana, ekadhipatya_shodhana

fails = []
CHARTS = [BirthData(1990, 3, 21, 5, 10, 5.5, 28.61, 77.21), BirthData(1984, 8, 9, 23, 40, 5.5, 19.07, 72.88)]
START = datetime(2026, 12, 16)
FEAR = re.compile(r"death|die|dies|mrityu|maraka|fatal|danger|doom|disaster|accident", re.I)

# 1 KP windows: inside the range, lords signify, deny-leaning dasha lords skipped, ranked, tentative, variant runs
for b in CHARTS:
    for ev in KP.EVENTS:
        for var in (None, "kp_reader"):
            r = KT.kp_windows(b, ev, START, 10, variant=var)
            R = r["lord_ratings"]
            for w in r["windows"]:
                if not (r["from"] <= w["start"] <= w["end"] <= r["to"]): fails.append(f"{ev}: window outside range {w}")
                if R[w["bhukti"]]["status"] != "signifies" or any(R[a]["status"] != "signifies" for a in w["antara"]):
                    fails.append(f"{ev}: non-signifying lord in window")
                if R[w["dasha"]]["status"] == "deny": fails.append(f"{ev}: deny dasha lord")
                if not w["tentative"]: fails.append("window not tentative")
            for l in r["lines"]:
                if ev in KT.ASTROLOGER_ONLY and (l["client_ok"] or not l["en"].startswith("[astrologer only]")):
                    fails.append(f"{ev}: client timing line for an astrologer-only event")
                if "tentative" not in l["en"] or FEAR.search(l["en"]): fails.append(f"{ev}: line wording {l['en']}")
            if var == "kp_reader" and ev in KP.EVENTS_READER and r["deny_houses"] != sorted(KP.EVENTS_READER[ev][2]):
                fails.append(f"{ev}: kp_reader variant not used")
# 2 ruling planets: 7 core slots, weekday lord switches at sunrise (16 Dec 2026 is a Wednesday)
rp = KT.ruling_planets(datetime(2026, 12, 16, 12, 0), 28.61, 77.21)
if rp["ruling"]["day_lord"] != "Mercury": fails.append(f"day lord {rp['ruling']['day_lord']}")
if KT.ruling_planets(datetime(2026, 12, 16, 3, 0), 28.61, 77.21)["ruling"]["day_lord"] != "Mars": fails.append("pre-sunrise day lord")
if len(rp["ruling"]) != 7 or not set(rp["set"]) >= set(rp["ruling"].values()): fails.append("ruling set incomplete")
chk = KT.rp_check(CHARTS[0], "marriage", datetime(2026, 12, 16, 12, 0), 28.61, 77.21)
if chk["line"]["client_ok"] or not chk["tentative"]: fails.append("rp_check marriage should be astrologer only")

# 3 Tajika: month 1 = year entry; months advance; patyayini fills the year; balas; tripataki
b = CHARTS[0]
import annual as AN
m1, m2 = TM.masa_pravesh(b, 36, 1), TM.masa_pravesh(b, 36, 2)
if m1["entry_local"] != AN.varshaphal(b, 2026)["return_moment_local"]: fails.append("month 1 is not the year entry")
d = (datetime.fromisoformat(m2["entry_local"]) - datetime.fromisoformat(m1["entry_local"])).days
if not 28 <= d <= 33: fails.append(f"month 2 starts {d} days after month 1")
if TM.masa_pravesh(b, 2026, 3)["entry_local"] != TM.masa_pravesh(b, 36, 3)["entry_local"]: fails.append("year_no as age vs year")
pt = TM.patyayini_dasha(b, 36)
tot = sum(p["days"] for p in pt["periods"])
if abs(tot - 365.2425) > 1: fails.append(f"patyayini total {tot}")
for p in pt["periods"]:
    if p["sub"][0]["lord"] != p["lord"] or p["sub"][-1]["end"] != p["end"]: fails.append("patyayini sub-periods misaligned")
yb = TM.year_balas(b, 36)
if set(yb["pancha_vargiya"]) != {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"}: fails.append("pancha-vargiya planets")
if yb["year_lord_by_pancha_vargiya"] not in AN.varshaphal(b, 2026)["year_lord_candidates"].values(): fails.append("year lord not a candidate")
tp = TM.tripataki(b, 36)
if tp["year_lagna"] != AN.varshaphal(b, 2026)["varsha_lagna"] or len(tp["positions"]) != 9: fails.append("tripataki")
for ln in [m1["line"], tp["line"], yb["line"]] + pt["lines"]:
    if FEAR.search(ln): fails.append(f"tajika fear wording: {ln}")

# 4 Jaimini votes: shape, bounds, never add or drop windows in summary_engine
sy = JS.jaimini_votes(b, START, 30)
if [n for n, _ in sy] != ["Chara (Jaimini)", "Narayana (Jaimini)"]: fails.append("jaimini system names")
for n, ps in sy:
    if not ps: fails.append(f"{n}: no periods")
    for p in ps:
        if not {"start", "end", "lord", "votes"} <= set(p): fails.append(f"{n}: period shape")
        if p["lord"] not in SIGNS or any(abs(v) > 1 for v in p["votes"].values()): fails.append(f"{n}: votes out of range")
        if any(FEAR.search(w) for w in p["why"]): fails.append(f"{n}: fear wording")
import domain_model as DM, classical_match as CM
from analysis import analyse
r = analyse(b, START.date().isoformat()); ctx = DM._context(b, START.date().isoformat(), r)
rows = DM.domain_reading(b, "career_job", START, None, ctx)["planets"]
mo = SE._transit_months(START, 30); cc = CM.Chart.from_analysis(r)
w0 = SE.timing_for("career_job", rows, r, START, mo, cc, 30, "1990-03-21")
w1 = SE.timing_for("career_job", rows, r, START, mo, cc, 30, "1990-03-21", extra={"systems": SE.other_dashas(b, r, START) + sy})
if [(t["md"], t["ad"], t["start"]) for t in w0] != [(t["md"], t["ad"], t["start"]) for t in w1]: fails.append("jaimini votes changed windows")
if w1 and not any("Jaimini" in e["system"] for t in w1 for e in t["agreement"]["systems"]): fails.append("jaimini not in agreement")

# 5 ashtakavarga reductions: trikona then ekadhipatya, pinda = rashi + graha, wired into Sade Sati detail
ar = AR.av_reduced(b)
for p, x in ar["planets"].items():
    if x["after_trikona"] != trikona_shodhana(x["bav"]): fails.append(f"{p}: trikona")
    if any(a > c for a, c in zip(x["reduced"], x["bav"])): fails.append(f"{p}: reduction raised a bindu")
    if x["shodhya_pinda"] != x["rashi_pinda"] + x["graha_pinda"]: fails.append(f"{p}: pinda sum")
ss = SE.sade_sati(SIGNS.index(next(p for p in r["chart"]["planets"] if p["name"] == "Moon")["sign"]),
                  SE._transit_months(START, 40, 10), r["ashtakavarga"], START, "2056-12", SE._av_reduced(r))
if "saturn_shodhya_pinda" not in ss or any("saturn_reduced_bindus" not in ph for sp in ss["sade_sati_detail"] for ph in sp["phases"]):
    fails.append("reduced bindus missing from Sade Sati detail")
plain = SE.sade_sati(SIGNS.index(next(p for p in r["chart"]["planets"] if p["name"] == "Moon")["sign"]),
                     SE._transit_months(START, 40, 10), r["ashtakavarga"], START, "2056-12")
if [s["load"] for s in plain["sade_sati_detail"]] != [s["load"] for s in ss["sade_sati_detail"]]: fails.append("reductions changed the load")

print(f"KP windows checked; career windows {len(w0)} (same with Jaimini: {len(w1)}); chara periods {len(sy[0][1])}; "
      f"patyayini {tot:.1f} days; Saturn shodhya pinda {ss['saturn_shodhya_pinda']['shodhya_pinda']}")
for f in fails: print("FAIL", f)
print("timing_depth:", "PASS" if not fails else "FAIL"); sys.exit(1 if fails else 0)
