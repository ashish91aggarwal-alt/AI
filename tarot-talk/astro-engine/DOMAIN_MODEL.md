# Life-area (domain) model

One chart, read separately for each life problem. Money, health, love and the rest each use their own houses, karakas, divisional chart, arudha and rules, so the same chart gives different drivers and different remedies per area.

**Honesty note.** Blind tests on 50 + 15 real charts showed no predictive power for Jyotish rules (see `claude/jyotish-blind-test-2026-12.md`). All weights below are expert priors taken from classical texts, not fitted to outcomes. Use this model to structure a reading and choose safe remedies, not to predict events.

## Files

| File | What it holds |
|---|---|
| `rules/planets.json` (from `rules/ontology_planets.py`) | 9 planets × 12 axes: identity, classification, correspondences, body, dignity, motion, multiplication (aspects, dig bala, maturity, dasha years, war, karaka-bhava-nashaya), karakatva by area, karma (what it rewards / provokes), bhava and sthira karaka, remedies, sources |
| `rules/domains.json` (from `rules/ontology_domains.py`) | 34 life areas: houses (primary/secondary weights), karakas, gender karaka, chara karaka, varga, arudha, polarity rules, practical steps, area remedies, KP houses, muhurta, keywords, sources |
| `engine/domain_model.py` | Scoring and remedy builder |
| `tests/test_domain_model.py` | Schema and safety-gate tests on 60 random charts × 34 areas |

## The 34 areas
Self, physical health, mental health, speech, income, savings, debt, expenses (inverted), career, business, status, government, love, marriage timing, marital harmony, conception, children's wellbeing, family, mother, father, siblings, friends, property, vehicles, inheritance, school, higher education, luck, spirituality, legal, enemies, accidents, foreign travel, general.

## How a planet's weight in an area is built
For each planet and area:

1. **Relevance (how much it touches the area)**
   - Lord of an area house: 1.0 × house weight
   - Occupant: 0.8; aspect: 0.4 (nodes aspect only the 7th)
   - Natural karaka 0.6; chara karaka 0.5
   - Varga link 0.3; arudha link 0.25; node via dispositor 0.5
   - Drain (in the 12th from an area house, e.g. savings): 0.5
2. **Quality (helps or hurts)**
   - Lordship links use functional nature for the lagna: E = F × S (BPHS 34 direction × shadbala strength; strength scales, never flips)
   - Presence links use 0.6 × natural nature + 0.4 × functional
   - Karaka links use the karaka's own condition (strength, dignity, neecha bhanga, combustion, waning Moon, papa kartari) — BPHS 32-33
   - Polarity rules: malefics in 3/6/10/11 help (upachaya); 6/8/12 lords in 6/8/12 help (vipareeta); 12th helps foreign and moksha; Ketu helps moksha; 6/8 lords hurt health
   - Varga dignity is a ×1.2 / ×0.8 multiplier; D2 skipped
3. **Contribution** c = (lord + other) × q + presence × (0.6 qn + 0.4 q) + karaka × qk − 0.5 × drain × S. Negated for inverted areas (expenses).
4. **Area score** = 0.6 × planet part + 0.4 × house part, clipped to ±1. Running Vimshottari MD/AD/PD (0.45/0.35/0.20) gives the activation now.

## How remedies are chosen
- Rank = need × efficacy × tier (A 1.0, B 0.7, C 0.4) × 1.3 if the planet runs in the dasha.
- Practical steps are always first (×1.2). Remedies only support them.
- Action per planet: weak benefic → strengthen gently; strong benefic → protect; malefic → calm.
- Gem only for a clear benefic that is weak, not a maraka, not a 6/8/12 lord and not in 6/8/12.
- Daan only to calm; never daan of a helping planet's items (Lal Kitab precaution).
- In an inverted area, a helpful planet driving outflow gets conduct items only, never calming.
- Beej mantra 108 a day; higher counts only with a teacher.
- `combined_plan(focus={area: weight})` merges several areas: shared items add up, max 3 mantra/stotra, max 8 remedy items, practical steps for every area kept, calm-vs-strengthen conflicts drop daan/gem for that planet.

