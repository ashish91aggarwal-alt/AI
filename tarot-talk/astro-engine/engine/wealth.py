"""Wealth reading, kept apart from earning (audit 2026-12-19).

Earning money and keeping it are different questions in the texts (10th/11th = getting, 2nd = holding, 12th = spending,
6th = debts, 8th = sudden loss, 4th = land and fixed assets). This module answers each question with its own facts and
never adds them into one wealth number:

  earning       capacity to earn: 10th and 11th lords, 2nd-11th dhana links, Ashtakavarga 11th vs 10th
  surplus       what stays after normal outflow: 12th vs 11th, the 12th lord's links to the money lords
  protection    exposure to sudden losses and liabilities: 8th lord on the money houses, 6th-11th exchange, viparita
  debt_creation tendency to take on debt (High / Medium / Low): dusthana lord in a dhana link, 6th lord on money houses
  debt_recovery tendency to clear debt and win disputes: weak or dusthana-placed 6th lord, malefic in the 6th
  retention     holding and accumulating: 2nd lord placement, occupants of the 2nd, Jupiter as wealth karaka
  assets        creating and preserving land, home and vehicles: 4th lord, Mars with the 4th lord, 8th/12th lord in the 4th

Each fact sits in exactly one dimension (no double counting), with one stated exception: when one planet rules two
of the money houses (e.g. Jupiter as 8th and 11th lord for Taurus), its placement is read once for each house it
rules, because each lordship carries its own house's results (BPHS 34 judges a planet by every house it owns). Such
items carry `dual_lord`, so a reader can see that one placement speaks in two dimensions. Each item says which text it comes from, or that it is
our interpretation. Ratings are bands. A chart shows tendencies, not amounts: household figures, income, tax, costs
and shocks are never known from a chart and are always reported as unknown.

Predictive accuracy: NOT established. These rules have not been tested against real financial outcomes.
"""
from __future__ import annotations

from evidence import ev, band, net, shift, ChartFacts, KENDRA, KONA, DUSTHANA
from rule_registry import src_of, ASSET_SPLIT_NOTE

# chart.dignity returns "moolatrikona_sign" before "own" for a planet's moolatrikona sign (Sun in Leo, Mars in Aries,
# Jupiter in Sagittarius, Venus in Libra, Saturn in Aquarius); that sign is also its own sign. Before part-2 review 1
# these lords were read as having no dignity here.
STRONG_DIG = ("exalted", "moolatrikona_sign", "own")
DIG_WORD = {"moolatrikona_sign": "in its own (moolatrikona) sign"}

GOOD = KENDRA | KONA
DIMS = ("earning", "surplus", "protection", "debt_creation", "debt_recovery", "retention", "asset_creation", "asset_preservation")
# asked for, but no verse we hold speaks to them: always reported as unknown, never guessed (audit part 2)
UNKNOWN_DIMS = {"asset_appreciation": "no verse in our corpus speaks of assets rising in value; gains FROM land are read under earning sources",
                "asset_access": "no verse in our corpus speaks of how easily assets can be sold or drawn on"}
TIME_WINDOW = 5     # minutes either side, as in the review briefs
WEALTH_VERSION = "2026-12-19.8"


def _dist():
    """Spread of each dimension's net over 3,000 random charts (rules/career_baseline.json), or None."""
    import json, os
    try:
        x = json.load(open(os.path.join(os.path.dirname(__file__), "..", "rules", "career_baseline.json")))
        return x["wealth"] if x.get("wealth_version") == WEALTH_VERSION else None
    except Exception:  # noqa: BLE001
        return None


def relative(n, sorted_vals):
    """Where a net value sits among random charts: share of charts strictly below and at-or-below, as a band."""
    lo = sum(1 for v in sorted_vals if v < n) / len(sorted_vals)
    hi = sum(1 for v in sorted_vals if v <= n) / len(sorted_vals)
    mid = (lo + hi) / 2
    return "above most charts" if mid >= .75 else "below most charts" if mid <= .25 else "typical", round(mid, 2)


def _place_text(c, p):
    return f"{p} sits in house {c.house[p]}"


