"""Summary engine (engine/summary_engine.py): every area covered, weights bounded, layers traceable, timing sane.
Fictional charts only."""
import os, sys, json
from datetime import datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
import summary_engine as SE
import domain_model as DM
from chart import BirthData

fails = []
CHARTS = [BirthData(1990, 3, 21, 5, 10, 5.5, 28.61, 77.21), BirthData(1984, 8, 9, 23, 40, 5.5, 19.07, 72.88),
          BirthData(2001, 12, 30, 13, 5, 5.5, 13.08, 80.27)]
TODAY = datetime(2026, 12, 15)
from chart import SIGNS
from analysis import analyse
AV = [analyse(b, TODAY.date().isoformat())["ashtakavarga"] for b in CHARTS]
n_stretch = n_vedha = n_cond = 0

# 1 spans: a one-month step into the sign before a retrograde return is merged; a short horizon never cuts a span
if SE._merge_spans([("2038-11", "2038-11"), ("2039-06", "2046-01")]) != [("2038-11", "2046-01")]: fails.append("retrograde gap not merged")
if SE._merge_spans([("2030-01", "2032-06"), ("2034-01", "2036-01")]) != [("2030-01", "2032-06"), ("2034-01", "2036-01")]: fails.append("separate spans merged")
for b in CHARTS:
    import transits as TR
    moon = SIGNS.index(next(p for p in analyse(b, "2026-12-15")["chart"]["planets"] if p["name"] == "Moon")["sign"])
    short = SE.sade_sati(moon, SE._transit_months(TODAY, 12 + SE.SS_EXTRA_YEARS, SE.SS_EXTRA_YEARS), None, TODAY, "2038-12")
    full = SE.sade_sati(moon, SE._transit_months(TODAY, 30 + SE.SS_EXTRA_YEARS, SE.SS_EXTRA_YEARS), None, TODAY, "2056-12")
    for k in ("sade_sati", "dhaiya (4th / 8th from Moon)"):
        if short[k] != [x for x in full[k] if x[0] <= "2038-12"]: fails.append("a 12-year horizon cuts the %s spans: %s vs %s" % (k, short[k], full[k]))
# 3 bindu steps
if (SE.av_step(6, 26), SE.av_step(4, 26), SE.av_step(2, 26), SE.av_step(4, 32), SE.av_step(2, 20), SE.av_step(6, 20)) != (1, 0, -1, 1, -1, 0):
    fails.append("av_step wrong")
# 5 the cross-check systems never add or drop windows
import domain_model as _DM, classical_match as _CM
_b = CHARTS[0]; _r = analyse(_b, TODAY.date().isoformat()); _ctx = _DM._context(_b, TODAY.date().isoformat(), _r)
_rows = _DM.domain_reading(_b, "career_job", TODAY, None, _ctx)["planets"]
_m = SE._transit_months(TODAY, 30); _cc = _CM.Chart.from_analysis(_r)
_w0 = [(t["md"], t["ad"], t["start"]) for t in SE.timing_for("career_job", _rows, _r, TODAY, _m, _cc, 30, "1990-03-21")]
_w1 = [(t["md"], t["ad"], t["start"]) for t in SE.timing_for("career_job", _rows, _r, TODAY, _m, _cc, 30, "1990-03-21",
                                                            extra={"systems": SE.other_dashas(_b, _r, TODAY)})]
if _w0 != _w1: fails.append("cross-check systems changed the windows")

