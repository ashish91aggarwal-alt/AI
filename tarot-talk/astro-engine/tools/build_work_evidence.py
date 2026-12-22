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
VERSION = "2026-12-19.p6.1"
BOOKS = ("saravali", "brihat_jataka", "jataka_parijata", "hora_sara", "phaladeepika", "bphs", "uttara_kalamrita",
         "bhrigu_sutras", "chamatkar_chintamani", "bhavartha_ratnakara",
         # part 6: natal texts already read for the project corpus (branch of 15-18 Dec) and the chapters read for part 6
         "sarvartha_chintamani", "jaimini_sutras", "jataka_tattva", "mansagari", "hora_ratnam", "deva_keralam",
         "laghu_parashari", "nadi")
# Bhrigu Nandi Nadi entries are principles drawn from worked example charts (R. G. Rao); kept, labelled as such
NADI_NOTE = "Bhrigu Nandi Nadi principle stated on a worked example chart (R. G. Rao), not a sutra"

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
    "literary_composition": r"\bpoet|\bauthor\b(?! of (misery|sorrow|evil|trouble|mischief|crime|sin))|\bcomposer\b",
    "quantitative_reasoning": r"\bmathemat|\bcalculat|\barithmetic",
    "bookkeeping_accounting": r"\baccountant\b|\baccounts\b",
    # review 2: "intelligent" / "intellect" is general intelligence, not reasoning skill
    "logical_reasoning": r"\blogic|\bdiscern",
    "textual_interpretation": r"\bversed in (the )?(scriptures|shastras|vedas|law)|\bskilled in (the )?(scriptures|shastras)|\binterpreter\b|\bcommentator\b",
    "teaching_instructing": r"\bteacher\b|\bpreceptor\b|\bteaching\b|\binstructor\b|\bguru\b(?! ?chandala)",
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
    "credit_assessment": r"\bmoney[- ]?lend|\busury\b|\busurer",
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
# part 6: words found by mining the corpus for work cues (lives by, earns by, skilled in, profession ...) and their
# Sanskrit originals as the translators render them (niti -> policy, yantra -> machines, duta -> envoy, vaidya -> physician,
# sthapati -> architect, ganaka -> accountant/astrologer, lekhaka -> scribe, shilpa -> crafts, dhatuvada -> alchemy).
# Only words that name the activity itself; temperament words stay out (review 2 of part 5).
NOUN.update({
    "languages_translation": r"\b(many|several|foreign|other) languages\b|\bknows languages\b|\binterpreter of languages\b",
    "know_foreign_language": r"\bforeign languages?\b|\bmleccha (language|speech|tongue)\b|\bpersian\b|\burdu\b",
    "machine_operation": r"\bmachiner(y|ies)\b|\bmachines?\b|\byantras?\b|\bmechanical (work|devices?)\b",
    "know_engineering_technology": r"\bengineer(s|ing)?\b",
    "technical_design": r"\bengineer(s|ing)?\b|\barchitect\b|\bsthapati\b|\bdesigner of\b",
    "judgement_decisions": r"\b(skilled|expert|versed|clever) in (state )?policy\b|\bstatecraft\b|\bniti\b",
    "know_philosophy_theology": r"\bphilosoph|\bvedanta\b|\bmetaphysic|\btheolog",
    "know_medicine_dentistry": r"\bmedical science\b|\bayurved|\bscience of medicine\b|\b(skilled|versed|expert) in medicine\b|\bknows medicine\b",
    "know_mathematics": r"\bmathemat|\barithmetic|\bganita\b",
    "know_fine_arts": r"\bfine arts\b|\bsixty-four arts\b|\b64 arts\b",
    "know_history": r"\bpuranas?\b|\bhistor(y|ies)\b|\bitihasa",
    "know_chemistry": r"\balchem|\bchemistry\b|\bmetallurg|\bdhatu ?vada|\brasa ?vada",
    "know_law_government": r"\b(skilled|versed|expert|learned) in (the )?law\b|\bdharma ?shastra|\blaw[- ]?giver\b|\blawyer\b|\bpleader\b",
    "conflict_handling": r"\bsettles? (disputes|quarrels)\b|\bpeacemaker\b|\bmediat|\barbitrat",
    "persuasion": r"\bdebater\b|\bwins debates\b|\bskilled in debate\b|\bdisputant\b",
    "negotiation": r"\bnegotiat|\bdiplomac|\bmakes (alliances|treaties)\b|\bpeace treat",
    "getting_information": r"\bspy\b|\bspies\b|\bintelligence agent\b|\bnews[- ]?gather",
    "research_investigation": r"\bresearch(er)?\b|\binvestigat(or|ion|es)\b|\bexplores? (the )?(sciences|truth)\b",
    "record_keeping": r"\bscribe\b|\bclerk\b|\bkeeps? accounts\b|\brecord[- ]?keep|\bkeeper of records\b|\blekhaka\b",
    "logistics_inventory": r"\bstorehouse\b|\bgranar(y|ies)\b|\bstore[- ]?keeper\b|\bwarehouse\b|\bin charge of (stores|provisions)\b",
    "financial_compliance": r"\btax[- ]?collect|\bcollects? (taxes|revenue|tribute|tolls?)\b|\brevenue officer\b|\btoll[- ]?collect",
    "people_supervision": r"\bsupervis|\boverseer\b|\bforeman\b|\bin charge of (servants|workers|men|labourers)\b",
    "clinical_treatment": r"\bsurgeon\b|\bsurgery\b|\btreats? (the )?(sick|diseases?|patients)\b|\bcures? (the )?(sick|diseases?)\b|\bhealer\b|\bvaidya\b",
    "cultivation_husbandry": r"\bgardener\b|\bgardening\b|\bfarmer\b|\bagricultur|\bcultivat|\bploughman\b|\btends? (cattle|cows|animals|gardens)\b",
    "materials_processing": r"\bdyer\b|\boil[- ]?(presser|man|miller)\b|\bdistiller\b|\btanner\b|\bsmelt|\balchem",
    "cash_handling": r"\bmoney[- ]?changer\b|\bbanker\b|\bcashier\b",
    "valuation_investment": r"\bgem[- ]?test|\bappraiser\b|\bassay|\btests? (gems|jewels|gold)\b",
    "explaining_information": r"\bexpounder\b|\bstory[- ]?teller\b|\bnarrator of\b|\breciter of (puranas|stories)\b|\bexplains (the )?(scriptures|shastras)\b",
    "env_public_office": r"\b(king'?s|royal|government|state) service\b|\b(in|into) (the )?service of (the )?(king|ruler|government|state)\b|\bgovernment (job|employ|officer|official)\b|\bstate employ",
    "subj_education_knowledge": r"\beducation(al)? (work|field|institutions?)\b|\bschool\b|\bcollege\b",
    "caring_assisting": r"\bnurse\b|\bnursing\b|\bcares? for the sick\b|\bserves the sick\b|\bmidwife\b",
    "security_watch": r"(?!)",
})
NOUN.pop("security_watch")
NOUN["safety_monitoring"] = r"\bguard\b|\bwatchman\b|\bprotector of\b|\bdoor[- ]?keeper\b|\bsentry\b"
NOUN["vehicle_operation"] = r"\bcharioteer\b|\bdriver\b|\bsailor\b|\bboatman\b|\bnavigator\b|\bpilot\b|\bcoachman\b|\bmahout\b"
NOUN["diagnosis_troubleshooting"] = r"\bphysician\b|\bdoctor\b|\bhealer\b|\bvaidya\b"
# environments named with a work cue in the same segment (where the work is done, not where one lives)
CUED_ENV = {
    "env_cross_border": r"\bforeign (lands?|countries|country|parts)\b|\bother countries\b|\babroad\b|\bmleccha (land|country)\b",
    "env_water": r"\bon (the )?(sea|water|rivers?)\b|\bsea[- ]?voyages?\b|\bships?\b",
    "env_outdoor": r"\bforests?\b|\bmountains?\b|\bwilds?\b",
    "env_farm_rural": r"\bvillages?\b|\bfields\b",
    "env_place_of_worship": r"\btemples?\b|\bshrines?\b",
    "env_stage_studio": r"\bstage\b|\btheatre\b|\btheater\b",
}
# occupations named outright by a verse (direct naming; the modern equivalent chosen is ours and recorded)
OCC_LEX = {
    "medicine": r"\bphysician\b(?! of (animals|horses|elephants))|\bdoctor\b", "traditional_medicine": r"\bvaidya\b|\bayurvedic physician\b", "surgeon": r"\bsurgeon\b", "nursing_care": r"\bnurse\b",
    "chef": r"(?<![a-z] )\bcook\b(?! \w)|\b(a|the|as) cook\b|\bcooks? for\b", "goldsmith": r"\bgoldsmith\b", "metalworker": r"\bblacksmith\b|\bironsmith\b|\biron[- ]?worker\b",
    "carpenter": r"\bcarpenter\b", "weaver": r"\bweaver\b", "tailor": r"\btailor\b", "potter_artisan": r"\bpotter\b",
    "barber_beautician": r"\bbarber\b", "laundry_worker": r"\bwasherman\b", "dancer": r"\bdancer\b",
    "musician": r"\bmusician\b|\bsinger\b", "performing_arts": r"\bactor\b", "visual_arts": r"\bpainter\b|\bsculptor\b",
    "author": r"\bpoet\b|\bauthor\b(?! of (misery|sorrow|evil|trouble|mischief|crime|sin))", "clerk": r"\bscribe\b|\bclerk\b|\blekhaka\b", "accounts": r"\baccountant\b",
    "teaching": r"\bteacher\b|\binstructor\b", "religious": r"\bpriest\b|\bpurohit", "astrologer": r"\bastrologer\b|\bdaivajna\b|\bjyotishi\b|\bganaka\b",
    "judge": r"\bjudge\b|\bmagistrate\b", "government": r"\bminister\b|\bamatya\b|\broyal officer\b|\bgovernment (officer|official)\b",
    "defence_police": r"\bcommander\b|\barmy (head|chief)\b|\bhead of (an |the )?army\b|\bgeneral of\b|\bsenapati\b",
    "soldier": r"\bsoldier\b|\bwarrior\b", "security_guard": r"\b(a|the|as) guard\b|\bguards? (at|of the) (gate|door|palace)\b|\bwatchman\b|\bdoor[- ]?keeper\b|\bsentry\b",
    "agriculture": r"\bfarmer\b|\bcultivator\b|\bploughman\b", "dairy_farmer": r"\bcowherd\b|\bherdsman\b",
    "sailor_fisher": r"\bfisherm[ae]n\b|\bsailor\b|\bboatman\b", "driver": r"\bcharioteer\b|\bdriver\b|\bcoachman\b",
    "shopkeeper": r"\bshopkeeper\b", "wholesale_trader": r"\bmerchant\b|\btrader\b", "lending": r"\bmoney[- ]?lender\b|\busurer\b",
    "treasurer": r"\btreasurer\b", "diplomat": r"\benvoy\b|\bambassador\b|\bduta\b", "miner": r"\bminer\b", "courier": r"\bmessenger\b",
    "horticulturist": r"\bgardener\b", "luxury_goods": r"\bperfumer\b", "gem_dealer": r"\bjeweller\b|\bgem[- ]?(tester|dealer|merchant)\b",
    "mechanic": r"\bmechanic\b", "engineering": r"\bengineer\b", "architect": r"\barchitect\b|\bsthapati\b",
    "law": r"\blawyer\b|\bpleader\b|\b(a|an|the|as) advocate\b(?! of)", "banking_finance": r"\bbanker\b", "labourer": r"\blabou?rer\b|\bporter\b",
    "butcher": r"\bbutcher\b", "veterinarian": r"\bveterinar|\bphysician of (animals|horses|elephants)\b",
    "spy_none": r"(?!)",
}
OCC_LEX.pop("spy_none")
OCC_NOTE = ("the verse names this occupation (its old form: physician, scribe, charioteer, minister ...); choosing the "
            "nearest occupation in our catalogue is ours")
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
SKIP_FOR = re.compile(r"woman|\bshe\b|dasa|dasha|bhukti|antardasha|pratyantar|transit|prashna|query|death|longevity|disease|illness", re.I)


