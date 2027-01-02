"""The timing, limit, start and procedure of each granth remedy (engine/remedy_calendar.py). Dates are checked against raw Swiss
Ephemeris positions, not against the module's own helpers. No client data: an invented chart (birth star 13 = Hasta, birth sign Virgo)."""
import os, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine"), os.path.join(HERE, "..", "rules")]
import swisseph as swe
import remedy_calendar as RC

PLACE, TODAY = (28.6139, 77.2090, 5.5), "2026-12-23"
FOOD = {"Sun": "rice cooked with jaggery", "Rahu": None}


def raw(iso):
    """(weekday, tithi 1-30, star 0-26) at sunrise"""
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    d = date.fromisoformat(iso); lat, lon, tz = PLACE
    r = swe.rise_trans(swe.julday(d.year, d.month, d.day, -tz), swe.SUN, swe.CALC_RISE, (lon, lat, 0))[1][0]
    s, m = (swe.calc_ut(r, b, swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0] for b in (swe.SUN, swe.MOON))
    return f"{d:%A}", int(((m - s) % 360) / 12) + 1, int(m // (360 / 27))


def row(i, step, kind, ref="Agni Purana", when=None, planet=None, status="allowed", **k):
    return dict(id=i, step=step, kind=kind, ref=ref, when=when, planet=planet, status=status, held_why=None if status == "allowed" else "it already helps this chart", **k)


ROWS = {r["id"]: r for r in [
    row("graha_shanti:Sun:mantra", "Worship Sun with its own Vedic mantra", "prayer", planet="Sun"),
    row("graha_shanti:Jupiter:mantra", "Worship Jupiter with its own Vedic mantra", "prayer", planet="Jupiter"),
    row("graha_shanti:Saturn:mantra", "Worship Saturn with its own Vedic mantra", "prayer", planet="Saturn", status="held"),
    row("vrata_texts_graha_p24_34", "Keep the Mars vow when Chaturthi falls on a Tuesday; perform it eight or four times.", "vow", when="Chaturthi on Tuesday", planet="Mars"),
    row("lal_kitab_1941_a_moon_49", "Rain water is helpful (keep rain water).", "conduct", ref="Lal Kitab 1941, Moon in house 12", planet="Moon"),
    row("view:birth_day:tara", "Before starting something on a bad star day, give the thing the verse names", "day gift", planets=[]),
    row("view:gochar:worship:Jupiter", "Worship Jupiter with yellow flowers", "prayer", planets=["Jupiter"])]}
CAL = RC.build(ROWS, TODAY, PLACE, 12, 5, {}, FOOD)


def test_start_days_hold():
    for p, wd in (("Sun", "Sunday"), ("Jupiter", "Thursday")):
        days = CAL[f"graha_shanti:{p}:mantra"]["start_days"]
        assert days and any(g["strict"] for g in days)
        for g in days:
            w, t, k = raw(g["date"])
            assert w == wd and t <= 15 and t not in (4, 9, 14), g
            assert (k - 12) % 9 not in (2, 4, 6), g          # Vipat, Pratyari, Vadha from the birth star


def test_vow_dates_and_limit():
    v = CAL["vrata_texts_graha_p24_34"]
    assert v["dates"] and all(raw(d)[0] == "Tuesday" and raw(d)[1] in (4, 19) for d in v["dates"])
    assert "4 or 8 times, then stop" in v["safe"] and v["start"].startswith("Tue 12 Jan 2027")


def test_marks():
    assert CAL["graha_shanti:Sun:mantra"]["safe"] == "Safe to continue"
    h = CAL["graha_shanti:Saturn:mantra"]
    assert h["safe"] == "Do not start now" and not h["steps"] and not h["start"] and "start_days" not in h
    assert "40 to 43 days, then stop" in CAL["lal_kitab_1941_a_moon_49"]["safe"]
    assert "while the passage runs" in CAL["view:gochar:worship:Jupiter"]["safe"]
    for i, x in CAL.items():
        assert x["timing"] and x["safe"], i
        if ROWS[i]["status"] == "allowed":
            assert x["steps"] and (x["start"] or "start_days" in x), i


def test_stays_and_star_days():
    st = RC.hard_passages("Jupiter", 5, TODAY)
    assert st[0][1] < st[1][0] < st[1][1]
    t = CAL["view:birth_day:tara"]["tara"]
    assert all(v for v in t.values())


def test_clip_keeps_the_clean_part():
    from datetime import datetime as D
    h = {"lord": "Jupiter", "start": D(2027, 2, 11, 13, 5), "end": D(2027, 2, 11, 14, 0)}
    c = RC._clip(h, [{"start": D(2027, 2, 11, 13, 40), "end": D(2027, 2, 11, 15, 0)}])
    assert (c["start"].minute, c["end"].minute) == (5, 40)
    assert RC._clip(h, [{"start": D(2027, 2, 11, 13, 10), "end": D(2027, 2, 11, 15, 0)}]) is None


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("ok", k)
