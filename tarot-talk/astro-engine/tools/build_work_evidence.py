"""Build rules/work_evidence.json: the astrological evidence for each work characteristic and subject (audit part 5).

Run: python3 tools/build_work_evidence.py    (after tools/build_work_ontology.py)

Every mapping carries one of four classes (the owner's scheme, 19 Dec 2026):
  1 direct      a verse that names the characteristic UNDER A CONDITION (a placement, a conjunction, an aspect, the
                livelihood planet). It applies only on charts that meet the condition, and is silent elsewhere.
                Harvested from the hora texts by the lexicon below; each hit keeps its verse id, its condition text and
                the parsed atoms (engine/work_verses.parse), or atoms null when the condition is not one we read exactly.
  2 classical   a classical list of what a planet signifies (Phaladeepika 2.1-7, Brihat Jataka 2.1, Jataka Parijata
                2.2, Hora Sara 2.20-23, Phaladeepika 2.16) read as "this planet stands for this characteristic". The
                verse gives no condition and does not speak of careers: using it to read a work characteristic from the
                planet's condition is OUR generalisation (disclosed on every entry).
  3 modern      modern astrology convention with no verse in our corpus (the part 4 'modern_significators', moved to the
                characteristics they really meant). Switchable layer, as before.
  4 unknown     nothing in the corpus and no convention we hold. Reported as not assessable; no planet is invented.

Excluded on purpose: varna (caste) verses (Brihat Jataka 2.8 and parallels): the engine never gives verdicts by caste.
Lal Kitab is a separate 20th-century system and is not mined here. Woman-only trimshamsha verses are skipped
(their condition includes the native's sex and they speak of conduct, not work).
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine"), os.path.join(HERE, "..", "rules")]
from corpus_loader import load_all  # noqa: E402
import work_verses as WV  # noqa: E402

OUT = os.path.join(HERE, "..", "rules", "work_evidence.json")
ONT = os.path.join(HERE, "..", "rules", "work_ontology.json")
VERSION = "2026-12-19.p5.2"
BOOKS = ("saravali", "brihat_jataka", "jataka_parijata", "hora_sara", "phaladeepika", "bphs", "uttara_kalamrita",
         "bhrigu_sutras", "chamatkar_chintamani", "bhavartha_ratnakara")

# ---------------------------------------------------------------- class 2: planet signification lists
# (planet, corpus id, the verse's own words, [targets])
G = "our generalisation: the verse lists what the planet signifies; reading the characteristic from the planet's condition is ours"
GN = ("our generalisation of a verse on the planet's own nature (Hora Sara 2: form and temperament, not a signification list); "
      "reading it as a work characteristic of the native is ours")
CLASS2 = [
    ("Sun", "phaladeepika_a_2_1", "government service, power", ["public_authority", "env_public_office"]),
    ("Sun", "phaladeepika_a_2_1", "copper", ["subj_metals_iron"]),
    ("Sun", "phaladeepika_a_2_1", "gold", ["subj_precious_metals"]),
    ("Sun", "phaladeepika_a_2_1", "Shiva work, homa, temples", ["subj_religious_rites"]),
    ("Sun", "phaladeepika_a_2_1", "forest/hill travel", ["env_outdoor"]),
    ("Sun", "brihat_jataka_a_2_1", "Sun and Moon kings", ["public_authority"]),
    ("Moon", "brihat_jataka_a_2_1", "Sun and Moon kings", ["public_authority"]),
    ("Sun", "jataka_parijata_2_2", "Sun and Moon are rulers", ["public_authority"]),
    ("Moon", "jataka_parijata_2_2", "Sun and Moon are rulers", ["public_authority"]),
    ("Moon", "phaladeepika_a_2_2", "farming, fruit, flowers", ["subj_crops_farming"]),
    ("Moon", "phaladeepika_a_2_2", "grain, sweets, good meals", ["subj_food_grain"]),
    ("Moon", "phaladeepika_a_2_2", "pearls", ["subj_gems_jewellery"]),
    ("Moon", "phaladeepika_a_2_2", "silver", ["subj_precious_metals"]),
    ("Moon", "phaladeepika_a_2_2", "milk, cows", ["subj_dairy_livestock"]),
    ("Moon", "phaladeepika_a_2_2", "cloth", ["subj_textiles_clothing"]),
    ("Moon", "phaladeepika_a_2_2", "water, sea bath", ["subj_water_marine", "env_water"]),
    ("Moon", "phaladeepika_a_2_2", "women", ["subj_people_households"]),
    ("Moon", "hora_sara_a_2_20", "skilled in policy", ["judgement_decisions"]),
    ("Mars", "phaladeepika_a_2_3", "strength, energy", ["physical_exertion"]),
    ("Mars", "brihat_jataka_a_2_1", "Mars strength", ["physical_exertion"]),
    ("Mars", "phaladeepika_a_2_3", "battle", ["physical_danger"]),
    ("Mars", "phaladeepika_a_2_3", "command of army", ["command_forces"]),
    ("Mars", "brihat_jataka_a_2_1", "Mars commander", ["command_forces"]),
    ("Mars", "jataka_parijata_2_2", "Mars the commander", ["command_forces"]),
    ("Mars", "phaladeepika_a_2_3", "kitchen", ["env_kitchen"]),
    ("Mars", "phaladeepika_a_2_3", "fire", ["subj_fire_fuel_energy"]),
    ("Mars", "phaladeepika_a_2_3", "gold", ["subj_precious_metals"]),
    ("Mars", "phaladeepika_a_2_3", "weapons", ["subj_weapons_arms"]),
    ("Mars", "phaladeepika_a_2_3", "land products", ["subj_land_property"]),
    ("Mars", "jataka_parijata_2_36", "lands", ["subj_land_property"]),
    ("Mercury", "phaladeepika_a_2_4", "learning", ["learning_agility"]),
    ("Mercury", "phaladeepika_a_2_4", "eloquence, speech skill", ["oral_expression"]),
    ("Mercury", "brihat_jataka_a_2_1", "Mercury speech", ["oral_expression"]),
    ("Mercury", "phaladeepika_a_2_4", "fine arts", ["visual_art", "craft_handwork", "know_fine_arts"]),
    ("Mercury", "phaladeepika_a_2_4", "mechanical skill", ["craft_handwork", "repair_maintenance"]),
    ("Mercury", "phaladeepika_a_2_4", "recreation places", ["subj_entertainment_events"]),
    ("Mercury", "phaladeepika_a_2_4", "Vishnu rites", ["subj_religious_rites"]),
    ("Mercury", "hora_sara_a_2_22", "knows all news", ["subj_information_data"]),
    ("Mercury", "hora_sara_a_2_22", "scholarly", ["learning_agility"]),
    ("Mercury", "hora_sara_a_2_22", "skilled in policy", ["judgement_decisions"]),
    ("Jupiter", "phaladeepika_a_2_5", "knowledge", ["learning_agility"]),
    ("Jupiter", "brihat_jataka_a_2_1", "Jupiter knowledge", ["learning_agility"]),
    ("Jupiter", "phaladeepika_a_2_5", "minister", ["advising_consulting"]),
    ("Jupiter", "brihat_jataka_a_2_1", "Jupiter and Venus ministers", ["advising_consulting"]),
    ("Jupiter", "jataka_parijata_2_2", "Jupiter and Venus counsellors", ["advising_consulting"]),
    ("Jupiter", "phaladeepika_a_2_5", "teaching", ["teaching_instructing"]),
    ("Jupiter", "phaladeepika_a_2_5", "Veda and shastra", ["subj_sacred_texts", "textual_interpretation", "know_philosophy_theology"]),
    ("Jupiter", "phaladeepika_a_2_5", "sacrifice, reverence for gods", ["subj_religious_rites", "conducting_ceremonies"]),
    ("Jupiter", "phaladeepika_a_2_5", "treasury", ["subj_money_credit", "custody_assets"]),
    ("Jupiter", "phaladeepika_a_2_16", "treasury, temples", ["env_place_of_worship"]),
    ("Jupiter", "hora_sara_a_2_23", "very eloquent", ["oral_expression"]),
    ("Jupiter", "hora_sara_a_2_23", "skilled in policy", ["judgement_decisions"]),
    ("Venus", "phaladeepika_a_2_6", "vehicles", ["subj_vehicles"]),
    ("Venus", "phaladeepika_a_2_6", "clothes", ["subj_textiles_clothing"]),
    ("Venus", "phaladeepika_a_2_6", "ornaments", ["subj_gems_jewellery"]),
    ("Venus", "phaladeepika_a_2_6", "music and dance", ["performance"]),
    ("Venus", "phaladeepika_a_2_16", "dance hall", ["env_stage_studio"]),
    ("Venus", "phaladeepika_a_2_6", "scents, flowers", ["subj_perfume_cosmetics"]),
    ("Venus", "phaladeepika_a_2_6", "poetry", ["literary_composition"]),
    ("Venus", "phaladeepika_a_2_6", "ministership", ["advising_consulting"]),
    ("Venus", "brihat_jataka_a_2_1", "Jupiter and Venus ministers", ["advising_consulting"]),
    ("Venus", "jataka_parijata_2_2", "Jupiter and Venus counsellors", ["advising_consulting"]),
    ("Venus", "phaladeepika_a_2_6", "sweet speech", ["oral_expression"]),
    ("Venus", "phaladeepika_a_2_6", "festivity, marriage", ["subj_entertainment_events"]),
    ("Saturn", "phaladeepika_a_2_7", "labourers", ["physical_exertion"]),
    ("Saturn", "phaladeepika_a_2_7", "servitude", ["directed_service"]),
    ("Saturn", "brihat_jataka_a_2_1", "Saturn servant", ["directed_service"]),
    ("Saturn", "jataka_parijata_2_2", "Saturn the servant", ["directed_service"]),
    ("Saturn", "phaladeepika_a_2_7", "iron", ["subj_metals_iron"]),
    ("Saturn", "phaladeepika_a_2_7", "farm tools", ["subj_crops_farming"]),
    ("Saturn", "phaladeepika_a_2_7", "buffalo", ["subj_dairy_livestock"]),
    ("Saturn", "phaladeepika_a_2_7", "constancy", ["endurance_persistence"]),
]


# Uttara Kalamrita 5.22-32: planet signification lists (natal). Only the items our corpus text holds are used.
UK = [
    ("Sun", "uttara_kalamrita_5_22", "fire", ["subj_fire_fuel_energy"]),
    ("Sun", "uttara_kalamrita_5_22", "royal favour, kingdom", ["public_authority"]), ("Sun", "uttara_kalamrita_5_22", "copper", ["subj_metals_iron"]),
    ("Sun", "uttara_kalamrita_5_22", "ruby, coral", ["subj_gems_jewellery"]), ("Sun", "uttara_kalamrita_5_22", "Shiva worship", ["subj_religious_rites"]),
    ("Moon", "uttara_kalamrita_5_23", "flowers, perfume", ["subj_perfume_cosmetics"]),
    ("Moon", "uttara_kalamrita_5_23", "woman", ["subj_people_households"]), ("Moon", "uttara_kalamrita_5_23", "silver", ["subj_precious_metals"]),
    ("Moon", "uttara_kalamrita_5_23", "liquids, wells and tanks", ["subj_water_marine"]), ("Moon", "uttara_kalamrita_5_23", "pearls", ["subj_gems_jewellery"]),
    ("Moon", "uttara_kalamrita_5_24", "salt, honey, wheat", ["subj_food_grain"]), ("Moon", "uttara_kalamrita_5_24", "travel to distant places", ["env_cross_border", "subj_travel_movement"]),
    ("Moon", "uttara_kalamrita_5_24", "fish", ["subj_water_marine"]), ("Moon", "uttara_kalamrita_5_24", "crystals", ["subj_gems_jewellery"]),
    ("Moon", "uttara_kalamrita_5_24", "fine cloth", ["subj_textiles_clothing"]),
    ("Mars", "uttara_kalamrita_5_25", "battle", ["physical_danger"]), ("Mars", "uttara_kalamrita_5_25", "land", ["subj_land_property"]),
    ("Mars", "uttara_kalamrita_5_25", "strength", ["physical_exertion"]), ("Mars", "uttara_kalamrita_5_25", "weapons, sword/spear", ["subj_weapons_arms"]),
    ("Mars", "uttara_kalamrita_5_25", "administration, king", ["public_authority"]), ("Mars", "uttara_kalamrita_5_25", "foreign travel", ["env_cross_border", "subj_travel_movement"]),
    ("Mars", "uttara_kalamrita_5_25", "fire", ["subj_fire_fuel_energy"]), ("Mars", "uttara_kalamrita_5_25", "minister", ["advising_consulting"]),
    ("Mars", "uttara_kalamrita_5_25", "gold", ["subj_precious_metals"]), ("Mars", "uttara_kalamrita_5_25", "army commander", ["command_forces"]),
    ("Mars", "uttara_kalamrita_5_25", "copper", ["subj_metals_iron"]),
    ("Mercury", "uttara_kalamrita_5_26", "education", ["learning_agility"]), ("Mercury", "uttara_kalamrita_5_26", "horses, birds", ["subj_animals"]),
    ("Mercury", "uttara_kalamrita_5_26", "treasury", ["subj_money_credit", "custody_assets"]), ("Mercury", "uttara_kalamrita_5_26", "mathematics", ["quantitative_reasoning", "know_mathematics"]),
    ("Mercury", "uttara_kalamrita_5_26", "speech, soft speech", ["oral_expression"]), ("Mercury", "uttara_kalamrita_5_26", "writing", ["written_expression"]),
    ("Mercury", "uttara_kalamrita_5_26", "sculpture", ["visual_art", "craft_handwork"]), ("Mercury", "uttara_kalamrita_5_26", "astrology", ["subj_astrology_divination"]),
    ("Mercury", "uttara_kalamrita_5_26", "commerce", ["selling", "buying_sourcing"]), ("Mercury", "uttara_kalamrita_5_26", "Vishnu worship, mantras", ["subj_religious_rites", "conducting_ceremonies"]),
    ("Mercury", "uttara_kalamrita_5_26", "grammar", ["verbal_comprehension", "know_native_language"]), ("Mercury", "uttara_kalamrita_5_26", "gem testing", ["inspection_quality", "subj_gems_jewellery"]),
    ("Jupiter", "uttara_kalamrita_5_27", "teachers", ["teaching_instructing"]), ("Jupiter", "uttara_kalamrita_5_27", "dharma, Shiva worship", ["subj_religious_rites"]),
    ("Jupiter", "uttara_kalamrita_5_27", "cows", ["subj_dairy_livestock"]), ("Jupiter", "uttara_kalamrita_5_27", "treasure", ["subj_money_credit"]),
    ("Jupiter", "uttara_kalamrita_5_27", "logic", ["logical_reasoning"]), ("Jupiter", "uttara_kalamrita_5_27", "astrology", ["subj_astrology_divination"]),
    ("Jupiter", "uttara_kalamrita_5_27", "Vedanta", ["subj_sacred_texts", "textual_interpretation", "know_philosophy_theology"]), ("Jupiter", "uttara_kalamrita_5_27", "eloquence", ["oral_expression"]),
    ("Jupiter", "uttara_kalamrita_5_27", "mantra", ["conducting_ceremonies"]), ("Jupiter", "uttara_kalamrita_5_27", "throne", ["public_authority"]),
    ("Jupiter", "uttara_kalamrita_5_27", "gold", ["subj_precious_metals"]), ("Jupiter", "uttara_kalamrita_5_27", "yellow topaz", ["subj_gems_jewellery"]),
    ("Venus", "uttara_kalamrita_5_28", "clothes", ["subj_textiles_clothing"]), ("Venus", "uttara_kalamrita_5_28", "woman", ["subj_people_households"]),
    ("Venus", "uttara_kalamrita_5_28", "flowers", ["subj_perfume_cosmetics"]), ("Venus", "uttara_kalamrita_5_28", "conveyance", ["subj_vehicles"]),
    ("Venus", "uttara_kalamrita_5_28", "silver", ["subj_precious_metals"]), ("Venus", "uttara_kalamrita_5_28", "pearls", ["subj_gems_jewellery"]),
    ("Venus", "uttara_kalamrita_5_28", "beauty, trade in beauty goods", ["aesthetic_styling", "subj_perfume_cosmetics", "selling"]),
    ("Venus", "uttara_kalamrita_5_28", "dance, music, theatre", ["performance", "env_stage_studio"]), ("Venus", "uttara_kalamrita_5_28", "fine arts", ["visual_art", "know_fine_arts"]),
    ("Venus", "uttara_kalamrita_5_28", "poetry", ["literary_composition"]),
    ("Saturn", "uttara_kalamrita_5_29", "servant's duty, maid-servant", ["directed_service"]), ("Saturn", "uttara_kalamrita_5_29", "iron", ["subj_metals_iron"]),
    ("Saturn", "uttara_kalamrita_5_29", "wood", ["subj_wood_timber"]), ("Saturn", "uttara_kalamrita_5_29", "agriculture", ["subj_crops_farming"]),
    ("Saturn", "uttara_kalamrita_5_29", "black grains", ["subj_food_grain"]), ("Saturn", "uttara_kalamrita_5_29", "asses, dogs", ["subj_animals"]),
    ("Rahu", "uttara_kalamrita_5_30", "kingdom", ["public_authority"]), ("Rahu", "uttara_kalamrita_5_30", "gambling", ["speculation"]),
    ("Rahu", "uttara_kalamrita_5_30", "foreign travel, travel", ["env_cross_border", "subj_travel_movement"]),
    ("Rahu", "uttara_kalamrita_5_30", "dream interpretation", ["subj_astrology_divination"]), ("Rahu", "uttara_kalamrita_5_30", "Urdu/Persian writing", ["languages_translation", "written_expression", "know_foreign_language"]),
    ("Rahu", "uttara_kalamrita_5_30", "emerald", ["subj_gems_jewellery"]), ("Rahu", "uttara_kalamrita_5_30", "serpents", ["subj_animals"]),
    ("Rahu", "uttara_kalamrita_5_30", "great forest", ["env_outdoor"]),
    ("Ketu", "uttara_kalamrita_5_31", "doctor", ["diagnosis_troubleshooting", "subj_human_body_health", "know_medicine_dentistry"]), ("Ketu", "uttara_kalamrita_5_31", "mantra shastra", ["conducting_ceremonies"]),
    ("Ketu", "uttara_kalamrita_5_31", "dogs, cocks, vultures", ["subj_animals"]), ("Ketu", "uttara_kalamrita_5_32", "Vedanta", ["subj_sacred_texts", "know_philosophy_theology"]),
    ("Ketu", "uttara_kalamrita_5_32", "horned animals", ["subj_dairy_livestock"]),
]
# Brihat Samhita 16.2-13: the people and things each planet rules in MUNDANE astrology (whose fortunes rise and fall with
# the planet). Reading them for one person's work is a further step of ours and is marked so.
GM = "our generalisation of a MUNDANE list (Brihat Samhita 16: peoples and things a planet rules) to one person's work"
BS = [
    ("Sun", "brihat_samhita_w5a_16_2", "shepherds", ["subj_dairy_livestock"]), ("Sun", "brihat_samhita_w5a_16_2", "seeds, pulses", ["subj_food_grain"]),
    ("Sun", "brihat_samhita_w5a_16_2", "gold", ["subj_precious_metals"]), ("Sun", "brihat_samhita_w5a_16_2", "fire", ["subj_fire_fuel_energy"]),
    ("Sun", "brihat_samhita_w5a_16_2", "poison", ["subj_chemicals"]), ("Sun", "brihat_samhita_w5a_16_2", "warriors", ["physical_danger"]),
    ("Sun", "brihat_samhita_w5a_16_2", "medicines, physicians", ["subj_medicines", "diagnosis_troubleshooting", "know_medicine_dentistry"]),
    ("Sun", "brihat_samhita_w5a_16_2", "quadrupeds", ["subj_animals"]), ("Sun", "brihat_samhita_w5a_16_2", "farmers", ["subj_crops_farming"]),
    ("Sun", "brihat_samhita_w5a_16_2", "kings", ["public_authority"]), ("Sun", "brihat_samhita_w5a_16_2", "travellers", ["subj_travel_movement"]),
    ("Sun", "brihat_samhita_w5a_16_2", "forests", ["env_outdoor"]),
    ("Moon", "brihat_samhita_w5a_16_4", "sweet juices, salt, paddy, barley, wheat, food", ["subj_food_grain"]),
    ("Moon", "brihat_samhita_w5a_16_4", "flowers, fruits, farmers", ["subj_crops_farming"]),
    ("Moon", "brihat_samhita_w5a_16_4", "water, conch, pearls, water creatures", ["subj_water_marine"]),
    ("Moon", "brihat_samhita_w5a_16_4", "gems, pearls", ["subj_gems_jewellery"]), ("Moon", "brihat_samhita_w5a_16_4", "herbs", ["subj_medicines"]),
    ("Moon", "brihat_samhita_w5a_16_4", "Soma-priests", ["conducting_ceremonies", "subj_religious_rites"]),
    ("Moon", "brihat_samhita_w5a_16_4", "generals", ["command_forces"]), ("Moon", "brihat_samhita_w5a_16_4", "clothes", ["subj_textiles_clothing"]),
    ("Moon", "brihat_samhita_w5a_16_4", "horned animals", ["subj_dairy_livestock"]), ("Moon", "brihat_samhita_w5a_16_4", "young women", ["subj_people_households"]),
    ("Mars", "brihat_samhita_w5a_16_6", "farmers", ["subj_crops_farming"]), ("Mars", "brihat_samhita_w5a_16_6", "chemists", ["materials_processing", "subj_chemicals", "know_chemistry"]),
    ("Mars", "brihat_samhita_w5a_16_6", "fire-workers", ["subj_fire_fuel_energy"]), ("Mars", "brihat_samhita_w5a_16_6", "soldiers", ["physical_danger"]),
    ("Mars", "brihat_samhita_w5a_16_6", "kings", ["public_authority"]), ("Mars", "brihat_samhita_w5a_16_6", "elephants", ["subj_animals"]),
    ("Mars", "brihat_samhita_w5a_16_6", "shepherds", ["subj_dairy_livestock"]), ("Mars", "brihat_samhita_w5a_16_6", "coral", ["subj_gems_jewellery"]),
    ("Mars", "brihat_samhita_w5a_16_6", "generals", ["command_forces"]), ("Mars", "brihat_samhita_w5a_16_6", "metal mines", ["subj_minerals_mining", "subj_metals_iron"]),
    ("Mercury", "brihat_samhita_w5a_16_8", "mechanics", ["repair_maintenance", "craft_handwork"]), ("Mercury", "brihat_samhita_w5a_16_8", "music, dancers", ["performance"]),
    ("Mercury", "brihat_samhita_w5a_16_8", "writing", ["written_expression"]), ("Mercury", "brihat_samhita_w5a_16_8", "gems", ["subj_gems_jewellery"]),
    ("Mercury", "brihat_samhita_w5a_16_8", "colours, painters, sculptors", ["visual_art"]), ("Mercury", "brihat_samhita_w5a_16_8", "perfumes", ["subj_perfume_cosmetics"]),
    ("Mercury", "brihat_samhita_w5a_16_8", "grammarians", ["verbal_comprehension", "know_native_language"]), ("Mercury", "brihat_samhita_w5a_16_8", "mathematicians", ["quantitative_reasoning", "know_mathematics"]),
    ("Mercury", "brihat_samhita_w5a_16_8", "physicians", ["diagnosis_troubleshooting", "subj_medicines", "know_medicine_dentistry"]), ("Mercury", "brihat_samhita_w5a_16_8", "poets", ["literary_composition"]),
    ("Mercury", "brihat_samhita_w5a_16_8", "messengers", ["representation"]), ("Mercury", "brihat_samhita_w5a_16_8", "ghee, seeds", ["subj_food_grain"]),
    ("Jupiter", "brihat_samhita_w5a_16_9", "elephants, horses", ["subj_animals"]), ("Jupiter", "brihat_samhita_w5a_16_9", "priests", ["conducting_ceremonies", "subj_religious_rites"]),
    ("Jupiter", "brihat_samhita_w5a_16_9", "rulers, royal emblems", ["public_authority"]), ("Jupiter", "brihat_samhita_w5a_16_9", "ministers", ["advising_consulting"]),
    ("Jupiter", "brihat_samhita_w5a_16_9", "learning, Vedic students", ["learning_agility", "subj_education_knowledge", "subj_sacred_texts"]),
    ("Jupiter", "brihat_samhita_w5a_16_9", "lawyers", ["textual_interpretation", "subj_law_documents", "know_law_government"]), ("Jupiter", "brihat_samhita_w5a_16_9", "salt, beans", ["subj_food_grain"]),
    ("Venus", "brihat_samhita_w5a_16_10", "chariots", ["subj_vehicles"]), ("Venus", "brihat_samhita_w5a_16_10", "silver", ["subj_precious_metals"]),
    ("Venus", "brihat_samhita_w5a_16_10", "elephants, horses", ["subj_animals"]), ("Venus", "brihat_samhita_w5a_16_10", "perfumes, flowers, sandal", ["subj_perfume_cosmetics"]),
    ("Venus", "brihat_samhita_w5a_16_10", "gems, diamonds, ornaments", ["subj_gems_jewellery"]), ("Venus", "brihat_samhita_w5a_16_10", "gardens", ["subj_crops_farming"]),
    ("Venus", "brihat_samhita_w5a_16_10", "water", ["subj_water_marine"]), ("Venus", "brihat_samhita_w5a_16_10", "beauty", ["aesthetic_styling"]),
    ("Venus", "brihat_samhita_w5a_16_10", "learning", ["learning_agility"]), ("Venus", "brihat_samhita_w5a_16_10", "ministers", ["advising_consulting"]),
    ("Venus", "brihat_samhita_w5a_16_10", "merchants", ["selling"]), ("Venus", "brihat_samhita_w5a_16_10", "silks", ["subj_textiles_clothing"]),
    ("Saturn", "brihat_samhita_w5a_16_11", "boatmen", ["vehicle_operation", "subj_water_marine"]), ("Saturn", "brihat_samhita_w5a_16_11", "fishermen", ["subj_water_marine"]),
    ("Saturn", "brihat_samhita_w5a_16_11", "bird-catchers, asses, camels", ["subj_animals"]), ("Saturn", "brihat_samhita_w5a_16_11", "buffaloes", ["subj_dairy_livestock"]),
    ("Saturn", "brihat_samhita_w5a_16_11", "beans", ["subj_food_grain"]),
    ("Rahu", "brihat_samhita_w5a_16_12", "foreign tribes", ["env_cross_border"]), ("Rahu", "brihat_samhita_w5a_16_12", "spearmen, duelists", ["physical_danger", "subj_weapons_arms"]),
    ("Ketu", "brihat_samhita_w5a_16_13", "foreign lands", ["env_cross_border"]), ("Ketu", "brihat_samhita_w5a_16_13", "industrious and valiant", ["endurance_persistence", "physical_danger"]),
]

# ---------------------------------------------------------------- class 3: modern convention (part 4 list, re-targeted)
M = "modern astrology convention; no verse in our corpus"
CLASS3 = {
    "research_investigation": ["Mercury", "Saturn", "Ketu"], "quantitative_reasoning": ["Mercury", "Saturn", "Ketu"],
    "data_analysis": ["Mercury", "Saturn", "Ketu"],
    "software_development": ["Mercury", "Rahu"], "computer_use": ["Mercury", "Rahu"], "subj_software_digital": ["Mercury", "Rahu"],
    "people_supervision": ["Sun"], "organisational_direction": ["Sun"],
    "scheduling_coordination": ["Saturn", "Mercury"], "process_compliance": ["Saturn", "Mercury"],
    "caring_assisting": ["Moon", "Jupiter"], "counselling_support": ["Moon", "Jupiter"],
    "construction_fabrication": ["Mars", "Saturn"], "subj_buildings_materials": ["Mars", "Saturn"],
    "env_cross_border": ["Rahu"],
}

# ---------------------------------------------------------------- class 1: lexicon for verse harvesting
# target: (relation, regex). Agent nouns and skills count alone; goods count only with a work or gain cue in the clause.
NOUN = {
    "learning_agility": r"\blearned\b|\bscholar|\bversed in\b|\bmaster of (all )?(the )?(shastras|sciences|scriptures)|\bwell[- ]read\b",
    "oral_expression": r"\beloquen|\borator\b|\bgood speaker\b|\bskilled in speech\b|\bclever (in|of) speech\b|\bwitty\b",  # review 2: sweet/soft-spoken is manner, not a work ability
    "written_expression": r"\bwriter\b|\bwriting\b|\bscribe\b|\bclerk\b",
    "literary_composition": r"\bpoet|\bauthor\b|\bauthor of\b|\bcomposer\b",
    "quantitative_reasoning": r"\bmathemat|\bcalculat|\barithmetic",
    "bookkeeping_accounting": r"\baccountant\b|\baccounts\b",
    # review 2: "intelligent" / "intellect" is general intelligence, not reasoning skill
    "logical_reasoning": r"\blogic|\bdiscern",
    "textual_interpretation": r"\bversed in (the )?(scriptures|shastras|vedas|law)|\bskilled in (the )?(scriptures|shastras)|\binterpreter\b|\bcommentator\b",
    "teaching_instructing": r"\bteacher\b|\bpreceptor\b|\bteaching\b|\binstructor\b|\bguru\b",
    "advising_consulting": r"\bminister\b|\bcounsellor\b|\badvis[eo]r\b",
    "conducting_ceremonies": r"\bpriest\b|\bperforms? (sacrifices|rites|yajna)|\brecitation\b|\bsacrificer\b|\bpurohit",
    "subj_astrology_divination": r"\bastrolog",
    "visual_art": r"\bpainter\b|\bpainting\b|\bsculpt",
    "performance": r"\bmusician\b|\bmusic\b|\bsinger\b|\bsinging\b|\bdancer\b|\bdancing\b|\bactor\b|\bdrama\b",
    "craft_handwork": r"\bartisan\b|\bcraftsman\b|\bcrafts?\b|\bskilled in (the )?arts\b|\bweaver\b|\bpotter\b|\bwoodcraft\b",
    "construction_fabrication": r"\bbuilder\b|\bmason\b|\bmechanic\b",
    # review 2: brave / courageous / valour / daring / fearless are temperament, not work; only the work words stay
    "physical_danger": r"\bwarrior\b|\bfighter\b|\bsoldier\b",
    "command_forces": r"\bcommander\b|\barmy head\b|\bhead of (an |the )?army\b|\bchief of (the )?army\b|\bgeneral of\b|\bleader of (an |the )?army\b",
    "physical_exertion": r"\blabou?rer\b|\bhard labou?r\b|\bporter\b|\bcarrying loads\b|\bmenial work\b",
    "directed_service": r"\bservant\b|\bserves others\b|\bserving others\b|\bin service\b|\bservice of others\b|\bdependent on others\b|\bmenial\b",
    "public_authority": r"\bking\b|\bruler\b|\broyal rank\b|\bkingship\b|\bgovernor\b|\bequal to a king\b|\bking'?s equal\b|\bruler'?s equal\b|\broyal officer\b",
    "organisational_direction": r"\bleader of\b|\bhead of (a |the )?(village|town|city|guild|group|family|clan)\b|\bchief of (men|a village|the village|a group)\b|\bguild\b",
    "adjudication_enforcement": r"\bjudge\b|\barbiter\b|\bmagistrate\b|\bexecutioner\b|\bpunishments?\b",
    "safety_monitoring": r"\bguard\b|\bwatchman\b|\bprotector of\b",
    "selling": r"\btrader\b|\bmerchant\b|\btrade\b|\btrading\b|\bshopkeeper\b|\bcommerce\b|\bsells?\b|\bdealer\b",
    "brokering": r"\bgo-between\b|\bbroker\b|\bmiddleman\b|\bagent\b",
    "representation": r"\bmessenger\b|\benvoy\b|\bambassador\b",
    "credit_assessment": r"\bmoney[- ]?lend|\busur",
    "custody_assets": r"\btreasurer\b|\btreasury\b|\bkeeper of\b",
    "diagnosis_troubleshooting": r"\bphysician\b|\bdoctor\b|\bhealer\b",
    "caring_assisting": r"\bnurse\b|\bcares? for the sick\b|\bserves the sick\b",
    "food_preparation": r"\bcook\b|\bcooking\b",
    "vehicle_operation": r"\bcharioteer\b|\bdriver\b|\bsailor\b|\bboatman\b",
    "aesthetic_styling": r"\bbarber\b|\bdecorat",
    "cleaning_sanitation": r"\bwasherman\b|\bsweeper\b|\bscavenger\b",
    "subj_precious_metals": r"\bgoldsmith\b|\bmint master\b",
    "subj_metals_iron": r"\bblacksmith\b|\biron worker\b|\bironsmith\b",
    "subj_crops_farming": r"\bfarmer\b|\bfarming\b|\bagricultur|\bcultivat|\bploughman\b|\btillage\b",
    "subj_water_marine": r"\bfisherman\b|\bfishermen\b",
    "subj_dairy_livestock": r"\bherdsman\b|\bcowherd\b|\bshepherd\b",
    "subj_medicines": r"\bphysician\b|\bdoctor\b|\bmedicines?\b",
    "subj_sacred_texts": r"\bscriptures\b|\bshastras\b|\bvedas\b",
    "subj_religious_rites": r"\bpriest\b|\bsacrifices\b|\btemples?\b|\bworship\b",
}
CUE = r"\b(deals? in|dealer in|dealing in|trades? in|trading in|sells?|selling|merchant of|lives? by|living by|livelihood|earns?|earning|gains?|income|wealth (through|from|by)|work(s|ing)? (with|in)|maker of|making|skilled in|business in|through)\b"
GOODS = {
    "subj_metals_iron": r"\biron\b|\bmetals?\b|\bcopper\b|\bsteel\b",
    "subj_precious_metals": r"\bgold\b|\bsilver\b",
    "subj_gems_jewellery": r"\bgems?\b|\bjewels?\b|\bpearls?\b|\bcoral\b|\brub(y|ies)\b|\bornaments?\b|\bprecious stones\b",
    "subj_textiles_clothing": r"\bclothes\b|\bcloth\b|\bgarments?\b|\bwool\b|\bsilk\b|\bcotton\b",
    "subj_perfume_cosmetics": r"\bperfumes?\b|\bscents?\b|\bfragran|\bgarlands?\b",
    "subj_food_grain": r"\bgrains?\b|\bfood\b|\bsweets\b|\brice\b|\bjuices?\b|\bsugar",
    "subj_dairy_livestock": r"\bcattle\b|\bcows?\b|\bbuffalo|\bmilk\b|\bghee\b|\bsheep\b|\bgoats?\b",
    "subj_animals": r"\bhorses?\b|\belephants?\b|\banimals\b|\bbirds\b",
    "subj_water_marine": r"\bwater(-| )?(products|produce|-born)\b|\baquatic\b|\bfish\b|\bsea\b|\bships?\b|\bboats?\b|\bconch",
    "subj_crops_farming": r"\bcrops?\b|\bfruits?\b|\bflowers\b|\bfields\b|\bland produce\b",
    "subj_wood_timber": r"\bwood\b|\btimber\b|\bforest produce\b",
    "subj_land_property": r"\blands?\b|\bhouses\b|\bestates?\b|\bproperty\b",
    "subj_fire_fuel_energy": r"\bfire\b|\bfuel\b",
    "subj_minerals_mining": r"\bmines?\b|\bmining\b|\bminerals?\b|\bores?\b|\bquarr(y|ies)\b",
    "subj_weapons_arms": r"\bweapons?\b|\barms\b|\bswords?\b",
    "subj_vehicles": r"\bvehicles?\b|\bconveyances?\b|\bcarriages?\b",
    "subj_medicines": r"\bherbs\b|\bdrugs\b",
    "subj_chemicals": r"\bpoisons?\b|\bchemicals?\b",
    "subj_money_credit": r"\binterest\b|\bmoney[- ]?lending\b",
    "subj_law_documents": r"\blaw\b|\blegal\b",
    "subj_religious_rites": r"\bsacrifices?\b|\brituals?\b|\brites\b",
}
NEG = r"\b(no|not|un|devoid of|without|lacks?|lacking|little|poor in|bereft of|deprived of|never)\s+(\w+\s+){0,2}$"
EXTRA_COND = re.compile(r"\b(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu|lagna|lord|house|aspect\w*|joined|conjoined|"
                        r"benefic|malefic|exalted|debilitated|navams\w*|if|when|unless|dasa|dasha|waxing|waning|weak|strong|retrograde|combust)\b|\b\d{1,2}(st|nd|rd|th)\b", re.I)
SKIP_FOR = re.compile(r"woman|dasa|dasha|bhukti|antardasha|pratyantar|transit|prashna|query|death|longevity|disease|illness", re.I)


def clauses(text):
    return [x.strip() for x in re.split(r"[;.]\s*", text) if x.strip()]


OTHERS = re.compile(r"\b(by|from|to|of|serves?|serving|under|favourite of|dear to|like|looks like|the|with|against|fears?|for)\s+(an? |the |a great |great )?$")


def hits_in(clause):
    """Hits in one clause, judged comma-segment by comma-segment: the word must describe the native (not 'honoured by
    a ruler', 'the learned', "ruler's favourite"), and goods count only when a work or gain cue is in the same segment."""
    out = []
    for seg in re.split(r",\s*|\s+and\s+(?=[a-z]+ (?:of|in|by)\b)", clause.lower()):
        if re.match(r"(fond of|likes?|enjoys?|loves?|dislikes?|attached to|drawn to|hates?|devoted to|honours?|respects?)\b", seg):
            continue
        for tgt, rx in NOUN.items():
            m = re.search(rx, seg)
            if not m:
                continue
            before, after = seg[:m.start()], seg[m.end():]
            if OTHERS.search(before) or after.startswith(("'s", "s'")):
                continue
            neg = bool(re.search(NEG, before[-40:])) or seg[max(0, m.start() - 2):m.start()] == "un"
            if re.search(r"\bno\s+$", before):     # "no warrior stands before him" speaks of others, not of the native
                continue
            rel = "ability" if tgt.endswith(("agility", "expression", "reasoning", "danger")) else "work"
            out.append((tgt, rel, m.group(0), neg))
        if re.search(CUE, seg) and not re.search(r"\b(rich in|wealthy in|owns?|possess\w*|has|have|comfort from|happiness from|fond of|likes?)\b", seg):
            rel = "gain" if re.search(r"\b(gains?|earns?|earning|income|wealth)\b", seg) else "work"
            for tgt, rx in GOODS.items():
                m = re.search(rx, seg)
                if m:
                    neg = bool(re.search(NEG, seg[:m.start()][-40:]))
                    out.append((tgt, rel, m.group(0), neg))
    seen, res = set(), []
    for h in out:
        if h[0] not in seen:
            seen.add(h[0])
            res.append(h)
    return res


def split_tables(r):
    """Brihat Jataka 19 / Jataka Parijata 8.125-136 'Moon in X aspected by each planet' tables -> one entry per planet."""
    t = r["content"]
    m = re.match(r"Moon in (\w+)(?: \(\w+\))?( navamsh?a)?, by aspecting planet: (.*)$", t)
    out = []
    if m:
        place, nav, rest = m[1], bool(m[2]), m[3]
        for cl in clauses(rest):
            mm = re.match(r"((?:(?:Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn)(?:, | or )?)+)\s+(.*)$", cl)
            if not mm:
                continue
            for p in WV._plist(mm[1]):
                if place in WV.SIGNS and not nav:
                    atoms = [["sign", "Moon", [WV.SIGNS.index(place)]], ["aspected_by", "Moon", p]]
                    cond = f"Moon in {place} aspected by {p}"
                elif nav and place in WV.PLANETS:
                    atoms = [["navamsa_lord", "Moon", place], ["aspected_by", "Moon", p]]
                    cond = f"Moon in a navamsa of {place} aspected by {p}"
                elif nav and place in WV.SIGNS:
                    atoms = [["navamsa", "Moon", [WV.SIGNS.index(place)]], ["aspected_by", "Moon", p]]
                    cond = f"Moon in {place} navamsa aspected by {p}"
                else:
                    continue
                out.append((cond, atoms, mm[2]))
        return out
    m = re.match(r"Moon in (\w+) aspected by ((?:(?:Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn)(?:, )?)+): (.*?) respectively\.?$", t)
    if m and m[1] in WV.SIGNS:
        ps, res = WV._plist(m[2]), [x.strip() for x in m[3].split(",")]
        if len(ps) == len(res):
            for p, x in zip(ps, res):
                out.append((f"Moon in {m[1]} aspected by {p}", [["sign", "Moon", [WV.SIGNS.index(m[1])]], ["aspected_by", "Moon", p]], x))
    return out


def harvest():
    R = [r for r in load_all() if r["id"].startswith(BOOKS)]
    found = []
    for r in R:
        if r["kind"] in ("table", "definition"):
            for cond, atoms, text in split_tables(r):
                for tgt, rel, word, neg in hits_in(text):
                    found.append({"target": tgt, "src": r["id"], "ref": r["ref"], "condition": cond, "atoms": atoms,
                                  "relation": rel, "polarity": "-" if neg else "+", "words": text, "matched": word, "shape": "table row"})
            continue
        if r["kind"] not in ("rule", "yoga") or SKIP_FOR.search(r["for"] or "") or SKIP_FOR.search(r["content"][:60]):
            continue
        atoms = WV.parse(r["for"] or "")
        # review 2: a verse whose results change by house ("in the 3rd ...; elsewhere ...") is never applied on the bare condition
        keyed = bool(re.search(r"\b(elsewhere|otherwise|in other houses|in other places)\b", r["content"], re.I))
        for cl in clauses(r["content"]):
            cl = re.split(r"\bno fear (?:of|from)\b", cl, flags=re.I)[0]   # "no fear from enemies, ruler": the ruler is feared, not been
            hs = hits_in(cl)
            if not hs:
                continue
            body = cl.split(":", 1)[1] if ":" in cl else cl
            pre = cl.split(":", 1)[0] if ":" in cl else ""
            qual = set(re.findall(r"\b(waxing|waning|strong|weak|retrograde|combust|benefic|malefic|aspected|exalted|debilitated|day|night|full)\b", pre.lower()))
            fortoks = set(re.findall(r"\w+", (r["for"] or "").lower()))
            pre_extra = [m.group(0) for m in EXTRA_COND.finditer(pre) if m.group(0).lower() not in fortoks]
            extra = bool(EXTRA_COND.search(body)) or bool(qual - fortoks) or bool(pre_extra) or keyed
            a = None if (atoms is None or extra) else atoms
            why = None if a is not None else ("condition text not in a shape we read exactly" if atoms is None else
                                              "the clause adds its own conditions (planets, houses, aspects, periods, or results that change by house)")
            for tgt, rel, word, neg in hs:
                found.append({"target": tgt, "src": r["id"], "ref": r["ref"], "condition": r["for"], "atoms": a,
                              "not_applied_because": why, "relation": rel, "polarity": "-" if neg else "+",
                              "words": cl[:240], "matched": word, "shape": "verse"})
    return found


def build():
    O = json.load(open(ONT, encoding="utf-8"))
    keys = list(O["characteristics"]) + list(O["subjects"])
    ev = {k: {"class1": [], "class2": [], "class3": []} for k in keys}
    ids = {r["id"] for r in load_all()}
    for lst, note in ((CLASS2, G), (UK, G), (BS, GM)):
        for p, src, words, tg in lst:
            assert src in ids, src
            for t in tg:
                assert t in ev, t
                ev[t]["class2"].append({"planet": p, "src": src, "words": words,
                                        "note": GN if src.startswith("hora_sara_a_2_") else note, "mundane": lst is BS})
    for t, ps in CLASS3.items():
        assert t in ev, t
        for p in ps:
            dup = any(x["planet"] == p and not x["mundane"] for x in ev[t]["class2"])
            ev[t]["class3"].append({"planet": p, "note": M if not dup else
                                    "modern convention; the same planet is also in a classical list for this item (class 2)"})
    for h in harvest():
        assert h["target"] in ev, h["target"]
        ev[h["target"]]["class1"].append(h)
    # the livelihood verses (BJ 10.2-3, JP 15.44-50) and gain verses (Saravali 34.59-65): conditions are coded in
    # engine/profession_combos.py (livelihood planet; planet linked to the 11th). Their kinds of work, as subjects:
    from profession_combos import LIVELIHOOD_WORDS as LIV, LIVELIHOOD_JP_ONLY as JPO, LIVELIHOOD_RULE as LRULE
    for p, (src, tg) in LIV.items():
        bj = [x for x in src if x.startswith("brihat_jataka")]
        jp = [x for x in src if x.startswith("jataka_parijata")]
        for words, t in tg.items():
            own = jp if words in JPO else bj
            ev[t]["class1"].append({"target": t, "src": own[0], "also": [x for x in src if x not in own], "condition": f"{p} is {LRULE}",
                                    "atoms": ["livelihood_planet", p], "relation": "livelihood", "polarity": "+",
                                    "words": words, "shape": "livelihood verse"})
    out = {}
    for k in keys:
        e = ev[k]
        natal2 = [x for x in e["class2"] if not x["mundane"]]
        # review 2: Brihat Samhita 16 is a mundane list; it is shown but never makes an item classically supported
        cls = 1 if any(x["atoms"] is not None for x in e["class1"]) else 2 if natal2 else 3 if e["class3"] else 4
        e["best_class"] = cls
        e["mundane_only"] = bool(e["class2"]) and not natal2
        e["listed_class1_not_applied"] = sum(1 for x in e["class1"] if x["atoms"] is None)
        e["significator_basis"] = ("classical interpretation" if natal2 else "modern convention" if e["class3"] else "none")
        out[k] = e
    stats = Counter(v["best_class"] for v in out.values())
    return {"version": VERSION, "ontology_version": O["version"],
            "classes": {"1": "direct classical rule with applicable conditions", "2": "classical interpretation",
                        "3": "modern interpretation", "4": "unsupported or unknown"},
            "notes": {"class2": G, "class2_nature": GN, "class2_mundane": GM + "; shown only, never a natal significator", "class3": M,
                      "table_rows": ("Brihat Jataka 19 / Jataka Parijata 8 Moon tables give one result per single aspecting planet; "
                                     "when several planets aspect the Moon every matching row is shown, which the verses do not address"),
                      "ability_words": "an 'ability' entry reads the verse's description of the native as a work ability; the verse's own word is in 'matched'", "excluded": "varna (caste) verses; Lal Kitab; woman-only trimshamsha verses; dasha, transit and prashna verses"},
            "summary": {str(c): stats.get(c, 0) for c in (1, 2, 3, 4)},
            "class1_counts": {"listed": sum(len(v["class1"]) for v in out.values()),
                              "applied": sum(1 for v in out.values() for x in v["class1"] if x["atoms"] is not None),
                              "note": "a class-1 verse whose condition we cannot read exactly is listed but never applied"},
            "evidence": out}


if __name__ == "__main__":
    E = build()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(E, f, ensure_ascii=False, indent=1)
        f.write("\n")
    n1 = sum(len(v["class1"]) for v in E["evidence"].values())
    a1 = sum(1 for v in E["evidence"].values() for x in v["class1"] if x["atoms"] is not None)
    print(f"wrote {OUT}: best class per item {E['summary']}; class-1 entries {n1}, applicable {a1}")
