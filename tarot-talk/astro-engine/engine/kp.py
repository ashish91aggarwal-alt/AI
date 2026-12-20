"""KP judgement (promise + timing) and KP horary (1-249).
Method as practised in KP readers; event house groups are standard KP
practice (labelled)."""
from __future__ import annotations

from datetime import datetime, timedelta

import swisseph as swe

from chart import (BirthData, kp_chart, kp_lords, SIGNS, DASHA_ORDER,
                   DASHA_YEARS, NAK_SPAN, PLANETS, current_dasha, vedic_chart)

EVENTS = {  # main cusp, houses that give, houses that deny
    "marriage": (7, {2, 7, 11}, {1, 6, 10}),
    "job_career": (10, {2, 6, 10, 11}, {5, 8, 12}),
    "children": (5, {2, 5, 11}, {1, 4, 10}),
    "property_home": (4, {4, 11, 12}, {3, 5, 10}),
    "foreign_travel_settle": (12, {3, 9, 12}, {2, 4, 11}),
    "education": (4, {4, 9, 11}, {3, 8, 12}),
    "recovery_from_illness": (1, {1, 5, 11}, {6, 8, 12}),
    "win_dispute": (6, {6, 11}, {5, 12}),
    "business_gain": (7, {2, 7, 10, 11}, {5, 8, 12}),
    # KP house groups (loan promise 6 with 2, 11; repayment 12 with 5, 8; 5 = 12th from 6th). Still worth a KP reader's check.
    "loan_get": (6, {2, 6, 11}, {5, 8, 12}),
    "loan_repay": (12, {5, 8, 12}, {2, 6, 11}),
}
# Fallback house groups as KP Readers 3, 4 and 6 give them (rules/corpus/kp_reader_*.json). The engine's EVENTS stay first;
# these are tried when the primary reading does not fit (owner, 16 Dec 2026: conflicts kept as fallbacks; rules/variants.py).
EVENTS_READER = {
    "marriage": (7, {2, 7, 11}, {4, 6, 10}),            # Reader 4, Marriage denial (4, 6, 10 = 12th from 5, 7, 11)
    "children": (5, {2, 5, 11}, {4, 10, 12}),           # Reader 4, Child birth (12th from 5 and 11, plus 12)
    "education": (4, {4, 9, 11}, {3, 5, 8}),            # Reader 3, Education (stops under 3, 5, 8)
    "business_gain": (7, {2, 7, 10}, {5, 8, 12}),       # Reader 3, Business (judge 2, 7, 10)
    "loan_repay": (12, {4, 5, 8, 12}, {2, 6, 11}),      # Reader 3, Free from debts (discharge 4, 5, 8, 12)
    "job_career": (10, {2, 6, 10, 11}, {5, 8, 12}),     # Reader 6, X house (same groups; promotion adds 11)
}

EVENTS_HI = {"marriage": "विवाह", "job_career": "नौकरी/करियर", "children": "संतान",
             "property_home": "संपत्ति/घर", "foreign_travel_settle": "विदेश",
             "education": "शिक्षा", "recovery_from_illness": "रोग से सुधार",
             "win_dispute": "विवाद में जीत", "business_gain": "व्यापार लाभ",
             "loan_get": "कर्ज़ मिलना", "loan_repay": "कर्ज़ चुकाना"}


def significations(kp: dict) -> dict:
    """KP: a planet signifies houses of its star lord (strong) and its own
    (weaker): occupied first, then owned."""
    rows = {r["planet"]: r for r in kp["planets"]}
    owned = {p: set() for p in PLANETS}
    for c in kp["cusps"]:
        owned[c["sign_lord"]].add(c["cusp"])
    sig = {}
    for p, r in rows.items():
        st = r["star_lord"]
        strong = {rows[st]["house"]} | owned[st]
        weak = {r["house"]} | owned[p]
        if p in ("Rahu", "Ketu"):
            disp = r["sign_lord"]
            weak |= {rows[disp]["house"]} | owned[disp]
        sig[p] = {"strong": sorted(strong), "weak": sorted(weak - strong)}
    return sig


