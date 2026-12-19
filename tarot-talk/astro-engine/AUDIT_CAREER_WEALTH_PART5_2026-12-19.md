# Career and wealth engine, part 5: the work characteristics ontology (19 Dec 2026)

Asked by the owner at 16:07 IST: no new redesign; make the list of work characteristics complete and conceptually
correct, keep it free of astrology, then find the astrological evidence for each item and class it 1-4. This follows
parts 1-4. All figures come from seeded random charts (seed 77, 150 charts; baseline table seed 1, 1,500 charts) or
from the fictional test chart. No real person's chart or history was used to design anything.

Short answer:
- **The part 4 "traits" were a mixture.** Of 18, only 3 were real work characteristics (leadership, organising,
  care). The others mixed industries (state service, mines), goods (luxury, metals), activities (trade, science),
  environments (foreign) and arrangements (manual work). Section 1.
- **New ontology, written without astrology:** 233 characteristics on 18 axes (the 17 asked for plus knowledge areas),
  41 subjects (goods, materials and people served), 22 ISIC Rev. 5 industries and 188 occupations, each with ISCO-08
  and ISIC codes, a graded description (core / also / knowledge) and its ways of working. No cap on any list.
- **Evidence, kept in a separate file, classed 1-4:** 54 items have a direct verse with a condition we can check
  (class 1), 26 rest on classical signification lists (class 2), 11 on modern convention only (class 3), and
  **183 of 274 have no planet at all (class 4).** Nothing was invented to fill them.
- **The honest consequence:** the engine can now *describe* far more work than it can *read from a chart*. Only 80 of
  254 readable items have any planet (67 without the modern layer). On a typical chart, 10 occupations cannot be read
  at all and are said to be "not assessable", never guessed.
- **Distinct functions in one industry are read separately.** In healthcare, the 21 pairs (physician, surgeon, nurse,
  pharmacist, lab technologist, hospital administrator, paramedic) get different verdicts on 15-79% of charts.
- Three independent reviewers (occupational classification, classical astrology, software architecture) found real
  faults; all MUST-FIX items were fixed and re-tested (section 9).

## 0. Verdicts

| Area | Verdict | Basis |
|---|---|---|
| **Conceptual correctness of the ontology** | **Good** | Every item has one axis and one kind (ability, skill, activity, context, style, knowledge, credential, arrangement, exposure). Mixed items were split. No item names a planet, sign or verse (tested). Reviewer 1 rated concept hygiene "acceptable with fixes", now fixed. |
| **Completeness of the ontology** | **Good for description, poor for astrology** | Checked against O*NET 31.1, ESCO, ISCO-08 / NCO-2015, ISIC Rev. 5, ICSE-18 and UN CPC 2.1 (section 2). Known gaps are listed in section 10. But two thirds of the items have no astrological evidence. |
| **Classical fidelity** | **Fair, now disclosed item by item** | Class-2 words were all found in their cited verses (reviewer 2). Class-1 harvest was 62/80 correct before fixes; trait words, dropped conditions and a negation were then removed. Verses are shown, never scored. Brihat Samhita 16 (mundane) is shown but no longer used for a natal reading. |
| **Separability within industries** | **Good** | 88% of same-industry occupation pairs differ on some chart; mean difference rate 43%. 149 of 1,282 pairs still read the same planets (section 6). |
| **Preservation of part 4** | **Good** | Catalogue independence, the birth-time window, the 18 readings, switchable layers, the "never" lines and the wealth readings are unchanged (wealth and structure in the snapshot are identical). |
| **Demonstrated predictive validity** | **None** | Unchanged from parts 3-4. A finer ontology does not make the planets predictive. |

## 1. Audit of the part 4 traits

The question was whether each trait was a work characteristic, an industry, an occupation, an environment, an
activity, or a mixture. The answer, item by item, is kept in `rules/work_ontology.json` -> `audit_part4`:

