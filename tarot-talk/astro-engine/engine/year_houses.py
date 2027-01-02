"""Judging the twelve houses of the year chart (Hayanaratna ch.6; knowledge scout, 31 Dec 2026).

house_state: Hayanaratna 6.1. A house prospers when its own lord and benefics sit in it or see it (by the year chart's sign
aspects, all but the 2nd, 6th, 8th and 12th), and is spoiled by malefics; the greater number wins, an equal number is "mixed"
and the text then weighs strength. Its lord in an angle from the lagna or from the house itself raises it; in the 6th, 8th or
12th from either lowers it. For planets sitting in the 6th the Tajika authors turn it round (p.561): malefics keep trouble
away, benefics bring it. "good" for the 6th, 8th and 12th means less of their trouble (Satyacharya, p.561).
house_lines: the planet-in-house results of Tajikapadmakosha and Manittha (6.2-6.13) for the planets of one year chart.
travel_direction: 6.10 (Romaka and Balabhadra's rule, p.699).
Not used in reports yet."""
from __future__ import annotations
from annual import TAJIKA_ASPECT, sign_dist
from classical_match import LORD

BENEFICS, MALEFICS = {"Mercury", "Jupiter", "Venus"}, {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
DIRECTION = ("east", "south", "west", "north")  # fire, earth, air, water signs


def moon_is_benefic(sun: float, moon: float) -> bool:
    """from the middle of the bright eighth tithi to the middle of the dark eighth (Manittha, p.579)"""
    return 90 <= (moon - sun) % 360 < 270


def _touches(planet: str, sign: int, house_sign: int) -> bool:
    if planet in ("Rahu", "Ketu"):             # the nodes cast no aspect in the year chart
        return sign == house_sign
    return (sign_dist(sign * 30, house_sign * 30) - 1) * 30 in TAJIKA_ASPECT


def house_state(vc: dict, house: int) -> dict:
    lon = {p["name"]: p["longitude"] for p in vc["planets"]}
    sg = {p: int(x // 30) for p, x in lon.items()}
    asc = int(vc["lagna"]["longitude"] // 30)
    hs = (asc + house - 1) % 12
    lord = LORD[hs]
    ben = BENEFICS | ({"Moon"} if moon_is_benefic(lon["Sun"], lon["Moon"]) else set())
    helped, hurt = [], []
    for p in sg:
        if p not in ben | MALEFICS | {"Moon"} or not _touches(p, sg[p], hs):
            continue
        good = p in ben
        if house == 6 and sg[p] == hs:
            good = not good
        (helped if good or p == lord else hurt).append(p)
    from_lagna, from_house = (sg[lord] - asc) % 12 + 1, (sg[lord] - hs) % 12 + 1
    raises = [n for n, d in (("lagna", from_lagna), ("house", from_house)) if d in (1, 4, 7, 10)]
    lowers = [n for n, d in (("lagna", from_lagna), ("house", from_house)) if d in (6, 8, 12)]
    n = len(helped) - len(hurt)
    state = "quiet" if not helped and not hurt else "good" if n > 0 else "hard" if n < 0 else "mixed"
    return {"house": house, "lord": lord, "helped_by": helped, "hurt_by": hurt, "state": state, "lord_raises_from": raises,
            "lord_lowers_from": lowers, "rule": "Hayanaratna 6.1, p.557-563", "tier": "A"}


def house_lines(vc: dict, include_held: bool = False, books: tuple = ("pk", "mn")) -> list:
    """planet-in-house lines that hold in this year chart, both books; a third, "vt" (Varsha Tantra 17.50-61, in Hayanaratna 8.6), can be
    asked for, and the text allows all three in a month chart. Held-back lines (health, birth, enemies, hard results)
    only with include_held, for private reading."""
    import json, os
    import coded_eval as ce
    import sys
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules")
    if root not in sys.path:
        sys.path.append(root)
    from corpus_loader import gate_hits
    coded = json.load(open(os.path.join(root, "coded", "hayanaratna.json"), encoding="utf-8"))["entries"]
    c = ce.FullChart.from_vedic(vc)
    out = []
    for r in json.load(open(os.path.join(root, "corpus", "hayanaratna.json"), encoding="utf-8"))["rules"]:
        if not any(f"_{k}_" in r["id"] for k in books):
            continue
        held = not r["advise"] or bool(gate_hits(r))
        if held and not include_held:
            continue
        if ce.evaluate(coded[r["id"]], c):
            out.append({"id": r["id"], "planet": r["planet"], "text": r["content"], "ref": r["ref"], "held": held})
    return out


def travel_direction(vc: dict, strength: dict) -> str:
    """strength: points of the planets that make the travel link. The strongest one's sign gives the direction; if several are
    equally strong, the one in an angle; if none of those is in an angle, the ninth sign. Equal planets in angles whose signs
    point different ways: the text does not settle it, so "unclear"."""
    sg = {p["name"]: int(p["longitude"] // 30) for p in vc["planets"]}
    asc = int(vc["lagna"]["longitude"] // 30)
    top = [p for p in strength if strength[p] == max(strength.values())]
    if len(top) > 1:
        top = [p for p in top if (sg[p] - asc) % 12 in (0, 3, 6, 9)]
    ways = {DIRECTION[sg[p] % 4] for p in top} or {DIRECTION[(asc + 8) % 4]}
    return ways.pop() if len(ways) == 1 else "unclear"
