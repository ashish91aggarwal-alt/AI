"""
Remedy knowledge base: every ingredient of a remedy mapped to planets
(weights sum to 1 per ingredient) with a source tier, so ANY remedy - ours
or another astrologer's - can be turned into a planet vector and weighed.

Tiers: A classical text (BPHS 84 etc.), B several independent traditions/
authorities agree, C popular / single list / sources conflict.
"""

SUBSTANCE = {   # donated, fed, offered or kept
 "jaggery": ({"Sun": 0.5, "Mars": 0.5}, "B", "Sun item (Lal Kitab lists) and Mars/Hanuman Tuesday item"),
 "gud": ({"Sun": 0.5, "Mars": 0.5}, "B", "jaggery"),
 "wheat": ({"Sun": 1.0}, "B", "Sun grain"),
 "rice": ({"Moon": 1.0}, "B", "Moon grain"), "milk": ({"Moon": 1.0}, "B", ""),
 "masoor": ({"Mars": 1.0}, "B", "red lentil"), "red lentil": ({"Mars": 1.0}, "B", ""),
 "moong": ({"Mercury": 1.0}, "B", "green gram"), "green": ({"Mercury": 1.0}, "C", "green items"),
 "chana": ({"Jupiter": 1.0}, "B", "chana dal"), "turmeric": ({"Jupiter": 1.0}, "B", ""), "haldi": ({"Jupiter": 1.0}, "B", ""),
 "banana": ({"Jupiter": 1.0}, "C", ""),
 "curd": ({"Venus": 1.0}, "B", ""), "ghee": ({"Venus": 0.5, "Sun": 0.5}, "C", ""), "jowar": ({"Venus": 1.0}, "C", "Lal Kitab Venus item"),
 "sesame": ({"Saturn": 0.7, "Ketu": 0.3}, "B", "til"), "til": ({"Saturn": 0.7, "Ketu": 0.3}, "B", ""),
 "mustard oil": ({"Saturn": 1.0}, "B", ""), "urad": ({"Saturn": 1.0}, "B", ""), "iron": ({"Saturn": 0.6, "Rahu": 0.4}, "A", "BPHS 84.25: iron for Rahu; Saturn metal"),
 "coal": ({"Rahu": 1.0}, "C", "Lal Kitab"), "barley": ({"Rahu": 1.0}, "C", "Lal Kitab"), "coconut": ({"Rahu": 0.6, "Ketu": 0.4}, "C", ""),
 "blanket": ({"Ketu": 0.6, "Saturn": 0.4}, "C", ""),
 "copper": ({"Sun": 0.6, "Mars": 0.4}, "B", ""), "silver": ({"Moon": 0.7, "Venus": 0.3}, "B", ""),
 "gold": ({"Jupiter": 0.6, "Sun": 0.4}, "B", ""),
 "red cloth": ({"Mars": 0.7, "Sun": 0.3}, "B", ""), "yellow cloth": ({"Jupiter": 1.0}, "A", "BPHS 84.25 cloth for Jupiter"),
}

RECIPIENT = {   # who is fed / served
 "bull": ({"Mars": 0.7, "Moon": 0.3}, "A", "BPHS 84.25: bull is Mars's dakshina; Nandi (Shiva/Moon) secondary"),
 "ox": ({"Mars": 0.7, "Moon": 0.3}, "A", "as bull"),
 "cow": ({"Venus": 0.4, "Moon": 0.3, "Jupiter": 0.3}, "B", "Lal Kitab: cow = Venus; BPHS 84.25: cow is Sun's dakshina"),
 "black cow": ({"Saturn": 1.0}, "A", "BPHS 84.25"),
 "goat": ({"Ketu": 1.0}, "A", "BPHS 84.25"),
 "horse": ({"Venus": 1.0}, "A", "BPHS 84.25"),
 "dog": ({"Ketu": 1.0}, "B", "Lal Kitab and common practice"),
 "crow": ({"Saturn": 1.0}, "B", "Saturn / ancestors"),
 "monkey": ({"Mars": 0.7, "Sun": 0.3}, "C", "Hanuman"),
 "fish": ({"Rahu": 0.5, "Moon": 0.5}, "C", ""),
 "birds": ({"Mercury": 1.0}, "C", ""), "ants": ({"Rahu": 0.5, "Saturn": 0.5}, "C", ""),
 "poor": ({"Saturn": 1.0}, "B", "labourers / needy = Saturn"),
 "girls": ({"Mercury": 0.5, "Venus": 0.5}, "C", "kanya"),
 "brahmin": ({"Jupiter": 1.0}, "A", "BPHS 84.23-24 brahmana bhojana"),
}

TREE = {   # planted, watered or worshipped
 # BPHS 84.21 samidh trees (A)
 "arka": ({"Sun": 1.0}, "A", "BPHS 84.21"), "aak": ({"Sun": 1.0}, "A", "BPHS 84.21"),
 "palash": ({"Moon": 1.0}, "A", "BPHS 84.21"), "khair": ({"Mars": 1.0}, "A", "BPHS 84.21 (khadira)"),
 "apamarga": ({"Mercury": 1.0}, "A", "BPHS 84.21"), "peepal": ({"Jupiter": 1.0}, "A", "BPHS 84.21 (pippala)"),
 "gular": ({"Venus": 1.0}, "A", "BPHS 84.21 (udumbara)"), "shami": ({"Saturn": 1.0}, "A", "BPHS 84.21"),
 "durva": ({"Rahu": 1.0}, "A", "BPHS 84.21"), "kusha": ({"Ketu": 1.0}, "A", "BPHS 84.21"),
 # popular associations
 "neem": ({"Saturn": 0.4, "Ketu": 0.4, "Mars": 0.2}, "B",
          "Saturn & Ketu in several independent popular sources; Mars in some; nakshatra tree of Uttara Bhadrapada (most lists) or Hasta (one list)"),
 "banana": ({"Jupiter": 1.0}, "C", "Thursday banana-tree worship"),
 "tulsi": ({"Mercury": 0.5, "Jupiter": 0.5}, "C", ""),
 "banyan": ({"Jupiter": 0.5, "Ketu": 0.5}, "C", "Magha nakshatra tree"),
}
NAKSHATRA_TREE_NOTE = "nakshatra-tree lists differ between sources (tier C)"

