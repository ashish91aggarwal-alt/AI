"""Runs every coded corpus rule (rules/coded/*.json) against a chart or a set of facts.

Owner, 16 Dec 2026: "code every one of 38,000 rules ... so we have the learning coded into our engine".
Spec: tools/code_all_rules.md. Each rule answers True (holds), False (does not hold) or None (the input
it needs is not available, e.g. an omen that must be observed, or a nadiamsa whose span is not in our table).
None is never counted as True or False: such rules are listed, not read.

Chart domains (natal, period, annual, prashna, lal_kitab) use grammar A: classical_match atoms plus the
atoms added for the full pass (in_nakshatra, degree_range, combust, retrograde, karaka, in_varga incl. D150,
female, day/night birth, paksha, tithi, vara, house_occupants_count, planets_in_kendra, karakamsa, not,
count_at_least, all_in_signs, good_vargas_min; "@L5" names the 5th lord wherever a planet can stand).
Transit uses grammar B. The other domains (nakshatra, numbers, muhurta, vastu, swara, omen) are matched
key by key against a facts dict: a key the facts lack makes the rule None.
"""
import glob
import json
import os
from functools import lru_cache

from classical_match import Chart, atom as base_atom, SIGNS, LORD, aspects

HERE = os.path.dirname(os.path.abspath(__file__))
CODED = os.path.join(HERE, "..", "rules", "coded")
NADI_FILE = os.path.join(HERE, "..", "rules", "nadiamsa_index.json")
CHART_DOMAINS = {"natal", "period", "annual", "prashna", "lal_kitab"}
FACT_DOMAINS = {"nakshatra", "numbers", "muhurta", "vastu", "swara", "omen"}
NAKS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha",
        "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha",
        "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
        "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]
KARAKA_ROLES = ["atma", "amatya", "bhratri", "matri", "putra", "gnati", "dara"]
MOVABLE, FIXED = {0, 3, 6, 9}, {1, 4, 7, 10}
HEAD_RISING = {2, 4, 5, 6, 7, 10}       # Gemini, Leo, Virgo, Libra, Scorpio, Aquarius (sirshodaya, Saravali 3.24, Hora Ratnam 1.36)
KTD = {1, 4, 7, 10}
SEVEN = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


# yogas the engine detects (classical.nabhasa_yogas, moon_sun_yogas); others stay Unknown
YOGA_KNOWN = {"rajju", "musala", "nala", "mala", "sarpa", "gada", "shakata", "vihaga", "shringataka", "hala",
              "vajra", "yava", "kamala", "vapi", "yupa", "shara", "shakti", "danda", "nauka", "koota", "chhatra",
              "chapa", "ardhachandra", "chakra", "samudra", "vallaki", "daama", "kedara",
              "shoola", "yuga", "gola", "paasha", "sunapha", "anapha", "durudhara", "kemadruma", "vesi", "vasi", "ubhayachari"}


class Unknown(Exception):
    """The rule needs an input this chart or these facts do not have."""


@lru_cache(maxsize=1)
def nadi_index():
    """Nadiamsa name -> its 1-based number counted in a movable sign (spans read from the corpus notes)."""
    return json.load(open(NADI_FILE))["index"] if os.path.exists(NADI_FILE) else {}


