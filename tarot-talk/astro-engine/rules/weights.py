"""
All weights in one place, with the reason for each and its priority tier.

HOW PRIORITY WORKS (best practice = hybrid, not one method):
  Tier 0  SAFETY GATES   hard yes/no rules. Nothing can outweigh them.
                         (e.g. never strengthen a planet that harms the chart)
  Tier 1  PROMISE        what the birth chart can give at all:
                         functional nature by lagna (BPHS 34), house lords,
                         yogas. "What is not promised, no dasha can give."
  Tier 2  CAPACITY       how strongly a planet can deliver: Shadbala,
                         dignity, combustion. MULTIPLIES Tier 1, it never
                         flips the sign. A strong malefic = bigger harm.
  Tier 3  TIMING         dasha / antardasha switch promises on. Multiplier.
  Tier 4  TRIGGER        transits + Ashtakavarga bindus. Small modulation.

  Net effect of a planet  E = F (direction, -1.5..+1.5) x S (strength 0.4..1.8)
  So: good planet + strong  -> big +      good planet + weak  -> small +
      bad planet  + strong  -> big -      ("good planet, wrong tilt = lethal")
      bad planet  + weak    -> small -

These are expert priors built on the texts, NOT learned from outcomes.
Every number is tunable and every result shows which numbers produced it.
"""

TIERS = ["0_safety_gate", "1_promise", "2_capacity", "3_timing", "4_trigger"]

FUNCTIONAL = {  # Tier 1. From the BPHS ch.34 lagna tables (text first)
    "auspicious": (+1.0, "BPHS 34: listed as auspicious for this lagna"),
    "yogakaraka": (+1.5, "BPHS 34.13: owns kendra+kona; strongest benefic"),
    "malefic": (-1.0, "BPHS 34: listed as malefic for this lagna"),
    "mixed": (-0.25, "BPHS 34: 'somewhat inauspicious'/'meddling'"),
    "neutral": (0.0, "BPHS 34: listed neutral"),
}
DERIVED = {  # Tier 1. Used only where BPHS 34 is silent (BPHS 34.2-7 rules)
    "kona_lord": +1.0, "lagna_lord": +1.0,
    "kendra_lord_natural_benefic": -0.5,   # kendradhipati dosha
    "kendra_lord_natural_malefic": 0.0,    # malefic loses harm, not good
    "trishadaya_lord": -1.0,               # 3, 6, 11
    "eighth_lord": -1.0,                   # 0 for Sun/Moon (34.7)
    "second_twelfth_lord": 0.0,            # by association
    "kendra_and_kona": +1.5,               # yogakaraka
}
MARAKA_HEALTH_FLAG = -0.25   # added only in health domain during its dasha

STRENGTH = {  # Tier 2
    "ratio_min": 0.4, "ratio_max": 1.8,     # clip Shadbala ratio
    "combust_factor": 0.6,                  # combust planet delivers less
    "node_from_dispositor": 0.9,            # Rahu/Ketu borrow dispositor S
}
NODES = {
    "dispositor_share": 0.75,      # BPHS 34.16: results of sign lord/house
    "conjunct_share": 0.5,
    "kendra_kona_link_bonus": 0.5,  # BPHS 34.17
    "dusthana_unaided": -0.5,       # BPHS 44.23: Rahu in 6/8/12 no benefic
}

HOUSE = {  # how a house (bhava) score is built; weights sum to 1
    "lord": 0.32, "occupants": 0.22, "aspects": 0.13, "sav": 0.13,
    "karaka": 0.08, "network": 0.12,   # network = multi-step chains only
}
LORD_PLACEMENT = {1: 0.5, 4: 0.5, 7: 0.5, 10: 0.5, 5: 0.5, 9: 0.5,
                  2: 0.25, 11: 0.25, 3: 0.0, 6: -0.75, 8: -0.75, 12: -0.75}
VIPARITA_BONUS = 0.5    # dusthana lord in dusthana
OCCUPANT = {"natural_benefic": +0.5, "natural_malefic": -0.5,
            "malefic_in_upachaya": +0.25}   # 3, 6, 10, 11
ASPECT_SCALE = 0.5      # an aspect counts half an occupant
SAV_CENTER, SAV_SCALE = 28, 10   # SAV 28 = average house

DASHA = {"md": 0.6, "ad": 0.4,
         "ad_in_6_8_12_from_md": -0.25, "ad_in_kendra_kona_from_md": +0.15,
         "active_boost": 1.5,
         "ad_hostile": -0.2}     # Phaladeepika 20.28   # yoga/remedy priority when lord is running

