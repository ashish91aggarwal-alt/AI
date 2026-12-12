"""
REMEDY UNIVERSE (owner's ask, 12 Dec 2026): every common Indian remedy system, each item with its source,
so the engine can give any client a full, sourced remedy set. Builds on remedy_systems.py (the list of systems).

Tiers: A classical text, B established practice, C modern/popular. Status "out" items are listed so the engine
knows them and can explain why it does not prescribe them (owner rules: no gems, no costly pujas, no fear).
Tradition, not tested predictors.
"""

# ------------------------------------------------------------------ per planet
# keys: beej mantra (Mantra Maharnava tradition), gayatri/stotra, deity, day, colour, metal, daan items (BPHS/Phaladeepika
# practice), vrat, yantra, rudraksha (Shiva Purana/Padma Purana mukhi lists, popular mapping), samidha plant (BPHS
# navagraha homa: Arka, Palasha, Khadira, Apamarga, Ashvattha, Udumbara, Shami, Durva, Kusha), seva, animal (Lal Kitab),
# gem (OUT: listed only), root substitute (popular, still OUT as a "gem substitute"), food, direction, number.
PLANET = {
    "Sun": dict(beej="Om Hraam Hreem Hraum Sah Suryaya Namah (7,000)", stotra="Aditya Hridayam; Surya Gayatri", deity="Surya; Shiva",
                day="Sunday", colour="red, saffron", metal="copper", daan="wheat, jaggery, copper, red cloth", vrat="Sunday vrat (Ravivar)",
                yantra="Surya Yantra (picture for prayer)", rudraksha="1 or 12 mukhi", samidha="Arka (Aak)", seva="father, seniors, government work",
                animal="cow (Lal Kitab: monkeys also)", gem="Ruby (OUT)", food="wheat, jaggery", direction="East", number=1),
    "Moon": dict(beej="Om Shraam Shreem Shraum Sah Chandraya Namah (11,000)", stotra="Chandra Kavach; Shiva Chalisa; Om Namah Shivaya", deity="Shiva; Parvati",
                 day="Monday", colour="white, silver", metal="silver", daan="rice, milk, white cloth, silver", vrat="Monday vrat; Purnima vrat",
                 yantra="Chandra Yantra (picture)", rudraksha="2 mukhi", samidha="Palasha", seva="mother, older women",
                 animal="(Lal Kitab) cow, horse", gem="Pearl (OUT)", food="rice, milk, kheer", direction="North-West", number=2),
    "Mars": dict(beej="Om Kraam Kreem Kraum Sah Bhaumaya Namah (10,000)", stotra="Hanuman Chalisa; Rin Mochan Mangal Stotra; Mangal Kavach", deity="Hanuman; Kartikeya",
                 day="Tuesday", colour="red", metal="copper", daan="red lentils (masoor), jaggery, red cloth", vrat="Tuesday vrat",
                 yantra="Mangal Yantra (picture)", rudraksha="3 mukhi", samidha="Khadira (Khair)", seva="brothers, soldiers, police",
                 animal="monkeys (Lal Kitab)", gem="Red Coral (OUT)", food="masoor dal, sweets on Tuesday", direction="South", number=9),
    "Mercury": dict(beej="Om Braam Breem Braum Sah Budhaya Namah (9,000)", stotra="Vishnu Sahasranama; Ganesha Atharvashirsha", deity="Vishnu; Ganesha",
                    day="Wednesday", colour="green", metal="bronze", daan="green moong, green cloth, books", vrat="Wednesday vrat; Ekadashi",
                    yantra="Budh Yantra (picture)", rudraksha="4 mukhi", samidha="Apamarga (Chirchita)", seva="sisters, daughters, students",
                    animal="parrots, goats (Lal Kitab)", gem="Emerald (OUT)", food="moong", direction="North", number=5),
    "Jupiter": dict(beej="Om Graam Greem Graum Sah Gurave Namah (19,000)", stotra="Vishnu Sahasranama; Guru Stotra; Brihaspati Kavach", deity="Vishnu; Brihaspati; Dattatreya",
                    day="Thursday", colour="yellow", metal="gold (OUT as purchase), brass", daan="chana dal, turmeric, yellow cloth, books to students", vrat="Thursday vrat; Ekadashi",
                    yantra="Guru Yantra (picture)", rudraksha="5 mukhi", samidha="Ashvattha (Peepal)", seva="teachers, priests, elders",
                    animal="(Lal Kitab) feeding at temples", gem="Yellow Sapphire (OUT)", food="chana dal, besan, banana", direction="North-East", number=3),
    "Venus": dict(beej="Om Draam Dreem Draum Sah Shukraya Namah (16,000)", stotra="Sri Suktam; Kanakadhara Stotram; Lakshmi Sahasranama", deity="Lakshmi",
                  day="Friday", colour="white, cream, pink", metal="silver", daan="white rice, curd, sugar, white cloth, perfume", vrat="Friday vrat (Santoshi/Lakshmi)",
                  yantra="Shukra Yantra or Sri Yantra (picture)", rudraksha="6 mukhi", samidha="Udumbara (Gular)", seva="wife, women, artists",
                  animal="cow (Lal Kitab)", gem="Diamond / white sapphire (OUT)", food="kheer, white sweets", direction="South-East", number=6),
    "Saturn": dict(beej="Om Praam Preem Praum Sah Shanaye Namah (23,000)", stotra="Shani Stotra (Dashrath krit); Hanuman Chalisa; Shani Chalisa", deity="Shani; Hanuman; Bhairav",
                   day="Saturday", colour="black, dark blue", metal="iron", daan="black sesame, mustard oil, black cloth, iron, urad", vrat="Saturday vrat",
                   yantra="Shani Yantra (picture)", rudraksha="7 or 14 mukhi", samidha="Shami", seva="workers, servants, the poor, the old",
                   animal="crows, black dogs (Lal Kitab)", gem="Blue Sapphire (OUT)", food="urad, sesame", direction="West", number=8),
    "Rahu": dict(beej="Om Bhraam Bhreem Bhraum Sah Rahave Namah (18,000)", stotra="Durga Saptashati (Kavach/Argala); Durga Chalisa", deity="Durga; Bhairav",
                 day="Saturday", colour="smoky grey, blue", metal="lead/mixed", daan="blankets, coconut, barley, mustard", vrat="Saturday; Durga Ashtami",
                 yantra="Rahu Yantra (picture)", rudraksha="8 mukhi", samidha="Durva", seva="sweepers, outcasts, the sick",
                 animal="dogs, birds (Lal Kitab)", gem="Hessonite (OUT)", food="barley", direction="South-West", number=4),
    "Ketu": dict(beej="Om Sraam Sreem Sraum Sah Ketave Namah (17,000)", stotra="Ganesha Atharvashirsha; Matsya stotra", deity="Ganesha; Chitragupta",
                 day="Tuesday or Saturday", colour="mixed, grey-brown", metal="mixed", daan="blankets, sesame, mixed grains", vrat="Sankashti Chaturthi",
                 yantra="Ketu Yantra (picture)", rudraksha="9 mukhi", samidha="Kusha", seva="sadhus, the needy",
                 animal="dogs (Lal Kitab)", gem="Cat's eye (OUT)", food="mixed grains", direction="South-West (contested)", number=7),
}
PLANET_SOURCES = {"beej": ("B", "Mantra Maharnava / Navagraha stotra tradition; counts as commonly given"),
                  "daan": ("A", "BPHS graha shanti; Phaladeepika"), "samidha": ("A", "BPHS navagraha homa list"),
                  "rudraksha": ("C", "Shiva Purana lists mukhi; planet mapping is popular practice"),
                  "animal": ("B", "Lal Kitab"), "gem": ("X", "owner rule: no gems"), "yantra": ("C", "temple practice; picture only")}

