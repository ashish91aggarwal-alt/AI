"""
FESTIVALS AND VRAT DAYS for a year (panchang based).

Lunar months are amanta (new moon to new moon) and take their name from the Sun's sign at the new moon
that starts them (Sun in Pisces -> Chaitra ...). A month in which the Sun does not change sign is adhika
(extra) and carries no festival. A festival falls on the civil day whose sunrise tithi is the festival's
tithi; if that tithi starts and ends between two sunrises (kshaya), the day it began is used.
Regional customs differ (purnimanta naming in the north shifts Krishna-paksha month names by one); dates
here follow the common amanta rule and are for planning, not a temple calendar.
"""
from __future__ import annotations

from datetime import datetime, timedelta

MONTH_BY_SUN = ["Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada", "Ashvin", "Kartika",
                "Margashirsha", "Pausha", "Magha", "Phalguna", "Chaitra"]          # index = Sun sign at new moon (Aries=0)
# (amanta month, tithi 1-30 with 16-30 = Krishna paksha): festival
FESTIVALS = {
    ("Chaitra", 1): "Chaitra Navratri begins / Ugadi / Gudi Padwa", ("Chaitra", 9): "Ram Navami", ("Chaitra", 15): "Hanuman Jayanti",
    ("Vaishakha", 3): "Akshaya Tritiya", ("Vaishakha", 15): "Buddha Purnima", ("Jyeshtha", 30): "Vat Savitri (Amavasya)",
    ("Ashadha", 11): "Devshayani Ekadashi", ("Ashadha", 15): "Guru Purnima", ("Shravana", 5): "Nag Panchami",
    ("Shravana", 15): "Raksha Bandhan", ("Shravana", 23): "Krishna Janmashtami", ("Bhadrapada", 4): "Ganesh Chaturthi",
    ("Bhadrapada", 14): "Anant Chaturdashi", ("Bhadrapada", 30): "Pitru Paksha ends (Mahalaya Amavasya)",
    ("Ashvin", 1): "Sharad Navratri begins", ("Ashvin", 10): "Dussehra (Vijayadashami)", ("Ashvin", 15): "Sharad Purnima",
    ("Ashvin", 19): "Karva Chauth", ("Ashvin", 28): "Dhanteras", ("Ashvin", 30): "Diwali (Lakshmi Puja)",
    ("Kartika", 1): "Govardhan Puja", ("Kartika", 2): "Bhai Dooj", ("Kartika", 6): "Chhath Puja", ("Kartika", 11): "Dev Uthani Ekadashi",
    ("Kartika", 15): "Kartik Purnima / Dev Diwali", ("Magha", 5): "Vasant Panchami", ("Magha", 29): "Maha Shivaratri",
    ("Phalguna", 15): "Holika Dahan", ("Phalguna", 16): "Holi",
}
VRAT = {11: "Ekadashi", 26: "Ekadashi", 13: "Pradosh", 28: "Pradosh", 15: "Purnima", 30: "Amavasya",
        19: "Sankashti Chaturthi", 29: "Masik Shivratri", 4: "Vinayaka Chaturthi", 8: "Durga Ashtami"}
# Maha Shivaratri is Phalguna Krishna 14 in purnimanta = Magha Krishna 14 (tithi 29) in amanta
# the time of day at which the tithi must prevail (kala vyapti); default sunrise (udaya)
KALA = {"Diwali (Lakshmi Puja)": "pradosh", "Dhanteras": "pradosh", "Holika Dahan": "pradosh", "Karva Chauth": "pradosh",
        "Krishna Janmashtami": "nishita", "Maha Shivaratri": "nishita", "Ganesh Chaturthi": "madhyahna", "Ram Navami": "madhyahna",
        "Pradosh": "pradosh"}


def year_calendar(year: int, lat=28.6139, lon=77.2090, tz=5.5, start: datetime | None = None, end: datetime | None = None) -> list:
    """festivals and vrat days of a year, or of [start, end) when given (the month name is found from the
    new moon before start)."""
    from daily import panchang
    import swisseph as swe
    from daily import limbs
    out, d = [], datetime(year, 1, 1)
    seen = set()

    def tithi_at(p, kala):
        r, st = p["_rise_jd"], p["_set_jd"]
        jd = {"udaya": r, "madhyahna": (r + st) / 2, "pradosh": st + 0.1, "nishita": st + (r + 1 - st) / 2}[kala]
        return limbs(jd)["tithi_no"]
    month, adhika, prev_t = None, False, None
    last_sun_at_nm = None

    def sun_sign(day):
        jd = swe.julday(day.year, day.month, day.day, 6 - tz)
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        return int(swe.calc_ut(jd, swe.SUN, swe.FLG_MOSEPH | swe.FLG_SIDEREAL)[0][0] // 30)
    # start from the new moon before 1 Jan
    k = (start - timedelta(days=35)) if start else datetime(year - 1, 12, 1)
    stop = end or datetime(year + 1, 1, 1)
    lo = start or datetime(year, 1, 1)
    while k < stop:
        t = panchang(k, lat, lon, tz)["tithi_no"]
        if prev_t is not None and t < prev_t:                     # a new month began (tithi wrapped past Amavasya)
            ss = sun_sign(k)
            adhika = last_sun_at_nm is not None and ss == last_sun_at_nm
            month = MONTH_BY_SUN[ss]
            last_sun_at_nm = ss
        nxt = panchang(k + timedelta(days=1), lat, lon, tz)["tithi_no"]
        present = [t]
        x = t
        while (x % 30) + 1 != nxt and len(present) < 3:
            x = (x % 30) + 1
            present.append(x)
        if k >= lo and month:
            pk = panchang(k, lat, lon, tz)
            for (mo, tt), f in FESTIVALS.items():
                if mo != month or adhika or (f, month) in seen:
                    continue
                kala = KALA.get(f, "udaya")
                at = tithi_at(pk, kala)
                if at == tt or (kala == "udaya" and tt in present[1:]):        # prevails at its time, or a kshaya tithi
                    out.append({"date": k.date().isoformat(), "festival": f, "month": month, "observed_at": kala})
                    seen.add((f, month))
            for tt in present:
                if tt in VRAT and (VRAT[tt], month, tt) not in seen:
                    kala = KALA.get(VRAT[tt], "udaya")
                    ok = kala == "udaya" or tithi_at(pk, kala) == tt or (
                        tt == t and tithi_at(panchang(k + timedelta(days=1), lat, lon, tz), kala) != tt)   # not at its time on either day: sunrise rule
                    if ok:
                        out.append({"date": k.date().isoformat(), "vrat": VRAT[tt], "month": month + (" (adhika)" if adhika else "")})
                        seen.add((VRAT[tt], month, tt))
        prev_t = t
        k += timedelta(days=1)
    return out
