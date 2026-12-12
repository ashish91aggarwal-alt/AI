"""
Registry of every remedy system astrologers in India commonly use (owner's ask, 12 Dec 2026).

Each system: where it comes from, its tier (A classical text, B established practice, C modern/popular,
X kept out), where it lives in this engine, and what we allow. A report draws remedies per period from
the systems marked "in". Nothing here was tested as a predictor; remedies are tradition, said as tradition.
"""

SYSTEMS = [
    # name, source, tier, engine file(s), status, allowed
    ("Parashari mantra and deity prayer", "BPHS graha shanti chapters", "A", "rules/remedy_rulebook.py, remedy_bank.csv", "in", "planet mantra, deity prayer on the planet's day"),
    ("Daan (giving)", "Navadhanya temple practice; BPHS graha shanti gifts differ", "B", "remedy_bank.csv", "in", "small giving of the planet's items on its day"),
    ("Vrat (fasting)", "Puranic practice", "B", "remedy_bank.csv", "in", "Purnima for Moon, Ekadashi for Jupiter/Mercury, Pradosh for Saturn; health first, no fast if unwell"),
    ("Stotras", "Puranic and Agamic texts", "B", "rules/remedy_systems.py STOTRAS", "in", "free listening or reading; see STOTRAS"),
    ("Lal Kitab upay", "Lal Kitab (1939-52 editions)", "B", "rules/lal_kitab.py, lal_kitab_rules.py", "in", "safety-filtered house-wise upay"),
    ("Vastu, 8 directions", "Classical graha-dik roster, Vastu texts", "B", "rules/links.py", "in", "direction tips per planet"),
    ("Vastu, 16 zones with compass degrees", "Modern 16-zone school (MahaVastu style)", "C", "rules/vastu16.py", "in", "objects, colours, placement, shop layout; no building changes"),
    ("Numerology", "Cheiro-style Indian numerology", "C", "rules/links.py", "in", "mulank/bhagyank links; no paid name changes"),
    ("Colour and day", "Popular practice", "C", "remedy_bank.csv", "in", "planet colour on its day"),
    ("Seva (service)", "Lal Kitab and Puranic practice", "B", "remedy_bank.csv", "in", "feeding animals, helping workers, elders, teachers"),
    ("Ancestors (pitru)", "Garuda Purana, Pitru Paksha practice", "B", "engine/jyotish_diagnosis.py", "in", "Pitru Paksha tarpan, respect, feeding; no costly Narayan Bali sold as must-do"),
    ("Muhurta (good days)", "Muhurta Chintamani", "A", "engine/muhurta.py", "in", "dates to start, sign, buy"),
    ("Tajika yearly chart", "Tajika Neelakanthi", "A", "engine/annual.py", "in", "Muntha house of the year and its care"),
    ("KP", "K.S. Krishnamurti readers", "B", "engine/kp.py", "partial", "timing only; KP has few remedies of its own"),
    ("Jaimini", "Jaimini Sutras", "A", "engine (chara karakas)", "partial", "Atmakaraka deity prayer"),
    ("Rudraksha", "Puranic practice", "C", "remedy_bank.csv", "partial", "only cheap, genuine, never sold as must-do"),
    ("Yantra", "Tantric and temple practice", "C", "rules/remedy_systems.py", "partial", "picture or simple copper yantra for prayer; no paid installation"),
    ("Gemstones", "Garuda Purana, later texts", "X", "-", "out", "owner rule: no gems"),
    ("Costly pujas (Kaal Sarp, Narayan Bali, paid jaap)", "Temple practice", "X", "-", "out", "owner rule: no costly pujas"),
    ("Tantra, black magic removal, totke for harming others", "-", "X", "-", "out", "never"),
    ("Feng Shui", "Chinese practice", "X", "-", "out", "not an Indian system; skip"),
]

STOTRAS = {  # planet / need -> (stotra, day, tier)
    "Sun": ("Aditya Hridayam", "Sunday at sunrise", "A"),
    "Moon": ("Shiva Chalisa or Om Namah Shivaya; Purnima vrat", "Monday / full moon", "B"),
    "Mars": ("Hanuman Chalisa; Rin Mochan Mangal Stotra for debt", "Tuesday", "B"),
    "Mercury": ("Vishnu Sahasranama or Ganesha prayer", "Wednesday", "B"),
    "Jupiter": ("Vishnu Sahasranama or Guru stotra", "Thursday", "B"),
    "Venus": ("Sri Suktam, Kanakadhara Stotram or Lakshmi Sahasranama", "Friday evening", "B"),
    "Saturn": ("Shani Stotra (Dashrath krit) or Hanuman Chalisa", "Saturday", "B"),
    "Rahu": ("Durga Saptashati (Argala/Kavach) or Durga Chalisa", "Saturday", "B"),
    "Ketu": ("Ganesha Atharvashirsha; Vyasa Navagraha Stotra (Ketu verse)", "Tuesday", "B"),
    "obstacles": ("Kaal Bhairav Ashtakam (Adi Shankara)", "Sunday or Ashtami", "B"),
    "wealth": ("Lakshmi Sahasranama or a Sri Yantra picture during prayer", "Friday evening", "C"),
}


def by_status(status="in"):
    return [s for s in SYSTEMS if s[4] == status]