# ------------------------------------------------------------------ nakshatra: deity and tree (Nakshatra Vriksha, Ayurvedic/temple lists)
NAKSHATRA = [
    ("Ashwini", "Ashwini Kumaras", "Kuchla (Strychnos)"), ("Bharani", "Yama", "Amla"), ("Krittika", "Agni", "Gular (Udumbara)"),
    ("Rohini", "Brahma", "Jamun"), ("Mrigashira", "Soma", "Khair"), ("Ardra", "Rudra", "Agar / Shisham"),
    ("Punarvasu", "Aditi", "Bamboo"), ("Pushya", "Brihaspati", "Peepal"), ("Ashlesha", "Nagas", "Nagkesar"),
    ("Magha", "Pitris", "Banyan"), ("Purva Phalguni", "Bhaga", "Palash"), ("Uttara Phalguni", "Aryaman", "Pakar (Plaksha)"),
    ("Hasta", "Savitar", "Chameli (Jasmine)"), ("Chitra", "Vishvakarma", "Bel (Bilva)"), ("Swati", "Vayu", "Arjun"),
    ("Vishakha", "Indra-Agni", "Nagkesar / Vikankata"), ("Anuradha", "Mitra", "Maulshree (Bakul)"), ("Jyeshtha", "Indra", "Semal"),
    ("Mula", "Nirriti", "Sal"), ("Purva Ashadha", "Apah (Waters)", "Ashoka"), ("Uttara Ashadha", "Vishvedevas", "Kathal (Jackfruit)"),
    ("Shravana", "Vishnu", "Aak (Arka)"), ("Dhanishta", "Vasus", "Shami"), ("Shatabhisha", "Varuna", "Kadamba"),
    ("Purva Bhadrapada", "Aja Ekapada", "Mango"), ("Uttara Bhadrapada", "Ahirbudhnya", "Neem"), ("Revati", "Pushan", "Mahua"),
]
NAKSHATRA_SOURCE = ("B/C", "Deities: Taittiriya Brahmana / Vedanga Jyotisha (A). Trees: Nakshatra Vriksha lists in Ayurveda and temple practice; lists vary (C).")

