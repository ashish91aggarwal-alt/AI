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
     Rules that name only the lagna sign carry no planet, so they get a middle weight.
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
               ("uttara_kalamrita", "Uttara Kalamrita")]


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
    def __init__(self, sign: dict, lagna: int, combust=(), vargottama=(), retro=()):
        self.sign, self.lagna = dict(sign), lagna
        self.combust, self.vargottama, self.retro = set(combust), set(vargottama), set(retro) - {"Rahu", "Ketu"}

    @classmethod
    def from_analysis(cls, r: dict):
        sg = {p: SIGNS.index(d["sign"]) for p, d in r["planets"].items()}
        lag = SIGNS.index(r["chart"]["lagna"]["sign"])
        comb = [p for p, d in r["planets"].items() if "combust" in (d.get("strength_notes") or []) or d.get("combust")]
        varg = [p for p, d in r["planets"].items() if "vargottama" in (d.get("strength_notes") or [])]
        rt = [p for p, d in r["planets"].items() if d.get("retrograde")]
        return cls(sg, lag, comb, varg, rt)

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


def atom(c: Chart, a: dict) -> bool:
    (k, v), = a.items()
    if k == "in_house": return c.house(v[0]) == v[1]
    if k == "from_moon": return c.rel(v[0], "Moon") == v[1]
    if k == "from_sun": return c.rel(v[0], "Sun") == v[1]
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
    raise ValueError("unknown atom " + k)


def holds(c: Chart, cond: dict) -> bool:
    if "any" in cond:
        return any(holds(c, b) for b in cond["any"])
    return all(atom(c, a) for a in cond["all"])


def planets_in(cond: dict) -> list:
    out = []
    for br in cond.get("any", [cond]):
        for a in br["all"]:
            (k, v), = a.items()
            if k == "lagna": out.append("@lagna")
            elif k == "alone": out.append(v)
            elif isinstance(v, list): out += [x for x in v if x in LORD or x in ("Sun", "Moon", "Rahu", "Ketu")]
    return list(dict.fromkeys(out))


def weights(c: Chart, cond: dict):
    """(good, bad) multipliers for a matched rule, from the dignity of the planets it names (steps 1-4)."""
    ps = planets_in(cond)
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


HOUSE_ATOMS = {"in_house", "lagna", "aspects_house"}


def uses_lagna(cond: dict) -> bool:
    return any(list(a)[0] in HOUSE_ATOMS for br in cond.get("any", [cond]) for a in br["all"])


def match(c: Chart, lagna_ok: bool = True):
    """Every rule whose condition holds, with its weights. With an unsure birth time (lagna changes within the
    checked minutes) rules that need the lagna or houses are skipped."""
    out = []
    for r in data()["rules"]:
        if not lagna_ok and uses_lagna(r["cond"]):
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
        out.append(Chart(sg, SIGNS.index(v["lagna"]["sign"]), comb, varg, rt))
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


def read(c: Chart, max_per_theme=2, max_total=12, lagna_ok: bool = True):
    """The reading: client lines (agreed, not contradicted, above the base rate) and the full log for Sakshi."""
    V = data()["vocab"]
    m = match(c, lagna_ok)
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


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-base", action="store_true")
    a = ap.parse_args()
    if a.build_base:
        b = build_base()
        print(len(b), "traits; base rate written")
