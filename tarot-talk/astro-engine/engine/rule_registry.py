"""Registry of every rule used by the wealth, work-structure and profession-combination readings (audit part 2,
2026-12-19).

Each rule id maps to the corpus entries it rests on (`src`: unique ids from rules/corpus/*.json, never the shared
`ref` string) and the verse's own conditions in plain words. An item may still carry the human `ref` for display;
`src` is what tests check. A rule with layer "classical" must have at least one src, and its conditions must be the
verse's (tests/test_rule_conditions.py builds charts that meet and break each condition one at a time).

"interpretation" rules may cite a verse they extend; their src points at that verse, and the note says what we added.
"""
from __future__ import annotations

R = {}


def rule(id_, src, conditions, note=""):
    R[id_] = {"src": list(src), "conditions": conditions, "note": note}


# ---------------- earning
rule("earn.l10_place", ["bphs_w5a_21_5"], "10th lord with a benefic or in a good house: steady gains; the reverse gives the opposite",
     "good house read as kendra, trikona, 3rd or 11th (Uttara Kalamrita 4.11's list); reverse read as 6/8/12")
rule("earn.l10_dignity", ["uttara_kalamrita_4_13", "uttara_kalamrita_4_10"], "house lord in own/exaltation sign increases the house; debilitated loses it")
rule("earn.l11_place", ["bphs_w5a_22_2", "bphs_w5a_22_12"], "11th lord in the 11th, a kendra or trine: many gains; in 6/8/12 WITH a malefic: no gains")
rule("earn.l11_dignity", ["bphs_w5a_22_3", "bphs_w5a_22_12"], "11th lord exalted (even if combust): many gains; debilitated or combust: no gains")
rule("earn.dhana_2_11", ["bphs_w5a_13_5"], "2nd lord in the 11th and 11th lord in the 2nd, or both together in a kendra or trine")
rule("earn.dhana_trikona", ["bhavartha_ratnakara_2_3"], "2nd and 11th lords combined with the 5th AND 9th lords")
rule("earn.l10_dispositor", ["jataka_parijata_d_11_10", "jataka_parijata_d_11_35"],
     "dispositor of a bhava lord badly placed (6/8/12): bhava weak; exalted or own sign: bhava strong",
     "friendly-sign case not used (needs the friendship table per planet, kept for a later pass)")
rule("earn.l11_dispositor", ["jataka_parijata_d_11_10", "jataka_parijata_d_11_35"], "as earn.l10_dispositor, for the 11th lord")
rule("earn.hora_bj21", ["brihat_jataka_b_21_6", "brihat_jataka_b_21_7", "brihat_jataka_b_21_8"],
     "malefics (Sun, Mars, Saturn) in the Sun's hora of odd signs: wealthy; malefics in the Moon's hora: the reverse")

# ---------------- surplus
rule("surp.sav_10_11_12", ["jataka_parijata_d_10_56"], "11th more bindus than 10th, 12th fewer than 11th, lagna more than 12th")
rule("surp.l12_with_money_lords", ["bhavartha_ratnakara_2_5"], "2nd and 11th lords joined with the 12th lord: not much wealth")
rule("surp.l11_l12", ["bhavartha_ratnakara_13_12"], "11th and 12th lords joined or in mutual aspect: good")
rule("surp.l12_place", ["uttara_kalamrita_4_14"], "a 6/8/12 lord occupying a house spoils it (here the 2nd or 11th)")
rule("surp.l12_place.viparita", ["uttara_kalamrita_4_26"], "12th lord in the 6th or 8th, free from other planets: viparita")
rule("surp.l12_place.bphs", ["bphs_w5a_23_3"], "12th lord in the 6th or 8th: troubled by expenses")
rule("surp.malefic_in_12", ["uttara_kalamrita_5_20"], "12th house signifies expenses", "that a malefic there raises spending is our reading")