## Tests (60 random charts × 34 areas)
- Every gem passes the gate; every daan is for a planet being calmed.
- Scores stay in ±1; every area has a practical step; areas differ (median spread 0.68).

## Known limits
- Weights are priors, not learned. No outcome data exists that supports fitting them.
- Area weights for secondary houses are modelling choices, not classical prescriptions.

## Outside review (Dec 2026)
ChatGPT (full pack, 5.3/10, "major revision") and Gemini (rule check). Each point was checked before acting.

Accepted and fixed:
- Saturn is the Libra yogakaraka: a kendra+kona owner now wins over the BPHS 34 pair listing (Moon+Mercury = raja yoga together).
- Lagna lord is never calmed; neutral planets get conduct only; Rahu/Ketu never get gems.
- Expenses no longer globally inverted (benefic on 12th = good spending, malefic = loss; BPHS 23).
- Upachaya benefit stays on the occupied house only.
- House lords judged half by their own condition, half by functional label (so the 11th lord is not an income problem just for being "trishadaya").
- D1 not double counted as a varga; Venus kept as marriage karaka for women, Jupiter added.
- Moon by continuous illumination (no jump at new moon); dignity bonus halved (shadbala already has uchcha bala).
- Practical step always first; priority bands instead of fake percentages.
- Daily mantra load scaled: 1 if the focus areas are mild, 2 otherwise.
- Coal in running water removed; node-aspect note matches the engine (7th only).
- Regression tests T01 T02 T05 T10 T11 T12 T16 T18.

Not accepted (with reason):
- "No beej mantra for malefics": japa of a troubling planet is standard graha shanti (BPHS 84); kept and labelled as shanti japa. The beej form is later tradition; BPHS gives Vedic mantras.
- Gemini "rule 1 wrong": its own reason says Saturn is the Libra yogakaraka, which is what the fix does.
- Gemini "rule 5 wrong": misread; aspects of a malefic still count as malefic, only the upachaya bonus stays local.
- Strength-scaled drain for savings kept (any strong 12th link drains savings).

## Chart patterns (`engine/classical_links.py`, added Dec 2026, reviewed twice)
- Dhana yoga (BPHS 41): lords of 1, 2, 5, 9, 11 joined by conjunction, exchange or mutual aspect; delivers by their shadbala strength only (combustion and debilitation are already in it). Affects only income, savings, business, debt.
- Parivartana (Phaladeepika 6.32-34): Maha / Khala / Dainya by the houses of the exchanged signs.
- Viparita raja yoga (Uttara Kalamrita 4): strict form only: a 6/8/12 lord in ANOTHER dusthana, joined by no non-dusthana lord. A lagna lord in that position is shown as mixed, no bonus. The old per-planet vipareeta bonus was removed (no double count).
- Raja yogas from the main analysis (kendra-kona, 5th-9th lords, not cancelled) feed career, status, business, luck, general.
- Badhaka (11th movable, 9th fixed, 7th dual lagna): counts only where its lord is the main pressure planet of an area, more when it runs in the dasha.
- Effect on an area: weight x overlap with its primary houses, capped at +-0.3, then x0.5. Raw and capped values are both reported.
- Birth-time stability: lagna and Moon in every checked varga sampled every 30 s over +-5 min; any varga that changes is not used for that chart; if the D1 lagna itself changes, no gem is ever suggested.
- Life-area problem readings for clients: `engine/problem_reading.py` (CLI) and the "Your questions" part of the kundli report skill.

Still open: splitting areas (debt burden vs repayment, younger vs elder siblings), a node strength method separate from shadbala, separate Harsha/Sarala/Vimala own-house readings.


