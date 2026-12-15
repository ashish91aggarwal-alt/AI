"""Muhurta finder for common events + remedy start timing.
Nakshatra lists follow the common Muhurta Chintamani tradition (labelled
'traditional'); personal checks use tarabala and chandrabala."""
from __future__ import annotations

from datetime import datetime, timedelta

from daily import panchang, TARA_SCORE, CHANDRA_GOOD, limbs
from chart import BirthData, vedic_chart, NAK_SPAN, SIGNS
from transits import combust_check
from strength import WEEKDAY_LORD

EVENT_NAK = {
    "marriage": {"Rohini", "Mrigashira", "Magha", "Uttara Phalguni", "Hasta", "Swati",
                 "Anuradha", "Mula", "Uttara Ashadha", "Uttara Bhadrapada", "Revati"},
    "griha_pravesh": {"Rohini", "Mrigashira", "Uttara Phalguni", "Chitra", "Anuradha",
                      "Uttara Ashadha", "Uttara Bhadrapada", "Revati"},
    "travel": {"Ashwini", "Mrigashira", "Punarvasu", "Pushya", "Hasta", "Anuradha",
               "Shravana", "Dhanishta", "Revati"},
    "business_start": {"Ashwini", "Rohini", "Pushya", "Hasta", "Chitra", "Anuradha",
                       "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada", "Revati"},
    "vehicle_purchase": {"Ashwini", "Rohini", "Mrigashira", "Punarvasu", "Pushya", "Hasta",
                         "Chitra", "Swati", "Anuradha", "Shravana", "Dhanishta", "Revati"},
    "job_start": {"Ashwini", "Rohini", "Mrigashira", "Punarvasu", "Pushya", "Hasta", "Chitra", "Anuradha",
                  "Uttara Phalguni", "Uttara Ashadha", "Shravana", "Uttara Bhadrapada", "Revati"},   # kshipra, mridu and dhruva stars, as for any lasting start
    "study_start": {"Ashwini", "Punarvasu", "Pushya", "Hasta", "Chitra", "Swati",
                    "Shravana", "Dhanishta", "Shatabhisha", "Revati"},
}
EVENT_HI = {"marriage": "विवाह", "griha_pravesh": "गृह प्रवेश", "travel": "यात्रा",
            "business_start": "व्यापार आरंभ", "vehicle_purchase": "वाहन खरीद",
            "study_start": "विद्यारंभ", "job_start": "नौकरी आरंभ"}
RIKTA = {"Chaturthi", "Navami", "Chaturdashi", "Amavasya"}
LASTING_START = {"job_start", "business_start", "griha_pravesh", "vehicle_purchase", "marriage"}   # no Kharmas; Shukla paksha or Krishna up to Panchami
AVOID_WEEKDAY = {"marriage": {"Tuesday", "Saturday"}, "griha_pravesh": {"Tuesday", "Sunday"}, "job_start": {"Tuesday", "Saturday"}}


_ECL = {}


def _eclipse_dates(start: datetime, days: int, tz: float) -> set:
    """Local dates of solar and (partial or total) lunar eclipses in the window; tradition avoids them for any start or payment."""
    import swisseph as swe
    key = (start.date(), days, tz)
    if key in _ECL:
        return _ECL[key]
    j0 = swe.julday(start.year, start.month, start.day, 0); end = j0 + days + 1; out = set()
    for fn, kind in ((swe.sol_eclipse_when_glob, "solar"), (swe.lun_eclipse_when, "lunar")):
        t = j0
        while True:
            r = fn(t, swe.FLG_MOSEPH); jm = r[1][0]
            if jm > end:
                break
            if kind == "solar" or r[0] & (swe.ECL_TOTAL | swe.ECL_PARTIAL):
                y, m, d, h = swe.revjul(jm + tz / 24)
                out.add(f"{y:04d}-{m:02d}-{d:02d}")
            t = jm + 10
    _ECL[key] = out
    return out