def clauses(text):
    return [x.strip() for x in re.split(r"[;.]\s*", text) if x.strip()]


OTHERS = re.compile(r"\b(by|from|to|of|serves?|serving|under|favourite of|dear to|like|looks like|the|with|against|fears?|fear from|danger from|trouble from|loss through|loss from|for|hates?|hatred for|enmity with|opposed to|consults?|consulting|visits?|approach(?:es)?|asks?)\s+(an? |the |a great |great |his |her |their |own )?$")
# part 6: a verse often speaks of a relative ("father a scholar and trader"); a work word after a relative is theirs
RELATIVE = re.compile(r"\b(father|mother|brothers?|sisters?|sons?|daughters?|wife|husband|spouse|uncle|relatives?|kin|"
                      r"grandfather|in-laws?|co-borns?|elder|younger|children|child|friends?|enemies|enemy)\b", re.I)


CASTE = re.compile(r"\bcastes?\b|\bvarnas?\b", re.I)    # review 1 MUST 6: no clause that speaks of caste
EDITORIAL = re.compile(r"^\s*(translator|text|note|editor|commentator|mundane|only one|one who|calculate|combine|compute|count|reckon|see|cf\.?)\b", re.I)
POST_NEG = re.compile(r"^\s*(\w+\s+){0,2}(does not prosper|do not prosper|fails?|is ruined|are ruined|is lost|suffers|is destroyed)\b")