def evidence(c: ChartFacts) -> list:
    """Each item carries `fact`: the chart fact it reads. A fact is read in one dimension only. Placements of the
    dusthana lords are split: 12th lord -> surplus, 8th lord -> protection, 6th lord -> debt (review 2026-12-19)."""
    E = []
    L = c.lord
    l1, l2, l4, l5, l6, l8, l9, l10, l11, l12 = (L(h) for h in (1, 2, 4, 5, 6, 8, 9, 10, 11, 12))
    H = c.house
    sav = lambda h: c.sav[c.sign_of_house(h)]
    ben_touch = lambda p: [q for q in c.benefic if q != p and (c.sign[q] == c.sign[p] or c.aspects_sign(q, c.sign[p]))]

    # ---------------- earning (10th and 11th lords, the 2nd-11th dhana link)
    ben10 = [q for q in c.with_(l10) if q in c.benefic]
    if H[l10] in GOOD | {3, 11} or ben10:
        E.append(ev("earn.l10_place", "earning", 1, 2, "classical", "BPHS 21.4", f"10th lord {l10} " + (f"in a good house ({H[l10]})" if H[l10] in GOOD | {3, 11} else f"with benefic {', '.join(ben10)}") + ": steady gains from work", fact="lord10@place"))
    elif H[l10] in DUSTHANA:
        E.append(ev("earn.l10_place", "earning", -1, 2, "classical", "BPHS 21.4", f"10th lord {l10} in house {H[l10]} (6/8/12): the reverse of steady gains", fact="lord10@place"))
    if c.dignity(l10) in STRONG_DIG:
        E.append(ev("earn.l10_dignity", "earning", 1, 1, "classical", "Uttara Kalamrita 4.13", f"10th lord {l10} {DIG_WORD.get(c.dignity(l10), c.dignity(l10))}", fact="lord10@dignity"))
    elif c.uncancelled_debility(l10):
        E.append(ev("earn.l10_dignity", "earning", -1, 1, "classical", "Uttara Kalamrita 4.10", f"10th lord {l10} debilitated without enough cancellation", fact="lord10@dignity"))
    mal11 = [q for q in c.with_(l11) if q in c.malefic]
    if l11 == l10:
        pass   # Aries lagna: Saturn rules the 10th and 11th; its placement and dignity are read once, above
    elif H[l11] in GOOD | {11}:
        E.append(ev("earn.l11_place", "earning", 1, 2, "classical", "BPHS 22.2", f"11th lord {l11} in house {H[l11]}: many gains", fact="lord11@place"))
    elif H[l11] in DUSTHANA and mal11:
        E.append(ev("earn.l11_place", "earning", -1, 2, "classical", "BPHS 22.11", f"11th lord {l11} in house {H[l11]} with {', '.join(mal11)}: few gains despite effort", fact="lord11@place"))
    elif H[l11] in DUSTHANA:
        E.append(ev("earn.l11_place", "earning", -1, 1, "interpretation", "BPHS 22.11", f"11th lord {l11} in house {H[l11]} (the verse also needs a malefic, absent here)", fact="lord11@place"))
    if l11 == l10:
        pass
    elif c.dignity(l11) == "exalted":
        E.append(ev("earn.l11_dignity", "earning", 1, 1, "classical", "BPHS 22.2", f"11th lord {l11} exalted (even if combust): many gains", fact="lord11@dignity"))
    elif c.uncancelled_debility(l11) or c.combust_eff(l11):
        E.append(ev("earn.l11_dignity", "earning", -1, 1, "classical", "BPHS 22.11", f"11th lord {l11} debilitated or combust", fact="lord11@dignity"))
    exch = lambda p, q: c.sign[p] in [i for i in range(12) if c.SIGN_LORD[i] == q] and c.sign[q] in [i for i in range(12) if c.SIGN_LORD[i] == p]
    # Leo and Aquarius lagna: one planet rules the 2nd and 11th, so there is no pair to link (review round 2)
    literal = l2 != l11 and H[l2] == 11 and H[l11] == 2
    together_good = l2 != l11 and c.sign[l2] == c.sign[l11] and H[l2] in GOOD
    if literal or together_good:
        E.append(ev("earn.dhana_2_11", "earning", 1, 2, "classical", "BPHS 13.4", f"2nd lord {l2} and 11th lord {l11} " + ("in each other's houses" if literal else f"together in house {H[l2]}") + " (dhana yoga)", fact="link2_11"))
    elif c.linked(l2, l11):
        E.append(ev("earn.dhana_2_11", "earning", 1, 1, "interpretation", "BPHS 13.4", f"2nd lord {l2} and 11th lord {l11} joined or in mutual aspect, but not as the verse asks (exchange, or together in a kendra/trikona)", fact="link2_11"))
    if c.linked(l2, l11):
        tri = [q for q in (l5, l9) if q not in (l2, l11) and (c.linked(q, l2) or c.linked(q, l11))]
        both = l5 in tri and l9 in tri
        if tri:
            # the verse says "combined": classical only when all four lords share one sign (review 2026-12-19, part 2)
            conj = both and len({c.sign[q] for q in (l2, l11, l5, l9)}) == 1
            E.append(ev("earn.dhana_trikona", "earning", 1, 1, "classical" if conj else "interpretation", "Bhavartha Ratnakara 2.3",
                        f"that link also joins the 5th/9th lord {', '.join(tri)}" + ("" if conj else " (the verse asks for both, combined in one sign)"), fact="link2_11+trikona"))

    # ---------------- surplus (income after normal outflow): 12th house, 12th lord, the Ashtakavarga 10-11-12 rule
    jp = sav(11) > sav(10) and sav(12) < sav(11) and sav(1) > sav(12)
    if jp:
        E.append(ev("surp.sav_10_11_12", "surplus", 1, 1, "classical", "Jataka Parijata 10.56", f"Ashtakavarga: 11th ({sav(11)}) above 10th ({sav(10)}), 12th ({sav(12)}) below 11th, lagna ({sav(1)}) above 12th", fact="sav10_11_12"))
    elif sav(12) > sav(11):
        E.append(ev("surp.sav_10_11_12", "surplus", -1, 1, "interpretation", "Jataka Parijata 10.56", f"Ashtakavarga: 12th ({sav(12)}) above 11th ({sav(11)}): the verse's condition reversed", fact="sav10_11_12"))
    if l12 not in (l2, l11) and c.sign[l2] == c.sign[l11] == c.sign[l12]:
        E.append(ev("surp.l12_with_money_lords", "surplus", -1, 2, "classical", "Bhavartha Ratnakara 2.5", f"12th lord {l12} joins both the 2nd and 11th lords: not much wealth stays", fact="lord12+lords2_11"))
    elif l12 != l11 and c.linked(l11, l12):
        direct = c.sign[l11] == c.sign[l12] or (c.aspects_sign(l11, c.sign[l12]) and c.aspects_sign(l12, c.sign[l11]))
        E.append(ev("surp.l11_l12", "surplus", 1, 1, "classical" if direct else "interpretation", "Bhavartha Ratnakara 13.13",
                    f"11th lord {l11} and 12th lord {l12} linked: read as good in this text" + ("" if direct else " (linked by sign exchange, which the verse does not name)"), fact="link11_12"))
    if H[l12] in (2, 11):
        E.append(ev("surp.l12_place", "surplus", -1, 1, "classical", "Uttara Kalamrita 4.14", f"12th lord {l12} sits in house {H[l12]}: a 6/8/12 lord spoils the house it occupies", fact="lord12@place"))
    elif H[l12] in (6, 8):
        # the texts disagree: Uttara Kalamrita 4.22 (viparita, needs the lord free of other planets) vs BPHS 23.5-6 (troubled by expenses)
        free = c.alone(l12)
        E.append(ev("surp.l12_place.viparita", "surplus", 1, 1, "classical" if free else "interpretation", "Uttara Kalamrita 4.22",
                    f"12th lord {l12} in house {H[l12]}: viparita placement" + ("" if free else " (but not free of other planets, as the verse asks)"), contested="surp.l12_in_6_8", fact="lord12@place"))
        E.append(ev("surp.l12_place.bphs", "surplus", -1, 1, "classical", "BPHS 23.5-6", f"12th lord {l12} in house {H[l12]}: troubled by expenses", contested="surp.l12_in_6_8", fact="lord12@place"))
    mal12 = [q for q in c.occupants(12) if q in c.malefic]
    if mal12:
        E.append(ev("surp.malefic_in_12", "surplus", -1, 1, "interpretation", "Uttara Kalamrita 5 (house 12 list)", f"{', '.join(mal12)} in the 12th, the house of all expenses", fact="occ12"))

    # ---------------- protection against sudden loss and liabilities: the 8th lord and the 8th house
    if l8 not in (l1, l2, l11) and (H[l8] in (2, 11) or c.linked(l8, l2) or c.linked(l8, l11)):   # a lagna lord carries no 8th-lord blemish (BPHS 34)
        E.append(ev("prot.l8_on_money", "protection", -1, 1, "interpretation", "Uttara Kalamrita 5 (house 8 list)",
                    f"8th lord {l8} touches the money houses or lords: sudden costs and money loss can reach income", fact="lord8@link"))
    if H[l8] in (6, 12):
        free = c.alone(l8)
        E.append(ev("prot.viparita_8", "protection", 1, 1, "classical" if free else "interpretation", "Uttara Kalamrita 4.22",
                    f"8th lord {l8} in house {H[l8]}: viparita, setbacks tend to turn around" + ("" if free else " (not free of other planets, as the verse asks)"), fact="lord8@place"))
    if c.uncancelled_debility(l8) or c.combust_eff(l8):
        E.append(ev("prot.weak_l8", "protection", 1, 1, "interpretation", "Uttara Kalamrita 4.14", f"8th lord {l8} weak (the verse: then planets in the 8th turn helpful; read here as less harm from sudden events)", fact="lord8@dignity"))
    exch611 = l6 != l11 and exch(l6, l11)
    if exch611:
        E.append(ev("prot.exchange_6_11", "protection", -1, 1, "interpretation", "BPHS 17.26", f"6th lord {l6} and 11th lord {l11} exchange signs: the text dates a loss of wealth; read here as a lasting exposure", fact="link6_11"))
    if H[l2] in DUSTHANA and H[l11] in DUSTHANA and "Mars" in c.occupants(11) and "Rahu" in c.occupants(2):
        E.append(ev("prot.bphs13_8", "protection", -1, 2, "classical", "BPHS 13.8", "2nd and 11th lords in 6/8/12, Mars in the 11th, Rahu in the 2nd: wealth lost through authorities", fact="bphs13_8"))
    ben8 = [q for q in c.occupants(8) + c.aspected_by(8) if q in c.benefic]
    mal8 = [q for q in c.occupants(8) if q in c.malefic]
    if mal8 and not ben8:
        E.append(ev("prot.8th_unaided", "protection", -1, 1, "interpretation", "Uttara Kalamrita 5 (house 8 list)", f"{', '.join(mal8)} in the 8th with no benefic help: sudden events hit harder", fact="occ8"))

    # ---------------- debt: creation and recovery (6th lord, 6th house)
    if c.linked(l2, l11):
        spoil = [q for q in {l6, l8, l12} - {l2, l11, l1} if c.linked(q, l2) or c.linked(q, l11)]
        if spoil:
            E.append(ev("debt.dhana_spoiled", "debt_creation", 1, 1, "interpretation", "Uttara Kalamrita 4.28", f"a 6/8/12 lord ({', '.join(sorted(spoil))}) joins the 2nd-11th link (the verse dates debts to those periods and asks for strong lords; read here as a standing tendency)", fact="link2_11+dusthana"))
    if l6 not in (l1, l2, l11) and (H[l6] in (2, 11) or c.linked(l6, l2) or c.linked(l6, l11)):
        E.append(ev("debt.l6_on_money", "debt_creation", 1, 1, "interpretation", "Uttara Kalamrita 5 (house 6 list)",
                    f"6th lord {l6} (debts) touches the self or money houses (in house {H[l6]})", fact="lord6@link"))
    if H[l6] in (8, 12):
        free = c.alone(l6)
        E.append(ev("debt.l6_place", "debt_recovery", 1, 2 if free else 1, "classical" if free else "interpretation", "Uttara Kalamrita 4.22",
                    f"6th lord {l6} in house {H[l6]}: debts and enemies tend to fall away" + ("" if free else " (not free of other planets, as the verse asks)"), fact="lord6@place"))
    elif l6 != l1 and H[l6] in GOOD and not c.uncancelled_debility(l6) and c.A[l6]["shadbala_ratio"] >= 1.0:
        E.append(ev("debt.l6_strong", "debt_creation", 1, 1, "interpretation", "Uttara Kalamrita 4.11",
                    f"6th lord {l6} strong and well placed: 6th-house matters (debts, disputes, also service) grow", fact="lord6@place"))
    if l6 != l1 and (c.uncancelled_debility(l6) or c.combust_eff(l6)):
        E.append(ev("debt.l6_weak", "debt_recovery", 1, 1, "interpretation", "Uttara Kalamrita 4.14", f"6th lord {l6} weak (the verse: then planets in the 6th turn helpful; read here as debts easier to clear)", fact="lord6@dignity"))
    m6 = [q for q in c.occupants(6) if q in c.malefic and q not in ("Rahu", "Ketu")]
    if m6:
        E.append(ev("debt.malefic_in_6", "debt_recovery", 1, 1, "classical-gen", None, f"{', '.join(m6)} in the 6th (upachaya): overcomes debts and opponents", fact="occ6"))

    # ---------------- retention and accumulation (2nd lord, 2nd house, Jupiter)
    if H[l2] in GOOD or H[l2] == 2:
        E.append(ev("ret.l2_place", "retention", 1, 2, "classical", "BPHS 13.1-2", f"2nd lord {l2} in house {H[l2]}: wealth grows", fact="lord2@place"))
    elif H[l2] in DUSTHANA:
        if c.SIGNS[c.asc] == "Aries" and H[l2] == 12 and c.dignity(l2) == "exalted":
            E.append(ev("ret.l2_place", "retention", 1, 1, "classical", "Bhavartha Ratnakara 1.Mesha.7", "Aries lagna: Venus exalted in the 12th is the one good 2nd-lord-in-12th case", fact="lord2@place"))
        else:
            E.append(ev("ret.l2_place", "retention", -1, 2, "classical", "BPHS 13.1-2", f"2nd lord {l2} in house {H[l2]} (6/8/12): finances decline", fact="lord2@place"))
    ben2 = [q for q in c.occupants(2) if q in c.benefic]
    mal2 = [q for q in c.occupants(2) if q in c.malefic]
    if ben2:
        E.append(ev("ret.benefic_in_2", "retention", 1, 1, "classical", "BPHS 13.1-2", f"benefic {', '.join(ben2)} in the 2nd", fact="occ2.benefic"))
    if mal2:
        E.append(ev("ret.malefic_in_2", "retention", -1, 1, "classical", "BPHS 13.1-2", f"malefic {', '.join(mal2)} in the 2nd", fact="occ2.malefic"))
    if (l2 == "Jupiter" and H["Jupiter"] == 2) or c.sign["Jupiter"] == c.sign["Mars"]:
        E.append(ev("ret.jupiter_13_3", "retention", 1, 1, "classical", "BPHS 13.3", "Jupiter in the 2nd as its lord, or Jupiter with Mars", fact="jupiter13_3"))
    jv = all(q != l2 and (c.sign[q] == c.sign[l2] or c.aspects_sign(q, c.sign[l2])) for q in ("Jupiter", "Venus"))
    l11_trine = (H[l11] - H[l2]) % 12 in (4, 8)
    if H[l2] in KENDRA and (jv or l11_trine):
        E.append(ev("ret.l2_helped", "retention", 1, 1, "classical", "BPHS 13.5",
                    "2nd lord in a kendra " + ("joined or aspected by Jupiter and Venus" if jv else "with the 11th lord in a trine from it"), fact="lord2+helpers"))
    if H[l2] in DUSTHANA and H[l11] in DUSTHANA and mal2:
        E.append(ev("ret.bphs13_6", "retention", -1, 2, "classical", "BPHS 13.6", "2nd and 11th lords both in 6/8/12 with a malefic in the 2nd", fact="bphs13_6"))
    if sav(2) >= 29:
        E.append(ev("ret.sav_2", "retention", 1, 1, "classical-gen", None, f"Ashtakavarga: 2nd has {sav(2)} bindus (above the average of 28)", fact="sav2"))
    elif sav(2) <= 24:
        E.append(ev("ret.sav_2", "retention", -1, 1, "classical-gen", None, f"Ashtakavarga: 2nd has {sav(2)} bindus (well below the average of 28)", fact="sav2"))

    # ---------------- asset creation: acquiring land, home and vehicles (4th lord and its links)
    if H[l4] == 3:
        E.append(ev("acr.l4_place.uk", "asset_creation", 1, 1, "classical", "Uttara Kalamrita 4.11", f"4th lord {l4} in the 3rd: a growth house for the house lord", contested="acr.l4_in_3", fact="lord4@place"))
        E.append(ev("acr.l4_place.bhrigu", "asset_creation", -1, 1, "interpretation", "Bhrigu Sutras 1.43-50", f"4th lord {l4} in the 3rd: Bhrigu (in the Sun-in-4th verse) lists the 3rd as bad for land", contested="acr.l4_in_3", fact="lord4@place"))
    elif H[l4] in DUSTHANA and c.dignity(l4) in STRONG_DIG:
        E.append(ev("acr.l4_place.strong", "asset_creation", 1, 1, "classical", "Uttara Kalamrita 4.11", f"4th lord {l4} {DIG_WORD.get(c.dignity(l4), c.dignity(l4))}: home and land flourish", contested="acr.l4_strong_in_dusthana", fact="lord4@place"))
        E.append(ev("acr.l4_place.dusthana", "asset_creation", -1, 1, "classical", "Uttara Kalamrita 4.10", f"4th lord {l4} in house {H[l4]}: own land and home come with difficulty", contested="acr.l4_strong_in_dusthana", fact="lord4@place"))
    elif H[l4] in GOOD | {11} or c.dignity(l4) in STRONG_DIG:
        E.append(ev("acr.l4_place", "asset_creation", 1, 2, "classical", "Uttara Kalamrita 4.11", f"4th lord {l4} in house {H[l4]}" + (f", {DIG_WORD.get(c.dignity(l4), c.dignity(l4))}" if c.dignity(l4) in STRONG_DIG else "") + ": home and land flourish", fact="lord4@place"))
    elif H[l4] in DUSTHANA:
        E.append(ev("acr.l4_place", "asset_creation", -1, 2, "classical", "Uttara Kalamrita 4.10", f"4th lord {l4} in house {H[l4]}: own land and home come with difficulty", fact="lord4@place"))
    mal_with_4l = [q for q in c.with_(l4) if q in c.malefic]
    if mal_with_4l and not ben_touch(l4):
        E.append(ev("acr.l4_malefic_company", "asset_creation", -1, 1, "interpretation", "Bhrigu Sutras 1.43-50", f"4th lord {l4} with {', '.join(mal_with_4l)} and no benefic help: own land harder to get", fact="lord4+malefics"))
    if l4 != "Mars" and c.sign["Mars"] == c.sign[l4]:
        E.append(ev("acr.mars_with_l4", "asset_creation", 1, 1, "classical", "Bhavartha Ratnakara 13.9", "Mars joined with the 4th lord: houses and lands", fact="lord4+mars"))
    if l4 != "Moon" and c.linked(l4, "Moon"):
        E.append(ev("acr.moon_with_l4", "asset_creation", 1, 1, "classical", "Bhavartha Ratnakara 4.6", f"4th lord {l4} linked with the Moon: fine vehicles", fact="lord4+moon"))
    occ4 = c.occupants(4)
    if (l4 in occ4 or l1 in occ4) and any(q in c.benefic for q in c.aspected_by(4)):
        E.append(ev("acr.4th_own_lord", "asset_creation", 1, 1, "classical", "BPHS 15.2", "4th house holds its own lord or the lagna lord, with a benefic aspect: full residential comfort", fact="occ4.lord"))
    if l10 != l4 and c.sign[l10] == c.sign[l4] and H[l4] in GOOD:
        E.append(ev("acr.l10_with_l4", "asset_creation", 1, 1, "classical", "BPHS 15.4", f"10th lord {l10} with the 4th lord {l4} in house {H[l4]}: fine houses", fact="link4_10"))
    if l4 != l11 and exch(l4, l11):
        E.append(ev("acr.exchange_4_11", "asset_creation", 1, 1, "classical", "BPHS 15.10-14", f"4th lord {l4} and 11th lord {l11} exchange signs: vehicles", fact="link4_11"))
    if l4 != l9 and exch(l4, l9):
        E.append(ev("acr.exchange_4_9", "asset_creation", 1, 1, "classical", "Bhavartha Ratnakara 4.10", f"4th lord {l4} and 9th lord {l9} exchange signs: fortune and vehicles", fact="link4_9"))
    elif l4 != l9 and H[l4] == 1 and H[l9] == 1:
        E.append(ev("acr.l4_l9_in_lagna", "asset_creation", 1, 1, "classical", "Bhavartha Ratnakara 4.1", f"4th lord {l4} and 9th lord {l9} together in the lagna: fortune and vehicles", fact="link4_9"))

    # ---------------- asset preservation: keeping what is built (what touches the 4th house itself)
    s4 = c.sign_of_house(4)
    dus_lords = {l6: 6, l8: 8, l12: 12}
    for q in [x for x in c.P if x not in (l4, l1) and (c.house[x] == 4 or c.aspects_sign(x, s4))]:
        why = []
        if q in dus_lords and q not in (l4, l1):
            why.append(f"{dus_lords[q]}th lord")
        if q == "Saturn":
            why.append("Saturn")
        if why:
            how = "sits in" if c.house[q] == 4 else "aspects"
            E.append(ev("apr.afflictor_on_4", "asset_preservation", -1, 1, "classical", "Uttara Kalamrita 4.14",
                        f"{q} ({' and '.join(why)}) {how} the 4th: what is built there is harder to keep", fact=f"on4:{q}"))
        elif q in c.benefic:
            E.append(ev("apr.benefic_on_4", "asset_preservation", 1, 1, "interpretation", "Uttara Kalamrita 4.11",
                        f"benefic {q} {'in' if c.house[q] == 4 else 'aspecting'} the 4th: the house is protected", fact=f"on4:{q}"))
    side = lambda sg: [q for q in c.malefic if q not in ("Rahu", "Ketu") and c.sign[q] == sg % 12]
    a_, b_ = side(s4 - 1), side(s4 + 1)
    if a_ and b_:
        E.append(ev("apr.hemmed_4", "asset_preservation", -1, 1, "classical", "Bhavartha Ratnakara 13.12", f"the 4th is hemmed between malefics ({', '.join(a_)} / {', '.join(b_)})", fact="hem4"))

    # ---------------- dispositors of the money and home lords (Jataka Parijata 11.10, 11.35)
    for h, dim in ((10, "earning"), (11, "earning"), (2, "retention"), (4, "asset_creation")):
        lh = L(h)
        if h == 11 and l11 == l10:
            continue
        d_ = c.dispositor(lh)
        if d_ == lh:
            continue        # own sign: already read as the lord's dignity or placement
        pid = {10: "earn.l10_dispositor", 11: "earn.l11_dispositor", 2: "ret.l2_dispositor", 4: "acr.l4_dispositor"}[h]
        if H[d_] in DUSTHANA:
            E.append(ev(pid, dim, -1, 1, "classical", "Jataka Parijata 11.10", f"{h}th lord {lh} sits in {d_}'s sign, and {d_} is in house {H[d_]}: the {h}th is weakened", fact=f"lord{h}@dispositor"))
        elif c.dignity(d_) in STRONG_DIG:
            E.append(ev(pid, dim, 1, 1, "classical", "Jataka Parijata 11.10", f"{h}th lord {lh} sits in {d_}'s sign, and {d_} is {DIG_WORD.get(c.dignity(d_), c.dignity(d_))}: the {h}th is strengthened", fact=f"lord{h}@dispositor"))

    # ---------------- hora (D2) of the malefics (Brihat Jataka 21.4-5); planet horas do not move with birth time
    # BJ 21.4: malefics in the Sun's hora of odd signs -> wealthy, strong. BJ 21.5: malefics in the Moon's hora and
    # benefics in the Sun's hora -> the opposite. Each placement is classical; weighing them against each other when
    # both kinds are present (by count) is OUR step, so a mixed chart is labelled interpretation.
    MAL, BEN = ("Sun", "Mars", "Saturn"), ("Jupiter", "Venus")
    # BJ 21.4 second half (brihat_jataka_b_21_7): benefics in the Moon's hora of even signs -> fortunate (review 2)
    up = [q for q in MAL if c.hora(q) == "Sun" and c.sign[q] % 2 == 0] + [q for q in BEN if c.hora(q) == "Moon" and c.sign[q] % 2 == 1]
    down = [q for q in MAL if c.hora(q) == "Moon"] + [q for q in BEN if c.hora(q) == "Sun"]
    if len(up) != len(down):
        sg = 1 if len(up) > len(down) else -1
        mixed = bool(up) and bool(down)
        # BJ 21.4b says benefics there make one "fortunate", not "wealthy": counting them under earning is our reading
        mixed = mixed or any(q in BEN for q in up)
        E.append(ev("earn.hora_bj21", "earning", sg, 1, "interpretation" if mixed else "classical", "Brihat Jataka 21.4" if sg > 0 else "Brihat Jataka 21.5",
                    f"malefics in the Sun's hora of odd signs or benefics in the Moon's hora of even signs: {', '.join(up) or 'none'}; malefics in the Moon's hora or benefics in the Sun's hora: {', '.join(down) or 'none'}"
                    + (" (both present: weighed by count, our step)" if mixed else ""), fact="hora:malefics"))

    # one planet ruling two money houses: its placement/dignity is read once per house (see module note)
    lf = lambda i: (L(int(i["fact"][4:i["fact"].index("@")])), i["fact"].split("@")[1]) if i.get("fact", "").startswith("lord") and "@" in i["fact"] and i["fact"][4:i["fact"].index("@")].isdigit() else None
    dims_of = {}
    for i in E:
        if lf(i):
            dims_of.setdefault(lf(i), set()).add(i["dim"])
    for i in E:
        k = lf(i)
        if k and len(dims_of[k]) > 1:
            hs = [h for h in range(1, 13) if L(h) == k[0]]
            i["dual_lord"] = f"{k[0]} rules houses {', '.join(map(str, hs))}; its {k[1]} is read once for each"
        if i["id"] == "earn.l11_place" and i["sign"] < 0 and H[l11] == 12:
            i["conflict"] = "Bhavartha Ratnakara 13.13 reads the 11th lord in the 12th as good; the texts disagree"
        i["src"] = src_of(i["id"])       # unique corpus ids (rule_registry.py); tests check every one
    return E


