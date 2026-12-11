"""
Weighted, explainable reading of a chart.

Pipeline (each step keeps its working so any answer can be traced):
  1. functional nature F per planet  (BPHS 34 table, derived rules for gaps)
  2. strength S per planet            (Shadbala ratio, combustion)
  3. net effect E = F x S
  4. house scores                     (lord, occupants, aspects, SAV, karaka)
  5. yogas with cancellations         (scaled by participants' strength)
  6. dasha scoring                    (MD/AD lords, their mutual position)
  7. remedies                         (safety gates first, then ranked)
"""
from __future__ import annotations

import os
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
sys.path.insert(0, os.path.dirname(__file__))

from chart import (BirthData, vedic_chart, current_dasha, SIGNS, SIGN_LORD,
                   OWN, PLANETS, PLANETS_HI)
from strength import shadbala, ashtakavarga, SEVEN, compound_relations
import relations as REL
import notes_layer as NL
import weights as W
from bphs34 import TABLE as BPHS34
from remedies import (PLANET_REMEDIES, KIND_INFO, LK_EFFECT, LAL_KITAB_RULES,
                      UNIVERSAL_CAUTIONS)

NAT_BENEFIC = {"Jupiter", "Venus"}          # Moon/Mercury handled below
NAT_MALEFIC = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
KENDRA, KONA, DUSTHANA = {1, 4, 7, 10}, {1, 5, 9}, {6, 8, 12}
TRISHADAYA, UPACHAYA = {3, 6, 11}, {3, 6, 10, 11}
KARAKA = {1: "Sun", 2: "Jupiter", 3: "Mars", 4: "Moon", 5: "Jupiter",
          6: "Mars", 7: "Venus", 8: "Saturn", 9: "Jupiter", 10: "Sun",
          11: "Jupiter", 12: "Saturn"}
HOUSE_MEANING = {
    1: ("self, body, health, overall life", "स्वयं, शरीर, स्वास्थ्य"),
    2: ("wealth, family, speech, food", "धन, परिवार, वाणी"),
    3: ("courage, siblings, effort, short travel", "पराक्रम, भाई-बहन"),
    4: ("mother, home, property, vehicles, peace", "माता, घर, संपत्ति, सुख"),
    5: ("children, intellect, creativity, past merit", "संतान, बुद्धि, पूर्व पुण्य"),
    6: ("enemies, debts, illness, service, competition", "शत्रु, ऋण, रोग, प्रतियोगिता"),
    7: ("marriage, partners, business partners", "विवाह, साझेदार"),
    8: ("longevity, sudden events, hidden matters", "आयु, आकस्मिक घटनाएँ, गुप्त बातें"),
    9: ("fortune, father, dharma, guru, long travel", "भाग्य, पिता, धर्म, गुरु"),
    10: ("career, status, actions", "कर्म, करियर, प्रतिष्ठा"),
    11: ("gains, income, elder siblings, wishes", "लाभ, आय, इच्छापूर्ति"),
    12: ("expenses, losses, foreign lands, moksha", "व्यय, विदेश, मोक्ष"),
}


def aspects_of(planet: str, from_sign: int) -> set[int]:
    """Graha drishti by whole sign (BPHS ch. 26). Nodes 5/9: common
    practice, texts differ."""
    offs = {7}
    offs |= {"Mars": {4, 8}, "Jupiter": {5, 9}, "Saturn": {3, 10},
             "Rahu": {5, 9}, "Ketu": {5, 9}}.get(planet, set())
    return {(from_sign + o - 1) % 12 for o in offs}


def owned_houses(planet, asc_sign):
    return sorted(((s - asc_sign) % 12) + 1 for s in OWN.get(planet, []))