for i, b in enumerate(CHARTS):
    S = SE.summarise(b, TODAY)
    json.dumps(S, default=str)
    got = {a["domain"] for a in S["areas"]}
    if got != set(DM.DOMAINS): fails.append("chart %d: areas missing %s" % (i, set(DM.DOMAINS) - got))
    for a in S["areas"]:
        if a["mode"] == "safety_only":
            if "final" in a: fails.append("chart %d: safety-only area %s was read" % (i, a["domain"]))
            continue
        w = a["weights"]
        if not -1 <= a["final"] <= 1: fails.append("chart %d: %s final out of range" % (i, a["domain"]))
        if abs(w["books"]) > SE.W_BOOKS + 1e-9 or abs(w["yogas"]) > SE.W_YOGAS + 1e-9: fails.append("chart %d: %s layer over its cap" % (i, a["domain"]))
        want = max(-1, min(1, w["promise"] + w["books"] + w["yogas"]))
        if abs(w["promise"]) >= 0.05 and want * w["promise"] < 0: want = 0.0
        if abs(a["final"] - want) > 0.002: fails.append("chart %d: %s final is not promise + layers" % (i, a["domain"]))
        if abs(w["promise"]) >= 0.05 and a["final"] * w["promise"] < 0: fails.append("chart %d: %s layers reversed the promise" % (i, a["domain"]))
        if a["mode"] != "scored" and a["verdict"] not in ("care only, not scored",): fails.append("chart %d: care area %s got a verdict" % (i, a["domain"]))
        for x in a["books"]:
            if len(x["books"]) < 2: fails.append("chart %d: %s book line from one book" % (i, a["domain"]))
        for y in a["yogas"]:
            if y["conflict"] and y["signal"]: fails.append("chart %d: conflicting yoga scored" % i)
        root = DM.DOMAINS[a["domain"]].get("parent") or a["domain"]
        if root in ("health_physical", "mental_health") and a["client_rule"] != "never": fails.append("chart %d: %s not marked astrologer only" % (i, a["domain"]))
        for y in a["yogas"]:
            if y["scored"] and (y["kind"] == "good") != (y["signal"] > 0): fails.append("chart %d: yoga %s scored against its tone" % (i, y["name"]))
            if SE.HARD.search(y["name"]) and y["signal"] > 0: fails.append("chart %d: hard yoga %s scored as good" % (i, y["name"]))
        if a["mode"] != "scored":
            for t in a["timing"]:
                if t["reading"] != "care period": fails.append("chart %d: care area %s got a good/hard window" % (i, a["domain"]))
        for t in a["timing"]:
            if not t["switched_on"]: fails.append("chart %d: quiet period listed as a window" % i)
            if t["end"] < TODAY.date().isoformat() or t["start"] > "%d-12-31" % (TODAY.year + SE.HORIZON_YEARS): fails.append("chart %d: window outside horizon" % i)
            if t["reading"] == "good" and t["pull"] <= 0.2 or t["reading"] == "hard" and t["pull"] >= -0.2: fails.append("chart %d: window reading does not match its pull" % i)
        for t in a["timing"]:
            # 2 pratyantar: the strongest stretch lies inside its window and is the best lord among the pratyantars not yet over
            st = t["strongest_stretch"]
            if st:
                pds = [x for x in SE.pratyantars(t["ad"], t["start"], t["end"])]
                if len(pds) != 9 or pds[0]["lord"] != t["ad"] or pds[0]["start"] != t["start"] or pds[-1]["end"] != t["end"]:
                    fails.append("chart %d: pratyantars of %s-%s do not tile the sub-period" % (i, t["md"], t["ad"]))
                if not (t["start"] <= st["start"] < st["end"] <= t["end"]): fails.append("chart %d: strongest stretch outside its window" % i)
                cm = max(abs(v["c"]) for v in a["planets"].values()) or 1
                cs = {x["lord"]: a["planets"][x["lord"]]["c"] / cm for x in pds if x["end"] >= TODAY.date().isoformat()}
                want = max(cs.values()) if t["reading"] == "good" else min(cs.values()) if t["reading"] == "hard" else max(abs(v) for v in cs.values())
                got_c = cs[st["lord"]] if t["reading"] in ("good", "hard") else abs(cs[st["lord"]])
                if abs(got_c - want) > 1e-9: fails.append("chart %d: strongest stretch is not the strongest pratyantar (%s)" % (i, a["domain"]))
                n_stretch += 1
            # 3 + 4 bindus and vedha on the transit spans
            for x in t["double_transit_rated"] + t["jupiter_support_rated"]:
                sc = 0
                for pl in ("Saturn", "Jupiter"):
                    if pl not in x: continue
                    y = x[pl]
                    if y["bindus"] != AV[i]["bav"][pl][SIGNS.index(y["sign"])] or y["sav"] != AV[i]["sav"][SIGNS.index(y["sign"])]:
                        fails.append("chart %d: transit bindus do not match the ashtakavarga" % i)
                    if y["bindu_step"] != SE.av_step(y["bindus"], y["sav"]): fails.append("chart %d: bindu step wrong" % i)
                    g = y["gochara"]
                    if g["state"] == "good, obstructed by vedha":
                        n_vedha += 1
                        if g["obstructed_share"] < 0.5 or not g["vedha_by"]: fails.append("chart %d: vedha state without obstruction" % i)
                    sc += y["bindu_step"] + {"good": 1, "good, obstructed by vedha": -1}.get(g["state"], 0)
                if sc != x["score"]: fails.append("chart %d: transit score is not bindus + gochara" % i)
                obs = any(x[pl]["gochara"]["state"].startswith("good, obstructed") for pl in ("Saturn", "Jupiter") if pl in x)
                if obs and x["rating"] == "strong": fails.append("chart %d: a transit obstructed by vedha rated strong" % i)
                if obs and x["score"] <= 0 and x["rating"] != "weakened": fails.append("chart %d: obstructed transit not weakened" % i)
            if t["double_transit"] and t["transit_rating"] not in ("strong", "usual", "weakened"): fails.append("chart %d: double transit without a rating" % i)
            # 5 agreement: Vimshottari first, count = agreeing systems, only known systems
            ag = t["agreement"]
            if ag["systems"][0]["system"] != "Vimshottari" or ag["count"] != sum(e["agrees"] for e in ag["systems"]) or ag["of"] != len(ag["systems"]):
                fails.append("chart %d: agreement count wrong" % i)
            if any(e["system"] not in ["Vimshottari"] + S["timing_systems"]["cross_check"] for e in ag["systems"]): fails.append("chart %d: unknown timing system" % i)
            for e in ag["systems"][1:]:
                v = e["c_share"]
                ok = v >= SE.AD_CUT if t["reading"] == "good" else v <= -SE.AD_CUT if t["reading"] == "hard" else abs(v) >= SE.AD_CUT
                if ok != e["agrees"] and abs(abs(v) - SE.AD_CUT) > 0.001: fails.append("chart %d: %s agreement does not follow its lord" % (i, e["system"]))
    # 1 Sade Sati / dhaiya: whole spans, retrograde gaps merged, bindus shown
    ss = S["sade_sati"]
    for key, low, det in (("sade_sati", 60, "sade_sati_detail"), ("dhaiya (4th / 8th from Moon)", 18, "dhaiya_detail")):
        sp = ss[key]
        for (a0, z0), (a1, z1) in zip(sp, sp[1:]):
            if SE._mi(a1) - SE._mi(z0) - 1 <= SE.SPAN_GAP: fails.append("chart %d: %s spans not merged across a retrograde gap" % (i, key))
        for a0, z0 in sp:
            if SE._mi(z0) - SE._mi(a0) + 1 < low: fails.append("chart %d: %s span %s to %s is cut short" % (i, key, a0, z0))
            if z0 < TODAY.strftime("%Y-%m") or a0 > "%d-12" % (TODAY.year + SE.HORIZON_YEARS): fails.append("chart %d: %s span outside horizon" % (i, key))
        if len(ss[det]) != len(sp): fails.append("chart %d: %s detail missing" % (i, key))
        for x in ss[det]:
            for e in x["phases"]:
                si = SIGNS.index(e["sign"])
                if e["saturn_bindus"] != AV[i]["bav"]["Saturn"][si] or e["sav"] != AV[i]["sav"][si]: fails.append("chart %d: Sade Sati bindus wrong" % i)
                if e["load"] != {1: "lighter", 0: "usual", -1: "heavier"}[SE.av_step(e["saturn_bindus"], e["sav"])]: fails.append("chart %d: phase load wrong" % i)
    n_cond += sum(1 for n in S["timing_systems"]["cross_check"] if "conditional" in n)
    if "Yogini" not in S["timing_systems"]["cross_check"]: fails.append("chart %d: Yogini not cross-checked" % i)
    if not S["caveat"] or "tentative" not in S["caveat"]: fails.append("caveat missing")
    md = SE.to_markdown(S, "Test %d" % i)
    for a in S["areas"]:
        if "## " + a["en"] not in md: fails.append("chart %d: %s missing from the write-up" % (i, a["en"]))
    tiers = [a["tier"] for a in S["areas"] if a["mode"] == "scored"]
    print("chart %d: %d areas, tiers high %d / medium %d / low %d, windows %d, life timeline rows %d"
          % (i, len(S["areas"]), tiers.count("high"), tiers.count("medium"), tiers.count("low"),
             sum(len(a.get("timing", [])) for a in S["areas"]), len(S["life_timeline"])))
print("strongest stretches %d, vedha-obstructed transits %d, conditional dashas cross-checked %d" % (n_stretch, n_vedha, n_cond))
if not n_stretch: fails.append("no strongest stretch marked")
if not n_vedha: fails.append("vedha never obstructed a transit (check not exercised)")
if not n_cond: fails.append("no conditional dasha condition held in the test charts (check not exercised)")
print("FAIL\n" + "\n".join(fails[:30]) if fails else "summary_engine: PASS")
sys.exit(1 if fails else 0)
