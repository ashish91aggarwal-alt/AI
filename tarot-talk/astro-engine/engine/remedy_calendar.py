"""When, how long, from which day and how: the practical side of every weighed granth remedy (owner, 24 Dec 2026).

"Mark important timings of each remedy like it fall on some day/period. Then mark safe to continue. Also add starting muhurat
and procedure." build() returns {remedy id: {timing, dates, safe, safe_why, start or start_days, steps}} for the rows of granth_remedies.

Start rules, all from the corpus:
- no new vow or mantra while Venus or Jupiter is set (Jyotish Sarva Sangrah p.99; Jyotishsar p.92)
- no eclipse seen from the place in the three days before (Kalaprakasika 11 stops recitation for three days)
- not in the solar months Ashadha, Bhadrapada, Jyeshtha, Pausha (Vyavaharikam Jyotish Sarvasvam p.62, on taking a mantra; a home start
  follows it). Kalaprakasika 10 keeps five lunar months: the first day in one of them is shown as the second choice.
- the planet's weekday and hora, bright half, no rikta tithi, bad yoga, bhadra or eclipse, a good star from the birth star
  (muhurta.remedy_timing), and the Moon not 4th, 8th or 12th from the birth sign
- Lal Kitab steps: any day, sunrise to sunset, 40 to 43 days without a break, one at a time with the same gap (1941 p.435; 1952 p.119, 154, 155)
A step that no verse gives is marked "(our step)"."""
from __future__ import annotations

from datetime import date, datetime, timedelta

import swisseph as swe

from daily import GOCHARA_GOOD, TARA_SCORE, _sun_moon, panchang
from muhurta import RIKTA, _amanta_month, _clean_at, _eclipse_dates
from transits import combust_check

WEEKDAY = {"Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday", "Mercury": "Wednesday", "Jupiter": "Thursday", "Venus": "Friday",
           "Saturn": "Saturday", "Rahu": "Saturday", "Ketu": "Tuesday"}          # Rahu and Ketu have no weekday of their own: custom
HORA = {"Rahu": "Saturn", "Ketu": "Mars"}
COLOUR = {"Sun": "red", "Mars": "red", "Moon": "white", "Venus": "white", "Mercury": "yellow", "Jupiter": "yellow",
          "Saturn": "black", "Rahu": "black", "Ketu": "smoke-grey"}               # Matsya Purana 93.17
JAPA = {"Sun": 7000, "Moon": 11000, "Mars": 10000, "Mercury": 9000, "Jupiter": 19000, "Venus": 16000, "Saturn": 23000, "Rahu": 18000,
        "Ketu": 17000}                                                             # BPHS 84.19-20, the full rite