| Part 4 trait | What it actually was | Now split into |
|---|---|---|
| state_service | mixture: an employer sector (government) plus an authority role | public_authority, env_public_office, industry P |
| trade | mixture: an activity (buy, sell, broker) used as an industry | selling, buying_sourcing, brokering, pricing_dealmaking, industry G |
| agriculture | industry and subject (crops, cattle, water products) | subj_crops_farming, subj_dairy_livestock, subj_water_marine, env_farm_rural, industry A |
| learning | mixture: an ability (learning), an activity (teaching), and a domain (religion) | learning_agility, teaching_instructing, textual_interpretation, conducting_ceremonies, subj_sacred_texts, subj_education_knowledge, subj_religious_rites |
| arts | mixture: visual art, performance, poetry and craft in one | visual_art, performance, literary_composition, craft_handwork |
| metals_weapons | mixture: materials (metal, fire), a subject (weapons) and a risk (daring) | subj_metals_iron, subj_weapons_arms, subj_fire_fuel_energy, physical_danger, command_forces |
| medicine | industry and subject; said nothing about the function (doctor vs nurse vs sales) | subj_medicines, subj_human_body_health, industry R |
| luxury | subject (gems, perfumes, clothes, silver) | subj_gems_jewellery, subj_perfume_cosmetics, subj_textiles_clothing, subj_precious_metals, aesthetic_styling |
| manual_work | mixture: a demand (strength) and an arrangement (working under orders) | physical_exertion, endurance_persistence, directed_service, craft_handwork |
| writing_speech | mixture: two abilities (writing, speaking) and an activity (accounts) | written_expression, oral_expression, bookkeeping_accounting, record_keeping, conducting_ceremonies |
| mines | industry and subject | subj_minerals_mining, industry B |
| foreign | environment | env_cross_border, languages_translation |
| science | mixture: an activity (research) and abilities (calculation) | research_investigation, quantitative_reasoning, data_analysis, logical_reasoning |
| technology | mixture: an industry (IT) and an activity (building systems) | software_development, computer_use, technical_design, subj_software_digital, industry K |
| leadership | characteristic (a real one) | people_supervision, organisational_direction, representation, mentoring |
| organising | characteristic (a real one, but broad) | scheduling_coordination, process_compliance, logistics_inventory, record_keeping |
| care | characteristic (activity) | caring_assisting, counselling_support, service_orientation |
| land_property | subject and industry | subj_land_property, subj_buildings_materials, industry M |

The part 4 keys of *occupations* are kept for older readers, but each now means one specific occupation (for example
`medicine` = physician, ISCO 2211; `teaching` = secondary school teacher, 2330), and the field it used to stand for is
split into separate functions (surgeon, nurse, pharmacist, lab technologist, hospital administrator, medical
representative, paramedic, ...).

## 2. Frameworks checked

| Framework | What we took | What we did not take |
|---|---|---|
| O*NET content model, database 31.1 (US DoL, Dec 2026; content model modernised in 30.3) | Abilities, skills, generalised work activities, work context, work styles (7 higher / 21 lower order), and the 33 knowledge areas (our `knowledge` axis) | Numeric importance/level ratings (US data, not transferable); the new 81-element work-context taxonomy is not yet released |
| ESCO (EU) transversal skills | Wording of interpersonal, communication and self-management items | The 13,000+ occupation-specific skills (too fine for a chart) |
| ISCO-08 (ILO) and NCO-2015 (India, aligned to ISCO-08) | 4-digit unit group on every occupation, alternatives where a label spans more than one | NCO's 8-digit Indian codes (possible later) |
| ISIC Rev. 5 (UN, 2023; 22 sections A-V) | Industry section on every occupation; Rev. 5 moves travel, security and events to O and veterinary, advertising and PR to N, which we follow | Division-level codes |
| ICSE-18 (ILO, 2018) | Status in employment: 14 arrangements (employee, own-account, employer, contributing family worker, apprentice, casual, piece rate, franchise, cooperative, ...) and 6 financial exposures | - |
| UN CPC 2.1 | Goods classes that had no subject (electricity, glass and ceramics, paper and print, plastics, leather, waste, financial instruments) | Product-level codes |

Each characteristic carries its own references (`refs`), for example `["O*NET Work Styles: Integrity"]`.

## 3. The ontology (`rules/work_ontology.json`, built by `tools/build_work_ontology.py`)

