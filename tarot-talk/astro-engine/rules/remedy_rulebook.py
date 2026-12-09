"""
REMEDY RULEBOOK: the one compiled book of every remedy and remedy-related rule the report may print.

Sources (the only places remedy text is written by hand):
  planet_persona.py   character, metaphors, fault -> remedy (by axis), worship
  remedy_catalog.py   research-graded catalog: 9 planets x life dimensions (daan, seva, worship, conduct ...)
  lal_kitab.py        Lal Kitab house remedies (safety-filtered) and general rules
  links.py            Vastu direction and home tip, Lal Kitab family ties and pakka ghar, day, colour, free remedy
  ontology_domains.py classical practice and practical step per life area (Rin Mochan for debt ...)
  transit_advice.py   what to watch, use and leave during slow-planet transits

Nothing else may hold remedy text. The JS engine embeds this file at build time and refuses a stale copy;
the Python engine reads the source modules directly. Build: python3 rules/remedy_rulebook.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "remedy_rulebook.json")
SOURCES = ["planet_persona.py", "remedy_catalog.py", "lal_kitab.py", "lal_kitab_hi.py", "links.py", "ontology_domains.py", "transit_advice.py", "trees.py"]


def source_hash() -> str:
    h = hashlib.sha256()
    for f in SOURCES:
        with open(os.path.join(HERE, f), "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:16]


def _jsonl(name):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scouting", "remedy-scout", name)
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def build() -> dict:
    import planet_persona as PP
    import remedy_catalog as RC
    import lal_kitab as LKM
    import lal_kitab_hi as LKH
    import links as L
    import transit_advice as TA
    import trees as TR
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "engine"))
    from domain_model import DOMAINS

    entries = list(RC.R)                      # the catalog's own entry list (not its compiled JSON)
    planets = {}
    for p in L.PLANETS:
        dirs = [d for d, q in L.DIRECTION_PLANET.items() if q == p] or [L.KETU_DIRECTION["value"]]
        pick = lambda dim, direction: next((e["text"] for e in entries if e["planet"] == p and e["dim"] == dim and e["direction"] == direction), None)
        planets[p] = {
            "persona": PP.PERSONA.get(p),
            "day": L.DAY[p], "colour": L.COLOUR[p], "direction": dirs[0], "vastu_tip": L.VASTU_TIP[p],
            "lk_pakka_ghar": L.LK_PAKKA_GHAR[p], "lk_relatives": L.LK_RELATIVES[p], "free_remedy": L.FREE_REMEDY[p],
            "daan": pick("giving", "calm"),          # giving away its items calms a pressing planet
            "seva": pick("giving", "both"),          # service: for a planet that must not be weakened (lagna lord)
            "worship": pick("worship", "both"),
            "lal_kitab": {str(h): LKM.LK[p].get(h, []) for h in range(1, 13)} if p in LKM.LK else {},
            "lal_kitab_hi": {str(h): LKH.LK_HI[p].get(h, []) for h in range(1, 13)} if p in LKH.LK_HI else {},
            "lal_kitab_effect": {str(h): LKM.EFFECT[p][h] for h in range(1, 13)} if p in LKM.EFFECT else {},
            "catalog": [e for e in entries if e["planet"] == p],
        }
    areas = {k: {"title": d.get("en"), "practice": d.get("remedies") or [], "practical": d.get("practical")} for k, d in DOMAINS.items()}
    book = {
        "_meta": {"name": "Tarot Talk remedy rulebook", "source_hash": source_hash(), "sources": SOURCES,
                  "order": "research first, professional practice next, classical texts, then folk tradition",
                  "never": ["gemstones", "costly puja or yantra", "borrowing money for a remedy", "fasting for pregnant, ill or minors"]},
        "planets": planets,
        "areas": areas,
        "lal_kitab_general": LKM.GENERAL,
        # remedy scout (tarot-talk/scouting/remedy-scout): accepted after the weekly independent review, and the
        # automatic never-advise list (gems, costly products, water dumping, harm to animals, fear, guarantees, cures)
        "scouted": _jsonl("accepted.jsonl"), "never_advise": _jsonl("negative.jsonl"),
        "transit": {"care": TA.CARE, "use": TA.USE, "leave": TA.LEAVE},
        "trees": {"nakshatra": TR.NAK_TREE, "planet": TR.PLANET_TREE, "safety": "toxic traditional plants (Kuchla, Aak) are replaced by safe trees"},
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, indent=1)
    return book


if __name__ == "__main__":
    b = build()
    print("rulebook", b["_meta"]["source_hash"], {p: bool(v["daan"] and v["worship"] and v["persona"]) for p, v in b["planets"].items()},
          len(b["areas"]), "areas")
