# Batch F re-review, round 2 (independent, 13 Dec 2026)

Commit under review: a884cfa2 (the fixes). HEAD 66c86d16 only touches board.json.

**Verdict: FAIL, but close.** Most items are fixed, and real readings are now clean almost everywhere. Still open:
- one real engine violation: A5, two Lal Kitab upay for one planet
- one audit false positive that comes from a new tag
- the tests are only partly unified
- duplicate Hanuman Chalisa is unchanged

## Test runs (from astro-engine/)
- `N_CHARTS=10 python3 tests/test_remedy_conflicts_f.py`: PASS on 53 lines. The new "shared audit with excess texts; no empty area" step also PASSes.
- `N_CHARTS=5 N_READINGS=15 python3 tests/test_remedy_conflicts.py`: PASS. Completeness 53/55; the 2 missing items need the 1952 book.
- make_report rebuilt dist/kundli_engine.js. I reverted it with git checkout, and the tree is clean.
- Probes are in /tmp/work/rr2:
  - p7: 40 readings, mixed areas and excess texts
  - p8: 40 readings plus a line-level audit of 1,207 lines
  - dbg.py
  - rep/: 3 make_report runs
- Reused /tmp/work/rr p1, p3, p5 and p6.
- Note: make_report needs area names in --problems. Free text goes in --notes; free text in --problems makes problem_reading fail and the questions are left out.

## The 8 must-fix items
1. **FIXED. Never an empty area.**
   - p3: 0 of 120 empty, including money + "shopping, perfume and sweets" (was 6/30).
   - p7: 0 of 45 empty. p8: 0 of 40 empty.
   - The generic "Steady conduct" fallback appears in only 1 of 40 areas (p8) and 0 of 45 (p7). It is not overused.
2. **PARTLY. Fault cards go through the same decision.**
   - Fixed:
     - gate_cards gates the card's lal_kitab, worship and habit lines.
     - p6: 0 of 46 card Lal Kitab lines now break the balance (was 14/60).
     - p7: 0 card lines still fail gate_line, and no card line is both shown and held in an area.
     - The Venus-excess "Lakshmi aarti" card worship is now held ("feeds…").
   - Not done: `areas[].practice` and `life_plan` are still not in `_lines`. The audited paths are only areas.jyotish, faults.* and start_with.*.
3. **PARTLY. A7 and the tests.**
   - A7 now skips clauses that give things away. p3: 0 of 120 readings have A7 hits (was 18).
   - Excess texts were added only to test_remedy_conflicts_f.py. test_remedy_conflicts.py still reads with text "" (line 78), although the commit message says "both tests".
4. **FIXED, with one new bug.**
   - Word boundaries now work: "until", "still" and "toil" are no longer flagged. Dog, crow and oil now have real TAGS.
   - New bug: the TAG `"lal": Mars` matches "Lal Kitab". `_lines` prefixes card lines with "Lal Kitab: ", so every Mars card Lal Kitab line that has a giving verb gets Mars items.
   - Real case (p7 reading 33): "Mars in house 4: Offer sweetened milk at the roots of a banyan tree". The Mars decision is calm with no daan_ok.
     - gate_cards keeps the line.
     - audit() flags A1.
     - This is a false positive, so the gate and the audit disagree, and the tests can fail at random.
5. **FIXED, with one latent gap.**
   - These are all caught now:
     - comma split
     - the narrowed NEG ("no priest needed" and "without a pandit" no longer hide a giving clause)
     - "Avoid shortcuts, give mustard oil…"
     - "Never lie; donate green moong"
     - "Wear red", "Lal rang pehnein"
     - "Float a coconut"
     - "…रखें"
   - Latent gap from the comma split: in a list, the giving verb stays in the first clause.
     - "Give food, black sesame or mustard oil on Saturdays" and "Give a blanket, coconut or black urad" both pass audit() and gate_line for a calm planet with no daan_ok.
     - Engine lines like these do not reach audit() today: p8 found 0 real misses in 1,207 lines, and reconcile checks the whole line. They would slip through if one did.
   - Also still missed: "Bury sweets/honey".
   - New false positive: "रखें" matches any Hindi "keep", e.g. "ध्यान रखें" and "माँ को खुश रखें" (lal_kitab_hi.py). These are not audited today.
