"""
REMEDY UNIVERSE (owner's ask, 12 Dec 2026): every common Indian remedy system, each item with its source,
so the engine can give any client a full, sourced remedy set. Builds on remedy_systems.py (the list of systems).

Tiers: A classical text, B established practice, C modern/popular. Status "out" items are listed so the engine
knows them and can explain why it does not prescribe them (owner rules: no gems, no costly pujas, no fear).
Tradition, not tested predictors.
"""

from datetime import datetime

# ------------------------------------------------------------------ per planet
# keys: beej mantra (Mantra Maharnava tradition), gayatri/stotra, deity, day, colour, metal, daan items (BPHS/Phaladeepika
# practice), vrat, yantra, rudraksha (Shiva Purana/Padma Purana mukhi lists, popular mapping), samidha plant (BPHS
# navagraha homa: Arka, Palasha, Khadira, Apamarga, Ashvattha, Udumbara, Shami, Durva, Kusha), seva, animal (Lal Kitab),
# gem (OUT: listed only), root substitute (popular, still OUT as a "gem substitute"), food, direction, number.
PLANET = {
    "Sun": dict(beej="Om Hraam Hreem Hraum Sah Suryaya Namah (7,000)", stotra="Aditya Hridayam; Surya Gayatri", deity="Surya; Shiva",
                day="Sunday", colour="red, saffron", metal="copper", daan="wheat, jaggery, copper, red cloth", vrat="Sunday vrat (Ravivar)",
                yantra="Surya Yantra (picture for prayer)", rudraksha="12 mukhi (1 mukhi is costly and often fake: not prescribed)", samidha="Arka (Aak)", seva="father, seniors, government work",
                animal="cow (Lal Kitab: monkeys also)", gem="Ruby (OUT)", food="wheat, jaggery", direction="East", number=1),
    "Moon": dict(beej="Om Shraam Shreem Shraum Sah Chandraya Namah (11,000)", stotra="Chandra Kavach; Shiva Chalisa; Om Namah Shivaya", deity="Shiva; Parvati",
                 day="Monday", colour="white, silver", metal="silver", daan="rice, milk, white cloth, silver", vrat="Monday vrat; Purnima vrat",
                 yantra="Chandra Yantra (picture)", rudraksha="2 mukhi", samidha="Palasha", seva="mother, older women",
                 animal="(Lal Kitab) cow, horse", gem="Pearl (OUT)", food="rice, milk, kheer", direction="North-West", number=2),
    "Mars": dict(beej="Om Kraam Kreem Kraum Sah Bhaumaya Namah (10,000)", stotra="Hanuman Chalisa; Rin Mochan Mangal Stotra; Mangal Kavach", deity="Hanuman; Kartikeya",
                 day="Tuesday", colour="red", metal="copper", daan="toor dal (Navadhanya; masoor in North India), jaggery, red cloth", vrat="Tuesday vrat",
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
                  day="Friday", colour="white, cream, pink", metal="silver", daan="white beans (Navadhanya), curd, sugar, white cloth, perfume", vrat="Friday vrat (Santoshi/Lakshmi)",
                  yantra="Shukra Yantra or Sri Yantra (picture)", rudraksha="6 mukhi", samidha="Udumbara (Gular)", seva="wife, women, artists",
                  animal="cow (Lal Kitab)", gem="Diamond / white sapphire (OUT)", food="kheer, white sweets", direction="South-East", number=6),
    "Saturn": dict(beej="Om Praam Preem Praum Sah Shanaye Namah (23,000)", stotra="Shani Stotra (Dashrath krit); Hanuman Chalisa; Shani Chalisa", deity="Shani; Hanuman; Bhairav",
                   day="Saturday", colour="black, dark blue", metal="iron", daan="black sesame, mustard oil, black cloth, iron", vrat="Saturday vrat",
                   yantra="Shani Yantra (picture)", rudraksha="7 mukhi (14 mukhi is costly: not prescribed)", samidha="Shami", seva="workers, servants, the poor, the old",
                   animal="crows, black dogs (Lal Kitab)", gem="Blue Sapphire (OUT)", food="black sesame", direction="West", number=8),
    "Rahu": dict(beej="Om Bhraam Bhreem Bhraum Sah Rahave Namah (18,000)", stotra="Durga Saptashati (Kavach/Argala); Durga Chalisa", deity="Durga; Bhairav",
                 day="Saturday", colour="smoky grey, blue", metal="lead/mixed", daan="urad (black gram), blankets, coconut, mustard", vrat="Saturday; Durga Ashtami",
                 yantra="Rahu Yantra (picture)", rudraksha="8 mukhi", samidha="Durva", seva="sweepers, outcasts, the sick",
                 animal="dogs, birds (Lal Kitab)", gem="Hessonite (OUT)", food="urad", direction="South-West", number=4),
    "Ketu": dict(beej="Om Sraam Sreem Sraum Sah Ketave Namah (17,000)", stotra="Ganesha Atharvashirsha; Ketu verse of the Vyasa Navagraha Stotra", deity="Ganesha; Chitragupta",
                 day="Tuesday or Saturday", colour="mixed, grey-brown", metal="mixed", daan="horse gram (kulthi), blankets, sesame", vrat="Sankashti Chaturthi",
                 yantra="Ketu Yantra (picture)", rudraksha="9 mukhi", samidha="Kusha", seva="sadhus, the needy",
                 animal="dogs (Lal Kitab)", gem="Cat's eye (OUT)", food="horse gram (kulthi)", direction="North-West in temple layouts; South-West in many Vastu rosters (disputed)", number=7),
}
# ---- single source of truth: wherever the engine already had a table, use it (no second copy that can drift).
import remedies as _R, trees as _T, links as _L
from remedy_systems import STOTRAS as _ST
for _p, _d in PLANET.items():
    _pr = _R.PLANET_REMEDIES[_p]
    _d["beej"] = f"{_pr['mantra']} ({_pr['japa']:,})"
    _d["daan"] = _pr["daan"].split(" / ")[0]
    _d["vrat"] = _pr["fast"]
    _d["day"] = _pr["day"].split(" / ")[0]
    _d["samidha"] = _T.PLANET_TREE[_p]
    _d["stotra"] = _ST[_p][0]
    _d["seva"] = _pr["behaviour"].split(" / ")[0]
    _d["animal"] = _L.LK_ANIMAL.get(_p, _d["animal"])

