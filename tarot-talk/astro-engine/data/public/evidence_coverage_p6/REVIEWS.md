# Part 6 reviewer objections and resolutions

## Reviewer 1: Sanskrit and classical interpretation (sonnet, independent)
Sample: 60 characteristic hits + 40 occupation-naming hits (seed 2026).
Precision before fixes: (a) real work word 55/60 and 39/40; (b) fair target 56/60 and 38/40; (c) condition faithful 51/60 and 37/40; (d) polarity 60/60 and 40/40.
MUST:
- M1 empty coded condition `{"all": []}` holds on every chart (Hora Ratnam 3.286 and 176 such entries) -> FIXED: faithful() refuses empty conditions and entries that need an uncomputed input.
- M2 12-state tables coded with a bare placement (Hora Ratnam 7f.26) -> FIXED: refused when the coder's note says the row is not picked (NOTE_GAP).
- M3 "usur" matched "usurps" -> FIXED: \busury\b|\busurer.
- M4 Hora Ratnam 5.533 air nature coded as strong Saturn -> FIXED: refused (coder note "predominant"; also a planet the verse does not name).
- M5 dropped conjuncts (Phaladeepika 7.8, Jataka Tattva N.149, M.56, G.30, Saravali 20.26, BNN 435) -> FIXED: refused when a planet or qualifier (only/lone/without/three or more/from Moon/lord of/avastha/birth year) in the verse condition has no counterpart in the coded condition. All six now listed, not applied.
- M6 BNN 143 "master and commander" metaphor; Jataka Tattva R.41 and Mansagari 3.346 caste clauses -> FIXED: metaphor phrase and any clause speaking of caste are skipped.
SHOULD:
- garbled source text (Mansagari 3.R4.4) -> FIXED: refused.
- "leader of thieves", "minister-like", "will quote Sastras" -> FIXED: skipped.
- karakamsa navamsa vs rasi, Nadi approximation, D150 minute dependence -> notes added to work_evidence.json.
- "gains X" read as acquisition: kept, but these entries already carry relation "gain" (a source of gain), not "work". Open for owner.
- "likes X" inside a clause -> segments starting with likes/fond of are skipped; mid-segment cases remain (open).
Effect: applicable class-1 verses 2,880 -> 2,285 (595 refused as partial readings); items with a testable verse 85 -> 82.

## Reviewer 2: occupational classification (sonnet, independent)
MUST:
- customer_success_manager ISCO 2433 -> FIXED 2434 (alt 1221).
- recruiter ISIC N -> FIXED O (employment activities are administrative and support).
- OCC_LEX matched verbs/metaphors (guard, author of misery, advocate of, cook) -> FIXED: noun context required, metaphors excluded.
- one verse word mapped to two occupations (gem merchant, physician of horses) -> FIXED: the longest occupation match wins inside a segment.
- 'none'-scope occupations must never rank -> ALREADY HELD: verdict 'not assessable', never in any supported list; reports say "cannot be read from this chart" (test_work_ontology_p5).
SHOULD, done: product_manager 1221 (alt 2421, 1223); content_creator self_direction -> marketing_promotion; actuary data_analysis -> underwriting; genetic_counsellor + estimation_forecasting; clinical_research_coordinator public_contact -> research_investigation, alt 2131 dropped; business_analyst information_ordering -> advising_consulting; supply_chain_analyst alt 1324/3324; solar_ev_technician ISIC F, alt 7412/7421; vaidya -> traditional_medicine; preceptor removed from teaching; daivajna/jyotishi/ganaka -> astrologer; messenger -> courier; shepherd removed from dairy_farmer; scope floor: 'thin' when under half of the core is read (same half as the existing low-coverage list); duplicate CSV column dropped; 8 more occupations added (midwife, radiographer, video editor/animator, OHS officer, air traffic controller, urban planner, customs officer, claims adjuster).
SHOULD, not done (with reason):
- minister/amatya -> politics: kept on government. Amatya is an appointed royal official, nearer a senior civil administrator than an elected legislator (politics = ISCO 1111). Recorded as our nearest-fit choice.
- context items in the core of 24 existing occupations (defence_police, surgeon, forestry_worker ...): changing accepted cores would change their verdicts; owner said no redesign. Open for owner.
- king/ruler -> politics, servant -> domestic_worker: not mapped. King and ruler are status, not trade; 'servant' in the texts is any subordinate work (already read as directed_service).
- astrology texts naming astrologers are self-referential: noted in the audit; the layer is counts only.

## Reviewer 3: software implementation (sonnet, independent)
No MUST. Confirmed: all 188 existing occupation bands identical (verdict, stability, held share) between HEAD and the working tree on the fictional chart; robust supported lists identical; snapshot diff is the 24 new occupations only; verse layer cannot reach read()/robust(); caching and Unknown handling correct; run time 40.7 s -> 44.2 s.
SHOULD, all done:
1. polar latitude crash in birth facts -> check_latitude in _ctx; no sunrise -> vara/day-night Unknown.
2. lunar month amanta only -> month Unknown in the dark half (amanta/purnimanta differ) and in an adhika month; amanta name kept as lunar_month_amanta.
3. faithful() missed waxing/night/retrograde/combust/exalted/strong/weak/aspect qualifiers, and facts-kind verses skipped the gate -> qualifier rows added; a birth-fact condition is refused when the verse also names a planet, house or lagna.
4. only the first regex match per segment was tried -> finditer, first accepted match.
5. RELATIVE over-suppression across segments and 'and judge' -> relative owns the word only if the native is not named again after it; 'and' removed from the judge-verb cues.
6. the same verse counted under two core characteristics -> counted once.
Not done: logging swallowed evaluator errors (coded_eval returns Unknown on a bad entry; counted in a later audit); reusing life_path's families() in run.py (+4 s, kept simple).

## Reviewer 4: statistical methodology (sonnet, independent)
MUST:
- raw verse counts mislead (government named on 85.5% of random charts; median occupation has a core verse met on 66% of charts) -> FIXED: each count is shown against that occupation's own random-chart distribution (rules/verse_layer_baserate.json, 1,000 seeded charts, same window); the report says only "no more verses met than on a typical chart" or "more ... than on 95% of random charts"; never summed, sorted or ranked.
- "no verses in corpus" vs "none met" -> FIXED: in_corpus counts, and the line "no direct verse in our corpus bears on this occupation".
- multiple comparisons -> FIXED: 95th percentile; the pack states how many occupations would sit above it by chance (212 x 2 x 0.05, about 21) and lists flagged ones unranked; note that verses within one occupation are not independent; base rate on 1,000 charts, not 200.
- agreement check is not validation -> FIXED wording everywhere: a consistency check of two code paths; denominator reported (615 verses with both readings, 435 non-trivial); independent check = reviewer 1's sample (100 items).
- class-1 increase split by origin and gate refusals reported -> FIXED in the matrix (on main before / merged from corpus branch / read this round; 628 refused; testable share 0.298 -> 0.501; why adjudication_enforcement fell).
Ask 7 answer endorsed: counted, never weighted, never changing a verdict. Influence would need a pre-registered held-out test on real outcomes with the above-random flag as the only predictor, beating a shuffled-chart null after correction across occupations, adding to the existing verdict, with verse conditions frozen first.
SHOULD:
- 'half' scope cut is a presentation convention -> stated; no verdict depends on it; sensitivity: 3 occupations change label at 40%, 50 at 60% (those read on exactly 2 of 4).
- whether the unread core items are the most defining ones -> all core items have the same importance (5) in the accepted ontology, so this cannot be told apart; noted.
- edge-case charts for the agreement check -> open.
