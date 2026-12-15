"""Every source family the system draws on, its truth weight, and status.
Weight is applied through the rule tiers (A 1.0, B 0.7, C 0.4)."""
SOURCES = [
 ("BPHS (Parashara)", "A", "ingested: ch.3,4-8,24-34,39-45,66-72,84 (lordship, yogas, marakas, strength, AV, remedies)"),
 ("Phaladeepika (Mantreswara)", "A", "ingested: ch.5,6,8,12,18,20 + rules; ch.26 transit page unreadable (vedha cross-checked)"),
 ("Jataka Parijata", "A", "pushkara bhaga"),
 ("Prashna Marga", "A", "badhaka; question-chart detail later"),
 ("Uttara Kalamrita", "A", "Harsha/Sarala/Vimala"),
 ("Tajika Neelakanthi", "A", "varshaphal, muntha, mudda, 2 of 16 yogas"),
 ("Muhurta Chintamani tradition", "A/B", "panchang rules, muhurta nakshatra lists"),
 ("Jaimini Upadesa Sutras", "A", "karakas, arudha, chara dasha"),
 ("Brihat Samhita (Varahamihira)", "A", "PLANNED: Vrikshayurveda (tree planting), Ratnapariksha (gem quality), omens"),
 ("Garuda Purana ratna-pariksha", "A", "PLANNED: gem quality/flaws (not planet mapping)"),
 ("Lal Kitab 1939-52 (Pt. Roop Chand Joshi)", "A for LK system", "NEEDS BOOK: house remedies, rin, sleeping planets, varshphal; now only secondary sources (C)"),
 ("Navagraha samidh trees", "A", "BPHS 84.21 - built into remedy ontology"),
 ("Nakshatra-vana tree lists", "C", "lists disagree between sources; used with low weight"),
 ("Uparatna (substitute gems)", "B", "modern ratna-shastra practice; potency x0.6"),
 ("Popular day/animal/food totkas (Hanuman Tuesday, cow/bull feeding)", "B/C", "mapped through planet of the day, item and recipient"),
 ("K.N. Rao school", "B", "double transit, chara dasha method"),
 ("KP readers (K.S. Krishnamurti)", "B", "method only (copyright to 2033)"),
 ("Teacher notes (Heer Chhabriaa)", "A-C by rule", "27 rules adopted after checks"),
 ("Knowledge scout (Instagram teachers, checked against texts)", "A-C by rule", "rules/scouted_knowledge.py; batch 1 from @officiallovegautam 15 Dec 2026: 12 adopted, 8 rejected; daily run adds more"),
]
