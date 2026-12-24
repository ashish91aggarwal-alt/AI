"""Graha-yajna (navagraha shanti) details from the Puranas and Smriti, read by the knowledge scout
(corpus queue, 15 Dec 2026). Tier A. Adds what rules/remedies.py BPHS84 (samidh, dakshina) did not hold:
the food offering (naivedya) per planet, the opening of each planet's Vedic mantra, and the planet's seat
in the navagraha mandala. Samidh and dakshina in these texts agree with BPHS 84 (checked).

Sources: Garuda Purana (Dutt) ch.101 "Propitiation of malignant planets" (per-planet lists given in order);
Yajnavalkya Smriti 1.295-308 graha-shanti (same lists); Agni Purana ch.167 grahayajna (mandala seats).
"""
NAIVEDYA = {   # food offered in the planet's homa / puja (our English)
    "Sun": "rice cooked with jaggery (gudodana)",
    "Moon": "milk-rice kheer (payasa)",
    "Mars": "plain sacrificial rice (havishyanna)",
    "Mercury": "rice cooked in milk (ksheerodana)",
    "Jupiter": "curd-rice (dadhyodana)",
    "Venus": "ghee with rice (ghritodana)",
    "Saturn": "sesame cakes / til-khichdi (krisara)",
    "Rahu": None,   # text gives meat; not adopted (no harm to animals). Use the Saturn-style til offering.
    "Ketu": "mixed coloured rice (chitranna)",
}
NAIVEDYA_REJECTED = {"Rahu": "text gives cooked meat; against the never-advise list (harm to animals)"}

VEDIC_MANTRA_OPENING = {  # the Vedic (not beej) mantra each planet is invoked with
    "Sun": "Aa krishnena rajasa (RV 1.35.2)", "Moon": "Imam deva (YV 9.40)", "Mars": "Agnir murdha (RV 8.44.16)",
    "Mercury": "Udbudhyasva agne (YV 15.54)", "Jupiter": "Brihaspate ati yad aryo (RV 2.23.15)",
    "Venus": "Annat parisruto rasam (YV 19.75)", "Saturn": "Shanno devir abhishtaye (RV 10.9.4)",
    # Rahu: Matsya Purana 93.33-37 and Garuda 101; Yajnavalkya 1.301 and Agni 164.7 give "Kandat kandat" instead
    "Rahu": "Kaya nash chitra (RV 4.31.1)", "Ketu": "Ketum krinvann aketave (RV 1.6.3)",
}

MANDALA_SEAT = {  # Agni Purana 167
    "Sun": "centre", "Moon": "south-east", "Mars": "south", "Mercury": "north-east", "Jupiter": "north",
    "Venus": "east", "Saturn": "west", "Rahu": "south-west", "Ketu": "north-west",
}

GENERAL = [
    ("graha_yajna_who", "A", "A person troubled by a planet should worship that planet (graha-yajna) for peace and prosperity",
     "Garuda Purana 101; Yajnavalkya 1.295"),
    ("homa_count", "A", "Each planet's samidh offered 108 (or 28) times with honey, ghee and curd", "Agni Purana 167; Yajnavalkya 1.302"),
]
TIER = "A"
SOURCE = "Garuda Purana 101; Yajnavalkya Smriti 1.295-308; Agni Purana 167"