def hits_in(clause):
    """Hits in one clause, judged comma-segment by comma-segment: the word must describe the native (not 'honoured by
    a ruler', 'the learned', "ruler's favourite"), and goods count only when a work or gain cue is in the same segment."""
    out = []
    if EDITORIAL.match(clause) or CASTE.search(clause) or re.search(r"\bmaster and commander\b|-like\b|\bwill quote\b", clause, re.I):
        return []       # a translator's or editor's note, or a calculation step, says nothing about the native
    lowcl = clause.lower()
    SPL = r",\s*|\s+and\s+(?=[a-z]+ (?:of|in|by)\b)"
    starts = [0] + [x.end() for x in re.finditer(SPL, lowcl)]
    for si, seg in enumerate(re.split(SPL, lowcl)):
        if re.match(r"(fond of|likes?|enjoys?|loves?|dislikes?|attached to|drawn to|hates?|devoted to|honours?|respects?)\b", seg):
            continue
        for tgt, rx in list(NOUN.items()) + [("occ:" + k, v) for k, v in OCC_LEX.items()]:
          for m in re.finditer(rx, seg):    # review 3: a later match is tried when an earlier one is refused
            before, after = seg[:m.start()], seg[m.end():]
            if OTHERS.search(before) or after.startswith(("'s", "s'", ":")):
                continue
            if re.match(r"\s+(of )?(thieves|robbers|rogues|dacoits)\b", after):
                continue        # "leader of thieves" is not organisational work
            if re.match(r"\s+(family|families|clan|caste|lineage|community|household|line)\b", after):
                continue        # "a merchant family": the family's trade, not the native's
            # a relative named earlier in the clause owns the word, unless the native is named again after it
            # (review 3: "born to a merchant family, he is a physician" keeps the physician)
            upto = lowcl[:starts[si] + m.start()]
            rels = [x.end() for x in RELATIVE.finditer(upto)]
            if rels and not re.search(r"\b(he|she|the native|native|himself|the person|one)\b", upto[rels[-1]:]):
                continue
            if m.group(0) == "judge" and (not before.strip() or re.search(r"\b(from|in|by) the \w+\s*$", before) or re.search(r"\b(do not|not|to|should|must|can|may|one|sun|moon|mars|mercury|jupiter|venus|saturn|rahu|ketu|lord|lords|house|houses|then)\s+$|:\s*$", before) or re.match(r"\s+(the|from|by|of|whether|it|this|that|these|those|his|her|their|\w+ (by|from))\b", after)):
                continue        # "judge" as a verb ("judge the spouse from ...")
            neg = bool(re.search(NEG, before[-40:])) or seg[max(0, m.start() - 2):m.start()] == "un" or bool(POST_NEG.match(after))
            if re.search(r"\bno\s+$", before):     # "no warrior stands before him" speaks of others, not of the native
                continue
            rel = "occupation" if tgt.startswith("occ:") else "ability" if tgt.endswith(("agility", "expression", "reasoning", "danger")) else "knowledge" if tgt.startswith("know_") else "work"
            out.append((tgt, rel, m.group(0), neg, (si, m.start(), m.end())))
            break
        if re.search(CUE, seg) and not re.search(r"\b(rich in|wealthy in|owns?|possess\w*|has|have|comfort from|happiness from|fond of|likes?)\b", seg):
            rel = "gain" if re.search(r"\b(gains?|earns?|earning|income|wealth)\b", seg) else "work"
            for tgt, rx in list(GOODS.items()) + list(CUED_ENV.items()):
                m = re.search(rx, seg)
                if m:
                    neg = bool(re.search(NEG, seg[:m.start()][-40:]))
                    out.append((tgt, rel, m.group(0), neg))
    # review 2: one verse word names one occupation ("gem merchant" is a gem dealer, not also a merchant)
    occ_spans = [(h[0], h[4]) for h in out if h[0].startswith("occ:") and len(h) > 4]
    out = [h for h in out if not (h[0].startswith("occ:") and len(h) > 4 and any(
        o != h[0] and sp[0] == h[4][0] and sp[1] <= h[4][1] and h[4][2] <= sp[2] and (sp[2] - sp[1]) > (h[4][2] - h[4][1]) for o, sp in occ_spans))]
    out = [h[:4] for h in out]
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