GEM = {   # gem: (planet, is_substitute)
 "ruby": ("Sun", False), "manik": ("Sun", False), "garnet": ("Sun", True), "spinel": ("Sun", True),
 "pearl": ("Moon", False), "moti": ("Moon", False), "moonstone": ("Moon", True),
 "coral": ("Mars", False), "moonga": ("Mars", False), "carnelian": ("Mars", True), "red agate": ("Mars", True),
 "emerald": ("Mercury", False), "panna": ("Mercury", False), "jade": ("Mercury", True), "peridot": ("Mercury", True),
 "yellow sapphire": ("Jupiter", False), "pukhraj": ("Jupiter", False), "yellow topaz": ("Jupiter", True), "sunela": ("Jupiter", True),
 "diamond": ("Venus", False), "heera": ("Venus", False), "white sapphire": ("Venus", True), "zircon": ("Venus", True), "opal": ("Venus", True),
 "blue sapphire": ("Saturn", False), "neelam": ("Saturn", False), "amethyst": ("Saturn", True), "blue topaz": ("Saturn", True),
 "hessonite": ("Rahu", False), "gomed": ("Rahu", False),
 "cat's eye": ("Ketu", False), "lehsunia": ("Ketu", False),
}
SUBSTITUTE_POTENCY = 0.6     # uparatna works more gently (B: several authorities)
FINGER = {"ring": {"Sun", "Mars", "Ketu", "Venus"}, "little": {"Mercury", "Moon", "Ketu"},
          "index": {"Jupiter"}, "middle": {"Saturn", "Rahu", "Venus"}}
METAL_FIT = {"Sun": {"gold", "copper"}, "Moon": {"silver"}, "Mars": {"gold", "copper"},
             "Mercury": {"gold", "silver"}, "Jupiter": {"gold"}, "Venus": {"silver", "platinum", "gold"},
             "Saturn": {"silver", "iron", "panchdhatu"}, "Rahu": {"silver", "panchdhatu"}, "Ketu": {"silver"}}

DAY = {"sunday": "Sun", "ravivar": "Sun", "monday": "Moon", "somvar": "Moon", "tuesday": "Mars",
       "mangalvar": "Mars", "wednesday": "Mercury", "budhvar": "Mercury", "thursday": "Jupiter",
       "guruvar": "Jupiter", "friday": "Venus", "shukravar": "Venus", "saturday": "Saturn", "shanivar": "Saturn"}

ACTION = {   # action -> (mode, efficacy prior)
 "feed": ("pacify", 0.75), "donate": ("pacify", 0.75), "daan": ("pacify", 0.75),
 "flow": ("pacify", 0.6), "plant": ("propitiate", 0.6), "water": ("propitiate", 0.55),
 "wear": ("strengthen", 0.8), "chant": ("propitiate", 0.9), "mantra": ("propitiate", 0.9),
 "worship": ("propitiate", 0.7), "puja": ("propitiate", 0.7), "fast": ("propitiate", 0.5),
 "serve": ("pacify", 0.8),
}

SYMBOL = {   # objects kept / colours / places
 "peacock feather": ({"Rahu": 0.7, "Ketu": 0.15, "Venus": 0.15}, "B",
                     "Rahu remedy in several independent popular sources; Krishna/Lakshmi link"),
 "morpankh": ({"Rahu": 0.7, "Ketu": 0.15, "Venus": 0.15}, "B", "peacock feather"),
 "mor pankh": ({"Rahu": 0.7, "Ketu": 0.15, "Venus": 0.15}, "B", "peacock feather"),
 "blue": ({"Saturn": 0.7, "Rahu": 0.3}, "C", "colour of Saturn/Rahu"),
 "pen": ({"Mercury": 1.0}, "C", "writing = Mercury"),
 "shani mandir": ({"Saturn": 1.0}, "B", "Saturn worship"), "shani temple": ({"Saturn": 1.0}, "B", ""),
 "hanuman": ({"Mars": 0.5, "Saturn": 0.5}, "B", "Hanuman worship for Mars/Saturn"),
 "ganga": ({"Jupiter": 0.4, "Sun": 0.3, "Moon": 0.3}, "C", "tirtha/pitru puja; exact puja unknown -> low confidence"),
 "ghat": ({"Jupiter": 0.4, "Sun": 0.3, "Moon": 0.3}, "C", "as ganga"),
 "night": ({"Saturn": 0.5, "Rahu": 0.5}, "C", "night timing"),
}
BEEJA = {"hram hrim": "Sun", "shram shrim": "Moon", "kram krim": "Mars", "bram brim": "Mercury",
         "gram grim": "Jupiter", "dram drim": "Venus", "pram prim": "Saturn", "bhram bhrim": "Rahu",
         "sram srim": "Ketu", "shanishcharay": "Saturn", "shanaishcharaya": "Saturn",
         "suryaya": "Sun", "chandraya": "Moon", "bhaumaya": "Mars", "budhaya": "Mercury",
         "guruve": "Jupiter", "shukraya": "Venus", "rahave": "Rahu", "ketave": "Ketu"}
ACTION.update({"keep": ("propitiate", 0.5), "offer": ("propitiate", 0.7), "visit": ("propitiate", 0.6)})
