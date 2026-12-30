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

# ------------------------------------------------ wider event coverage (rules/corpus books; refs in SOURCES)
# MC = Muhurta Chintamani (rules/corpus/muhurta_chintamani_b/_c.json), KP = Kalaprakasika (rules/corpus/kalaprakashika*.json).
ALIASES = {"shop_opening": "business_start"}          # a shop opening is a business start (KP 21 trade; same lists)
# KP 21.20-21 star groups (Kalaprakasika 21, star groups)
STAR_GROUP = {"sadharana": {"Vishakha", "Krittika"},
              "ugra": {"Bharani", "Magha", "Purva Phalguni", "Purva Ashadha", "Purva Bhadrapada"},
              "tikshna": {"Ardra", "Ashlesha", "Jyeshtha", "Mula"},
              "laghu": {"Ashwini", "Pushya", "Hasta"},
              "mridu": {"Mrigashira", "Chitra", "Anuradha", "Revati"},
              "sthira": {"Rohini", "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada"},
              "chara": {"Punarvasu", "Swati", "Shravana", "Dhanishta", "Shatabhisha"}}
_ALL_NAK = set().union(*STAR_GROUP.values())
MONTHS = ["Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada", "Ashvina", "Kartika",
          "Margashirsha", "Pausha", "Magha", "Phalguna"]
MONTHS_HI = ["चैत्र", "वैशाख", "ज्येष्ठ", "आषाढ़", "श्रावण", "भाद्रपद", "आश्विन", "कार्तिक", "मार्गशीर्ष", "पौष", "माघ", "फाल्गुन"]


def _both(*n):
    """Tithi numbers 1-14 in both pakshas, as tithi_no 1-30 (15 = Purnima, 30 = Amavasya are named explicitly)."""
    return {x for k in n for x in (k, k + 15)}


EVENT_NAK.update({
    # KP 21.14 (taking possession of land); the same list serves a house or flat purchase and its registry
    "property_purchase": {"Ashwini", "Rohini", "Mrigashira", "Punarvasu", "Pushya", "Uttara Phalguni", "Hasta", "Swati",
                          "Anuradha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Uttara Bhadrapada"},
    # MC 12.15 (house start); MC 12.18 bars Dhanishta to Revati, applied below as the Panchaka bar
    "bhoomi_pujan": {"Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada", "Rohini", "Mrigashira", "Chitra",
                     "Anuradha", "Revati", "Shatabhisha", "Swati", "Dhanishta", "Hasta", "Pushya"},
    # KP 3.4 (namakarana); MC 5.11 gives the same classes (mridu, dhruva, kshipra, chara)
    "naming": {"Ashwini", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Uttara Phalguni", "Hasta", "Swati",
               "Anuradha", "Shravana", "Dhanishta", "Shatabhisha", "Revati"},
    # KP 5.6 good + fairly good (tonsure); MC 5.29 agrees save Jyeshtha (not taken) and Anuradha (barred by both)
    "mundan": {"Ashwini", "Mrigashira", "Punarvasu", "Pushya", "Hasta", "Chitra", "Shravana", "Dhanishta", "Revati",
               "Rohini", "Uttara Phalguni", "Swati", "Uttara Ashadha", "Shatabhisha", "Uttara Bhadrapada"},
    # KP 3.18 (first rice); MC 5.17 mridu, kshipra, dhruva, chara classes
    "annaprashan": {"Ashwini", "Rohini", "Mrigashira", "Punarvasu", "Pushya", "Uttara Phalguni", "Hasta", "Chitra",
                    "Swati", "Anuradha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Uttara Bhadrapada",
                    "Revati"},
    # KP 14.4 marriage stars (the corpus books give no separate betrothal list; the marriage list is used)
    "engagement": {"Rohini", "Mrigashira", "Magha", "Uttara Phalguni", "Hasta", "Swati", "Anuradha", "Mula",
                   "Uttara Ashadha", "Uttara Bhadrapada", "Revati"},
    # KP 21.1 (storing wealth and gold: bringing gold into one's store)
    "gold_purchase": {"Mrigashira", "Ardra", "Pushya", "Uttara Phalguni", "Hasta", "Anuradha", "Uttara Ashadha",
                      "Shravana", "Dhanishta", "Shatabhisha", "Uttara Bhadrapada"},
    # KP 21.18: what changes hands for interest under sadharana, ugra or tikshna stars does not come back; all others allowed
    "loan_taking": _ALL_NAK - STAR_GROUP["sadharana"] - STAR_GROUP["ugra"] - STAR_GROUP["tikshna"],
    # MC 11.9 (stars for setting out against an opponent, Yatra chapter); a filing is the plaintiff's march
    "court_filing": {"Ashwini", "Punarvasu", "Anuradha", "Mrigashira", "Pushya", "Revati", "Hasta", "Shravana", "Dhanishta"},
})
EVENT_HI.update({"property_purchase": "संपत्ति / भूमि खरीद (रजिस्ट्री)", "bhoomi_pujan": "भूमि पूजन (नींव)",
                 "naming": "नामकरण", "mundan": "मुंडन", "annaprashan": "अन्नप्राशन", "engagement": "सगाई",
                 "gold_purchase": "सोना खरीद", "loan_taking": "ऋण लेना", "court_filing": "मुकदमा दायर करना",
                 "shop_opening": "दुकान उद्घाटन"})