def _sankranti(rise_jd: float, next_rise_jd: float):
    """Julian day of the Sun's sign change between two sunrises, or None (bisection, sidereal)."""
    from daily import _sun_moon
    a, b = rise_jd, next_rise_jd
    sa = int(_sun_moon(a)[0] // 30)
    if int(_sun_moon(b)[0] // 30) == sa:
        return None
    for _ in range(30):
        m = (a + b) / 2
        if int(_sun_moon(m)[0] // 30) == sa:
            a = m
        else:
            b = m
    return b


def _limbs_at(dt: datetime, tz: float) -> dict:
    """Tithi and yoga at a local clock time (a window can start after the sunrise yoga or tithi has changed)."""
    import swisseph as swe
    from daily import limbs
    u = dt - timedelta(hours=tz)
    return limbs(swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60 + u.second / 3600))


def _clean_at(x: dict, tz: float, need_yoga: str | None = None) -> bool:
    """A window is clean when, at its start and end, the tithi is not Rikta, the yoga is not a bad one, and (if asked) the yoga still holds."""
    for t in (x["start"], x["end"]):
        L_ = _limbs_at(t, tz)
        if L_["tithi"] in RIKTA or L_["yoga_bad"] or (need_yoga and L_["yoga"] != need_yoga):
            return False
    return True


def _personal(b: BirthData, p: dict):
    nm = next(x for x in vedic_chart(b)["planets"] if x["name"] == "Moon")
    tara = (p["nakshatra_no"] - nm["nakshatra_no"]) % 9
    ch = (SIGNS.index(p["moon_sign"]) - int(nm["longitude"] // 30)) % 12 + 1
    return TARA_SCORE[tara] > 0 or tara == 0, ch in CHANDRA_GOOD


def find_muhurta(event: str, people: list, start: datetime, days=60,
                 lat=28.6139, lon=77.2090, tz=5.5, limit=8, variant: str = "engine") -> dict:
    """variant (rules/variants.py): 'krishna_to_dashami' allows Krishna paksha up to Dashami (Muhurta Chintamani 13, the
    fallback when the engine's Panchami rule leaves no date); 'mc_strict' also bars the Chaitra month and a movable
    lagna at sunrise for house entry (Muhurta Chintamani 13)."""
    out, rejected, near = [], {}, []
    MINOR = {"yoga", "chandrabala", "weekday"}
    d = start
    for _ in range(days):
        p = panchang(d, lat, lon, tz)
        why = []
        if p["nakshatra"] not in EVENT_NAK[event]:
            why.append("nakshatra")
        if p["tithi"] in RIKTA or p["tithi"] == "Purnima" and event == "travel":
            why.append("tithi")
        if p["yoga_bad"]:
            why.append("yoga")
        if p["bhadra"]:
            why.append("bhadra")
        if p["vara"] in AVOID_WEEKDAY.get(event, set()):
            why.append("weekday")
        if event in ("marriage", "griha_pravesh"):
            c = combust_check(d + timedelta(hours=12))
            if c["jupiter_combust"] or c["venus_combust"]:
                why.append("guru/shukra asta")
        if event in LASTING_START:
            from daily import _sun_moon as _sm
            if int(_sm(p["_rise_jd"])[0] // 30) in (8, 11):          # Sun in Sagittarius or Pisces: Kharmas
                why.append("kharmas")
            if p["paksha"] == "Krishna" and p["tithi_no"] > (25 if variant == "krishna_to_dashami" else 20):   # Krishna past Panchami
                why.append("paksha")
        if variant == "mc_strict" and event == "griha_pravesh":
            from daily import _sun_moon as _sm2
            sun_s = int(_sm2(p["_rise_jd"])[0] // 30)
            if sun_s == 11:
                why.append("chaitra")                                   # lunar Chaitra (amanta) runs while the Sun is in Pisces
            from chart import BirthData as _BD, vedic_chart as _vc
            lg = _vc(_BD(d.year, d.month, d.day, 9, 0, tz, lat, lon))["lagna"]["sign"]
            if lg in ("Aries", "Cancer", "Libra", "Capricorn"):
                why.append("movable lagna")
        if p["date"] in _eclipse_dates(start, days, tz):
            why.append("eclipse")
        if p["panchaka"] and event in ("griha_pravesh", "travel"):
            why.append("panchaka")
        import notes_layer as NL
        from daily import _sun_moon
        sun_l, moon_l, _ = _sun_moon(p["_rise_jd"] + 3 / 24)
        py = NL.panchang_yogas(p["_wd"], moon_l, sun_l, p["tithi_no"])
        names = {y["yoga"] for y in py}
        if names & {"Yamaghanta", "Jwalamukhi"}:
            why.append("yamaghanta/jwalamukhi")
        special = sorted(names & {"Amrit siddhi", "Ravi yoga"})
        for b in people:
            t_ok, c_ok = _personal(b, p)
            if not t_ok:
                why.append("tarabala")
            if not c_ok:
                why.append("chandrabala")
        if why:
            for w in set(why):
                rejected[w] = rejected.get(w, 0) + 1
            if len(set(why)) == 1 and set(why) <= MINOR and len(near) < limit:
                near.append({"date": p["date"], "vara": p["vara"], "nakshatra": p["nakshatra"],
                             "only_issue": why[0]})
        else:
            rk, yg = p["rahu_kaal"], p["yamaganda"]
            wins = [c for c in p["choghadiya"] if c["slot"] == "day" and c["quality"] == "good"
                    and not any(c["start"] < a["end"] and c["end"] > a["start"] for a in (rk, yg)) and _clean_at(c, tz)]
            if wins:
                out.append({"date": p["date"], "vara": p["vara"], "tithi": f"{p['paksha']} {p['tithi']}",
                            "nakshatra": p["nakshatra"], "special_yogas": special,
                            "windows": [f"{w['start']:%H:%M}-{w['end']:%H:%M} {w['name']}" for w in wins]})
                if len(out) >= limit:
                    break
        d += timedelta(days=1)
    return {"event": event, "event_hi": EVENT_HI[event], "dates": out,
            "second_best_dates": near,
            "days_rejected_by_reason": rejected,
            "note": "shortlist only - final muhurta lagna to be fixed by the consultant",
            "source": "Muhurta Chintamani tradition", "status": "traditional lists"}


def remedy_timing(b: BirthData, planet: str, start: datetime, days=30,
                  lat=28.6139, lon=77.2090, tz=5.5) -> dict:
    """Start a planet's remedy on its weekday, in its hora, Shukla paksha,
    good tarabala, outside Rahu kaal."""
    wd = {"Rahu": "Saturn", "Ketu": "Tuesday"}.get(planet)
    lord = planet if planet in WEEKDAY_LORD else ("Saturn" if planet == "Rahu" else "Mars")
    d = start
    for _ in range(days):
        p = panchang(d, lat, lon, tz)
        if p["vara_lord"] == lord and p["paksha"] == "Shukla" and not p["bhadra"] and not p["yoga_bad"] \
                and p["tithi"] not in RIKTA and p["date"] not in _eclipse_dates(start, days, tz):
            t_ok, _ = _personal(b, p)
            if t_ok:
                rk, yg = p["rahu_kaal"], p["yamaganda"]
                horas = [h for h in p["horas"][:12] if h["lord"] == lord
                         and not any(h["start"] < a["end"] and h["end"] > a["start"] for a in (rk, yg)) and _clean_at(h, tz)]
                if horas:
                    h = horas[0]
                    return {"planet": planet, "date": p["date"], "vara": p["vara"],
                            "time": f"{h['start']:%H:%M}-{h['end']:%H:%M} ({lord} hora)",
                            "why": "planet's weekday, its hora, Shukla paksha, good tarabala; no Rikta tithi, bad yoga, Bhadra or eclipse"}
        d += timedelta(days=1)
    return {"planet": planet, "date": None, "why": f"no ideal day in {days} days; use the planet's weekday at sunrise"}


def debt_repay_days(b: BirthData, start: datetime, days=90, limit=3,
                    lat=28.6139, lon=77.2090, tz=5.5) -> dict:
    """Good days to repay a loan. Popular muhurta rule (as printed by Drik Panchang's loan pages):
    never borrow on a Tuesday, at Sankranti or in Vriddhi yoga; the days barred for borrowing are the days
    favoured for repaying. Rejected: Rikta tithis (incl. Amavasya), bad yogas, Bhadra, eclipse days, poor
    tarabala or chandrabala. Sankranti counts from its moment; one after sunset counts for the next day.
    Window: Mars hora (else a good choghadiya) outside Rahu kaal and Yamaganda, and after the Sankranti moment."""
    from daily import _local
    ecl = _eclipse_dates(start, days, tz)
    out, d, carry = [], start, False
    for _ in range(days):
        p = panchang(d, lat, lon, tz)
        nxt = panchang(d + timedelta(days=1), lat, lon, tz)["_rise_jd"]
        sk = _sankranti(p["_rise_jd"], nxt)
        sk_today = sk is not None and sk < p["_set_jd"]
        after = _local(sk, tz) if sk_today else None
        kinds = [k for k, ok in (("Tuesday", p["vara"] == "Tuesday"), ("Sankranti", sk_today or carry),
                                 ("Vriddhi yoga", p["yoga"] == "Vriddhi")) if ok]
        carry = sk is not None and not sk_today
        t_ok, c_ok = _personal(b, p)
        if kinds and t_ok and c_ok and not p["bhadra"] and not p["yoga_bad"] and p["tithi"] not in RIKTA and p["date"] not in ecl:
            bad = (p["rahu_kaal"], p["yamaganda"])
            need = "Vriddhi" if kinds == ["Vriddhi yoga"] else None
            ok = lambda x: not any(x["start"] < a["end"] and x["end"] > a["start"] for a in bad) and (after is None or x["start"] >= after) and _clean_at(x, tz, need)
            hs = [h for h in p["horas"][:12] if h["lord"] == "Mars" and ok(h)]
            if hs:
                win = f"{hs[0]['start']:%H:%M}-{hs[0]['end']:%H:%M} (Mars hour)"
            else:
                cw = [c for c in p["choghadiya"] if c["slot"] == "day" and c["quality"] == "good" and ok(c)]
                win = f"{cw[0]['start']:%H:%M}-{cw[0]['end']:%H:%M} ({cw[0]['name']})" if cw else None
            if win:
                out.append({"date": p["date"], "vara": p["vara"], "nakshatra": p["nakshatra"], "tithi": p["tithi"],
                            "yoga": p["yoga"], "kind": kinds, "window": win})
                if len(out) >= limit:
                    break
        d += timedelta(days=1)
    return {"event": "debt_repay", "dates": out, "avoid_borrowing": "Tuesday, Sankranti, Vriddhi yoga",
            "source": "popular muhurta rule (Drik Panchang loan pages)", "status": "popular tradition"}


# worry -> the step a client can time, with its plain label. Marriage, children, health and the mind get no timing (owner's rule).
TASK_OF = {"debt_loans": ("debt_repay", "Repay a loan or pay an instalment"),
           "career_job": ("job_start", "Join a new job or send applications"),
           "business": ("business_start", "Start or expand a business"),
           "entrepreneurship": ("business_start", "Start or expand a business"),
           "travel_foreign": ("travel", "Begin a journey abroad"),
           "immigration_settlement": ("travel", "Begin a journey abroad"),
           "relocation": ("travel", "Begin a move or journey"),
           "education_school": ("study_start", "Begin studies or a course"),
           "higher_education": ("study_start", "Begin studies or a course"),
           "competitive_exams": ("study_start", "Begin a new study plan"),
           "property_home": ("griha_pravesh", "Move into a new home"),
           "home_construction": ("griha_pravesh", "Move into a new home"),
           "vehicles_comforts": ("vehicle_purchase", "Buy a vehicle")}


def task_days(b: BirthData, area_key: str, start: datetime, days=90, limit=3, live=None) -> dict | None:
    """live = (lat, lon, tz_hours, name) of where the person lives now; times are local to it. Default: birth place."""
    if area_key not in TASK_OF:
        return None
    lat, lon, tz, place = live or (b.lat, b.lon, b.tz_hours, None)
    ev, label = TASK_OF[area_key]
    if ev == "debt_repay":
        r = debt_repay_days(b, start, days, limit, lat, lon, tz)
        dates = [{"date": x["date"], "vara": x["vara"], "window": x["window"],
                  "why": " and ".join(x["kind"]) + f", {x['tithi']}" + ("" if x["yoga"] == "Vriddhi" else f", {x['yoga']} yoga") + f", {x['nakshatra']} star, good for you"} for x in r["dates"]]
        rule = "Tuesday, Sankranti and Vriddhi yoga days are the traditional days to repay; never borrow on them"
        return {"task": ev, "label": label, "dates": dates, "rule": rule, "place": place, "source": r["source"]}
    r = find_muhurta(ev, [b], start, days, lat, lon, tz, limit)
    dates = [{"date": x["date"], "vara": x["vara"], "window": x["windows"][0] if x["windows"] else None,
              "why": f"{x['nakshatra']} star, {x['tithi']}, good for you"} for x in r["dates"]]
    return {"task": ev, "label": label, "dates": dates, "place": place,
            "rule": "a star and lunar day tradition lists for this step, good for your birth star"}