| Axis | Draft (before review 1) | Final | Final class 1 / 2 / 3 / 4 |
|---|---|---|---|
| cognitive | 8 | 17 | 3 / 1 / 0 / 13 |
| analytical | 6 | 10 | 2 / 1 / 2 / 5 |
| technical | 10 | 19 | 3 / 1 / 2 / 13 |
| financial | 6 | 11 | 1 / 0 / 0 / 10 |
| operational | 5 | 10 | 1 / 0 / 2 / 7 |
| communication | 8 | 11 | 5 / 1 / 0 / 5 |
| interpersonal | 8 | 11 | 2 / 0 / 2 / 7 |
| decision | 6 | 10 | 2 / 1 / 0 / 7 |
| leadership | 6 | 8 | 4 / 0 / 1 / 3 |
| creativity | 5 | 5 | 4 / 0 / 0 / 1 |
| commercial | 6 | 9 | 2 / 1 / 0 / 6 |
| risk | 6 | 12 | 1 / 1 / 0 / 10 |
| environment | 17 | 26 | 0 / 7 / 0 / 19 |
| demands | 8 | 13 | 1 / 1 / 0 / 11 |
| independence | 5 | 7 | 1 / 0 / 0 / 6 |
| arrangement | 6 | 14 | 0 / 0 / 0 / 14 |
| exposure | 6 | 6 | 0 / 0 / 0 / 6 |
| knowledge | 0 | 34 | 0 / 6 / 0 / 28 |
| subject | 31 | 41 | 22 / 5 / 2 / 12 |

- *subject* is the thing worked with or the people served (goods, materials, children, households); kept apart from
  characteristics so "deals in gold" and "works with precision" are never one item.
- **Occupations (188)**: each has `core` (importance 5: defining, read per chart), `also` (importance 3: important,
  description only), `knowledge` (O*NET areas, description only), `subjects`, `environments`, `isco08` (+ `isco08_alt`),
  `isic5`, `broader` (parent occupation, roll-up only), `ways` (work_model) and `arrangements` (ICSE-18, via
  `way_map`). Only core + subjects + environments are scored, with equal weight, exactly as in part 4. The grading
  added description, not scoring complexity.
- `arrangement` and `exposure` are read by the way-of-working layer (work_model), not by planets; they are class 4 by
  design, not by omission.
- Adding an occupation or characteristic is an edit to the builder plus a rebuild; unknown ids fail the build, and a
  stale evidence file now fails at load (review 3).

## 4. Astrological evidence (`rules/work_evidence.json`, built by `tools/build_work_evidence.py`)

| Class | Meaning | How it is used |
|---|---|---|
| 1. Direct classical rule with applicable conditions | A verse in our corpus names the item and its condition can be checked exactly (`engine/work_verses.py`: house, sign, navamsa, aspect, conjunction, dignity; livelihood planet) | **Shown on the chart, never scored.** Each fired verse says whether it holds across the birth-time window and whether it agrees with the planets' reading. Verses whose condition we cannot read exactly (1,121) or whose clause adds conditions (114) are listed and never applied. |
| 2. Classical interpretation | The planet's signification lists (Phaladeepika 2.1-7, 2.16; Brihat Jataka 2.1; Jataka Parijata 2.2, 2.36; Uttara Kalamrita 5.22-32; Hora Sara 2.20-23, the last labelled as verses on the planet's nature) | Gives the planets that read the item. Labelled "our generalisation": the list has no condition, reading it as work is ours. |
| 3. Modern interpretation | Convention with no verse (Mercury/Rahu for software, Sun for supervision, ...) | Switchable layer, on by default, flagged on every conclusion that rests on it. |
| 4. Unsupported or unknown | No planet in any source we hold | The item is "not assessable"; an occupation whose core has none is "not assessable". |

Counts (final): class 1: 54, class 2: 26, class 3: 11, class 4: 183 (of 274 items). Class 1 entries: 1,760 listed,
525 applied. Brihat Samhita 16 is a **mundane** list (people and things whose fortune follows a planet, BS 16.40-42):
its 91 entries are shown but are no longer a natal significator, which removed the only planet from 10 items
(e.g. `subj_medicines`, `subj_chemicals`, `vehicle_operation`).

Conditions are applied as written. Examples of what is *not* generalised: Hora Sara 23.11 (poetry only in the 3rd,
6th, 8th or 11th, "elsewhere" something else) and Bhrigu Sutras 3.28 ("with the 11th lord: ruler") are not applied,
because their extra condition is not coded. Brihat Jataka 10 livelihood words are tied to the livelihood planet only,
and words found only in Jataka Parijata 15 now cite Jataka Parijata.

