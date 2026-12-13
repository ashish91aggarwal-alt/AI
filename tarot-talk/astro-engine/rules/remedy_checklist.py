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
    ("Lal Kitab animal table checked against 1952 text (needs the book: owner to buy, like B.V. Raman)", "Lal Kitab 1952", False),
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
    ("Surya namaskar", "Practice", True),
    ("Aushadhi snan: known, not prescribed (lists differ across sources and some use animal products such as ivory; a plain bath before prayer is enough)", "Brihat Samhita-type shanti lists; decision 13 Dec 2026", True),
    ("Muhurta for starting remedies", "Muhurta Chintamani", True),
    ("Tajika Muntha-year care", "Tajika", True),
    ("Jaimini Atmakaraka and ishta deity (reading['traditions']['jaimini'])", "Jaimini", True),
    ("KP cusp sub-lord deity (reading['traditions']['kp'], prayer_ok flag)", "KP readers", True),
    ("Remedy per life problem (debt, marriage delay, job, court, child)", "Rulebook areas", True),
    ("Why common remedies are left out, per planet", "Owner rule", True),
]
CHECKLIST += [(x, "batch F, remedy_audit.py end-to-end", True) for x in [
    "Conflict test: keep/wear/Vastu/colour only for planets being built up (A3)", "Conflict test: prayer only when prayer_ok (A2)",
    "Conflict test: Lal Kitab lines reconciled with balance.decide", "Conflict test: one Lal Kitab upay per planet (A5)",
    "Conflict test: fasting vs client health profile (A6; audit rule only, the engine prescribes no fasting)", "Conflict test: daan only when daan_ok, end-to-end (A1)"]]
CHECKLIST += [(x, "batch E review, 13 Dec 2026", False) for x in [
    "Lal Kitab Varshphal remedies (needs the full 120-year table: Umesh Sharma, Varshphal, or the 1952 Lal Kitab)"]]
CHECKLIST += [(x, "batch F", True) for x in ["Jaimini ishta devata (12th from Karakamsha)", "Navagraha kavach", "Sundarkand", "Pipal worship (Saturday)", "Lagna gandanta (consultant view)", "Gandanta/inauspicious-birth remedy in free form (no must-do puja)"]]
CHECKLIST += [(x, "batch F", True) for x in ["Remedy timing: planet weekday, hora, Shukla paksha (muhurta.py); running-period planet first (balance B7)", "Gochar re-check dates (plan_dates.triggers); eclipse days and practice in reading['traditions'] (giving only if Sun/Moon daan_ok)", "End-to-end audit reads areas, fault cards (worship, daan), start_with lines tagged (X card); kundli report Vastu/worship/stotra follow balance"]]
CHECKLIST += [("Jyotish remedies for children, legal and marital harmony areas (new lenses); health and mind stay care-only by design", "batch F review", True)]
CHECKLIST += [(x, "batch F re-review", True) for x in ["Traditions block shown in Sakshi guide section 7b (Jaimini, KP, eclipses by type, extra practices)", "Card habit, Lal Kitab and worship lines gated by balance (gate_cards)", "Never an empty area (stotra, else conduct fallback)", "Marital harmony gets Uma-Maheshwara prayer, Katyayani only for marriage timing", "Both conflict tests share remedy_audit patterns and include excess-text readings"]]