_CODED = None


def coded_for(rid):
    """The project's coded condition for a corpus rule (rules/coded, spec tools/code_all_rules.md): ('coded'|'facts', id)
    when the verse has exactly one coded entry in an evaluable domain with a non-empty condition, else (None, reason)."""
    global _CODED
    if _CODED is None:
        sys.path.insert(0, os.path.join(HERE, "..", "engine"))
        import coded_eval
        _CODED = coded_eval.coded()
    e = _CODED.get(rid)
    if e is None:
        return None, ("its coded condition is split into several parts (one per clause)" if f"{rid}#a" in _CODED
                      else "no coded condition")
    if e.get("domain") == "natal" and e.get("cond"):
        return "coded", None
    if e.get("domain") == "nakshatra" and e.get("cond"):
        return "facts", None
    return None, f"coded as '{e.get('domain')}'" + (f" (needs {e.get('needs')})" if e.get("needs") else "")


# part 6, classical review 1 (MUST 1, 2, 4, 5): a coded condition is used only when it reads the WHOLE verse condition.
# It is refused when it is empty, needs an input we lack, carries a coder's note that something was left out or
# approximated, or when a planet or qualifier named in the verse's condition is missing from it (or a planet appears in
# it that the verse does not name). Refused verses stay listed, not applied: Unknown is preferable to a partial reading.
NOTE_GAP = re.compile(r"not (fully )?(en)?coded|no atom|not in grammar|approximat|garbled|unclear|uncertain|\bneeds\b|"
                      r"loosely|atom limit|\btoo\b|\balso\b|pick the row|\bonly\b|\bpartly\b|predominant|\bread as\b|"
                      r"assumed|first half|second half|second round|transit|not built|ignored|dropped|context", re.I)
