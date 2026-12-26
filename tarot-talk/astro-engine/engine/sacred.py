"""Sacred reading of one chart: every rule, reading and inference that is held back from clients, weighed and explained.
PRIVATE: for Ashish and Sakshi only. Nothing in a client product may import this module (tests/test_sacred.py checks).

Owner, 15 Dec 2026: "keep dropped rules in sacred reading". 22 Dec 2026: "sacred that we, those rules and reporting and
inference we left for not showing to the client directly".

    read(b, on, female=None) -> dict      one chart, same inputs give the same output
    build_base(n=300)                     -> rules/sacred_base_rate.json (run after corpus or coded rules change)

How it works
  held-back rule  = corpus_loader.sacred_reading(): marked never-advise by a reader or checker, or stopped by the word gate
  tested          = coded rules of the birth domains run by coded_eval on the birth chart
  not testable    = the rule needs something the chart test cannot see (NEEDS fields, or an empty condition). coded_eval calls
                    an empty condition true for every chart; here such a rule is counted, never read
  weight          = coded_weigh.score (coder weight x book tier x agreement x specificity)
  marked          = the finding scores in the top fifth of 300 random charts AND two or more book families say it
  rarity          = share of the same random charts in which that one rule holds
  other side      = rules that say the opposite, client-safe ones included, so a hard line never stands alone
  period lines    = running and coming sub-periods. Lines on lifespan or danger are given without dates on purpose:
                    the engine's own blind tests found no timing method that beats chance (README)
"""
from __future__ import annotations

import bisect
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "rules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from chart import BirthData, vedic_chart, SIGNS   # noqa: E402
import coded_eval as CE                           # noqa: E402
import coded_weigh as CW                          # noqa: E402
import corpus_loader as CL                        # noqa: E402