# full verses, 24 Dec 2026: Sun, Mars, Jupiter and Rahu compared with the Rig Veda text on sa.wikisource.org, Ketu with sacred-texts.com,
# Moon with vedicscriptures.in (Yajur Veda 9.40, and 10.18, which repeats it)
MANTRA = {
    "Sun": ("Aa krishnena rajasa vartamano niveshayann amritam martyam cha, hiranyayena savita rathena devo yati bhuvanani pashyan",
            "आ कृष्णेन रजसा वर्तमानो निवेशयन्नमृतं मर्त्यं च । हिरण्ययेन सविता रथेना देवो याति भुवनानि पश्यन् ॥", "Rig Veda 1.35.2"),
    "Mars": ("Agnir murdha divah kakut patih prithivya ayam, apam retamsi jinvati",
             "अग्निर्मूर्धा दिवः ककुत्पतिः पृथिव्या अयम् । अपां रेतांसि जिन्वति ॥", "Rig Veda 8.44.16"),
    "Jupiter": ("Brihaspate ati yad aryo arhad dyumad vibhati kratumaj janeshu, yad didayach chhavasa ritaprajata tad asmasu dravinam dhehi chitram",
                "बृहस्पते अति यदर्यो अर्हाद्द्युमद्विभाति क्रतुमज्जनेषु । यद्दीदयच्छवस ऋतप्रजात तदस्मासु द्रविणं धेहि चित्रम् ॥", "Rig Veda 2.23.15"),
    "Rahu": ("Kaya nash chitra aa bhuvad uti sadavridhah sakha, kaya shachishthaya vrita",
             "कया नश्चित्र आ भुवदूती सदावृधः सखा । कया शचिष्ठया वृता ॥", "Rig Veda 4.31.1"),
    "Moon": ("Imam deva asapatnam suvadhvam mahate kshatraya mahate jyaishthyaya mahate janarajyayendrasyendriyaya, imam amushya putram amushyai putram asyai visha esha vo'mi raja somo'smakam brahmananam raja",
             "इमं देवा असपत्नꣳ सुवध्वं महते क्षत्राय महते ज्यैष्ठ्याय महते जानराज्यायेन्द्रस्येन्द्रियाय । इमममुष्य पुत्रममुष्यै पुत्रमस्यै विश एष वोऽमी राजा सोमोऽस्माकं ब्राह्मणानाꣳ राजा ॥", "Yajur Veda 9.40"),
    "Ketu": ("Ketum krinvann aketave pesho marya apeshase, sam ushadbhir ajayathah",
             "केतुं कृण्वन्नकेतवे पेशो मर्या अपेशसे । समुषद्भिरजायथाः ॥", "Rig Veda 1.6.3"),
}
SOLAR_MONTH = {"Gemini": "15 Jun to 16 Jul", "Pisces": "15 Mar to 13 Apr", "Sagittarius": "16 Dec to 13 Jan", "Taurus": "15 May to 14 Jun"}      # the Sun in that sidereal sign
MARS_21 = ("Mangala, Bhumiputra, Rinaharta, Dhanaprada, Sthirasana, Mahakaya, Sarvakarmavarodhaka, Lohita, Lohitaksha, Samaganam-kripakara, "
           "Dharatmaja, Kuja, Bhauma, Bhutida, Bhuminandana, Angaraka, Yama, Sarvarogapaharaka, Vrishtikarta, Vrishtiharta, Sarvakamaphalaprada")
FAR = 900                                    # days searched when the first 400 hold no good start
FAST = "Drink water as normal. Skip this if you are diabetic, pregnant, on medicine or unwell (our step)"
KP_MONTHS = {"Vaishakha", "Shravana", "Ashvina", "Kartika", "Phalguna"}         # good in the table and outside the barred months of Kalaprakasika 10
SOLAR_BAD = {2: "Ashadha", 4: "Bhadrapada", 1: "Jyeshtha", 8: "Pausha"}           # the Sun in Gemini, Leo, Taurus, Sagittarius


def d_(x):
    x = date.fromisoformat(str(x)[:10])
    return f"{x.day} {x:%b %Y}"


def clock(t):
    return f"{t.hour % 12 or 12}:{t.minute:02d} {'AM' if t.hour < 12 else 'PM'}"


def _day(iso):
    return f"{date.fromisoformat(iso):%a} {d_(iso)}"


def _recent_eclipse(d, ecl, place):
    """an eclipse on one of the three days before d: ("seen" | "not seen", ISO date) or None. Kalaprakasika 11 stops recitation for
    three days at an eclipse; one that is not seen from the place is only mentioned"""
    lat, lon, tz = place
    for k in (1, 2, 3):
        e = (d - timedelta(days=k)).date()
        if e.isoformat() in ecl:
            j = swe.julday(e.year, e.month, e.day, 12 - tz)
            seen = any(abs(fn(j - 1, (lon, lat, 0), swe.FLG_MOSEPH)[1][0] - j) < 1 for fn in (swe.sol_eclipse_when_loc, swe.lun_eclipse_when_loc))
            return ("seen" if seen else "not seen"), e.isoformat()
    return None