PLAN = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
QUAL = [(r"\bonly\b|\balone\b|\blone\b|\bunaspected\b|\bnot aspected\b|\bwithout\b|\bno (malefic|benefic)\b|\bfree from\b|\bunless\b",
         r'"(alone|not|not_with|not_in_sign|no_benefic_in|no_malefic_in|empty_from)"'),
        (r"\b(three|four|five|two) or more\b|\bothers\b|\ball (planets|other)\b", r'"(house_occupants_count|planets_in_kendra|aspect_count)"'),
        (r"\bor (from )?(the )?moon\b|\blagna or (the )?moon\b|\bwhichever (is )?strong", r'"(from_moon|moon_in|any)"'),
        (r"\bavastha\b|\bstate\b", r"avastha|state"),
        (r"\blord of\b|\bruling\b|\bruler of\b|\b\w+ lord\b", r'"lord|lagna_lord|"lord_'),
        (r"\bwaxing\b|\bwaning\b|\bfull moon\b", r"paksha|waxing|waning|shukla|krishna|moon_phase"),
        (r"\bnight\b|\bby day\b|\bday birth\b|\bborn by day\b", r"day_birth|night"),
        (r"\bretrograde\b", r"retrograde"), (r"\bcombust\b", r"combust"),
        (r"\bexalt\w*", r"exalted|exalt"), (r"\bdebilitat\w*|\bfallen\b", r"debilitated|debilit"),
        (r"\bstrong\w*|\bpowerful\b", r"strong"), (r"\bweak\w*", r"weak"),
        (r"\baspect\w*", r"aspect"),
        (r"\byuga\b|\bsamvatsara\b|\bjovian\b|\b\w+ year\b", r"samvatsara|yuga|year")]


