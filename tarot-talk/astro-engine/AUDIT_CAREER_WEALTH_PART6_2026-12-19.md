# Career and wealth audit, part 6: classical evidence research and coverage (19 Dec 2026)

Scope (owner, 18:15 IST): no redesign. Find classical evidence for unsupported or partly supported work
characteristics, read the unparsed verses, add condition evaluators where justified, look beyond the corpus, keep the
kinds of evidence apart, test whether direct rules may influence conclusions without arbitrary weights, guard partly
read occupations, add missing modern occupations, appoint four independent reviewers. No personal chart was used:
seeded random charts (tools/random_charts.py) and the fictional sample only. **No predictive validity is claimed**;
the held-out Gauquelin test (part 2) found the career ranking no better than chance, and nothing here changes that.

Deliverable: evidence coverage matrix, `data/public/evidence_coverage_p6/` (EVIDENCE_COVERAGE_MATRIX.md, two CSVs,
summary JSON), rebuilt by `python3 tools/evidence_coverage_matrix.py <part5 evidence.json> <out>`.

## 1. What was done (by ask)

| ask | result |
|---|---|
| 1, 8 inventory | 274 items (233 characteristics + 41 subjects) and 212 occupations audited; per-item and per-occupation rows in the matrix |
| 2 overlooked evidence, synonyms, Sanskrit | lexicon extended (about 30 characteristics, Sanskrit/old forms: amatya, senapati, lekhaka, vaidya, sthapati, daivajna, ganaka, niti, duta ...); 45 old occupation words mapped to the nearest catalogue occupation (OCC_LEX, our choice, recorded per entry) |
| 3 unparsed verses | 568 condition shapes inventoried; coded conditions (grammar A, rules/coded) now read most of them; every unread verse carries its reason (table below) |
| 4 evaluators | coded conditions (conjunctions, aspects, lords, dispositors, nakshatras, vargas D2-D150, karakamsa, yogas, cancellations as coded) via engine/coded_eval.py; birth facts (nakshatra, pada, tithi, paksha, yoga, karana, vara by sunrise, gana, yoni, lunar month) via new engine/birth_facts.py; `faithful()` gate refuses any coded condition that reads only part of a verse |
| 5 sources beyond the corpus | read this round from archive.org scans (public domain or freely lent, paraphrased): Phaladeepika ch.5-6 (V. Subrahmanya Sastri 1950), BPHS ch.33 karakamsa (Santhanam), Jaimini Upadesa Sutras 1.2 (Abhyankar). Merged onto main: 27 natal texts already read and coded on the corpus branch (Deva Keralam, Hora Ratnam, Mansagari, Nadi, Jataka Tattva, Sarvartha Chintamani, Laghu Parashari, Jaimini, BPHS 24) |
| 6 separation | class 1 direct verse (shown, never scored) / class 2 signification list (scored) / class 3 modern convention (switchable) / class 4 none; occupation-naming verses kept in their own key; each verse says how its condition was read (exact parser, coded condition, birth facts, table row, livelihood rule) |
| 7 separate layer | `work_profile.occupation_verses()`: per occupation, verses met at every time in the window, counted, never weighted, never ranked, never changing a verdict; shown only against the same occupation on 1,000 random charts (rules/verse_layer_baserate.json) |
| 9 partial guard | every occupation carries `scope` full / partial (half or more of its core read) / thin (under half) / none and `read on k of n defining characteristics`; robust() splits supported occupations into full and partial scope; reports say "not a full fit" |
| 10 modern occupations | 24 added (product manager, data scientist, content creator, business analyst, compliance officer, risk manager, actuary, supply-chain analyst, customer success, investment banker, clinical research coordinator, medical coder, genetic counsellor, sustainability consultant, solar/EV technician, recruiter, midwife, radiographer, video editor/animator, OHS officer, air traffic controller, urban planner, customs officer, claims adjuster). Not added (an existing one covers the duties): ML engineer, cloud architect, blockchain developer, SEO/social media, scrum master, venture capitalist |
| 11 preserved | architecture, catalogue independence, robustness, wealth: all 188 existing occupation verdicts, stability and held shares identical on the fictional chart (reviewer 3, HEAD vs working tree); regression snapshot changed only by the 24 additions |

## 2. Coverage, before and after

| measure | part 5 | part 6 |
|---|---|---|
| best class 1 / 2 / 3 / 4 (of 274) | 54 / 26 / 11 / 183 | 82 / 14 / 10 / 168 |
| class-1 verses listed | 1,760 | 4,410 |
| class-1 verses whose condition can be tested | 525 (30%) | 2,210 (50%) |
| items scored per chart (class 2/3) | 90 | 90 (unchanged by design) |
| occupations: full / partial / thin / none | n/a | 17 / 114 / 68 / 13 (of 212) |
| verses naming an occupation (testable) | n/a | 665 (360), 40 occupations |

Where the class-1 verses come from (listed / testable / refused by the gate): texts on main before 1,589 / 840 / 141;
already read, merged from the corpus branch 2,656 / 1,361 / 483; read this round 165 / 9 / 4. **Most of the rise is
repository coverage, not new reading.** The texts read this round add few testable verses because their conditions
are karakamsa or lagna-relative forms whose coded readings were refused or are not natal.

