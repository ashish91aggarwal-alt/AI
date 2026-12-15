"""
BIRTH SHANTI: inauspicious-birth conditions, each with its own remedy lines from the texts.

Sources (all in rules/corpus, read as data):
  BPHS 85-90 (bphs_85_90.json): list of troubled births, Amavasya, Krishna Chaturdashi, Bhadra/Avama/
      Vyatipata/Yamaghanta set (ch.88), same nakshatra as father or sibling (ch.89), Sankranti (ch.90).
  BPHS 91-97 (bphs_91_97.json): eclipse birth (91), gandanta (92), abhukta Mula (93), Jyeshtha gandanta (94).
  Hora Ratnam ch.2 (hora_ratnam.json): abhukta Mula versions, gandanta, gandmool star shanti (Mula, Ashlesha,
      Jyeshtha), Vyatipata/Vaidhriti/Sankranti shanti, Amavasya parts, cancellations, timing.

Safety (owner's never-advise list): no fear or curse wording, no harm to relatives stated, no advice to keep
the father away or give the child up, no gems, no animal gifts as advice, no costly homa as advice. Costly rites
are listed only as "Astrologer may suggest; costly: ..." with cost "costly"; the free or cheap part the text
itself allows is given first. Our own substitutes (feeding the needy in place of feeding Brahmins or giving a
cow) are marked "(our substitute)" in the ref.

engine/classical.py inauspicious_birth() is left as is; this module is the detailed version.

    birth_shanti(b, relatives=None) -> [{condition, condition_hi, why, remedies:[{text, ref, cost}],
                                         sensitive, avoid, timing, relief, tier, refs}]
relatives (optional): {"father": <nakshatra name or BirthData>, "mother": ..., "sibling": ... or [..]}.
When not given, the same-nakshatra check is skipped.
"""
from __future__ import annotations

import os
import sys

import swisseph as swe

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))

from chart import BirthData, NAKSHATRAS, NAK_SPAN, SIGNS, _planet_longitudes  # noqa: E402
from daily import YOGAS, _sun_rs  # noqa: E402
from notes_layer import YAMAGHANTA  # noqa: E402

GHATI = 24.0  # minutes
NAK_DEITY = {
    "Ashwini": "Ashwini Kumaras", "Bharani": "Yama", "Krittika": "Agni", "Rohini": "Brahma", "Mrigashira": "Soma",
    "Ardra": "Rudra", "Punarvasu": "Aditi", "Pushya": "Brihaspati", "Ashlesha": "the Nagas (serpent deities)",
    "Magha": "the Pitris (ancestors)", "Purva Phalguni": "Bhaga", "Uttara Phalguni": "Aryaman", "Hasta": "Savitar",
    "Chitra": "Vishvakarma", "Swati": "Vayu", "Vishakha": "Indra-Agni", "Anuradha": "Mitra", "Jyeshtha": "Indra",
    "Mula": "Nirriti", "Purva Ashadha": "Apah (the Waters)", "Uttara Ashadha": "the Vishvedevas", "Shravana": "Vishnu",
    "Dhanishta": "the Vasus", "Shatabhisha": "Varuna", "Purva Bhadrapada": "Aja Ekapada",
    "Uttara Bhadrapada": "Ahirbudhnya", "Revati": "Pushan"}   # Taittiriya Brahmana list (as in rules/remedy_universe.py)
GANDMOOL = ["Ashwini", "Ashlesha", "Magha", "Jyeshtha", "Mula", "Revati"]
SANKRANTI_NAME = ["Ghora", "Dhvankshi", "Mahodari", "Manda", "Mandakini", "Mishra", "Rakshasi"]  # BPHS 90.1, Sunday first
HARSH_YOGAS_HR = {"Vyaghata", "Shula", "Ganda", "Parigha"}  # Hora Ratnam 2.210-212 (Vyatipata, Vaidhriti handled alone)
WEEKDAY = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

COSTLY = "Astrologer may suggest; costly: "
TIMING_STAR_DAY = ("After the first 12 days, on the child's birth-star day, or on any good day an astrologer picks "
                   "(not a Rikta tithi, not Vishti karana). Can also be done later in life on the birth-star day.")
TIMING_REFS = "BPHS 93.3-4; BPHS 89.2-3; Hora Ratnam 2.47"


def R(text, ref, cost):
    return {"text": text, "ref": ref, "cost": cost}


