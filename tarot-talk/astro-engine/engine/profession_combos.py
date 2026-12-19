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

# classical domain -> modern lines of work in career_fit.WORK (our mapping, shown as such)
DOMAIN_LINES = {
    "state_service": ["government", "management", "politics", "defence_police"],
    "trade": ["apparel_stock", "apparel_commission", "luxury_goods", "import_export", "sales_job", "food"],
    "agriculture": ["agriculture", "food"],
    "learning": ["teaching", "law", "writing_media", "religious", "astro_tech"],
    "science": ["science", "data_research", "engineering", "software"],
    "arts": ["performing_arts", "visual_arts", "writing_media", "events"],
    "metals_weapons": ["defence_police", "engineering", "manufacturing", "mining_energy", "construction_stock"],
    "medicine": ["medicine", "chemicals_pharma", "nursing_care"],
    "luxury": ["luxury_goods", "apparel_stock", "apparel_commission", "events"],
    "manual_work": ["logistics", "construction_stock", "manufacturing"],
    "foreign": ["import_export", "aviation_shipping", "travel"],
    "leadership": ["politics", "management"],
    "writing_speech": ["writing_media", "digital_marketing", "accounts", "law"],
    "mines": ["mining_energy"],
}
G15_68 = {"Jupiter": ["learning"], "Venus": ["luxury", "arts"], "Saturn": ["agriculture", "manual_work"]}
G15_71 = {"Sun": ["state_service"], "Moon": ["state_service"], "Mars": ["state_service", "agriculture"], "Mercury": ["learning"],
          "Jupiter": ["learning"], "Venus": ["luxury"], "Saturn": ["manual_work"]}
SAR34 = {"Sun": (["saravali_b_34_59"], ["state_service", "metals_weapons"]), "Moon": (["saravali_b_34_60"], ["luxury"]),
         "Mars": (["saravali_b_34_61"], ["luxury", "metals_weapons"]), "Mercury": (["saravali_b_34_62"], ["writing_speech", "arts"]), "Jupiter": (["saravali_b_34_63"], ["state_service", "learning"]),
         "Venus": (["saravali_b_34_64"], ["arts", "luxury", "foreign"]), "Saturn": (["saravali_b_34_65"], ["metals_weapons", "manual_work"])}
# the domains any gain verse can name (GAIN_LINES = the lines they map to; every other line: texts silent, never 'no')
GAIN_DOMAINS = {d for v in G15_68.values() for d in v} | {d for v in G15_71.values() for d in v} | {d for _, v in SAR34.values() for d in v}
STRENGTH_SRC = ["saravali_b_23_86"]
# Brihat Jataka 10.2-3 / Jataka Parijata 15.44-50: the navamsa lord of the 10th lord (from the stronger of lagna and
# Moon) names the KIND of livelihood. Added in part 3: before, the engine only raised that planet's fitness, which
# lifted every line carrying the planet whether or not the verse's kind of work matches it.
LIVELIHOOD = {
    "Sun": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_44"], ["medicine", "luxury", "agriculture", "trade"],
            "perfumes, gold, wool, medicines (BJ); grain, pearls, acting as go-between (JP)"),
    "Moon": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_45"], ["agriculture", "luxury"], "farming, water products, cattle, clothes"),
    "Mars": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_46"], ["metals_weapons"], "metals, fire, weapons, daring work"),
    "Mercury": (["brihat_jataka_a_10_2", "jataka_parijata_e_15_47"], ["writing_speech", "arts", "learning"],
                "writing, accounts, poetry, crafts (BJ); doctrines, astrology, recitation (JP)"),
    "Jupiter": (["brihat_jataka_a_10_3", "jataka_parijata_e_15_48"], ["learning", "mines"], "learning, religious acts, mines (BJ); not usury (JP)"),
    "Venus": (["brihat_jataka_a_10_3", "jataka_parijata_e_15_49"], ["luxury", "trade", "agriculture"], "gems, silver, cattle, luxuries, food"),
    "Saturn": (["brihat_jataka_a_10_3", "jataka_parijata_e_15_50"], ["manual_work"], "hard labour, carrying loads, woodcraft, carrying out punishments"),
}


def livelihood_item(c, planet: str, ref: str) -> dict | None:
    """The BJ 10.2-3 kind-of-work item for the livelihood planet (only call it when that planet is time-stable)."""
    if planet not in LIVELIHOOD:
        return None
    src, doms, txt = LIVELIHOOD[planet]
    st, weak = _strength(c, [planet])
    return {"id": f"bj10.livelihood.{planet.lower()}", "src": src, "members": [planet], "domains": doms,
            "lines": sorted({l for d in doms for l in DOMAIN_LINES[d]}), "strength": st, "weak": weak,
            "text": f"{planet} is the livelihood planet (navamsa lord of the 10th lord, from the {ref}): {txt}"}