6. **PARTLY. One definition of a violation.**
   - The new tail of test_f calls RA.audit.
   - The first part still uses its own GIVE, BUILD_OBJ and FAST regexes (lines 15-17), so there are still two definitions.
7. **FIXED. Marital harmony prayer.**
   - marital_harmony gives "Uma-Maheshwara (Gauri-Shankar) prayer together on Mondays" (p7, 6/6). It reaches the client copy (r_C.txt) and Sakshi's guide.
   - marriage_timing keeps Katyayani (12/12).
   - Cosmetic: the client copy labels it "For marriage:".
8. **FIXED. Traditions and the related fixes.**
   - Section 7b appears in all 3 Sakshi guides (rep/): Jaimini, eclipses by type, extra practices.
   - KP rows carry prayer_ok and "a KP reader's custom, not a classical rule".
   - Eclipses are listed per type. 2027 only has solar eclipses, because its lunar eclipses are penumbral and are correctly left out. Lunar eclipses appear from 2028.
   - The ishta is now chosen by navamsa dignity.
   - Inauspicious-birth and Gandmool feeding is relabelled "general seva".
   - Small gaps:
     - The Jaimini ishta deity is not checked against prayer_ok, although the traditions_block docstring says every item is filtered.
     - Sun daan_ok was False in 12/12 charts, so the eclipse giving line in practice never shows.

## New problems A-E from round 1
- **A. FIXED.** Card Lal Kitab lines are gated, and the held lines go to held_lal_kitab. There is no shown-and-held clash (p7 cross = 0).
- **B. FIXED.** Giving clauses no longer trigger A7.
- **C. FIXED.** See item 7.
- **D. NOT FIXED.** legal_disputes + "angry": 11 of 120 readings still show "Hanuman Chalisa on Tuesdays and Saturdays" next to "Calm/Support Mars: Hanuman (Hanuman Chalisa)…". Reconcile dedupes exact text only.
- **E. FIXED.** The legal 8th-house label is now "unexpected turns".
- F (outside batch F, still open):
  - excess_in still misses "I over-shop" and "I shop too much".
  - "I love shopping, perfume and sweets" catches only "shopping", because the comma clauses have no first person.

## New problems found this round
- **N1. A5 broken in a real reading** (p7 reading 38, property_home): two different Lal Kitab upay for Venus.
  - The area remedy is "Show your spouse love, respect and honour".
  - The card shows "Venus in house 12: Serve cows; give in charity". Venus is calm with no daan_ok, and "give in charity" for a calm, no-daan planet is not caught because "cows" is not tagged Venus.
- **N2.** The "lal" tag false positive (item 4).
- **N3.** The comma-list gap and the "रखें" over-match (item 5).
- No good lines were wrongly held. All held reasons in p7 match the decision.
  - Mars excess with daan_ok False holds "give sweets or red lentils" (4 cases). This follows the own-lord rule, so it is consistent, but the owner may want to confirm it.
  - Card worship is held often (61 times in 40 readings), always with prayer_ok False or a feeds reason.

## Remaining must-fix (max 6)
1. Drop or limit the `"lal"` tag so it does not match "Lal Kitab" (e.g. only "lal rang" or "lal kapda"), so audit and gate_cards agree.
2. Enforce A5 in the engine: one Lal Kitab upay per planet across area remedies and fault cards. Tag "cow" for Venus and treat "give in charity" as a giving clause.
3. Carry the giving verb across the comma list ("Give X, Y or Z") in audit and gate_line. Narrow "रखें" to object words (silver, coin, etc.).
4. Add excess-text readings to test_remedy_conflicts.py. Make test_f's first part use remedy_audit's patterns instead of its own regexes.
5. Dedupe Hanuman Chalisa within an area by practice name, not exact text (legal stotra vs "Calm/Support Mars: Hanuman").
6. Add `areas[].practice` and `life_plan` to `_lines`. Gate the Jaimini ishta by prayer_ok or say "mention only", as KP does.
