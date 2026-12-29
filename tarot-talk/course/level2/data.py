"""Works out every Level 2 number for the made-up people of the course with the astro engine and writes data.json.
Usage: python data.py   (needs pyswisseph)
Practice book: L2_PEOPLE=practice python data.py reads practice/people.json and writes practice/data.json and practice/charts.json (run kit/charts.py and kit/score.py on that folder first)."""
import sys, os, json
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(HERE, "../../astro-engine")
sys.path[:0] = [os.path.join(ENG, d) for d in ("engine", "rules")]
from chart import BirthData, vedic_chart, SIGNS, NAKSHATRAS
import strength as S, classical as C, vargas as V, points_more as PM, annual as A, tajika_more as TM, extra_dashas as X
import yoga_registry as Y, nakshatra_lore as N, daily as D, transits as T, jaimini as J, rare_more as R
Y._engine_yogas = lambda key: ()          # the report builder's own list is slow and repeats the rule set
OUT = os.path.join(HERE, os.environ.get("L2_PEOPLE", "")); SRC = OUT if os.environ.get("L2_PEOPLE") else os.path.join(HERE, "../basic")
B = json.load(open(os.path.join(SRC, "people.json"))); TODAY = B.pop("_today"); NOW = datetime.fromisoformat(TODAY) + timedelta(hours=12)

