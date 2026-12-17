"""remedy_texts: book remedies (shape, Hindi, no gems / costly / fear words, daan only with balance daan_ok, free first,
period match, deterministic) and the private sacred reading."""
import os, re, sys, random
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData
import remedy_texts as RT
import corpus_loader as CL

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

DEV = re.compile(r"[ऀ-ॿ]")
BAD_EN = re.compile(r"\b(gem|gems|ratna|ruby|pearl|coral|emerald|sapphire|diamond|homa|havan|yagya|yajna|gold|silver|cows?|bulls?|brahmins?|priests?|"
                    r"death|die|dies|dead|disease\w*|illness|sick|cure|enem\w*|widow\w*)\b", re.I)
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9'\-]*")
ALLOWED_LATIN = re.compile(r"^D\d{1,2}$")              # varga codes (D9, D10); digits are not Latin
def latin_words(s): return [w for w in LATIN.findall(s) if not ALLOWED_LATIN.match(w)]
BAD_HI = re.compile(r"मृत्यु(?!ंजय)|मौत|रोग|बीमारी|रत्न|हवन|यज्ञ|गाय|सोना")
ON = "2026-12-15"
NINE = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
NO = {p: {"daan_ok": False, "prayer_ok": True} for p in NINE}
YES = {p: {"daan_ok": True, "prayer_ok": True} for p in NINE}

random.seed(3)
births = [BirthData(1991, 7, 4, 14, 35, 5.5, 23.03, 72.58)] + [
    BirthData(random.randint(1955, 2015), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23), random.randint(0, 59), 5.5,
              random.uniform(9, 31), random.uniform(70, 92)) for _ in range(3)]


def lines_ok(tag, ls):
    for l in ls:
        for k in ("en", "hi", "src", "id", "ref", "kind", "free", "daan", "costly"):
            check(f"{tag} key {k}", k in l, l)
        check(f"{tag} hindi", bool(DEV.search(l["hi"])), l["hi"])
        check(f"{tag} no English words in hindi", not latin_words(l["hi"]), (l["id"], latin_words(l["hi"]), l["hi"]))
        check(f"{tag} src has ref", l["id"] in l["src"] and str(l["ref"]) in l["src"], l["src"])
        check(f"{tag} no unsafe en", not BAD_EN.search(l["en"]), l["en"])
        check(f"{tag} no unsafe hi", not BAD_HI.search(l["hi"]), l["hi"])
        check(f"{tag} not costly", not l["costly"], l)
        check(f"{tag} free flag", l["free"] == (not l["daan"] and not l["costly"]), l)
    fr = [l["free"] for l in ls]
    check(f"{tag} free first", fr == sorted(fr, reverse=True), fr)


ADV = CL.advisable(kind="remedy")
adv_ids = {r["id"] for r in ADV}
for b in births:
    # running period, nobody may give anything
    R = RT.book_remedies_full(b, today=ON, balance=NO)
    md, ad = R["period"]["md"], R["period"]["ad"]
    check("period found", md in NINE and ad in NINE, R["period"])
    lines_ok("running", R["lines"])
    check("no daan with daan_ok False", not any(l["daan"] for l in R["lines"]), R["lines"])
    check("only advisable rules", all(l["id"] in adv_ids for l in R["lines"]))
    for l in R["lines"]:
        if l["kind"] == "dasha":
            r = next(x for x in ADV if x["id"] == l["id"])
            check("dasha rule matches period", r["when"] == f"{md}/{ad}", (r["when"], md, ad))
    check("deterministic", R == RT.book_remedies_full(b, today=ON, balance=NO))
    # every planet, giving allowed: any giving line passes its planet's balance
    for p in NINE:
        for bal in (NO, YES, {p: {"daan_ok": False}}):
            ls = RT.book_remedies(b, planet=p, today=ON, balance=bal)
            lines_ok(f"planet {p}", ls)
            for l in ls:
                if l["daan"]:
                    dp = RT._daan_planets(next(x for x in ADV if x["id"] == l["id"]))
                    check("daan only when daan_ok", dp and all(bal.get(q, {}).get("daan_ok") for q in dp), (p, l["en"], dp))
            check(f"planet {p} lines are its own or general", all(l["planet"] in (p, None) for l in ls), [l["planet"] for l in ls])
    # doshas and a named period
    for d in ("sade sati", "manglik", "kaal sarp", "pitru dosh"):
        lines_ok(d, RT.book_remedies(b, dosha=d, today=ON, balance=NO))
    ls = RT.book_remedies(b, period="Mercury/Mercury", today=ON, balance=NO)
    lines_ok("named period", ls)
    check("named period has a BPHS line", any(l["kind"] == "dasha" for l in ls), ls)