AVOID_WEEKDAY.update({
    "property_purchase": {"Sunday", "Thursday", "Friday"},     # KP 21.15: Mon, Tue, Wed, Sat good for buying land
    "bhoomi_pujan": {"Sunday", "Tuesday"},                     # MC 12.18; KP 25.13 (Mon, Wed, Thu, Fri, Sat)
    "naming": {"Sunday", "Tuesday", "Saturday"},               # KP 3.7; MC 5.11 benefic weekday
    "mundan": {"Sunday", "Tuesday", "Saturday"},               # KP 5.9; MC 5.29
    "annaprashan": {"Sunday", "Tuesday", "Saturday"},          # MC 5.17; KP 3.19
    "engagement": {"Sunday", "Tuesday", "Saturday"},           # KP 14.10 (marriage weekdays)
    "gold_purchase": {"Sunday", "Tuesday", "Saturday"},        # KP 21.2 (Mon, Wed, Thu, Fri good)
    "loan_taking": {"Tuesday"},                                # MC 2.27 (nare grahyam rinam tu)
    "court_filing": {"Tuesday", "Friday"},                     # MC 11.16-17: Tue, Fri are kula days, which favour the defender
})
# Per-event day bars beyond the shared ones (Rikta, bad yoga, Bhadra, eclipse, Yamaghanta/Jwalamukhi, tara/chandra bala).
# tithi: tithi_no values barred; karana: karanas barred; plus flags read in find_muhurta.
EVENT_RULES = {
    "property_purchase": {"tithi": _both(4, 9, 14) | {30}, "karana": {"Vishti"}},                              # KP 21.14
    "bhoomi_pujan": {"tithi": {1} | _both(4, 8, 9, 12, 14) | {30}, "panchaka": True, "asta": True,
                     "bad_months": {"Chaitra", "Jyeshtha", "Ashadha", "Bhadrapada", "Ashvina", "Kartika", "Magha"}},
    "naming": {"tithi": _both(4, 6, 8, 9, 10, 14) | {15, 30}, "karana": {"Shakuni", "Vishti"}, "sankranti": True,
               "forenoon": True},
    "mundan": {"tithi": _both(1, 4, 6, 8, 9, 12, 14) | {15, 30}, "krishna_upto": 5, "uttarayana": True,
               "bad_months": {"Chaitra"}, "asta": True, "monday_shukla_only": True, "sankranti": True, "forenoon": True},
    "annaprashan": {"tithi": _both(1, 4, 6, 8, 9, 11, 12, 14) | {30}, "shukla_only": True, "forenoon": True},
    "engagement": {"tithi": {1} | _both(4, 9, 14) | {30}, "krishna_upto": 8, "janma_offsets": {0, 2, 4, 6, 18}},
    "gold_purchase": {"tithi": _both(4, 9, 14) | {15, 30},
                      "karana": {"Vishti", "Shakuni", "Chatushpada", "Naga", "Kimstughna"}},
    "loan_taking": {"tithi": _both(4, 9, 14) | {30}, "sankranti": True, "bar_yoga": {"Vriddhi", "Vyatipata"},
                    "hasta_sunday": True},
    "court_filing": {"tithi": {1} | _both(4, 6, 8, 9, 12, 14) | {15, 30}, "ghata_moon": True},
}
SOURCES = {
    "property_purchase": {"nakshatra": "Kalaprakasika 21 (land: taking possession)",
                          "tithi": "Kalaprakasika 21 (land): no rikta tithi, no Vishti",
                          "weekday": "Kalaprakasika 21 (buy land and cattle): Mon, Tue, Wed, Sat, the day's lord in lagna",
                          "lagna": "Kalaprakasika 21 (storing wealth): fixed lagna good, dual middling, 8th empty; "
                                   "Kalaprakasika 21 (buy land): the weekday lord in lagna"},
    "bhoomi_pujan": {"nakshatra": "Muhurta Chintamani 12.15",
                     "tithi": "Muhurta Chintamani 12.18 (not 1, 4, 9, 14, new moon); Kalaprakasika 25 (tithi and day): "
                              "odd tithis but Navami, and 2, 6, 10",
                     "weekday": "Muhurta Chintamani 12.18; Kalaprakasika 25 (tithi and day)",
                     "bars": "Muhurta Chintamani 12.18 (not Dhanishta to Revati: Panchaka); Muhurta Chintamani 12.16 "
                             "(tika, Shripati: month results); Muhurta Chintamani 12.6 (combust Jupiter or Venus)",
                     "lagna": "Kalaprakasika 25 (signs: fixed best, movable never; chart: any planet in 8th brings "
                              "disaster; facing: not the Sun's own sign); Muhurta Chintamani 12.18 (no movable lagna, "
                              "benefics not in 8 or 12)"},
    "naming": {"nakshatra": "Kalaprakasika 3 (namakarana); Muhurta Chintamani 5.11",
               "tithi": "Kalaprakasika 3 (namakarana): not 4, 6, 8, 9, 10, 14, full or new moon; no Shakuni or Vishti",
               "weekday": "Kalaprakasika 3 (namakarana): Mon, Wed, Thu, Fri",
               "bars": "Muhurta Chintamani 5.11 (no Sankranti, no Vyatipata etc.); Kalaprakasika 3: forenoon only",
               "lagna": "Kalaprakasika 3 (namakarana): fixed signs best, dual with a benefic, 8th empty"},
    "mundan": {"nakshatra": "Kalaprakasika 5 (nakshatras for tonsure); Muhurta Chintamani 5.29",
               "tithi": "Kalaprakasika 5 (tithis); Muhurta Chintamani 5.29 (adds the 12th)",
               "weekday": "Kalaprakasika 5 (weekdays): Mon (Shukla only), Wed, Thu, Fri",
               "bars": "Kalaprakasika 5 (fortnight: Krishna only to Panchami; Jupiter and Venus not combust); "
                       "Muhurta Chintamani 5.29 (Uttarayana, not Chaitra, no Sankranti)",
               "lagna": "Kalaprakasika 5 (signs; 7th and 8th house); Muhurta Chintamani 5.29 (8th empty save Venus)"},
    "annaprashan": {"nakshatra": "Kalaprakasika 3 (annaprashana); Muhurta Chintamani 5.17",
                    "tithi": "Muhurta Chintamani 5.17 (not 1, 4, 6, 8, 9, 11, 12, 14, 30); Kalaprakasika 3",
                    "weekday": "Muhurta Chintamani 5.17; Kalaprakasika 3 (Sun, Tue, Sat bad)",
                    "bars": "Muhurta Chintamani 5.17: Shukla paksha, forenoon",
                    "lagna": "Muhurta Chintamani 5.17-18 (not Pisces, Aries, Scorpio; 10th empty; Moon not in 1, 6, 8); "
                             "Kalaprakasika 3 (chart: no Mars in 8th)"},
    "engagement": {"nakshatra": "Kalaprakasika 14 (marriage stars), used for betrothal",
                   "tithi": "Kalaprakasika 14 (marriage tithis; nothing after dark-half Ashtami)",
                   "weekday": "Kalaprakasika 14 (marriage weekdays)",
                   "bars": "Kalaprakasika 14 (adverse yogas): not the birth star or the 3rd, 5th, 7th, 19th from it",
                   "lagna": "Kalaprakasika 14 (signs: Gemini, Virgo, Libra best; not Aries, Capricorn, Scorpio, Pisces; "
                            "7th empty; only Sun, Mars, Saturn may sit in the 8th)"},
    "gold_purchase": {"nakshatra": "Kalaprakasika 21 (treasure: storing wealth)",
                      "tithi": "Kalaprakasika 21 (treasure): not rikta, full or new moon",
                      "weekday": "Kalaprakasika 21 (treasure): Mon, Wed, Thu, Fri; no fixed karana or Vishti",
                      "lagna": "Kalaprakasika 21 (treasure: fixed good, dual middling, benefics in kendra or trikona, "
                               "8th empty; gold: Jupiter or Saturn in lagna)",
                      "note": "Kalaprakasika 24 gives a separate list for first WEARING a new ornament"},
    "loan_taking": {"nakshatra": "Kalaprakasika 21 (loan on pledge): not sadharana, ugra or tikshna stars "
                                 "(Kalaprakasika 21 star groups)",
                    "tithi": "no rikta tithi (shared rule)",
                    "weekday": "Muhurta Chintamani 2.27: never borrow on Tuesday",
                    "bars": "Muhurta Chintamani 2.27: not on Sankranti, in Vriddhi yoga, or when Hasta falls on a Sunday; "
                            "Kalaprakasika 32 (eclipse): no lending or "
                            "borrowing on an eclipse day with Vyatipata",
                    "lagna": "Kalaprakasika 32 (eclipse): not Rahu in lagna"},
    "court_filing": {"nakshatra": "Muhurta Chintamani 11.9 (stars for setting out against an opponent)",
                     "tithi": "Muhurta Chintamani 11.9 (not 6, 8, 12, Shukla Pratipada, full or new moon, rikta)",
                     "weekday": "Muhurta Chintamani 11.16-17 (Tue, Fri are kula days: they favour the defender)",
                     "bars": "Muhurta Chintamani 11.27 (ghata Moon by birth sign: avoid for disputes)",
                     "lagna": "Muhurta Chintamani 11.2-3 (lagna 3, 6, 10, 11 from birth sign; Gemini, Leo, Virgo, "
                              "Libra, Scorpio, Aquarius rising); Kalaprakasika 29 (sirodaya lagnas give full success; "
                              "no malefic-held kendras); Muhurta Chintamani 11.45 (not 8th from the birth sign)"},
}
# MC 11.27: ghata Moon, counted from the birth sign (Aries..Pisces natives)
GHATA_MOON = [1, 5, 9, 2, 6, 10, 3, 7, 4, 8, 11, 12]
# MC 11.16-17: akula (attacker's) stars and tithis, reported as a bonus for a filing
AKULA_NAK = {"Swati", "Bharani", "Ashlesha", "Dhanishta", "Revati", "Hasta", "Anuradha", "Punarvasu", "Rohini",
             "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada"}