def _empty(c):
    if isinstance(c, dict):
        if not c:
            return True
        if set(c) <= {"all", "any"}:
            return all(_empty(v) for v in c.values())
        return False
    if isinstance(c, list):
        return all(_empty(x) for x in c) if c else True
    return False


def faithful(rid, ctext, content=""):
    """None when the coded condition reads the verse's whole condition text `ctext`, else the reason it is refused."""
    e = _CODED.get(rid) or {}
    c = e.get("cond")
    if c is None or _empty(c):
        return "its coded condition is empty (would hold on every chart)"
    if re.search(r"garbled|illegible|corrupt|unclear|lacuna", content or "", re.I):
        return "the source text is marked garbled or unclear here"
    if e.get("needs"):
        return f"its coded condition needs an input we do not compute ({e['needs']})"
    if e.get("note") and NOTE_GAP.search(e["note"]):
        return f"the coder noted the condition is incomplete or approximate ('{e['note'][:90]}')"
    cj = json.dumps(c)
    t = ctext
    named = {p for p in PLAN if re.search(r"\b" + p + r"\b", t)}
    if named - {p for p in PLAN if f'"{p}"' in cj}:
        return "a planet named in the verse's condition is missing from the coded condition (" + ", ".join(sorted(named - {p for p in PLAN if f'"{p}"' in cj})) + ")"
    extra = {p for p in PLAN if f'"{p}"' in cj} - named
    if extra and not re.search(r"\b(lord|karaka|benefic|malefic|planet|yoga|ruler|dispositor|navamsa|hora|drekkana|own|exalt|debilit|strong|weak|ascendant|lagna)\w*", t, re.I):
        return "the coded condition names a planet the verse's condition does not (" + ", ".join(sorted(extra)) + ")"
    for tq, cq in QUAL:
        if re.search(tq, t, re.I) and not re.search(cq, cj, re.I):
            return "a qualifier in the verse's condition (" + re.search(tq, t, re.I).group(0) + ") has no counterpart in the coded condition"
    return None


