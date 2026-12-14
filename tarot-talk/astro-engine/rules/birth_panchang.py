"""Birth in the five limbs of the panchang: what the granth says about the person (owner, 14 Dec 2026).

Owner: "Include meanings, behaviour, personality descriptions of each such label which defines a person according to
granth. Add it in engine." Data: birth_panchang.json, from Mansagari (Vanshidhar's Hindi tika), janma phala of tithi
(and its Nanda/Bhadra/Jaya/Rikta/Purna group), vara (Vedic weekday, sunrise to sunrise), nakshatra, nitya yoga and karana.
Each entry keeps: the verse opening, a literal translation, 'gifts' and 'watch' (the verse's own traits in plain words)
and 'sensitive' (harm to mother, short life, illness, poison: computed and kept, never printed for the client).
The kundli report (kundli-report/src) embeds the same JSON at build time, so both read one table.
"""
import json, os

DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "birth_panchang.json"), encoding="utf-8"))
MOVABLE = ["Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti"]


def karana_index(elongation_deg: float) -> int:
    """Index into DATA['karana'] (Bava..Vishti = 0..6, Shakuni 7, Chatushpada 8, Naga 9, Kimstughna 10)."""
    k = int((elongation_deg % 360) // 6)
    if k == 0: return 10
    if k >= 57: return {57: 7, 58: 8, 59: 9}[k]
    return (k - 1) % 7


def janma_phala(sun_lon: float, moon_lon: float, vedic_weekday: int) -> dict:
    """vedic_weekday: 0 = Sunday (the day that began at the sunrise before birth)."""
    el = (moon_lon - sun_lon) % 360; ti = int(el // 12)
    t_idx = 14 if ti == 14 else 15 if ti == 29 else ti % 15
    out = {"tithi": DATA["tithi"][t_idx], "tithi_group": DATA["tithi_group"][(ti % 15) % 5],
           "paksha": "Shukla" if ti < 15 else "Krishna", "vara": DATA["vara"][vedic_weekday],
           "nakshatra": DATA["nakshatra"][int(moon_lon % 360 // (360 / 27))],
           "yoga": DATA["yoga"][int((sun_lon + moon_lon) % 360 // (360 / 27))],
           "karana": DATA["karana"][karana_index(el)], "source": DATA["_source"]}
    return out
