"""Calculates every sample day, birth panchang, rising-sign table and the 2027 calendar of the Panchang and Muhurta course.
Uses the astro engine (Lahiri ayanamsha, sunrise day).  Usage: python gen.py   -> data/calc.json   (pyswisseph in a venv)"""
import sys, os, json
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(HERE, "../../astro-engine")
sys.path[:0] = [os.path.join(ENG, d) for d in ("engine", "rules")]
import swisseph as swe
import daily as D, muhurta as MU
from notes_layer import panchang_yogas, nak28, AANANDADI
from chart import BirthData, vedic_chart, NAKSHATRAS, SIGNS, NAK_SPAN
PL = {"Delhi": (28.6139, 77.2090), "Mumbai": (19.076, 72.8777), "Jaipur": (26.9124, 75.7873), "Kolkata": (22.5726, 88.3639),
      "Chennai": (13.0827, 80.2707), "Lucknow": (26.8467, 80.9462), "Pune": (18.5204, 73.8567), "Bhopal": (23.2599, 77.4126), "Ahmedabad": (23.0225, 72.5714),
      "Patna": (25.5941, 85.1376), "Indore": (22.7196, 75.8577), "Chandigarh": (30.7333, 76.7794), "Nagpur": (21.1458, 79.0882), "Hyderabad": (17.385, 78.4867), "Varanasi": (25.3176, 82.9739)}
TZ = 5.5
FL = swe.FLG_MOSEPH | swe.FLG_SIDEREAL
def sm(j):                                     # only the Sun and the Moon, many times faster than all planets
    swe.set_sid_mode(swe.SIDM_LAHIRI); return swe.calc_ut(j, swe.SUN, FL)[0][0], swe.calc_ut(j, swe.MOON, FL)[0][0]
el = lambda j: (sm(j)[1] - sm(j)[0]) % 360
loc = lambda j: D._local(j, TZ)
def hm(j, base=None):
    t = loc(j) + timedelta(seconds=30); s = t.strftime("%H:%M")
    return s if base is None or t.date() == base else s + "+"          # + means after midnight, on the next date
