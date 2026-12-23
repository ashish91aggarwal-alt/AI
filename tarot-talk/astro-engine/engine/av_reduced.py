"""Ashtakavarga reductions (BPHS 67-69): trikona shodhana, ekadhipatya shodhana, rashi / graha / shodhya pinda.

Wires the existing classical.av_pinda (and through it classical.trikona_shodhana and ekadhipatya_shodhana) to a
chart. Data only; nothing here is a prediction. summary_engine uses Saturn's reduced bindus and shodhya pinda as
extra data on each Sade Sati / dhaiya phase (the load label itself still comes from the plain BAV / SAV).
"""
from __future__ import annotations

from chart import BirthData, SIGNS, vedic_chart
from classical import av_pinda
from strength import AV, ashtakavarga, SEVEN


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


# ---- BPHS 66-68 (Santhanam) where it differs from the engine's main tables (which follow Brihat Jataka 9).
# Kept as the fallback reading (rules/variants.py bav_moon_venus, ekadhipatya_smaller_occupied); no report uses it.
# Checked 23 Dec 2026: the verses give the good places (lines) and the bad places (dots) separately, and they agree.
AV_BPHS = {
    "Moon": dict(AV["Moon"], Moon=[1, 3, 6, 7, 9, 10, 11], Mars=[2, 3, 5, 6, 10, 11], Jupiter=[1, 2, 4, 7, 8, 10, 11]),
    "Venus": dict(AV["Venus"], Mars=[3, 4, 6, 9, 11, 12]),
}
AV_LAGNA = {   # the lagna's own Ashtakavarga, BPHS 66.61-68 (49 points); the engine had none
    "Sun": [3, 4, 6, 10, 11, 12],
    "Moon": [3, 6, 10, 11, 12],
    "Mars": [1, 3, 6, 10, 11],
    "Mercury": [1, 2, 4, 6, 8, 10, 11],
    "Jupiter": [1, 2, 4, 5, 6, 7, 9, 10, 11],
    "Venus": [1, 2, 3, 4, 5, 8, 9],
    "Saturn": [1, 3, 4, 6, 10, 11],
    "Lagna": [3, 6, 10, 11],
}


def ashtakavarga_bphs(sign_of: dict) -> dict:
    """BAV by BPHS 66 for the seven planets and the lagna. sign_of: the seven planets and "Lagna" -> sign index.
    sav = the seven planets (337 points); sav_with_lagna adds the lagna's 49, as Santhanam's worked example does."""
    tables = {**AV, **AV_BPHS, "Lagna": AV_LAGNA}
    bav = {}
    for p, table in tables.items():
        row = [0] * 12
        for contributor, places in table.items():
            for n in places:
                row[(sign_of[contributor] + n - 1) % 12] += 1
        bav[p] = row
    sav = [sum(bav[p][s] for p in SEVEN) for s in range(12)]
    return {"bav": bav, "sav": sav, "sav_with_lagna": [sav[s] + bav["Lagna"][s] for s in range(12)],
            "tier": "A", "source": "BPHS 66.16-68 (Santhanam)", "note": "fallback tables; the main ones follow Brihat Jataka 9"}


def ekadhipatya_bphs(row: list, occupied: set) -> list:
    """BPHS 68.1-5 as Santhanam reads it: when the occupied sign has fewer points, the empty sign loses that many
    (3 and 1 leave 2). Phaladeepika 24.17, Jataka Parijata 10.42 and Hora Ratnam 8 set the empty sign equal to the
    smaller, which classical.ekadhipatya_shodhana does. Every other case is the same."""
    from classical import ekadhipatya_shodhana
    out = ekadhipatya_shodhana(row, occupied)
    for a, b in ((0, 7), (1, 6), (2, 5), (8, 11), (9, 10)):
        if (a in occupied) != (b in occupied) and row[a] and row[b]:
            occ, emp = (a, b) if a in occupied else (b, a)
            if row[occ] < row[emp]:
                out[emp] = row[emp] - row[occ]
    return out
