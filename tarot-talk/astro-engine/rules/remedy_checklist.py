"""
Reference checklist of remedies Indian astrologers commonly give (owner, 12 Dec 2026).
(item, source, in_engine). Grows with every outside reading, ChatGPT/Gemini answer and review:
add the item here first with in_engine=False, then build it. tests/test_remedy_conflicts.py prints the score.
"""
CHECKLIST = [
    ("Beej mantra + japa count per planet", "Mantra tradition", True),
    ("Navagraha stotra per planet (Aditya Hridayam etc.)", "Puranic", True),
    ("Vyasa Navagraha Stotra, all 9 verses", "Vyasa", False),
    ("Daan items per planet (Navadhanya)", "Temple practice", True),
    ("Daan only for calmed planets (balance gate)", "Owner rule + tradition", True),
    ("Weekday vrat; Purnima; Ekadashi; Pradosh; Sankashti", "Puranic", True),
    ("Vrat safety guard", "Owner rule", True),
    ("Samidha tree per planet", "BPHS navagraha homa", True),
    ("Nakshatra deity and tree", "Taittiriya Brahmana; Nakshatra vriksha", True),
    ("Nakshatra deity mantras", "Vedic", False),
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
    ("Dosha: Angarak, Vish yoga, Nadi/Bhakoot", "Mixed", False),
    ("Gandmool / Gandanta shanti (free form)", "Muhurta texts", False),
    ("Surya arghya (Surya namaskar not yet)", "Puranic / practice", True),
    ("Aushadhi snan (herbal bath) per planet", "Classical shanti texts", False),
    ("Muhurta for starting remedies", "Muhurta Chintamani", True),
    ("Tajika Muntha-year care", "Tajika", True),
    ("Jaimini Atmakaraka deity", "Jaimini", False),
    ("KP significator deity prayer", "KP readers", False),
    ("Remedy per life problem (debt, marriage delay, job, court, child)", "Rulebook areas", True),
    ("Why common remedies are left out, per planet", "Owner rule", True),
]
