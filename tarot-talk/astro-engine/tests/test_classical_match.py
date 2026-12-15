"""Book rules on a chart (engine/classical_match.py): data integrity, safety, weighing and a 60-chart sweep."""
import os, sys, re, random, collections
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
import classical_match as M
import corpus_loader as C

fails = []
D = M.data()
V = D["vocab"]
PV = D["period_vocab"]
corpus = {r["id"]: r for r in C.load_all()}
adv = {r["id"] for r in C.advisable()}

# 1. every placement rule points at a real corpus rule; traits only on advisable rules; keys in the vocabulary
for r in D["rules"]:
    if r["rule"] not in corpus: fails.append(r["id"] + ": no such corpus rule")
    if r["traits"] and r["rule"] not in adv: fails.append(r["id"] + ": traits on a rule that is not advisable")
    for t in r["traits"]:
        if t["key"] not in (PV if r.get("period") else V): fails.append(r["id"] + ": unknown key " + t["key"])
    for br in r["cond"].get("any", [r["cond"]]):
        if not 1 <= len(br["all"]) <= 4: fails.append(r["id"] + ": branch with %d atoms" % len(br["all"]))
if len({r["id"] for r in D["rules"]}) != len(D["rules"]): fails.append("duplicate placement ids")

# 2. client wording: short, no gate words, opposes symmetric
BAN = re.compile(r"\b(death|die|disease|illness|cure|enemy|enemies|curse|surely|certainly|always|never|definitely|guarantee|caste|widow|chastity|brahmin|king|thief|cruel|wicked|sinful|ugly)\b", re.I)
for k, v in V.items():
    if v["client"]:
        if len(v["en"].split()) > 12: fails.append(k + ": client line over 12 words")
        if BAN.search(v["en"]): fails.append(k + ": banned word in client line")
        if not v.get("hi"): fails.append(k + ": no Hindi line")
    for o in v.get("opposes", []):
        if o not in V or k not in V[o].get("opposes", []): fails.append(k + ": opposes not symmetric with " + o)

# 2b. period wording: same bans, no dates or timing words, opposes symmetric, Hindi present
TIME = re.compile(r"\b(19|20)\d\d\b|\b(month|year)s?\b", re.I)
for k, v in PV.items():
    if v["client"]:
        if BAN.search(v["en"]): fails.append(k + ": banned word in period line")
        if TIME.search(v["en"]): fails.append(k + ": period line names a date")
        if not v.get("hi"): fails.append(k + ": no Hindi period line")
    for o in v.get("opposes", []):
        if o not in PV or k not in PV[o].get("opposes", []): fails.append(k + ": period opposes not symmetric with " + o)
# Hindi: no death/disease/enemy/certainty words, no dates (owner rules apply to both languages)
BAN_HI = re.compile(r"(मृत्यु|मौत|मरण|रोग|बीमारी|शत्रु|दुश्मन|श्राप|निश्चित|ज़रूर(?!त|ी)|जरूर(?!त|ी)|हमेशा|कभी नहीं|गारंटी|जाति|विधवा)")
for VV in (V, PV):
    for k, v in VV.items():
        if v["client"]:
            if BAN_HI.search(v.get("hi", "")): fails.append(k + ": banned word in Hindi line")
            if re.search(r"(19|20)\d\d", v.get("hi", "")): fails.append(k + ": Hindi line names a year")
for k in ("slow_start", "late_bloomer"):
    if PV[k]["client"]: fails.append(k + ": timing inside a period shown")
# private themes stay private in period lines too
PRIV = {"health", "looks", "marriage", "children", "family", "mind"}
for k, v in PV.items():
    if v["client"] and v["theme"] in PRIV: fails.append(k + ": period line on a private theme " + v["theme"])

# 3. atoms and weights on a hand-made chart
S = {n: i for i, n in enumerate(M.SIGNS)}
c = M.Chart({"Sun": S["Aries"], "Moon": S["Taurus"], "Mars": S["Capricorn"], "Mercury": S["Aries"], "Jupiter": S["Cancer"],
             "Venus": S["Pisces"], "Saturn": S["Libra"], "Rahu": S["Leo"], "Ketu": S["Aquarius"]}, S["Aries"], combust={"Mercury"})
