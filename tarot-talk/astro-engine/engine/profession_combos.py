"""Multi-planet profession combinations and sources of gain from the texts we hold (audit part 2, 2026-12-19).

The planet-by-planet career reading (career_fit.py) scores each line of work from its planets one at a time. The texts
also name work from COMBINATIONS: two planets in the 10th from the Moon, the Moon in a sign aspected by a planet, Saturn
aspecting Mercury's drekkana, and so on. This module checks every such verse we hold, on one chart, all at once:

  combinations   verse conditions met -> the kinds of work the verse names (Jataka Parijata 15.57-66, Brihat Jataka
                 14, 19, 23.6, Hora Sara 24.30)
  gain_sources   where gains come from (Jataka Parijata 15.68, 15.71; Saravali 34.58-64): read by profession_money.py
  cancellations  verses that say work results are interrupted or lose their glory (Jataka Parijata 15.6, 15.7)

Each item carries its corpus ids (`src`), the planets in it, and `strength`: "full" unless a member is debilitated
without cancellation or truly combust, then "weakened" (Saravali 23.88 says Moon-sign results come fully only when the
planets are strong; extending that to every combination is our step). Nothing here is weighted into a score: the texts give no weights, so the reading lists the combinations and
the lines they point to, and flags where they disagree with the planet-by-planet verdict.

The step from a classical domain ("trade in water products", "royal service") to a modern line of work is OUR mapping
(DOMAIN_LINES, layer "interpretation"); the verse condition itself is classical.
"""
from __future__ import annotations

from evidence import ChartFacts, KENDRA, KONA, shift

# classical domain -> occupations. Since the redesign (part 4) this is not a hand list: an occupation is reached by a
# domain when the work ontology (rules/work_ontology.json) maps it to the trait of that name (our modern mapping).
def domain_lines(d: str) -> list:
    from work_ontology import ontology
    return sorted(k for k, o in ontology()["occupations"].items() if d in o["traits"])


def __getattr__(name):   # DOMAIN_LINES / GAIN_LINES for older readers, built from the ontology
    if name == "DOMAIN_LINES":
        from work_ontology import ontology
        return {d: domain_lines(d) for d in ontology()["traits"]}
    if name == "GAIN_LINES":
        return sorted({l for d in GAIN_DOMAINS for l in domain_lines(d)})
    raise AttributeError(name)


# part 5: every verse kind is mapped to the characteristics and subjects of rules/work_ontology.json, word by word
# (the part 4 domains mixed industries, goods and activities). A word with no fitting characteristic maps to nothing.
G15_68 = {"Jupiter": ["subj_sacred_texts", "subj_education_knowledge", "subj_religious_rites"], "Venus": ["subj_people_households", "visual_art"],
          "Saturn": ["subj_crops_farming"]}
G15_71 = {"Sun": ["directed_service", "env_public_office"], "Moon": ["directed_service", "env_public_office"],
          "Mars": ["advising_consulting", "subj_crops_farming"], "Mercury": [],   # gain from scholars is not being learned (review 2)
          "Jupiter": ["subj_religious_rites"], "Venus": ["subj_people_households", "subj_gems_jewellery", "subj_animals"],
          "Saturn": []}          # "low occupation": too vague to name a characteristic
# part 4 review: Saravali 34.61 (Mars) and 34.64 (Venus) both name "travel"; travel is not foreign lands
# review 2: "gains through rulers" names a source of gain, not the native's authority, so public_authority is not mapped
SAR34 = {"Sun": (["saravali_b_34_59"], ["physical_danger", "env_outdoor", "subj_dairy_livestock"]),
         "Moon": (["saravali_b_34_60"], ["subj_people_households", "subj_animals", "selling"]),
         "Mars": (["saravali_b_34_61"], ["subj_precious_metals", "subj_gems_jewellery", "physical_danger", "subj_travel_movement", "subj_fire_fuel_energy", "subj_weapons_arms"]),
         "Mercury": (["saravali_b_34_62"], ["written_expression", "visual_art", "literary_composition", "persuasion"]),
         "Jupiter": (["saravali_b_34_63"], ["organisational_direction", "subj_religious_rites", "subj_precious_metals", "subj_animals"]),
         "Venus": (["saravali_b_34_64"], ["subj_travel_movement", "subj_gems_jewellery", "subj_precious_metals"]),
         "Saturn": (["saravali_b_34_65"], ["subj_metals_iron", "subj_animals", "subj_dairy_livestock"])}