# ---------------------------------------------------------------- step 1
def derived_F(planet, houses):
    """BPHS 34.2-7 general rules (used when the lagna table is silent)."""
    nat_ben = planet in ("Jupiter", "Venus", "Mercury", "Moon")
    parts = []
    if any(h1 in KENDRA and h2 in KONA and h1 != h2
           for h1 in houses for h2 in houses):
        return W.DERIVED["kendra_and_kona"], ["owns kendra + kona"]
    score = 0.0
    for h in houses:
        if h == 1:
            score += W.DERIVED["lagna_lord"]; parts.append("lagna lord")
        elif h in (5, 9):
            score += W.DERIVED["kona_lord"]; parts.append(f"{h}th lord (kona)")
        elif h in (4, 7, 10):
            v = W.DERIVED["kendra_lord_natural_benefic" if nat_ben
                          else "kendra_lord_natural_malefic"]
            score += v; parts.append(f"{h}th lord (kendra)")
        elif h in TRISHADAYA:
            score += W.DERIVED["trishadaya_lord"]; parts.append(f"{h}th lord")
        elif h == 8:
            v = 0.0 if planet in ("Sun", "Moon") or (set(houses) & KONA) \
                else W.DERIVED["eighth_lord"]
            score += v; parts.append("8th lord")
        else:
            parts.append(f"{h}th lord (neutral)")
    return max(-1.5, min(1.5, score)), parts


def functional_nature(planet, lagna_sign_name, houses):
    t = BPHS34[lagna_sign_name]
    ref = f"BPHS {t['verses']}"
    roles = [r for r in ("YK", "A", "M", "N", "X") if planet in t[r]]
    killer = planet in t["K"]
    hs = set(houses)
    if hs & {4, 7, 10} and hs & {5, 9}:          # BPHS 34.13: owner of a kendra and a kona = yogakaraka
        F, why = W.FUNCTIONAL["yogakaraka"]
        return {"F": F, "role": "yogakaraka", "source": f"BPHS 34.13 ({ref})", "why": why,
                "maraka": killer, "text_note": t["notes"]}
    if roles and roles[0] == "YK" and len(t["YK"]) > 1:
        # the table names a PAIR that gives raja yoga together (e.g. Moon+Mercury for Libra):
        # each is auspicious, not a yogakaraka on its own
        F, why = W.FUNCTIONAL["auspicious"]
        return {"F": F, "role": "auspicious", "source": ref, "why": why + "; raja yoga when combined with " +
                "/".join(x for x in t["YK"] if x != planet), "maraka": killer, "text_note": t["notes"]}
    if roles:
        r = roles[0]
        key = {"YK": "yogakaraka", "A": "auspicious", "M": "malefic",
               "N": "neutral", "X": "mixed"}[r]
        F, why = W.FUNCTIONAL[key]
        return {"F": F, "role": key, "source": ref, "why": why,
                "maraka": killer, "text_note": t["notes"]}
    F, parts = derived_F(planet, houses)
    role = ("yogakaraka" if F >= 1.5 else "benefic" if F > 0.25 else
            "malefic" if F < -0.25 else "neutral")
    return {"F": F, "role": role, "source": "derived (BPHS 34.2-7)",
            "why": ", ".join(parts), "maraka": killer,
            "text_note": t["notes"]}