chk = [({"in_house": ["Jupiter", 4]}, True), ({"from_moon": ["Jupiter", 3]}, True), ({"from_sun": ["Mercury", 1]}, True),
       ({"lagna": "Aries"}, True), ({"dignity": ["Mars", "exalted"]}, True), ({"with": ["Sun", "Mercury"]}, True),
       ({"aspected_by": ["Mars", "Jupiter"]}, True), ({"aspected_by": ["Sun", "Saturn"]}, True), ({"aspects_house": ["Saturn", 1]}, True),
       ({"alone": "Jupiter"}, True), ({"alone": "Sun"}, False), ({"not_in_sign": ["Venus", "Pisces"]}, False)]
# batch 2 atoms on the same chart (Aries lagna: 10th lord Saturn in Libra = 7th; Moon waxing, Taurus 2nd from Aries Sun)
chk += [({"lord_in": [10, 7]}, True), ({"lord_dignity": [10, "exalted"]}, True), ({"lord_with": [1, "Jupiter"]}, False),
        ({"benefic_in": 4}, True), ({"malefic_in": 7}, True), ({"no_malefic_in": 4}, True), ({"kendra": "Jupiter"}, True),
        ({"lord_kendra": 10}, True), ({"strong": "Mars"}, True), ({"weak": "Mercury"}, True), ({"lords_exchange": [1, 10]}, False),
        ({"house_aspected_by_benefic": 10}, True), ({"lords_together": [1, 8]}, False)]
# batch 4 atom: from_planet [X, Y, n] = X in the nth sign from Y (Jupiter Cancer is 3rd from Moon Taurus, Moon 11th from Jupiter)
chk += [({"from_planet": ["Jupiter", "Moon", 3]}, True), ({"from_planet": ["Moon", "Jupiter", 11]}, True),
        ({"from_planet": ["Sun", "Mercury", 1]}, True), ({"from_planet": ["Jupiter", "Moon", 4]}, False),
        ({"from_planet": ["Saturn", "Sun", 7]}, True)]
# batch 5 atoms: meets_first (first occupied sign forward from X holds Y, X's own sign not counted), empty_from, lord_strong / lord_weak
chk += [({"meets_first": ["Moon", "Jupiter"]}, True), ({"meets_first": ["Moon", "Rahu"]}, False), ({"meets_first": ["Jupiter", "Rahu"]}, True),
        ({"meets_first": ["Sun", "Moon"]}, True), ({"meets_first": ["Sun", "Mercury"]}, False),
        ({"empty_from": ["Moon", 2]}, True), ({"empty_from": ["Moon", 3]}, False), ({"empty_from": ["Sun", 1]}, False),
        ({"lord_strong": 10}, True), ({"lord_weak": 1}, False), ({"lord_strong": 3}, False), ({"lord_weak": 3}, True)]
if not M.uses_lagna({"all": [{"lord_strong": 10}]}) or not M.uses_lagna({"all": [{"lord_weak": 1}]}): fails.append("lord_strong / lord_weak need the lagna")
if M.planets_in({"all": [{"lord_strong": 10}]}, c) != ["Saturn"]: fails.append("lord_strong must weigh the house lord")
if M.planets_in({"all": [{"meets_first": ["Moon", "Jupiter"]}]}, c) != ["Moon", "Jupiter"]: fails.append("meets_first must weigh both planets")
if M.planets_in({"all": [{"from_planet": ["Jupiter", "Moon", 3]}]}, c) != ["Jupiter", "Moon"]: fails.append("from_planet must weigh both planets")
if M.atom(M.Chart(c.sign, S["Aries"]), {"from_planet": ["Jupiter", "@dasha", 3]}): fails.append("from_planet with no running dasha must be false")
# exchange by houses: Taurus lagna, Venus in Capricorn (9th), Saturn in Taurus (1st) = 1-9 exchange, not 1-10
cx = M.Chart(dict(c.sign, Venus=S["Capricorn"], Saturn=S["Taurus"]), S["Taurus"])
if not M.atom(cx, {"lords_exchange": [1, 9]}) or M.atom(cx, {"lords_exchange": [1, 10]}): fails.append("lords_exchange compares planets, not houses")
if M.planets_in({"all": [{"lord_in": [10, 4]}]}, c) != ["Saturn"]: fails.append("lord_in weighs a planet the rule does not name")
for a, want in chk:
    if M.atom(c, a) != want: fails.append("atom %s gave %s" % (a, not want))