# ------------------------------------------------ shared remedy lines
SHIVA_LAMP = R("Pour water on a Shivling in a Shiva temple, light a ghee lamp there and walk around a peepal tree.",
               "BPHS 88.4", "cheap")
FAMILY_DEITY = R("On a good day (an astrologer can pick it) worship the family deity (kuldevta) and say a prayer to the nine planets.",
                 "BPHS 88.3", "free")
MRITYUNJAYA = R("Chant the Mahamrityunjaya (Tryambaka) mantra 108 or 28 times, as capacity allows; a parent may chant for a small child.",
                "BPHS 90.13-14", "free")
FEED = "Feed a few needy people, as per means"


def FEED_R(ref):
    return R(FEED + ".", f"{ref} (our substitute for feeding Brahmins / gifting a cow)", "cheap")


# ------------------------------------------------ time helpers
def _sid_asc(jd, lat, lon):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    _, ascmc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)
    return ascmc[0] % 360


def _sun_moon(jd):
    L = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)
    return L["Sun"][0], L["Moon"][0]


def _tithi_i(jd):
    s, m = _sun_moon(jd)
    return int(((m - s) % 360) // 12)


def _nak_i(jd):
    return int(_sun_moon(jd)[1] // NAK_SPAN)


def _sun_sign(jd):
    return int(_sun_moon(jd)[0] // 30)


def _edge(jd, fn, forward=True, step=1 / 96, span=2.2):
    """Time (jd) when fn's value changes, searching forward or backward from jd."""
    v0 = fn(jd)
    sgn = 1 if forward else -1
    a, b = jd, jd + sgn * step
    while fn(b) == v0:
        if abs(b - jd) > span:
            return None
        a, b = b, b + sgn * step
    for _ in range(30):
        mid = (a + b) / 2
        if fn(mid) == v0:
            a = mid
        else:
            b = mid
    return (a + b) / 2


def _sunrises(jd, lat, lon):
    """Sunrise before birth, sunset after that sunrise, next sunrise. None at polar latitudes."""
    try:
        r = _sun_rs(jd - 1.5, lat, lon, swe.CALC_RISE)
        while True:
            r2 = _sun_rs(r + 0.01, lat, lon, swe.CALC_RISE)
            if r2 > jd:
                break
            r = r2
        sset = _sun_rs(r + 0.01, lat, lon, swe.CALC_SET)
        return r, sset, r2
    except Exception:
        return None


def _moon_nak_of(x):
    if isinstance(x, BirthData):
        return NAKSHATRAS[int(_planet_longitudes(x.jd_ut(), swe.SIDM_LAHIRI, False)["Moon"][0] // NAK_SPAN)]
    s = str(x).strip().lower().replace(" ", "")
    for n in NAKSHATRAS:
        if n.lower().replace(" ", "") == s:
            return n
    raise ValueError(f"unknown nakshatra: {x}")


def _item(condition, hi, why, remedies, sensitive, tier="A", avoid=None, timing=None, relief=None):
    refs = sorted({x.split(" (")[0].strip() for r in remedies for x in r["ref"].split(";")})
    return {"condition": condition, "condition_hi": hi, "why": why, "remedies": remedies, "sensitive": sensitive,
            "avoid": avoid or "Describe gently, as a tradition calling for prayer; never as a curse or a danger.",
            "timing": timing, "relief": relief, "tier": tier, "refs": refs}


# ------------------------------------------------ main
def birth_shanti(b: BirthData, relatives: dict | None = None) -> list:
    jd = b.jd_ut()
    sun, moon = _sun_moon(jd)
    el = (moon - sun) % 360
    t = int(el // 12)                     # 0..29
    nk = int(moon // NAK_SPAN)
    nak = NAKSHATRAS[nk]
    pada = int((moon % NAK_SPAN) // (NAK_SPAN / 4)) + 1
    yoga = YOGAS[int(((sun + moon) % 360) // NAK_SPAN)]
    k = int(el // 6)
    vishti = 1 <= k <= 56 and (k - 1) % 7 == 6
    sr = _sunrises(jd, b.lat, b.lon)
    if sr:
        rise, sset, nrise = sr
        wd = int(rise + b.tz_hours / 24 + 1.5) % 7
        day_birth = jd < sset
    else:
        wd = int(jd + b.tz_hours / 24 + 1.5) % 7
        day_birth = None
    t_start = _edge(jd, _tithi_i, forward=False)
    t_end = _edge(jd, _tithi_i, forward=True)
    n_start = _edge(jd, _nak_i, forward=False)
    n_end = _edge(jd, _nak_i, forward=True)
    mins = lambda a, z: abs(z - a) * 1440 if a is not None and z is not None else 1e9  # noqa: E731
    out = []

    # ---- Amavasya (BPHS 86; Hora Ratnam 2.228b-248)
    if t == 29:
        part = ""
        if t_start and t_end:
            p8 = int((jd - t_start) / (t_end - t_start) * 8) + 1
            part = {1: "Sinivali"}.get(p8, "Darsa" if p8 <= 6 else "Kuhu")
            part = f" It falls in part {p8} of 8 of the tithi ({part}; Hora Ratnam 2.228b)."
        rem = [R("Chant the Moon mantra 'Apyayasva' and a Savitri (Sun) mantra at home, 108 or 28 times.",
                 "BPHS 86.6 (free part)", "free"),
               R("Say a prayer to Shiva and chant the Tryambaka (Mahamrityunjaya) mantra.", "Hora Ratnam 2.235-241 (free part)", "free"),
               FEED_R("BPHS 86.9"),
               R(COSTLY + "full Darsha shanti with a kalasha, Sun and Moon images (the text allows silver or copper "
                 "instead of gold), homa and abhisheka of parents and child.", "BPHS 86.2-8; Hora Ratnam 2.243-248", "costly")]
        out.append(_item("Amavasya birth", "अमावस्या जन्म",
                         "Born on Amavasya (new-moon tithi); BPHS 85.2 lists it among births for which a shanti is advised." + part,
                         rem, True, avoid="Never say the child brings money strain to the parents (BPHS 86.1 wording is not used).",
                         timing=TIMING_STAR_DAY))

    # ---- Krishna Chaturdashi (BPHS 87; Hora Ratnam 2.249-260)
    if t == 28 and t_start and t_end:
        part = int((jd - t_start) / (t_end - t_start) * 6) + 1
        if part >= 2:
            rem = [R("Chant the Mahamrityunjaya (Tryambaka) mantra at home, 108 or 28 times.", "BPHS 87.12 (free part)", "free"),
                   R("Read or listen to the Purusha Sukta and the Rudra hymn.", "BPHS 87.9 (free part)", "free"),
                   R("Simple jal abhishek of Shiva at home or in a temple.", "BPHS 87.9 (cheap stand-in)", "cheap"),
                   FEED_R("BPHS 87.13"),
                   R(COSTLY + "Shiva image (the text allows a quarter weight), kalasha worship with Varuna hymns, homa of "
                     "108 or 28 oblations and abhisheka of parents and child.", "BPHS 87.4-11; Hora Ratnam 2.252-260", "costly")]
            out.append(_item("Krishna Chaturdashi birth", "कृष्ण चतुर्दशी जन्म",
                             f"Born in part {part} of 6 of Krishna Chaturdashi; BPHS 87.3 prescribes a careful shanti for parts 2-6 "
                             "(part 1 needs none).", rem, True,
                             avoid="Never name which relative a part is said to affect (BPHS 87.1-3 wording is not used).",
                             timing=TIMING_STAR_DAY))

    # ---- Tithi gandanta (BPHS 92.2; Hora Ratnam 2.15-19b)
    tg = None
    if (t + 1) % 5 == 0 and mins(jd, t_end) <= 2 * GHATI:
        tg = f"in the last {mins(jd, t_end):.0f} min of a Purna tithi (5th/10th/15th)"
    elif t % 5 == 0 and mins(t_start, jd) <= 2 * GHATI:
        tg = f"in the first {mins(t_start, jd):.0f} min of a Nanda tithi (1st/6th/11th)"
    if tg:
        out.append(_item("Tithi gandanta", "तिथि गंडांत",
                         f"Born {tg}: BPHS 92.2 marks the last and first 2 ghatikas (48 min) of these tithis "
                         "(Hora Ratnam 2.15-19 gives a narrower 1 ghatika).", _gandanta_rem("tithi"), True,
                         timing=TIMING_STAR_DAY,
                         relief="A fully strong Moon is said to remove tithi gandanta (Hora Ratnam 2.23); an astrologer can check."))

    # ---- Nakshatra gandanta (BPHS 92.3; Hora Ratnam 2.15-19a, 2.184-186)
    ng = None
    if nk in (8, 17, 26) and mins(jd, n_end) <= 2 * GHATI:
        ng = f"in the last {mins(jd, n_end):.0f} min of {nak} (BPHS 92.3: last 2 ghatikas)"
    elif nk in (9, 18, 0) and mins(n_start, jd) <= 2 * GHATI:
        ng = f"in the first {mins(n_start, jd):.0f} min of {nak} (BPHS 92.3: first 2 ghatikas)"
    elif (nk in (8, 17, 26) and pada == 4) or (nk in (9, 18, 0) and pada == 1):
        ng = f"in {nak} pada {pada} (the wider quarter reading of Hora Ratnam 2.184-186, not the strict 2-ghatika one)"
    if ng:
        junction = {8: "Ashlesha-Magha", 9: "Ashlesha-Magha", 17: "Jyeshtha-Mula", 18: "Jyeshtha-Mula",
                    26: "Revati-Ashwini", 0: "Revati-Ashwini"}[nk]
        rem = _gandanta_rem("nakshatra")
        if junction == "Jyeshtha-Mula":
            rem = rem[:-1] + [R("Recite the Indra Sukta and say a prayer to Indra.", "BPHS 94.6 (free part)", "free"),
                              R(COSTLY + "Jyeshtha gandanta shanti with an Indra image, homa and abhisheka; the text's own "
                                "cheaper option is the gift of a cow.", "BPHS 94.1-9; Hora Ratnam 2.199-209", "costly")] + rem[-1:]
        out.append(_item(f"Nakshatra gandanta ({junction})", "नक्षत्र गंडांत", f"Moon {ng}.", rem, True,
                         timing=TIMING_STAR_DAY,
                         relief="A fully strong Moon is said to remove nakshatra gandanta (Hora Ratnam 2.23); also see Hora Ratnam 2.21."))

    # ---- Lagna gandanta (BPHS 92.4; Hora Ratnam 2.15-19c)
    lg = _lagna_gandanta(jd, b.lat, b.lon)
    if lg:
        out.append(_item("Lagna gandanta", "लग्न गंडांत",
                         f"Lagna {lg}: BPHS 92.4 marks the last and first half ghatika (about 12 min) at the "
                         "water-fire sign joins.", _gandanta_rem("lagna"), True, timing=TIMING_STAR_DAY,
                         relief="A strong Jupiter is said to remove lagna gandanta (Hora Ratnam 2.23); an astrologer can check."))

    # ---- Abhukta Mula (BPHS 92.5, 93; Hora Ratnam 2.1-5, 2.48-49)
    am = None
    if nk == 17 and mins(jd, n_end) <= 6 * GHATI:
        am = f"last {mins(jd, n_end):.0f} min of Jyeshtha"
    elif nk == 18 and mins(n_start, jd) <= 8 * GHATI:
        am = f"first {mins(n_start, jd):.0f} min of Mula"
    if am:
        rem = [R("Say a prayer to Indra (Jyeshtha's deity) and to Varuna, and to Nirriti, the deity of Mula.",
                 "BPHS 93.14-15 (free part)", "free"),
               R("Chant the Mahamrityunjaya (Tryambaka) mantra and pray to all deities for the child's well-being.",
                 "BPHS 93.15-16 (free part)", "free"),
               R("Feed ten people, the smallest count the text gives.", "Hora Ratnam 2.152-156 (smallest count)", "cheap"),
               R(COSTLY + "full Mula shanti: kalasha with herbs, Nirriti image, worship of Indra and Varuna, homa of 1008 or "
                 "108 oblations, family bath with the kalasha water.", "BPHS 93.5-18; Hora Ratnam 2.50-156", "costly")]
        out.append(_item("Abhukta Mula", "अभुक्त मूल",
                         f"Moon in the {am}: BPHS 92.5 takes the last 6 ghatikas of Jyeshtha and first 8 of Mula; other "
                         "authorities use other spans (Hora Ratnam 2.1-5).", rem, True,
                         avoid="Never advise giving up the child or keeping the father from seeing the child "
                               "(BPHS 93.2 and Hora Ratnam 2.6-8 are not used).",
                         timing="Mula shanti after the 12th day, on the birth-star day, or a good day (BPHS 93.3-4; Hora Ratnam 2.48-49)."))

    # ---- Gandmool stars (Hora Ratnam 2.157-176, 2.184-193; BPHS 89.3-4 for deity prayer)
    if nak in GANDMOOL:
        out.append(_gandmool(nak, pada, day_birth))
    # minor ganda stars named only in Hora Ratnam 2.187-188
    minor = (nak in ("Uttara Phalguni", "Chitra", "Purva Ashadha")
             or (nak, pada) in {("Chitra", 2), ("Pushya", 2), ("Purva Ashadha", 3), ("Purva Phalguni", 3)})
    if minor:
        rem = [R(f"Say a prayer to {NAK_DEITY[nak]}, the deity of {nak}, on the birth-star day.",
                 "Hora Ratnam 2.187 (free part)", "free"),
               FEED_R("Hora Ratnam 2.189-192"),
               R(COSTLY + "installing and worshipping an image of the star's deity.", "Hora Ratnam 2.187", "costly")]
        out.append(_item(f"Minor ganda star ({nak} pada {pada})", "लघु गंड नक्षत्र",
                         "Named only in Hora Ratnam 2.187-188, not in BPHS; a light check.", rem, True, tier="B",
                         timing=TIMING_STAR_DAY))

    # ---- Bhadra (Vishti), Avama tithi, Yamaghanta, harsh yogas (BPHS 85.2-3, 88)
    ch88 = []
    if vishti:
        ch88.append(("Bhadra (Vishti karana) birth", "भद्रा जन्म", "Born in Vishti (Bhadra) karana (BPHS 85.2, 88.1-2)."))
    if sr and t_start and t_end and t_start > rise and t_end < nrise:
        ch88.append(("Avama (kshaya) tithi birth", "क्षय तिथि जन्म",
                     "The birth tithi touches no sunrise (a dropped tithi; BPHS 88.1)."))
    if YAMAGHANTA[wd] == nak:
        ch88.append(("Yamaghanta birth", "यमघंट जन्म",
                     f"{WEEKDAY[wd]} (sunrise to sunrise) with Moon in {nak} makes Yamaghanta (BPHS 85.3, 88.1)."))
    if yoga in HARSH_YOGAS_HR:
        ch88.append((f"Harsh yoga birth ({yoga})", "अशुभ योग जन्म",
                     f"Nitya yoga at birth is {yoga}, one of the harsh yogas (BPHS 85.3; Hora Ratnam 2.210-212)."))
    for name, hi, why in ch88:
        rem = [FAMILY_DEITY, SHIVA_LAMP,
               R("Chant a Vishnu mantra (e.g. Om Namo Bhagavate Vasudevaya) 108 times.", "BPHS 88.5 (free part)", "free"),
               FEED_R("BPHS 88.5"),
               R(COSTLY + "homa with a Vishnu mantra 1008 times.", "BPHS 88.5", "costly")]
        out.append(_item(name, hi, why, rem, False, timing="On a good day and lagna fixed by an astrologer (BPHS 88.3)."))

    # ---- Vyatipata / Vaidhriti (BPHS 85.3, 88.1; Hora Ratnam 2.216-228)
    if yoga in ("Vyatipata", "Vaidhriti"):
        rem = [MRITYUNJAYA,
               R("Chant the Sun mantra 'Ut surya' and the Moon mantra 'Apyayasva' at home.", "Hora Ratnam 2.217-228 (free part)", "free"),
               SHIVA_LAMP, FEED_R("Hora Ratnam 2.217-228"),
               R(COSTLY + "Navagraha shanti with kalasha, Sun and Moon images and homa (1008, 108 or 28).",
                 "Hora Ratnam 2.217-228; BPHS 88.5", "costly")]
        out.append(_item(f"{yoga} yoga birth", "व्यतीपात जन्म" if yoga == "Vyatipata" else "वैधृति जन्म",
                         f"Nitya yoga at birth is {yoga} (BPHS 85.3, 88.1; Hora Ratnam 2.216).", rem, True,
                         avoid="Never say the birth brings poverty to the family (Hora Ratnam 2.216 wording is not used).",
                         timing=TIMING_STAR_DAY))

    # ---- Sankranti (BPHS 90; Hora Ratnam 2.216 window of 16 ghatikas)
    s_prev = _edge(jd, _sun_sign, forward=False, step=1 / 24, span=1)
    s_next = _edge(jd, _sun_sign, forward=True, step=1 / 24, span=1)
    gap = min(mins(s_prev, jd), mins(jd, s_next))
    if gap <= 16 * GHATI:
        new_sign = SIGNS[_sun_sign(jd)] if mins(s_prev, jd) <= mins(jd, s_next) else SIGNS[(_sun_sign(jd) + 1) % 12]
        rem = [MRITYUNJAYA,
               R("Chant the Sun mantra 'Ut surya' and the Moon mantra 'Apyayasva'.", "BPHS 90.9-12 (free part)", "free"),
               FEED_R("BPHS 90.18"),
               R(COSTLY + "Navagraha rite with three kalashas, Sun and Moon images and homa.", "BPHS 90.3-17; Hora Ratnam 2.217-228", "costly")]
        out.append(_item("Sankranti birth", "संक्रांति जन्म",
                         f"Born {gap / 60:.1f} h from the Sun's entry into {new_sign} (within 16 ghatikas, Hora Ratnam 2.216); "
                         f"a {WEEKDAY[wd]} sankranti is named {SANKRANTI_NAME[wd]} (BPHS 90.1).", rem, True,
                         avoid="Never say the birth brings poverty (BPHS 90.2 wording is not used).", timing=TIMING_STAR_DAY))

    # ---- Eclipse (BPHS 91)
    ecl = _eclipse(jd, b.lat, b.lon)
    if ecl:
        deity = NAK_DEITY[nak]
        if ecl == "solar":
            lum = [R("Worship Surya with the mantra beginning 'Aa krishnena rajasa'.", "BPHS 91.10-11", "free"),
                   R("Offer red flowers and red sandal to Surya at home.", "BPHS 91.8-10 (cheap part)", "cheap")]
        else:
            lum = [R("Worship Chandra with the mantra beginning 'Imam deva'.", "BPHS 91.10-11", "free"),
                   R("Offer white flowers and white sandal to Chandra at home.", "BPHS 91.8-10 (cheap part)", "cheap")]
        rem = lum + [R("Worship Rahu with durva grass and the mantra beginning 'Kaya nash chitra'.", "BPHS 91.10-11", "free"),
                     R(f"Offer white flowers to {deity}, deity of {nak}, the star of the eclipse.", "BPHS 91.8-10 (cheap part)", "cheap"),
                     R(FEED + ".", "BPHS 91.13-14 (cheap form)", "cheap"),
                     R(COSTLY + "images of the star deity, the luminary and Rahu, homa with arka/palasha/durva/peepal, "
                       "and sprinkling of the family with kalasha water.", "BPHS 91.3-7; BPHS 91.11-12", "costly")]
        out.append(_item(f"Birth during {ecl} eclipse", "ग्रहण जन्म",
                         f"A {ecl} eclipse visible from the birth place was on at birth (BPHS 85.2, 91).", rem, True,
                         avoid="Never mention illness or danger to life (BPHS 91.1-2 wording is not used).", timing=TIMING_STAR_DAY))

    # ---- Same nakshatra as father / mother / sibling (BPHS 85.2, 89; Hora Ratnam 2.261-270)
    if relatives:
        same = []
        for rel, v in relatives.items():
            for x in (v if isinstance(v, (list, tuple)) else [v]):
                if x is not None and _moon_nak_of(x) == nak:
                    same.append(rel)
        if same:
            rem = [R(f"On a good day, say a prayer to {NAK_DEITY[nak]}, deity of {nak}, with that star's mantra; "
                     f"both people born in {nak} can join.", "BPHS 89.3-4 (free part)", "free"),
                   FEED_R("BPHS 89.7"),
                   R(COSTLY + "nakshatra image on a kalasha, homa of 108 oblations with the star's mantra, abhisheka of both.",
                     "BPHS 89.3-7; Hora Ratnam 2.264-270", "costly")]
            out.append(_item("Born in a parent's or sibling's nakshatra", "परिवार के जन्म नक्षत्र में जन्म",
                             f"Moon in {nak}, the same birth star as the {', '.join(sorted(set(same)))} (BPHS 85.2, 89).",
                             rem, True, avoid="Never say either person is at risk (BPHS 89.1 and Hora Ratnam 2.261-263 are not used).",
                             timing="Good day and star, not a Rikta tithi or Vishti karana (BPHS 89.2-3)."))
    return out


def _gandanta_rem(kind):
    gift = {"tithi": "a bullock", "nakshatra": "a cow with calf", "lagna": "gold"}[kind]
    deity = {"tithi": "the deity of the birth tithi", "nakshatra": "the deity of the birth star",
             "lagna": "the lord of the lagna sign"}[kind]
    return [R(f"Say a prayer to {deity} on the birth-star day.", "BPHS 92.9-11 (free part)", "free"),
            R("Chant the Soma (Moon) mantra and offer white flowers to the Moon or to Shiva.", "Hora Ratnam 2.177-183 (free part)", "free"),
            MRITYUNJAYA,
            FEED_R("BPHS 92.7-8; BPHS 94.8-9"),
            R(COSTLY + f"gift of {gift}, or an image of {deity} on a kalasha with homa and abhisheka.",
              "BPHS 92.7-11", "costly")]


def _gandmool(nak, pada, day_birth):
    deity = NAK_DEITY[nak]
    rem = [R(f"On the birth-star day ({nak}), say a prayer to {deity}, the star's deity.", "BPHS 89.3-4 (free part)", "free")]
    if nak == "Ashlesha":
        rem.append(R("Say the 'Namostu Sarpebhyo' prayer and offer water (arghya) to the serpent lord.",
                     "Hora Ratnam 2.166-176 (free part)", "free"))
    elif nak == "Mula":
        rem.append(R("Pray to Indra and Varuna along with Nirriti; light a ghee lamp.", "Hora Ratnam 2.109-116 (free part)", "free"))
    elif nak == "Jyeshtha":
        rem.append(R("Recite the Indra Sukta and say a prayer to Indra.", "BPHS 94.6 (free part)", "free"))
    rem += [MRITYUNJAYA, R("Feed ten people, the smallest count the text gives.", "Hora Ratnam 2.152-156 (smallest count)", "cheap"),
            R(COSTLY + "full gandmool (nakshatra) shanti with kalashas, the star deity's image and homa; the text's own cheaper "
              "option is a gift of cows to priests.", "Hora Ratnam 2.157-176; Hora Ratnam 2.193", "costly")]
    relief = None
    if nak == "Mula" and day_birth is not None and ((pada == 1 and not day_birth) or (pada == 2 and day_birth)):
        relief = f"Mula pada {pada} {'night' if not day_birth else 'day'} birth: Hora Ratnam 2.22 lifts the quarter blemish."
    elif nak in ("Mula", "Ashlesha", "Revati"):
        relief = "Hora Ratnam 2.21 lists a chart check (lagna lord, Moon) under which this gandmool is inactive; an astrologer can check."
    return _item(f"Gandmool star ({nak} pada {pada})", "गंडमूल नक्षत्र",
                 f"Moon in {nak}, one of the six gandmool stars at the water-fire sign joins (Hora Ratnam 2.9-14, 2.184-186). "
                 "Families usually do the shanti on the birth-star day (often the 27th day).", rem, True,
                 avoid="Never say which relative a quarter is said to affect, and never advise keeping the father away "
                       "(Hora Ratnam 2.9-14, 2.189-192 wording is not used).",
                 timing="12th day, the birth-star day, or a good day later (Hora Ratnam 2.47-49).", relief=relief)


def _lagna_gandanta(jd, lat, lon):
    half = GHATI / 2 / 1440
    s0 = int(_sid_asc(jd, lat, lon) // 30)
    if s0 in (3, 7, 11) and int(_sid_asc(jd + half, lat, lon) // 30) != s0:
        return f"in the last half ghatika of {SIGNS[s0]}"
    if s0 in (4, 8, 0) and int(_sid_asc(jd - half, lat, lon) // 30) != s0:
        return f"in the first half ghatika of {SIGNS[s0]}"
    return None


def _eclipse(jd, lat, lon):
    geo = (lon, lat, 0)
    try:
        _, tr, _ = swe.sol_eclipse_when_loc(jd - 1, geo, swe.FLG_MOSEPH)
        if tr[1] <= jd <= tr[4] and not (tr[5] and jd < tr[5]) and not (tr[6] and jd > tr[6]):
            return "solar"
    except Exception:
        pass
    try:
        _, tr, _ = swe.lun_eclipse_when_loc(jd - 1, geo, swe.FLG_MOSEPH)
        if tr[2] and tr[2] <= jd <= tr[3] and not (tr[8] and jd < tr[8]) and not (tr[9] and jd > tr[9]):
            return "lunar"   # umbral phase only; penumbral-only eclipses are not counted
    except Exception:
        pass
    return None


if __name__ == "__main__":
    import json
    print(json.dumps(birth_shanti(BirthData(2001, 6, 21, 13, 0, 5.5, 28.61, 77.21)), ensure_ascii=False, indent=1))