PLANET_SOURCES = {"metal": ("C", "popular list; BPHS list differs"),
                  "beej": ("B", "Mantra Maharnava / Navagraha stotra tradition; counts as commonly given"),
                  "daan": ("B", "Navadhanya grain per planet (temple practice); BPHS graha shanti gives other gifts (cow, conch, gold)"), "samidha": ("A", "BPHS navagraha homa list"),
                  "rudraksha": ("C", "Shiva Purana lists mukhi; planet mapping is popular practice"),
                  "animal": ("C", "Lal Kitab; table not yet checked against the 1952 text - do not print until checked"), "gem": ("X", "owner rule: no gems"), "yantra": ("C", "temple practice; picture only")}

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
NAKSHATRA = [(n, deity, _T.NAK_TREE[i]) for i, (n, deity, _) in enumerate(NAKSHATRA)]
NAKSHATRA_SOURCE = ("B/C", "Deities: Taittiriya Brahmana / Vedanga Jyotisha (A). Trees: Nakshatra Vriksha lists in Ayurveda and temple practice; lists vary (C).")

# ------------------------------------------------------------------ doshas: free remedies only; costly versions listed OUT
DOSHA = {
    "Manglik": (["Hanuman Chalisa on Tuesdays", "Match with another Manglik chart or check cancellation rules (BPHS/Muhurta texts)", "Masoor daan on Tuesday"],
                ["Kumbh vivah / costly Mangal shanti puja (OUT)"], "B"),
    "All planets between Rahu and Ketu (popularly Kaal Sarp; not in BPHS)": (["Om Namah Shivaya daily", "Water and milk on a Shivling on Mondays, Nag Panchami prayer"],
                  ["Paid Kaal Sarp puja at Trimbakeshwar sold as must-do (OUT)"], "C (the dosha itself is not in BPHS)"),
    "Pitru": (["Tarpan and feeding in Pitru Paksha", "Feed crows, cows, dogs on Amavasya", "Respect elders; keep family photos clean"],
              ["Narayan Bali sold as must-do (OUT)"], "B"),
    "Sade Sati / Kantaka Shani": (["Hanuman Chalisa / Shani Stotra on Saturdays", "Serve workers and the old", "Mustard oil daan on Saturday"],
                                  ["Blue sapphire (OUT)", "Costly Shani shanti (OUT)"], "B"),
    "Sun or Moon with Rahu/Ketu (popularly called Grahan)": (["Aditya Hridayam (Sun) or Om Namah Shivaya (Moon)", "Daan on eclipse day"], ["Paid grahan puja (OUT)"], "C"),
    "Guru Chandal (Jupiter with Rahu)": (["Respect teachers; Vishnu Sahasranama on Thursdays", "Chana dal daan"], [], "C"),
    "Kemadruma (Moon alone)": (["Om Namah Shivaya; Monday vrat", "Keep silver; serve mother"], [], "B"),
    "Saturn with Rahu (popularly called Shrapit; modern label)": (["Hanuman Chalisa; Shani Stotra on Saturdays"], ["Paid shrapit puja (OUT)"], "C"),
}