def one(name, t):
    y, m, d, H, M, la, lo, pl = t
    b = BirthData(y, m, d, H, M, 5.5, la, lo, place=pl); c = vedic_chart(b)
    lon = {p["name"]: p["longitude"] for p in c["planets"]}; sign = {k: int(v // 30) for k, v in lon.items()}
    asc = c["lagna"]["longitude"]; utc = datetime(y, m, d, H, M) - timedelta(hours=5.5)
    o = {"lon": {**lon, "Lagna": asc}, "retro": [p["name"] for p in c["planets"] if p["retrograde"] and p["name"] not in ("Rahu", "Ketu")]}
    L7 = {p: lon[p] for p in S.SEVEN}
    o["rel"] = S.compound_relations(L7); sb = S.shadbala(b); o["shadbala"] = sb
    o["ishta"] = C.ishta_kashta(sb); o["bhava_bala"] = C.bhava_bala(c, sb); o["rays"] = C.rashmi(c)
    import relations as RL
    asp = [(p, q) for p in lon for q in lon if p != q and p not in ("Rahu", "Ketu") and sign[q] in RL.whole_sign_aspects(p, sign[p])]
    o["avastha"] = C.avasthas(c, asp)
    o["vargas"] = V.all_vargas({**lon, "Lagna": asc}); o["vimshopaka"] = V.vimshopaka(L7); o["vargottama"] = V.vargottama_count(lon)
    o["good_vargas"] = {p: N.good_vargas(p, lon[p]) for p in S.SEVEN}
    o["arudha"] = {f"A{h}": J.arudha((int(asc // 30) + h - 1) % 12, sign, lon) + 1 for h in range(1, 13)}
    o["arudha_lord"] = {f"A{h}": J.sign_lord_jaimini((int(asc // 30) + h - 1) % 12, sign, lon) for h in range(1, 13)}
    o["special"] = C.special_lagnas(b); o["special2"] = PM.special(b); o["upagraha"] = C.upagrahas(b, c); o["upa_time"] = PM.time_upagrahas(b); o["points"] = Y.points(b)
    av = S.ashtakavarga(sign | {"Lagna": int(asc // 30)}); o["av"] = av
    bav = av.get("bav") or av.get("bhinna"); o["avkeys"] = list(av)
    try: o["pinda"] = C.av_pinda(bav, sign)
    except Exception as e: o["pinda"] = repr(e)
    o["prastara"] = R.prastara(b)
    o["sav_read"] = [N.sav_trikona(c), N.sav_wealth_balance(c), N.sav_income_house(c)]
    o["nabhasa"] = C.nabhasa_yogas(c); o["moonsun"] = C.moon_sun_yogas(c)
    r = Y.register(b, TODAY); o["yogas"] = r
    o["wellbeing"] = {h: N.house_wellbeing(c, h) for h in range(1, 13)}
    o["sudarshana"] = C.sudarshana(c, NOW.year - y - ((NOW.month, NOW.day) < (m, d)))
    o["dasha5"] = D.dasha_at(lon["Moon"], utc, NOW - timedelta(hours=5.5))
    o["vim"] = c["vimshottari"]
    o["yogini"] = A.yogini_dasha(lon["Moon"], utc, TODAY); o["ashtottari"] = A.ashtottari(c, utc, TODAY)
    lagna_i = int(asc // 30); house = {p: (x - lagna_i) % 12 + 1 for p, x in sign.items()}
    o["conditions"] = X.conditions({"lagna_lon": asc, "lons": lon, "lord_house": house, "day_birth": sb["is_day_birth"], "shukla": (lon["Moon"] - lon["Sun"]) % 360 < 180})
    o["cond_dashas"] = {n: X.conditional_dasha(n, lon["Moon"], utc, NOW) for n, ok in o["conditions"].items() if ok}
    o["chalit"] = {p: int(((lon[p] - asc + 15) % 360) // 30) + 1 for p in lon}
    o["kala"] = X.kalachakra(lon["Moon"], utc, NOW)
    o["taras"] = N.navatara(int(lon["Moon"] // (360 / 27)) + 1); o["stars"] = N.special_nakshatras(int(lon["Moon"] // (360 / 27)) + 1)
    yr = NOW.year if (NOW.month, NOW.day) >= (m, d) else NOW.year - 1
    o["year"] = A.year_view(b, yr); o["tajika"] = TM.tajika_more(b, yr, way="engine")   # the printed course uses natural friendships
    vc = A.varshaphal(b, yr)["_chart"]; o["year_lon"] = {**{p["name"]: p["longitude"] for p in vc["planets"]}, "Lagna": vc["lagna"]["longitude"]}
    # Tajika exaltation strength is counted from the exact exaltation degree (rare_more.tajika_balas counts from the start of the sign)
    pv = o["tajika"]["balas"]["pancha_vargiya"]
    for p, v in pv.items():
        u = 20 * (180 - abs((o["year_lon"][p] - S.DEEP_EXALT[p] + 180) % 360 - 180)) / 180
        v["total"] = round(v["total"] - v["uchcha"] + u, 2); v["uchcha"] = round(u, 2); v["vimshopaka_of_20"] = round(v["total"] / 4, 2)
    _vl = int(o["year_lon"]["Lagna"] // 30)
    _ok = [p for p in o["year"]["year_lord_candidates"].values() if (_vl - int(o["year_lon"][p] // 30)) % 12 + 1 not in (2, 6, 8, 12)]
    o["year_lord_book"] = max(_ok or o["year"]["year_lord_candidates"].values(), key=lambda p: pv[p]["vimshopaka_of_20"])
    o["year_retro"] = [p["name"] for p in vc["planets"] if p["retrograde"] and p["name"] not in ("Rahu", "Ketu")]
    o["kakshya"] = PM.kakshya(b, NOW); o["latta"] = PM.latta(b, NOW); o["double"] = T.double_transit(c, NOW)
    o["eclipses"] = T.eclipses_on_natal(c, NOW, months=24); o["murti"] = {n: PM.murti(b, datetime.fromisoformat(w[:10])) for n, w in SKY["murti_dates"].items()}
    o["personal"] = {k: v for k, v in D.personal_day(b, NOW.replace(hour=0), 28.6139, 77.2090).items()}
    return o

def chart_of(lon, lagna):          # the small form that the builder draws
    li = int(lagna // 30)
    return {"lagna": {"sign": SIGNS[li]}, "planets": [{"name": p, "house": (int(x // 30) - li) % 12 + 1} for p, x in lon.items() if p != "Lagna"]}
def signs_chart(d):                # {"Lagna": "Leo", "Sun": "Aries"}
    return chart_of({p: SIGNS.index(x) * 30 for p, x in d.items()}, SIGNS.index(d["Lagna"]) * 30)

def sky():
    """slow planets for the next years, their sign changes and stations, and eclipses"""
    ev = T.ingress_and_stations(NOW, days=365 * 8); keep = [e for e in ev if e["planet"] in ("Jupiter", "Saturn", "Rahu")]
    now = {p: v[0] for p, v in T.L(T._jd(NOW)).items()}
    first = {}
    for e in keep:
        if e["event"].startswith("enters") and e["planet"] not in first: first[e["planet"]] = e["when"]
    return {"now": now, "events": keep, "fast": [e for e in ev if e["when"] < "2027-07"], "murti_dates": first}
SKY = sky()
if __name__ == "__main__":
    from multiprocessing import Pool
    names = sys.argv[1:] or list(B)
    with Pool() as pool: out = dict(zip(names, pool.starmap(one, [(k, B[k]) for k in names], chunksize=1)))
    base = json.load(open(os.path.join(SRC, "charts.json"))); ch = dict(base)
    for k, o in out.items():
        for v in V.VARGA_FN: ch[f"{k}_{v}"] = signs_chart({p: o["vargas"][p][v] for p in o["vargas"]})
        ch[f"{k}_year"] = chart_of(o["year_lon"], o["year_lon"]["Lagna"])
        ch[f"{k}_moon"] = chart_of(o["lon"], o["lon"]["Moon"]); ch[f"{k}_sun"] = chart_of(o["lon"], o["lon"]["Sun"])
        c = chart_of(o["lon"], o["lon"]["Lagna"]); [p.update(house=o["chalit"][p["name"]]) for p in c["planets"]]; ch[f"{k}_chalit"] = c
        ch[f"{k}_transit"] = chart_of(SKY["now"], o["lon"]["Lagna"])
    json.dump(ch, open(os.path.join(OUT, "charts.json"), "w"), indent=0)
    out["_sky"] = SKY
    pairs = os.path.join(SRC, "couples.json")
    if os.path.exists(pairs):          # practice couples, first the groom and then the bride
        import matching as MT
        out["_match"] = {f"{a}_{b}": MT.ashtakoota(out[a]["lon"]["Moon"], out[b]["lon"]["Moon"]) for a, b in json.load(open(pairs))}
    json.dump(out, open(os.path.join(OUT, "data.json"), "w"), default=str); print(len(out))
