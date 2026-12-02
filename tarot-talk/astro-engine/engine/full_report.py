"""One consultation report, life -> year -> month -> day -> moment.
Hindi + English. Usage:
  python3 full_report.py  (sample chart)
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
from analysis import analyse
from chart import BirthData
from vargas import vimshopaka, all_vargas
from strength import shadbala, SEVEN
import classical as C
from jaimini import jaimini
from annual import yogini_dasha, year_view
from transits import over_natal, double_transit, ingress_and_stations, eclipses_on_natal, vrat_days
from kp import judge_all
from muhurta import remedy_timing
from daily_report import daily_report
from daily import moment
from texts import text_for, client_text, PH8_NOTES, conj_text, dasha_text, PH20_RULES
from annual import ashtottari
from classical import bhava_bala
import notes_layer as NL
from report import report as base_report


def full_report(b: BirthData, today: datetime, lat=None, lon=None, tz=5.5) -> str:
    lat = b.lat if lat is None else lat
    lon = b.lon if lon is None else lon
    on = today.date().isoformat()
    r = analyse(b, on)
    v = r["chart"]
    lons = {p["name"]: p["longitude"] for p in v["planets"]}
    age = today.year - b.year - ((today.month, today.day) < (b.month, b.day))
    L = [base_report(b, on), ""]
    w = L.append

    w("6. DEEPER NATAL LAYERS / गहन विश्लेषण")
    vs = vimshopaka({p: lons[p] for p in SEVEN})
    w("  Vimshopaka (out of 20, 16 vargas): " +
      ", ".join(f"{p} {x['score_of_20']}" for p, x in sorted(vs.items(), key=lambda x: -x[1]['score_of_20'])))
    ik = C.ishta_kashta(shadbala(b))
    w("  Ishta vs Kashta: " + ", ".join(f"{p} {x['net']:+.0f}" for p, x in ik.items()))
    asp = {(e["a"], e["b"]) for e in r["relations"]["edges"] if e["type"] == "aspect"}
    av = C.avasthas(v, asp)
    w("  Planet states: " + "; ".join(f"{p} {x['baladi']['state']}/{x['jagradadi']['state'].split()[0]}"
                                      for p, x in av.items()))
    up = C.upagrahas(b, v)
    w(f"  Gulika in house {up['Gulika']['house']} ({up['Gulika']['sign']})")
    sl = C.special_lagnas(b)
    w(f"  Hora lagna {sl['hora_lagna']['sign']} (wealth), Ghati lagna {sl['ghati_lagna']['sign']} (status)")
    eg = C.elements_gunas(v)
    w(f"  Elements: strongest {eg['dominant']}, weakest {eg['weakest']}; gunas {eg['gunas']}")
    ys = C.nabhasa_yogas(v) + C.moon_sun_yogas(v) + C.wealth_ascetic_yogas(v, r["planets"])
    if ys:
        w("  More yogas: " + "; ".join(f"{y['yoga']} ({y['why']})" for y in ys))
    lv = C.livelihood(v, r["planets"])
    w(f"  Work direction / आजीविका: {lv['main_indication']} (via {lv['navamsa_dispositor_of_10th_lord']})")
    ba = C.body_areas(v, r["houses"], r["planets"])
    w("  Body areas to look after / स्वास्थ्य ध्यान: " +
      ", ".join(f"{x['area']} / {x['area_hi']}" for x in ba["look_after"]) + " (check-ups, not diagnosis)")
    ib = C.inauspicious_birth(b, v)
    for x in ib:
        w(f"  Birth condition: {x['condition']} ({x['source']}) -> {x['remedy']}")
    mt = C.maturity(age)
    if mt["next"]:
        w(f"  Next planet to mature: {mt['next']['planet']} at age {mt['next']['age']}")
    w("  Classical hints (consultant only, weigh before saying):")
    for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        t = text_for(p, r["planets"][p]["house"])
        if t:
            w(f"   - {p} in H{r['planets'][p]['house']}: {client_text(t['gist'])} [{t['verse']}]")
    P_sign = {p: int(lons[p] // 30) for p in SEVEN}
    done = set()
    for a in SEVEN:
        for c in SEVEN:
            if a < c and P_sign[a] == P_sign[c] and (a, c) not in done:
                ct = conj_text(a, c)
                if ct and not ct["internal_only"]:
                    w(f"   - {a}+{c} together: {ct['gist']} [{ct['verse']}]")
                done.add((a, c))
    md_lord = r["dasha"][0]["md"] if r["dasha"] else None
    if md_lord and md_lord in SEVEN:
        strong = r["planets"][md_lord]["E"] > 0
        for hh in r["planets"][md_lord]["owns"]:
            dt_ = dasha_text(hh, strong)
            w(f"   - Running {md_lord} period as lord of H{hh}: {client_text(dt_['gist'])} [{dt_['verse']}]")
    bb = bhava_bala(v, shadbala(b), r["relations"]["edges"])
    w("  House strength (bhava bala, rupas): " + ", ".join(f"H{h} {x['rupas']}" for h, x in bb["houses"].items()))
    sign_of_all = {p["name"]: int(p["longitude"] // 30) for p in v["planets"]}
    asc_i = sign_of_all and __import__("chart").SIGNS.index(v["lagna"]["sign"])
    kb = NL.karaka_bindus(r["ashtakavarga"]["bav"], sign_of_all)
    w("  Life areas by Ashtakavarga (karaka bindus): " +
      ", ".join(f"{x['matter']} {x['bindus']} ({x['reading']})" for x in kb.values()))
    sf = NL.sav_flow(r["ashtakavarga"]["sav"], asc_i)
    w(f"  Effort-to-gain flow: effort>luck {sf['effort_over_luck(10>9)']}, gains>effort "
      f"{sf['gains_over_effort(11>10)']}, income>spend {sf['income_over_spend(12<11)']} {sf['values']}")
    gm = NL.good_months(r["ashtakavarga"]["bav"])
    w(f"  Best solar months to start big things: Sun in {', '.join(gm['best_sun_signs'])}")
    ss = NL.study_subject(r["planets"], asc_i)
    w(f"  Study fields / पढ़ाई: {ss['fields']} (via {ss['stronger']})")
    bk = NL.bija_kshetra(lons)
    w(f"  Child capacity (consultant only): bija {'favourable' if bk['bija_sphuta']['favourable'] else 'needs support'}, "
      f"kshetra {'favourable' if bk['kshetra_sphuta']['favourable'] else 'needs support'} [{bk['source']}]")
    sp = NL.sensitive_points(v)
    w(f"  Health-care timing points: 22nd drekkana lord {sp['22nd_drekkana_lord']}, 64th navamsa {sp['64th_navamsa_from_moon']}")
    bh = NL.badhaka_lord(asc_i)
    w(f"  Badhaka (obstruction) lord: {bh[1]} (house {bh[0]})")
    nb = [f"{p}: {', '.join(d['neecha_bhanga'])}" for p, d in r["planets"].items() if d.get("neecha_bhanga")]
    if nb:
        w("  Debility cancelled: " + "; ".join(nb))
    from daily import limbs
    bl = limbs(b.jd_ut())
    wd_birth = int(__import__("strength")._sun_events(b)[0] + b.tz_hours / 24 + 1.5) % 7
    by = NL.panchang_yogas(wd_birth, lons["Moon"], lons["Sun"], bl["tithi_no"])
    w("  Birth panchang yogas: " + ", ".join(y["yoga"] for y in by))
    rin = NL.lk_rin(r["planets"])
    for x in rin:
        w(f"  Lal Kitab {x['rin']} / {x['rin_hi']} ({', '.join(x['planets'])}; {x['agreement']}): {x['remedy']}")
    w("")
    j = jaimini(v, b.utc(), on)
    w("7. JAIMINI / जैमिनी")
    w("  " + ", ".join(f"{k['karaka']}={k['planet']}" for k in j["chara_karakas"]))
    w(f"  Karakamsa {j['karakamsa']}; Arudha lagna {j['arudha_padas']['AL']['sign']} "
      f"(house {j['arudha_padas']['AL']['house_from_lagna']}); Upapada {j['upapada']['sign']}")
    if j["chara_dasha_now"]:
        c = j["chara_dasha_now"]
        w(f"  Chara dasha now: {c['sign']} ({c['start']} to {c['end']})")
    w(f"  Soul theme (Atmakaraka {j['atmakaraka']}): {NL.AK_THEME.get(j['atmakaraka'], '')}")
    for a_ in NL.karaka_alerts(j["chara_karakas"], sign_of_all):
        w(f"  {a_}")
    yd = yogini_dasha(lons["Moon"], b.utc(), on)
    if yd["now"]:
        w(f"  Yogini dasha now: {yd['now']['yogini']} / {yd['now']['yogini_hi']} ({yd['now']['lord']}) "
          f"to {yd['now']['end']}")
    at = ashtottari(v, b.utc(), on)
    if at["applies_to_this_chart"] and at["now"]:
        w(f"  Ashtottari dasha (applies to this chart): {at['now']['lord']} to {at['now']['end']}")
    w("")
    w("8. KP EVENT PROMISES / KP निर्णय")
    kp = judge_all(b, on)
    for e, x in kp["events"].items():
        w(f"  {e} / {x['event_hi']}: {x['verdict']} (sub lord {x['cusp_sub_lord']})"
          + ("  * active in running dasha" if x["active_now"] else ""))
    w("")
    yr = today.year if (today.month, today.day) >= (b.month, b.day) else today.year - 1
    yv = year_view(b, yr)
    w(f"9. THIS YEAR / वर्षफल (from {yv['return_moment_local']})")
    w(f"  Varsha lagna {yv['varsha_lagna']}; Muntha in house {yv['muntha_house']} -> {yv['muntha_reading']}; "
      f"year lord {yv['year_lord']}")
    md = next((m for m in yv["mudda_dasha"] if m["start"] <= on < m["end"]), None)
    if md:
        w(f"  Mudda dasha now: {md['lord']} till {md['end']}")
    w("  Sahams: " + ", ".join(f"{k} H{x['house']}" for k, x in yv["sahams"].items()))
    for ty in yv["tajika_yogas"]:
        w(f"  Tajika {ty['yoga']} {ty['between']} for house {ty['house_matter']}: {ty['meaning']}")
    w("")
    w("10. TRANSITS & COMING EVENTS / गोचर")
    on_n = over_natal(v, today)
    if on_n:
        w("  Slow planets on natal points: " + ", ".join(f"{x['transit']} on {x['over']} ({x['orb']}°)" for x in on_n))
    dt = double_transit(v, today)
    w(f"  Jupiter + Saturn both touching houses: {dt}")
    for e in NL.double_transit_events(dt):
        w(f"   -> house {e['house']} switched on: {e['event']} (if the birth chart promises it)")
    for x in ingress_and_stations(today, 45)[:6]:
        w(f"  {x['when']}: {x['planet']} {x['event']}")
    for e in eclipses_on_natal(v, today, 12):
        w(f"  Eclipse {e['date']} ({e['kind']}) in {e['sign']}"
          + (f" touches natal {', '.join(e['touches_natal'])}" if e["touches_natal"] else ""))
    vd = vrat_days(today.year, today.month, lat, lon)
    w("  Vrat days this month: " + ", ".join(f"{x['date'][-2:]} {x['vrat']}" for x in vd))
    w("")
    w("11. WHEN TO START THE TOP REMEDY / उपाय कब शुरू करें")
    top = r["remedies"]["ranked"][0] if r["remedies"]["ranked"] else None
    if top:
        rt = remedy_timing(b, top["planet"], today, 30, lat, lon, tz)
        w(f"  {top['planet']} {top['kind']}: {rt.get('date')} {rt.get('time', '')} - {rt['why']}")
    w("")
    w("12. " + daily_report(b, today, lat, lon, tz).replace("\n", "\n    "))
    w("")
    m = moment(b, today, lat, lon, tz)
    w(f"13. RIGHT NOW ({m['when']}) / अभी")
    w(f"  Rising sign {m['rising_sign']} / {m['rising_sign_hi']} (your house {m['rising_is_house_from_natal_lagna']}); "
      f"hora {m['hora']['lord'] if m['hora'] else '-'}; choghadiya "
      f"{m['choghadiya']['name'] if m['choghadiya'] else '-'}; "
      f"{'IN Rahu kaal' if m['in_rahu_kaal'] else 'not Rahu kaal'}; prana dasha {m['prana_dasha']}")
    w(f"  KP ruling planets: {', '.join(m['kp_ruling_planets'].values())}")
    w("")
    w("Notes: " + " ".join(PH8_NOTES))
    return "\n".join(L)


if __name__ == "__main__":
    b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090)
    print(full_report(b, datetime(2026, 12, 2, 12, 0)))