# ---------------- protection
rule("prot.l8_on_money", ["uttara_kalamrita_5_12"], "8th house signifies money loss", "8th lord linked to the money lords read as exposure: ours")
rule("prot.viparita_8", ["uttara_kalamrita_4_26"], "8th lord in the 12th or 6th, free from other planets: viparita")
rule("prot.weak_l8", ["uttara_kalamrita_4_15"], "6/8/12 lords weak: planets in those houses turn helpful", "read as less harm from sudden events: ours")
rule("prot.exchange_6_11", ["bphs_w5a_17_29"], "exchange of 11th and 6th lords: loss of wealth in the 31st year", "read as a lasting exposure: ours")
rule("prot.bphs13_8", ["bphs_w5a_13_9"], "2nd and 11th lords in 6/8/12, Mars in the 11th, Rahu in the 2nd: wealth lost through the state")
rule("prot.8th_unaided", ["uttara_kalamrita_5_12"], "8th house signifies sudden loss", "malefic there without benefic help: ours")

# ---------------- debt
rule("debt.dhana_spoiled", ["uttara_kalamrita_4_34"], "a 6/8/12 lord joining the 2-5-9-11 link: debts in those dasas", "read as a standing tendency: ours")
rule("debt.l6_on_money", ["uttara_kalamrita_5_8"], "6th house signifies debts", "6th lord on the money houses: ours")
rule("debt.l6_place", ["uttara_kalamrita_4_26"], "6th lord in the 8th or 12th, free from other planets: viparita")
rule("debt.l6_strong", ["uttara_kalamrita_4_11"], "a strong, well placed house lord makes its house prosper", "6th house prospering read as more debts and disputes: ours")
rule("debt.l6_weak", ["uttara_kalamrita_4_15"], "6/8/12 lords weak: planets in those houses turn helpful", "read as debts easier to clear: ours")
rule("debt.malefic_in_6", [], "malefics do well in upachaya houses (general principle)", "verse not yet in our corpus")

# ---------------- retention
rule("ret.l2_place", ["bphs_w5a_13_1", "bphs_w5a_13_2", "bhavartha_ratnakara_1_7"],
     "2nd lord in the 2nd, a kendra or trine: wealth grows; in 6/8/12: finances decline (Aries: Venus exalted in the 12th is good)")
rule("ret.benefic_in_2", ["bphs_w5a_13_3"], "a benefic in the 2nd gives wealth")
rule("ret.malefic_in_2", ["bphs_w5a_13_3"], "a malefic in the 2nd destroys wealth")
rule("ret.jupiter_13_3", ["bphs_w5a_13_4"], "Jupiter in the 2nd as its lord, or Jupiter with Mars: wealthy")
rule("ret.l2_helped", ["bphs_w5a_13_6"], "2nd lord in a kendra with the 11th lord in a trine from it, or joined/aspected by Jupiter AND Venus")
rule("ret.bphs13_6", ["bphs_w5a_13_7"], "2nd and 11th lords both in 6/8/12 with a malefic in the 2nd: penniless")
rule("ret.sav_2", [], "a house with more than 28 bindus prospers (general Ashtakavarga principle)", "verse not yet in our corpus")
rule("ret.l2_dispositor", ["jataka_parijata_d_11_10", "jataka_parijata_d_11_35"], "as earn.l10_dispositor, for the 2nd lord")

# ---------------- asset creation (land, home, vehicles)
rule("acr.l4_place", ["uttara_kalamrita_4_11", "uttara_kalamrita_4_10"], "house lord in kendra/trikona/3/11 or own/exalted: the house prospers; in 6/8/12: lost")
rule("acr.l4_place.uk", ["uttara_kalamrita_4_11"], "4th lord in the 3rd: a growth house for the house lord")
rule("acr.l4_place.bhrigu", ["bhrigu_sutras_1_23"], "4th lord in 3, 6, 8 or 12: no own land", "the verse sits under Sun in the 4th; we apply it generally")
rule("acr.l4_place.strong", ["uttara_kalamrita_4_11"], "4th lord exalted or own sign: the house prospers")
rule("acr.l4_place.dusthana", ["uttara_kalamrita_4_10"], "4th lord in 6/8/12: the house is lost")
rule("acr.l4_malefic_company", ["bhrigu_sutras_1_23"], "4th lord with malefics: poor conveyance, no own land, lives in others' houses",
     "the verse sits under Sun in the 4th; we apply it generally and only when no benefic helps")
