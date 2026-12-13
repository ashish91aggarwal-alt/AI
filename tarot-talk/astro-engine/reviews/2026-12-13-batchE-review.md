# Batch E review (remedy_universe batch E, remedy_checklist, test_remedy_conflicts) - 13 Dec 2026
Reviewer: independent (senior Vedic astrologer + outside critic). No repo edits.

## A. Must-fix, ranked
1. Nadi/Bhakoot free remedy mixes up cancellations. "Same sign lord, friendly lords" cancels **Bhakoot**, not Nadi. Classical Nadi exceptions: same rashi but different nakshatra; same nakshatra but different rashi; same nakshatra, different pada (Muhurta Chintamani / popular matching texts). Split into two entries or two lines.
2. test does not check prayer_ok against stotra/mantra output. path_report imports NAVAGRAHA_STOTRA and nakshatra_mantra but nothing proves a stotra is never printed for a planet with prayer_ok False (or a calmed own-lord). Add a check.
3. remedies.PLANET_REMEDIES "lalkitab" lines are typed "pacify" (KIND_INFO) but no test compares them with balance.decide; a strengthen planet (e.g. Jupiter) can still get a pacify Lal Kitab line (flowing items, giving away). Add rule-pair check.
4. nakshatra_mantra(i) is 0-based with no guard; a 1-based nakshatra number (common in engine code) gives the next star's deity, and 27 raises IndexError. Add assert len==27 and a named lookup (by nakshatra name).
5. Mula deity Nirriti (correct per Taittiriya Brahmana) is a destruction goddess: safe to keep, but report text should frame gently; and fear regex does not scan NAK_MANTRA/keys. "Vish yoga" in a key is a scary word ("poison") - show label as "Saturn-Moon combination" to clients.
6. Gandmool: tradition is shanti on the 27th day when the Moon returns to the birth star; monthly prayer is a fine free form but say so (tier C adaptation, not B). Also Gandanta of lagna is not covered.
7. Vish yoga line "Shani Stotra on Saturdays": if Saturn is being calmed with prayer_ok False, this contradicts balance. Make dosha remedies pass through balance too.
8. Angarak: "Hanuman Chalisa" fine; add that Rahu side is not prayed-to-strengthen. "(popularly Angarak)" good. OK otherwise.
9. CHECKLIST in_engine flags are self-declared; test counts True flags, does not verify the item exists (e.g. "Surya arghya" marked True but label says namaskar not yet). Tie each item to a symbol name and assert hasattr.
10. JAIMINI_AK / KP_SIG are only text tuples; no function selects AK or KP significator. Checklist True is overclaiming.

## Verified correct
- All 9 Navagraha Stotra verses match standard transliteration (Japa kusuma..., Dadhi shankha..., Dharani garbha..., Priyangu kalika..., Devanam cha rishinam..., Hima kunda mrinalabham..., Nilanjana samabhasam..., Ardha kayam..., Palasha pushpa...). No meaning-changing slips. Optional: add the phala-shruti verse; "pranatosmi" fine.
- All 27 NAK_MANTRA deities right (Ashvins, Yama, Agni, Prajapati, Soma, Rudra, Aditi, Brihaspati, Sarpas, Pitris, Bhaga, Aryaman, Savitr, Tvashtr, Vayu, Indragni, Mitra, Indra, Nirriti, Apah, Vishvedevas, Vishnu, Vasus, Varuna, Aja Ekapada, Ahirbudhnya, Pushan). Datives correct: Adityai, Aryamne, Savitre, Tvashtre, Indragnibhyam, Nirritaye (Nirrityai also valid), Adbhyo, Ajaikapade, Pushne. Abhijit omitted - fine for 27 scheme.
- Costly items in new doshas are marked OUT; free items are traditional and safe.

## B. Conflict types test_remedy_conflicts.py misses
1. Vastu zone object/colour advice for a planet being calmed (only gated in one path_report line, untested).
2. Colour/day wearing, rudraksha, yantra picture for calmed planets (strengthening acts).
3. Stotra / beej japa / nakshatra mantra shown when prayer_ok is False.
4. Lal Kitab line (pacify type) for a strengthen planet; and Lal Kitab "one remedy at a time" vs several LK lines in one report.
5. Dosha free remedies (e.g. Shani Stotra in Vish yoga) vs balance decision for that planet.
6. Vrat for a planet plus safety profile (pregnant/diabetic) - no client-profile test.
7. Same planet given both daan (giving away) and wear/keep item (keep silver, copper) in one report.
8. Two surfaces disagreeing: only path_report scanned; kundli report, plan_dates, remedy_why, problem_reading text not scanned.
9. Fear words only in DOSHA free lists - not in keys, NAK deities, labels, Hindi text.
10. Muhurta-to-start vs weekday rule (e.g. start date not on planet weekday).
11. Static checks: NAVAGRAHA_STOTRA has 9 keys, NAK_MANTRA 27, every PLANET has deity - none asserted.
12. Fixed seed, 40 charts, only 5 areas (no health, children, education, property); edge cases (exalted+combust, retro, sandhi) not forced.

## C. Missing items (outside critic) - source / cost
- Surya namaskar - practice/yoga - free
- Aushadhi snan herbal bath per planet - shanti texts (already listed missing) - cheap
- Hanuman Chalisa / Sundarkand for Mars-Saturn - popular/Tulsidas - free
- Durga Saptashati / Argala for Rahu - Markandeya Purana - free
- Ganesh (Ketu) Sankatnashan stotra - Narada Purana - free
- Vishnu Sahasranama (Mercury/Jupiter) - Mahabharata - free
- Lalita / Sri Sukta (Venus) - Rigveda khila - free
- Shani Stotra by Dasharatha (Padma Purana) explicitly - free
- Mahamrityunjaya for health generally (not only Nadi) - Rigveda 7.59 - free
- Gayatri / Aditya Hridayam already; Rama Raksha stotra - free
- Pipal tree worship / watering on Saturday - popular/Skanda - free
- Shiva abhishek with water/milk on Monday - popular - cheap
- Tarpan / Shraddha in Pitru Paksha, Narayan Bali (costly OUT) - Garuda Purana - free/costly
- Kumbh vivah / Arka vivah for Manglik - popular - costly (mark OUT)
- Rudrabhishek, Navagraha homa, Shani shanti homa - temple - costly (OUT)
- Kaal Sarp puja at Trimbakeshwar - popular - costly (OUT)
- Gemstone substitutes (uparatna) - popular - cheap-costly (OUT like gems)
- Metal ring/kada (iron horseshoe ring Shani, silver for Moon) - Lal Kitab/popular - cheap
- Crystal/colour therapy, Feng-shui items - modern - cheap (likely OUT, tier X)
- Mauna (silence) / brahmacharya on planet day - tradition - free
- Pilgrimage per planet (Navagraha temples Kumbakonam) - temple - costly (optional)
- Charity to specific people (elders for Saturn, girls/kanya for Mercury/Venus, Brahmins for Jupiter) - tradition - cheap
- Ishta devata from 12th from Karakamsha (Jaimini) and 5th/9th lords - Jaimini - free
- Dasha/antardasha lord remedy timing (remedy follows running dasha) - Parashari - free
- Lal Kitab Varshphal yearly remedy and "Rin" (karmic debt) remedies - Lal Kitab - free
- Transit-based (Gochar) remedies: eclipse day japa, Guru/Shani transit - practice - free
- Panchmukhi deepak / til oil lamp - popular - cheap
- Kavach (Navagraha kavach) - Puranic - free
