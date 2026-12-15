"""Book rules on a birth chart (batch 1, 15 Dec 2026): match, weigh, agree, compare.

Data: rules/classical_placements.json, built from rules/corpus/ (the classical texts read by the knowledge scout).
Each entry is one book rule turned into a chart condition (planet in house / sign / from Moon or Sun, lagna,
dignity, conjunction, aspect) plus traits from one reviewed vocabulary. Nothing here is written by hand: every
line a report prints comes from a matched rule (owner's rule-only reports, 14 Dec 2026).

How it weighs, the way a working astrologer reads the books, each step itself from a text:
  1. Dignity scales results. Saravali 5.25-26: an exalted planet gives the good results in full, moolatrikona
     three quarters, own sign half, friend's sign a quarter, enemy sign little, debilitated none; bad results
     the other way round. Phaladeepika 9.19: a neutral's sign gives no marked result either way (both low).
  2. Phaladeepika 9.20: a vargottama planet acts as in its own sign; a retrograde planet gives exaltation-like
     results even in an enemy or debility sign (applied to the good side).
  3. Hora Sara 3.36: a combust planet does not give the good results of its houses or yogas.
  4. Brihat Jataka 17.13: sign results come in full only when the planet and its sign lord are strong (applied to
     rules that name a sign). Uttara Kalamrita 6.20-21: Rahu and Ketu take their sign lord's strength.
     Rules that name only the lagna sign carry no planet, so they get a middle weight; a list of lagnas that
     stands for "planet X as lord of the Nth" is weighed by planet X.
  Batch 2 atoms: house lords count signs from the lagna; benefics are Jupiter, Venus, Mercury (always) and the
  waxing Moon; malefics are Sun, Mars, Saturn, Rahu, Ketu and the waning Moon; aspects on houses include the
  nodes' 5th and 9th; a strong Moon is waxing and not in Scorpio, a weak Moon waning or in Scorpio.
  Batch 4 atom: from_planet [X, Y, n] is true when X sits in the nth sign counted from Y's sign (Y = 1st);
  both planets are named, so both are weighed.
  Batch 5 atoms: meets_first [X, Y] (Nadi "X meets Y first"): counting forward from X's sign, the first sign that
  holds any planet holds Y (X's own sign is not counted); empty_from [X, n]: no planet in the nth sign from X;
  lord_strong h / lord_weak h: the lord of house h is strong / weak as above.
  5. Agreement: a trait is shown to a client only when at least two different books give it for this chart, each
     with a weight above zero (a combust or debilitated planet's book does not count).
  6. Contradictions: when books give opposite traits (vocab "opposes"), the weaker side is dropped and the
     clash is logged for Sakshi; if they are close, both are dropped.
  7. Base rate: classical texts praise most placements, so a trait is shown only when this chart's score is
     clearly above what typical charts get (BASE, from a fixed sample of charts).
"""
from __future__ import annotations
import json, os, random, sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
DATA = os.path.join(HERE, "..", "rules", "classical_placements.json")

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius",
         "Capricorn", "Aquarius", "Pisces"]
LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
MOOLA = {"Sun": 4, "Moon": 1, "Mars": 0, "Mercury": 5, "Jupiter": 8, "Venus": 6, "Saturn": 10}
OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5], "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]}
# natural friendship (BPHS 3.55); used for friend / neutral / enemy sign
FRIEND = {"Sun": {"Moon", "Mars", "Jupiter"}, "Moon": {"Sun", "Mercury"}, "Mars": {"Sun", "Moon", "Jupiter"},
          "Mercury": {"Sun", "Venus"}, "Jupiter": {"Sun", "Moon", "Mars"}, "Venus": {"Mercury", "Saturn"},
          "Saturn": {"Mercury", "Venus"}}
ENEMY = {"Sun": {"Venus", "Saturn"}, "Moon": set(), "Mars": {"Mercury"}, "Mercury": {"Moon"},
         "Jupiter": {"Mercury", "Venus"}, "Venus": {"Sun", "Moon"}, "Saturn": {"Sun", "Moon", "Mars"}}