rule("acr.mars_with_l4", ["bhavartha_ratnakara_13_9"], "Mars joined with the 4th lord: houses and lands")
rule("acr.moon_with_l4", ["bhavartha_ratnakara_4_6"], "4th lord linked with the Moon: fine vehicles")
rule("acr.4th_own_lord", ["bphs_w5a_15_1"], "4th house holding its own lord or the lagna lord, aspected by a benefic: full residential comfort")
rule("acr.l10_with_l4", ["bphs_w5a_15_3"], "10th lord with the 4th lord in a kendra or trine: beautiful mansions")
rule("acr.exchange_4_11", ["bphs_w5a_15_12"], "exchange of 4th and 11th lords: vehicles")
rule("acr.exchange_4_9", ["bhavartha_ratnakara_4_10"], "exchange of 4th and 9th lords: fortune and vehicles")
rule("acr.l4_l9_in_lagna", ["bhavartha_ratnakara_4_1"], "4th and 9th lords combined in the lagna: fortune and vehicles")
rule("acr.l4_dispositor", ["jataka_parijata_d_11_10", "jataka_parijata_d_11_35"], "as earn.l10_dispositor, for the 4th lord")

# ---------------- asset preservation
# No verse we hold separates GETTING property from KEEPING it. Sorting 4th-lord rules into asset_creation and rules
# about what touches the 4th house into asset_preservation is OUR split (each verse is still cited for its condition).
ASSET_SPLIT_NOTE = "creation (4th lord) vs preservation (the 4th house itself) is our split; the verses do not make it"
rule("apr.afflictor_on_4", ["uttara_kalamrita_4_14", "bhavartha_ratnakara_13_7", "bhavartha_ratnakara_4_9"],
     "a 6/8/12 lord occupying or aspecting a house spoils it; the house Saturn occupies or aspects is defective; Saturn in the 4th: old run-down houses")
rule("apr.hemmed_4", ["bhavartha_ratnakara_13_11"], "a house, its lord or its karaka hemmed between malefics gives evil")
rule("apr.benefic_on_4", ["uttara_kalamrita_4_11"], "a house lord aspected by benefics: the house prospers",
     "the verse speaks of the house LORD; applying it to benefics on the 4th house itself is our reading (layer interpretation)")

# ---------------- work structure (career_fit.structure_evidence)
rule("st.bj23_17", ["brihat_jataka_b_23_39"], "Sun, Saturn or Mars in the 10th without benefic aspect: works in service")
rule("st.link_6_10", ["uttara_kalamrita_5_16"], "10th house signifies service", "6-10 lord link read as service: ours")
rule("st.l1_strong", ["uttara_kalamrita_4_11", "uttara_kalamrita_4_10"], "house lord strong and well placed: the house prospers", "the self prospering read as own enterprise: ours")
rule("st.l1_l10", ["bphs_w5a_21_23"], "judge the 10th by the relation of lagna lord and 10th lord", "read as work carrying your own name: ours")
rule("st.l3", ["uttara_kalamrita_4_11"], "house lord well placed: the house prospers", "3rd (effort) read as own practice: ours")
rule("st.l7", ["bphs_w5a_18_5", "bphs_w5a_18_6"], "strong 7th lord with a benefic: wealthy, honoured (the verse is about the spouse)", "applied to business partners: ours")
rule("st.mal7", ["bphs_w5a_18_17"], "7th house or lord with a malefic: evils to the wife", "applied to business partners: ours")


def src_of(item_id: str) -> list:
    """Corpus ids behind an evidence item id (wealth/structure items; capital items reuse the wealth reading)."""
    if item_id in R:
        return R[item_id]["src"]
    return []