# the domains any gain verse can name (GAIN_LINES = the lines they map to; every other line: texts silent, never 'no')
GAIN_DOMAINS = {d for v in G15_68.values() for d in v} | {d for v in G15_71.values() for d in v} | {d for _, v in SAR34.values() for d in v}
STRENGTH_SRC = ["saravali_b_23_86"]
# Brihat Jataka 10.2-3 / Jataka Parijata 15.44-50: the navamsa lord of the 10th lord (from the stronger of lagna and
# Moon) names the KIND of livelihood. Word by word (verse words -> characteristic or subject); rules/work_evidence.json
# takes its class-1 livelihood entries from here.
LIVELIHOOD_WORDS = {
    "Sun": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_44"], {"perfumes": "subj_perfume_cosmetics", "gold, gold work": "subj_precious_metals", "wool": "subj_textiles_clothing", "medicines": "subj_medicines", "grain": "subj_food_grain", "pearls": "subj_gems_jewellery", "water": "subj_water_marine", "acting as go-between": "brokering"}),
    "Moon": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_45"], {"farming": "subj_crops_farming", "water products, conch, pearls": "subj_water_marine", "cattle": "subj_dairy_livestock", "through women": "subj_people_households", "clothes": "subj_textiles_clothing", "debates": "persuasion"}),
    "Mars": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_46"], {"metals": "subj_metals_iron", "fire, fire tricks": "subj_fire_fuel_energy", "weapons, war": "subj_weapons_arms", "daring, daring acts": "physical_danger", "others' disputes": "conflict_handling"}),
    "Mercury": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_47"], {"writing": "written_expression", "accounts": "bookkeeping_accounting", "poetry": "literary_composition", "crafts, arts": "craft_handwork", "traditional doctrines": "textual_interpretation", "astrology": "subj_astrology_divination", "reciting Vedas, japa for others": "conducting_ceremonies"}),
    "Jupiter": (["brihat_jataka_a_10_3", "jataka_parijata_e_15_48"], {"learning": "subj_education_knowledge", "scriptural observances": "subj_sacred_texts", "gods, religious acts": "subj_religious_rites", "mines": "subj_minerals_mining", "teaching": "teaching_instructing"}),
    "Venus": (["brihat_jataka_a_10_3", "jataka_parijata_e_15_49"], {"gems, rubies": "subj_gems_jewellery", "silver, gold": "subj_precious_metals", "cows and buffaloes, cattle": "subj_dairy_livestock", "elephants, horses": "subj_animals", "cooked rice, salt, curd": "subj_food_grain", "trade in": "selling"}),
    "Saturn": (["brihat_jataka_a_10_3", "jataka_parijata_e_15_50"], {"hard labour, carrying loads": "physical_exertion", "low or menial work": "directed_service", "woodcraft": "subj_wood_timber", "carrying out punishments": "adjudication_enforcement", "others' quarrels": "conflict_handling"}),
}
# words found only in Jataka Parijata 15.44-50, not in Brihat Jataka 10.2-3 (classical review, part 5)
LIVELIHOOD_JP_ONLY = {"grain", "pearls", "acting as go-between", "water", "clothes", "debates", "others' disputes",
                      "traditional doctrines", "astrology", "reciting Vedas, japa for others", "scriptural observances", "teaching",
                      "elephants, horses", "cooked rice, salt, curd", "trade in", "woodcraft", "carrying out punishments",
                      "others' quarrels"}