FN = {"tithi": lambda j: int(el(j) // 12) + 1, "karana": lambda j: int(el(j) // 6) + 1, "nakshatra": lambda j: int(sm(j)[1] // NAK_SPAN) + 1,
      "yoga": lambda j: int((sum(sm(j)) % 360) // NAK_SPAN) + 1, "sign": lambda j: int(sm(j)[1] // 30) + 1, "sunsign": lambda j: int(sm(j)[0] // 30) + 1}
def parts(fn, a, b):
    out = []; j = a
    while j < b:
        e = D._end_time(j + 1e-6, fn); out.append([fn(j + 1e-5), j, min(e, b), e]); j = e
        if len(out) > 6: break
    return out
def month(jd):
    """(amanta month 1-12, adhika) of the lunar month that holds jd"""
    def nm(t):
        for _ in range(8):
            e = (el(t) + 180) % 360 - 180; t -= e / 12.19
        return t
    a = nm(jd - el(jd) / 12.19); b = nm(a + 29.53)
    if a > jd: b = a; a = nm(a - 29.53)
    sa, sb = FN["sunsign"](a), FN["sunsign"](b)
    return (sa % 12) + 1, sa == sb
def lagnas(lat, lon, a, b):
    def lg(j): return int((swe.houses_ex(j, lat, lon, b"P", swe.FLG_SIDEREAL)[1][0]) // 30) + 1
    swe.set_sid_mode(swe.SIDM_LAHIRI); out = []; j = a
    while j < b:
        s = lg(j + 1e-6); x = j
        while lg(x + 1 / 288) == s: x += 1 / 288
        lo, hi = x, x + 1 / 288
        for _ in range(20):
            m = (lo + hi) / 2
            if lg(m) == s: lo = m
            else: hi = m
        out.append([s, j, min(hi, b)]); j = hi
    return out
def planets(j):
    L = D._sun_moon(j)[2]; return {k: round(v[0], 2) for k, v in L.items() if k in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")}
def day(iso, place):
    d = datetime.fromisoformat(iso); la, lo = PL[place]; p = D.panchang(d, la, lo, TZ); r, s = p["_rise_jd"], p["_set_jd"]; nr = D.panchang(d + timedelta(days=1), la, lo, TZ)["_rise_jd"]; b = d.date(); w = p["_wd"]
    sun, moon = sm(r); m, adh = month(r); t = FN["tithi"](r); H = lambda x: hm(x, b)
    seg = {k: [[v, H(a), H(e), H(full)] for v, a, e, full in parts(FN[k], r, nr)] for k in ("tithi", "karana", "nakshatra", "yoga", "sign")}
    L = planets(r); T = (FN["tithi"](r) - 1) % 15 + 1
    mu = [[H(r + i * (s - r) / 15), H(r + (i + 1) * (s - r) / 15)] for i in range(15)]; mn = [[H(s + i * (nr - s) / 15), H(s + (i + 1) * (nr - s) / 15)] for i in range(15)]
    kp = lambda x: [H(x["_s"]), H(x["_e"])]
    e = (s - r) / 8; pt = lambda i: [H(r + (i - 1) * e), H(r + i * e)]
    ny = [[v, a2] for v, a2 in [(x[0], x[1]) for x in seg["nakshatra"]]]
    nk = []
    for v, a, e2, full in parts(FN["nakshatra"], r, nr):
        mid = (a + e2) / 2; ss, mm = sm(mid); dd = (v - 1 - int(ss // NAK_SPAN)) % 27 + 1
        nk.append({"nak": v, "from": H(a), "to": H(e2), "fromsun": dd})
    return {"iso": iso, "place": place, "wd": w, "sunrise": H(r), "sunset": H(s), "next": H(nr), "daylen": round((s - r) * 1440), "nightlen": round((nr - s) * 1440), "sun": round(sun, 2), "moon": round(moon, 2), "el": round((moon - sun) % 360, 2), "sum": round((sun + moon) % 360, 2), "sun2": round(sm(nr)[0], 2), "moon2": round(sm(nr)[1], 2),
            "tithi": t, "karana": FN["karana"](r), "nakshatra": FN["nakshatra"](r), "yoga": FN["yoga"](r), "month": m, "adhika": adh, "sunsign": FN["sunsign"](r), "seg": seg, "nk": nk,
            "ana": [[AANANDADI.index(y), H(a), H(b2)] for y, a, b2 in anandadi(w, r, nr)], "muh": mu, "muhn": mn,
            "rahu": pt(D.RAHU_KAAL[w]), "yama": pt(D.YAMAGANDA[w]), "gulika": pt(D.GULIKA_KAAL[w]), "chog": [[c["slot"], c["name"], D_h(c["start"], b), D_h(c["end"], b), c["quality"]] for c in p["choghadiya"]],
            "hora": [[h["lord"], D_h(h["start"], b), D_h(h["end"], b)] for h in p["horas"]], "lagna": [[x, H(a), H(c)] for x, a, c in lagnas(la, lo, r, nr)], "planets": L, "rise": r}
def D_h(t, b):
    t = t + timedelta(seconds=30); return t.strftime("%H:%M") + ("" if t.date() == b else "+")
def anandadi(w, a, b):
    from notes_layer import ANANDADI_START
    f = lambda j: AANANDADI[(nak28(sm(j)[1]) - ANANDADI_START[w]) % 28]
    out = []; j = a
    while j < b:
        v = f(j + 1e-6); x = j
        while f(x + 1 / 96) == v and x < b: x += 1 / 96
        lo, hi = x, x + 1 / 96
        for _ in range(18):
            m = (lo + hi) / 2
            if f(m) == v: lo = m
            else: hi = m
        out.append((v, j, min(hi, b))); j = hi
    return out
def moment(iso, t, place):
    H, M = map(int, t.split(":")); d = datetime.fromisoformat(iso); la, lo = PL[place]
    c = vedic_chart(BirthData(d.year, d.month, d.day, H, M, TZ, la, lo, place=place)); j = D._jd(d + timedelta(hours=H, minutes=M), TZ)
    return {"iso": iso, "t": t, "place": place, "lagna": round(c["lagna"]["longitude"], 2), "pl": {p["name"]: [round(p["longitude"], 2), p["house"], bool(p["retrograde"])] for p in c["planets"]},
            "tithi": FN["tithi"](j), "karana": FN["karana"](j), "nakshatra": FN["nakshatra"](j), "yoga": FN["yoga"](j)}
def birth(t):
    y, m, d, H, M, la, lo, pl = t; j = D._jd(datetime(y, m, d, H, M), TZ); dd = datetime(y, m, d); p = D.panchang(dd, la, lo, TZ); before = j < p["_rise_jd"]
    if before: p = D.panchang(dd - timedelta(days=1), la, lo, TZ)
    s, mo = sm(j); mm, ad = month(j)
    return {"date": f"{y}-{m:02d}-{d:02d}", "time": f"{H:02d}:{M:02d}", "place": pl, "before": before, "sunrise": D_h(D.panchang(dd, la, lo, TZ)["sunrise"], dd.date()), "wd": p["_wd"], "sun": round(s, 2), "moon": round(mo, 2), "el": round((mo - s) % 360, 2), "sum": round((s + mo) % 360, 2), "tithi": FN["tithi"](j), "karana": FN["karana"](j), "nakshatra": FN["nakshatra"](j), "yoga": FN["yoga"](j), "month": mm, "adhika": ad, "sunsign": FN["sunsign"](j), "moonsign": FN["sign"](j), "daybirth": p["_rise_jd"] <= j < p["_set_jd"]}
# month (amanta), tithi 1-30, time at which the tithi must hold, name.  u sunrise, m midday, a afternoon, p after sunset, n midnight, moon moonrise
FEST = [(10, 26, "u", "Shattila Ekadashi"), (11, 5, "m", "Vasant Panchami"), (11, 29, "n", "Maha Shivaratri"), (12, 15, "p", "Holika Dahan"), (1, 1, "u", "Chaitra Navratri and Gudi Padwa"), (1, 9, "m", "Ram Navami"),
        (1, 15, "u", "Hanuman Jayanti"), (2, 3, "u", "Akshaya Tritiya"), (2, 15, "u", "Buddha Purnima"), (2, 30, "u", "Vat Savitri in the north"), (3, 11, "u", "Nirjala Ekadashi"), (3, 15, "u", "Vat Purnima in the west"), (4, 11, "u", "Devshayani Ekadashi"), (4, 15, "u", "Guru Purnima"),
        (5, 5, "u", "Nag Panchami"), (5, 15, "u", "Raksha Bandhan"), (5, 23, "n", "Janmashtami"), (6, 4, "m", "Ganesh Chaturthi"), (6, 14, "u", "Anant Chaturdashi"), (6, 30, "a", "Sarva Pitru Amavasya"),
        (7, 1, "u", "Sharad Navratri"), (7, 10, "a", "Dussehra"), (7, 15, "p", "Sharad Purnima"), (7, 19, "moon", "Karva Chauth"), (7, 28, "p", "Dhanteras"), (7, 30, "p", "Diwali"), (8, 1, "u", "Govardhan Puja"), (8, 2, "a", "Bhai Dooj"),
        (8, 6, "s", "Chhath Puja"), (8, 11, "u", "Dev Uthani Ekadashi"), (8, 15, "u", "Kartik Purnima"), (9, 11, "u", "Mokshada Ekadashi and Gita Jayanti")]
def year(y, place="Delhi"):
    la, lo = PL[place]; S = []; j = swe.julday(y, 1, 1, -TZ) - 2
    for i in range(372):
        r = D._sun_rs(j + i, la, lo, swe.CALC_RISE); s = D._sun_rs(r, la, lo, swe.CALC_SET); S.append((r, s))
    T = FN["tithi"]; days = []
    for i in range(1, 370):
        r, s = S[i]; nr = S[i + 1][0]; d = (s - r)
        # windows of the day: start and end of each part
        W = {"u": (r, r), "m": (r + d * 2 / 5, r + d * 3 / 5), "a": (r + d * 3 / 5, r + d * 4 / 5), "s": (s, s), "p": (s, s + (nr - s) * 3 / 15), "n": (s + (nr - s) * 7 / 15, s + (nr - s) * 8 / 15), "moon": (s + (nr - s) * .15, s + (nr - s) * .25)}
        days.append((loc(r).date().isoformat(), r, nr, W, month(r)))
    def over(w, t):       # share of the window that has the tithi
        a, b = w; n = 24
        return sum(T(a + (b - a) * k / n) == t for k in range(n + 1)) / (n + 1)
    fest = []; vrat = []
    for i, (iso, r, nr, W, (m, ad)) in enumerate(days):
        if iso[:4] != str(y): continue
        for fm, t, k, name in FEST:
            if ad: continue
            c = [(over(days[x][3][k], t), x) for x in (i - 1, i, i + 1) if 0 <= x < len(days)]; best = max(v for v, _ in c)
            if best > 0:
                ok = [x for v, x in c if v == best]
                pick = ok[0] if k != "u" else ok[0]
                if pick == i and month(r + .5 * (k != "u") if t > 1 else nr)[0] == fm and over(W[k], t) > 0: fest.append([iso, name, k])
            elif T(r) != t and T(nr) != t and T(r) % 30 + 1 == t and T(nr) != T(r) and (T(nr) - T(r)) % 30 == 2 and month(nr)[0] == (fm % 12 + 1 if t == 30 else fm): fest.append([iso, name, k])
        for t, name, k in [(11, "Ekadashi", "u"), (26, "Ekadashi", "u"), (13, "Pradosh", "p"), (28, "Pradosh", "p"), (15, "Purnima", "u"), (30, "Amavasya", "u"), (19, "Sankashti Chaturthi", "moon"), (4, "Vinayaka Chaturthi", "m"), (29, "Masik Shivaratri", "n")]:
            c = [(over(days[x][3][k], t), x) for x in (i - 1, i, i + 1) if 0 <= x < len(days)]; best = max(v for v, _ in c)
            if best > 0 and [x for v, x in c if v == best][0] == i and over(W[k], t) > 0: vrat.append([iso, name, t, m, ad])
            elif best == 0 and T(r) % 30 + 1 == t and (T(nr) - T(r)) % 30 == 2: vrat.append([iso, name, t, m, ad])
    tab = [[iso, T(r), FN["nakshatra"](r), FN["yoga"](r), m, ad] for iso, r, nr, W, (m, ad) in days if iso[:4] == str(y)]
    return {"festivals": fest, "vrat": vrat, "sunrise": tab}
if __name__ == "__main__":
    cfg = json.load(open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "days.json"))); out = {}
    out["days"] = {k: day(*v) for k, v in cfg.get("days", {}).items()}
    out["moments"] = {k: moment(*v) for k, v in cfg.get("moments", {}).items()}
    if "people" in cfg:
        P = {}
        for f in ([cfg["people"]] if isinstance(cfg["people"], str) else cfg["people"]): P.update(json.load(open(os.path.join(HERE, f))))
        out["births"] = {k: birth(v) for k, v in P.items() if k != "_today"}
    if "year" in cfg:
        y = cfg["year"]; out.update(year(y))
        def scan(fn, a, b, step=1.0):
            r = []; j = a; v = fn(j)
            while j < b:
                if fn(j + step) != v:
                    lo, hi = j, j + step
                    for _ in range(25):
                        m = (lo + hi) / 2
                        if fn(m) == v: lo = m
                        else: hi = m
                    v = fn(j + step); r.append([v, loc(hi).strftime("%Y-%m-%d %H:%M")])
                j += step
            return r
        a = swe.julday(y, 1, 1, -TZ); b = swe.julday(y + 1, 1, 1, -TZ)
        out["sankranti"] = scan(FN["sunsign"], a, b)
        from transits import combust_check
        cb = {}
        for nm_ in ("jupiter", "venus"):
            v = None; cb[nm_] = []
            for i in range(-30, 400):
                d = datetime(y, 1, 1, 12) + timedelta(days=i); c = combust_check(d)[nm_ + "_combust"]
                if v is not None and c != v: cb[nm_].append([c, d.date().isoformat()])
                v = c
        out["combust"] = cb
        out["eclipses"] = sorted(MU._eclipse_dates(datetime(y, 1, 1), 365, TZ))
        ms = []; j = a - 35
        while j < b + 5:
            m = month(j); 
            if not ms or ms[-1][0] != m: ms.append([m, loc(j).date().isoformat()])
            j += 1
        out["months"] = ms
    json.dump(out, open(os.path.join(HERE, "data", (sys.argv[2] if len(sys.argv) > 2 else "calc.json")), "w"), indent=0); print({k: len(v) for k, v in out.items()})