## Remedy catalog and life plan (Dec 2026, rebuilt after review 3)
- `rules/remedy_catalog.py`: 295 entries. Every planet x 20 life dimensions, each cell with at least one safe line that is good whatever the planet's state, plus 4 universal dimensions (safety and boundaries, rest, tracking and review, support around you) and 2-6 real-world steps for each of the 34 areas.
- Each entry has: kind (practical / devotional / tradition / teacher), research keys (credited only when the study tested this very practice for this kind of problem), and its classical or folk basis. Research supports the practice, never its link to a planet.
- Tiers, ranked in this fixed order (never multiplied): A trials or meta-analyses > S professional standard > B related or observational research > C classical text > P practical advice > D folk tradition.
- `engine/life_plan.py`: 0 Must know (crisis line Tele-MANAS 14416 / 112, doctor first, abuse safety, money limits; never ranked away), 1 Do first, 2 Live by (practical only, one per dimension), 3 Practice (max 2 stotras), 4 Optional (colours, metals, planet-day offerings; beej mantra only with a teacher). Then a short "start with these" list (one step per problem, up to 5 habits, up to 2 practices) and a whole-life reference covering all 24 parts of life, built only from items that passed the safety gates.
- Safety: calm items only for planets being calmed; strengthen items only for a weak helpful planet; no gems; no planet-based medical screening; no structural Vastu changes; animal feeding through welfare groups; arghya without looking at the Sun; alcohol dependence only with medical help.

## Reviews of the catalog
- ChatGPT, 5.7/10 (third review): accepted and fixed: separate research from planetary basis; mandatory safety lines; lexicographic ranking; research only for the measured outcome; corrected study wording (offer effect for locked savings, observational debt result, exercise as a complement, mindfulness not mantra meditation, gratitude vs neutral controls); BPHS 84 no longer cited for planet-day offerings or stotras; beej mantras out of automatic practice; planet-based medical checks removed; abuse exception; emergency fund before locked savings; consolidation allowed when cheaper; careers as suggestions; equal area weights; absolute need; whole-life plan from filtered items; canonical ids; added CBT, CBT-I, debt counselling, parenting programmes, digital safety; four new dimensions.
- Gemini: samidh, directions and days confirmed; flagged safety (arghya, covered water pot, street dogs) and folk vs classical mixing: fixed.
- Not done: outcome tracking per client beyond the 30-day review line; Lal Kitab house-conditional remedies (need the book tables).

## Scorecard (`tools/scorecard.py`, 5 Dec 2026)
| Check | Result |
|---|---|
| Report engine vs Swiss Ephemeris, 400 charts | 0 mismatches in lagna, sign, house, nakshatra, pada, navamsa, dasha lord; 1 retrograde flag in 3,600; dasha dates within 1.1 days |
| Planet x life-dimension cells with a safe line | 100% |
| Areas with a research or professional first step | 100% (luck has only practical advice; no study measures luck) |
| Research entries linked to a source | 100% |
| Readings with every part | 100% of 40 random charts |
| Life parts in each client plan | 100% (24/24) |
| Safety lines where required | 100% |
| Classical factor registry built | 72.9% built, 82.0% counting partial as half |
| Prediction accuracy | Not measurable upward: blind tests found chance-level results |

## Completeness review (Dec 2026, round 4)
Full list and status: `reviews/completeness_merged.md`.
- Life areas 34 -> 65, each may name a parent area (ask broadly or narrowly). Care-only areas (accidents, grief,
  addiction) and the safety-only area (abuse at home) get no verdict.
- Parts of a person 24 -> 44, grouped in 8 layers; the life plan is printed layer by layer.
- New corroboration layer (`engine/corroboration.py`): ashtakavarga, vargottama and baladi avastha change only
  how fully results come (x0.85..1.10, never the direction); karakamsha (D9), AL and UL are notes, not scored;
  period lords 6/8 or 2/12 flagged as friction; house-lord-karaka agreement shown as 'how much the chart
  signals agree'. `score_raw` kept beside `score`. Physical and mental health are care-only.