## 5. Before and after coverage

| Measure | Part 4 | Part 5 draft (before reviews) | Part 5 final |
|---|---|---|---|
| Axes | none (one flat list) | 17 | 18 |
| Characteristics / subjects | 18 mixed traits | 122 / 31 | 233 / 41 |
| Occupations | 40 | 154 | 188 |
| Items with a planet (default layers) | 18 of 18 (11 by verse words, conditions not applied; 7 modern only) | 80 of 141 | 80 of 254 |
| Items with a planet, classical only | 11 | 67 | 67 |
| Class 1 / 2 / 3 / 4 | not classed | 52 / 23 / 11 / 67 | 54 / 26 / 11 / 183 |
| Class-1 verses applied | 0 (conditions ignored) | 746 | 525 (trait words and dropped conditions removed) |
| Mean share of an occupation's core that has a planet | - | 0.56 | 0.50 |
| Occupations with no readable core | 0 | 5 | 10 (architect, aircraft pilot, cashier, debt collector, fund manager, librarian, power plant operator, securities broker, surveyor, trade broker) |
| Charts with at least one occupation stated at ±15 min | 56% | 65% | 71% (median 6 occupations) |
| ... resting on no convention layer | ~50% | 59% | 64% |
| Occupation verdicts not assessable (default / modern off) | 0 / 0 | 3% / 16% | 5% / 23% |
| Verses fired per chart (time-stable or not) | - | 31 | 24 |

Reading the table: the description grew a lot; what the chart can read did not, because the corpus names no planet
for most modern work characteristics. Coverage per item fell (from 57% to 31%) because the denominator is now honest.
More charts get a stated occupation because there are more, narrower occupations; that is not more knowledge.

## 6. Distinct functions within one industry

- 1,282 same-industry pairs: 88% get different verdicts on at least one of 150 charts; mean difference rate 43%.
- Healthcare: physician vs nurse 21%, physician vs surgeon 15%, pharmacist vs paramedic 71%, lab technologist vs
  paramedic 79% of charts. A test requires different verdicts on most charts for these functions.
- Still not separable: 149 pairs whose readable core runs through the same planets (for example carpenter / mason,
  chemist / chemical engineer). They are named as tied, never ordered by catalogue position.

## 7. What was preserved