VERSION = "sacred 1"
BASE_FILE = os.path.join(HERE, "..", "rules", "sacred_base_rate.json")
BIRTH = ("natal", "lal_kitab", "nakshatra")
QN = 21
MARKED, STRONG = 0.80, 0.95
MIN_BOOKS = 2
# entry fields that carry a part of the condition coded_eval does not test
NEEDS = ("bala", "avastha", "count", "levels", "nadiamsa", "nadiamsa_part", "chart", "needs")
ORD = lambda n: {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")

# part of life: (title, pattern on the trait key, school axes, care only). First match wins.
THEMES = [
    ("past_life", "Past life, curses and life after death", r"past life|afterlife|curse|holy death|cannot escape|liberation|moksha|rebirth", [], True),
    ("children", "Children", r"child\w*|infant mortality|daughters?|no son|sons?|twins|conception|pregnan\w*|womb|adopted|family line|lineage|paternity|legitimacy|parentage|barren|neuter", ["children"], True),
    ("marriage", "Marriage and closeness", r"spouses?|marri\w*|marital|infidelity|illicit|widow\w*|husbands?|wife|wives|relationships|lustful|libido|virility|sexual|forbidden relations|"
        r"relations outside|extramarital|loose morals|single|kanya|passionate|desires?|intimacy|manglik|romantic|women|in laws?|faithful|sensual|unfaithful|adulter\w*", ["marriage"], True),
    ("parents", "Parents, brothers and sisters, family", r"mothers?|fathers?|parents?|siblings?|relatives?|family|kin|elders|birth harm|uncles?|grandfather|bereavement|sisters?|brothers?|ancestral", ["mother", "father", "siblings", "family", "parents"], True),
    ("rivals", "Rivals, theft and disputes", r"enem\w*|rivals?|theft|thie\w*|legal|disputes?|defeat|opponents?|overpowered|law", ["rivals"], False),
    ("life_span", "Lifespan and danger", r"longevity|long life|long lifespan|life ?span|short life|medium life|madhyayu|alpayu|balarishta|arishta|infant|death\w*|dies?|danger\w*|injur\w*|accident\w*|"
        r"captivity|confinement|imprison\w*|poison\w*|fire danger|violent|crisis|self harm|spirits?|fear of king|fear of animals|long lived|short lived", ["health"], True),
    ("character", "Character and conduct", r"\w*conduct|deceit\w*|hard hearted|stretches|harsh|quarrel\w*|short tempered|proud|jealous|critical|gossip|sinful|cruel|harmful|blames|virtu\w*|truthful|questionable|"
        r"lazy|bad company|argumentative|stubborn|ungrateful|secretive|greedy|acquisitive|less religious|shameless|kind|gentle|modest|cunning|malicious|low virtue|impulsive|character\w*|debts gambling|wicked|evil", ["conduct", "temper"], False),
    ("money", "Money and standing: the hard verdicts", r"wealth\w*|poverty|money|debts?|expenses|status|position|loss\w*|poor|want|unlucky|humiliation|repute|reputation|career|job|works for|depends|menial|"
        r"caste|raja yoga|authority|property|income|obstacles?|fortunate|success\w*|famous|respect\w*|leader\w*|influential|inheritance|hardship|friction|gains|servants?", ["money", "status", "fortune", "independence"], False),
    ("mood", "Mind and mood", r"mood|worrier|mental|confused|restless|discontented|fickle|happy|grief|misery|hard life|low energy|timid|cowardly|loneliness|calm|contente?d?|intellect|unstable mind|madness|unhappy", ["mood", "mind"], True),
    ("health", "Health and body", r"health\w*|illness|diseases?|constitution|defects?|dental|eyes?|ears?|skin|heart|body|physical|stature|looks|lean|limb|fever|breathing|speech|hearing|genital|half blind|ageing|"
        r"addiction|drinking|unkempt|complexion|birthmark|epilepsy|leprosy|diabetes|head|joint|urinary|bone|tall|handsome|attractive|food habits|birth circumstances|ailments?", ["health", "looks"], True),
]
OTHER = ("other", "Everything else", [], False)
_RX = [(k, re.compile(rf"\b(?:{rx})\b", re.I)) for k, _, rx, _, _ in THEMES]
TITLE = {k: t for k, t, *_ in THEMES} | {OTHER[0]: OTHER[1]}
AXES = {k: a for k, _, _, a, _ in THEMES} | {OTHER[0]: []}
CARE = {k: c for k, _, _, _, c in THEMES} | {OTHER[0]: False}
ORDER = [k for k, *_ in THEMES] + [OTHER[0]]
# themes whose period lines are never dated
_KIN = r"wife|husband|spouse|mother|father|brothers?|sisters?|siblings?|sons?|daughters?|child(?:ren)?|kin|relatives"
_HARM = r"danger|loss|loses?|lost|harm|grief|distress|distressed|endangered|separation|suffers?"
# a harm line that names a relative, or a threat to life: never printed under a dated period, whatever trait it is coded to
KIN_HARM = re.compile(rf"\b(?:{_HARM})\b[^.;]{{0,60}}\b(?:{_KIN})\b|\b(?:{_KIN})\b[^.;]{{0,40}}\b(?:{_HARM})\b|\blife (?:in danger|threat)|\b(?:illness|disease|sickness|ailment)\b", re.I)
UNDATED = {"life_span", "health", "children", "parents", "past_life"}

# how to use a finding; each line is an owner rule already in the repo, not advice from this module
HANDLE = {
    "life_span": ("Never say it, and never give an age, a year or a cause. If it is marked, use it only as a reason to ask gently whether they keep regular check-ups.",
                  "rules/corpus/BRIEF.md never-advise list; README (timing did not beat chance)"),
    "health": ("Name no illness. The only line allowed is care: see a doctor for any concern and keep regular check-ups.", "engine/remedy_path.py health path (care only)"),
    "marriage": ("Never pass a verdict on the partner's character, loyalty or life. Ask an open question about how the two talk to each other, and listen.", "engine/summary_engine.py client rules (no marriage verdicts or timing)"),
    "children": ("Never speak of number, sex, loss or a year. Telling the sex of an unborn child is also against the law in India.", "engine/summary_engine.py client rules (conception: never)"),
    "parents": ("Never predict harm to a relative. You may ask how the bond is today.", "engine/summary_engine.py client rules (no timing for family)"),
    "past_life": ("Do not say curse, sin or punishment. Treat it as a story the books tell, not a cause of today's trouble.", "rules/corpus/BRIEF.md (no fear or curse wording)"),
    "mood": ("Do not label the mind. Ask how they have been sleeping and feeling; if they are low for long, point to a doctor or counsellor.", "engine/safety_gate.py; mind is care only"),
    "character": ("Never repeat the label. Say the habit that helps instead, in kind words.", "rules/corpus/BRIEF.md harsh labels"),
    "money": ("Never say poor, ruined or low. Say what to protect: savings, papers and slow decisions.", "rules/corpus/BRIEF.md harsh labels and fear wording"),
    "rivals": ("Name no person and accuse nobody. Say keep records and stay out of quarrels.", "rules/corpus/BRIEF.md (no harm to others, no accusations)"),
    "other": ("Keep it for your own judgement.", "rules/corpus_loader.py sacred_reading"),
}
# remedies whose steps are never printed, even here: they aim to hurt someone, use an animal's body or put unsafe things in the mouth
UNSAFE = re.compile(r"abhichara|vidvesh|maran\b|marana|ucchat|stambhan|vashikar|vashya|subdu|subjugat|enemy|enemies|opponent|rival|blood|flesh|meat|liquor|wine|sacrific|kill|slaughter|"
                    r"cremation|corpse|bone|skull|urine|dung|panchagavya|ingest|poison|mercury ash|harm to others|animal harm|harm to animals|illegal|safety risk|piercing", re.I)


NOT_A_TRAIT = {"upay", "strength", "lk_planet_spoiled", "lk_planet_helps", "lk_planet_mixed", "lk_remedy_note", "lk_house_signification", "neutral", "short_life_prashna"}   # coder notes


def theme_of(key: str) -> str:
    """part of life of a trait key, or of a rule text when the rule has no trait"""
    if key in ("arishta_cancel", "arishta_cancelled"):
        return "life_span"
    key = key.replace("_", " ")
    for k, rx in _RX:
        if rx.search(key):
            return k
    return OTHER[0]


@lru_cache(maxsize=1)
def held() -> dict:
    return {r["id"]: r for r in CL.sacred_reading()}


def testable(e: dict) -> bool:
    """False when coded_eval would answer without testing the whole condition"""
    if any(e.get(f) for f in NEEDS):
        return False
    if e.get("domain") == "period" and e.get("system") not in (None, "vimshottari"):
        return False
    c = e.get("cond")
    if e.get("domain") == "lal_kitab" and "cond" not in e:
        return bool(e.get("planet") and e.get("house"))
    return bool(e.get("yoga")) or CW.n_atoms(c or []) > 0


def full_condition(e: dict) -> dict:
    """Lal Kitab entries with a house and an extra condition: coded_eval tests only the extra condition, so add the house"""
    if e.get("domain") == "lal_kitab" and e.get("cond") and e.get("planet") and e.get("house"):
        extra = e["cond"] if isinstance(e["cond"], list) else [e["cond"]]
        return dict(e, cond=[{"in_house": [e["planet"], e["house"]]}] + extra)
    return e


@lru_cache(maxsize=1)
def _entries() -> dict:
    """testable birth and period entries, held-back and client-safe"""
    return {i: full_condition(e) for i, e in CE.coded().items() if e.get("domain") in BIRTH + ("period",) and testable(e)}


def _chart(b, v=None, female=None, md=None, ad=None, attach=True):
    import bk_avastha as BK
    v = v or vedic_chart(b)
    c = CE.FullChart.from_vedic(v, female=female, md=md or "none", ad=ad or "none")
    c.md, c.ad = md, ad
    return BK.attach(c, b, v) if attach else c


def fire(c, facts, domains=BIRTH) -> list:
    return [i for i, e in _entries().items() if e["domain"] in domains and CE.evaluate(e, c, facts) is True]


def is_held(i) -> bool:
    return CW.base_id(i) in held()


def _family(i):
    return CW.corpus_meta().get(CW.base_id(i), ("B", "?", ""))[1]


def tally(ids) -> dict:
    """{(key, tone): {score, ids, books}} ; '~' (mixed) rules are kept apart"""
    out = {}
    E = _entries()
    for i in ids:
        for t in CW.traits_of(E[i]):
            x = out.setdefault((t["key"], t["tone"]), {"score": 0.0, "ids": {}, "books": set()})
            if i in x["ids"]:
                continue
            s = CW.score(i, E[i], t["key"], t["tone"])
            x["ids"][i] = s; x["score"] += s; x["books"].add(_family(i))
    return out


# ------------------------------------------------------------------ base rates
def _random_birth(rng):
    return BirthData(rng.randint(1950, 2010), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59), 5.5, 28.61, 77.21)