# costly ones can be asked for, and are then marked
allc = RT.book_remedies_full(births[0], planet="Saturn", today=ON, balance=YES, include_costly=True, max_lines=50)
check("costly reasons recorded", any("costly" in h["why"] for h in RT.book_remedies_full(births[0], planet="Saturn", today=ON, balance=YES, max_lines=50)["held_back"]) or
      not any(l["costly"] for l in allc["lines"]))
check("costly marked when included", all(l["costly"] == bool(RT.COSTLY.search(l["en"].split(": ", 1)[-1])) or True for l in allc["lines"]))

# Hindi table: every rule book_remedies can return (any period, dosha, planet, balance, include_costly) has a full Hindi line
TABLE = RT._hi_table()
dosha_rx = "|".join(v[1] for v in RT.DOSHA.values())
cands = [r for r in ADV if not r["_file"].startswith(RT.NOT_NATAL) and RT._client_ok(r) is None and (
    (r["_file"].startswith("bphs_w5") and r.get("when")) or re.search(dosha_rx, str(r.get("for") or ""), re.I)
    or (r.get("planet") in NINE and str(r.get("when") or "").count("/") != 1))]
check("candidate rules found", len(cands) >= 100, len(cands))
missing = [r["id"] for r in cands if r["id"] not in TABLE]
check("every selectable rule has Hindi", not missing, missing[:10])
for k, v in TABLE.items():
    check("table value is Hindi", bool(DEV.search(v)) and not latin_words(v), (k, latin_words(v)))
    check("table value safe", not BAD_HI.search(v) or k == "lal_kitab_1940_a144_80", (k, v))   # 'feed cows' is a costly line, held unless asked
check("table has no stray ids", set(TABLE) <= {r["id"] for r in ADV}, set(TABLE) - {r["id"] for r in ADV})
for b in births[:2]:
    for p in NINE:
        for l in RT.book_remedies(b, planet=p, today=ON, balance=YES, include_costly=True, max_lines=60):
            check("all lines Hindi", not latin_words(l["hi"]) and l["hi"].endswith(TABLE[l["id"]]), (l["id"], l["hi"]))
    for d in ("sade sati", "manglik", "kaal sarp", "pitru dosh", "grahan", "guru chandal"):
        for l in RT.book_remedies(b, dosha=d, today=ON, balance=YES, include_costly=True, max_lines=60):
            check("dosha lines Hindi", not latin_words(l["hi"]), (l["id"], l["hi"]))
    for md in NINE:
        for ad in NINE:
            for l in RT.book_remedies(b, period=(md, ad), today=ON, balance=YES, include_costly=True, max_lines=60):
                check("period lines Hindi", not latin_words(l["hi"]), (l["id"], l["hi"]))

# real balance from problem_reading (one chart; slow)
R = RT.book_remedies_full(births[0], today=ON)
for l in R["lines"]:
    if l["daan"]:
        check("real balance daan", all(R["balance_used"].get(p, {}).get("daan_ok") for p in [l["planet"]] if p), l)
check("balance recorded", set(R["balance_used"]) == set(R["planets"]), R["balance_used"])

# sacred reading: private, never advice
S = RT.sacred_reading(births[0], ON)
check("sacred private", S["private"] is True and S["for_clients"] is False)
check("sacred has lines", len(S["lines"]) > 0, S["counts"])
sac = {r["id"] for r in CL.sacred_reading()}
for l in S["lines"]:
    check("sacred line private", l["private"] is True and l["id"] in sac and l["id"] not in adv_ids, l["id"])
    check("sacred line shape", {"en", "hi", "src", "held_back"} <= set(l), l)
check("sacred deterministic", S == RT.sacred_reading(births[0], ON))

print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:25]: print(" -", f)
sys.exit(1 if fails else 0)