# Saravali 5.25 (good) and 5.26 (bad); neutral low on both sides (Phaladeepika 9.19)
GOOD_W = {"exalted": 1.0, "moolatrikona": 0.75, "own": 0.5, "friend": 0.25, "neutral": 0.15, "enemy": 0.12, "debilitated": 0.0}
BAD_W = {"exalted": 0.0, "moolatrikona": 0.12, "own": 0.18, "friend": 0.25, "neutral": 0.15, "enemy": 0.75, "debilitated": 1.0}
SHOW_THEMES = None          # client themes come from vocab "client"
MIN_BOOKS = 2

BOOK_FAMILY = [("saravali", "Saravali"), ("hora_sara", "Hora Sara"), ("jataka_parijata", "Jataka Parijata"),
               ("bphs", "BPHS"), ("brihat_jataka", "Brihat Jataka"), ("phaladeepika", "Phaladeepika"),
               ("bhrigu_sutras", "Bhrigu Sutras"), ("bhavartha_ratnakara", "Bhavartha Ratnakara"),
               ("uttara_kalamrita", "Uttara Kalamrita"),
               ("sarvartha_chintamani", "Sarvartha Chintamani"), ("jataka_tattva", "Jataka Tattva"),
               ("mansagari", "Mansagari"), ("hora_ratnam", "Hora Ratnam"), ("laghu_parashari", "Laghu Parashari"),
               ("kalaprakashika", "Kalaprakashika"), ("nadi", "Nadi"), ("jaimini_sutras", "Jaimini Sutras")]


def family(book: str) -> str:
    for pre, name in BOOK_FAMILY:
        if book.startswith(pre):
            return name
    return book


@lru_cache(maxsize=1)
def data():
    return json.load(open(DATA, encoding="utf-8"))


def dignity_of(p: str, s: int) -> str:
    if p in EXALT:
        if s == EXALT[p]:
            return "exalted"
        if s == (EXALT[p] + 6) % 12:
            return "debilitated"
    if p in MOOLA and s == MOOLA[p]:
        return "moolatrikona"
    if s in OWN.get(p, []):
        return "own"
    if p not in FRIEND:
        return "neutral"
    lord = LORD[s]
    return "friend" if lord in FRIEND[p] else "enemy" if lord in ENEMY[p] else "neutral"


def aspects(p: str, from_sign: int) -> set:
    """Full whole-sign graha drishti (BPHS 26), as engine/analysis.aspects_of."""
    offs = {7} | {"Mars": {4, 8}, "Jupiter": {5, 9}, "Saturn": {3, 10}, "Rahu": {5, 9}, "Ketu": {5, 9}}.get(p, set())
    return {(from_sign + o - 1) % 12 for o in offs}


class Chart:
    """Minimal birth-chart facts: sign index per planet, lagna sign index, combust and vargottama sets."""
    def __init__(self, sign: dict, lagna: int, combust=(), vargottama=(), retro=(), waxing=None,
                 nav=None, nav_lagna=None, drek=None, md=None, ad=None):
        self.sign, self.lagna = dict(sign), lagna
        self.nav, self.nav_lagna, self.drek = dict(nav or {}), nav_lagna, dict(drek or {})   # batch 3: D9, D3
        self.md, self.ad = md, ad                                                          # running Vimshottari lords
        self.combust, self.vargottama, self.retro = set(combust), set(vargottama), set(retro) - {"Rahu", "Ketu"}
        # waxing Moon: Moon 1-7 signs from the Sun (whole sign) when the exact phase is not given
        self.waxing = waxing if waxing is not None else 1 <= (self.sign["Moon"] - self.sign["Sun"]) % 12 <= 6

    def lord(self, h):
        return LORD[(self.lagna + h - 1) % 12]

    def benefics(self):
        return {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if self.waxing else set())

    def malefics(self):
        return {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if self.waxing else {"Moon"})

    def in_h(self, h):
        return [p for p in self.sign if self.house(p) == h]

    def strong(self, p):
        if p == "Moon":                                 # the Moon's strength is read from its phase (paksha bala)
            return self.waxing and self.sign[p] != 7
        return (dignity_of(p, self.sign[p]) in ("exalted", "moolatrikona", "own") or self.sign[p] in OWN.get(p, [])) and p not in self.combust

    def weak(self, p):
        if p == "Moon":
            return (not self.waxing) or self.sign[p] == 7
        return dignity_of(p, self.sign[p]) in ("debilitated", "enemy") or p in self.combust

    @classmethod
    def from_analysis(cls, r: dict):
        sg = {p: SIGNS.index(d["sign"]) for p, d in r["planets"].items()}
        lag = SIGNS.index(r["chart"]["lagna"]["sign"])
        comb = [p for p, d in r["planets"].items() if "combust" in (d.get("strength_notes") or []) or d.get("combust")]
        varg = [p for p, d in r["planets"].items() if "vargottama" in (d.get("strength_notes") or [])]
        rt = [p for p, d in r["planets"].items() if d.get("retrograde")]
        lon = {p["name"]: p["longitude"] for p in r["chart"]["planets"]}
        wax = ((lon["Moon"] - lon["Sun"]) % 360) < 180 if "Moon" in lon and "Sun" in lon else None
        nav = {p["name"]: SIGNS.index(p["navamsa"]) for p in r["chart"]["planets"] if p.get("navamsa") in SIGNS}
        L = r["chart"]["lagna"]
        drek = {n: drekkana(x) for n, x in list(lon.items()) + [("Lagna", L["longitude"])]}
        md = r["dasha"][0]["md"] if r.get("dasha") else None
        ad = r["dasha"][0]["ad"] if r.get("dasha") else None
        return cls(sg, lag, comb, varg, rt, wax, nav, SIGNS.index(L["navamsa"]) if L.get("navamsa") in SIGNS else None, drek, md, ad)

    def house(self, p):
        return (self.sign[p] - self.lagna) % 12 + 1

    def rel(self, p, base):
        return (self.sign[p] - self.sign[base]) % 12 + 1

    def dig(self, p):
        if p in ("Rahu", "Ketu"):                      # Uttara Kalamrita 6.20-21: nodes act through their sign lord
            return self.dig(LORD[self.sign[p]])
        d = dignity_of(p, self.sign[p])
        if p in self.vargottama and GOOD_W[d] < GOOD_W["own"]:
            d = "own"                                  # Phaladeepika 9.20
        return d


