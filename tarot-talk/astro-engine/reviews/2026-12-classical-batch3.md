# Independent review: book rules batch 3 (navamsa, drekkana, dasha results), 15 Dec 2026

Reviewed commit a1d9f75. Tests passed before the review; none of the findings below were caught by them.

## Findings and what was done
1. navamsa_lagna rules were weighed by the running mahadasha lord, so a birth line changed with the period. Fixed: weighed by the navamsa-lagna lord (classical_match.planets_in).
2. period_vocab had no opposites (wealthy and money_losses could show together). Fixed: symmetric opposes for money, authority, courage, comforts, property, travel, success/obstacles, position/status.
3. "fortunate" showed in about half of all charts (dasha lord's place from the Moon holds in ~7/12 of charts; one branch had no period condition). Fixed: traits removed from brihat_jataka_a_8_10#a/b/c and jataka_parijata_e_18_7#a/b. Re-measured on 600 chart/period samples: no period line above 30% (wealthy 30%, high_position 21%, fortunate 7%).
4. report.js n_period: added the md guard (and depth lock via md), ad guard, secular filter for faith lines, Hindi-safe planet names.
5. Hindi period lines read as certainties; 25 reworded to "अक्सर / मिल सकता है". Test now checks Hindi for banned and certainty words and years.
6. Hidden from clients: slow_start, late_bloomer (timing inside a period); timid, enthusiastic, spiritual_seeker, short_tempered (no timing for the mind). All mind-theme period lines were already hidden.
7. Over-readings fixed: bphs_w5b_60_14 (long_journeys dropped), jataka_parijata_c_7_30 (no result in verse, trait dropped), saravali_b_24_16 (spiritual_study -> learned), bphs_w5b_55_20#a (successful dropped), saravali_b_34_73 (craft trait dropped; verse is about a fall).
8. phal.js: sub-period name printed only when engine and report agree.
9. Not done: phal_gate does not yet check the classical lines itself (test_classical_match covers vocab and sweeps).

Checked and correct per reviewer: drekkana formula and tables, in_navamsa, navamsa_dignity, _sub, from_moon with @dasha, Chart.from_analysis md/ad = running period, nav_ok/uses_nav, no held-back rule or private theme reaching client lines.