def start_days(planet, birth_star, birth_sign, after, place, days=400) -> list:
    """every day on which the start rules hold: [{"date", "time", "why", "strict"}]. strict: the lunar month is also one
    that Kalaprakasika 10 keeps; the books differ on months, so that one is shown, not required"""
    lat, lon, tz = place
    wd, lord = WEEKDAY[planet], HORA.get(planet, planet)
    d = datetime(after.year, after.month, after.day)
    ecl, out = _eclipse_dates(d - timedelta(days=4), days + 4, tz), []
    for _ in range(days):
        d += timedelta(days=1)
        if f"{d:%A}" != wd:
            continue
        c = combust_check(d)
        if c["jupiter_combust"] or c["venus_combust"]:
            continue
        p = panchang(d, lat, lon, tz)
        sun, moon, _ = _sun_moon(p["_rise_jd"])
        if (p["paksha"] != "Shukla" or p["tithi"] in RIKTA or p["bhadra"] or p["yoga_bad"] or p["date"] in ecl or int(sun // 30) in SOLAR_BAD):
            continue
        tara, ch = (int(moon // (360 / 27)) - birth_star) % 9, (int(moon // 30) - birth_sign) % 12 + 1
        if TARA_SCORE[tara] <= 0 or ch in (4, 8, 12):         # the birth star is left out too: Muhurta Chintamani 4.13 counts it as weak
            continue
        bad = (p["rahu_kaal"], p["yamaganda"])
        h = next((c for h in p["horas"][:12] if h["lord"] == lord for c in [_clip(h, bad)] if c and _clean_at(c, tz)), None)
        e = h and _recent_eclipse(d, ecl, place)
        if h and not (e and e[0] == "seen"):
            m = _amanta_month(p["_rise_jd"])
            out.append({"date": p["date"], "time": f"{clock(h['start'])} to {clock(h['end'])}", "hora": lord, "strict": m in KP_MONTHS and not e,
                        "why": f"{m} bright half, {p['tithi']}; {p['nakshatra']} star; {lord}'s hour" + (f"; an eclipse on {d_(e[1])} is not seen from the birthplace" if e else "")})
    return out


def _starts(p, star, sign, ref, place):
    """good starts in the next 400 days; the search goes on to FAR when they all fall in the first 120, so a prayer that waits has one too"""
    days = start_days(p, star, sign, ref, place)
    if days and (date.fromisoformat(days[-1]["date"]) - ref.date()).days > 120:
        return days
    return start_days(p, star, sign, ref, place, FAR)


def _clip(h, bad, least=20):
    """the longest part of a planet's hour outside Rahu kaal and Yamaganda, if it has at least `least` minutes. On a Thursday
    both of Jupiter's day hours touch one of them, so whole hours would never pass."""
    parts = [(h["start"], h["end"])]
    for a in bad:
        parts = [q for s, e in parts for q in ((s, min(e, a["start"])), (max(s, a["end"]), e)) if q[0] < q[1]]
    s, e = max(parts, key=lambda q: q[1] - q[0], default=(h["start"], h["start"]))
    return dict(h, start=s, end=e) if e - s >= timedelta(minutes=least) else None


def _scan(ok, today, place, days, n):
    lat, lon, tz = place
    out, d = [], date.fromisoformat(str(today)[:10])
    for _ in range(days):
        d += timedelta(days=1)
        jd0 = swe.julday(d.year, d.month, d.day, -tz)
        r = swe.rise_trans(jd0, swe.SUN, swe.CALC_RISE, (lon, lat, 0))[1][0]
        s, m, _ = _sun_moon(r)
        if ok(d, r, int(((m - s) % 360) / 12) + 1, int(m // (360 / 27))):
            out.append(d.isoformat())
            if len(out) >= n:
                break
    return out


def saptami_days(today, place, n=3):
    """Mantra Mahodadhi 23.95-96: Magha bright 7th, and any bright 7th on a Sunday (tithi at sunrise)"""
    return {"magha": _scan(lambda d, r, t, k: t == 7 and _amanta_month(r) == "Magha", today, place, 420, 1),
            "sunday": _scan(lambda d, r, t, k: t == 7 and d.weekday() == 6, today, place, 900, n)}


def tara_days(birth_star, today, place, days=60):
    """bad star days of Muhurta Chintamani 4.13 in the coming weeks, with the part of the star that is bad"""
    lat, lon, tz = place
    out = {1: [], 3: [], 5: []}
    j0 = swe.julday(*map(int, str(today)[:10].split("-")), 24 - tz)
    prev, j = None, j0
    part = {3: (0, 1 / 3), 5: (1 / 3, 2 / 3)}
    span = 360 / 27
    while j < j0 + days:                      # quarter-hour steps: these are day guides, not exact times
        m = _sun_moon(j)[1]
        cnt = (int(m // span) - birth_star) % 27          # 0..26 from the birth star
        t, nine, f = cnt % 9 + 1, cnt // 9, (m % span) / span
        on = t == 1 or t in part and (nine == 0 or nine == 1 and part[t][0] <= f < part[t][1])
        key = (t, cnt) if on else None
        if key != prev:
            y, mo, da, h = swe.revjul(j + tz / 24)
            stamp = datetime(y, mo, da) + timedelta(hours=h)
            if prev:
                out[prev[0]][-1] += (stamp,)
            if key:
                out[t].append((stamp,))
        prev = key
        j += 1 / 96
    return {k: [x for x in v if len(x) == 2] for k, v in out.items()}


def hard_passages(planet, birth_sign, today, days=4400) -> list:
    """[[from, to], ...]: when a slow planet is in a house from the birth Moon that is not a good one (daily.GOCHARA_GOOD, Phaladeepika 26).
    First the passage running now, if there is one. Local dates in the birthplace's time are within a day of these."""
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    pid = {"Jupiter": swe.JUPITER, "Saturn": swe.SATURN, "Rahu": swe.MEAN_NODE}[planet]
    good = GOCHARA_GOOD[planet]
    hard = lambda x: (int(swe.calc_ut(x, pid, swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0] // 30) - birth_sign) % 12 + 1 not in good
    iso = lambda x: "%04d-%02d-%02d" % swe.revjul(x + 5.5 / 24)[:3]
    j = swe.julday(*map(int, str(today)[:10].split("-")), 6)
    out, was = ([[str(today)[:10], None]] if hard(j) else []), hard(j)
    for i in range(1, days):
        now = hard(j + i)
        if now != was:
            lo, hi = j + i - 1, j + i
            for _ in range(12):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if hard(mid) == was else (lo, mid)
            if now: out.append([iso(hi), None])
            else: out[-1][1] = iso(hi)
        was = now
    return [x for x in out if x[1]]


def _stays(st, n=2):
    return f"until {d_(st[0][1])}" + "".join(f", {'then' if i == 1 else 'and'} {d_(a)} to {d_(b)}" for i, (a, b) in enumerate(st[1:n], 1))


def period(planet, dashas, today) -> str | None:
    """the planet's own period: running now, else the next one"""
    t = str(today)[:10]; name = {"mahadasha": "main period", "antardashas": "sub-period", "pratyantars": "short period"}
    m = dashas.get("mahadasha"); rows = ([dict(m, k="mahadasha")] if m else []) + [dict(x, k=k) for k in ("antardashas", "pratyantars") for x in dashas.get(k) or []]
    now = [x for x in rows if x["start"] <= t < x["end"]]
    if now:
        return "; ".join(f"its {name[x['k']]} is running until {d_(x['end'])}" for x in now)
    nxt = min((x for x in rows if x["start"] > t), key=lambda x: x["start"], default=None)
    return f"its next {name[nxt['k']]} is {d_(nxt['start'])} to {d_(nxt['end'])}" if nxt else None


def _mantra_steps(p, food):
    full = MANTRA.get(p)
    s = ["Bathe, put on clean clothes and sit facing east or north (Matsya Purana 93.30-32 seats the priests this way)",
         f"Draw a small circle for {'the ' * (p == 'Sun')}{p} with sandal paste; the book allows this in place of a metal image (Agni Purana 164.4)",
         f"Offer {COLOUR[p]} flowers and incense or guggulu (Agni Purana 164.5; Matsya Purana 93.17-18)"]
    s.append(f"Say the mantra: {full[0]}. {full[1]} ({full[2]})" if full else "Say its Vedic mantra")
    s.append(f"Count: 28 or 108 each time is our step; the book uses those numbers for fire offerings (Agni Purana 164.9). The full rite is {JAPA[p]:,} (BPHS 84), and you do not need to reach it")
    if food:
        s.append(f"Offer {food}, then share it (food: Garuda Purana 101; sharing is our step)")
    return s


def build(rows, today, place, birth_star, birth_sign, dashas, food) -> dict:
    """rows {id: remedy row with its planet}; dashas {planet: ...}; food {planet: English food}. Swaps between remedies depend on the
    written plan, so the report adds them (padmini_build.ranked_remedies)."""
    from granth_remedies import _dates
    ref = datetime.fromisoformat(str(today)[:10])
    planets = {p: next((r for i, r in rows.items() if i == f"graha_shanti:{p}:mantra"), None) for p in WEEKDAY}
    go = {}
    for p, r in planets.items():
        if r and r["status"] == "allowed":
            go[p] = _starts(p, birth_star, birth_sign, ref, place)
    sap = saptami_days(today, place)
    stays = {p: hard_passages(p, birth_sign, today) for p in ("Jupiter", "Saturn", "Rahu")}
    out = {}
    for i, r in rows.items():
        p = r.get("planet") or next(iter(r.get("planets") or []), None) if not i.startswith(("view:gochar:bath", "view:gochar:hear")) else None
        step, ok, k = r["step"], r["status"] == "allowed", r["kind"]
        per = period(p, dashas.get(p) or {}, today) if p else None
        x = {"timing": [], "dates": [], "safe": "", "safe_why": "", "start": "", "steps": []}
        vow = k == "vow" and _dates(r.get("when"), step, today, place, n=8, days=3200)
        if vow and "for a year" in step:
            vow = [v for v in vow if v < (date.fromisoformat(vow[0]) + timedelta(days=365)).isoformat()]
        seven_run = "vrata:" in step and "seven" in step          # seven weeks in a row from the named day
        lal = r["ref"].startswith("Lal Kitab")
        run = lal and k == "conduct" and _daily_run(step)
        # ---- timing
        if vow:
            x["dates"] = vow
            x["timing"].append(f"{r['when']}: {', '.join(_day(v) for v in vow[:1 if seven_run else 4])}")
        elif i.endswith("b_23_14"):
            x["dates"] = sorted(set(sap["magha"] + sap["sunday"]))
            x["timing"].append(f"Magha bright 7th: {_day(sap['magha'][0])}. Bright 7th on a Sunday: {', '.join(_day(v) for v in sap['sunday'])}")
        elif i == "view:gochar:worship:Jupiter" or i == "view:gochar:worship:Saturn":
            x["timing"].append(f"While {p} is in a hard house from your Moon" + (f": {_stays(stays[p])}" if ok else ", as it is now"))
        elif i in ("view:gochar:bath", "view:gochar:hear"):
            now = [q for q in ("Jupiter", "Saturn", "Rahu") if q in r["planets"] and stays[q] and stays[q][0][0] <= str(today)[:10]]
            x["timing"].append("Every day. The verse is for times when a planet is in a hard house from your Moon" + (f"; {' and '.join([', '.join(now[:-1])] * (len(now) > 1) + now[-1:])} {'are' if len(now) > 1 else 'is'} in one now" if now else ""))
        elif i == "view:birth_day:tara":
            td = tara_days(birth_star, today, place)
            f = lambda a, b: f"{a.day} {a:%b} {clock(a)} to {b.day} {b:%b} {clock(b)}"
            x["tara"] = {n: [f(a, b) for a, b in td.get(t, [])[:3]] for n, t in (("Vipat (jaggery)", 3), ("Janma (vegetables)", 1), ("Pratyari (salt)", 5))}
            x["timing"].append("Only on your weak star days. Next ones: " + "; ".join(f"{n} {', '.join(v)}" for n, v in x["tara"].items() if v))
        elif i.startswith("view:ashtakavarga"):
            x["timing"].append(f"Only in the solar month of {step.split()[0]}" + (f", about {SOLAR_MONTH[step.split()[0]]} each year" if step.split()[0] in SOLAR_MONTH else ""))
        elif i.startswith("bphs_w5b_56"):
            x["timing"].append(f"Jupiter-Mercury period: {period('Mercury', dashas['Mercury'], today)}")
        elif lal and k == "conduct":
            x["timing"].append("No special weekday; between sunrise and sunset (Lal Kitab 1952 p.155)" if run else "One time; the book sets no day" if "stone in the floor" in step else "No fixed day: it is a way of living")
        elif k == "daan":
            x["timing"].append("One day; the book sets no weekday" if lal or not p else "One time, on the planet's day by custom")
        elif i.endswith("300_5"):
            x["timing"].append("Every day at sunrise")
        elif p:
            w = r.get("when") or ""
            x["timing"].append(("Every " if w == WEEKDAY[p] else "Daily; " if w.startswith("daily") else "By custom, ") + ("" if w.startswith("daily") else WEEKDAY[p]) + (f"start on {WEEKDAY[p]}" if w.startswith("daily") else ""))
        if p and per and k != "daan" and not i.startswith(("bphs_w5b_56", "view:")) and not lal:
            x["timing"].append(f"Its dasha time: {per.replace('its ', '')}")
        # ---- safe to continue
        if not ok:
            why = r["held_why"].strip()
            x["safe"] = "Do not start now"
            x["safe_why"] = ("Look again after the birth time is confirmed" if "birth-time" in why or "Venus's side" in why else
                             "It gives the planet's things away, and the balance check does not allow that" if k == "daan" else
                             "The planet already helps you, so nothing is lost by leaving it" if "already helps" in why else why[0].upper() + why[1:])
        elif seven_run:
            x["safe"], x["safe_why"] = "Safe for 7 weeks, then stop", "The verse sets seven in a row"
        elif vow:
            n = 7 if "seven" in step else 8 if "eight" in step else 0
            if "for a year" in step:
                x["safe"], x["safe_why"] = "Safe for one year, then stop", "The verse sets one year, counted from your first such day"
            elif n:
                x["safe"], x["safe_why"] = f"Safe for {n} times, then stop", f"The {n}th such day is {_day(vow[n - 1])}" if len(vow) >= n else "The verse sets the count"
                if "or four" in step:
                    x["safe"], x["safe_why"] = "Safe for 4 or 8 times, then stop", f"The 4th is {_day(vow[3])}, the 8th is {_day(vow[7])}" if len(vow) >= 8 else "The verse sets the count"
            else:
                x["safe"], x["safe_why"] = "Safe to continue on each such day", "This verse sets no count; the sister text says 4 or 8 times (Padma Purana Srishti 24)"
        elif lal and "stone in the floor" in step:
            x["safe"], x["safe_why"] = "Safe, one time only", "There is nothing to continue"
        elif run:
            x["safe"], x["safe_why"] = "Safe for 40 to 43 days, then stop", "A missed day means starting again (Lal Kitab 1941 p.435; 1952 p.154)"
        elif i in ("view:gochar:worship:Jupiter",):
            x["safe"], x["safe_why"] = "Safe only while the passage runs, then stop", "The verse is for an adverse passage, not for all time"
        elif i == "view:birth_day:tara":
            x["safe"], x["safe_why"] = "Safe, on those days only", "There is nothing to continue between them"
        else:
            x["safe"] = "Safe to continue"
            x["safe_why"] = "No end date in the verse" if k == "prayer" else "A way of living, not a rite"
        # ---- start muhurta and steps (only for what is allowed)
        if ok:
            _start(x, i, p, k, lal, vow, seven_run, go, sap, stays, r["step"])
            x["steps"] = _steps(i, r, p, k, lal, vow, food)
        out[i] = x
    return out


def _daily_run(step):
    """a Lal Kitab step done daily for 40 to 43 days (water, milk), not a thing fixed once in the house"""
    return ("water" in step or "milk" in step or "Moon remedy" in step or "Moon's remedy" in step) and "stone in the floor" not in step


def _start(x, i, p, k, lal, vow, seven_run, go, sap, stays, step):
    if vow:
        good = [v for v in vow if not any(combust_check(datetime.fromisoformat(v))[c] for c in ("jupiter_combust", "venus_combust"))]
        x["start"] = f"{_day(good[0])}, from sunrise. The verse itself fixes the day" if good else "The verse fixes the day, but no coming one is clear of a set Jupiter or Venus"
        if seven_run and good:
            x["start"] += f"; seven {date.fromisoformat(good[0]):%A}s end on {_day((date.fromisoformat(good[0]) + timedelta(weeks=6)).isoformat())}"
    elif i.endswith("b_23_14"):
        x["start"] = f"{_day(sap['magha'][0])}, at sunrise. The verse itself fixes the day"
    elif i == "view:gochar:worship:Jupiter":
        ok = next(((g, st) for st in stays[p] for g in go.get(p, []) if st[0] <= g["date"] < st[1]), None)
        x["start"] = (f"{_day(ok[0]['date'])}, {ok[0]['time']} ({ok[0]['why']})" + (f". No day before {d_(stays[p][0][1])} passes every rule" if ok[1] is not stays[p][0] else "") if ok
                      else f"No day in these passages passes every start rule. Use any {WEEKDAY[p]} at sunrise while the passage runs")
    elif i.startswith("view:ashtakavarga:"):
        x["start"] = "Any day of that month; the verse sets no day and no muhurta"
    elif lal and _daily_run(step):
        x["start"] = "Any day, between sunrise and sunset; no weekday is set. Do one Lal Kitab step at a time; when it ends, wait 40 to 43 days before the next (Lal Kitab 1952 p.119)"
    elif i.startswith("view:gochar:") and k == "conduct" or lal:
        x["start"] = "No muhurta is needed. Start any morning"
    elif i == "view:birth_day:tara":
        x["start"] = "On the day itself, before the work you must start"
    elif p in go:
        x["start_days"] = go[p]


def _steps(i, r, p, k, lal, vow, food):
    f = food.get(p)
    if i.startswith("graha_shanti:"):
        return _mantra_steps(p, f)
    if i == "view:gochar:worship:Jupiter":
        return ["Wear yellow and offer yellow flowers (Prasna Marga 22.27)", "Say Jupiter's mantra, with the steps of its own remedy in this list", "Stop when a hard passage ends and take it up again in the next (our step)"]
    if i.endswith("m72_40"):
        return ["Bathe in the morning (our step)", "Worship Mars (Angaraka) with his mantra. We use 'Agnir murdha' (Matsya Purana 93.33-37) and red flowers (93.17)",
                "Offer water (arghya), speaking to him as the son of the Earth (Matsya Purana 72.28-36)", "At night eat one meal of grain with salt and ghee, without baking soda or other alkaline additives (Matsya Purana 72.40)",
                "The verse's closing gift is a cow and gold; it is left out as too costly", "The Padma Purana gives its Mars vow for the same days: keep one of the two. On that Tuesday the vow is your Mars prayer (our step)", FAST]
    if i.endswith("p24_34"):
        return ["Stay silent and draw an eight-petal lotus with saffron or red sandal", "Pray to Angaraka, son of the Earth, for a good form and refuge",
                "At night take sweetened milk (all three: Padma Purana Srishti 24)", "The ruby and the cow in the verse are left out as too costly", "The Matsya Purana gives its Mars vow for the same days. Keep one of the two. On that Tuesday the vow is your Mars prayer (our step)", FAST]
    if i.endswith("stotras_mars_15"):
        return ["Bathe and sit before a lamp (our step)", "Recite the Rinamochaka Mangala Stotra with faith. The verses are not printed here; use a printed copy you trust",
                "On the days you recite it, leave the Mars mantra: one Mars prayer at a time (our step)"]
    if i.endswith("stotras_mars_17"):
        return [f"Recite the 21 names: {MARS_21} (list: Mantra Mahodadhi 15.56-63)", "On Tuesdays, then draw a 'debt line' with charcoal and wipe it with the left foot, remembering Mars",
                "On Tuesdays, close with water offered to Bhumiputra, son of the Earth (Angaraka Stotra 8-12)"]
    if i.endswith("stotras_mars_18"):
        return ["Offer red sandal, red flowers, incense and a lamp", "Offer rice cooked with jaggery (Angaraka Stotra 7)", "Close with water offered to Mars (Angaraka Stotra 10, 12)"]
    if i.endswith("graha_300_5"):
        return ["Take a copper vessel with water, a little rice, sesame, red flowers and red sandal", "Kneel, raise it to your head and offer the water to the rising Sun (both: Mantra Mahodadhi 15.32-44, in a longer rite)",
                "Look at the falling water, not straight at the Sun (our step, for your eyes)", "Then say the Sun mantra"]
    if i.endswith("b_17_31"):
        return ["Face the rising Sun after the water offering", "Bow down fully, as many times as is easy (Mantra Mahodadhi 17.116; the verse gives no number)", "Avoid this if you have a back, knee or blood-pressure problem (our step)"]
    if i.endswith("b_23_14"):
        return ["Bathe before sunrise (our step)", "Worship the Sun and offer the water offering with durva, sesame, mustard, barley, rice and scent (Mantra Mahodadhi 22.60-75)"]
    if i.endswith("301_3"):
        return ["Sit after the bath", "Picture the Sun as red like vermilion, giver of dharma, wealth, desire and freedom (Agni Purana 301.8-10)", "Then say the Sun mantra"]
    if i.endswith("301_7"):
        return ["The seed mantra is not given here. Leave this one unless a teacher gives it to you (our step)"]
    if i.startswith("mantra_texts_graha") or i.endswith("b_15_25"):
        m = r["step"].split("'")[1]
        med = r["step"].partition("Meditate on ")[2].split(". ")[0]
        return ["Bathe and sit facing east or north"] + ([f"Picture {med}"] if med else []) + [f"Repeat: {m.split(' (')[0]}", "The text gives no count; 28 or 108 is our step"]
    if vow:
        return ["Eat nothing in the day; take one simple meal after dark", f"Worship {('the ' if p in ('Sun', 'Moon') else '') + p} that day with {COLOUR[p]} flowers (colour: Matsya Purana 93.17)", FAST]
    if i.endswith("view:gochar:bath"):
        return ["Bathe each morning before food (the verse says daily; the hour is our step)"]
    if i.endswith("view:gochar:hear"):
        return ["Listen to a Veda, Purana or stotra recitation each day; the verse gives no length", "Do what your elders ask where it is right, and keep the mind clean of ill will"]
    if i == "view:birth_day:tara":
        return ["Check the day in the timing line", "Before you start, give away the thing named for that day. Giving it to someone who can use it is our step", "If you can wait, start on another day instead (our step)"]
    if "Rain water" in r["step"]:
        return ["Collect rain water in a clean, closed vessel and keep it at home. The verse says only that rain water is helpful; the vessel and place are our step", "Keep it for 40 to 43 days, without a break (Lal Kitab 1941 p.435)", "Do not drink it. Keep it covered so that mosquitoes do not breed (our step)"]
    if "stone in the floor" in r["step"]:
        return ["Soak palash leaves in milk and lay them under the place", "Fix one stone over them. The colour must not clash with your planets in houses 9 and 4; ask before choosing it (our step)", "Do it only if you are laying a floor anyway and own the house (our step)"]
    if "Moon remedy" in r["step"] or "Moon's remedy" in r["step"]:
        return ["Pour a little milk at the root of a banyan tree and put a tilak of the wet soil (the Moon's remedy, Lal Kitab)", "Between sunrise and sunset; once a day is our step", "Keep it to 40 to 43 days, without a break"] + (
            [] if "banyan" in r["step"] else ["This line only says to do the Moon's remedy. It is the same act wherever the list names it: do it once, not once for each planet (our step)"])
    if "Rahu remedy" in r["step"]:
        return ["The line does not say which Rahu remedy, so there is nothing definite to do. Leave it (our step)"]
    if "iron ball" in r["step"]:
        return ["Keep one solid round iron ball, coloured red, at home", "Keep it out of a small child's reach (our step)"]
    if "conciliatory" in r["step"]:
        return ["Make peace first in a quarrel, and give when you can", "Give from what you have spare; the book sets no amount (our step)"]
    if "alum" in r["step"]:
        return ["Clean the teeth gently with a pinch of alum powder, then rinse and spit", "Do not swallow it, and stop if the gums sting; ask a dentist if you plan to do it for long (our step)"]
    if "Keep red (Sun)" in r["step"]:
        return ["Keep one red thing in the centre of the house or on its west wall", "One small thing is enough (our step)"]
    if "goat" in r["step"]:
        return ["The line names Mercury's remedy for business without saying which", "The goat is for people who keep cattle, so it does not apply to most homes (our step)"]
    if "black dog" in r["step"]:
        return ["Feed or look after a fully black dog, at home or in the street (our step; the book only names the dog)"]
    if i.endswith("stotras_moon_14"):
        return ["Bathe and sit before a lamp (our step)", "Recite the 28 names of the Moon, or listen to them. They are not printed here; use a printed copy you trust"]
    if i.startswith("view:ashtakavarga:"):
        return [f"In that month, {r['step'].partition(': ')[2].replace(' in the solar month of that sign', '')}", "The verse gives no mantra, count or offering; a lamp, white flowers and any Saraswati prayer you know is our step"]
    if "milk" in r["step"]:
        return ["Sprinkle a little milk, between sunrise and sunset; once a day is our step", "The book does not say where; bare earth or the foot of a tree is our step", "Keep it to 40 to 43 days, without a break"]
    if "serving" in r["step"]:
        return ["Give a small, regular help. Food, time or work is our example", "Keep it small enough to last; the book sets no amount"]
    if "dog" in r["step"] and "care" in r["step"]:
        return ["Feed or look after a dog, at home or in the street", "Bring one home only if you can keep it for its whole life (our step)"]
    if "sadhus" in r["step"]:
        return ["Keep a respectful distance (our step)", "Do not take a dog as a gift from the in-laws' side"]
    return []