def nadiamsa_no(lon: float) -> int:
    """Number (1..150) of the nadiamsa holding a longitude, in the movable-sign count.
    Movable signs count forward from 0 deg, fixed signs backward from 30 deg, dual signs forward from 15 deg
    (checked against the corpus spans of Mahamaari, Indra, Parameswari, Vasudha)."""
    s, d = int(lon // 30) % 12, lon % 30
    i = min(int(d / 0.2), 149) + 1
    if s in MOVABLE:
        return i
    if s in FIXED:
        return 151 - i
    return (i + 74) % 150 + 1


def _nak(lon):
    return NAKS[int((lon % 360) / (360 / 27))]


class FullChart(Chart):
    """Chart plus longitudes and birth facts, for the atoms of the full coding pass."""

    def __init__(self, *a, lon=None, lagna_lon=None, female=None, day_birth=None, vara=None, **k):
        super().__init__(*a, **k)
        self.lon, self.lagna_lon = dict(lon or {}), lagna_lon
        self.female, self.day_birth, self.vara = female, day_birth, vara
        self.yogas = None          # names of yogas the engine detects (nabhasa, Moon/Sun yogas)
        self.avastha = None        # Bhava Kutuhalam states; only bk_avastha.attach fills it (second reading, so the
                                   # weighed reading of every other report is unchanged until the owner switches it on)

    @classmethod
    def from_vedic(cls, v: dict, female=None, day_birth=None, vara=None, md=None, ad=None):
        """From chart.vedic_chart() output (the same source sample_charts uses)."""
        from classical_match import drekkana
        P = v["planets"]
        sg = {p["name"]: SIGNS.index(p["sign"]) for p in P}
        lon = {p["name"]: p["longitude"] for p in P}
        comb = [p["name"] for p in P if p.get("combust")]
        varg = [p["name"] for p in P if p.get("navamsa") == p["sign"]]
        rt = [p["name"] for p in P if p.get("retrograde")]
        nav = {p["name"]: SIGNS.index(p["navamsa"]) for p in P if p.get("navamsa") in SIGNS}
        drek = {n: drekkana(x) for n, x in lon.items()}
        L = v["lagna"]
        drek["Lagna"] = drekkana(L["longitude"])
        wax = ((lon["Moon"] - lon["Sun"]) % 360) < 180
        if md is None and v.get("vimshottari"):
            import datetime
            today = datetime.date.today().isoformat()
            for m in v["vimshottari"]["mahadashas"]:
                if m["start"] <= today < m["end"]:
                    md = m["lord"]
                    ad = next((s["lord"] for s in m.get("sub", []) if s["start"] <= today < s["end"]), None)
        c = cls(sg, SIGNS.index(L["sign"]), comb, varg, rt, wax, nav, SIGNS.index(L["navamsa"]), drek, md, ad,
                lon=lon, lagna_lon=L["longitude"], female=female, day_birth=day_birth, vara=vara)
        try:
            import classical
            ys = list(classical.nabhasa_yogas(v)) + list(classical.moon_sun_yogas(v))
            c.yogas = {str(y.get("yoga") or y.get("name") if isinstance(y, dict) else y[0]).lower() for y in ys}
        except Exception:
            c.yogas = None
        return c

    def L(self, p):
        if p == "Lagna":
            if self.lagna_lon is None:
                raise Unknown("lagna degree")
            return self.lagna_lon
        if p not in self.lon:
            raise Unknown("longitude of " + p)
        return self.lon[p]

    def karakas(self):
        seven = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
        if not all(p in self.lon for p in seven):
            raise Unknown("longitudes for karakas")
        return sorted(seven, key=lambda p: -(self.lon[p] % 30))

    def karakamsa(self):
        ak = self.karakas()[0]
        if ak not in self.nav:
            raise Unknown("navamsa of atmakaraka")
        return self.nav[ak]

    def tithi(self):
        return int(((self.L("Moon") - self.L("Sun")) % 360) // 12) + 1


def _varga(name, lon):
    from vargas import VARGA_FN
    if name not in VARGA_FN:
        raise Unknown("varga " + name)
    return VARGA_FN[name](lon)


def lord_token(c, x):
    """'@L5' stands for the lord of the 5th house, '@L9/Moon' for the lord of the 9th from the Moon (26 Dec 2026), so
    every planet atom can also ask about a house lord."""
    if not (isinstance(x, str) and x.startswith("@L")):
        return x
    h, _, base = x[2:].partition("/")
    if not h.isdigit() or not 1 <= int(h) <= 12 or (base and base not in c.sign):
        raise Unknown("lord token " + x)
    return LORD[(c.sign[base] + int(h) - 1) % 12] if base else c.lord(int(h))


PAIR_ATOMS = {"with", "aspected_by", "from_planet"}


def atom(c: FullChart, a: dict):
    (k, v), = a.items()
    if k == "not":
        return not holds(c, v)
    if k in ("any", "all"):
        return holds(c, a)
    if k == "count_at_least":            # [n, [conditions]]: at least n of the conditions hold
        return sum(bool(holds(c, x)) for x in v[1]) >= v[0]
    if isinstance(v, (str, list)):
        w = [lord_token(c, x) for x in v] if isinstance(v, list) else lord_token(c, v)
        if k in PAIR_ATOMS and w[0] == w[1]:
            return False                 # one planet cannot join or aspect itself (also when it rules both houses)
        v, a = w, {k: w}
    if k == "all_in_signs":              # Sun to Saturn all inside the named signs (the nodes are not counted)
        want = {SIGNS.index(s) for s in v}
        return all(c.sign[p] in want for p in SEVEN)
    if k == "good_vargas_min":           # [P, n]: own or exaltation sign in at least n of the ten vargas (BPHS 6.42-53)
        from nakshatra_lore import good_vargas
        return good_vargas(v[0], c.L(v[0])) >= v[1]
    if k == "yoga":
        if c.yogas is None: raise Unknown("yoga list")
        name = {"pasha": "paasha", "veena": "vallaki"}.get(str(v).split("(")[0].split("/")[0].strip().lower(), str(v).split("(")[0].split("/")[0].strip().lower())
        if name not in YOGA_KNOWN: raise Unknown("yoga " + name + " not detected by the engine")
        return name in c.yogas
    if k == "avastha":                   # [system, planet, state], Bhava Kutuhalam second reading
        sysm, p, st = v
        if not c.avastha or sysm not in c.avastha or p not in c.avastha[sysm]:
            raise Unknown("avastha " + sysm)
        return st in c.avastha[sysm][p]
    if k == "female":
        if c.female is None: raise Unknown("sex")
        return c.female == bool(v)
    if k in ("day_birth", "night_birth"):
        if c.day_birth is None: raise Unknown("day or night birth")
        return c.day_birth == (k == "day_birth") if v else c.day_birth != (k == "day_birth")
    if k == "vara":
        if c.vara is None: raise Unknown("weekday")
        return c.vara in (v if isinstance(v, list) else [v])
    if k == "tithi": return c.tithi() in (v if isinstance(v, list) else [v])
    if k == "paksha": return (c.tithi() <= 15) == (v == "shukla")
    if k == "in_nakshatra": return _nak(c.L(v[0])) == v[1]
    if k == "nakshatra_pada":
        lon = c.L(v[0]) % 360
        return _nak(lon) == v[1] and int((lon % (360 / 27)) / (360 / 108)) + 1 == v[2]
    if k == "degree_range": d = c.L(v[0]) % 30; return v[1] <= d < v[2] or (v[2] == 30 and d == 30)
    if k == "combust": return v in c.combust
    if k == "retrograde": return v in c.retro or v in ("Rahu", "Ketu")
    if k == "karaka":
        role = v[0].lower().replace("karaka", "")
        if role not in KARAKA_ROLES: raise Unknown("karaka role " + v[0])
        return c.karakas()[KARAKA_ROLES.index(role)] == v[1]
    if k == "karakamsa_sign": return c.karakamsa() == SIGNS.index(v)
    if k == "house_from_karakamsa":
        if v[0] not in c.nav: raise Unknown("navamsa of " + v[0])
        return (c.nav[v[0]] - c.karakamsa()) % 12 + 1 == v[1]
    if k == "in_varga":
        vg, p, s = v[0], v[1], v[2]
        lon = c.L(p)
        if vg == "D150":
            idx = nadi_index().get(s)
            if idx is None: raise Unknown("nadiamsa span of " + str(s))
            return nadiamsa_no(lon) == idx
        if s not in SIGNS: raise Unknown("sign " + str(s))
        return _varga(vg, lon) == SIGNS.index(s)
    if k == "house_occupants_count":
        return len([p for p in c.sign if c.house(p) == v[0]]) == v[1]
    if k == "planets_in_kendra":
        return len([p for p in c.sign if c.house(p) in KTD]) == v
    if k == "lagna_kind":
        kind = "movable" if c.lagna in MOVABLE else "fixed" if c.lagna in FIXED else "dual"
        return kind == v
    if k == "head_rising": return (c.lagna in HEAD_RISING) == bool(v)
    if k == "moon_in": return c.house("Moon") == v
    if k == "vargottama" and v == "Lagna":
        return c.nav_lagna == c.lagna
    if k == "in_drekkana" and v[0] == "Lagna":
        return c.drek.get("Lagna") == SIGNS.index(v[1])
    if k in ("lagna", "in_sign") and isinstance(v, (list, str)):
        pass
    try:
        return base_atom(c, a)
    except KeyError as e:
        raise Unknown("planet " + str(e))
    except ValueError as e:
        if "unknown atom" in str(e) or "is not in list" in str(e):
            raise Unknown(str(e))
        raise


def holds(c, cond):
    """Grammar A: list = AND, {"any": [...]}, {"all": [...]}, {"not": ...}, or one atom."""
    if isinstance(cond, list):
        if not cond:                     # {"all": []} / []: the coder could not express the condition (needs an input
            raise Unknown("empty condition")   # the engine lacks); all([]) would make it true for every chart
        return all(atom(c, a) if not isinstance(a, list) else holds(c, a) for a in cond)
    if not isinstance(cond, dict) or not cond:
        raise Unknown("empty condition")
    if "any" in cond and len(cond) == 1:
        return any(holds(c, b) for b in cond["any"])
    if "all" in cond and len(cond) == 1:
        return holds(c, cond["all"])
    if len(cond) == 1:
        return atom(c, cond)
    return all(atom(c, {k: v}) for k, v in cond.items())


def transit_holds(c: FullChart, cond, tr: dict):
    """Grammar B against transit signs tr {planet: sign index}."""
    if isinstance(cond, list):
        return all(transit_holds(c, x, tr) for x in cond)
    if "any" in cond: return any(transit_holds(c, x, tr) for x in cond["any"])
    if "all" in cond: return all(transit_holds(c, x, tr) for x in cond["all"])
    p = cond.get("transit")
    if p not in tr: raise Unknown("transit of " + str(p))
    known = {"transit", "from_moon", "from_lagna", "natal_planet", "sign", "vedha"}
    if set(cond) - known: raise Unknown("transit detail " + ",".join(sorted(set(cond) - known)))
    ok = True
    if "from_moon" in cond: ok &= (tr[p] - c.sign["Moon"]) % 12 + 1 in _l(cond["from_moon"])
    if "from_lagna" in cond: ok &= (tr[p] - c.lagna) % 12 + 1 in _l(cond["from_lagna"])
    if "natal_planet" in cond: ok &= tr[p] == c.sign[cond["natal_planet"]]
    if "sign" in cond: ok &= SIGNS[tr[p]] in _l(cond["sign"])
    return ok


def _l(x):
    return x if isinstance(x, list) else [x]


def facts_match(cond: dict, facts: dict):
    """Key-by-key match for the fact domains. A missing fact -> Unknown."""
    if not isinstance(cond, dict):
        raise Unknown("condition is not a fact object")
    for k, want in cond.items():
        if k in ("any",):
            return any(_safe(lambda: facts_match(x, facts)) for x in want)
        if k not in facts:
            raise Unknown(k)
        have = facts[k]
        if isinstance(want, list):
            if isinstance(have, list):
                if not set(map(str, have)) & set(map(str, want)): return False
            elif have not in want and str(have) not in map(str, want):
                return False
        elif have != want and str(have) != str(want):
            return False
    return True


def _safe(f):
    try:
        return f()
    except Unknown:
        return False


@lru_cache(maxsize=2)
def coded(include_held: bool = False):
    """All coded entries. A file whose header says "live": false (a second reading not yet approved for
    reports, e.g. the Drive bundle batches of 21 Dec 2026) is left out unless include_held=True or the
    environment sets ASTRO_CODED_ALL=1, so adding such a file never changes a live report."""
    include_held = include_held or os.environ.get("ASTRO_CODED_ALL") == "1"
    out = {}
    for f in sorted(glob.glob(os.path.join(CODED, "*.json"))):
        d = json.load(open(f))
        if d.get("live") is False and not include_held:
            continue
        for i, e in d["entries"].items():
            out[i] = dict(e, file=d["file"])
    return out


def evaluate(e: dict, chart: FullChart = None, facts: dict = None, transits: dict = None):
    """True / False / None for one coded entry. None carries no verdict (input missing or not computable)."""
    dom = e.get("domain")
    try:
        if dom in CHART_DOMAINS:
            if chart is None: return None
            if e.get("cond") is None and e.get("yoga"):
                return bool(atom(chart, {"yoga": e["yoga"]}))
            if dom == "lal_kitab" and e.get("planet") and e.get("house"):
                # the planet's house is the rule's own condition; an extra cond only narrows it (22 Dec 2026 fix:
                # the house used to be skipped whenever a cond was present)
                if e["planet"] not in chart.sign:
                    return None
                if chart.house(e["planet"]) != e["house"]:
                    return False
                return True if "cond" not in e else bool(holds(chart, e["cond"]))
            if dom == "lal_kitab" and "cond" not in e:
                return None
            return bool(holds(chart, e["cond"]))
        if dom == "transit":
            if chart is None or not transits: return None
            return bool(transit_holds(chart, e["cond"], transits))
        if dom == "muhurta":
            if facts is None: return None
            g = facts_match(e["good"], facts) if e.get("good") else True
            b = facts_match(e["bad"], facts) if e.get("bad") else False
            return g and not b
        if dom in FACT_DOMAINS:
            if facts is None or not e.get("cond"): return None   # an empty fact condition is no condition
            return facts_match(e["cond"], facts)
    except (Unknown, KeyError, TypeError, IndexError, ValueError):
        return None
    return None                      # remedy, method, note: not conditions; they are looked up, not evaluated


def run(chart: FullChart = None, facts: dict = None, transits: dict = None, domains=None, include_held=False):
    """Every coded entry of the given domains -> {"true": [ids], "false": n, "unknown": n}."""
    res = {"true": [], "false": 0, "unknown": 0}
    for i, e in coded(include_held).items():
        if domains and e.get("domain") not in domains:
            continue
        r = evaluate(e, chart, facts, transits)
        if r is True: res["true"].append(i)
        elif r is False: res["false"] += 1
        else: res["unknown"] += 1
    return res