g, b = M.weights(c, {"all": [{"in_house": ["Sun", 1]}]})
if g < 0.75 or b != 0.0: fails.append("exalted Sun weights wrong (%s, %s)" % (g, b))   # Saravali 5.25-26, lord Mars exalted
g, _ = M.weights(c, {"all": [{"in_house": ["Mercury", 1]}]})
if g != 0.0: fails.append("combust Mercury still gives good results")                  # Hora Sara 3.36
g, _ = M.weights(c, {"all": [{"in_house": ["Saturn", 7]}]})
if g < 0.5: fails.append("exalted Saturn too weak")

# 4. sweep: 60 random charts, client lines safe, agreed and traceable
rng = random.Random(6060)
pcounts = []
counts, themes, tones, lagna_free = [], collections.Counter(), collections.Counter(), 0
from chart import BirthData
from analysis import analyse
for i in range(60):
    bd = BirthData(rng.randint(1955, 2008), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59),
                   5.5, rng.uniform(8, 32), rng.uniform(70, 92))
    ch = M.Chart.from_analysis(analyse(bd, "2026-12-15"))
    for ok in (True, False):
        R = M.read(ch, lagna_ok=ok)
        for l in R["client"]:
            if len(set(l["books"])) < M.MIN_BOOKS: fails.append("chart %d: line with one book" % i)
            if not V[l["key"]]["client"]: fails.append("chart %d: private key shown" % i)
            e = next(x for x in R["all"] if x["key"] == l["key"])
            if any(q["weight"] <= 0 for q in e["rules"]): fails.append("chart %d: a zero-weight book counted" % i)
            for rid in l["rules"]:
                base = rid.split("#")[0]
                if base not in adv or C.gate_hits(corpus[base]): fails.append("chart %d: line from a held-back rule %s" % (i, rid))
            for o in V[l["key"]].get("opposes", []):
                if any(x["key"] == o for x in R["client"]): fails.append("chart %d: opposite lines %s / %s" % (i, l["key"], o))
        if ok:
            counts.append(len(R["client"])); themes.update(l["theme"] for l in R["client"]); tones.update(l["tone"] for l in R["client"])
        else:
            lagna_free += len(R["client"])
            for e in R["all"]:
                for q in e["rules"]:
                    rr = next(r for r in D["rules"] if r["id"] == q["id"])
                    if M.uses_lagna(rr["cond"]): fails.append("chart %d: lagna rule used with an unsure birth time" % i)
        if ok:
            P = M.read_period(ch, lagna_ok=True)
            pcounts.append(len(P["client"]))
            for l in P["client"]:
                if not PV[l["key"]]["client"]: fails.append("chart %d: private period key shown" % i)
                for rid in l["rules"]:
                    base = rid.split("#")[0]
                    if base not in adv or C.gate_hits(corpus[base]): fails.append("chart %d: period line from a held-back rule %s" % (i, rid))
                for o in PV[l["key"]].get("opposes", []):
                    if any(x["key"] == o for x in P["client"]): fails.append("chart %d: opposite period lines" % i)
zero = sum(1 for n in counts if n == 0)
if zero > 12: fails.append("%d of 60 charts get no line" % zero)
print("sweep: lines per chart min %d, median %d, max %d; charts with none %d; themes %s; tones %s; lagna-free lines %d"
      % (min(counts), sorted(counts)[30], max(counts), zero, dict(themes.most_common()), dict(tones), lagna_free))
print("period sweep: lines per chart min %d, median %d, max %d; charts with none %d" % (min(pcounts), sorted(pcounts)[30], max(pcounts), pcounts.count(0)))
print("FAIL\n" + "\n".join(fails[:40]) if fails else "classical_match: PASS (%d placement rules, %d keys)" % (len(D["rules"]), len(V)))
sys.exit(1 if fails else 0)