def drekkana(lon: float) -> int:
    """Parashari drekkana: first third the sign itself, second the 5th from it, third the 9th."""
    s, d = int(lon // 30) % 12, lon % 30
    return (s + (0 if d < 10 else 4 if d < 20 else 8)) % 12


def _sub(c, v):
    """'@dasha' / '@bhukti' stand for the running mahadasha / sub-period lord."""
    sub = {"@dasha": c.md, "@bhukti": c.ad}
    if isinstance(v, list):
        return [sub.get(x, x) if isinstance(x, str) else x for x in v]
    return sub.get(v, v) if isinstance(v, str) else v


def atom(c: Chart, a: dict) -> bool:
    (k, v), = a.items()
    v = _sub(c, v)
    if v is None or (isinstance(v, list) and None in v):
        return False
    # batch 3: divisional charts and the running period
    if k == "in_navamsa": return v[0] in c.nav and c.nav[v[0]] == SIGNS.index(v[1])
    if k == "navamsa_lagna": return c.nav_lagna == SIGNS.index(v)
    if k == "navamsa_dignity":
        if v[0] not in c.nav: return False
        d = dignity_of(v[0], c.nav[v[0]])
        return d == v[1] or (v[1] == "own" and c.nav[v[0]] in OWN.get(v[0], []))
    if k == "navamsa_lord": return v[0] in c.nav and LORD[c.nav[v[0]]] == v[1]
    if k == "vargottama": return v in c.nav and c.nav[v] == c.sign[v]
    if k == "in_drekkana": return v[0] in c.drek and c.drek[v[0]] == SIGNS.index(v[1])
    if k == "dasha": return c.md == v
    if k == "bhukti": return c.ad == v
    if k == "bhukti_from_dasha": return c.md is not None and c.ad is not None and c.rel(c.ad, c.md) == v
    if k == "dasha_lord_of": return c.md is not None and c.lord(v) == c.md
    if k == "in_house": return c.house(v[0]) == v[1]
    if k == "from_moon": return c.rel(v[0], "Moon") == v[1]
    if k == "from_sun": return c.rel(v[0], "Sun") == v[1]
    if k == "from_planet": return c.rel(v[0], v[1]) == v[2]      # batch 4: X in the nth sign from Y (Nadi, Mansagari)
    if k == "in_sign": return c.sign[v[0]] == SIGNS.index(v[1])
    if k == "not_in_sign": return c.sign[v[0]] != SIGNS.index(v[1])
    if k == "lagna": return c.lagna == SIGNS.index(v)
    if k == "dignity":
        d = dignity_of(v[0], c.sign[v[0]])
        return d == v[1] or (v[1] == "own" and c.sign[v[0]] in OWN.get(v[0], []))   # a moolatrikona sign is also own
    if k == "with": return c.sign[v[0]] == c.sign[v[1]]
    if k == "not_with": return c.sign[v[0]] != c.sign[v[1]]
    if k == "aspected_by": return c.sign[v[0]] in aspects(v[1], c.sign[v[1]])
    if k == "aspects_house": return (c.lagna + v[1] - 1) % 12 in aspects(v[0], c.sign[v[0]])
    if k == "alone": return not any(q != v and q not in ("Rahu", "Ketu") and c.sign[q] == c.sign[v] for q in c.sign)
    # batch 2: house lords, benefic / malefic groups, kendra / trikona / dusthana, strong / weak
    if k == "lord_in": return c.house(c.lord(v[0])) == v[1]
    if k == "lords_together": a, b = c.lord(v[0]), c.lord(v[1]); return a != b and c.sign[a] == c.sign[b]
    if k == "lord_with": a = c.lord(v[0]); return a != v[1] and c.sign[a] == c.sign[v[1]]
    if k == "lord_dignity":
        a = c.lord(v[0]); d = dignity_of(a, c.sign[a])
        return d == v[1] or (v[1] == "own" and c.sign[a] in OWN.get(a, []))
    if k == "lord_aspected_by": a = c.lord(v[0]); return c.sign[a] in aspects(v[1], c.sign[v[1]])
    if k == "lords_exchange":
        a, b = c.lord(v[0]), c.lord(v[1])
        return a != b and c.house(a) == v[1] and c.house(b) == v[0]
    if k == "benefic_in": return any(p in c.benefics() for p in c.in_h(v))
    if k == "malefic_in": return any(p in c.malefics() for p in c.in_h(v))
    if k == "no_malefic_in": return not any(p in c.malefics() for p in c.in_h(v))
    if k == "no_benefic_in": return not any(p in c.benefics() for p in c.in_h(v))
    if k in ("house_aspected_by_benefic", "house_aspected_by_malefic"):
        grp = c.benefics() if k.endswith("benefic") else c.malefics()
        hs = (c.lagna + v - 1) % 12
        return any(hs in aspects(p, c.sign[p]) for p in grp)
    if k == "strong": return c.strong(v)
    if k == "weak": return c.weak(v)
    if k in ("kendra", "trikona", "dusthana"): return c.house(v) in KTD[k]
    if k in ("lord_kendra", "lord_trikona", "lord_dusthana"): return c.house(c.lord(v)) in KTD[k[5:]]
    # batch 5 (Hora Ratnam, Nadi, Jataka Tattva, Sarvartha Chintamani)
    if k == "lord_strong": return c.strong(c.lord(v))
    if k == "lord_weak": return c.weak(c.lord(v))
    if k == "empty_from": return not any(q != v[0] and c.rel(q, v[0]) == v[1] for q in c.sign)
    if k == "meets_first":                              # Nadi: moving forward from X, the first occupied sign holds Y
        for n in range(2, 13):
            here = [q for q in c.sign if q != v[0] and c.rel(q, v[0]) == n]
            if here:
                return v[1] in here
        return False
    raise ValueError("unknown atom " + k)


KTD = {"kendra": (1, 4, 7, 10), "trikona": (1, 5, 9), "dusthana": (6, 8, 12)}


def holds(c: Chart, cond: dict) -> bool:
    if "any" in cond:
        return any(holds(c, b) for b in cond["any"])
    return all(atom(c, a) for a in cond["all"])


PLANETS = {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"}


def planets_in(cond: dict, c: "Chart" = None) -> list:
    """The planets a rule's result rests on: those named, and the lords of the houses it names (batch 2)."""
    out = []
    for br in cond.get("any", [cond]):
        if c is not None and len(cond.get("any", [])) > 1 and not all(atom(c, a) for a in br["all"]):
            continue                                    # weigh only the branch that holds
        for a in br["all"]:
            (k, v), = a.items()
            if k == "lagna": out.append("@lagna")
            elif k in ("dasha", "bhukti", "vargottama"): out.append(v)
            elif k in ("bhukti_from_dasha", "dasha_lord_of"):
                if c is not None and c.md: out.append(c.md)
            elif k == "navamsa_lagna":                       # weighed by the navamsa-lagna lord, never the running dasha
                if c is not None and c.nav_lagna is not None: out.append(LORD[c.nav_lagna])
            elif k in ("alone", "strong", "weak", "kendra", "trikona", "dusthana"): out.append(v)
            elif k.startswith("lord") and c is not None:
                hs = v if isinstance(v, list) else [v]
                if k in ("lords_together", "lords_exchange"):
                    out += [c.lord(hs[0]), c.lord(hs[1])]          # both lords are named
                else:
                    out.append(c.lord(hs[0]))                      # lord_in [10, 4]: only the 10th lord is the subject
                    if k == "lord_with": out.append(hs[1])
            elif k in ("benefic_in", "malefic_in", "no_malefic_in", "no_benefic_in", "house_aspected_by_benefic", "house_aspected_by_malefic"):
                continue
            elif isinstance(v, list): out += [x for x in v if x in PLANETS or x in ("@dasha", "@bhukti")]
    return list(dict.fromkeys(out))


def weights(c: Chart, cond: dict):
    """(good, bad) multipliers for a matched rule, from the dignity of the planets it names (steps 1-4)."""
    ps = [x for x in (_sub(c, p) for p in planets_in(cond, c)) if x]
    if ps == ["@lagna"] and "any" in cond and all(list(a)[0] == "lagna" for br in cond["any"] for a in br["all"]):
        lags = [SIGNS.index(br["all"][0]["lagna"]) for br in cond["any"]]
        for p in PLANETS - {"Rahu", "Ketu"}:            # "Venus as 11th lord" written as a list of lagnas: weigh Venus
            if any(all(LORD[(L + h - 1) % 12] == p for L in lags) for h in range(1, 13)):
                ps = [p]; break
    gs, bs = [], []
    for p in ps:
        if p == "@lagna":
            continue
        d = c.dig(p)
        g, b = GOOD_W[d], BAD_W[d]
        if p in c.retro:
            g = GOOD_W["exalted"]                       # Phaladeepika 9.20
        if p in c.combust and p != "Moon":
            g = 0.0                                     # Hora Sara 3.36
        if any("in_sign" in a and a["in_sign"][0] == p for br in cond.get("any", [cond]) for a in br["all"]):
            ld = LORD[c.sign[p]]                        # Brihat Jataka 17.13: sign lord must be strong too
            if ld != p:
                g = (g + GOOD_W[c.dig(ld)]) / 2
        gs.append(g); bs.append(b)
    if not gs:
        return 0.5, 0.5
    return sum(gs) / len(gs), sum(bs) / len(bs)


NAV_ATOMS = {"in_navamsa", "navamsa_lagna", "navamsa_dignity", "navamsa_lord", "vargottama", "in_drekkana"}
HOUSE_ATOMS = {"in_house", "lagna", "aspects_house", "navamsa_lagna", "dasha_lord_of", "lord_in", "lords_together", "lord_with", "lord_dignity",
               "lord_aspected_by", "lords_exchange", "benefic_in", "malefic_in", "no_malefic_in", "no_benefic_in",
               "house_aspected_by_benefic", "house_aspected_by_malefic", "kendra", "trikona", "dusthana",
               "lord_kendra", "lord_trikona", "lord_dusthana", "lord_strong", "lord_weak"}


def uses_lagna(cond: dict) -> bool:
    return any(list(a)[0] in HOUSE_ATOMS for br in cond.get("any", [cond]) for a in br["all"])


def uses_nav(cond: dict) -> bool:
    return any(list(a)[0] in NAV_ATOMS for br in cond.get("any", [cond]) for a in br["all"])


def match(c: Chart, lagna_ok: bool = True, nav_ok: bool = True, period: bool = False):
    """Every rule whose condition holds, with its weights. With an unsure birth time (lagna changes within the
    checked minutes) rules that need the lagna or houses are skipped; with an unsure navamsa, D9/D3 rules too.
    period=False: birth-chart rules; period=True: results of the running dasha (batch 3)."""
    out = []
    for r in data()["rules"]:
        if bool(r.get("period")) != period:
            continue
        if not lagna_ok and uses_lagna(r["cond"]):
            continue
        if not nav_ok and uses_nav(r["cond"]):
            continue
        if holds(c, r["cond"]):
            g, b = weights(c, r["cond"])
            out.append(dict(r, good=round(g, 3), bad=round(b, 3)))
    return out


def scores(matched):
    """Per trait key: score = sum over books of that book's best weight; plus the rules behind it."""
    V = data()["vocab"]
    best = {}
    for r in matched:
        for t in r["traits"]:
            w = r["bad"] if t["tone"] == "-" else r["good"]          # a neutral result also needs a planet able to give it
            if w <= 0:
                continue                                              # step 5: a book at zero weight does not count
            fam = family(r["book"])
            k = t["key"]
            e = best.setdefault(k, {})
            if w > e.get(fam, (-1, None))[0]:
                e[fam] = (w, r)
    out = {}
    for k, e in best.items():
        out[k] = {"key": k, "score": round(sum(w for w, _ in e.values()), 3), "books": sorted(e),
                  "rules": [{"id": r["id"], "ref": r["ref"], "weight": round(w, 3)} for w, r in e.values()],
                  "tone": V[k]["tone"], "theme": V[k]["theme"], "client": V[k]["client"]}
    return out


def sample_charts(n=400, seed=1515):
    """Fixed random sample of real sky positions (uniform dates 1950-2010) for the base rate."""
    from chart import BirthData, vedic_chart
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        b = BirthData(rng.randint(1950, 2010), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23),
                      rng.randint(0, 59), 5.5, 28.61, 77.21)
        v = vedic_chart(b)
        sg = {p["name"]: SIGNS.index(p["sign"]) for p in v["planets"]}
        sun = next(p for p in v["planets"] if p["name"] == "Sun")["longitude"]
        comb = [p["name"] for p in v["planets"] if p["name"] in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")
                and min(abs(p["longitude"] - sun) % 360, 360 - abs(p["longitude"] - sun) % 360) < {"Mars": 17, "Mercury": 14, "Jupiter": 11, "Venus": 10, "Saturn": 15}[p["name"]]]
        varg = [p["name"] for p in v["planets"] if p.get("navamsa") == p["sign"]]
        rt = [p["name"] for p in v["planets"] if p.get("retrograde")]
        moon = next(p for p in v["planets"] if p["name"] == "Moon")["longitude"]
        nav = {p["name"]: SIGNS.index(p["navamsa"]) for p in v["planets"] if p.get("navamsa") in SIGNS}
        drek = {p["name"]: drekkana(p["longitude"]) for p in v["planets"]}
        drek["Lagna"] = drekkana(v["lagna"]["longitude"])
        out.append(Chart(sg, SIGNS.index(v["lagna"]["sign"]), comb, varg, rt, ((moon - sun) % 360) < 180,
                         nav, SIGNS.index(v["lagna"]["navamsa"]), drek))
    return out


BASE_FILE = os.path.join(HERE, "..", "rules", "classical_base_rate.json")


def build_base(n=400):
    """Score distribution per trait over the fixed sample; stored so reports do not recompute it."""
    dist = {}
    charts = sample_charts(n)
    for c in charts:
        s = scores(match(c))
        for k in data()["vocab"]:
            dist.setdefault(k, []).append(s[k]["score"] if k in s else 0.0)
    base = {k: {"p50": sorted(v)[len(v) // 2], "p80": sorted(v)[int(len(v) * 0.8)], "p90": sorted(v)[int(len(v) * 0.9)],
                "share_any": round(sum(1 for x in v if x > 0) / len(v), 3)} for k, v in dist.items()}
    json.dump({"n": n, "seed": 1515, "note": "Base rate of each trait's score over random charts (classical_match.build_base).", "base": base},
              open(BASE_FILE, "w"), indent=0)
    return base


@lru_cache(maxsize=1)
def base():
    return json.load(open(BASE_FILE))["base"]


def read(c: Chart, max_per_theme=2, max_total=12, lagna_ok: bool = True, nav_ok: bool = True):
    """The reading: client lines (agreed, not contradicted, above the base rate) and the full log for Sakshi."""
    V = data()["vocab"]
    m = match(c, lagna_ok, nav_ok)
    s = scores(m)
    B = base()
    log, shown = [], []
    for k, e in s.items():
        e["above_base"] = round(e["score"] - B.get(k, {}).get("p80", 0), 3)
    # contradictions (step 6)
    dropped = set()
    for k, e in s.items():
        for o in V[k].get("opposes", []):
            if o in s and k < o:
                a, b = e, s[o]
                if abs(a["score"] - b["score"]) < 0.25:
                    dropped |= {k, o}; log.append({"clash": [k, o], "result": "both dropped (books disagree)"})
                else:
                    lo = k if a["score"] < b["score"] else o
                    dropped.add(lo); log.append({"clash": [k, o], "result": lo + " dropped (weaker)"})
    for k, e in sorted(s.items(), key=lambda kv: -kv[1]["score"]):
        why = None
        if not e["client"]: why = "private theme"
        elif k in dropped: why = "books disagree"
        elif len(e["books"]) < MIN_BOOKS: why = "only one book"
        elif e["above_base"] <= 0: why = "common in most charts"
        elif e["score"] < 0.75: why = "weak after dignity"
        e["held"] = why
        if not why:
            shown.append(e)
    picked, per = [], {}
    for e in sorted(shown, key=lambda e: (-e["above_base"], -e["score"])):
        if per.get(e["theme"], 0) >= max_per_theme or len(picked) >= max_total:
            e["held"] = "past the cap"; continue
        per[e["theme"]] = per.get(e["theme"], 0) + 1
        picked.append(e)
    lines = [{"key": e["key"], "theme": e["theme"], "tone": e["tone"], "en": V[e["key"]]["en"], "hi": V[e["key"]]["hi"],
              "books": e["books"], "refs": [r["ref"] for r in e["rules"]], "rules": [r["id"] for r in e["rules"]]} for e in picked]
    return {"client": lines, "all": sorted(s.values(), key=lambda e: -e["score"]), "clashes": log, "matched": len(m), "lagna_used": lagna_ok}


def scores_period(matched):
    PV = data()["period_vocab"]
    best = {}
    for r in matched:
        for t in r["traits"]:
            w = r["bad"] if t["tone"] == "-" else r["good"]
            if w <= 0:
                continue
            e = best.setdefault(t["key"], {})
            fam = family(r["book"])
            if w > e.get(fam, (-1, None))[0]:
                e[fam] = (w, r)
    return {k: {"key": k, "score": round(sum(w for w, _ in e.values()), 3), "books": sorted(e),
                "rules": [{"id": r["id"], "ref": r["ref"], "weight": round(w, 3)} for w, r in e.values()],
                "tone": PV[k]["tone"], "theme": PV[k]["theme"], "client": PV[k]["client"]} for k, e in best.items()}


def read_period(c: Chart, lagna_ok: bool = True, nav_ok: bool = True, max_total=4, min_score=0.25):
    """What the books read for the running mahadasha / sub-period (batch 3). Dasha results are given mainly by
    BPHS 47-60, so BPHS alone is enough here (other books need a second book); a line still needs a planet able to give it (weight above zero),
    no stronger opposite, and a client theme. These are tradition's reading of the period, not dates."""
    PV = data()["period_vocab"]
    m = match(c, lagna_ok, nav_ok, period=True)
    s = scores_period(m)
    shown = []
    for k, e in sorted(s.items(), key=lambda kv: -kv[1]["score"]):
        opp = [o for o in PV[k].get("opposes", []) if o in s and s[o]["score"] >= e["score"]]
        # batch 4 (16 Dec): with 17 book families a single-book period line fired too often (period "wealthy" in 42%
        # of charts), so one book is enough only when it is BPHS, the main source of dasha results; else two books.
        thin = len(e["books"]) < 2 and "BPHS" not in e["books"]
        why = ("private theme" if not e["client"] else "books disagree" if opp else "weak after dignity"
               if e["score"] < min_score else "one book only" if thin else None)
        e["held"] = why
        if not why and len(shown) < max_total:
            shown.append(e)
        elif not why:
            e["held"] = "past the cap"
    lines = [{"key": e["key"], "theme": e["theme"], "tone": e["tone"], "en": PV[e["key"]]["en"], "hi": PV[e["key"]]["hi"],
              "books": e["books"], "refs": [r["ref"] for r in e["rules"]], "rules": [r["id"] for r in e["rules"]]} for e in shown]
    return {"md": c.md, "ad": c.ad, "client": lines, "all": sorted(s.values(), key=lambda e: -e["score"]), "matched": len(m)}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-base", action="store_true")
    a = ap.parse_args()
    if a.build_base:
        b = build_base()
        print(len(b), "traits; base rate written")