def judge(kp: dict, event: str, variant: str | None = None) -> dict:
    """variant='kp_reader' uses EVENTS_READER (fallback) where it differs from the engine's EVENTS."""
    cusp, good, bad = (EVENTS_READER if variant == "kp_reader" and event in EVENTS_READER else EVENTS)[event]
    sig = significations(kp)
    sub = kp["cusps"][cusp - 1]["sub_lord"]
    s = sig[sub]
    g = len(good & set(s["strong"])) + 0.5 * len(good & set(s["weak"]))
    n = len(bad & set(s["strong"])) + 0.5 * len(bad & set(s["weak"]))
    score = g - n
    # client-safe labels: never "denied" for life events
    verdict = ("supported" if score >= 1 else "supported with delays/effort"
               if score > 0 else "needs extra effort - consultant to review")
    timers = [p for p, x in sig.items() if good & set(x["strong"])]
    return {"event": event, "event_hi": EVENTS_HI[event], "cusp": cusp,
            "cusp_sub_lord": sub, "sub_lord_signifies": s,
            "good_houses": sorted(good), "deny_houses": sorted(bad),
            "score": score, "verdict": verdict,
            "timing_planets": timers,
            "source": "KP readers (cusp sub-lord rule)", "status": "KP practice",
            "variant": variant or "engine"}


def judge_all(b: BirthData, on: str) -> dict:
    kp = kp_chart(b)
    v = vedic_chart(b)
    chain = current_dasha(v["vimshottari"], on)
    out = {}
    for e in EVENTS:
        j = judge(kp, e)
        j["active_now"] = bool(set(chain) & set(j["timing_planets"]))
        if e in EVENTS_READER and EVENTS_READER[e] != EVENTS[e]:
            f = judge(kp, e, variant="kp_reader")
            if f["verdict"] != j["verdict"]:
                j["fallback"] = {"variant": "kp_reader", "verdict": f["verdict"], "score": f["score"],
                                 "deny_houses": f["deny_houses"], "good_houses": f["good_houses"]}
        out[e] = j
    return {"events": out, "running_dasha": chain}


# ------------------------------------------------ horary 1-249
def sub_table():
    """Start longitude of each of the 249 KP subs."""
    starts = []
    x, prev = 0.0, None
    step = 1 / 3600
    while x < 360:
        k = (kp_lords(x)["sub_lord"], int(x // 30), int(x // NAK_SPAN))
        if k != prev:
            starts.append(round(x, 6))
            prev = k
        x += step * 5
    return starts


def horary(number: int, when_local: datetime, lat: float, lon: float, tz=5.5) -> dict:
    assert 1 <= number <= 249
    starts = sub_table()
    target = starts[number - 1] + 0.01
    u = when_local - timedelta(hours=tz)
    j0 = swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60)
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
    def asc(j):
        return swe.houses_ex(j, lat, lon, b"P", swe.FLG_SIDEREAL)[1][0] % 360
    best, bj = 999, j0
    for k in range(0, 24 * 60, 4):
        j = j0 + k / 1440
        d = abs((asc(j) - target + 180) % 360 - 180)
        if d < best:
            best, bj = d, j
    lo, hi = bj - 4 / 1440, bj + 4 / 1440
    for _ in range(30):
        m = (lo + hi) / 2
        if ((asc(m) - target + 180) % 360 - 180) < 0:
            lo = m
        else:
            hi = m
    y, mo, d, h = swe.revjul(hi + tz / 24)
    t = datetime(y, mo, d) + timedelta(hours=h)
    hb = BirthData(t.year, t.month, t.day, t.hour, t.minute, tz, lat, lon, second=t.second)
    kp = kp_chart(hb)
    # KP horary: cusps from the chosen number, planets at the question time
    qb = BirthData(when_local.year, when_local.month, when_local.day, when_local.hour,
                   when_local.minute, tz, lat, lon)
    qkp = kp_chart(qb)
    cusps = [c["longitude"] for c in kp["cusps"]]
    def house_of(l):
        for i in range(12):
            a, z = cusps[i], cusps[(i + 1) % 12]
            if (l - a) % 360 < (z - a) % 360:
                return i + 1
        return 12
    for r in qkp["planets"]:
        r["house"] = house_of(r["longitude"])
    kp["planets"] = qkp["planets"]
    return {"number": number, "lagna_degree": target, "chart_moment": t.isoformat(timespec="seconds"),
            "kp": kp, "judge": lambda e: judge(kp, e),
            "source": "KP horary (1-249)", "status": "KP practice"}