def _rate(E):
    by = {d: [i for i in E if i["dim"] == d] for d in DIMS}
    out = {}
    for d, items in by.items():
        if d == "debt_creation":   # no item = no indication, never a reassuring "Low" (review round 2)
            out[d] = band(items, "High", "Medium", "Low", cut=2) if items else "No indication"
        else:
            out[d] = band(items)
    return out, by


def wealth(b, on: str, window: int = TIME_WINDOW) -> dict:
    """Separate money ratings with their evidence, plus a birth-time check (+-window minutes). Asset appreciation and
    access are always "Unknown" (no verse); "assets" is the old combined view of creation and preservation."""
    c = ChartFacts(b, on)
    E = evidence(c)
    rating, by = _rate(E)
    shifted = {}
    for m in (-window, window):
        shifted[m] = _rate(evidence(ChartFacts(shift(b, m), on)))[0]
    stable = {d: all(shifted[m][d] == rating[d] for m in shifted) for d in DIMS}
    contested = sorted({i["contested"] for i in E if i.get("contested")})
    D = _dist()
    rel = {d: (relative(net(by[d]), D[d]) if by[d] else ("no indication", None)) for d in DIMS} if D else None
    # earning vs keeping is judged from each dimension's PLACE among random charts, not the absolute bands, because
    # the earning rules fire far more often than the asset rules (review 2026-12-19, objection 3)
    kd = [rel[d][1] for d in ("surplus", "retention", "asset_creation", "asset_preservation") if rel and rel[d][1] is not None]
    if rel and rel["earning"][1] is not None and kd:
        keep = sum(kd) / len(kd)
        diff = rel["earning"][1] - keep
        contrast = ("earning looks stronger than keeping: income may come more easily than it stays" if diff >= .25 else
                    "keeping looks stronger than earning: modest income, but what comes tends to stay" if diff <= -.25 else
                    "earning and keeping point the same way")
    elif not rel:
        contrast = "unknown (baseline missing: run tools/career_baseline.py)"
    else:
        contrast = "not judged: no earning or keeping rule applies to this chart"
    legacy = band(by["asset_creation"] + by["asset_preservation"])
    return {"ratings": {**rating, "assets": legacy, **{d: "Unknown" for d in UNKNOWN_DIMS}}, "relative": rel,
            "unknown_dims": UNKNOWN_DIMS, "asset_split_note": ASSET_SPLIT_NOTE,
            "legacy": {"assets": "kept for older readers: one band over asset_creation and asset_preservation items (no item counted twice)"},
            "one_sided": {"debt_recovery": "has only helping rules: it can be Strong, Mixed or No indication, never Weak",
                          "debt_creation": "has only risk rules: it can be High, Medium or No indication"}, "evidence": by, "net": {d: net(by[d]) for d in DIMS},
            "time_check": {"window_min": window, "stable": stable, "at_minus": shifted[-window], "at_plus": shifted[window]},
            "earning_vs_wealth": contrast, "contested": contested,
            "unknown": ["income amount", "household and lifestyle costs", "tax", "existing obligations", "size and odds of shocks",
                        "returns on assets"],
            "status": "traditional reading of tendencies; not a financial forecast; predictive accuracy not established",
            "method": "engine/wealth.py; each fact counted once in one dimension; bands from signed whole-number weights; "
                      "'relative' places each net among 3,000 random charts, because some classical rules fire far more often "
                      "than others (e.g. the 4th-lord affliction rule), so an absolute band alone over- or under-states"}


if __name__ == "__main__":
    import json, sys
    from chart import BirthData
    a = sys.argv[1:]
    if not a:
        b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)   # fictional sample
    else:
        y, m, d = map(int, a[0].split("-")); hh, mm = map(int, a[1].split(":"))
        b = BirthData(y, m, d, hh, mm, float(a[2]), float(a[3]), float(a[4]))
    print(json.dumps(wealth(b, "2026-12-19"), indent=1, ensure_ascii=False))