YOGA_RELATION = {"exchange": 1.0, "conjunction": 0.9, "mutual_aspect": 0.8}
YOGA_DORMANT = 0.5     # yoga not in its dasha: half weight

REMEDY_EASE = {  # cheaper, safer, easier first
    "behaviour": 1.0, "mantra": 0.9, "daan": 0.85, "lalkitab": 0.8,
    "fast": 0.6, "gemstone": 0.35,
}
REMEDY = {
    "gem_min_F": 0.5,            # Tier 0: gem only for clear benefics
    "daan_block_E": 0.5,         # Tier 0: don't give away a helping planet
    "strengthen_need_cap": 1.0,
}

LABELS = [(-9, -1.0, "very challenging", "बहुत कठिन"),
          (-1.0, -0.35, "challenging", "कठिन"),
          (-0.35, 0.35, "mixed", "मिश्रित"),
          (0.35, 1.0, "favourable", "शुभ"),
          (1.0, 9, "very favourable", "अति शुभ")]


def label(x):
    for lo, hi, en, hi_ in LABELS:
        if lo <= x < hi:
            return en, hi_
    return "mixed", "मिश्रित"

RELATION_MOD = {   # Tier 2 capacity changes from relationships (multiply S)
    "war_loser": 0.6,        # loses graha yuddha (within 1 degree)
    "eclipsed": 0.8,         # Sun/Moon with Rahu/Ketu
    "papa_kartari": 0.85,    # hemmed between harmful planets
    "shubha_kartari": 1.1,   # hemmed between helpful planets
    "vargottama": 1.1,       # same sign in D1 and D9
    "decay": 0.5,            # each extra step in a chain counts half
    "max_steps": 3,          # chains up to 3 links
    "network_scale": 1.0,
}
ASSOCIATION = {   # BPHS 34: Mercury and 2nd/12th lords act by association
    "share": 0.5,
}

DAILY = {   # personal day score (each part is roughly -1..+1)
    "tarabala": 0.20,       # Muhurta texts: tara + chandra are the personal gates
    "chandrabala": 0.15,
    "moon_bindus": 0.10,    # Moon's transit sign bindus in natal Moon AV
    "dasha_chain": 0.30,    # running MD/AD/PD/SD/prana lords' net effects
    "panchang": 0.10,       # tithi (rikta = 4, 9, 14, amavasya) + nitya yoga
    "fast_transits": 0.15,  # Sun, Mars, Mercury, Venus from natal Moon
    "dasha_level_weights": [0.30, 0.25, 0.20, 0.15, 0.10],
}

TIER = {"A": 1.0, "B": 0.7, "C": 0.4, "D": 0.3}   # source weight (D = folk tradition) for adopted teacher-note rules
NOTES = {   # values for rules adopted from the teacher's notes (see rules/teacher_notes.py)
    "mks": 0.85,                 # marana karaka sthana (tier B)
    "pushkara": 1.1,             # pushkara navamsa / bhaga (tier B)
    "nb_step": 0.1, "nb_max": 1.3,   # each neecha-bhanga condition (tier A)
    "lord_from_house_bad": -0.35,    # lord 6/8/12 from its own house (tier B: 0.5 x 0.7)
    "lord_from_house_good": 0.15,
    "assoc_kona": 0.1, "assoc_dusthana": -0.1,   # dasha companions (tier A)
    "badhaka_dasha": -0.1,           # badhaka lord's period (tier A, small)
}

SOLVER = {   # how much each factor counts in a problem diagnosis (sum 1.0)
    "house_promise": 0.20,   # Tier 1: what the chart promises for the problem houses
    "house_lords": 0.15,
    "karakas": 0.10,
    "yogas": 0.08,
    "kp_promise": 0.12,      # KP cusp sub-lord promise
    "dasha_now": 0.20,       # Tier 3: is it switched on now
    "transit_now": 0.08,     # Tier 4
    "year": 0.07,            # annual chart
}
REMEDY_EFFICACY = {   # tradition-based priority of remedy types (not measured)
    "practical": 1.0,     # karma/purushartha comes first; also the only evidence-based lever
    "mantra": 0.9,        # BPHS 84: japa is the core shanti
    "homa": 0.85,         # BPHS 84.21-22
    "behaviour": 0.8,
    "gem": 0.8,           # strengthens only; gated
    "daan": 0.75,         # BPHS 84.25
    "puja_stotra": 0.7,
    "domain": 0.7,
    "lal_kitab": 0.6,
    "fast": 0.5,
}

VALIDATE = {   # timing activation (to be calibrated on real event data)
    "levels": (0.5, 0.3, 0.2),     # MD, AD, PD
    "dasha": 0.6, "double_transit": 0.25, "slow_transit": 0.15,
}