# ------------------------------------------------------------------ 16-zone Vastu: per zone keep / avoid / colour (modern 16-zone school, tier C)
# "Keep" means: fine if it is already there, or place movable items there. Never advice to rebuild or move rooms.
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
    """Full sourced remedy set for one planet (gems and costly items flagged OUT), with the safety lines."""
    d = dict(PLANET[p]); d["safety"] = SAFETY
    return d


def free_line(p: str) -> str:
    """One short free remedy line for reports: prayer + daan + seva."""
    d = PLANET[p]
    return f"{d['stotra'].split(';')[0]} on {d['day']}; give {d['daan'].split(',')[0]}; serve {d['seva'].split(',')[0]}."


SAFETY = [
    "Fasting: not when pregnant, diabetic, on regular medicine, elderly, under 18 or unwell; ask a doctor first.",
    "Plants: Kuchla seeds and Aak (Arka) sap are poisonous; keep them away from children and pets, or pick another tree.",
    "Animal feeding: only food that is safe for that animal (no bread soaked in oil for dogs, no sweets for cows in excess).",
    "Lal Kitab 'flow in river' items: put them in a clean flowing tap drain or give them away; never pollute rivers.",
    "Remedies are tradition, not medical treatment; see a doctor for any symptom.",
]
MISSING_TODO = ["Vyasa Navagraha Stotra (all 9 verses)", "Surya arghya and Surya namaskar", "Nakshatra deity mantras",
                "Gandmool / Gandanta shanti (free form)", "Angarak, Vish yoga, Nadi/Bhakoot doshas", "Aushadhi snan (herbal bath) per planet"]

# ------------------------------------------------------------------ batch E (13 Dec 2026): items from the remedy checklist
# Vyasa Navagraha Stotra (public domain, attributed to Vedavyasa), one verse per planet, transliterated.
NAVAGRAHA_STOTRA = {
    "Sun": "Japa kusuma sankasham kashyapeyam mahadyutim, tamorim sarva papaghnam pranatosmi divakaram",
    "Moon": "Dadhi shankha tusharabham kshirodarnava sambhavam, namami shashinam somam shambhor mukuta bhushanam",
    "Mars": "Dharani garbha sambhutam vidyut kanti samaprabham, kumaram shakti hastam tam mangalam pranamamyaham",
    "Mercury": "Priyangu kalika shyamam rupena apratimam budham, saumyam saumya gunopetam tam budham pranamamyaham",
    "Jupiter": "Devanam cha rishinam cha gurum kanchana sannibham, buddhi bhutam trilokesham tam namami brihaspatim",
    "Venus": "Hima kunda mrinalabham daityanam paramam gurum, sarva shastra pravaktaram bhargavam pranamamyaham",
    "Saturn": "Nilanjana samabhasam ravi putram yamagrajam, chhaya martanda sambhutam tam namami shanaishcharam",
    "Rahu": "Ardha kayam maha viryam chandraditya vimardanam, simhika garbha sambhutam tam rahum pranamamyaham",
    "Ketu": "Palasha pushpa sankasham taraka graha mastakam, raudram raudratmakam ghoram tam ketum pranamamyaham",
}
NAVAGRAHA_STOTRA_SOURCE = ("B", "Navagraha Stotra attributed to Vedavyasa; recited across India; public domain")


NAK_MANTRA = ["Om Ashvibhyam namah", "Om Yamaya namah", "Om Agnaye namah", "Om Prajapataye namah", "Om Somaya namah",
    "Om Rudraya namah", "Om Adityai namah", "Om Brihaspataye namah", "Om Sarpebhyo namah", "Om Pitribhyo namah",
    "Om Bhagaya namah", "Om Aryamne namah", "Om Savitre namah", "Om Tvashtre namah", "Om Vayave namah",
    "Om Indragnibhyam namah", "Om Mitraya namah", "Om Indraya namah", "Om Nirritaye namah", "Om Adbhyo namah",
    "Om Vishvebhyo Devebhyo namah", "Om Vishnave namah", "Om Vasubhyo namah", "Om Varunaya namah",
    "Om Ajaikapade namah", "Om Ahirbudhnyaya namah", "Om Pushne namah"]   # dative name-mantras of the Vedic star deities (tier B/C)