GAIN_LINES = sorted({l for d in GAIN_DOMAINS for l in DOMAIN_LINES[d]})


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
                    "lines": sorted({l for d in domains for l in DOMAIN_LINES[d]}), "strength": st, "weak": weak, "text": text})

    # Jataka Parijata 15.57 and 15.59: pairs in the 10th from the Moon
    PAIRS = {("Mars", "Mercury"): (["science"], "living by science"),
             ("Jupiter", "Mars"): (["leadership"], "leads common people"),
             ("Mars", "Venus"): (["trade", "foreign"], "foreign trader"),
             ("Jupiter", "Mercury"): (["state_service"], "royal favour and fame"),
             ("Saturn", "Venus"): (["luxury", "medicine", "trade"], "cosmetics, medicine and trade")}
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
        add("jp15.66.farming", ["jataka_parijata_e_15_66"], ["Mars", l4, l10, "Venus", "Moon"], ["agriculture"],
            "strong Mars and the 4th lord well placed, the 10th lord touched by Venus and the Moon: farming wealth")
    s10 = c.sign_of_house(10)
    if c.house["Mercury"] == 10 or c.aspects_sign("Mercury", s10) or (l10 != "Mercury" and S["Mercury"] == S[l10]):
        add("jp15.66.trade", ["jataka_parijata_e_15_66"], ["Mercury"], ["trade"], "Mercury linked to the 10th: trade")
    # Brihat Jataka 14.2, 14.5: Moon's and Venus-Saturn conjunctions
    for q, doms, txt in (("Mars", ["trade", "arts"], "trades in art goods and vessels"),
                         ("Mercury", ["writing_speech"], "sweet speech, interpreter"),
                         ("Venus", ["luxury"], "cloth work")):
        if S["Moon"] == S[q]:
            add(f"bj14.moon_{q.lower()}", ["brihat_jataka_a_14_2"], ["Moon", q], doms, f"Moon with {q}: {txt}")
    if S["Venus"] == S["Saturn"]:
        add("bj14.venus_saturn", ["brihat_jataka_a_14_6"], ["Venus", "Saturn"], ["arts", "writing_speech"], "Venus with Saturn: writing and painting")
    # Brihat Jataka 19.1-2, Jataka Parijata 8.50: Moon in Gemini or Libra by aspecting planet
    asp_moon = [q for q in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn") if c.aspects_sign(q, S["Moon"])]
    if S["Moon"] == 2:      # Gemini
        for q, doms, txt in (("Mars", ["metals_weapons", "trade"], "trades in iron tools"), ("Mercury", ["state_service"], "a ruler"),
                             ("Jupiter", ["learning"], "learned"), ("Saturn", ["manual_work", "luxury"], "a weaver")):
            if q in asp_moon:
                add(f"bj19.gemini_{q.lower()}", ["brihat_jataka_b_19_3"], ["Moon", q], doms, f"Moon in Gemini aspected by {q}: {txt}")
    if S["Moon"] == 6:      # Libra
        for q, doms, txt in (("Mercury", ["state_service"], "a ruler"), ("Jupiter", ["luxury"], "a goldsmith"), ("Venus", ["trade"], "a trader")):
            if q in asp_moon:
                add(f"bj19.libra_{q.lower()}", ["brihat_jataka_b_19_7", "jataka_parijata_c_8_131"], ["Moon", q], doms, f"Moon in Libra aspected by {q}: {txt}")
    # Brihat Jataka 23.6: Saturn in a kendra aspecting the sign of Mercury's drekkana: artist or sculptor
    if c.house["Saturn"] in KENDRA and c.aspects_sign("Saturn", _drekkana_sign(c, "Mercury")):
        add("bj23.6.artist", ["brihat_jataka_b_23_13"], ["Saturn", "Mercury"], ["arts"], "Saturn in a kendra aspects the sign of Mercury's drekkana: artist or sculptor")
    # Hora Sara 24.30: lagna in Mercury's drekkana aspected by the Moon from a kendra: artisan (uses the lagna's drekkana)
    if hasattr(c, "lagna_lon"):
        d = int((c.lagna_lon % 30) // 10)
        dsign = (c.asc + 4 * d) % 12
        if c.SIGN_LORD[dsign] == "Mercury" and c.house["Moon"] in KENDRA and c.aspects_sign("Moon", c.asc):
            add("hs24.30.artisan", ["hora_sara_b_24_30"], ["Moon", "Mercury"], ["manual_work", "arts"], "lagna in Mercury's drekkana aspected by the Moon from a kendra: artisan")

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
        g["lines"] = sorted({l for d in g["domains"] for l in DOMAIN_LINES[d]})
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