LIVELIHOOD_RULE = ("the livelihood planet: navamsa lord of the lord of the 10th counted from the strongest of lagna, Moon and Sun "
                   "(Brihat Jataka 10.1; Jataka Parijata says the stronger of lagna and Moon). Choosing the strongest by the "
                   "Shadbala ratio of lagna lord, Moon and Sun is a commentary convention: the verse does not say how")
LIVELIHOOD = {p: (src, sorted(set(w.values())), "; ".join(w)) for p, (src, w) in LIVELIHOOD_WORDS.items()}


def livelihood_item(c, planet: str, ref: str) -> dict | None:
    """The BJ 10.2-3 kind-of-work item for the livelihood planet (only call it when that planet is time-stable)."""
    if planet not in LIVELIHOOD:
        return None
    src, doms, txt = LIVELIHOOD[planet]
    st, weak = _strength(c, [planet])
    return {"id": f"bj10.livelihood.{planet.lower()}", "src": src, "members": [planet], "domains": doms,
            "lines": sorted({l for d in doms for l in domain_lines(d)}), "strength": st, "weak": weak,
            "text": f"{planet} is the livelihood planet (navamsa lord of the 10th lord, from the {ref}): {txt}"}


def _strength(c, members):
    weak = [p for p in members if p in c.A and (c.uncancelled_debility(p) or c.combust_eff(p))]
    return ("weakened", weak) if weak else ("full", [])