def _amanta_month(jd: float) -> str:
    """Lunar month (amanta) named by the Sun's sidereal sign at the last new moon (Sun in Pisces = Chaitra).
    Adhika masa is not marked."""
    from daily import _sun_moon
    s, m, _L = _sun_moon(jd)
    t = jd - ((m - s) % 360) / 12.19                       # mean rate first, then signed refinement
    for _ in range(4):
        s, m, _L = _sun_moon(t)
        e = (m - s + 180) % 360 - 180
        t -= e / 12.19
        if abs(e) < 0.01:
            break
    return MONTHS[(int(_sun_moon(t)[0] // 30) + 1) % 12]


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
                 lat=28.6139, lon=77.2090, tz=5.5, limit=8, variant: str = "engine", lagna: bool = False) -> dict:
    """variant (rules/variants.py): 'krishna_to_dashami' allows Krishna paksha up to Dashami (Muhurta Chintamani 13, the
    fallback when the engine's Panchami rule leaves no date); 'mc_strict' also bars the Chaitra month and a movable
    lagna at sunrise for house entry (Muhurta Chintamani 13).
    event may be an alias (shop_opening -> business_start). lagna=True adds each date's best lagna windows
    (lagna_windows: the optional lagna shuddhi step)."""
    asked = event
    event = ALIASES.get(event, event)
    if event not in EVENT_NAK:
        raise ValueError(f"unknown muhurta event: {asked}")
    R = EVENT_RULES.get(event, {})
    natal = [_natal_moon(b) for b in people] if R.get("janma_offsets") or R.get("ghata_moon") else []
    out, rejected, near = [], {}, []
    MINOR = {"yoga", "chandrabala", "weekday"}
    d = start
    for _ in range(days):
        p = panchang(d, lat, lon, tz)
        why = []
        why += _event_bars(event, R, p, natal)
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
            if R.get("forenoon"):
                noon = p["sunrise"] + (p["sunset"] - p["sunrise"]) / 2
                wins = [c for c in wins if c["start"] < noon]
            if wins:
                if event == "court_filing" and p["nakshatra"] in AKULA_NAK and p["tithi_no"] % 2 == 1:
                    special = special + ["akula day (MC 11.17: the one who starts wins)"]
                row = {"date": p["date"], "vara": p["vara"], "tithi": f"{p['paksha']} {p['tithi']}",
                       "nakshatra": p["nakshatra"], "special_yogas": special,
                       "windows": [f"{w['start']:%H:%M}-{w['end']:%H:%M} {w['name']}" for w in wins]}
                if lagna:
                    row["lagna_windows"] = lagna_windows(d, asked, lat, lon, tz, people, top=2, _p=p)["windows"]
                out.append(row)
                if len(out) >= limit:
                    break
        d += timedelta(days=1)
    res = {"event": event, "event_hi": EVENT_HI[event], "dates": out,
           "second_best_dates": near,
           "days_rejected_by_reason": rejected,
           "note": "shortlist only - final muhurta lagna to be fixed by the consultant",
           "source": "Muhurta Chintamani tradition", "status": "traditional lists"}
    if asked != event:
        res.update({"event": asked, "event_hi": EVENT_HI[asked], "alias_of": event})
    if event in SOURCES:
        res.update({"source": "; ".join(f"{k}: {v}" for k, v in SOURCES[event].items()), "sources": SOURCES[event]})
    return res


def _natal_moon(b: BirthData) -> dict:
    nm = next(x for x in vedic_chart(b)["planets"] if x["name"] == "Moon")
    return {"nak_no": nm["nakshatra_no"], "sign": int(nm["longitude"] // 30)}


def _hasta_sunday(p: dict) -> bool:
    """MC 2.27 'kare 'rke 'hni': Hasta AND Sunday together (Pramitakshara: a Sunday joined with Hasta). One Hindi tika
    reads them as two separate bars; the older commentary is followed."""
    return p["nakshatra"] == "Hasta" and p["vara"] == "Sunday"


def lending_bars(p: dict) -> list:
    """Reasons not to GIVE money out on loan on this day (the lender's side; borrowing is loan_avoid_days)."""
    out = []
    if p["vara"] == "Wednesday":
        out.append({"why": "Wednesday", "tier": "A", "source": "Muhurta Chintamani 2.27 (na cha budhe deyam)"})
    if p["nakshatra"] in STAR_GROUP["sadharana"] | STAR_GROUP["ugra"] | STAR_GROUP["tikshna"]:
        note = "; Muhurta Chintamani 2.27 allows Vishakha" if p["nakshatra"] == "Vishakha" else ""
        out.append({"why": f"{p['nakshatra']} star", "tier": "A", "source": "Kalaprakasika 21.18" + note})
    return out


def _event_bars(event: str, R: dict, p: dict, natal: list) -> list:
    """Day bars of the wider events (EVENT_RULES; refs in SOURCES). Labels feed days_rejected_by_reason."""
    if not R:
        return []
    from daily import _sun_moon
    why = []
    tn = p["tithi_no"]
    if tn in R.get("tithi", ()):
        why.append("tithi")
    if p["karana"] in R.get("karana", ()):
        why.append("karana")
    if R.get("shukla_only") and p["paksha"] == "Krishna":
        why.append("paksha")
    if "krishna_upto" in R and p["paksha"] == "Krishna" and tn - 15 > R["krishna_upto"]:
        why.append("paksha")
    if R.get("monday_shukla_only") and p["vara"] == "Monday" and p["paksha"] == "Krishna":
        why.append("weekday")
    sun_sign = int(_sun_moon(p["_rise_jd"])[0] // 30)
    if R.get("uttarayana") and sun_sign not in (9, 10, 11, 0, 1, 2):
        why.append("dakshinayana")
    if R.get("bad_months") and _amanta_month(p["_rise_jd"]) in R["bad_months"]:
        why.append("month")
    if R.get("panchaka") and p["panchaka"]:
        why.append("panchaka")
    if R.get("asta"):
        c = combust_check(datetime.fromisoformat(p["date"]) + timedelta(hours=12))
        if c["jupiter_combust"] or c["venus_combust"]:
            why.append("guru/shukra asta")
    if R.get("sankranti") and _sankranti(p["_rise_jd"], p["_rise_jd"] + 1) is not None:
        why.append("sankranti")
    if p["yoga"] in R.get("bar_yoga", ()):
        why.append("yoga")
    if R.get("hasta_sunday") and _hasta_sunday(p):
        why.append("Hasta on Sunday")
    for nm in natal:
        if R.get("janma_offsets") and (p["nakshatra_no"] - nm["nak_no"]) % 27 in R["janma_offsets"]:
            why.append("janma star count")
        if R.get("ghata_moon") and (SIGNS.index(p["moon_sign"]) - nm["sign"]) % 12 + 1 == GHATA_MOON[nm["sign"]]:
            why.append("ghata moon")
    return why


# ------------------------------------------------ lagna shuddhi (optional finer step)
BENEFICS = ("Jupiter", "Venus", "Mercury")
MALEFICS = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")
FIXED, DUAL, MOVABLE = {1, 4, 7, 10}, {2, 5, 8, 11}, {0, 3, 6, 9}
SIRODAYA = {2, 4, 5, 6, 7, 10}
LASTING_LAGNA = LASTING_START | {"property_purchase", "bhoomi_pujan", "naming", "gold_purchase", "study_start"}
# good: preferred signs; avoid: barred; avoid_unless_benefic: barred unless a benefic sits in lagna;
# empty: houses that must hold no planet; ok8: planets allowed in the 8th; daytime: search sunrise-sunset (else 24 h)
LAGNA_RULES = {
    "marriage": {"good": {2, 5, 6}, "avoid": {0, 9, 7, 11}, "empty": {7}, "ok8": {"Sun", "Mars", "Saturn"},
                 "daytime": False},                                                          # KP 14 (signs, 7th, 8th)
    "engagement": {"good": {2, 5, 6}, "avoid": {0, 9, 7, 11}, "empty": {7}, "ok8": {"Sun", "Mars", "Saturn"}},
    "griha_pravesh": {"good": FIXED, "avoid": MOVABLE},                                     # KP 26.5; MC 13.1, 13.4
    "bhoomi_pujan": {"good": FIXED, "avoid": MOVABLE, "dual_needs_benefic": True, "no_benefic_12": True,
                     "not_sun_sign": True},                                                 # KP 25.14-16; MC 12.18
    "property_purchase": {"good": FIXED, "day_lord_bonus": True},                            # KP 21.2, 21.15
    "gold_purchase": {"good": FIXED, "bonus_in_lagna": {"Jupiter", "Saturn"}},              # KP 21.2, 21.5
    "naming": {"good": FIXED, "dual_needs_benefic": True, "forenoon": True},                # KP 3.7
    "mundan": {"good": {1, 2, 3, 5, 6, 9, 11}, "avoid": {10}, "avoid_unless_benefic": {0, 4, 7, 8},
               "ok8": {"Venus"}, "bad7": {"Sun", "Mars"}, "forenoon": True},               # KP 5.13, 5.16, 5.17
    "annaprashan": {"avoid": {11, 0, 7}, "empty": {10}, "moon_not": {1, 6, 8}, "forenoon": True},   # MC 5.17-18
    "travel": {"good": {1, 3, 4, 6, 8}, "avoid": {10, 11}},                                 # KP 29.7; MC 11.43-44
    "business_start": {"good": {1, 2, 4, 6, 7}},                                            # KP 21.23 (trade lagnas)
    "court_filing": {"good": SIRODAYA, "kendra_malefic_penalty": True, "victory_count": True},   # MC 11.2-3; KP 29.18, 29.59
    "loan_taking": {"no_rahu_lagna": True, "no_fixed_pref": True},                          # KP 32.5
}


def _sky(jd: float, lat: float, lon: float):
    import swisseph as swe
    from chart import _planet_longitudes
    L = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)                 # also sets Lahiri for the houses call
    _, ascmc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)
    return int((ascmc[0] % 360) // 30), {k: int(v[0] // 30) for k, v in L.items()}, L


def _lagna_segments(jd0: float, jd1: float, lat: float, lon: float) -> list:
    """(start_jd, end_jd, sign) for each rising sign between two moments (5-minute scan, bisection to ~2 s)."""
    segs, a, sa = [], jd0, _sky(jd0, lat, lon)[0]
    t = jd0
    while t < jd1:
        t2 = min(t + 5 / 1440, jd1)
        s2 = _sky(t2, lat, lon)[0]
        if s2 != sa:
            lo, hi = t, t2
            for _ in range(12):
                m = (lo + hi) / 2
                if _sky(m, lat, lon)[0] == sa:
                    lo = m
                else:
                    hi = m
            segs.append((a, hi, sa)); a, sa = hi, s2
        t = t2
    segs.append((a, jd1, sa))
    return segs


def _score_lagna(event: str, lg: int, pos: dict, L: dict, natal: list, wd_lord: str):
    """Lagna shuddhi score for one rising sign: (score or None if barred, reasons)."""
    R = LAGNA_RULES.get(event, {})
    house = {k: (v - lg) % 12 + 1 for k, v in pos.items()}
    in_h = lambda h: [k for k, v in house.items() if v == h]
    moon_waxing = (L["Moon"][0] - L["Sun"][0]) % 360 < 180
    ben = list(BENEFICS) + (["Moon"] if moon_waxing else [])
    score, why = 0.0, []
    if lg in R.get("avoid", ()):
        return None, [f"{SIGNS[lg]} lagna barred for this event"]
    if lg in R.get("avoid_unless_benefic", ()) and not any(b in in_h(1) for b in ben):
        return None, [f"{SIGNS[lg]} lagna needs a benefic in it"]
    if R.get("dual_needs_benefic") and lg in DUAL and not any(b in in_h(1) for b in ben):
        return None, ["dual lagna without a benefic in it"]
    if R.get("not_sun_sign") and lg == pos["Sun"]:
        return None, ["the Sun's own sign rising (downward-facing)"]
    ok8 = R.get("ok8", set())
    bad8 = [k for k in in_h(8) if k not in ok8]
    if bad8:                                                       # 8th empty: KP 3, 5, 21, 24, 25, 26; MC 5.25, 9.2
        return None, [f"8th house holds {', '.join(bad8)}"]
    for h in R.get("empty", ()):
        if in_h(h):
            return None, [f"house {h} must be empty, holds {', '.join(in_h(h))}"]
    if set(R.get("bad7", ())) & set(in_h(7)):
        return None, ["Sun or Mars in the 7th"]
    if R.get("moon_not") and house["Moon"] in R["moon_not"]:
        return None, [f"Moon in house {house['Moon']}"]
    if R.get("no_rahu_lagna") and house["Rahu"] == 1:
        return None, ["Rahu in lagna"]
    if R.get("no_benefic_12") and set(BENEFICS) & set(in_h(12)):
        return None, ["benefic in the 12th"]
    for nm in natal:                                               # 8th from the birth Moon sign: KP 26.6, KP 29.15, MC 11.45
        c = (lg - nm["sign"]) % 12 + 1
        if c == 8:
            return None, ["8th sign from the birth Moon sign"]
        if c in (3, 6, 10, 11):
            score += 1; why.append(f"{c}th from the birth Moon sign")
    if lg in R.get("good", ()):
        score += 2; why.append(f"{SIGNS[lg]} is a preferred lagna")
    elif not R.get("no_fixed_pref") and (event in LASTING_LAGNA or "good" not in R):
        if lg in FIXED:
            score += 2; why.append("fixed lagna (lasting start)")
        elif lg in DUAL:
            score += 1; why.append("dual lagna")
    for b in ben:
        if house[b] in (1, 4, 7, 10, 5, 9):
            score += 1; why.append(f"{b} in house {house[b]} (kendra/trikona)")
    if house["Jupiter"] in (1, 4, 7, 10):
        score += 1; why.append("Jupiter in a kendra (KP 34)")
    for m in MALEFICS:
        if house[m] in (3, 6, 11):
            score += 0.5; why.append(f"{m} in house {house[m]}")
        elif house[m] == 1:
            score -= 1.5; why.append(f"{m} in lagna")
        elif R.get("kendra_malefic_penalty") and house[m] in (4, 7, 10):
            score -= 1; why.append(f"{m} in kendra {house[m]}")
    if R.get("day_lord_bonus") and house.get(wd_lord) == 1:
        score += 1; why.append(f"weekday lord {wd_lord} in lagna (KP 21)")
    for b in R.get("bonus_in_lagna", ()):
        if house[b] == 1:
            score += 1; why.append(f"{b} in lagna (KP 21 gold)")
    return score, why


def lagna_windows(day: datetime, event: str = "business_start", lat=28.6139, lon=77.2090, tz=5.5,
                  people: list | None = None, top: int = 2, _p: dict | None = None) -> dict:
    """Lagna shuddhi for one date: the rising-sign windows (each about 2 hours) ranked for the event.
    Method: split the day (sunrise-sunset; forenoon only where the book says so; marriage the full day) into rising-sign
    spans; bar spans with a planet in the 8th (save the book's exceptions), event-barred signs, required-empty houses,
    or the 8th sign from a person's birth Moon; score fixed lagna for lasting starts (or the event's preferred signs),
    benefics in kendra/trikona, malefics in 3/6/11, malefic in lagna; cut out Rahu kaal and Yamaganda and keep the
    longest clean part (at least 20 minutes)."""
    from daily import _local
    ev = ALIASES.get(event, event)
    p = _p or panchang(day, lat, lon, tz)
    R = LAGNA_RULES.get(ev, {})
    rise, sset = p["_rise_jd"], p["_set_jd"]
    if R.get("forenoon"):
        end = (rise + sset) / 2
    elif R.get("daytime", True):
        end = sset
    else:
        end = rise + 1
    natal = [_natal_moon(b) for b in (people or [])]
    bad = [(p["rahu_kaal"]["start"], p["rahu_kaal"]["end"]), (p["yamaganda"]["start"], p["yamaganda"]["end"])]
    wins, barred = [], []
    for a, b, lg in _lagna_segments(rise, end, lat, lon):
        _, pos, L = _sky((a + b) / 2, lat, lon)
        sc, why = _score_lagna(ev, lg, pos, L, natal, p["vara_lord"])
        s, e = _local(a, tz), _local(b, tz)
        if b - a < 1 / 1440:
            continue
        if sc is None:
            barred.append({"lagna": SIGNS[lg], "start": f"{s:%H:%M}", "end": f"{e:%H:%M}", "why": why[0]})
            continue
        pieces = [(s, e)]
        for x0, x1 in bad:
            nxt = []
            for u, v in pieces:
                if x1 <= u or x0 >= v:
                    nxt.append((u, v))
                else:
                    if u < x0: nxt.append((u, x0))
                    if x1 < v: nxt.append((x1, v))
            pieces = nxt
        if not pieces:
            continue
        u, v = max(pieces, key=lambda q: q[1] - q[0])
        if (v - u).total_seconds() < 1200:
            continue
        wins.append({"start": f"{u:%H:%M}", "end": f"{v:%H:%M}", "lagna": SIGNS[lg], "score": round(sc, 1),
                     "trimmed": (u, v) != (s, e), "why": why})
    wins.sort(key=lambda w: -w["score"])
    return {"date": p["date"], "event": event, "windows": wins[:top], "barred": barred,
            "method": "lagna shuddhi: 8th empty, event lagna lists, benefics in kendra/trikona, malefics in 3/6/11, "
                      "fixed lagna for lasting starts; Rahu kaal and Yamaganda cut out",
            "source": SOURCES.get(ev, {}).get("lagna", "general lagna shuddhi (KP 21, 25, 26; MC 5, 12, 13)")}


def loan_avoid_days(start: datetime, days=30, lat=28.6139, lon=77.2090, tz=5.5) -> dict:
    """Days NOT to take a loan, with reasons: Tuesday, Sankranti, Vriddhi yoga, Hasta on a Sunday (MC 2.27),
    sadharana/ugra/tikshna stars (KP 21.18), eclipse days and Vyatipata (KP 32.5), rikta tithis.
    The days barred for borrowing are the days favoured for repaying (see debt_repay_days)."""
    ecl = _eclipse_dates(start, days, tz)
    bad_nak = STAR_GROUP["sadharana"] | STAR_GROUP["ugra"] | STAR_GROUP["tikshna"]
    out, d = [], start
    for _ in range(days):
        p = panchang(d, lat, lon, tz)
        why = [r for r, ok in (("Tuesday", p["vara"] == "Tuesday"),
                               ("Sankranti", _sankranti(p["_rise_jd"], p["_rise_jd"] + 1) is not None),
                               ("Vriddhi yoga", p["yoga"] == "Vriddhi"),
                               ("Hasta on Sunday", _hasta_sunday(p)),
                               ("Vyatipata yoga", p["yoga"] == "Vyatipata"),
                               (f"{p['nakshatra']} star (lent money does not return)", p["nakshatra"] in bad_nak),
                               ("eclipse", p["date"] in ecl),
                               ("rikta tithi", p["tithi"] in RIKTA)) if ok]
        if why:
            out.append({"date": p["date"], "vara": p["vara"], "why": why})
        d += timedelta(days=1)
    return {"event": "loan_taking", "avoid_days": out, "source": SOURCES["loan_taking"]}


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
    """Good days to repay a loan. Muhurta Chintamani 2.27 bars borrowing on a Tuesday, at Sankranti and in Vriddhi yoga;
    its commentary (Jyotih-prakasha) says to clear debts on Tuesday. That Sankranti and Vriddhi are also good for
    repaying is the popular extension (Drik Panchang's loan pages). Rejected: Rikta tithis (incl. Amavasya), bad yogas, Bhadra, eclipse days, poor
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
    return {"event": "debt_repay", "dates": out, "avoid_borrowing": "Tuesday, Sankranti, Vriddhi yoga, Hasta on a Sunday",
            "source": "Tuesday: Muhurta Chintamani 2.27 commentary (Jyotih-prakasha); Sankranti and Vriddhi: popular muhurta rule "
                      "(Drik Panchang loan pages)", "status": "text for Tuesday, popular tradition for the rest"}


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
