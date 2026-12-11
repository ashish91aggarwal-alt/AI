"""Coverage matrix: the full list of chart facts a reading must look at, so nothing is skipped.

Why: readings drifted toward the planets discussed in the chat (anchoring). The fix is mechanical:
the engine lists EVERY fact for the question's domain from the chart itself, the report declares which
fact ids it used (or checked and found no effect, with a reason), and the gate fails on any fact left out.

Usage:
  items = coverage(b, domain="career", start=2027, end=2076)
  missing = check(items, used_ids)          # ids the reading never touched
"""
from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from chart import BirthData, vedic_chart, kp_chart, SIGNS, SIGN_LORD
from analysis import analyse
from vargas import all_vargas
from jaimini import jaimini

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
# houses each domain must read (BPHS / Phaladeepika practice); every planet is always read for every domain
DOMAIN_HOUSES = {"career": [1, 2, 3, 6, 7, 10, 11, 12], "money": [1, 2, 5, 8, 9, 11, 12], "marriage": [1, 2, 5, 7, 8, 11, 12],
                 "property": [1, 2, 4, 11, 12], "health": [1, 6, 8, 12], "children": [1, 5, 9, 11]}
KP_CUSPS = {"career": [2, 6, 7, 10, 11], "money": [2, 6, 11], "marriage": [2, 7, 11], "property": [4, 11, 12],
            "health": [1, 6, 8, 12], "children": [2, 5, 11]}