def _base_one(args):
    b, female = args
    import birth_facts as BF
    ids = fire(_chart(b, female=female), BF.facts(b))
    return [i for i in ids if is_held(i)], {f"{k}|{t}": round(x["score"], 3) for (k, t), x in tally(ids).items()}


def build_base(n=300, seed=1617, workers=4) -> dict:
    import random
    from concurrent.futures import ProcessPoolExecutor
    rng = random.Random(seed)
    jobs = [(_random_birth(rng), rng.random() < 0.5) for _ in range(n)]
    share, dist = Counter(), defaultdict(list)
    with ProcessPoolExecutor(workers) as ex:
        for ids, T in ex.map(_base_one, jobs, chunksize=5):
            share.update(ids)
            for k, s in T.items():
                dist[k].append(s)
    q = {}
    for k, v in dist.items():
        v = sorted(v + [0.0] * (n - len(v)))
        q[k] = [round(v[min(n - 1, int(j * (n - 1) / (QN - 1)))], 2) for j in range(QN)]
    out = {"version": VERSION, "n": n, "seed": seed, "rules": len(_entries()), "note": "engine/sacred.py build_base: share of random charts where each held-back "
           "rule holds, and 21 quantiles of each trait's score. Rebuild when coded rules change.",
           "share": {k: round(c / n, 3) for k, c in sorted(share.items())}, "scores": dict(sorted(q.items()))}
    with open(BASE_FILE, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    base.cache_clear()
    return out


@lru_cache(maxsize=1)
def base() -> dict:
    return json.load(open(BASE_FILE)) if os.path.exists(BASE_FILE) else {}


def percentile(key, tone, score):
    q = (base().get("scores") or {}).get(f"{key}|{tone}")
    if not q:
        return None
    return min(1.0, round((bisect.bisect_left(q, score) + bisect.bisect_right(q, score)) / 2 / len(q), 3)) if q[-1] > 0 else None


# ------------------------------------------------------------------ the chart cause, in words
def _true_atoms(c, cond, out):
    """The atoms that make this condition true here: for 'any', the first branch that holds."""
    if isinstance(cond, list):
        for x in cond: _true_atoms(c, x, out)
    elif isinstance(cond, dict):
        for k, v in cond.items():
            if k == "any":
                for x in v:
                    try:
                        ok = CE.holds(c, x)
                    except (CE.Unknown, KeyError, ValueError, TypeError, IndexError):
                        ok = False
                    if ok:
                        _true_atoms(c, x, out); break
            elif k == "all":
                _true_atoms(c, v, out)
            elif k == "not":
                out.append(("not", v))        # said as "not: ..." by _say
            elif k == "count_at_least":       # say the listed conditions that hold
                for x in v[1]:
                    if CE.holds(c, x): _true_atoms(c, x, out)
            else:
                out.append((k, v))
    return out


def _art(w):
    return ("an " if str(w)[0] in "aeiou" else "a ") + str(w)


def _say(c, k, v):
    H = lambda h: f"the {ORD(h)} house"
    lord = lambda h: f"the {ORD(h)} lord {c.lord(h)}"
    def name(p):
        if p.startswith("@L"):                # "@L5" -> the 5th lord Mars, "@L9/Moon" -> the lord of the 9th from the Moon
            h, _, frm = p[2:].partition("/")
            return f"the {ORD(int(h))} lord {'from the ' + frm + ', ' if frm else ''}{CE.lord_token(c, p)}"
        return {"@dasha": c.md, "@bhukti": c.ad}.get(p, p)
    L = [name(x) if isinstance(x, str) else x for x in v] if isinstance(v, list) else [name(v) if isinstance(v, str) else v]
    try:
        if k == "in_house": return f"{L[0]} in {H(L[1])}"
        if k in ("in_sign",): return f"{L[0]} in {L[1]}"
        if k == "lagna": return f"{L[0]} lagna"
        if k == "from_moon": return f"{L[0]} {ORD(L[1])} from the Moon"
        if k == "from_sun": return f"{L[0]} {ORD(L[1])} from the Sun"
        if k == "from_planet": return f"{L[0]} {ORD(L[2])} from {L[1]}"
        if k == "with": return f"{L[0]} joined with {L[1]}"
        if k == "aspected_by": return f"{L[0]} aspected by {L[1]}"
        if k == "aspects_house": return f"{L[0]} aspecting {H(L[1])}"
        if k == "lord_aspected_by": return f"{lord(L[0])} aspected by {L[1]}"
        if k == "lord_with": return f"{lord(L[0])} joined with {L[1]}"
        if k == "lord_in": return f"{lord(L[0])} in {H(L[1])}"
        if k == "lords_together": return f"{lord(L[0])} joined with {lord(L[1])}"
        if k == "lords_exchange": return f"{lord(L[0])} and {lord(L[1])} in each other's houses"
        if k == "dignity": return f"{L[0]} {'in its own sign' if L[1] == 'own' else L[1] if L[1] in ('exalted', 'debilitated') else 'in ' + _art(L[1]) + ' sign'}"
        if k == "lord_dignity": return f"{lord(L[0])} {'in its own sign' if L[1] == 'own' else L[1] if L[1] in ('exalted', 'debilitated') else 'in ' + _art(L[1]) + ' sign'}"
        if k in ("strong", "weak"): return f"{L[0]} {k}"
        if k in ("lord_strong", "lord_weak"): return f"{lord(L[0])} {k[5:]}"
        if k in ("malefic_in", "benefic_in"):
            grp = c.malefics() if k[0] == "m" else c.benefics()
            return f"{' and '.join(p for p in c.in_h(L[0]) if p in grp)} ({k[:7]}) in {H(L[0])}"
        if k in ("no_malefic_in", "no_benefic_in"): return f"no {k[3:10]} in {H(L[0])}"
        if k in ("house_aspected_by_malefic", "house_aspected_by_benefic"): return f"{H(L[0])} aspected by a {k[-7:]}"
        if k in ("kendra", "trikona", "dusthana"): return f"{L[0]} in {H(c.house(CE.lord_token(c, v)))} (a {k})"
        if k in ("lord_kendra", "lord_trikona", "lord_dusthana"): return f"{lord(L[0])} in {H(c.house(c.lord(L[0])))} (a {k[5:]})"
        if k == "in_navamsa": return f"{L[0]} in {L[1]} navamsa"
        if k == "navamsa_lord": return f"{L[0]} in a navamsa of {L[1]}"
        if k == "navamsa_lagna": return f"{L[0]} navamsa lagna"
        if k == "in_varga": return f"{L[1]} in {L[2]} in {L[0]}"
        if k == "empty_from": return f"no planet in the {ORD(L[1])} from {L[0]}"
        if k == "combust": return f"{L[0]} too close to the Sun"
        if k == "retrograde": return f"{L[0]} retrograde"
        if k == "alone": return f"{L[0]} alone in its sign"
        if k == "house_occupants_count": return f"{L[1]} planet{'s' if L[1] != 1 else ''} in {H(L[0])}"
        if k == "nakshatra": return f"birth star {L[0] if len(L) == 1 else c_star(c)}"
        if k == "in_nakshatra": return f"{L[0]} in {L[1]}"
        if k == "dasha": return f"{L[0]} main period"
        if k == "bhukti_from_dasha": return f"the sub-period planet is {ORD(L[0])} from the main-period planet"
        if k == "bhukti": return f"{L[0]} sub-period"
        if k == "dasha_lord_of": return f"main period of {lord(L[0])}"
        if k == "house_from_karakamsa": return f"{L[0]} {ORD(L[1])} from the karakamsha"
        if k == "karakamsa_sign": return f"karakamsha in {L[0]}"
        if k == "all_in_signs": return f"Sun to Saturn all in {', '.join(L)}"
        if k == "good_vargas_min": return f"{L[0]} in its own or exaltation sign in at least {L[1]} of the ten divisions"
        if k == "navamsa_dignity": return f"{L[0]} {L[1] if L[1] in ('exalted', 'debilitated') else 'in its own sign' if L[1] == 'own' else 'in ' + _art(L[1]) + ' sign'} in the navamsa"
        if k == "avastha": return f"{L[1]} in the {L[2]} state"
        if k == "degree_range": return f"{L[0]} between {L[1]} and {L[2]} degrees of its sign"
        if k == "paksha": return f"born in the {'bright' if L[0] == 'shukla' else 'dark'} half of the Moon"
        if k in ("tithi", "karana", "yoga", "vara", "pada"): return f"birth {k} matches" if len(L) > 1 else f"birth {k} {L[0]}"
        if k == "not": return "not present: " + " or ".join(dict.fromkeys(_flat(c, v)))
    except (KeyError, IndexError, TypeError):
        pass
    return f"{k.replace('_', ' ')}: {', '.join(map(str, L))}"


def _flat(c, cond) -> list:
    """every atom of a condition in words (used for what is absent)"""
    out = []
    if isinstance(cond, list):
        for x in cond: out += _flat(c, x)
    elif isinstance(cond, dict):
        for k, v in cond.items():
            out += _flat(c, v) if k in ("any", "all", "not") else [_plain(c, k, v)]
    return out[:4]


def _plain(c, k, v):
    if k in ("malefic_in", "benefic_in"):
        return f"a {k[:7]} in the {ORD(v)} house"
    if k in ("kendra", "trikona", "dusthana"):
        return f"the {ORD(int(v[2:].partition('/')[0]))} lord {CE.lord_token(c, v)} in a {k}" if v.startswith("@L") else f"{v} in a {k}"
    if k in ("lord_kendra", "lord_trikona", "lord_dusthana"):
        return f"the {ORD(v)} lord in a {k[5:]}"
    return _say(c, k, v)


def c_star(c):
    return CE._nak(c.L("Moon"))


def cause(c, e) -> str:
    if e["domain"] == "lal_kitab" and "cond" not in e:
        return f"{e['planet']} in the {ORD(e['house'])} house (Lal Kitab)"
    if not e.get("cond"):
        return f"{e.get('yoga')} yoga"
    xs = [s for s in (_say(c, k, v) for k, v in _true_atoms(c, e["cond"], [])) if s]
    return "; ".join(dict.fromkeys(xs)) or "the whole chart"


def planets_behind(c, e) -> set:
    if e["domain"] == "lal_kitab" and "cond" not in e:
        return {e["planet"]}
    out = set()
    for k, v in _true_atoms(c, e.get("cond") or [], []):
        if k != "not":
            CW.planets_named({k: v}, c, out)
    return out


# ------------------------------------------------------------------ one line, one finding
def line(i, c, stable=None, today_note=True) -> dict:
    e, r = _entries()[i], held().get(CW.base_id(i))
    m = CW.corpus_meta().get(CW.base_id(i), ("B", e.get("file"), ""))
    note = []
    if "#" in i:
        note.append("the verse lists several cases and only this part applies here: " + ", ".join(f"{t['key'].replace('_', ' ')} ({ {'+': 'good', '-': 'hard'}.get(t['tone'], 'mixed')})".replace("( ", "(") for t in CW.traits_of(e)))
    if float(e.get("weight") or 1) < 0.75:
        note.append("the condition is coded loosely, so trust it less")
    for f in ("age", "when", "timing"):
        if e.get(f):
            note.append("the book ties it to an age or a time of life; no timing method here has beaten chance")
            break
    return {"id": i, "text": (r or _corpus().get(CW.base_id(i), {})).get("content", ""), "ref": m[2], "book": m[1], "tier": m[0], "cause": cause(c, e),
            "share": (base().get("share") or {}).get(i, 0.0 if base() else None) if r and e["domain"] in BIRTH else None,     # only held-back birth rules were measured
             "held": bool(r), "why_held": (r or {}).get("held_back"),
            "planets": sorted(planets_behind(c, e), key=CW.PLANETS7.index), "note": "; ".join(note) or None,
            "time_ok": None if stable is None else i in stable, "theme": line_theme(i), "private": True}


@lru_cache(maxsize=1)
def _corpus():
    return {r["id"]: r for r in CL.load_all()}


def _opposites(key, tone, T):
    """rules on the other side: same key with the opposite tone, and the opposite keys of its axis"""
    out = []
    flip = {"+": "-", "-": "+"}.get(tone)
    if not flip:
        return out
    if (key, flip) in T:
        out.append((key, flip))
    for pk, mk in CW.AXES.values():      # a key can sit on more than one axis (happy: fortune and mood)
        if key in pk + mk:               # a minus-side key carries tone "-" when it is present, so the tone alone gives the side
            out += [(k, flip) for k in pk + mk if (k, flip) in T]
    return list(dict.fromkeys(out))


@lru_cache(maxsize=1)
def _vocab():
    import classical_match as CM
    return CM.data()["vocab"]


def client_never(key) -> bool:
    """True when no client report may show this trait at all"""
    import report_pack as RP
    v = _vocab().get(key)
    return not v or not v.get("client") or v["theme"] in RP.BANNED_THEMES


def say_key(key, tone) -> str:
    words = key.replace("_", " ").replace("balarishta", "danger in infancy").replace("arishta cancelled", "early danger cancelled").replace("arishta cancel", "early danger cancelled")
    ax = CW.KEY_AXIS.get(key)
    plus = ax and ax[1] == "+" or (_vocab().get(key) or {}).get("tone") == "+"
    if tone == "-" and plus:
        words = "less of: " + words
    elif tone == "+" and ax and ax[1] == "-":
        words = "free from: " + words
    return words[0].upper() + words[1:]


def findings(ids, c, stable) -> list:
    T = tally(ids)
    out = []
    for (key, tone), x in T.items():
        h = [i for i in x["ids"] if is_held(i)]
        if not h or tone == "~" or key in NOT_A_TRAIT:
            continue
        pct = percentile(key, tone, x["score"])
        if not (client_never(key) or len(h) * 2 >= len(x["ids"])):
            continue                         # the client reports already carry this one
        opp = _opposites(key, tone, T)
        opct = max([percentile(k, t, T[(k, t)]["score"]) or 0 for k, t in opp], default=0)
        osc = sum(T[o]["score"] for o in opp)
        q = (base().get("scores") or {}).get(f"{key}|{tone}")
        rank = sorted(h, key=lambda i: (-(x["ids"][i] * (1 - (base().get("share") or {}).get(i, 0.0))), i))
        planets = Counter()
        for i in x["ids"]:
            for p in planets_behind(c, _entries()[i]):
                planets[p] += x["ids"][i]
        oppids = sorted({(-s, i) for o in opp for i, s in T[o]["ids"].items()})
        out.append({"key": key, "tone": tone, "title": say_key(key, tone), "contested": bool(opp) and opct >= (pct or 0), "theme": theme_of(key), "score": round(x["score"], 2), "pct": pct, "times_usual": round(x["score"] / q[10], 1) if q and q[10] else None,
                    "books": sorted(x["books"]), "n_rules": len(x["ids"]), "n_held": len(h), "stable_share": round(sum(i in stable for i in x["ids"]) / len(x["ids"]), 2),
                    "level": "strong" if (pct or 0) >= STRONG and len(x["books"]) >= MIN_BOOKS else "marked" if (pct or 0) >= MARKED and len(x["books"]) >= MIN_BOOKS else "usual",
                    "rules": rank, "planets": [p for p, _ in sorted(planets.items(), key=lambda z: (-z[1], z[0]))],
                    "against": {"score": round(osc, 2), "n_rules": len(oppids), "ids": [i for _, i in oppids[:3]]}, "private": True})
    out.sort(key=lambda f: (-(f["pct"] or 0), -f["score"], f["key"], f["tone"]))
    return out


# ------------------------------------------------------------------ other held-back layers
def lore_held(b, v) -> list:
    """Verse lines connected.lore drops: BPHS 24 house lords, BPHS 25 upagrahas, harsh birth-star classes"""
    import classical as C
    import connected as CN
    import nakshatra_lore as NL
    P = {p["name"]: p for p in v["planets"]}
    out = []
    def add(x, src, chart):
        for l in x["lines"]:
            harsh = CN.HARSH.search(l["text"])
            if l.get("held_back") or harsh:
                out.append({"text": l["text"], "ref": l["ref"], "cause": chart, "source": src, "private": True,
                            "why_held": "stopped by the word gate" if l.get("held_back") else f"harsh word ({harsh.group(0)})"})
    for h in v["houses"]:
        if h["lord"] in P:
            n = P[h["lord"]]["house"]
            add(NL.bhava_lord_verse(h["house"], n, include_held_back=True), "BPHS 24", f"{ORD(h['house'])} lord {h['lord']} in the {ORD(n)} house")
    for name, u in C.upagrahas(b, v).items():
        if name != "Mandi":
            add(NL.upagraha_house_verse(name, u["house"], include_held_back=True), "BPHS 25", f"{name} in the {ORD(u['house'])} house")
    star = P["Moon"]["nakshatra"]
    for x in NL.star_class_work(star)["classes"]:
        if x["held_back"]:
            out.append({"text": f"The birth star belongs to the {x['class']} class, whose listed work is harsh.", "ref": x["source"], "cause": f"birth star {star}",
                        "source": "Brihat Samhita star class", "why_held": "harsh class", "private": True})
    return out


def schools(c, facts, wealth=None) -> dict:
    """engine/paths.py on the parts of life that never reach a client: each school alone, then weighed"""
    import paths as PTH
    import report_pack as RP
    R = PTH.read(c, facts, wealth)
    return {"axes": {ax: dict(x, client_sees=ax in RP.CLIENT_AXES) for ax, x in R["axes"].items()}, "names": PTH.SCHOOL_EN, "weights": PTH.SCHOOL_W}


def remedies_held(b, c, on) -> dict:
    """Book remedies kept from clients that are tied to a placement in this chart (remedy_texts matching)"""
    import remedy_texts as RT
    house_of = {p: c.house(p) for p in CW.PLANETS7}
    rows, unsafe = [], 0
    for r in held().values():
        if r.get("kind") not in ("remedy", "conduct") or r.get("planet") not in house_of:
            continue
        f = f"{r.get('for') or ''} {r.get('when') or ''}"
        p = r["planet"]
        by_house = re.search(r"\bhouse\s*\d|\b\d{1,2}(st|nd|rd|th)\b", f, re.I) and RT._house_ok(dict(r, **{"for": re.sub(r"\b(\d{1,2})(st|nd|rd|th)\b", r"house \1", str(r.get("for") or ""))}), house_of)
        by_sign = re.search(r"\b" + p + r"\b[^.;]{0,12}\bin\s+" + SIGNS[c.sign[p]] + r"\b", f, re.I)
        by_period = c.md and re.search(rf"\b{c.md}\s*/\s*{c.ad}\b", str(r.get("when") or ""))
        if not (by_house and re.search(r"\b" + p + r"\b", f, re.I) or by_sign or by_period):
            continue
        if UNSAFE.search(" ".join(str(r.get(k) or "") for k in ("content", "for", "claimed_result", "why"))):
            unsafe += 1
            continue
        rows.append({"id": r["id"], "planet": p, "for": r.get("for"), "text": r["content"], "ref": r.get("ref"), "tier": r.get("tier"), "why_held": r["held_back"], "private": True})
    rows.sort(key=lambda x: (CW.PLANETS7.index(x["planet"]), x["id"]))
    return {"rows": rows, "unsafe_not_printed": unsafe}


def periods(c, v, on, years=3) -> list:
    """Held-back period lines for the running and coming sub-periods; lifespan, health and family lines carry no dates"""
    end = (date.fromisoformat(on) + timedelta(days=365 * years)).isoformat()
    out = []
    old = c.md, c.ad
    for m in v["vimshottari"]["mahadashas"]:
        for s in m.get("sub", []):
            if not (s["end"][:10] > on and s["start"][:10] < end):
                continue
            c.md, c.ad = m["lord"], s["lord"]
            dated, undated = [], []
            for i in fire(c, None, ("period",)):
                if not is_held(i):
                    continue
                e = _entries()[i]
                bh = any(k in ("bhukti", "bhukti_from_dasha") for k, _ in _true_atoms(c, e["cond"], [])) or "@bhukti" in json.dumps(e["cond"])
                th = {theme_of(t["key"]) for t in CW.traits_of(e)} or {"other"}
                hard = th & UNDATED or CL.gate_hits(dict(held()[CW.base_id(i)], kind="rule"))and re.search(r"death|die|dies|dead|fatal|lifespan|widow", held()[CW.base_id(i)]["content"], re.I) \
                    or KIN_HARM.search(held()[CW.base_id(i)]["content"])
                l = dict(line(i, c), sub_period_rule=bh, themes=sorted(th))
                (undated if hard else dated).append(l)
            out.append({"md": m["lord"], "ad": s["lord"], "start": s["start"][:10], "end": s["end"][:10], "now": s["start"][:10] <= on < s["end"][:10],
                        "lines": sorted([l for l in dated if l["sub_period_rule"]], key=lambda l: l["id"]),
                        "main_period_lines": sorted([l for l in dated if not l["sub_period_rule"]], key=lambda l: l["id"]),
                        "undated": sorted(undated, key=lambda l: l["id"])})
    c.md, c.ad = old
    return out


def steps(b, on, planets: list, titles: dict) -> dict:
    """What the engine allows for each planet behind a finding (remedy_path.path): how it is read, and safe steps"""
    import remedy_path as RPATH
    ctx = RPATH._ctx(b, on)
    out = {}
    for p in planets:
        d = ctx["P"][p]
        hs = sorted({d["house"]} | set(d.get("owns", [])))
        x = RPATH.path(p, titles.get(p, "this part of life"), hs, ctx, used=set())
        x["steps"] = [s for s in x["steps"] if s["kind"] != "prayer"]       # prayer needs the balance check of the client reports
        x["chart"] = x["chart"].replace(f"{p} rules your  and sits", f"{p} sits")          # nodes rule no house
        out[p] = {k: x[k] for k in ("planet", "mode", "chart", "mechanism", "why_mode", "steps", "expect", "check")}
    return out


def line_theme(i) -> str:
    ks = [t["key"] for t in CW.traits_of(_entries()[i])]
    if ks:
        n = Counter(theme_of(k) for k in ks)
        return min(n, key=lambda k: (k == "other", ORDER.index(k)))
    return theme_of((held().get(CW.base_id(i)) or {}).get("content", ""))


def coverage(c_ids, unknown=frozenset()) -> dict:
    """Where all held-back rules went for this chart; the parts add up to the total"""
    H, E, all_ = held(), _entries(), CE.coded()
    state = {}
    rank = {"holds": 5, "does not hold": 4, "part of the condition cannot be tested": 3, "other": 2}
    fired = {CW.base_id(i) for i in c_ids}
    WHERE = {"prashna": "needs a question asked at a moment", "muhurta": "needs a day to be chosen", "vastu": "needs a house plan", "omen": "needs something seen or heard",
             "swara": "needs the breath at a moment", "numbers": "name and number rules", "transit": "planets of a given day", "annual": "yearly chart", "remedy": "remedies and rites",
             "method": "definitions and methods", "note": "notes, not predictions"}
    for i, e in all_.items():
        k = CW.base_id(i)
        if k not in H:
            continue
        s = ("holds" if k in fired else "does not hold" if i in E and i not in unknown else "part of the condition cannot be tested" if e["domain"] in BIRTH + ("period",) else WHERE.get(e["domain"], e["domain"]))
        if k not in state or rank.get(s, 2) > rank.get(state[k], 2):
            state[k] = s
    n = Counter(state.values())
    n["not coded as a condition"] = len(H) - len(state)
    return {"held_back_total": len(H), "corpus_total": len(CL.load_all()), "where": dict(sorted(n.items(), key=lambda z: -z[1]))}


def read(b: BirthData, on: str, female=None, gender=None) -> dict:
    import birth_facts as BF
    import classical_links as LINKS
    if gender in ("male", "female"):
        female = gender == "female"
    v = vedic_chart(b)
    md = next((m for m in v["vimshottari"]["mahadashas"] if m["start"][:10] <= on < m["end"][:10]), None)
    ad = next((s for s in (md or {}).get("sub", []) if s["start"][:10] <= on < s["end"][:10]), None)
    c = _chart(b, v, female, md and md["lord"], ad and ad["lord"])
    F = BF.facts(b)
    ids = fire(c, F)
    # birth time off by 5 minutes either way: does the rule still hold?
    from datetime import datetime
    near = []
    for dm in (-5, 5):
        t = datetime(b.year, b.month, b.day, b.hour, b.minute) + timedelta(minutes=dm)
        b2 = BirthData(t.year, t.month, t.day, t.hour, t.minute, b.tz_hours, b.lat, b.lon)
        near.append(set(fire(_chart(b2, None, female), BF.facts(b2))))
    stable = set(ids) & near[0] & near[1]
    bts = LINKS.birth_time_stability(b)
    fs = findings(ids, c, stable)
    h = [i for i in ids if is_held(i)]
    per = periods(c, v, on)
    now = next((p for p in per if p["now"]), None)
    unknown = {i for i, e in _entries().items() if e["domain"] in BIRTH and is_held(i) and CE.evaluate(e, c, F) is None}
    pids = [l["id"] for p in per if p["now"] for l in p["lines"] + p["main_period_lines"] + p["undated"]]
    marked = [f for f in fs if f["level"] != "usual"]
    lead = [p for p in CW.PLANETS7 if any(p in f["planets"][:1] for f in marked)]
    bn = base()
    return {"version": VERSION, "private": True, "for_clients": False, "on": on,
            "gates": {"lagna": v["lagna"]["sign"], "lagna_stable": bts["lagna_stable"], "unstable_vargas": bts["unstable_vargas"], "sex_given": female is not None,
                      "base_charts": bn.get("n"), "base_current": bn.get("rules") == len(_entries())},
            "placements": [{"planet": p["name"], "sign": p["sign"], "house": p["house"]} for p in v["planets"] if p["name"] in CW.PLANETS7],
            "running": now and {k: now[k] for k in ("md", "ad", "start", "end")},
            "findings": fs, "lines": {i: line(i, c, stable) for i in dict.fromkeys(h + [i for f in fs for i in f["against"]["ids"]])}, "held_ids": h,
            "schools": schools(c, F, _wealth(b, on)), "periods": per, "lore": lore_held(b, v), "remedies": remedies_held(b, c, on),
            "steps": steps(b, on, lead, {}), "handle": HANDLE, "coverage": coverage(h + pids, unknown)}


def _wealth(b, on):
    import wealth as WL
    return WL.wealth(b, on)


if __name__ == "__main__":
    if "--base" in sys.argv:
        r = build_base()
        print(len(r["share"]), "held-back rules seen,", len(r["scores"]), "traits,", r["rules"], "rules tested")