def nakshatra_mantra(i: int) -> str:
    """i counts from 0 (Ashwini = 0) to 26."""
    if not 0 <= i < 27: raise ValueError("nakshatra index must be 0..26 (Ashwini = 0)")
    return NAK_MANTRA[i]


DOSHA.update({
    "Mars with Rahu (popularly Angarak)": (["Hanuman Chalisa on Tuesdays", "Keep temper and driving in check; no risky stunts"], ["Paid Angarak puja sold as must-do (OUT)"], "C (modern label)"),
    "Saturn with Moon (Saturn-Moon combination)": (["Om Namah Shivaya on Mondays", "Shani Stotra on Saturdays", "Talk to someone you trust when low; see a doctor for low mood"], [], "C (modern label)"),
    "Nadi / Bhakoot (marriage matching)": (["Check the classical cancellations first: Bhakoot is cancelled when sign lords are the same or friends; Nadi when the stars or padas differ in the allowed ways", "Mahamrityunjaya mantra together, free"], ["Paid Nadi dosha nivaran puja (OUT)", "Calling off a marriage on this alone (OUT)"], "B"),
    "Gandmool / Gandanta birth": (["Prayer to the birth-star deity on the birth-star day each month (see nakshatra_mantra)", "Feed the needy on that day (general seva, not a planet's daan)"], ["Costly 27-day Gandmool shanti sold as must-do (OUT)"], "C (monthly prayer is a modern form of the 27th-day shanti)"),
})

JAIMINI_AK = ("B", "Jaimini tradition: pray to the deity of the Atmakaraka planet (same deity table as PLANET[...]['deity'])")
KP_SIG = ("C", "KP readers: pray to the deity of the main significator planet of the matter")


# ---- pickers (batch F): which planet's deity Jaimini and KP point to, computed from the chart
_SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
_SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]


JAIMINI_DEITY = {"Sun": "Shiva (or Rama)", "Moon": "Gauri / Parvati", "Mars": "Skanda (Kartikeya) or Hanuman", "Mercury": "Vishnu",
                 "Jupiter": "Samba Shiva (or Vishnu)", "Venus": "Lakshmi", "Saturn": "Vishnu", "Rahu": "Durga", "Ketu": "Ganesha"}   # Jaimini ishta list (jagannathhora.com/ishta-devata)


def jaimini_deities(chart: dict, birth_utc, on_date: str) -> dict:
    """Atmakaraka deity, and ishta devata from the 12th sign from the Karakamsha in the navamsa
    (planet there, else that sign's lord) - BPHS / Jaimini tradition, tier B."""
    import jaimini as J
    j = J.jaimini(chart, birth_utc, on_date)
    ak = j["atmakaraka"]
    km = _SIGNS.index(j["karakamsa"]); s12 = (km + 11) % 12
    inside = [p for p in chart["planets"] if p.get("navamsa") == _SIGNS[s12] and p["name"] in PLANET]
    # several planets there: the strongest decides (Jaimini). Strength here: navamsa dignity first (exalted > own > other),
    # then the higher degree within its sign as the tie-break
    EXN = {"Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn", "Mercury": "Virgo", "Jupiter": "Cancer", "Venus": "Pisces", "Saturn": "Libra"}
    def _str(p):
        nav = p.get("navamsa"); own = nav in [_SIGNS[i] for i, l in enumerate(_SIGN_LORD) if l == p["name"]]
        return (2 if EXN.get(p["name"]) == nav else 1 if own else 0, p["longitude"] % 30)
    ishta = max(inside, key=_str)["name"] if inside else _SIGN_LORD[s12]
    return {"atmakaraka": ak, "ak_deity": PLANET[ak]["deity"], "ishta_planet": ishta, "ishta_deity": JAIMINI_DEITY[ishta], "use": "mention only, as a pointer; prayer follows the balance check",
            "how": f"12th from Karakamsha ({_SIGNS[s12]}): " + (f"{ishta} sits there" if inside else f"empty, so its lord {ishta}"),
            "tier": JAIMINI_AK[0]}


