# Book rules into reports: how `rules/classical_placements.json` is made (batch 1, 15 Dec 2026)

Owner, 15 Dec 2026: the 17,000 corpus rules must reach the reports, "the way professionals do". Batch 1 covers
birth-chart placement rules (planet in house / sign, from Moon or Sun, lagna, dignity, conjunction, aspect).

## Pipeline
1. Candidates: corpus rules of kind rule/yoga from hora texts that name a planet and a house or sign (3,654).
   Prashna, muhurta, samhita, vastu, remedy and Lal Kitab texts are not used here.
2. Curation pass 1 (8 readers, every rule judged by hand): condition in a small grammar (in_house, from_moon,
   in_sign, lagna, dignity, with, aspected_by; max 3 atoms) or "out" with a reason; traits only for advisable
   rules. Pass 2 (4 readers): either/or rules (`any`), bundled rules split into `#a`, `#b`, plus from_sun,
   not_in_sign, not_with, alone, aspects_house.
3. One vocabulary: 718 raw trait keys merged into 202 (client true/false, en/hi line, opposes).
4. Independent review (reviews/2026-12-classical-batch1.md): 75/80 sampled conditions exact; fixes applied.
5. Out of scope for now (2,476 rules): house lords, navamsa/drekkana, benefic/malefic groups, strength words,
   dasha, transit, female chart, lifespan. Next batches.

## Batch 2 (15 Dec 2026): house lords and groups
977 rules left out in batch 1 for house lords, benefic/malefic groups, multi-planet yogas and strength words were
re-curated by 6 readers with new atoms (lord_in, lords_together, lord_with, lord_dignity, lord_aspected_by,
lords_exchange, benefic_in, malefic_in, no_*_in, house_aspected_by_*, strong, weak, kendra, trikona, dusthana,
lord_kendra/trikona/dusthana; max 4 atoms). 678 conditions added (2,112 in all). Review:
reviews/2026-12-classical-batch2.md. New trait keys from batch 2 are private until reviewed for clients.

## Reading (engine/classical_match.py)
Dignity weights (Saravali 5.25-26, neutral low per Phaladeepika 9.19), vargottama and retrograde
(Phaladeepika 9.20), combust (Hora Sara 3.36), sign lord for sign rules (Brihat Jataka 17.13), nodes through
their lord (Uttara Kalamrita 6.20-21). A client line needs two books with weight above zero, no stronger opposite,
a score above the 80th percentile of 400 random charts (`rules/classical_base_rate.json`), and a client theme.
Max 2 per theme, 12 in all. Unsure birth time: lagna and house rules are skipped.
Rebuild the base rate after any data change: `python3 engine/classical_match.py --build-base`.
Test: `python3 tests/test_classical_match.py`.

## Known limits
- The books praise most placements: in a 60-chart sweep 87% of shown lines are positive.
- The report prints the English line only; Hindi lines exist in the vocabulary but are not yet reviewed
  (some state as fact what the English says as a tendency).
- Health, looks, marriage, children and family traits are matched but never printed.

## Batch 3 (15 Dec 2026): navamsa, drekkana and dasha results
- 595 rules added (472 period rules from the BPHS dasha chapters and others), 2,700 in all.
- New atoms: in_navamsa, navamsa_dignity, navamsa_lagna (weighed by its lord), in_drekkana, dasha/bhukti, @dasha/@bhukti stand-ins.
- nav_ok: when D9 shifts within the birth-time margin, D9/D3 rules are skipped (report_pack passes it).
- Period lines: read_period, own vocabulary (period_vocab), one book enough, cap 4, opposites dropped, no dates, no timing for health, marriage, children, family or the mind; slow_start/late_bloomer hidden.
- Shown in kundli report "Where you are now" and in the Kundli Phal periods chapter (en/hi); book lines also in the Phal nature chapter. Secular clients do not get faith lines.
- Review: reviews/2026-12-classical-batch3.md.

## Batch 4 (15 Dec 2026): eight more books
- 1,308 rules added from Sarvartha Chintamani, Jataka Tattva, Mansagari, Hora Ratnam, Laghu Parashari, Kalaprakashika, Nadi and Jaimini Sutras. 144 of them are period rules. There are 4,008 rules in all.
- All were read and encoded by hand. 5,205 candidates were left out: lifespan, female chart, prashna, transit, other vargas, nakshatra, karaka, degrees, or more than 4 atoms.
- New atom: `from_planet [X, Y, n]`, meaning X is in the nth sign from Y. It is used mainly by the Nadi rules. Both planets are weighed.
- Reading conventions:
  - A "benefic" or "cruel" lord of a house becomes a list of lagnas.
  - "Sign X on house n" becomes a single lagna.
  - "Linked" means with or aspected by.
  - Laghu Parashari combinations mean together or in mutual aspect.
- New natal keys, all client:false: property_loss, technical_work, career_changes, ambitious.
- Book names were added to BOOK_FAMILY.
- Review: reviews/2026-12-classical-batch4.md. It has the sample check (53/60 exact, 4 fixed, 3 partial by design) and the over-firing numbers.


## Batch 5 (16 Dec 2026 IST): Hora Ratnam b, Nadi b/c, leftovers
- 1,931 entries (1,921 rules) from Hora Ratnam b, Nadi b and c, and the advisable leftovers of Jataka Tattva, Mansagari ch 3-4 and Sarvartha Chintamani. 12 are period entries. There are 5,939 rules in all.
- Hora Ratnam b chapter 3-4 lines were drafted by a pattern reader on the `for` field and checked; traits by hand. All other books were read and encoded by hand.
- New atoms:
  - `meets_first [X, Y]`: the first occupied sign forward from X (X's own sign not counted) holds Y (Nadi "X meets Y").
  - `empty_from [X, n]`: no planet in the nth sign from X.
  - `lord_strong h`, `lord_weak h`: the lord of house h is strong or weak. Both need the lagna.
- Nadi conventions: "next to / after" = 2nd from, "behind" = 12th, "in that order" = a chain of meets_first. Relatives' results carry only private family, marriage or children keys.
- No new trait keys. No key over 25% of charts (birth) or 40% (period) on 200 charts, so nothing was tightened.
- Review: reviews/2026-12-classical-batch5.md. Sample check: 54/60 at first, 5 fixed, 60/60 after; one more lagna-list fix (jataka_tattva_G_130).