# ---------------------------------------------------------------- main
def analyse(b: BirthData, on: str | None = None) -> dict:
    on = on or date.today().isoformat()
    v = vedic_chart(b)
    sb = shadbala(b)
    asc_sign = SIGNS.index(v["lagna"]["sign"])
    lagna = SIGNS[asc_sign]
    P = {p["name"]: p for p in v["planets"]}
    sign_of = {n: SIGNS.index(p["sign"]) for n, p in P.items()}
    sign_of["Lagna"] = asc_sign
    av = ashtakavarga(sign_of)
    dasha_chain = current_dasha(v["vimshottari"], on)

    # ---- steps 1-3: planets
    planets = {}
    for name in SEVEN:
        houses = owned_houses(name, asc_sign)
        fn = functional_nature(name, lagna, houses)
        ratio = sb["planets"][name]["ratio"]
        S = min(W.STRENGTH["ratio_max"], max(W.STRENGTH["ratio_min"], ratio))
        notes = []
        if P[name].get("combust"):
            S *= W.STRENGTH["combust_factor"]; notes.append("combust")
        if NL.in_mks(name, P[name]["house"]):
            S *= W.NOTES["mks"]; notes.append("marana karaka sthana")
        pk = NL.pushkara(P[name]["longitude"])
        if pk["pushkara_navamsa"] or pk["pushkara_bhaga"]:
            S *= W.NOTES["pushkara"]; notes.append("pushkara")
        planets[name] = {**fn, "owns": houses, "house": P[name]["house"],
                         "sign": P[name]["sign"], "dignity": P[name]["dignity"],
                         "retrograde": P[name]["retrograde"],
                         "shadbala_rupas": sb["planets"][name]["rupas"],
                         "shadbala_ratio": ratio, "S": round(S, 3),
                         "bav_in_own_sign": av["bav"][name][sign_of[name]],
                         "strength_notes": notes}
    NL.set_navamsa({n: P[n]["longitude"] for n in SEVEN})
    asp_pairs = {(a, q) for a in SEVEN for q in SEVEN if a != q and sign_of[q] in aspects_of(a, sign_of[a])}
    for name in SEVEN:
        if planets[name]["dignity"] == "debilitated":
            nb = NL.neecha_bhanga(name, sign_of, asc_sign, asp_pairs)
            planets[name]["neecha_bhanga"] = nb
            if nb:
                f = min(W.NOTES["nb_max"], 1 + W.NOTES["nb_step"] * len(nb))
                # cancellation improves results: helpful planet delivers more,
                # harmful planet harms less (never magnifies harm)
                Sx = planets[name]["S"] * f if planets[name]["F"] > 0 else planets[name]["S"] / f
                planets[name]["S"] = round(min(W.STRENGTH["ratio_max"], Sx), 3)
                planets[name]["strength_notes"].append(f"neecha bhanga x{len(nb)}")
    bh_house, bh_lord = NL.badhaka_lord(asc_sign)
    for name in SEVEN:
        planets[name]["badhaka"] = (name == bh_lord)
    # nodes (BPHS 34.16-17, 44.22-23)
    for node in ("Rahu", "Ketu"):
        s = sign_of[node]
        disp = SIGN_LORD[s]
        h = P[node]["house"]
        F = W.NODES["dispositor_share"] * planets[disp]["F"]
        why = [f"takes {disp}'s results (sign lord)"]
        conj = [q for q in SEVEN if sign_of[q] == s]
        if conj:
            F += W.NODES["conjunct_share"] * sum(planets[q]["F"] for q in conj) / len(conj)
            why.append("with " + ", ".join(conj))
        kona_lords = {q for q in SEVEN if set(planets[q]["owns"]) & {5, 9}}
        aspected_by = {q for q in SEVEN if s in aspects_of(q, sign_of[q])}
        if (h in KENDRA | KONA) and (kona_lords & (set(conj) | aspected_by)):
            F += W.NODES["kendra_kona_link_bonus"]; why.append("BPHS 34.17 yoga link")
        benefic_touch = (set(conj) | aspected_by) & {q for q in SEVEN if planets[q]["F"] > 0}
        if h in DUSTHANA and not benefic_touch:
            F += W.NODES["dusthana_unaided"]; why.append("BPHS 44.23: 6/8/12 unaided")
        F = max(-1.5, min(1.5, F))
        S = planets[disp]["S"] * W.STRENGTH["node_from_dispositor"]
        if NL.in_mks(node, h):
            S *= W.NOTES["mks"]
        planets[node] = {"F": round(F, 3), "role": "node", "source":
                         "BPHS 34.16-17, 44.22-23", "why": "; ".join(why),
                         "maraka": (lagna in ("Capricorn", "Scorpio") and node == "Rahu"),
                         "owns": [], "house": h, "sign": P[node]["sign"],
                         "dignity": "", "retrograde": True, "S": round(S, 3),
                         "strength_notes": [], "text_note": "", "badhaka": False}
    # association (BPHS 34.2-10): 2nd/12th-only lords take on companions
    for name in SEVEN:
        d = planets[name]
        if d["source"].startswith("derived") and d["owns"] and \
                set(d["owns"]) <= {2, 12}:
            mates = [q for q in PLANETS if q != name and sign_of[q] == sign_of[name]]
            if mates:
                d["F"] = round(W.ASSOCIATION["share"] *
                               sum(planets[q]["F"] for q in mates) / len(mates), 3)
                d["why"] += f"; by association with {', '.join(mates)}"
    for name, d in planets.items():
        d["E"] = round(d["F"] * d["S"], 3)
    # relationships: capacity modifiers, then final E, then final graph
    g0 = REL.build(planets, v, b, asc_sign)
    mods = REL.planet_modifiers(g0)
    for name, d in planets.items():
        m = mods[name]
        if m["factor"] != 1.0:
            d["S"] = round(min(W.STRENGTH["ratio_max"], d["S"] * m["factor"]), 3)
            d["strength_notes"] += m["why"]
        d["E"] = round(d["F"] * d["S"], 3)
        d["verdict"], d["verdict_hi"] = W.label(d["E"])
        d["name_hi"] = PLANETS_HI[name]
    graph = REL.build(planets, v, b, asc_sign)
    net = REL.influence(graph, planets)
    # Mercury's natural nature by association (BPHS 34.8-10)
    merc_mates = [q for q in PLANETS if q != "Mercury" and sign_of[q] == sign_of["Mercury"]]
    mercury_benefic = not (set(merc_mates) & NAT_MALEFIC)

    # ---- step 4: houses
    houses = []
    for h in range(1, 13):
        s = (asc_sign + h - 1) % 12
        lord = SIGN_LORD[s]
        lp = planets[lord]["house"]
        place = W.LORD_PLACEMENT[lp]
        if h in DUSTHANA and lp in DUSTHANA:
            place = W.VIPARITA_BONUS
        from_house = (lp - h) % 12 + 1          # bhavat bhavam (teacher notes, tier B)
        rel_mod = (W.NOTES["lord_from_house_bad"] if from_house in (6, 8, 12) else
                   W.NOTES["lord_from_house_good"] if from_house in (1, 4, 5, 7, 9, 10) else 0.0)
        lord_q = (planets[lord]["S"] - 1) + place + rel_mod
        occ, occ_why = 0.0, []
        for q, d in planets.items():
            if d["house"] != h:
                continue
            ben = q in NAT_BENEFIC or (q == "Mercury" and mercury_benefic) or \
                (q == "Moon" and sb["planets"]["Moon"]["components_virupa"]["paksha"] >= 60)
            if ben:
                x = W.OCCUPANT["natural_benefic"]
            elif h in UPACHAYA:
                x = W.OCCUPANT["malefic_in_upachaya"]
            else:
                x = W.OCCUPANT["natural_malefic"]
            x = x * d["S"] + 0.5 * d["F"]
            occ += x; occ_why.append(f"{q} {x:+.2f}")
        asp, asp_why = 0.0, []
        for q, d in planets.items():
            if s in aspects_of(q, sign_of[q]) and d["house"] != h:
                ben = q in NAT_BENEFIC or (q == "Mercury" and mercury_benefic)
                x = (W.OCCUPANT["natural_benefic"] if ben else
                     W.OCCUPANT["natural_malefic"]) * d["S"] + 0.5 * d["F"]
                x *= W.ASPECT_SCALE
                asp += x; asp_why.append(f"{q} {x:+.2f}")
        sav = (av["sav"][s] - W.SAV_CENTER) / W.SAV_SCALE
        kar = planets[KARAKA[h]]["S"] - 1
        parts = {"lord": lord_q, "occupants": occ, "aspects": asp,
                 "sav": sav, "karaka": kar,
                 "network": net["house_network"][h]}
        score = sum(W.HOUSE[k] * v for k, v in parts.items())
        en, hi = W.label(score)
        houses.append({"house": h, "sign": SIGNS[s], "lord": lord,
                       "lord_in_house": lp, "meaning": HOUSE_MEANING[h][0],
                       "meaning_hi": HOUSE_MEANING[h][1],
                       "sav": av["sav"][s], "score": round(score, 3),
                       "verdict": en, "verdict_hi": hi,
                       "parts": {k: round(v, 3) for k, v in parts.items()},
                       "occupants_detail": occ_why, "aspects_detail": asp_why,
                       "chains": net["top_paths"][h]})

    # ---- step 5: yogas (also hyper-relations of the graph)
    yogas = find_yogas(planets, sign_of, asc_sign, dasha_chain, sb)
    for y in NL.extra_yogas(planets, sign_of, asc_sign, {n: P[n]["longitude"] for n in PLANETS}):
        mem = [m for m in y["members"] if m in planets]
        Smin = min(planets[m]["S"] for m in mem) if mem else 1.0
        act = bool(set(dasha_chain) & set(mem))
        w_ = y["base_weight"] * Smin * (W.DASHA["active_boost"] if act else W.YOGA_DORMANT) * W.TIER[y["tier"]]
        yogas.append({"yoga": y["yoga"], "yoga_hi": y["yoga_hi"], "members": mem,
                      "base_weight": y["base_weight"], "effective_weight": round(w_, 3),
                      "active_now": act, "source": y["source"], "source_status": f"tier {y['tier']}",
                      "why": y["why"], "cancelled_because": None})
    yogas = [y for y in yogas if not y["yoga"].startswith("Viparita raja yoga")] if any(
        y["yoga"].endswith("(Viparita)") for y in yogas) else yogas
    yogas.sort(key=lambda y: -abs(y["effective_weight"]))
    for y in yogas:
        graph["hyper"].append({"type": "yoga", "name": y["yoga"],
                               "members": y["members"],
                               "weight": y["effective_weight"],
                               "source": y["source"]})
    axis_view = REL.axes(houses, graph)

    # ---- step 6: dasha
    _comp_cache["c"] = compound_relations({p: P[p]["longitude"] for p in SEVEN})
    dasha = score_dasha(v["vimshottari"], planets, sign_of, on, SIGN_LORD[asc_sign])

    # ---- step 7: remedies
    rem = rank_remedies(planets, dasha_chain, sign_of, asc_sign)

    return {"on": on, "lagna": lagna, "planets": planets, "houses": houses,
            "yogas": yogas, "dasha": dasha, "remedies": rem,
            "ashtakavarga": av, "shadbala_notes": sb["notes"],
            "relations": {k: v for k, v in graph.items() if not k.startswith("_")},
            "axes": axis_view, "planet_pairs": REL.pair_matrix(graph), "network": {"spectral_radius": net["spectral_radius"]},
            "chart": v}