def kp_deity(b, event: str) -> dict:
    """KP: pray to the deity of the cusp sub-lord that decides the matter (KP readers' practice, tier C)."""
    import kp as K
    from chart import kp_chart
    j = K.judge(kp_chart(b), event)
    p = j["cusp_sub_lord"]
    return {"event": event, "planet": p, "deity": PLANET[p]["deity"], "tier": KP_SIG[0], "label": "a KP reader's custom, not a classical rule"}


EXTRA_PRACTICE = {   # free practices from the batch E review (tier B unless noted)
    "Sun": ["Surya namaskar at sunrise, within your fitness (practice, tier C as a remedy)"],
    "Saturn": ["Water to a Pipal tree on Saturdays (Pipal worship)"],
    "Mars": ["Sundarkand on Tuesdays or Saturdays"],
    "all": ["Navagraha Kavach (recited, free)"],
}

# ---- eclipse days (batch F): what tradition does on a grahan day, free only; dates from muhurta._eclipse_dates
ECLIPSE_PRACTICE = (["During the eclipse: chant quietly (Om Namah Shivaya, Mahamrityunjaya, or the Sun/Moon verse of the Navagraha Stotra)",
                     "After it ends: bath, and a small giving of food to the needy if your chart allows giving (balance check)",
                     "No new start, signing or payment on an eclipse day (muhurta rule)"],
                    ["Fasting through sutak for the old, ill, pregnant or children (OUT)", "Paid grahan dosh puja (OUT)"], "B")
# the giving line after an eclipse is shown only when balance allows giving for the Sun (solar) or Moon (lunar): see traditions_block()


def eclipse_days(start, days=365, tz=5.5) -> list:
    """[(date, 'solar'|'lunar')] for solar and partial/total lunar eclipses in the window (same rule as muhurta.py)."""
    import swisseph as swe
    j0 = swe.julday(start.year, start.month, start.day, 0); end = j0 + days + 1; out = []
    for fn, kind in ((swe.sol_eclipse_when_glob, "solar"), (swe.lun_eclipse_when, "lunar")):
        t = j0
        while True:
            r = fn(t, swe.FLG_MOSEPH); jm = r[1][0]
            if jm > end:
                break
            if kind == "solar" or r[0] & (swe.ECL_TOTAL | swe.ECL_PARTIAL):
                y, m, d, h = swe.revjul(jm + tz / 24)
                out.append((f"{y:04d}-{m:02d}-{d:02d}", kind))
            t = jm + 10
    return sorted(out)


def traditions_block(b, chart, dec, keys, today) -> dict:
    """Sakshi's copy: deity pointers from Jaimini and KP, eclipse days ahead with their practice, and extra free practices,
    each filtered by the balance decision (no prayer where prayer_ok is False, giving only when daan_ok)."""
    from datetime import timezone, timedelta
    out = {}
    try:
        bu = datetime(b.year, b.month, b.day, b.hour, b.minute) - timedelta(hours=b.tz_hours)
        out["jaimini"] = jaimini_deities(chart, bu.replace(tzinfo=timezone.utc), today.date().isoformat())
    except Exception as e:
        out["jaimini"] = {"error": str(e)}
    KPMAP = {"career_job": "job_career", "business": "job_career", "marriage_timing": "marriage", "children_conception": "children",
             "property_home": "property_home", "travel_foreign": "foreign_travel_settle", "education_school": "education"}
    out["kp"] = []
    for k in keys:
        if k in KPMAP:
            try:
                x = kp_deity(b, KPMAP[k]); x["prayer_ok"] = (dec.get(x["planet"]) or {}).get("prayer_ok", True); out["kp"].append(x)
            except Exception:
                pass
    try:
        days = eclipse_days(today, 365, b.tz_hours)
    except Exception:
        days = []
    out["eclipses"] = []
    for d, kind in days[:6]:
        pl = "Sun" if kind == "solar" else "Moon"
        give = (dec.get(pl) or {}).get("daan_ok")
        out["eclipses"].append({"date": d, "kind": kind, "practice": [ECLIPSE_PRACTICE[0][0], ECLIPSE_PRACTICE[0][2],
                                ECLIPSE_PRACTICE[0][1] if give else f"After it ends: bath and a quiet prayer (giving {pl}'s things is not advised for this chart now)"]})
    out["extra_practice"] = [t for p, ts in EXTRA_PRACTICE.items() for t in ts if p == "all" or (dec.get(p) or {}).get("prayer_ok")]
    return out
