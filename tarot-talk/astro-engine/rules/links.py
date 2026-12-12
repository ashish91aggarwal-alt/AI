"""
LINKS LAYER: numerology <-> planet, Vastu direction/room <-> planet, Lal Kitab houses/relatives <-> planet.

Every link carries a source tier (A classical text, B established practice, C popular/modern) and a
short source note, so content and remedies can say how strong the tradition behind a claim is.
These are TRADITION links for content and remedy guidance - they were not tested as predictors.
"""

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

# ---------------- numerology (Indian / Chaldean practice) ----------------
MULANK_PLANET = {1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury", 6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars"}
NUMEROLOGY_TIER = ("C", "Modern Indian numerology (Cheiro-style planet-number mapping); drikpanchang: 4/13/22 -> Rahu")
CHALDEAN = {**dict.fromkeys("AIJQY", 1), **dict.fromkeys("BKR", 2), **dict.fromkeys("CGLS", 3), **dict.fromkeys("DMT", 4),
            **dict.fromkeys("EHNX", 5), **dict.fromkeys("UVW", 6), **dict.fromkeys("OZ", 7), **dict.fromkeys("FP", 8)}
PYTHAGOREAN = {c: i % 9 + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}


def reduce9(n: int) -> int:
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n


def mulank(day: int) -> int:
    """Birth number from the day of birth (1-31)."""
    return reduce9(day)


def bhagyank(year: int, month: int, day: int) -> int:
    """Destiny number from the full date."""
    return reduce9(sum(int(d) for d in f"{year}{month}{day}"))


def name_number(name: str, system: str = "chaldean") -> dict:
    t = CHALDEAN if system == "chaldean" else PYTHAGOREAN
    tot = sum(t.get(c, 0) for c in name.upper() if c.isalpha())
    return {"system": system, "total": tot, "number": reduce9(tot), "planet": MULANK_PLANET[reduce9(tot)] if tot else None,
            "note": "Chaldean and Pythagorean often disagree for the same name; neither was tested as a predictor."}


# ---------------- Vastu: directions and rooms ----------------
# Classical 8-direction roster (planets from East in order: Sun, Venus, Mars, Rahu, Saturn, Moon, Mercury, Jupiter)
DIRECTION_PLANET = {"East": "Sun", "South-East": "Venus", "South": "Mars", "South-West": "Rahu", "West": "Saturn",
                    "North-West": "Moon", "North": "Mercury", "North-East": "Jupiter"}
DIRECTION_TIER = ("B", "Classical graha-dik roster (BPHS ch.3; Saravali/Brihat Jataka list from East); repeated across Vastu schools")
DIRECTION_DEITY = {"East": "Indra", "South-East": "Agni", "South": "Yama", "South-West": "Nirriti", "West": "Varuna",
                   "North-West": "Vayu", "North": "Kubera", "North-East": "Ishana (Shiva)"}
KETU_DIRECTION = {"value": "South-West (shared with Rahu)", "contested": ["North-West (Agamic navagraha temple layout)", "North-East", "South-East"],
                  "tier": "C", "note": "Schools disagree; most rosters put both nodes in the South-West."}
ROOM_PLANET = {   # room -> (planet, tier, note)
    "toilet": ("Rahu", "C", "Popular Vastu: toilet is Rahu's seat; keep clean, dry, door closed"),
    "bathroom": ("Moon", "C", "Popular Vastu: bathing area is the Moon's; separate from the toilet ('grahan' if mixed)"),
    "kitchen": ("Venus", "B", "South-East / Agni corner; fire place"),
    "pooja room": ("Jupiter", "B", "North-East / Ishana; keep light and clutter-free"),
    "master bedroom": ("Rahu", "B", "South-West: heavy, stable corner for the head of the family"),
    "main entrance": ("Sun", "B", "East/North/North-East preferred"),
    "locker / cash": ("Mercury", "B", "North is Kubera's direction - wealth"),
    "store / heavy items": ("Saturn", "C", "West/South-West: heavy, stable"),
    "staircase": ("Saturn", "C", "South/West/South-West in most schools"),
    "guest room": ("Moon", "C", "North-West: movement, air"),
    "study": ("Mercury", "C", "North/East for focus"),
}
VASTU_TIP = {  # report wording; the one source for the report, reels and remedy answers
    "Sun": "Keep the East side open and bright. Let morning light into the home.",
    "Moon": "Keep the North-West tidy. Clean water pots and fix leaking taps.",
    "Mars": "Keep the South wall solid and the stove clean.",
    "Mercury": "Keep the North clutter-free, with plants and a tidy cash place.",
    "Jupiter": "Keep the North-East clean and light. No heavy items or dustbin there.",
    "Venus": "Keep the South-East kitchen clean. Fragrance and a tidy bedroom help.",
    "Saturn": "Fix leaks and broken things. Keep the West clean and store no junk.",
    "Rahu": "Keep the toilet clean, dry and its door closed. Clear junk from the South-West.",
    "Ketu": "Clean corners and drains. Keep a small, calm prayer corner.",
}

# ---------------- Lal Kitab ----------------
# house karaka table (astrobix): the 12th is Rahu's, so Jupiter is 2, 5, 9, 11
LK_PAKKA_GHAR = {"Sun": [1], "Jupiter": [2, 5, 9, 11], "Mars": [3, 8], "Moon": [4], "Ketu": [6], "Mercury": [6, 7],
                 "Venus": [7], "Saturn": [8, 10], "Rahu": [12]}