# ---------------------------------------------------------------- yogas
def _relation(p, q, sign_of):
    sp, sq = sign_of[p], sign_of[q]
    if sp == sq:
        return "conjunction"
    if sp in OWN.get(q, []) and sq in OWN.get(p, []):
        return "exchange"
    if sq in aspects_of(p, sp) and sp in aspects_of(q, sq):
        return "mutual_aspect"
    return None


def find_yogas(planets, sign_of, asc_sign, chain, sb):
    found = []
    active = set(chain)

    def add(name, name_hi, members, base, source, status, why, cancelled=None):
        S = min(planets[m]["S"] for m in members) if members else 1.0
        w = base * S * (W.DASHA["active_boost"] if active & set(members)
                        else W.YOGA_DORMANT)
        if cancelled:
            w = 0.0
        found.append({"yoga": name, "yoga_hi": name_hi, "members": members,
                      "base_weight": base, "effective_weight": round(w, 3),
                      "active_now": bool(active & set(members)),
                      "source": source, "source_status": status,
                      "why": why, "cancelled_because": cancelled})

    lords = {h: SIGN_LORD[(asc_sign + h - 1) % 12] for h in range(1, 13)}
    kendra_l = {lords[h] for h in (1, 4, 7, 10)}
    kona_l = {lords[h] for h in (5, 9)} | {lords[1]}
    evil = {lords[h] for h in (6, 8, 12, 3, 11)} - {lords[1]}
    seen = set()
    for p in kendra_l:
        for q in kona_l:
            if p == q or (q, p) in seen:
                continue
            seen.add((p, q))
            r = _relation(p, q, sign_of)
            if not r:
                continue
            bad = [x for x in (p, q) if x in evil]
            add("Raja yoga (kendra-kona lords)", "राज योग", [p, q],
                1.0 * W.YOGA_RELATION[r], "BPHS 34.11-12", "verified",
                f"{p} (kendra lord) and {q} (kona lord) by {r}",
                cancelled=(f"BPHS 34.15: {', '.join(bad)} also owns an evil house"
                           if bad else None))
    l5, l9 = lords[5], lords[9]
    if l5 != l9:
        r = _relation(l5, l9, sign_of)
        if r:
            add("Raja yoga (5th-9th lords)", "राज योग (पंचम-नवम)", [l5, l9],
                0.9 * W.YOGA_RELATION[r], "BPHS 39.33-34", "verified",
                f"5th lord {l5} and 9th lord {l9} by {r}")
    # Pancha Mahapurusha
    pmp = {"Mars": ("Ruchaka", "रुचक"), "Mercury": ("Bhadra", "भद्र"),
           "Jupiter": ("Hamsa", "हंस"), "Venus": ("Malavya", "मालव्य"),
           "Saturn": ("Shasha", "शश")}
    for p, (n, nh) in pmp.items():
        if planets[p]["house"] in KENDRA and planets[p]["dignity"] in (
                "own", "exalted", "moolatrikona_sign"):
            add(f"{n} (Pancha Mahapurusha)", nh, [p], 0.8,
                "BPHS / Phaladeepika (Mahapurusha yogas)", "verse_to_verify",
                f"{p} in kendra in own/exalted sign")
    # Gajakesari
    if (sign_of["Jupiter"] - sign_of["Moon"]) % 12 in (0, 3, 6, 9):
        add("Gajakesari", "गजकेसरी", ["Jupiter", "Moon"], 0.6,
            "classical (Phaladeepika/BPHS)", "verse_to_verify",
            "Jupiter in kendra from Moon")
    # Viparita raja yoga
    for h in (6, 8, 12):
        l = lords[h]
        if planets[l]["house"] in DUSTHANA and planets[l]["house"] != h:
            add("Viparita raja yoga", "विपरीत राज योग", [l], 0.5,
                "classical (Phaladeepika)", "verse_to_verify",
                f"{h}th lord {l} in house {planets[l]['house']}")
    # Chandra yogas: Sunapha / Anapha / Durudhara (planets other than Sun and nodes in 2nd / 12th from Moon)
    m = sign_of["Moon"]
    five = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")
    s2 = [q for q in five if sign_of[q] == (m + 1) % 12]
    s12 = [q for q in five if sign_of[q] == (m - 1) % 12]
    if s2 and s12:
        add("Durudhara", "दुरुधरा", ["Moon"] + s2 + s12, 0.5, "BPHS 37 (Chandra yogas)", "verse_to_verify",
            f"{', '.join(s2)} 2nd and {', '.join(s12)} 12th from the Moon")
    elif s2:
        add("Sunapha", "सुनफा", ["Moon"] + s2, 0.4, "BPHS 37 (Chandra yogas)", "verse_to_verify",
            f"{', '.join(s2)} 2nd from the Moon")
    elif s12:
        add("Anapha", "अनफा", ["Moon"] + s12, 0.4, "BPHS 37 (Chandra yogas)", "verse_to_verify",
            f"{', '.join(s12)} 12th from the Moon")
    # Kemadruma (negative) with common cancellation
    neighbours = [q for q in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")
                  if sign_of[q] in ((m + 1) % 12, (m - 1) % 12, m)]
    if not neighbours:
        canc = None
        kendra_from_moon = [q for q in SEVEN if q != "Moon" and
                            (sign_of[q] - m) % 12 in (0, 3, 6, 9)]
        if planets["Moon"]["house"] in KENDRA or kendra_from_moon:
            canc = "Moon in kendra or planets in kendra from Moon"
        add("Kemadruma", "केमद्रुम (अशुभ)", ["Moon"], -0.6,
            "classical (BPHS Chandra yogas)", "verse_to_verify",
            "no planet in 2nd/12th from Moon", cancelled=canc)
    # Neecha bhanga (one common condition)
    for p in SEVEN:
        if planets[p]["dignity"] == "debilitated":
            deb_lord = SIGN_LORD[sign_of[p]]
            if planets[deb_lord]["house"] in KENDRA or \
                    (sign_of[deb_lord] - m) % 12 in (0, 3, 6, 9):
                add("Neecha bhanga", "नीच भंग", [p], 0.4,
                    "classical (Phaladeepika 7)", "verse_to_verify",
                    f"{p} debilitated; its sign lord {deb_lord} in kendra")
    # Popular modern items, low weight, labelled
    if planets["Mars"]["house"] in (1, 2, 4, 7, 8, 12):
        add("Mangal dosha (popular)", "मांगलिक दोष", ["Mars"], -0.2,
            "regional/popular practice, not in BPHS", "popular_not_classical",
            f"Mars in house {planets['Mars']['house']} from lagna")
    r, k = sign_of["Rahu"], sign_of["Ketu"]
    arc = [(r + i) % 12 for i in range(0, 7)]
    inside = [q for q in SEVEN if sign_of[q] in arc]
    if len(inside) in (0, 7):
        add("Kaal Sarp (modern)", "काल सर्प", ["Rahu", "Ketu"], -0.1,
            "modern concept, not in classical texts", "popular_not_classical",
            "all planets on one side of the Rahu-Ketu axis")
    return sorted(found, key=lambda y: -abs(y["effective_weight"]))


