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
    if not S["caveat"] or "tentative" not in S["caveat"]: fails.append("caveat missing")
    md = SE.to_markdown(S, "Test %d" % i)
    for a in S["areas"]:
        if "## " + a["en"] not in md: fails.append("chart %d: %s missing from the write-up" % (i, a["en"]))
    tiers = [a["tier"] for a in S["areas"] if a["mode"] == "scored"]
    print("chart %d: %d areas, tiers high %d / medium %d / low %d, windows %d, life timeline rows %d"
          % (i, len(S["areas"]), tiers.count("high"), tiers.count("medium"), tiers.count("low"),
             sum(len(a.get("timing", [])) for a in S["areas"]), len(S["life_timeline"])))
print("FAIL\n" + "\n".join(fails[:30]) if fails else "summary_engine: PASS")
sys.exit(1 if fails else 0)