def coverage(b: BirthData, domain: str = "career", start: int = 2027, end: int = 2076) -> list[dict]:
    on = f"{start}-01-01"
    r = analyse(b, on)
    v = vedic_chart(b)
    P = {p["name"]: p for p in v["planets"]}
    asc = SIGNS.index(v["lagna"]["sign"])
    lons = {n: P[n]["longitude"] for n in P}; lons["Asc"] = v["lagna"]["longitude"]
    va = all_vargas(lons)
    items = []
    add = lambda i, what, layer: items.append({"id": i, "what": what, "layer": layer})
    for p in PLANETS:
        a = r["planets"][p]
        add(f"{p}.sign", f"{p} in {P[p]['sign']} ({a.get('dignity') or 'no special dignity'})", "planet")
        add(f"{p}.house", f"{p} in house {P[p]['house']}", "planet")
        if a.get("owns"):
            add(f"{p}.owns", f"{p} rules houses {a['owns']}", "planet")
        add(f"{p}.nakshatra", f"{p} in {P[p]['nakshatra']} (lord {P[p]['nak_lord']}): gives results of {P[p]['nak_lord']}", "planet")
        add(f"{p}.strength", f"{p} six-fold strength {a.get('S', 0):.2f}" + (" (combust)" if "combust" in a.get("strength_notes", []) else ""), "planet")
        add(f"{p}.role", f"{p} functional role for this lagna: {a['role']}", "planet")
        add(f"{p}.d9", f"{p} in navamsa {P[p]['navamsa']}", "varga")
        add(f"{p}.d10", f"{p} in D10 {va[p]['D10']}", "varga")
        conj = [q for q in PLANETS if q != p and P[q]["house"] == P[p]["house"]]
        if conj:
            add(f"{p}.conj", f"{p} sits with {', '.join(conj)}", "planet")
        if a.get("retrograde"):
            add(f"{p}.retro", f"{p} retrograde", "planet")
    for h in DOMAIN_HOUSES.get(domain, range(1, 13)):
        s = (asc + h - 1) % 12
        lord = SIGN_LORD[s]
        occ = [q for q in PLANETS if P[q]["house"] == h]
        add(f"H{h}.lord", f"House {h} ({SIGNS[s]}): lord {lord} in house {P[lord]['house']}", "house")
        add(f"H{h}.occupants", f"House {h} occupants: {', '.join(occ) or 'none'}", "house")
        add(f"H{h}.aspects", f"Aspects received by house {h}", "house")
        add(f"H{h}.sav", f"Ashtakavarga points of house {h}: {r['ashtakavarga']['sav'][s]}", "house")
    from yoga_registry import register
    reg = register(b, on)
    for i, y in enumerate(reg["present"]):
        add(f"yoga.{y['name']}" + (f".{i}" if sum(z["name"] == y["name"] for z in reg["present"]) > 1 else ""),
            f"Yoga: {y['name']} ({', '.join(y.get('members') or []) or 'chart pattern'}): {y['why'][:90]}", "yoga")
    add("yoga.checked_absent", f"{len(reg['absent'])} more named yogas checked and not formed (say so if a client asks about one)", "yoga")
    from yoga_catalogue import catalogue
    cat = catalogue()
    add("yoga.catalogue", f"Outside checklist of {len(cat['rows'])} named yogas and factors: {cat['counts']}. Not built (say so if asked): "
        + (", ".join(cat["not_built"][:40]) or "none") + ". Waiting for a source: " + ", ".join(cat.get("waiting", {})), "yoga")
    for k, x in reg["points"].items():
        add(f"point.{k}", f"{k}: {x}", "planet")
    for k, what in (("avasthas", "planet states (baladi, jagradadi, deeptadi)"), ("upagrahas", "Gulika / Mandi and other sub-planets"),
                    ("special_lagnas", "Hora, Ghati, Bhava, Indu lagna"), ("bhava_bala", "strength of each house"),
                    ("ishta_kashta", "good vs hard result share of each planet"), ("pushkara", "pushkara navamsa / degree"),
                    ("inauspicious_birth", "gandanta, amavasya and other birth notes"), ("sudarshana", "Sudarshana chakra (lagna, Moon, Sun together)"),
                    ("other_dashas", "Ashtottari, Kalachakra, Narayana, Dwisaptati, Shodashottari (applicability first)"),
                    ("argala", "argala (intervention) on the key houses"), ("panchang_birth", "birth tithi, vara, nakshatra, yoga, karana"),
                    ("rare_sign_dashas", "Kendradi, Yogardha, Mandooka, Trikona, Drig, Sudasha, Varnada, Padanadhamsa, Brahma, Chakra dashas (running sign)"),
                    ("rare_planet_dashas", "Tara, Moola, Kala dashas (running planet)"),
                    ("sarvatobhadra", "Sarvatobhadra chakra: vedha on the birth star"), ("dagdha", "Dagdha signs and nakshatra of the birth tithi/day"),
                    ("tajika_balas", "Harsha, Pancha-vargeeya, Dwadasha-vargeeya bala"), ("prastara_av", "Prastara Ashtakavarga (who gave each bindu)")):
        add(f"factor.{k}", what, "classical")
    j = jaimini(v, b.utc(), on)
    add("jaimini.amk", "Jaimini career indicator (Amatyakaraka)", "jaimini")
    add("jaimini.karakamsa", f"Karakamsa {j['karakamsa']}", "jaimini")
    add("jaimini.A10", f"Arudha of the 10th: {j['arudha_padas']['A10']['sign']}", "jaimini")
    add("jaimini.AL", f"Arudha lagna: {j['arudha_padas']['AL']['sign']}", "jaimini")
    add("jaimini.chara", "Chara dasha over the window", "timing")
    add("moon.10th", "10th house counted from the Moon", "house")
    add("d10.lagna_lord", "D10 lagna and its lord", "varga")
    kp = kp_chart(b)
    for c in kp["cusps"]:
        if c["cusp"] in KP_CUSPS.get(domain, []):
            add(f"kp.cusp{c['cusp']}", f"KP cusp {c['cusp']} sub-lord {c['sub_lord']}", "kp")
    add("kp.placidus_houses", "KP house positions (Placidus), not whole-sign", "kp")
    # added after the GPT audit 2026-12-11: dispositor loops, other arudhas, time-sensitive vargas, lunar phase
    disp = {q: SIGN_LORD[SIGNS.index(P[q]["sign"])] for q in PLANETS if q not in ("Rahu", "Ketu")}
    loops = set()
    for q in disp:
        seen, x = [], q
        while x not in seen and x in disp: seen.append(x); x = disp[x]
        cyc = seen[seen.index(x):] if x in seen else []
        if len(cyc) > 1:
            k = cyc.index(min(cyc)); loops.add(" -> ".join(cyc[k:] + cyc[:k]))
    for lp in sorted(loops) or ["none"]:
        add("dispositor.loop", f"Sign-dispositor loop: {lp} (read these planets as one system)", "planet")
    for k in ("A2", "A11"):
        add(f"jaimini.{k}", f"Arudha {k}: {j['arudha_padas'][k]['sign']} (what sits there)", "jaimini")
    def _lag(mm):
        import dataclasses, datetime as _dt
        t = _dt.datetime(b.year, b.month, b.day, b.hour, b.minute) + _dt.timedelta(minutes=mm)
        bb = dataclasses.replace(b, year=t.year, month=t.month, day=t.day, hour=t.hour, minute=t.minute)
        vv = vedic_chart(bb); return {k: all_vargas({"L": vv["lagna"]["longitude"]})["L"][k] for k in ("D4", "D9", "D10")}
    base, flips = _lag(0), []
    for mm in (-5, -3, 3, 5):
        alt = _lag(mm)
        flips += [f"{k} {base[k]}->{alt[k]} at {mm:+d} min" for k in base if alt[k] != base[k]]
    add("birthtime.varga_lagnas", "Varga lagnas within +-5 min: " + ("; ".join(flips) or "stable") + " (if they flip, read both versions)", "varga")
    add("moon.phase", "Moon phase (waxing/waning, distance from Sun) for Moon strength", "planet")
    add("badhaka", "Badhaka house and lord for this lagna", "house")
    for k in ("A6", "A7", "A8", "A12"):
        add(f"jaimini.{k}", f"Arudha {k}: {j['arudha_padas'][k]['sign']} (and which chara dasha period activates it)", "jaimini")
    add("jaimini.UL", f"Upapada: {j['upapada']['sign']}", "jaimini")
    for t in ("vimshottari.md", "vimshottari.ad", "vimshottari.pd", "yogini", "yogini.named_period", "transit.saturn", "transit.jupiter", "transit.rahu_ketu",
              "transit.saturn_from_moon_4_8 (kantaka, ashtama)", "transit.jupiter_from_moon", "transit.nodes_over_natal_planets",
              "transit.exact_dates (sign changes in the window)", "sade_sati.full_span", "saturn_return", "varshaphal"):
        add(t, t.replace(".", " ").replace("_", " "), "timing")
    for t in ("lal_kitab.placements", "lal_kitab.35yr_cycle", "numerology.mulank", "numerology.bhagyank", "numerology.personal_year"):
        add(t, t.replace(".", " ").replace("_", " "), "other_system")
    for t in ("practical.age", "practical.capital_debt", "practical.time_to_income", "practical.existing_skills", "practical.market_facts"):
        add(t, t.replace(".", " ").replace("_", " "), "real_life")
    return items