Items that left "no evidence" (15): clinical_treatment, cultivation_husbandry, env_farm_rural, explaining_information,
know_chemistry, know_engineering_technology, know_history, know_law_government, machine_operation, materials_processing,
record_keeping, subj_chemicals, subj_law_documents, technical_design, valuation_investment. Each now has at least one
verse; none is scored per chart (verses never are). A condition that exists is not validated or predictive.

Still unsupported: 168 of 274 items have no classical or conventional evidence at all (mostly modern work context:
time pressure, computer use, remote work, regulatory exposure, account management, software testing ...). Left Unknown.

Why verses stay unread (class-1 entries with no testable condition):
| count | reason |
|---|---|
| 805 | coded as a method, note, period or transit rule (not a natal condition) |
| 559 | the clause adds its own conditions beyond the verse's (results that change by house, extra planets) |
| 247 | refused by the gate: a planet in the verse is missing from the coded condition |
| 208 | the coded condition is split into parts per clause and cannot be matched to the work word |
| 149 | refused: a qualifier (only, without, three or more, from the Moon, waxing, night, exalted, aspect ...) has no counterpart |
| 137 | refused: the coder noted the condition is incomplete or approximate |
| 37 | refused: the coded condition is empty |
| 32 | refused: the coded condition names a planet the verse does not |
| 18 | refused: a birth-fact condition leaves out the planet or house the verse also names |
| 8 | refused: the source text is marked garbled |

## 3. Reviewers (independent, one after another)

Full objections and resolutions: `data/public/evidence_coverage_p6/REVIEWS.md`. In short:
- **Sanskrit and classical interpretation.** Sample of 100 hits: condition faithful 51/60 and 37/40 before fixes.
  6 MUST (empty conditions, 12-state tables read as bare placements, 'usurp' read as usury, an invented air-nature
  condition, dropped conjuncts, metaphor and caste clauses): all fixed, mainly by the faithfulness gate.
- **Occupational classification.** 5 MUST (two ISCO/ISIC codes, verbs and metaphors read as occupations, one word
  mapped to two occupations, unreadable occupations never ranked): fixed. SHOULD not done: amatya kept on government
  (appointed official, not a legislator); context items in 24 accepted cores left for the owner.
- **Software implementation.** No MUST. 6 SHOULD fixed (polar latitude, lunar month Unknown in the dark half and in
  a leap month, missing qualifiers in the gate, first-match-only regex, relative over-suppression, double counting).
- **Statistical methodology.** 5 MUST fixed: raw counts were misleading (government is named by a met verse on 85% of
  random charts), so counts are shown only against random charts; "none in corpus" vs "none met"; multiple comparisons
  (212 occupations x 2 counts: about 21 above the 95th percentile by chance on any chart); the agreement check is
  described as a consistency check, not validation; the coverage rise is split by origin.

**Ask 7, answered:** direct rules do not influence conclusions. They are counted beside an occupation, against random
charts, never weighted. Before any influence could be justified: a pre-registered held-out test on real outcomes with
the above-random flag as the only predictor, beating a shuffled-chart null after correction across occupations, adding
to the existing verdict, with verse conditions frozen first. No such data exists for us now.

## 4. Tests

- New `tests/test_evidence_p6.py`: 53 checks, all pass. Covers birth facts, Unknown never turned into False,
  coded-vs-parser agreement, the gate, adversarial wording (relatives, 'judge' as a verb, 'do not judge', 'honoured by
  ministers', 'merchant family', 'consults an astrologer', translator notes, Guru Chandala, 'farming does not prosper',
  woman-only verses, 'usurps', caste clauses, 'leader of thieves', 'gem merchant', 'physician of horses', 'guards his
  wealth', 'author of misery', polar day), exclusions (Lal Kitab, prashna, mundane Brihat Samhita), the verse layer
  never moving a verdict (all verses turned negative), its catalogue independence, scope truthfulness, the 24 additions.
- Regression: test_work_ontology_p5 46/46, test_work_profile 38/38, test_career_fit, test_career_part2 40/40,
  test_career_part3 30/30, test_career_wealth (snapshot rewritten after reviewer 3 confirmed the diff was the 24
  additions only), test_rule_conditions 87/87, test_corpus, test_rules, test_validate. test_engine needs astropy, not
  installed here (unrelated to this change).
- Consistency check (tools/coded_agreement.py, 200 charts, seed 61): 615 verses read both ways, 435 of them fire on
  some but not all charts; 77 disagreements on 4 verses found and fixed (own sign; parser reading part of a condition);
  now 0. This checks two code paths reading the same verse; it does not validate the interpretation.

## 5. Open for the owner

- 'Gains X' verses are kept as a source of gain (relation 'gain'), not as work. Keep or drop?
- Context items (danger, exertion, time pressure) make up half or more of the core of 24 accepted occupations.
- 208 verses split per clause could be matched to their part by trait key (a new mapping; not done, Unknown kept).
- Sayanadi avastha, arudha lagna and samvatsara are not computed; verses needing them stay Unknown.
