"""Work ontology and its astrological evidence, kept in two files (audit part 5, 2026-12-19).

rules/work_ontology.json   (built by tools/build_work_ontology.py) is written WITHOUT astrology:
  axes             the 17 dimensions (cognitive abilities ... ownership and financial exposure)
  characteristics  each on one axis, of one kind (ability, activity, context, style, arrangement, exposure), with the
                   O*NET / ESCO / ISCO / ICSE-18 element it follows
  subjects         what the work handles (goods, materials, beings, information): kept apart from characteristics
  industries       ISIC Rev. 5 sections
  occupations      ISCO-08 unit group, ISIC section, core characteristics, subjects, environments, ways of working
rules/work_evidence.json   (built by tools/build_work_evidence.py) holds, per characteristic or subject, mappings in four
  classes: 1 direct verse with its condition, 2 classical signification list (our generalisation), 3 modern convention,
  4 nothing. Classes 2 and 3 give the significators the engine reads planets through; class-1 verses are tested on the
  chart and shown (engine/work_verses.py); class 4 is reported as not assessable.

`ontology()["traits"]` is the view the engine reads: every characteristic and subject an occupation can name
(arrangement and exposure characteristics belong to ways of working, engine/work_model.py, and are left out of it).
"""
from __future__ import annotations

import json
import os
from functools import lru_cache

HERE = os.path.dirname(__file__)
PATH = os.path.join(HERE, "..", "rules", "work_ontology.json")
EVIDENCE = os.path.join(HERE, "..", "rules", "work_evidence.json")
PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
WAY_AXES = ("arrangement", "exposure")


@lru_cache(maxsize=1)
def ontology() -> dict:
    O = json.load(open(PATH, encoding="utf-8"))
    T = {}
    for k, x in O["characteristics"].items():
        if x["axis"] not in WAY_AXES:
            T[k] = {**x, "is_subject": False}
    for k, x in O["subjects"].items():
        T[k] = {**x, "is_subject": True}
    O["traits"] = T
    validate(O)
    return O


@lru_cache(maxsize=1)
def evidence() -> dict:
    E = json.load(open(EVIDENCE, encoding="utf-8"))
    if E.get("ontology_version") != json.load(open(PATH, encoding="utf-8"))["version"]:
        raise RuntimeError("rules/work_evidence.json was built for another ontology version: run tools/build_work_evidence.py")
    O = json.load(open(PATH, encoding="utf-8"))
    want = set(O["characteristics"]) | set(O["subjects"])
    if set(E["evidence"]) != want:      # review 3: never fall back silently on a missing or stale key
        raise RuntimeError(f"work_evidence.json keys differ from the ontology: missing {sorted(want - set(E['evidence']))[:10]}, "
                           f"extra {sorted(set(E['evidence']) - want)[:10]}; run tools/build_work_evidence.py")
    return E


def evidence_class(trait: str) -> int:
    return evidence()["evidence"][trait]["best_class"]


@lru_cache(maxsize=1)
def classical_significators() -> dict:
    """trait -> {planet: [corpus ids]} from class-2 signification lists (classical interpretation)."""
    out = {}
    for t, e in evidence()["evidence"].items():
        for x in e["class2"]:
            if x.get("mundane"):      # Brihat Samhita 16 (mundane): shown, never used as a natal significator
                continue
            out.setdefault(t, {}).setdefault(x["planet"], [])
            if x["src"] not in out[t][x["planet"]]:
                out[t][x["planet"]].append(x["src"])
    return out


def significators(trait: str, modern: bool = True) -> dict:
    """planet -> source list. Class 2 always; class 3 ('modern convention') only with the modern layer on."""
    out = {p: list(s) for p, s in classical_significators().get(trait, {}).items()}
    if modern:
        for x in evidence()["evidence"].get(trait, {}).get("class3", []):
            out.setdefault(x["planet"], []).append("modern convention")
    return out


def verses(trait: str) -> list:
    """Class-1 entries for a characteristic (applicable ones have atoms; the rest are listed, never applied)."""
    return evidence()["evidence"].get(trait, {}).get("class1", [])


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


def core(key_or_entry) -> list:
    o = ontology()["occupations"][key_or_entry] if isinstance(key_or_entry, str) else key_or_entry
    return o.get("core", [t for t in o["traits"] if t in ontology()["characteristics"] and not t.startswith("env_")])


def validate(O: dict, occupations: dict | None = None) -> None:
    """Every occupation names known characteristics, subjects and environments, and valid ways; no astrology inside."""
    from work_model import MODELS
    T = O["traits"]
    occ = occupations if occupations is not None else O["occupations"]
    for k, o in occ.items():
        bad = [t for t in o["traits"] if t not in T]
        if bad or not o["traits"]:
            raise ValueError(f"occupation {k}: unknown or no traits {bad}")
        if not o["ways"] or any(w not in MODELS for w in o["ways"]):
            raise ValueError(f"occupation {k}: bad ways {o['ways']}")
        for f in ("core", "subjects", "environments"):
            if f in o and any(t not in T for t in o[f]):
                raise ValueError(f"occupation {k}: unknown {f}")
    for k, x in O.get("characteristics", {}).items():
        if x["axis"] not in O["axes"]:
            raise ValueError(f"characteristic {k}: unknown axis")