# ------------------------------------------------------------------ doshas: free remedies only; costly versions listed OUT
DOSHA = {
    "Manglik": (["Hanuman Chalisa on Tuesdays", "Match with another Manglik chart or check cancellation rules (BPHS/Muhurta texts)", "Masoor daan on Tuesday"],
                ["Kumbh vivah / costly Mangal shanti puja (OUT)"], "B"),
    "Kaal Sarp": (["Om Namah Shivaya daily", "Water and milk on a Shivling on Mondays, Nag Panchami prayer"],
                  ["Paid Kaal Sarp puja at Trimbakeshwar sold as must-do (OUT)"], "C (the dosha itself is not in BPHS)"),
    "Pitru": (["Tarpan and feeding in Pitru Paksha", "Feed crows, cows, dogs on Amavasya", "Respect elders; keep family photos clean"],
              ["Narayan Bali sold as must-do (OUT)"], "B"),
    "Sade Sati / Kantaka Shani": (["Hanuman Chalisa / Shani Stotra on Saturdays", "Serve workers and the old", "Mustard oil daan on Saturday"],
                                  ["Blue sapphire (OUT)", "Costly Shani shanti (OUT)"], "B"),
    "Grahan (Sun/Moon with Rahu/Ketu)": (["Aditya Hridayam (Sun) or Om Namah Shivaya (Moon)", "Daan on eclipse day"], ["Paid grahan puja (OUT)"], "C"),
    "Guru Chandal (Jupiter with Rahu)": (["Respect teachers; Vishnu Sahasranama on Thursdays", "Chana dal daan"], [], "C"),
    "Kemadruma (Moon alone)": (["Om Namah Shivaya; Monday vrat", "Keep silver; serve mother"], [], "B"),
    "Shrapit (Saturn with Rahu)": (["Hanuman Chalisa; Shani Stotra on Saturdays"], ["Paid shrapit puja (OUT)"], "C"),
}