LK_TIER = ("B", "Lal Kitab (1939-52) as tabulated by later practitioners (astrobix/astrosage summaries)")
LK_FRIENDS = {
    "Sun": (["Jupiter", "Mars", "Moon"], ["Venus", "Saturn", "Rahu", "Ketu"]),
    "Moon": (["Jupiter", "Mars", "Sun", "Saturn"], ["Rahu", "Ketu"]),
    "Mars": (["Sun", "Moon", "Jupiter"], ["Mercury", "Ketu"]),
    "Venus": (["Saturn", "Mercury", "Ketu"], ["Sun", "Moon", "Rahu"]),
    "Mercury": (["Venus", "Sun", "Rahu"], ["Moon"]),
    "Saturn": (["Mercury", "Venus", "Rahu"], ["Sun", "Moon", "Mars"]),
    "Rahu": (["Mercury", "Saturn", "Ketu"], ["Sun", "Venus", "Mars"]),
    "Jupiter": (["Sun", "Moon", "Mars"], ["Mercury", "Venus"]),
    "Ketu": (["Venus", "Rahu"], ["Moon", "Mars"]),
}
LK_RELATIVES = {  # report wording; the one source for the report, reels and remedy answers
    "Sun": "father, government, authority",
    "Moon": "mother and the maternal side",
    "Mars": "brothers",
    "Mercury": "sister, daughter, bua",
    "Jupiter": "father, grandfather, guru",
    "Venus": "spouse and the women of the house",
    "Saturn": "uncles, workers, helpers",
    "Rahu": "in-laws and maternal grandparents",
    "Ketu": "son, nephew, mama",
}
LK_ANIMAL = {"Ketu": "dog", "Saturn": "crow, buffalo", "Venus": "cow", "Mercury": "goat, parrot", "Sun": "horse?",
             "Moon": "horse (white)", "Jupiter": "lion?", "Mars": "deer?", "Rahu": "elephant"}
LK_ANIMAL_TIER = ("C", "Animal links vary by commentator; '?' marks weak ones - use only dog/crow/cow in content")

# ---------------- planet basics shared by all systems ----------------
DAY = {"Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday", "Mercury": "Wednesday", "Jupiter": "Thursday",
       "Venus": "Friday", "Saturn": "Saturday", "Rahu": "Saturday", "Ketu": "Tuesday"}
COLOUR = {  # report wording; the one source for the report, reels and remedy answers
    "Sun": "orange, copper",
    "Moon": "white, silver",
    "Mars": "red",
    "Mercury": "green",
    "Jupiter": "yellow",
    "Venus": "white, pink",
    "Saturn": "black, navy",
    "Rahu": "grey, smoky",
    "Ketu": "brown, mixed colours",
}
FREE_REMEDY = {  # safe, free or cheap, widely given; report wording
    "Sun": "Offer water to the Sun at sunrise. Respect your father and seniors.",
    "Moon": "Respect your mother. Keep drinking water clean. Om Namah Shivaya on Monday.",
    "Mars": "Hanuman Chalisa on Tuesday. Count to ten when angry.",
    "Mercury": "Green grass to a cow on Wednesday. Help a child study.",
    "Jupiter": "Respect teachers and elders. A small yellow daan on Thursday.",
    "Venus": "Keep the home clean and fragrant. Respect women. Lakshmi aarti on Friday.",
    "Saturn": "Help workers and the needy on Saturday. Fix what is broken. Be punctual.",
    "Rahu": "Keep the toilet and corners clean. Join a clean-up of a public place once a month. Om Raam Rahave Namah.",
    "Ketu": "Feed a stray dog. Ganesh puja. A few minutes of silence daily.",
}


def planet_links(p: str) -> dict:
    nums = [n for n, q in MULANK_PLANET.items() if q == p]
    dirs = [d for d, q in DIRECTION_PLANET.items() if q == p]
    if p == "Ketu":
        dirs = [KETU_DIRECTION["value"]]
    rooms = [r for r, (q, _, _) in ROOM_PLANET.items() if q == p]
    fr, en = LK_FRIENDS[p]
    return {"planet": p, "numbers": nums, "birth_days": [d for d in range(1, 32) if mulank(d) in nums],
            "direction": dirs, "rooms": rooms, "vastu_tip": VASTU_TIP[p],
            "lk_pakka_ghar": LK_PAKKA_GHAR[p], "lk_friends": fr, "lk_enemies": en, "lk_relatives": LK_RELATIVES[p],
            "day": DAY[p], "colour": COLOUR[p], "free_remedy": FREE_REMEDY[p],
            "tiers": {"numerology": NUMEROLOGY_TIER[0], "direction": DIRECTION_TIER[0], "lal_kitab": LK_TIER[0]}}


def mulank_card(n: int) -> dict:
    """Everything for one mulank reel: planet, the 'why' chain, free remedy, Vastu tip, LK relatives."""
    p = MULANK_PLANET[n]
    L = planet_links(p)
    why = [f"Mulank {n} is ruled by {p} (numerology, tier {NUMEROLOGY_TIER[0]})."]
    if L["direction"]:
        why.append(f"In Vastu, {p} rules the {L['direction'][0]} (tier {DIRECTION_TIER[0]}).")
    if L["rooms"]:
        r = L["rooms"][0]
        why.append(f"Popular Vastu links the {r} to {p} (tier {ROOM_PLANET[r][1]}): {ROOM_PLANET[r][2]}.")
    why.append(f"Lal Kitab ties {p} to {L['lk_relatives']}.")
    return {"mulank": n, "planet": p, "birth_days": L["birth_days"], "why_chain": why,
            "remedy": L["free_remedy"], "vastu_tip": L["vastu_tip"], "day": L["day"], "colour": L["colour"],
            "frame": "maana jaata hai - tradition, not a guarantee"}