# ---------------------------------------------------------------- dasha
_comp_cache = {}
def score_dasha(vim, planets, sign_of, on, lagna_lord=None):
    out = []
    comp = compound_relations({p: None for p in []}) if False else _comp_cache.get("c", {})
    for md in vim["mahadashas"]:
        if md["end"] < on:
            continue
        for ad in md["sub"]:
            if ad["end"] < on:
                continue
            L, A = md["lord"], ad["lord"]
            rel = (sign_of[A] - sign_of[L]) % 12 + 1
            adj = (W.DASHA["ad_in_6_8_12_from_md"] if rel in DUSTHANA else
                   W.DASHA["ad_in_kendra_kona_from_md"] if rel in KENDRA | KONA
                   else 0.0)
            score = W.DASHA["md"] * planets[L]["E"] + W.DASHA["ad"] * planets[A]["E"] + adj
            # Phaladeepika 20.28: sub-lord hostile to main lord or lagna lord
            hostile = [x for x in (L, lagna_lord) if x != A and x in comp and A in comp[x]
                       and comp[A].get(x, 0) <= -1]
            if hostile:
                score += W.DASHA["ad_hostile"]
            # Phaladeepika 20.42-49: companions of kona lords help, of 6/8/12 lords hurt
            assoc = 0.0
            for x in (L, A):
                mates = [q for q in planets if q != x and sign_of[q] == sign_of[x]]
                for q in mates:
                    if set(planets[q]["owns"]) & {5, 9}:
                        assoc += W.NOTES["assoc_kona"]
                    if set(planets[q]["owns"]) & {6, 8, 12} and 1 not in planets[q]["owns"]:
                        assoc += W.NOTES["assoc_dusthana"]
            score += assoc
            badhaka_now = [x for x in (L, A) if planets[x].get("badhaka")]
            if badhaka_now:
                score += W.NOTES["badhaka_dasha"]
            en, hi = W.label(score)
            # BPHS 44: maraka results come in its sub-period, or when a
            # malefic sub-period runs inside a maraka's major period
            health = planets[A]["maraka"] or (planets[L]["maraka"] and planets[A]["E"] < -0.5)
            houses = sorted(set(planets[L]["owns"] + [planets[L]["house"]] +
                                planets[A]["owns"] + [planets[A]["house"]]))
            out.append({"md": L, "ad": A, "start": ad["start"], "end": ad["end"],
                        "ad_hostile_to": hostile, "badhaka_lord_running": badhaka_now,
                        "score": round(score, 3), "verdict": en, "verdict_hi": hi,
                        "ad_from_md": rel, "houses_activated": houses,
                        "health_care_flag": bool(health)})
            if len(out) >= 12:
                return out
    return out