- Re-reviewed by ChatGPT the same day; fixes and the honest LATER list in `reviews/completeness_merged.md`.
- Tests: `tests/test_domain_model.py::test_completeness_review`.

## Efficiency round (Dec 2026, round 5)
Details: `reviews/completeness_merged.md` section 7.
- Safety gate on the client's words first (`engine/safety_gate.py`); crisis = no chart, no remedies.
- One person-level plan (`engine/arbiter.py`): time and money budget, preference, faith, health flags, conflicts,
  once / daily / weekly, review on day 30, stop rules.
- Both sides of every area (constructive vs adverse, light / moderate / strong).
- Evidence ledger; house part limited to SAV and multi-step chains so nothing is counted twice.
- Typed Jaimini rules with rashi drishti (`engine/jaimini_rules.py`), notes only.
- Independent review and verification, same day: wider safety gate with clause-bound negation and third-person
  lines; arbiter filters everywhere; baladi shares; Jaimini fixes; no badhaka double count; argala, KP cross-check
  and double transit as notes. Details: `reviews/completeness_merged.md` sections 8-9.
- Tests: `tests/test_domain_model.py` (9 tests, incl. every safety phrase found by reviewers).

## Planet persona and the fault -> remedy funnel (Dec 2026, round 6)
Owner's findings: the same suggestions appeared under different headings, and different chart faults got the
same remedies. Cause: remedies were keyed by planet only, and each part of the report picked its own copy.
- `rules/planet_persona.py` -> `planet_persona.json`: each planet as a character (cabinet role from BPHS 3,
  metaphor, everyday images, drive, gift, shadow, what it is in charge of, element, sense, day, time, one
  worship line) and, for each KIND of fault (debilitated, combust, afflicted, hard lord of 6/8/12, sits in
  6/8/12, retrograde, weak, overbright), what it means, how it can show, your part, and three remedies on
  three different parts of the day (morning, speech, food, body, money, work, people, home, mind, giving,
  digital, clothing, time). Tests: no two faults share a remedy and no two remedies overlap by half their words.
- `engine/fault_funnel.py`: finds the faults of the planets pressing on the client's questions (lagna lord
  first, then main pressures) and writes one card each: fact in the chart -> who the planet is -> what it is in
  charge of -> what this fault means -> your part -> which questions it touches -> remedies (one per part of
  the day, most serious fault first) -> worship -> Lal Kitab for its house. Each remedy is printed once.
- The report: questions at a glance -> fault cards -> per question (both sides, why, real-world steps not
  already in the plan) -> one plan that schedules the card steps by reference (no repeated wording) ->
  fallback. The rest of the report uses one remedy picker, so transits, the month, the year and Simple
  remedies each get a different step, and planets already carded are not repeated.
- Measured on a sample complete report: repeated sentences 311 -> 93 (remaining are short labels, tone lines
  and the snapshot's summary of later sections), length 902 -> 741 lines.
- Independent review of round 6 and fixes: hard lord only when functionally difficult (no trine lordship, not
  the lagna lord, Sun/Moon free of 8th-lord blame); viparita (a 6/8/12 lord in 6/8/12, not the lagna lord) is
  not a fault; a cancelled fall (neecha bhanga or retrograde) ranks low and is worded as eased; yogakarakas and
  functional benefics are not afflicters; nodes afflict by conjunction only; care-only questions get no chart
  blame; injury/driving lines never go to clients in distress; spouse steps only for married clients and never
  with a separation question; theme check stops near-duplicates (screens, writing, exercise, finishing, sleep,
  Vastu direction...); transits only use remedies for faults the chart has; the plan prints full steps tagged
  with their card, and each card marks which steps are in the plan; writer rules and mortality figures are kept
  out of client text; Rahu's broom line replaced with a public clean-up.
