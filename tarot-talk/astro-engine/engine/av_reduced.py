"""Ashtakavarga reductions (BPHS 67-69): trikona shodhana, ekadhipatya shodhana, rashi / graha / shodhya pinda.

Wires the existing classical.av_pinda (and through it classical.trikona_shodhana and ekadhipatya_shodhana) to a
chart. Data only; nothing here is a prediction. summary_engine uses Saturn's reduced bindus and shodhya pinda as
extra data on each Sade Sati / dhaiya phase (the load label itself still comes from the plain BAV / SAV).
"""
from __future__ import annotations

from chart import BirthData, SIGNS, vedic_chart
from classical import av_pinda
from strength import ashtakavarga, SEVEN


def sign_of_chart(chart: dict) -> dict:
    so = {p["name"]: SIGNS.index(p["sign"]) for p in chart["planets"]}
    so["Lagna"] = SIGNS.index(chart["lagna"]["sign"])
    return so


def av_reduced_from(av: dict, sign_of: dict) -> dict:
    """av: strength.ashtakavarga output ({"bav", "sav"}); sign_of: planet -> sign index (seven planets needed)."""
    pin = av_pinda(av["bav"], {p: sign_of[p] for p in SEVEN})
    planets = {}
    for p, x in pin["planets"].items():
        planets[p] = {"bav": list(av["bav"][p]), "after_trikona": x["after_trikona"], "reduced": x["after_ekadhipatya"],
                      "reduced_total": sum(x["after_ekadhipatya"]), "rashi_pinda": x["rashi_pinda"],
                      "graha_pinda": x["graha_pinda"], "shodhya_pinda": x["shodhya_pinda"]}
    return {"planets": planets, "sav": list(av["sav"]),
            "reduced_sav": [sum(planets[p]["reduced"][s] for p in planets) for s in range(12)],
            "source": pin["source"], "status": pin["status"],
            "note": "reduced bindus and pindas are tradition's data for transit and longevity work; shown, never a forecast"}


def av_reduced(b: BirthData) -> dict:
    so = sign_of_chart(vedic_chart(b))
    return av_reduced_from(ashtakavarga(so), so)