# ---------------------------------------------------------------- remedies
def rank_remedies(planets, chain, sign_of, asc_sign):
    lagna_lord = SIGN_LORD[asc_sign]
    rows, blocked = [], []
    for p, d in planets.items():
        F, S, E = d["F"], d["S"], d["E"]
        boost = W.DASHA["active_boost"] if p in chain else 1.0
        pacify_need = max(0.0, -E)
        strengthen_need = (F * max(0.0, 1 - S) if F >= W.REMEDY["gem_min_F"] else 0.0)
        need_both = max(pacify_need, strengthen_need)
        R = PLANET_REMEDIES[p]
        for kind in ("behaviour", "mantra", "daan", "fast", "lalkitab", "gemstone"):
            effect, status = KIND_INFO[kind]
            if kind == "lalkitab":
                effect = LK_EFFECT[p]
            # ---------- Tier 0 gates
            gate = None
            if kind == "lalkitab" and effect == "strengthen" and \
                    F < W.REMEDY["gem_min_F"]:
                gate = "keeps/strengthens a planet that is not a clear benefic"
            if kind == "gemstone":
                if F < W.REMEDY["gem_min_F"]:
                    gate = ("strengthens a planet that is not a clear benefic "
                            "for this lagna - can magnify harm")
                elif d["maraka"]:
                    gate = "planet is a maraka for this lagna (BPHS 34/44)"
                elif (6 in d["owns"] or (8 in d["owns"] and not set(d["owns"]) & {1, 5, 9})):
                    # BPHS 34: 6th lord evil; 8th lord evil unless it also owns a kona;
                    # 12th lord acts by association (not blocked on its own)
                    gate = "planet owns the 6th, or the 8th without a kona"
                elif d.get("badhaka"):
                    gate = "planet is the badhaka (obstruction) lord for this lagna"
                elif p in ("Rahu", "Ketu"):
                    gate = "node gems only on expert review"
            if (kind == "daan" or (kind == "lalkitab" and effect == "pacify")) \
                    and (E >= W.REMEDY["daan_block_E"]
                                                 or d["dignity"] == "exalted"):
                gate = ("planet is helping this chart; giving away its items "
                        "would weaken it")
            if gate:
                if kind == "gemstone" or need_both > 0.1:
                    blocked.append({"planet": p, "kind": kind, "reason": gate})
                continue
            need = (strengthen_need if effect == "strengthen" else
                    pacify_need if effect == "pacify" else need_both)
            if need <= 0.05:
                continue
            score = need * W.REMEDY_EASE[kind] * boost
            fw = NL.GEM_WEAR[p]
            item = {"gemstone": f"{R['gem']} - {fw[0]}, {fw[1]}, start on {fw[2]}", "mantra": f"{R['mantra']} ({R['japa']} japa)",
                    "daan": f"{R['daan']} on {R['day']}", "fast": R["fast"],
                    "behaviour": R["behaviour"], "lalkitab": R["lalkitab"]}[kind]
            why = (f"{p} is {d['role']} for this lagna (F {F:+.2f}) with "
                   f"strength {S:.2f} -> net {E:+.2f}")
            if p in chain:
                why += "; its dasha is running now"
            rows.append({"planet": p, "planet_hi": PLANETS_HI[p], "kind": kind,
                         "effect": effect, "remedy": item,
                         "priority": round(score, 3), "source_status": status,
                         "why": why})
    rows.sort(key=lambda r: -r["priority"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    # Lal Kitab: only one at a time -> keep the top one as 'start with'
    lk = [r for r in rows if r["kind"] == "lalkitab"]
    return {"ranked": rows, "blocked": blocked,
            "lal_kitab_start_with": lk[0] if lk else None,
            "lal_kitab_rules": LAL_KITAB_RULES,
            "cautions": UNIVERSAL_CAUTIONS}