# ---- situation layer: intake facts switch on fixed report sections, whatever was said in chat
SITUATION = {
 "debt": ["debt.cheques_given (Sec 138 risk)", "debt.days_overdue (drives OTS %)", "debt.credit_report (CIBIL settled vs closed)", "debt.app_lenders (RBI directory)", "debt.recovery_rules", "debt.supplier_credit (MSME 45-day rule)", "debt.clearance_horizon (full payoff year)", "debt.list (each lender, amount, rate, EMI, overdue?)", "debt.order (costliest / most dangerous first)", "debt.settlement (OTS, restructuring, informal lenders)",
          "debt.timing (months to open lender talks, from chart + muhurta)", "debt.no_new_borrowing", "debt.family_money (spouse savings plan)", "debt.legal_rights (RBI rules, recovery agent conduct)", "debt.free_help (bank FLC)", "debt.legal_deadlines_first (Sec 138 notice 30 days, pay 15 days; astro dates never delay a legal step)", "debt.settlement_terms_in_writing (amount, instalments, default clause, NOC, bureau status)", "debt.cooling_period (RBI compromise settlements)", "debt.cash_model (13-week cash flow, payoff maths per lender)"],
 "stock": ["stock.gst_itc_on_closing", "stock.recovery_rate (realistic %)", "stock.count (what, how much, cost, age)", "stock.clearance (buyers, bundles, stock-lot)", "stock.cash_timeline", "stock.stop_buying"],
 "business_failing": ["business.wind_down_or_fix", "business.returns_and_credit", "business.gst_and_dues", "business.tax_loss_carry_forward"],
 "partner_history": ["partners.rule", "partners.relatives", "partners.dissolution_deed_and_notice"],
 "family": ["family.spouse_income_and_risk", "family.child_costs", "family.household_budget", "family.insurance_and_emergency_fund", "family.no_guarantees", "family.spouse_view (her own goals and consent)", "family.wills_nominations"],
 "career_change": ["career.job_vs_business_gates (cash gates, not a year)", "career.employer_side_work_clause", "career.salary_reality (real offers)", "career.licences (RERA agent, GST practitioner Rule 83, CA-only work)", "career.tax_route (salary vs 44ADA/44AD presumptive)", "career.industry_model_not_industry (stock/credit model vs the industry)", "career.options_ranked", "career.first_90_days", "career.job_vs_business_by_period", "career.skills_to_learn"],
 "age": ["life.phases_by_age", "life.health_care_note (care only, no prediction)"],
 "money_plan": ["money.equity_vs_trading (long-term diversified investing is not share trading)", "money.inflation_real_rupees", "money.emergency_fund_vs_debt_order", "money.insurance_details (exclusions, waiting periods, parents)"],
 "location": ["local.market_facts (city rules, registrations, prices)"],
}

def situation_items(profile: dict) -> list[dict]:
    on = [k for k in SITUATION if profile.get(k)]
    return [{"id": "situation." + x.split(" ")[0], "what": x, "layer": "situation"} for k in on for x in SITUATION[k]]


def check(items: list[dict], used: dict[str, str]) -> list[dict]:
    """used: id -> 'used' or 'no effect: <reason>'. Returns items left out (the gate fails if any)."""
    miss = []
    for it in items:
        k = it["id"]
        hit = used.get(k) or next((v for u, v in used.items() if u.endswith(".*") and k.startswith(u[:-1])), None)
        if not hit or (hit.startswith("no effect") and ":" not in hit):
            miss.append(it)
    return miss


if __name__ == "__main__":
    import json
    b = BirthData(*map(int, sys.argv[1].split("-")), *map(int, sys.argv[2].split(":")), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]))
    print(json.dumps(coverage(b, sys.argv[6] if len(sys.argv) > 6 else "career"), indent=1))
