"""Where the texts disagree: the engine's way first, every other text's way kept as a fallback (owner, 16 Dec 2026:
"For conflicts we can use fallbacks. If something doesn't work one way we can try the conflicting one").

Each entry: the engine's primary rule (what reports use), then fallbacks in the order to try them, each with its text and ref.
`wired` names the engine call that can run the fallback; entries without it are recorded for the astrologer view only
(sensitive topics such as maraka and the body map are never offered to clients).

    from variants import fallbacks;  fallbacks("griha_pravesh_paksha")  -> [ {...}, ... ]
"""
from __future__ import annotations

VARIANTS = [
    # ---------------- muhurta
    {"id": "griha_pravesh_paksha", "topic": "muhurta", "client": True,
     "primary": {"rule": "Lasting starts (griha pravesh, business, job, vehicle, marriage): Shukla paksha or Krishna up to Panchami",
                 "src": "engine/muhurta.py LASTING_START (common Muhurta Chintamani reading)"},
     "fallbacks": [{"rule": "Krishna paksha allowed up to Dashami for house entry", "ref": "Muhurta Chintamani 13 (rules/corpus/muhurta_chintamani_c.json)",
                    "how": "find_muhurta(..., variant='krishna_to_dashami')"}],
     "wired": "muhurta.find_muhurta variant"},
    {"id": "griha_pravesh_strict", "topic": "muhurta", "client": True,
     "primary": {"rule": "House entry: nakshatra, tithi, weekday, yoga, combustion, Kharmas, eclipse, panchaka checks", "src": "engine/muhurta.py"},
     "fallbacks": [{"rule": "Also bar Chaitra month and a movable (chara) lagna for house entry", "ref": "Muhurta Chintamani 13",
                    "how": "find_muhurta(..., variant='mc_strict') when the family wants the stricter reading"}],
     "wired": "muhurta.find_muhurta variant"},
    # ---------------- tajika
    {"id": "asha_saham", "topic": "annual", "client": True,
     "primary": {"rule": "Asha saham = Saturn - Mars (+ lagna; reversed by night)", "src": "engine/annual.py SAHAM"},
     "fallbacks": [{"rule": "Asha saham = Saturn - Venus", "ref": "Tajika Neelakanthi, Samjna Tantra 3 (rules/corpus/tajika_neelakanthi.json)",
                    "how": "sahams(vc, day, variant='tajika_neelakanthi')"}],
     "wired": "annual.sahams variant"},
    {"id": "mitra_saham", "topic": "annual", "client": True,
     "primary": {"rule": "Mitra saham = Jupiter - Punya", "src": "engine/annual.py SAHAM"},
     "fallbacks": [{"rule": "Mitra saham = Guru saham - Punya saham + Venus", "ref": "Tajika Neelakanthi 3",
                    "how": "sahams(vc, day, variant='tajika_neelakanthi')"}],
     "wired": "annual.sahams variant"},
    {"id": "labha_saham", "topic": "annual", "client": True,
     "primary": {"rule": "Labha saham (11th cusp - 11th lord) is computed", "src": "engine/annual.py SAHAM"},
     "fallbacks": [{"rule": "Not one of Tajika Neelakanthi's 50 sahams: drop it", "ref": "Tajika Neelakanthi 3",
                    "how": "sahams(vc, day, variant='tajika_neelakanthi') leaves it out"}],
     "wired": "annual.sahams variant"},
    # ---------------- vastu
    {"id": "vastu_kitchen", "topic": "vastu", "client": True,
     "primary": {"rule": "Kitchen in the South-East (Agni)", "src": "rules/links.py, rules/vastu16.py, Mayamata 26.215, Vishwakarma Prakash"},
     "fallbacks": [{"rule": "Kitchen in the North or North-East (Parjanya pada)", "ref": "Manasara (rules/corpus/manasara.json notes)",
                    "how": "use when the South-East cannot hold the kitchen"},
                   {"rule": "Kitchen in the North-West as the common second choice", "ref": "modern 16-zone practice (tier C)",
                    "how": "third choice"}],
     "wired": "ask vastu answer"},
    {"id": "vastu_bedroom", "topic": "vastu", "client": True,
     "primary": {"rule": "Master bedroom in the South-West", "src": "rules/links.py"},
     "fallbacks": [{"rule": "Bedroom in the South", "ref": "Vishwakarma Prakash"},
                   {"rule": "Bedroom in the East or South-East", "ref": "Manasara"}],
     "wired": "ask vastu answer"},
    {"id": "vastu_purusha_head", "topic": "vastu", "client": False,
     "primary": {"rule": "Vastu Purusha lies with head in the North-East", "src": "Vishwakarma Prakash, Manasara"},
     "fallbacks": [{"rule": "Head to the East", "ref": "Mayamata"}]},
    {"id": "vastu_north_deity", "topic": "vastu", "client": False,
     "primary": {"rule": "North is ruled by Kubera", "src": "engine DIRECTION_DEITY"},
     "fallbacks": [{"rule": "North is ruled by Soma", "ref": "Mayamata"}]},
    {"id": "vastu_well", "topic": "vastu", "client": True,
     "primary": {"rule": "Water source (well, borewell, tank) in the North-East", "src": "Vishwakarma Prakash, common practice"},
     "fallbacks": [{"rule": "Well in the South-East", "ref": "Manasara"}],
     "wired": "ask vastu answer"},
    {"id": "vastu_grid", "topic": "vastu", "client": False,
     "primary": {"rule": "64-pada grid for houses", "src": "Mayamata"},
     "fallbacks": [{"rule": "81-pada grid for houses", "ref": "Samarangana Sutradhara"}]},
    {"id": "vastu_ayadi", "topic": "vastu", "client": False,
     "primary": {"rule": "Ayadi from the sum of length, breadth and perimeter", "src": "Mayamata"},
     "fallbacks": [{"rule": "Ayadi from the area", "ref": "Vishwakarma Prakash"}, {"rule": "Ayadi from length, breadth and perimeter taken separately", "ref": "Manasara"}]},
    # ---------------- numbers
    {"id": "number_4_7_planets", "topic": "numerology", "client": True,
     "primary": {"rule": "4 = Rahu, 7 = Ketu", "src": "rules/links.py MULANK_PLANET (Indian practice)"},
     "fallbacks": [{"rule": "4 = Uranus, 7 = Neptune", "ref": "Cheiro, Book of Numbers (rules/corpus/numerology.json)",
                    "how": "read 4 and 7 as sudden-change and dreamy-intuitive numbers when the Rahu/Ketu reading does not fit the person"}],
     "wired": "ask numerology answer"},
    {"id": "bhagyank", "topic": "numerology", "client": True,
     "primary": {"rule": "Destiny number from the full birth date", "src": "rules/links.py bhagyank"},
     "fallbacks": [{"rule": "Day, month and year numbers kept separate", "ref": "Cheiro"}]},
    {"id": "panchaswara", "topic": "swara", "client": False,
     "primary": {"rule": "Name swara from the first vowel", "src": "engine/rare_more.py"},
     "fallbacks": [{"rule": "Varna swara from the column of the first consonant", "ref": "Narapati Swarodaya 2 (rules/corpus/swarodaya.json)"}]},
    # ---------------- chart reading (astrologer view)
    {"id": "kemadruma_bhanga", "topic": "yoga", "client": False,
     "primary": {"rule": "Kemadruma cancelled by a planet in a kendra from lagna or Moon", "src": "engine yoga rules"},
     "fallbacks": [{"rule": "Also cancelled by the Moon or a planet in a kendra navamsa", "ref": "Mansagari"},
                   {"rule": "Book conditions as given", "ref": "Sarvartha Chintamani 9.7b"}]},
    {"id": "vapi_yoga", "topic": "yoga", "client": False,
     "primary": {"rule": "Vapi: all planets in panaphara or apoklima houses", "src": "engine classical.py"},
     "fallbacks": [{"rule": "Vapi: no planet in houses 1, 2 or 12", "ref": "Mansagari"}]},
    {"id": "aspect_strength", "topic": "aspects", "client": False,
     "primary": {"rule": "Aspect strength by degree (continuous)", "src": "engine/strength.py drishti_value"},
     "fallbacks": [{"rule": "Aspect by sign graded 1/4, 1/2, 3/4, full", "ref": "Mansagari; Hora Ratnam 3"}]},
    {"id": "dasha_choice", "topic": "dasha", "client": False,
     "primary": {"rule": "Vimshottari for every chart", "src": "engine/chart.py"},
     "fallbacks": [{"rule": "Ashtottari for bright-half (Shukla) births, Vimshottari for dark-half births", "ref": "Mansagari",
                    "how": "annual.ashtottari is computed; compare when Vimshottari timing misses"}]},
    {"id": "drekkana_bala", "topic": "strength", "client": False,
     "primary": {"rule": "Drekkana bala: male planets in the 1st decanate, Mercury and Saturn in the 2nd, female planets in the 3rd", "src": "engine/strength.py"},
     "fallbacks": [{"rule": "Female planets strong in the 2nd decanate, neuter in the 3rd", "ref": "Hora Ratnam 1"}]},
    {"id": "fateful_moon_degrees", "topic": "yoga", "client": False,
     "primary": {"rule": "Moon's fateful degrees per Saravali (Aries 8, Cancer 12 ...)", "src": "rules/corpus/saravali_*.json"},
     "fallbacks": [{"rule": "Aries 28, Cancer 22 ...", "ref": "Hora Ratnam 5"}]},
    {"id": "maraka_exceptions", "topic": "longevity", "client": False,
     "primary": {"rule": "Maraka lists per lagna", "src": "rules/bphs34.py"},
     "fallbacks": [{"rule": "Sun does not kill for Cancer, Venus not for Virgo, Mars not for Libra", "ref": "Laghu Parashari 3 (notes)"}]},
    {"id": "body_map", "topic": "health", "client": False,
     "primary": {"rule": "Kalapurusha body map (Cancer chest/stomach, Leo heart)", "src": "engine/classical.py BODY"},
     "fallbacks": [{"rule": "Cancer heart, Leo stomach", "ref": "BPHS 4.4"}]},
    {"id": "taurus_mercury", "topic": "functional", "client": False,
     "primary": {"rule": "Taurus lagna: Sun listed auspicious", "src": "rules/bphs34.py"},
     "fallbacks": [{"rule": "Taurus lagna: Mercury listed auspicious", "ref": "Laghu Parashari 5"}]},
    {"id": "lal_kitab_mercury", "topic": "lal_kitab", "client": False,
     "primary": {"rule": "Engine Lal Kitab tables", "src": "rules/lal_kitab.py"},
     "fallbacks": [{"rule": "Mercury pakka ghar 6; maturity age 32 (not 34); andha teva; extra rin types", "ref": "Lal Kitab 1939-1952 (rules/corpus/lal_kitab_*.json)"}]},
    {"id": "kalaprakasika_tables", "topic": "vargas", "client": False,
     "primary": {"rule": "Standard drekkana, dashamsha, shodashamsha and yoni tables", "src": "engine/vargas.py, engine/matching.py"},
     "fallbacks": [{"rule": "Kalaprakasika's own drekkana, dashamsha, shodashamsha and yoni tables", "ref": "Kalaprakasika (kalaprakashika_b.json)"}]},
]

BY_ID = {v["id"]: v for v in VARIANTS}


def fallbacks(vid: str) -> list:
    return BY_ID[vid]["fallbacks"] if vid in BY_ID else []


def client_variants(topic: str | None = None) -> list:
    return [v for v in VARIANTS if v.get("client") and (topic is None or v["topic"] == topic)]
