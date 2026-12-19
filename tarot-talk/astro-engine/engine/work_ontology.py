"""Work ontology: characteristics first, occupations downstream (redesign, audit part 4, 2026-12-19).

rules/work_ontology.json holds
  traits       work characteristics. Each has a label, a plain gloss, environments and responsibilities (our wording,
               layer "interpretation"), and its significator planets. Classical significators are read from the verses
               already coded in profession_combos.py (BJ 10.2-3, JP 15.44-50, 15.68, 15.71, Saravali 34.59-65), so the
               ontology cannot drift from them. 'modern_significators' are modern astrology convention (switchable layer).
  occupations  each one: the traits it expresses (our modern mapping), function, industry, environment, the ways it
               can be worked (work_model.MODELS), whether it deals in goods and whether owning it needs heavy capital.
  dimensions   the vocabularies: functions, industries, environments, employment structures, ownership, capital
               exposure, income mechanisms.

Extending: add an occupation to the JSON (or pass a different catalogue to work_profile.assess). Nothing about the
person's chart changes: planets and traits are read before any occupation is looked at (tested).
"""
from __future__ import annotations

import json
import os
from functools import lru_cache

PATH = os.path.join(os.path.dirname(__file__), "..", "rules", "work_ontology.json")
PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")


@lru_cache(maxsize=1)
def ontology() -> dict:
    O = json.load(open(PATH, encoding="utf-8"))
    validate(O)
    return O


@lru_cache(maxsize=1)
def classical_significators() -> dict:
    """trait -> {planet: [corpus ids]} from the verses coded in profession_combos (classical layer)."""
    import profession_combos as PC
    out = {}

    def add(p, doms, src):
        for d in doms:
            out.setdefault(d, {}).setdefault(p, [])
            out[d][p] += [s for s in src if s not in out[d][p]]
    for p, (src, doms, _t) in PC.LIVELIHOOD.items():
        add(p, doms, src)
    for p, doms in PC.G15_68.items():
        add(p, doms, ["jataka_parijata_e_15_68"])
    for p, doms in PC.G15_71.items():
        add(p, doms, ["jataka_parijata_e_15_71"])
    for p, (src, doms) in PC.SAR34.items():
        add(p, doms, src)
    return out


def significators(trait: str, modern: bool = True) -> dict:
    """planet -> source list ('modern convention' for the switchable layer)."""
    out = {p: list(s) for p, s in classical_significators().get(trait, {}).items()}
    if modern:
        for p in ontology()["traits"][trait].get("modern_significators", []):
            out.setdefault(p, []).append("modern convention")
    return out


def canonical(key: str) -> str:
    O = ontology()["occupations"]
    if key in O:
        return key
    for k, o in O.items():
        if key in o.get("aliases", []):
            return k
    raise KeyError(key)



def aliases() -> dict:
    return {a: k for k, o in ontology()["occupations"].items() for a in o.get("aliases", [])}


def validate(O: dict, occupations: dict | None = None) -> None:
    """Every occupation names known traits and ways; every trait has at least one significator source."""
    from work_model import MODELS
    T = O["traits"]
    occ = occupations if occupations is not None else O["occupations"]
    for k, o in occ.items():
        bad = [t for t in o["traits"] if t not in T]
        if bad or not o["traits"]:
            raise ValueError(f"occupation {k}: unknown or no traits {bad}")
        if not o["ways"] or any(w not in MODELS for w in o["ways"]):
            raise ValueError(f"occupation {k}: bad ways {o['ways']}")
    env = set(O["dimensions"]["environments"])
    for t, x in T.items():
        if set(x["environment"]) - env:
            raise ValueError(f"trait {t}: environment outside the vocabulary {set(x['environment']) - env}")
        if not x.get("modern_significators") and t not in _classical_domains():
            raise ValueError(f"trait {t}: no significator at all")
        if any(p not in PLANETS for p in x.get("modern_significators", [])):
            raise ValueError(f"trait {t}: unknown planet")


def _classical_domains():
    import profession_combos as PC
    d = set()
    for _src, doms, _t in PC.LIVELIHOOD.values():
        d |= set(doms)
    for v in list(PC.G15_68.values()) + list(PC.G15_71.values()):
        d |= set(v)
    for _src, v in PC.SAR34.values():
        d |= set(v)
    return d
