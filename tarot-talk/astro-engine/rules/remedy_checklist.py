"""
Reference checklist of remedies Indian astrologers commonly give (owner, 12 Dec 2026).
(item, source, in_engine). Grows with every outside reading, ChatGPT/Gemini answer and review:
add the item here first with in_engine=False, then build it. tests/test_remedy_conflicts.py prints the score.
"""
CHECKLIST = [
    ("Beej mantra + japa count per planet", "Mantra tradition", True),
    ("Navagraha stotra per planet (Aditya Hridayam etc.)", "Puranic", True),
    ("Vyasa Navagraha Stotra, all 9 verses", "Vyasa", True),
    ("Daan items per planet (Navadhanya)", "Temple practice", True),
    ("Daan only for calmed planets (balance gate)", "Owner rule + tradition", True),
    ("Weekday vrat; Purnima; Ekadashi; Pradosh; Sankashti", "Puranic", True),
    ("Vrat safety guard", "Owner rule", True),
    ("Samidha tree per planet", "BPHS navagraha homa", True),
    ("Nakshatra deity and tree", "Taittiriya Brahmana; Nakshatra vriksha", True),
    ("Nakshatra deity mantras", "Vedic", True),
    ("Rudraksha per planet (cheap ones only)", "Shiva Purana / popular", True),
    ("Yantra as picture only", "Temple practice", True),
    ("Lal Kitab house-wise upay", "Lal Kitab", True),
    ("Lal Kitab animal table checked against 1952 text", "Lal Kitab 1952", False),
    ("Vastu 8 directions", "BPHS ch.3 / Vastu", True),
    ("Vastu 16 zones with compass degrees", "Modern 16-zone school", True),
    ("Shop / office Vastu layout", "Modern 16-zone school", True),
    ("Numerology links", "Cheiro-style", True),
    ("Colour and day", "Popular", True),
    ("Seva per planet", "Lal Kitab / Puranic", True),
    ("Pitru remedies (free)", "Garuda Purana practice", True),
    ("Dosha free remedies: Manglik, Kaal Sarp, Pitru, Sade Sati, Kantaka", "Mixed", True),
    ("Dosha: Angarak, Vish yoga, Nadi/Bhakoot", "Mixed", True),
    ("Gandmool / Gandanta shanti (free form)", "Muhurta texts", True),
    ("Surya arghya", "Puranic / practice", True),
    ("Surya namaskar", "Practice", False),
    ("Aushadhi snan (herbal bath) per planet", "Classical shanti texts", False),
    ("Muhurta for starting remedies", "Muhurta Chintamani", True),
    ("Tajika Muntha-year care", "Tajika", True),
    ("Jaimini Atmakaraka deity (text only; no picker function yet)", "Jaimini", False),
    ("KP significator deity prayer (text only; no picker function yet)", "KP readers", False),
    ("Remedy per life problem (debt, marriage delay, job, court, child)", "Rulebook areas", True),
    ("Why common remedies are left out, per planet", "Owner rule", True),
]
CHECKLIST += [(x, "batch E review, 13 Dec 2026", False) for x in [
    "Conflict test: Vastu objects / colours / rudraksha / yantra never for calmed planets",
    "Conflict test: stotra never shown when prayer_ok is False (incl. dosha remedies)",
    "Conflict test: Lal Kitab pacify lines checked against balance.decide",
    "Conflict test: one Lal Kitab remedy at a time", "Conflict test: fasting vs client health profile",
    "Conflict test scans kundli report, plan_dates and remedy_why too",
    "Dasha-lord timing of remedies", "Gochar and eclipse remedies", "Lal Kitab Varshphal remedies",
    "Jaimini ishta devata", "Navagraha kavach", "Sundarkand", "Pipal worship (Saturday)", "Lagna gandanta"]]