def harvest():
    R = [r for r in load_all() if r["id"].startswith(BOOKS)]
    found = []
    for r in R:
        if r["kind"] in ("table", "definition"):
            for cond, atoms, text in split_tables(r):
                for tgt, rel, word, neg in hits_in(text):
                    found.append({"target": tgt, "src": r["id"], "ref": r["ref"], "condition": cond, "atoms": atoms,
                                  "condition_read_by": "table row (planet aspecting the Moon in a sign), exact parser (engine/work_verses.py)" if atoms else None,
                                  "relation": rel, "polarity": "-" if neg else "+", "words": text, "matched": word, "shape": "table row"})
            continue
        if r["kind"] not in ("rule", "yoga") or SKIP_FOR.search(r["for"] or "") or SKIP_FOR.search(r["content"][:60]):
            continue
        atoms = WV.parse(re.sub(r"\s+at birth$", "", r["for"] or ""))
        coloned = sum(1 for c in clauses(r["content"]) if ":" in c)
        # review 2: a verse whose results change by house ("in the 3rd ...; elsewhere ...") is never applied on the bare condition
        keyed = bool(re.search(r"\b(elsewhere|otherwise|in other houses|in other places)\b", r["content"], re.I))
        for ci, cl in enumerate(clauses(r["content"])):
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
            if a is not None and r.get("condition"):
                # part 6 agreement check: the record's own 'condition' field adds terms the 'for' words do not carry
                # (lagna, navamsa, varga); the exact parser would read only part of the verse, so it is not used
                a, extra = None, True
            how = "verse words, exact parser (engine/work_verses.py)" if a is not None else None
            why = None if a is not None else ("condition text not in a shape we read exactly" if atoms is None else
                                              "the clause adds its own conditions (planets, houses, aspects, periods, or results that change by house)")
            if a is None:
                # part 6: the project's coded condition for the whole verse, used only when this clause carries no
                # condition of its own beyond the verse's (one pre-colon condition at most, nothing in the result part)
                own = keyed or bool(EXTRA_COND.search(body)) or coloned > 1 or (bool(pre) and ci > 0)
                kind, why2 = coded_for(r["id"])
                if kind == "facts" and not own and re.search(r"\b(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu|lord|house|lagna)\b|\b\d{1,2}(st|nd|rd|th)\b", r["for"] or ""):
                    kind, why2 = None, "its coded birth-fact condition leaves out the planet or house the verse also names"
                    why = f"condition read only in part; {why2}"
                if kind == "coded" and not own:
                    g = faithful(r["id"], " ".join(x for x in (r["for"] or "", r.get("condition") or "", pre, body.split(":")[0] if ":" in body else "") if x), r["content"])
                    if g:
                        kind, why2, own = None, g, False
                        why = f"condition read only in part; {g}"
                if kind and not own:
                    a, why = [kind, r["id"]], None
                    how = ("coded condition (rules/coded, project coding pass; evaluator engine/coded_eval.py)" if kind == "coded"
                           else "coded birth facts (nakshatra, pada, tithi, vara, yoga, karana; engine/coded_eval.py)")
                elif kind and own:
                    why = "the clause adds its own conditions (planets, houses, aspects, periods, or results that change by house)"
                elif atoms is None and not (why or "").startswith("condition read only in part"):
                    why = f"condition text not in a shape we read exactly; {why2}"
            for tgt, rel, word, neg in hs:
                found.append({"target": tgt, "src": r["id"], "ref": r["ref"], "condition": r["for"] + (f" [{r['condition']}]" if r.get("condition") else ""),
                              "atoms": a, "condition_read_by": how,
                              "not_applied_because": why, "relation": rel, "polarity": "-" if neg else "+",
                              "words": cl[:240], "matched": word, "shape": "verse",
                              **({"note": NADI_NOTE} if r["id"].startswith("nadi") else {})})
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
    occ_ev = {k: [] for k in O["occupations"]}
    for h in harvest():
        if h["target"].startswith("occ:"):
            k = h["target"][4:]
            assert k in occ_ev, k
            occ_ev[k].append({**h, "target": k, "occupation_note": OCC_NOTE})
            continue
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
                                    "condition_read_by": "livelihood rule (strongest of lagna/Moon/Sun, 10th lord's navamsa lord; engine/career_fit.py)",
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
                      "ability_words": "an 'ability' entry reads the verse's description of the native as a work ability; the verse's own word is in 'matched'", "karakamsa": "Jaimini 1.2 and BPHS 33: karakamsa is read as the Atmakaraka's NAVAMSA sign (the BPHS / Jataka Tattva reading); Abhyankar reads it as the rasi sign, a recorded variant not applied",
                      "coded_gate": "part 6 review 1: a coded condition is used only if it reads the whole verse condition (no planet or qualifier dropped, not empty, no coder note of a gap, source not garbled); otherwise the verse is listed, not applied",
                      "nadi_and_nadiamsa": "Nadi verses are worked examples read as single-chart conditions (approximate); nadiamsa (D150) conditions depend on the birth minute and count only when stable over the time window",
                      "excluded": "varna (caste) verses and any clause that speaks of caste; Lal Kitab; woman-only trimshamsha verses; dasha, transit and prashna verses"},
            "summary": {str(c): stats.get(c, 0) for c in (1, 2, 3, 4)},
            "class1_counts": {"listed": sum(len(v["class1"]) for v in out.values()),
                              "applied": sum(1 for v in out.values() for x in v["class1"] if x["atoms"] is not None),
                              "note": "a class-1 verse whose condition we cannot read exactly is listed but never applied"},
            "evidence": out,
            # part 6: verses that name an occupation outright (direct naming), kept apart from characteristic evidence
            "occupation_verses": {k: v for k, v in occ_ev.items() if v}}


if __name__ == "__main__":
    E = build()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(E, f, ensure_ascii=False, indent=1)
        f.write("\n")
    n1 = sum(len(v["class1"]) for v in E["evidence"].values())
    a1 = sum(1 for v in E["evidence"].values() for x in v["class1"] if x["atoms"] is not None)
    print(f"wrote {OUT}: best class per item {E['summary']}; class-1 entries {n1}, applicable {a1}")