# ------------------------------------------------------------------ 16-zone Vastu: per zone keep / avoid / colour (modern 16-zone school, tier C)
ZONE_REMEDY = {
    "N": ("green plants, cash box, water pot, mirrors", "red, heavy cupboards, dustbin", "green, blue"),
    "NNE": ("medicines, water, light colours, Amla/Tulsi picture", "toilet, red objects", "light blue, white"),
    "NE": ("prayer place, water pot, open light space", "heavy storage, toilet, dustbin, shoes", "white, light yellow"),
    "ENE": ("family photos, sitting area", "heavy items, clutter", "light green"),
    "E": ("sunrise picture, brass/copper sun, open window", "black or dark objects, heavy walls without windows", "green, light"),
    "ESE": ("light use only; churning symbols", "bedroom, long sitting", "light green"),
    "SE": ("kitchen, stove, electricals, red lamp", "water tank, blue items", "red, orange, pink"),
    "SSE": ("gym, electricals, red items", "water", "red"),
    "S": ("bedroom, awards, red/orange decor", "water body, open space", "red, orange"),
    "SSW": ("dustbin, waste, unused items", "valuables, prayer place", "yellow, light brown"),
    "SW": ("master bed, heavy stock, owner's seat, family pictures", "water, toilet, open space", "yellow, brown"),
    "WSW": ("study table, savings, books", "toilet", "white, grey"),
    "W": ("dining, storage, metal items", "clutter, broken things", "white, grey, silver"),
    "WNW": ("toilet, storage of old things", "bedroom of a sad or ill person", "white, grey"),
    "NW": ("goods to sell, vehicles, guest room, metal", "heavy permanent stock", "white, silver"),
    "NNW": ("bedroom of a couple, light decor", "toilet, red", "white, light pink"),
}

# ------------------------------------------------------------------ other systems, so the engine knows the whole field
OTHER = {
    "Numerology remedies": (["Planet day prayer of the mulank's planet", "Lucky colour/day of the number"], ["Paid name-spelling change sold as must-do (OUT)"], "C"),
    "KP remedies": (["Prayer to the deity of the significator planet (KP readers' practice)"], [], "C"),
    "Jaimini": (["Prayer to the deity of the Atmakaraka (Jaimini tradition)", "Arudha lagna house kept clean in Vastu (modern)"], [], "B/C"),
    "Tajika (yearly)": (["Care for the Muntha house's matters that year; prayer to the year lord"], [], "B"),
    "Nadi / Bhrigu": (["Karma-based seva tied to the planet in the reading"], ["Paid parihara pujas sold as must-do (OUT)"], "C"),
    "Lal Kitab": (["See rules/lal_kitab.py (house-wise upay, safety-filtered)"], ["Upay that harm others or waste food (OUT)"], "B"),
    "Seva and conduct": (["Feed animals tied to the planet", "Serve the relatives tied to the planet", "Keep promises; no lying (Mercury), no ego (Sun)"], [], "B"),
    "Plants": (["Plant or care for the planet's samidha tree or the birth nakshatra's tree"], [], "B/C"),
    "Fasting": (["Weekday vrat of the planet; Ekadashi; Purnima; Pradosh; Sankashti"], ["Fasting when unwell, pregnant or on medicine without a doctor (OUT)"], "B"),
}


def planet_set(p: str) -> dict:
    """Full sourced remedy set for one planet (gems and costly items flagged OUT)."""
    d = dict(PLANET[p])
    return {k: v for k, v in d.items()}


def free_line(p: str) -> str:
    """One short free remedy line for reports: prayer + daan + seva."""
    d = PLANET[p]
    return f"{d['stotra'].split(';')[0]} on {d['day']}; give {d['daan'].split(',')[0]}; serve {d['seva'].split(',')[0]}."