- Catalogue independence (an occupation's reading never depends on which others exist): unchanged, tested on
  alternative catalogues (work_profile tests).
- Robustness: every stated conclusion must hold at every birth time in the window and under all 18 readings.
  Review 3 found that an occupation unreadable in every cell was reported "stable"; it is now flagged
  `not_assessable` and the report says "cannot be read from this chart".
- Switchable layers (in10, modern significators, D10, KP, Amatyakaraka): unchanged.
- "Never" lines: lending and speculation. Lending lost its flag in the first draft; restored and tested.
- Wealth readings and work structure: identical before and after (snapshot).

## 8. Tests

| Suite | Result |
|---|---|
| test_work_ontology_p5 (new) | 46 of 46 |
| test_work_profile | 38 of 38 |
| test_career_part2 | 40 of 40 |
| test_career_part3 | 30 of 30 |
| test_rule_conditions | 87 of 87 |
| test_career_fit | PASS |
| test_career_wealth | PASS (snapshot rewritten after review, see below) |

Changed tests, with reasons:
- test_work_profile: the hand-typed significator table drops Moon for command and Mercury for performance (both came
  only from Brihat Samhita 16, now mundane-only); an unreadable line is not counted as "unstable".
- test_career_part2: "lines the chart cannot separate" now means the same characteristics, not the same planet shares
  (in part 5 the shares are used only for dasha timing; two lines can share planets but read different traits).
- test_career_wealth snapshot: 24 of the 40 part 4 occupations kept their verdict on the fictional chart, 16 changed,
  148 are new. Every change follows from the occupation now being read through its specific characteristics instead
  of a broad trait, or from Brihat Samhita 16 no longer giving natal planets (e.g. physician good -> avoid because
  `subj_medicines` lost its only planet and diagnosis reads poorly on that chart; pilot -> not assessable because no
  verse names a planet for operating vehicles). Wealth and structure are unchanged.

## 9. Independent reviews (one at a time, each by a separate reviewer who did not build the work)

**Review 1, occupational classification.** Verdicts on the draft: trait audit good; concept hygiene acceptable with
fixes; completeness poor; occupations acceptable with fixes; astrology leakage acceptable with fixes; schema poor.
Fixed: knowledge axis (33 O*NET areas + licensed practice), ~65 characteristics (O*NET abilities, activities, work
context), 8 more ICSE-18 arrangements, mixed environments split (institution -> public office, courtroom, school,
place of worship; stage -> studio, sports ground), subjects split (sacred texts vs education), CPC goods added, 34
occupations added (primary and special-needs teachers, nursing associates, dental assistants, pharmacy technicians,
economists, network/QA/data/DevOps engineers, assemblers, farm labourers, street vendors, secretaries, data entry,
...), ISCO fixes (machine operator 8189, import-export 1420, pilot vs ship officer split, ...), ISIC Rev. 5 moves,
graded description, broader links, way -> ICSE map. Not taken: numeric O*NET levels (US-specific).

**Review 2, classical astrology.** Verdicts: class-1 precision fair (62/80); condition fidelity good with holes;
class-2 fidelity good; livelihood mapping good with a wrong citation field; disclosure fair; overall acceptable but
not clean. Fixed: temperament words (brave, courageous, valour, intelligent, soft-spoken) no longer count as work
evidence; extra conditions before a colon and house-keyed verses block application; "no warrior stands before him"
no longer read as the native's work; livelihood words cite their own book and the rule text now says "strongest of
lagna, Moon and Sun" with the strength choice disclosed as convention; class-3 note corrected where a classical list
also names the planet; Brihat Samhita 16 kept as mundane only; Hora Sara nature verses labelled as such; "gains
through rulers" and "gain from scholars" no longer mapped to the native's authority or learning. Open: per-aspect
table rows (several aspecting planets fire several rows) are disclosed, not resolved.

**Review 3, software architecture.** Verdicts: separation good; extensibility adequate; catalogue independence good;
correctness adequate (two defects); schema adequate; tests adequate; overall sound. Fixed: unreadable lines no longer
"stable"; evidence keys must equal ontology keys at load; every hand-named id (profession_combos, POLICY_TRAITS)
tested against the ontology; scoring note moved out of the ontology; low-coverage supported occupations listed in
robust(). A smoke run of the profession report also showed every unreadable line "tied" with every other; unreadable lines are now tied only with lines that have the same characteristics. Open: version strings are hand-bumped (a content hash would be safer); no JSON schema file; the speculation
policy sits in two places (occupation flag and POLICY_TRAITS).

Disagreements: none of substance. Reviewer 1 wanted graded importance; we graded the description but did not weight
scoring by it (owner rule: no added scoring complexity without a demonstrated problem).

## 10. Unresolved gaps

1. **183 items have no planet.** Most financial, operational, cognitive, risk and environment items, all knowledge
   areas but six, and all arrangements. They stay "not assessable" until a source names a planet with a condition.
2. Class 1 is shown, not scored: 1,121 verses have conditions in shapes we do not parse (yogas, gandanta, nakshatra,
   multi-planet tables, timing).
3. Ten occupations cannot be read on any chart (listed in section 5).
4. 149 same-industry pairs are indistinguishable by planets.
5. Kalpadruma, BPHS ch. 36 and D10 verses are still not coded; NCO 8-digit codes and O*NET levels not used.
6. Owner decisions still open from part 3 (Amatyakaraka/KP/D10 lifts; recommend by work planet first; owner-era
   lines).

## 11. Limitations

- The ontology is ours, built from public frameworks; another analyst could cut some items differently.
- "Class 2" reads a list of what a planet signifies as evidence for a work characteristic. That step is ours and is
  labelled on every item.
- None of this shows that charts predict work. It makes clear what the engine is and is not reading.

Files: `tools/build_work_ontology.py`, `tools/build_work_evidence.py`, `engine/work_verses.py`,
`engine/work_ontology.py`, `engine/work_profile.py`, `engine/profession_combos.py`, `tests/test_work_ontology_p5.py`,
metrics `data/public/work_ontology_p5_metrics.json` (`tools/work_ontology_metrics.py 150`).