def _drekkana_sign(c, p):
    return (c.sign[p] + 4 * int((c.lon[p] % 30) // 10)) % 12


def combinations(c: ChartFacts) -> dict:
    out, gains, cancel = [], [], []
    S = c.sign
    m10 = (S["Moon"] + 9) % 12
    in_m10 = [p for p in c.P if S[p] == m10 and p not in ("Rahu", "Ketu")]

    def add(id_, src, members, domains, text):
        st, weak = _strength(c, members)
        out.append({"id": id_, "src": src, "members": sorted(members), "domains": domains,
                    "lines": sorted({l for d in domains for l in domain_lines(d)}), "strength": st, "weak": weak, "text": text})

    # Jataka Parijata 15.57 and 15.59: pairs in the 10th from the Moon
    PAIRS = {("Mars", "Mercury"): (["research_investigation"], "living by science (the translation's word; reading it as research is ours)"),
             ("Jupiter", "Mars"): (["organisational_direction", "people_supervision"], "leads common people"),
             ("Mars", "Venus"): (["selling", "env_cross_border"], "foreign trader"),
             ("Jupiter", "Mercury"): ([], "royal favour and fame (names no kind of work)"),
             ("Saturn", "Venus"): (["subj_perfume_cosmetics", "materials_processing", "diagnosis_troubleshooting", "subj_medicines", "selling"], "cosmetics, medicine and trade")}
    for (a, b), (doms, txt) in PAIRS.items():
        if a in in_m10 and b in in_m10:
            src = ["jataka_parijata_e_15_59"] if (a, b) == ("Saturn", "Venus") else ["jataka_parijata_e_15_57"]
            add(f"jp15.m10.{a}_{b}", src, [a, b], doms, f"{a} and {b} together in the 10th from the Moon: {txt}")
    # Jataka Parijata 15.66: farming wealth; Mercury linked to the 10th: trade
    l4, l10 = c.lord(4), c.lord(10)
    good = lambda p: c.house[p] in KENDRA | KONA | {11}
    strong = lambda p: not c.uncancelled_debility(p) and not c.combust_eff(p) and c.A[p]["shadbala_ratio"] >= 1.0
    # a planet cannot join or aspect itself: if the 10th lord IS Venus or the Moon, the verse's condition is not met
    # (review finding, 2026-12-19: touch(q, q) used to be trivially true)
    touch = lambda q, p: q != p and (S[q] == S[p] or c.aspects_sign(q, S[p]))
    if strong("Mars") and good("Mars") and good(l4) and touch("Venus", l10) and touch("Moon", l10):
        add("jp15.66.farming", ["jataka_parijata_e_15_66"], ["Mars", l4, l10, "Venus", "Moon"], ["subj_crops_farming", "subj_dairy_livestock"],
            "strong Mars and the 4th lord well placed, the 10th lord touched by Venus and the Moon: farming wealth")
    s10 = c.sign_of_house(10)
    if c.house["Mercury"] == 10 or c.aspects_sign("Mercury", s10) or (l10 != "Mercury" and S["Mercury"] == S[l10]):
        add("jp15.66.trade", ["jataka_parijata_e_15_66"], ["Mercury"], ["selling"], "Mercury linked to the 10th: trade")
    # Brihat Jataka 14.2, 14.5: Moon's and Venus-Saturn conjunctions
    for q, doms, txt in (("Mars", ["selling"], "trades in art goods and vessels"),
                         ("Mercury", ["oral_expression", "languages_translation"], "sweet speech, interpreter"),
                         ("Venus", ["subj_textiles_clothing", "craft_handwork"], "cloth work")):
        if S["Moon"] == S[q]:
            add(f"bj14.moon_{q.lower()}", ["brihat_jataka_a_14_2"], ["Moon", q], doms, f"Moon with {q}: {txt}")
    if S["Venus"] == S["Saturn"]:
        add("bj14.venus_saturn", ["brihat_jataka_a_14_6"], ["Venus", "Saturn"], ["written_expression", "visual_art"], "Venus with Saturn: writing and painting")
    # Brihat Jataka 19.1-2, Jataka Parijata 8.50: Moon in Gemini or Libra by aspecting planet
    asp_moon = [q for q in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn") if c.aspects_sign(q, S["Moon"])]
    if S["Moon"] == 2:      # Gemini
        for q, doms, txt in (("Mars", ["selling", "subj_metals_iron"], "trades in iron tools"), ("Mercury", ["public_authority"], "a ruler"),
                             ("Jupiter", ["learning_agility"], "learned"), ("Saturn", ["craft_handwork", "subj_textiles_clothing"], "a weaver")):
            if q in asp_moon:
                add(f"bj19.gemini_{q.lower()}", ["brihat_jataka_b_19_3"], ["Moon", q], doms, f"Moon in Gemini aspected by {q}: {txt}")
    if S["Moon"] == 6:      # Libra
        for q, doms, txt in (("Mercury", ["public_authority"], "a ruler"), ("Jupiter", ["craft_handwork", "subj_precious_metals"], "a goldsmith"), ("Venus", ["selling"], "a trader")):
            if q in asp_moon:
                add(f"bj19.libra_{q.lower()}", ["brihat_jataka_b_19_7", "jataka_parijata_c_8_131"], ["Moon", q], doms, f"Moon in Libra aspected by {q}: {txt}")
    # Brihat Jataka 23.6: Saturn in a kendra aspecting the sign of Mercury's drekkana: artist or sculptor
    if c.house["Saturn"] in KENDRA and c.aspects_sign("Saturn", _drekkana_sign(c, "Mercury")):
        add("bj23.6.artist", ["brihat_jataka_b_23_13"], ["Saturn", "Mercury"], ["visual_art"], "Saturn in a kendra aspects the sign of Mercury's drekkana: artist or sculptor")
    # Hora Sara 24.30: lagna in Mercury's drekkana aspected by the Moon from a kendra: artisan (uses the lagna's drekkana)
    if hasattr(c, "lagna_lon"):
        d = int((c.lagna_lon % 30) // 10)
        dsign = (c.asc + 4 * d) % 12
        if c.SIGN_LORD[dsign] == "Mercury" and c.house["Moon"] in KENDRA and c.aspects_sign("Moon", c.asc):
            add("hs24.30.artisan", ["hora_sara_b_24_30"], ["Moon", "Mercury"], ["craft_handwork"], "lagna in Mercury's drekkana aspected by the Moon from a kendra: artisan")

    # ---------------- sources of gain (read by profession_money.py)
    occ11 = c.occupants(11)
    s11 = c.sign_of_house(11)
    l11 = c.lord(11)
    for q in occ11:
        if q in G15_68 and strong(q):
            gains.append({"id": f"jp15.68.{q.lower()}", "src": ["jataka_parijata_e_15_68"], "members": [q], "domains": G15_68[q],
                          "text": f"strong {q} in the 11th: gains through {', '.join(G15_68[q])}"})
    if l11 in G15_71:
        gains.append({"id": f"jp15.71.{l11.lower()}", "src": ["jataka_parijata_e_15_71"], "members": [l11], "domains": G15_71[l11],
                      "text": f"11th lord {l11}: wealth through {', '.join(G15_71[l11])}"})
    for q, (src, doms) in SAR34.items():
        how = "in" if q in occ11 else "aspecting" if c.aspects_sign(q, s11) else "owning" if q == l11 else None
        if how:
            gains.append({"id": f"sar34.{q.lower()}", "src": src, "members": [q], "domains": doms,
                          "text": f"{q} {how} the 11th: gains through {', '.join(doms)}"})
    for g in gains:
        g["lines"] = sorted({l for d in g["domains"] for l in domain_lines(d)})
        g["strength"], g["weak"] = _strength(c, g["members"])

    # ---------------- cancellations of 10th-house results
    ben10 = [q for q in c.occupants(10) if q in c.benefic]
    disp_weak = lambda p: c.uncancelled_debility(c.dispositor(p)) or c.combust_eff(c.dispositor(p)) or c.house[c.dispositor(p)] in (6, 8, 12)
    if len(ben10) >= 2 and disp_weak("Venus") and disp_weak("Mercury"):
        cancel.append({"id": "jp15.6.interrupted", "src": ["jataka_parijata_e_15_6"], "text": "benefics in the 10th, but the dispositors of Venus and Mercury are weak: works get interrupted"})
    if all(c.house[c.dispositor(p)] == 8 for p in ("Jupiter", "Mercury", "Venus")):
        cancel.append({"id": "jp15.7.no_glory", "src": ["jataka_parijata_e_15_7"], "text": "dispositors of Jupiter, Mercury and Venus all in the 8th: good works without recognition"})
    return {"combinations": out, "gain_sources": gains, "cancellations": cancel,
            "strength_src": STRENGTH_SRC,
            "strength_note": "Saravali 23.88 says this for Moon-sign results; applying it to every combination is our extension", "mapping": "DOMAIN_LINES (classical domain -> modern line) is our interpretation"}


def stable_combinations(b, on: str, window: int = 5) -> dict:
    """combinations() at birth time and +-window minutes; anything that changes inside the window is dropped and listed."""
    def run(bb):
        c = ChartFacts(bb, on)
        c.lagna_lon = c.v["lagna"]["longitude"]
        return combinations(c)
    r0, rm, rp = run(b), run(shift(b, -window)), run(shift(b, window))
    out, dropped = {}, []
    for key in ("combinations", "gain_sources", "cancellations"):
        ids = lambda r: {x["id"] for x in r[key]}
        keep = ids(r0) & ids(rm) & ids(rp)
        out[key] = [x for x in r0[key] if x["id"] in keep]
        dropped += sorted((ids(r0) | ids(rm) | ids(rp)) - keep)
    out["dropped_time_sensitive"] = dropped
    out["window_min"] = window
    out["strength_src"], out["strength_note"], out["mapping"] = r0["strength_src"], r0["strength_note"], r0["mapping"]
    return out
