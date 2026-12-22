"""Characteristics-first work assessment (redesign, audit part 4, 2026-12-19).

Order of reading, and why
  1. planets   each planet's work fitness from its factor FAMILIES (lordship read two ways, house, six-fold strength,
               and the switchable convention layers). Placed by rank among random charts (rules/work_profile_table.json).
  2. traits    work characteristics (rules/work_ontology.json). A trait's raw value is the mean placed score of its
               significator planets; the trait is then placed by rank among the same random charts.
  3. occupations, LAST: an occupation's raw value is the mean placed score of its traits, placed by rank among the
               random charts for that same occupation. No occupation is read against another, so adding, removing,
               reordering or copying occupations cannot change the planets, the traits, or any other occupation
               (tested in tests/test_work_profile.py). There is no "first choice" across the catalogue.

Layers (each factor carries one; convention layers are switchable and shown with and without):
  classical       BPHS 34 functional nature, house placement, six-fold strength, debilitation; trait significators
                  from BJ 10.2-3, JP 15.44-50, 15.68, 15.71, Saravali 34.59-65
  interpretation  what owning a house means for work (career_fit.OWN_WORK), upachaya, trait glosses
  convention      D10 sign/house, KP, Amatyakaraka, the size of the Hora Sara 22.1 lift (in10), modern significators
  modern mapping  occupation -> traits
  practical       ways of working and their exposure (work_model); never changes an occupation's verdict
  policy          speculation and lending are never advised (their chart reading is still shown)

Every weight here is ours (the texts give none). robust() therefore checks every conclusion across the birth-time
window, alternative readings and +-50% changes of each unsupported weight, and states only what survives all of them.
Predictive validity is NOT established (AUDIT_CAREER_WEALTH_PART3 section 6).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from functools import lru_cache
from statistics import NormalDist

import numpy as np

import career_fit as CF
from evidence import shift, ChartFacts
from work_ontology import ontology, significators, PLANETS, canonical, core, verses as _verses, evidence_class

VERSION = "2026-12-19.p5.2"
TABLE = os.path.join(os.path.dirname(__file__), "..", "rules", "work_profile_table.json")
FAM = ("lord_work", "lord_func", "house", "capacity", "d10", "kp", "in10", "amk")
DEBIL = len(FAM)                       # column holding the uncancelled-debilitation flag
LAYERS = {
    "d10": "D10 career-chart sign and house (no verse in our corpus; convention)",
    "kp": "KP links to the work and income houses (KP school; convention)",
    "amk": "Jaimini Amatyakaraka (no verse in our corpus; convention)",
    "in10": "planet in the 10th from the stronger of lagna, Moon and Sun (Hora Sara 22.1; the +0.20 size is convention)",
    "modern_significators": "class-3 significators: modern convention for characteristics no verse in our corpus covers (research, software, supervision, ...)",
}
DEFAULT_LAYERS = frozenset({"in10", "modern_significators"})   # verse-backed or needed to read modern work at all
# house rule (not astrology): no speculation advice. The characteristic is still read, but never shown as supported.
# Only an occupation's core (importance 5), subjects and environments are read per chart, with equal weight; its
# 'also' (importance 3) and 'knowledge' items describe it and are not scored (ontology part 5, review 1 / review 3).
POLICY_TRAITS = frozenset({"speculation"})
GOOD, AVOID = .5, -.5                  # placed score cut points: about the top and bottom 31% of random charts


@dataclass(frozen=True)
class Config:
    layers: frozenset = DEFAULT_LAYERS
    lord: tuple = (.5, .5)             # weight of (house meaning for work, BPHS 34 functional nature)
    agg: str = "mean"                  # how a trait combines its significators: mean (default) or max (alternative)
    occ_agg: str = "mean"              # how an occupation combines its traits: mean (default), min or max (alternatives)
    mult: tuple = ()                   # ((family, factor), ...) weight changes for the sensitivity check
    cut: float = .5                    # placed-score cut point for good (+cut) and avoid (-cut); ours, varied in robust()
    fail: float = -.5                  # work fitness at or below which a planet "fails"; ours, varied in robust()

    def m(self, f):
        return dict(self.mult).get(f, 1.0)

    def name(self):
        bits = []
        if self.layers != DEFAULT_LAYERS:
            bits += [("+" if l in self.layers else "-") + l for l in sorted(set(self.layers) ^ DEFAULT_LAYERS)]
        if self.lord != (.5, .5):
            bits.append({(0.0, 1.0): "lordship: functional nature only", (1.0, 0.0): "lordship: house meaning only"}.get(tuple(map(float, self.lord)), f"lordship {self.lord}"))
        if self.agg != "mean":
            bits.append("traits: strongest significator")
        if self.occ_agg != "mean":
            bits.append({"min": "occupations: weakest trait", "max": "occupations: strongest trait"}[self.occ_agg])
        bits += [f"{f} x{k}" for f, k in self.mult]
        if self.cut != .5:
            bits.append(f"good/avoid cut +-{self.cut}")
        if self.fail != -.5:
            bits.append(f"planet fails at {self.fail}")
        return ", ".join(bits) or "default"


DEFAULT = Config()
INTERPRETATIONS = (Config(lord=(0.0, 1.0)), Config(lord=(1.0, 0.0)), Config(agg="max"),
                   Config(occ_agg="min"), Config(occ_agg="max"))   # review 2: the occupation-level mean is ours too


def _agg(vals, how, axis=0):
    v = np.asarray(vals, dtype=float)
    return v.min(axis=axis) if how == "min" else v.max(axis=axis) if how == "max" else v.mean(axis=axis)
WEIGHTS = tuple(Config(mult=((f, k),)) for f in ("lordship", "house", "capacity", "in10") for k in (.5, 1.5)) \
    + (Config(cut=.4), Config(cut=.6), Config(fail=-.4), Config(fail=-.6))   # cut points are ours too (review 1)


# ------------------------------------------------------------------ 1. planet factor families at one birth time
def families(b, on: str, window: int = CF.TIME_WINDOW):
    """Per planet: the factor-family values (optional factors kept only if the same at -window and +window minutes)."""
    mid = CF._raw_cached(b, on)
    side = [CF._raw_cached(shift(b, m), on) for m in (-window, window)] if window else []
    A = np.zeros((len(PLANETS), len(FAM) + 1))
    info, notes = {}, []
    if any(s["_lagna"] != mid["_lagna"] for s in side):
        notes.append(f"the lagna changes within {window} minutes of the given time")
    for i, p in enumerate(PLANETS):
        d = mid["_planets"][p]
        why, dropped, livelihood = {}, [], False
        for fid, val, txt, optional in d["factors"]:
            if optional and not all(any(x[0] == fid for x in s["_planets"][p]["factors"]) for s in side):
                dropped.append(txt.split(" (")[0]); continue
            fam = ("lordship" if fid == "lordship" else "house" if fid.startswith("house:") else "capacity" if fid == "capacity"
                   else "d10" if fid.startswith("d10_") else "kp" if fid.startswith("kp:") else "in10" if fid.startswith("in_10th")
                   else "amk" if fid == "amatyakaraka" else "livelihood" if fid.startswith("livelihood") else None)
            if fam == "lordship":
                A[i, 0], A[i, 1] = d["lord_parts"]
            elif fam == "livelihood":
                livelihood = True
            elif fam:
                A[i, FAM.index(fam)] += val
            why.setdefault(fam, []).append(txt)
        A[i, DEBIL] = 1.0 if d["debilitated"] else 0.0
        info[p] = {"why": why, "dropped": dropped, "livelihood": livelihood, "house": d["house"], "role": d["role"],
                   "contested": d["contested"], "debilitated": d["debilitated"], "dignity": d["dignity"], "nb": d["nb"]}
    return A, info, notes


def fit(A, cfg: Config):
    """Work fitness per planet under a configuration. A is (..., 9, 9): works for one chart or the whole table."""
    lw, lf = cfg.lord
    f = (lw * A[..., 0] + lf * A[..., 1]) * cfg.m("lordship") + A[..., 2] * cfg.m("house") + A[..., 3] * cfg.m("capacity")
    for L, col in (("d10", 4), ("kp", 5), ("in10", 6), ("amk", 7)):
        if L in cfg.layers:
            f = f + A[..., col] * cfg.m(L)
    return f


def failed(A, F, cfg: Config = None):
    return (A[..., DEBIL] > 0) | (F <= (cfg.fail if cfg else -.5))


# ------------------------------------------------------------------ placement among random charts
_PPF = np.vectorize(NormalDist().inv_cdf)


def _place(x, srt, sd):
    """Mid-rank among the random charts, on the normal scale; beyond the extremes the spread carries it on."""
    x = np.asarray(x, dtype=float)
    n = len(srt)
    r = (np.searchsorted(srt, x, "left") + np.searchsorted(srt, x, "right")) / 2
    z = _PPF(np.clip(r / n, .5 / n, 1 - .5 / n))
    sd = sd or 1.0
    z = np.where(x > srt[-1], _PPF(1 - .5 / n) + (x - srt[-1]) / sd, z)
    z = np.where(x < srt[0], _PPF(.5 / n) - (srt[0] - x) / sd, z)
    return z


@lru_cache(maxsize=1)
def table():
    x = json.load(open(TABLE))
    if x.get("version") != VERSION or x.get("formula") != CF.FORMULA_VERSION:
        raise RuntimeError("rules/work_profile_table.json is missing or out of date: run tools/work_profile_table.py")
    return np.array(x["A"], dtype=float)


@lru_cache(maxsize=64)
def _planet_dist(cfg: Config):
    T = table()
    F = fit(T, cfg)
    srt = np.sort(F, axis=0)
    Z = np.stack([_place(F[:, i], srt[:, i], F[:, i].std()) for i in range(len(PLANETS))], axis=1)
    return srt, F.std(axis=0), Z


def _trait_raw(Z, trait, cfg):
    sig = significators(trait, "modern_significators" in cfg.layers)
    if not sig:
        return None
    idx = [PLANETS.index(p) for p in sig]
    v = Z[..., idx]
    return v.max(axis=-1) if cfg.agg == "max" else v.mean(axis=-1)


@lru_cache(maxsize=512)
def _trait_dist(cfg: Config, trait: str):
    _, _, Z = _planet_dist(cfg)
    raw = _trait_raw(Z, trait, cfg)
    if raw is None:
        return None
    srt = np.sort(raw)
    return srt, raw.std(), _place(raw, srt, raw.std())


@lru_cache(maxsize=4096)
def _occ_dist(cfg: Config, traits: tuple):
    zs = [_trait_dist(cfg, t) for t in traits]
    zs = [z[2] for z in zs if z is not None]
    if not zs:
        return None
    raw = _agg(zs, cfg.occ_agg)
    return np.sort(raw), raw.std()


def _verdict(z, cfg: Config = None):
    c = cfg.cut if cfg else GOOD
    return "good" if z >= c else "avoid" if z <= -c else "okay"


def o_has_traits(o):
    return bool(o.get("traits"))


# ------------------------------------------------------------------ 2-3. one reading under one configuration
def read(A, info, cfg: Config = DEFAULT, catalogue: dict | None = None) -> dict:
    """Planets -> traits -> occupations for one chart under one configuration. catalogue defaults to the ontology's
    occupations; pass any other dict of the same shape to test or extend (only that occupation's own entry is read)."""
    if catalogue is not None:
        bad = {k: [t for t in o.get("traits", []) if t not in ontology()["traits"]] for k, o in catalogue.items()}
        bad = {k: v for k, v in bad.items() if v or not o_has_traits(catalogue[k])}
        if bad:
            raise ValueError(f"catalogue names unknown or no traits: {bad}")
    srt, sd, _ = _planet_dist(cfg)
    F = fit(A, cfg)
    bad = failed(A, F, cfg)
    planets = {}
    for i, p in enumerate(PLANETS):
        z = float(_place(F[i], srt[:, i], sd[i]))
        planets[p] = {"fit": round(float(F[i]), 3), "z": round(z, 3), "failed": bool(bad[i]),
                      "verdict": "weak" if bad[i] or z <= -cfg.cut else "strong" if z >= cfg.cut else "middling", "_z": z}
    Zp = np.array([planets[p].pop("_z") for p in PLANETS])     # unrounded (review 1: no scores from rounded values)
    traits = {}
    for t, td in ontology()["traits"].items():
        sig = significators(t, "modern_significators" in cfg.layers)
        dist = _trait_dist(cfg, t)
        if dist is None:
            cls = evidence_class(t)
            traits[t] = {"label": td["label"], "axis": td["axis"], "verdict": "not assessable", "z": None, "significators": {},
                         "evidence_class": cls,
                         "why": ("no planet is named for it in our corpus and no convention we hold (class 4: unknown)" if cls == 4 else
                                 "only modern convention names a planet for it, and that layer is off" if cls == 3 else
                                 "only verses with conditions speak of it; see verses_fired")}
            continue
        raw = float(_trait_raw(Zp, t, cfg))
        z = float(_place(raw, dist[0], dist[1]))
        strong = [p for p in sig if planets[p]["verdict"] == "strong"]
        weak = [p for p in sig if planets[p]["verdict"] == "weak"]
        against = sorted(p for p in sig if planets[p]["failed"])
        v = _verdict(z, cfg)
        # consistency (owner's rule): work through a planet that works against the person is never called good
        traits[t] = {"label": td["label"], "z": round(z, 3),
                     "verdict": "never" if t in POLICY_TRAITS else "okay" if v == "good" and against else v,
                     "chart_verdict": "okay" if v == "good" and against else v,
                     "capped_by": against if v == "good" and against else [], "through_failed": against,
                     "all_through_failed": bool(sig) and len(against) == len(sig),
                     "significators": {p: {"src": s, "planet": planets[p]["verdict"]} for p, s in sig.items()},
                     "split": bool(strong and weak), "strong_through": strong, "weak_through": weak,
                     "_z": z, "axis": td["axis"], "evidence_class": evidence_class(t),
                     # part 5: class-2 signification lists (Phaladeepika 2 etc.) read as significators is our generalisation;
                     # class-1 verses with conditions are tested separately (verses_fired, assess) and never scored
                     "layer": ("classical interpretation: planet signification lists, no condition; reading them for work is ours"
                               if any(s != "modern convention" for v in sig.values() for s in v) else "convention (modern significators)")}
    occ = {}
    for k, o in (ontology()["occupations"] if catalogue is None else catalogue).items():
        usable = [t for t in o["traits"] if traits[t]["z"] is not None]
        dist = _occ_dist(cfg, tuple(o["traits"]))
        cr = core(o)
        core_usable = [t for t in cr if t in usable]
        # part 5: an occupation is read only through at least one of its OWN functions; what it handles (subjects) and
        # where it happens (environments) are shared across a field, so on their own they cannot tell a surgeon from a
        # hospital manager and are not enough
        if not usable or dist is None or not core_usable:
            occ[k] = {"verdict": "not assessable", "z": None, "traits": o["traits"],
                      "why": "none of its core characteristics can be read from the chart" if usable else "nothing in it can be read",
                      "traits_not_assessable": [t for t in o["traits"] if t not in usable]}
            continue
        raw = float(_agg([traits[t]["_z"] for t in usable], cfg.occ_agg))
        z = float(_place(raw, dist[0], dist[1]))
        v = _verdict(z, cfg)
        against = sorted({p for t in usable for p in traits[t]["through_failed"]})
        if v == "good" and against:     # same consistency rule as for traits
            v = "okay"
        occ[k] = {"z": round(z, 3), "chart_verdict": v, "verdict": "never" if o.get("never") else v,
                  "traits": o["traits"], "split_traits": [t for t in usable if traits[t]["split"]],
                  "traits_not_assessable": [t for t in o["traits"] if t not in usable],
                  "convention_only_traits": [t for t in usable if traits[t]["layer"].startswith("convention")],
                  "core_assessed": core_usable, "core_not_assessable": [t for t in cr if t not in usable],
                  "assessed_share": round(len(usable) / len(o["traits"]), 3),
                  # part 6 (ask 9): the verdict covers only the defining (core) characteristics that can be read; an
                  # occupation read on part of them is 'partial' and every report says "read on k of n"
                  # review 2 (part 6): under half of the core read is 'thin' (the same half as review 3's low-coverage list)
                  "scope": "full" if len(core_usable) == len(cr) else "partial" if 2 * len(core_usable) >= len(cr) else "thin",
                  "core_read": f"{len(core_usable)} of {len(cr)}",
                  "capped_by": against if _verdict(z, cfg) == "good" and against else []}
    for x in traits.values():
        x.pop("_z", None)
    return {"config": cfg.name(), "planets": planets, "traits": traits, "occupations": occ}


@lru_cache(maxsize=8)
def base_rates(cfg: Config = DEFAULT) -> dict:
    """Measured share of the random charts on which each catalogue occupation is 'good' / 'avoid' (consistency rule
    and policy included). Each occupation's own rate; it does not depend on which other occupations exist."""
    T = table()
    F = fit(T, cfg)
    bad = failed(T, F, cfg)                                  # (N, 9)
    _, _, Z = _planet_dist(cfg)
    tz, tfail = {}, {}
    for t in ontology()["traits"]:
        d = _trait_dist(cfg, t)
        if d is None:
            continue
        tz[t] = d[2]
        idx = [PLANETS.index(p) for p in significators(t, "modern_significators" in cfg.layers)]
        tfail[t] = bad[:, idx].any(axis=1)
    out = {}
    for k, o in ontology()["occupations"].items():
        us = [t for t in o["traits"] if t in tz]
        dist = _occ_dist(cfg, tuple(o["traits"]))
        if not us or dist is None or not any(t in tz for t in core(o)):
            out[k] = {"good": None, "avoid": None}
            continue
        z = _place(_agg([tz[t] for t in us], cfg.occ_agg), dist[0], dist[1])
        capped = np.any([tfail[t] for t in us], axis=0)
        good = (z >= cfg.cut) & ~capped
        out[k] = {"good": 0.0 if o.get("never") else round(float(good.mean()), 3), "avoid": round(float((z <= -cfg.cut).mean()), 3),
                  "chart_good": round(float(good.mean()), 3)}
    return out


# ------------------------------------------------------------------ interactions (shown jointly, never scored)
def interactions(b, on: str, info: dict, planets: dict) -> dict:
    """Per planet: what helps and what harms it, read together. The texts give no weights for these, so they are not
    added to any score; a planet with both helpers and harmers is marked 'mixed' so its reading is not taken as clean."""
    c = ChartFacts(b, on)
    role = {p: info[p]["role"] for p in PLANETS}
    HELP, HARM = {"auspicious", "yogakaraka", "benefic"}, {"malefic"}
    out = {}
    for p in PLANETS:
        near = sorted(set(c.with_(p)) | {q for q in PLANETS if q != p and c.aspects_sign(q, c.sign[p])})
        helpers = [q for q in near if role[q] in HELP and not planets[q]["failed"]]
        harmers = [q for q in near if role[q] in HARM or planets[q]["failed"]]
        chain, seen = [p], {p}
        while True:
            d = c.dispositor(chain[-1])
            if d in seen:
                break
            chain.append(d); seen.add(d)
        disp = c.dispositor(p)
        own = []
        if info[p]["contested"]:
            own.append("its two lordship readings disagree (contested)")
        if info[p]["dignity"] == "debilitated":
            own.append(f"debilitated, {info[p]['nb']} cancellation condition(s)" + ("" if info[p]["debilitated"] else ": counted as cancelled"))
        if c.combust_eff(p):
            own.append("combust")
        state = ("mixed" if helpers and harmers else "helped" if helpers else "harmed" if harmers else "unaffected")
        out[p] = {"with_or_aspected_by": near, "helpers": helpers, "harmers": harmers, "state": state,
                  "dispositor": disp, "dispositor_reading": planets[disp]["verdict"] if disp != p else "own sign",
                  "dispositor_chain": chain, "own_conflicts": own,
                  "layer": "classical relations (conjunction, aspect, dispositor, BPHS 34 roles); not scored"}
    return out


# ------------------------------------------------------------------ everything about one chart
def assess(b, on: str, cfg: Config = DEFAULT, catalogue: dict | None = None, window: int = CF.TIME_WINDOW) -> dict:
    CF.check_latitude(b)
    A, info, notes = families(b, on, window)
    r = read(A, info, cfg, catalogue)
    r["interactions"] = interactions(b, on, info, r["planets"])
    for p, x in r["planets"].items():
        x.update({k: info[p][k] for k in ("house", "role", "contested", "debilitated", "dropped", "livelihood")})
        x["why"] = [t for fam, ts in info[p]["why"].items() if fam in (None, "lordship", "house", "capacity", "livelihood")
                    or fam in cfg.layers for t in ts]
        x["not_used_layers"] = sorted({fam for fam in info[p]["why"] if fam in LAYERS and fam not in cfg.layers})
    r["verses"] = verses_on_chart(b, on, info, window)
    for t, vs in r["verses"].items():
        if t in r["traits"]:
            x = r["traits"][t]
            x["verses_fired"] = vs
            pos = [v for v in vs if v["polarity"] == "+" and v["time_stable"]]
            neg = [v for v in vs if v["polarity"] == "-" and v["time_stable"]]
            # shown, never scored: a verse that names the characteristic on this chart against a weak reading (or the
            # reverse) is a disagreement the reader should see
            x["verse_disagrees"] = bool((pos and x["verdict"] == "avoid") or (neg and x["verdict"] == "good"))
    r["characteristics"] = characteristics(r)
    r["notes"] = notes
    r["layers_on"] = sorted(cfg.layers)
    r["layers_available"] = LAYERS
    r["version"] = VERSION
    return r


def characteristics(r: dict) -> dict:
    """The person's work profile in words, before any occupation name: supported and limited characteristics grouped by
    axis, conflicting tendencies, the verses whose conditions this chart meets, and what cannot be read."""
    T = r["traits"]
    by_axis = lambda v: {a: sorted(t for t, x in T.items() if x.get("axis") == a and x["verdict"] == v)
                         for a in dict.fromkeys(x.get("axis") for x in T.values()) if a}
    sup, lim = by_axis("good"), by_axis("avoid")
    return {"supported": [t for t, x in T.items() if x["verdict"] == "good"],
            "limited": [t for t, x in T.items() if x["verdict"] == "avoid"],
            "supported_by_axis": {a: v for a, v in sup.items() if v}, "limited_by_axis": {a: v for a, v in lim.items() if v},
            "strengths": [p for p, x in r["planets"].items() if x["verdict"] == "strong"],
            "limitations": [p for p, x in r["planets"].items() if x["verdict"] == "weak"],
            "conflicting": [{"trait": t, "strong_through": T[t]["strong_through"], "weak_through": T[t]["weak_through"]}
                            for t in T if T[t].get("split")],
            "environments": sorted(t for t in sup.get("environment", [])),
            "named_by_verses": sorted(t for t, vs in r.get("verses", {}).items() if any(v["polarity"] == "+" and v["time_stable"] for v in vs)),
            "verse_disagreements": sorted(t for t, x in T.items() if x.get("verse_disagrees")),
            "not_assessable": [t for t, x in T.items() if x["verdict"] == "not assessable"]}


def verses_on_chart(b, on: str, info: dict, window: int = CF.TIME_WINDOW) -> dict:
    """Class-1 verses (work_evidence.json) whose conditions this chart meets. A verse is 'time_stable' when its
    condition holds at the given time and at -window and +window minutes. Never scored (the texts give no weights)."""
    out = {}
    for t in ontology()["traits"]:
        for v in _verses(t):
            r = _verse_holds(b, on, info, window, v)
            if r is None:
                continue
            hold0, stable = r
            if hold0 or stable:
                out.setdefault(t, []).append({"src": v["src"], "condition": v["condition"], "polarity": v["polarity"],
                                              "relation": v["relation"], "words": v["words"], "time_stable": stable,
                                              "condition_read_by": v.get("condition_read_by"),
                                              "layer": "class 1: direct classical rule, condition met on this chart"})
    return out


_CTX = {}


def _ctx(b, on, window):
    """ChartFacts, coded FullChart and birth facts at -window, 0, +window (cached per birth)."""
    key = (b.year, b.month, b.day, b.hour, b.minute, b.second, b.tz_hours, b.lat, b.lon, b.true_node, on, window)
    if key not in _CTX:
        import birth_facts as BF
        CF.check_latitude(b)            # review 3: the same latitude limit as assess()
        bs = [b] + ([shift(b, m) for m in (-window, window)] if window else [])
        cf = [ChartFacts(x, on) for x in bs]
        fc = [BF.full_chart(x) for x in bs]
        if len(_CTX) > 32:
            _CTX.clear()
        _CTX[key] = (cf, [x[0] for x in fc], [x[1] for x in fc], {})
    return _CTX[key]


def _verse_holds(b, on, info, window, v):
    """(holds at the given time, holds at every time in the window) for one class-1 verse; None when the condition
    cannot be read on this chart (unparsed, or the coded condition needs an input we do not have)."""
    a = v["atoms"]
    if a is None:
        return None
    if a and a[0] == "livelihood_planet":
        h = bool(info[a[1]]["livelihood"])                       # families() keeps it only if time-stable
        return h, h
    cf, fcs, facts, memo = _ctx(b, on, window)
    if a and a[0] in ("coded", "facts"):
        if a[1] not in memo:
            import coded_eval as CE
            import birth_facts as BF
            e = CE.coded().get(a[1])
            if a[0] == "coded":
                rs = [CE.evaluate(e, chart=c) for c in fcs]
            else:
                rs = [BF.facts_match(e["cond"], F) for F in facts]
            memo[a[1]] = None if rs[0] is None else (bool(rs[0]), all(x is True for x in rs))
        return memo[a[1]]
    from work_verses import fires
    hold = [fires(c, a) for c in cf]
    return hold[0], all(hold)


def occupation_verses(b, on: str, info: dict, window: int = CF.TIME_WINDOW, catalogue: dict | None = None) -> dict:
    """Part 6, separate evidence layer: per occupation, the direct classical verses met on this chart, never weighted
    and never changing the verdict. Two kinds: verses that NAME the occupation (its old form: physician, scribe,
    minister ...) and verses on its CORE characteristics. Each is counted, not scored; time-stable ones are marked."""
    from work_ontology import evidence
    OV = evidence().get("occupation_verses", {})
    cat = catalogue if catalogue is not None else ontology()["occupations"]
    tv = verses_on_chart(b, on, info, window)
    out = {}
    for k, o in cat.items():
        named = []
        for v in OV.get(k, []):
            r = _verse_holds(b, on, info, window, v)
            if r and (r[0] or r[1]):
                named.append({"src": v["src"], "polarity": v["polarity"], "words": v["words"], "time_stable": r[1],
                              "condition": v["condition"], "condition_read_by": v.get("condition_read_by")})
        # review 3: a verse met under two core characteristics is counted once
        cv, seen_v = [], set()
        for t in core(o):
            for x in tv.get(t, []):
                if (x["src"], x["condition"], x["polarity"]) not in seen_v:
                    seen_v.add((x["src"], x["condition"], x["polarity"]))
                    cv.append({"trait": t, **x})
        st = lambda xs, p: sum(1 for x in xs if x["time_stable"] and x["polarity"] == p)
        nf, cf_ = st(named, "+"), st(cv, "+")
        in_named = sum(1 for v in OV.get(k, []) if v.get("atoms"))
        in_core = sum(1 for t in core(o) for v in _verses(t) if v.get("atoms"))
        rb = (BR or {}).get(k) if window == CF.TIME_WINDOW else None
        # review 4 (statistics): a bare count misleads (most charts meet some verse); each count is shown against the
        # same occupation's random-chart distribution, and 'none in the corpus' is kept apart from 'none met'
        if not in_named and not in_core:
            say = "no direct verse in our corpus bears on this occupation"
        elif rb is None:
            say = "verses met counted; no random-chart comparison for this window"
        else:
            above = [w for w, x, p95 in (("naming it", nf, rb["p95_named"]), ("on its defining characteristics", cf_, rb["p95_core"])) if x > p95]
            say = (("more verses met " + " and ".join(above) + " than on 95% of random charts")
                   if above else "no more verses met than on a typical chart")
        out[k] = {"named": named, "core": cv,
                  "named_for": nf, "named_against": st(named, "-"),
                  "core_for": cf_, "core_against": st(cv, "-"),
                  "in_corpus": {"naming_it": in_named, "on_core": in_core},
                  "random_charts": None if rb is None else {"median_named": rb["median_named_n"], "p95_named": rb["p95_named"],
                                                            "median_core": rb["median_core_n"], "p95_core": rb["p95_core"]},
                  "above_typical": None if rb is None else (nf > rb["p95_named"] or cf_ > rb["p95_core"]),
                  "say": say,
                  "note": "direct verses met on this chart at every time in the window; counted, never weighted, never "
                          "ranked; the occupation's verdict does not change; verses within one occupation are not "
                          "independent; no predictive validity is shown"}
    return out


def _verse_baserate():
    """rules/verse_layer_baserate.json (tools/verse_layer_baserate.py), only if built for the current evidence."""
    p = os.path.join(os.path.dirname(__file__), "..", "rules", "verse_layer_baserate.json")
    if not os.path.exists(p):
        return None
    x = json.load(open(p))
    from work_ontology import evidence
    return x["occupations"] if x.get("evidence_version") == evidence()["version"] and x.get("window_min") == CF.TIME_WINDOW else None


try:
    BR = _verse_baserate()
except Exception:       # pragma: no cover
    BR = None


def scorable_items(cfg: Config = DEFAULT) -> set:
    """The characteristics and subjects read() can score under this reading: those with at least one natal
    significator (class 2 without mundane-only lists; class 3 only when the modern layer is on). Reports and the
    coverage matrix must use this, never their own count (release fix, 19 Dec 2026)."""
    from work_ontology import evidence
    return {t for t in evidence()["evidence"] if significators(t, "modern_significators" in cfg.layers)}


def occupation_scope(o: dict, cfg: Config = DEFAULT) -> str:
    """full / partial / thin / none for an occupation from scorable_items(), the same rule read() applies."""
    cr = core(o)
    k = sum(1 for t in cr if t in scorable_items(cfg))
    return "none" if k == 0 else "full" if k == len(cr) else "partial" if 2 * k >= len(cr) else "thin"


# ------------------------------------------------------------------ robustness
_ROBUST = {}


def robust(b, on: str, uncertainty_min: int = 15, step: int = 5, catalogue: dict | None = None,
           variants: tuple | None = None) -> dict:
    key = (b.year, b.month, b.day, b.hour, b.minute, b.second, b.tz_hours, b.lat, b.lon, b.true_node, on, uncertainty_min, step, variants) \
        if catalogue is None else None
    import copy
    if key is not None and key in _ROBUST:
        return copy.deepcopy(_ROBUST[key])
    out = _robust(b, on, uncertainty_min, step, catalogue, variants)
    if key is not None:
        if len(_ROBUST) > 64:
            _ROBUST.clear()
        _ROBUST[key] = copy.deepcopy(out)
    return out


def _robust(b, on, uncertainty_min, step, catalogue, variants):
    """A conclusion is stated only if it holds at every birth time in the window AND under every alternative reading
    and every +-50% weight change (variants). Convention layers are not part of this test: they are shown separately
    (layer_effects) because they are optional by design."""
    u, step = int(uncertainty_min), int(step)
    if u < 0 or step < 1:
        raise ValueError("uncertainty_min must be >= 0 and step >= 1")
    # symmetric grid: 0, +-step, +-2 step ... and both ends (review 2: an odd window gave an uneven grid)
    shifts = sorted({0, -u, u, *(s * k * step for k in range(1, u // step + 1) for s in (-1, 1))}) if u else [0]
    V = (DEFAULT,) + (variants if variants is not None else INTERPRETATIONS + WEIGHTS)
    cells = {}
    for m in shifts:
        A, info, _ = families(shift(b, m) if m else b, on)
        for cfg in V:
            cells[(m, cfg)] = read(A, info, cfg, catalogue)

    def classify(kind):
        keys = cells[(0, DEFAULT)][kind].keys()
        out = {}
        for k in keys:
            vs = {c: cells[c][kind][k]["verdict"] for c in cells}
            base = vs[(0, DEFAULT)]
            allv = set(vs.values())
            by_time = {vs[(m, DEFAULT)] for m in shifts}
            by_var = {vs[(0, c)] for c in V}
            # review 3: an item that cannot be read in any cell is not "stable"; it is unreadable
            na = allv == {"not assessable"}
            out[k] = {"verdict": base, "verdicts": sorted(allv), "stable": len(allv) == 1 and not na, "not_assessable": na,
                      "share_same": round(sum(v == base for v in vs.values()) / len(vs), 3),
                      "breaks_on": [n for n, s in (("birth time", by_time), ("alternative reading or weights", by_var)) if len(s) > 1]
                      or (["birth time and reading together"] if len(allv) > 1 else []),
                      "fails_under": sorted({c.name() for (m, c), v in vs.items() if m == 0 and v != base})}
        return out
    P, T, O = classify("planets"), classify("traits"), classify("occupations")
    stable = lambda D, v: sorted(k for k, x in D.items() if x["stable"] and x["verdict"] == v)
    rec = {"traits_supported": stable(T, "good"), "traits_limited": stable(T, "avoid"),
           "occupations_supported": stable(O, "good"), "occupations_against": stable(O, "avoid"),
           "occupations_depend": sorted(k for k, x in O.items() if not x["stable"] and "good" in x["verdicts"]),
           "work_planets": stable(P, "strong"), "weak_planets": stable(P, "weak"),
           "occupations_not_assessable": sorted(k for k, x in O.items() if x["not_assessable"]),
           # review 3: supported occupations read through less than half of their characteristics are named
           "occupations_supported_low_coverage": sorted(
               k for k in stable(O, "good")
               if (cells[(0, DEFAULT)]["occupations"][k].get("assessed_share") or 0) < 0.5)}
    # review 1: robustness does not vary the convention layers (they are optional by design), so every supported item
    # that changes when a layer is switched is flagged with that layer
    # review 2: checked at EVERY time in the window, and an item read partly or wholly through modern significators
    # (traits with no verse) is flagged with that layer even when its verdict does not change
    les = {m: layer_effects(shift(b, m) if m else b, on, catalogue) for m in shifts}
    le = les[0]
    dep = {}
    base0 = cells[(0, DEFAULT)]
    for kind, keys in (("traits", rec["traits_supported"]), ("occupations", rec["occupations_supported"])):
        for k in keys:
            ls = {L for e in les.values() for L, x in e.items() if k in x[kind]}
            if kind == "traits" and base0["traits"][k]["layer"].startswith("convention"):
                ls.add("modern_significators")
            if kind == "occupations" and base0["occupations"][k].get("convention_only_traits"):
                ls.add("modern_significators")
            if ls:
                dep[k] = sorted(ls)
    rec["depends_on_layer"] = dep
    rec["occupations_supported_without_layer_dependence"] = [k for k in rec["occupations_supported"] if k not in dep]
    # part 5: an occupation read through only part of what it needs says so (not a layer: the corpus is silent there)
    # part 6 (ask 9): no comprehensive verdict for an occupation read on only part of its defining characteristics
    rec["occupations_supported_full_scope"] = [k for k in rec["occupations_supported"] if base0["occupations"][k].get("scope") == "full"]
    rec["occupations_supported_partial_scope"] = {k: {"read_on": base0["occupations"][k]["core_read"] + " defining characteristics",
                                                      "not_readable": base0["occupations"][k]["core_not_assessable"]}
                                                  for k in rec["occupations_supported"] if base0["occupations"][k].get("scope") in ("partial", "thin")}
    rec["partly_unassessable"] = {k: base0["occupations"][k]["traits_not_assessable"] for k in rec["occupations_supported"]
                                  if base0["occupations"][k].get("traits_not_assessable")}
    if not rec["traits_supported"] and not rec["occupations_supported"]:
        say = ("nothing about the kind of work holds across the birth-time window and the alternative readings: "
               "the chart cannot be relied on for a career choice")
    else:
        say = ("stated only what holds at every time in +-%d min and under every alternative reading and weight change; "
               "listed unordered, there is no first choice" % u) + (
              "; these depend on an optional convention layer: " + ", ".join(f"{k} ({'/'.join(v)})" for k, v in dep.items()) if dep else "")
    return {"uncertainty_min": u, "times": shifts, "variants": [c.name() for c in V], "cells": len(cells),
            "planets": P, "traits": T, "occupations": O, "recommendation": rec, "say": say,
            "layer_effects": le,
            "method": "each cell = one birth time x one reading; 'stable' = the same verdict in every cell"}


def layer_effects(b, on: str, catalogue: dict | None = None) -> dict:
    """Conclusions with and without each switchable layer, on this chart (ablation)."""
    A, info, _ = families(b, on)
    base = read(A, info, DEFAULT, catalogue)
    out = {}
    for L in LAYERS:
        cfg = Config(layers=DEFAULT_LAYERS ^ {L})
        r = read(A, info, cfg, catalogue)
        ch = lambda kind: {k: (base[kind][k]["verdict"], r[kind][k]["verdict"]) for k in base[kind]
                           if base[kind][k]["verdict"] != r[kind][k]["verdict"]}
        out[L] = {"switched": "on" if L in cfg.layers else "off", "what": LAYERS[L],
                  "planets": ch("planets"), "traits": ch("traits"), "occupations": ch("occupations")}
    return out


# ------------------------------------------------------------------ ways of working (all eight, separately)
def _needs_cap(c: str) -> bool:
    """One predicate for both places (review 2): own capital ('high') or capital shared with partners."""
    return c.startswith("high") or c == "shared"


def arrangements(b, on: str, structure: dict, wealth_r: dict, debt: bool = False) -> dict:
    """Each of the eight ways of working on its own: the chart's structure reading, the money goals it strains more
    (with the chart's reading of them, the same for every occupation) and practical cautions. Never a verdict on any
    occupation."""
    import work_model as WM
    out = {}
    for m, x in WM.MODELS.items():
        st = structure.get("ratings", {}).get(x["structure"])
        strained = {d: wealth_r.get("ratings", {}).get(d) for d in WM.EMPHASIS[m]}
        cautions = []
        if debt and _needs_cap(x["capital"]):
            cautions.append("needs own or shared capital: not while debts are being cleared (from the intake, not the chart)")
        if m == "own_trading":
            cautions.append("speculation is never advised (house policy)")
        out[m] = {**x, "chart_on_this_structure": st, "strains_more": strained, "cautions": cautions,
                  "layer": "practical exposure; chart only through work_structure and wealth"}
    return out


def occupation_ways(key: str, planets: dict, debt: bool = False, catalogue: dict | None = None, layers=DEFAULT_LAYERS) -> list:
    """The ways one occupation can be worked, each with its own exposure and cautions; none changes its verdict."""
    import work_model as WM
    o = (ontology()["occupations"] if catalogue is None else catalogue)[key]
    sig = {p for t in o["traits"] for p in significators(t, "modern_significators" in layers)}
    leak = sorted(p for p in sig if planets[p]["house"] == 12) if planets and "house" in next(iter(planets.values())) else []
    out = []
    for m in o["ways"]:
        x = WM.way(key, m) if key in ontology()["occupations"] else dict(WM.MODELS[m])
        c = []
        if x["stock"] and leak:
            c.append(f"holding stock while {', '.join(leak)} (behind this work) sit in the 12th: outflow (interpretation)")
        if debt and _needs_cap(x["capital"]):
            c.append("needs own or shared capital: not while debts are being cleared (from the intake, not the chart)")
        out.append({"model": m, **x, "cautions": c})
    return out
