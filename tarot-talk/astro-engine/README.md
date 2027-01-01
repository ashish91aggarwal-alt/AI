# Astro engine (Tarot Talk) - read this first

Tested Vedic/KP/Lal Kitab calculation engine. **Do not use it for dated predictions**: every timing method
was tested on ~10,000 public life events (Open Gauquelin birth times + Wikidata events), checked against
random birth times and re-checked on fresh people; none beat chance (details: `data/public/README.md`).
Use it for what it does well, framed as tradition, never as a forecast:

- `python3 engine/rashi_week.py <monday> [--json]` - 12-rashi weekly content (work, friends, family, kids,
  decisions, love, travel, one safe remedy, cover good days), Hinglish voice + English screen lines.
  Can feed `readings.json` for the weekly horoscope carousel (`claude/weekly-horoscope` in the Project).
- `python3 engine/reels.py <monday>` - weekly reel script: sky events, vrat days, one practice a day, CTA.
- `python3 -c "from remedy_answer import answer; print(answer('karz bahut hai'))"` (run inside engine/) -
  problem -> practical step first -> safe traditional remedies; drops animal harm, alcohol, gems, costly homa.
- Also: panchang, muhurta, vrat days, ingresses and stations (`engine/daily.py`, `muhurta.py`, `transits.py`).

Setup: `pip install --break-system-packages pyswisseph` (plus `scikit-learn geonamescache` only for research).
The accuracy test `tests/test_engine.py` (positions checked against NASA JPL DE421) also needs `pip install --break-system-packages astropy de421 jplephem`.
Tests: run each `tests/test_*.py`.

---

# Our astrology model — stage 1 (calculation) + stage 2 (weighted rules)

Systems: Vedic (Parashari), KP, Lal Kitab. Answers in Hindi + English.
Budget so far: $0 (all local, no GPU).

## What works now
`engine/chart.py` — give birth date, time, time zone, latitude, longitude; get:
- Vedic: lagna, 9 planets (sign, degree, house, nakshatra, pada, navamsa,
  retrograde, combust, exalted/debilitated/own), 12 houses with lords,
  Vimshottari mahadasha + antardasha with dates.
- KP: Placidus cusps, sign/star/sub/sub-sub lords for cusps and planets,
  4-level significators per house.
- Lal Kitab: house chart (lagna = house 1), pakka ghar check, empty houses.
- Hindi names for planets, signs and nakshatras.

Run: `python3 engine/chart.py` (prints a sample chart as JSON).

## How it was verified (`python3 tests/test_engine.py`)
- Planets vs NASA JPL DE421 over 1901-2049: max error 0.5" for planets,
  5" for the Moon (5" of Moon = about 10 seconds of birth time).
- Ascendant vs an independent formula: max error 0.44".
- KP: all 249 sub divisions found; Aries sub table matches the standard KP table.
- Nakshatra, pada, navamsa boundaries; dasha order, 120-year total,
  antardasha start/end alignment.

Settings: Lahiri ayanamsa, whole-sign houses, mean Rahu (true node optional);
KP ayanamsa + Placidus for KP. Birth time accuracy matters far more than the
maths now: 4 minutes of birth time moves the lagna about 1 degree.

## Next stages
2. Rules library: each rule stored as conditions (checkable by code) + meaning
   in Hindi and English + source (book, chapter, verse) + system tag.
3. Answering layer: small open-weight model reads the computed chart and only
   the rules that match it, then answers with citations.
4. Test set: a few hundred questions with textbook answers; must pass before use.
5. Optional fine-tune on Runpod later (budget cap + idle auto-kill).

## Sources plan
Free to use (public domain):
- Sanskrit originals: BPHS, Brihat Jataka, Saravali, Phaladeepika,
  Jataka Parijata, Brihat Samhita etc. (sanskritdocuments.org,
  UPenn manuscript scans, archive.org old editions).
Copyrighted (no scraping or training on copies):
- Modern translations (e.g. Santhanam's BPHS, 1984).
- KP Readers: Prof. K.S. Krishnamurti died 1972, protected in India until 2033.
- Lal Kitab: Pt. Roop Chand Joshi died 1982. The 1939-1952 volumes appeared
  under another name, which may change their status — needs a proper check.
  All modern Hindi editions/commentaries are protected.
For protected systems we write rules in our own words (methods themselves are
not copyrightable) and can use books you own for private lookup.


## Stage 2: weighted rules, yogas, dasha, remedies
Run: `python3 engine/report.py 2026-12-02` (sample in sample_report.txt)
Tests: `python3 tests/test_rules.py`

Priority (rules/weights.py has every number and its reason):
- Tier 0 safety gates: hard yes/no, nothing outweighs them.
- Tier 1 promise: functional nature F from BPHS 34 lagna tables
  (text first; derived BPHS 34.2-7 rules only where text is silent).
- Tier 2 capacity: strength S from Shadbala ratio (+ combustion).
- Tier 3 timing: dasha/antardasha (multiplier).
- Tier 4 trigger: Ashtakavarga / transits (small modulation).
- Net effect E = F x S. Strength scales the effect, it never flips it:
  a strong functional malefic is the most harmful planet in the chart.

Remedy gates (examples): no gemstone or "keep/wear" remedy for a planet
that isn't a clear benefic for the lagna, a maraka, or a 6/8/12 lord;
no daan of a planet that is helping the chart; one Lal Kitab remedy at a
time; no death language anywhere; remedies never replace doctor/lawyer.
Ranking = need x ease x dasha-boost.

Checks: Ashtakavarga checksum (337) on 300 random charts; derived rules
agree with BPHS 34 text on 55/63 listed cases (text wins on the rest);
gates and "direction never flips" verified on 150 random charts.

Source status on every rule: verified (verse checked), verse_to_verify,
traditional, lk_secondary, popular_not_classical.

Known gaps (honest list):
- Shadbala: Abda/Masa/Yuddha bala not yet in; needs one cross-check
  against Jagannatha Hora for the same chart.
- Lal Kitab planet-by-house remedies: need a verified edition.
- KP rules (significator judgement, ruling planets) not yet scored.
- Weights are expert priors, to be tuned against a consultant's judgement
  on real charts (no outcome data exists to "train" them).

## Stage 3: relationship graph (engine/relations.py)
Every link in the kundali as a typed, weighted edge with a source:
- Planet-planet: natural, temporal and compound (panchadha) friendship;
  conjunction (closer = stronger); graha drishti with sputa strength;
  mutual aspect; exchange (maha / khala / dainya); dispositor; nakshatra
  (star) lord; positional pairs 6/8, 2/12, 5/9, 3/11, 4/10, 1/7;
  navamsa conjunction; vargottama; planetary war (within 1 degree);
  eclipse axis (Sun/Moon with Rahu/Ketu).
- Planet-house: owns, occupies, aspects, argala (with obstruction).
- House-house: lord of A placed in B, lord exchange, common lord,
  the six axes (1-7 ... 6-12) incl. which axis Rahu-Ketu fall on.
- Multi-step: sign-lord chains to the final dispositor, star-lord chains,
  and influence that flows through chains (each extra step counts half,
  max 3 steps). Only the chain part is added to house scores, so nothing
  is counted twice. Each house shows its strongest chain path.
- Hyper (3+ members): stelliums, papa/shubha kartari, node axis group,
  yogas.
- Pair view: bond (how tightly linked) and harmony (do they get along)
  kept separate -> alliance / friction / neutral link.
- Feeds back into scoring: war loser, eclipsed luminary, hemmed planet,
  vargottama change strength (never direction); 2nd/12th lords and Mercury
  act by association (BPHS 34).
Tests: `python3 tests/test_relations.py` (120 random charts).

Not yet in the graph (honest gaps): Lal Kitab's own aspect and friendship
tables, sleeping planets, rin (debts); KP cuspal sub-lord judgement;
Jaimini chara karakas / rashi drishti; transits as live edges.

## Stage 4: everything that can affect a person + day/hour/moment layer
How we find what we don't know: COVERAGE_MAP.md (built by tools_coverage.py
from rules/factors.py) lists 120 factors pulled from the tables of contents
of BPHS (97 ch.), Phaladeepika (28 ch.), Jaimini, Tajika Neelakanthi,
Muhurta Chintamani, Prashna Marga, Brihat Samhita, KP and Lal Kitab, plus
life basics outside astrology a consultant must ask about. Each factor has
its time scale (life/year/month/day/hour/moment), life areas, source,
inputs needed and build status. Anything not built shows up as a gap.

New engine/daily.py:
- Panchang: tithi, vara, nakshatra, yoga, karana (Bhadra), end times,
  sunrise/sunset, Rahu kaal, Yamaganda, Gulika kaal, 16 choghadiya,
  24 horas, Abhijit, Panchaka.
- Personal day: tarabala, chandrabala, Moon transit bindus, gochara from
  Moon with vedha, sade sati / dhaiya, dasha chain down to prana, a day
  score (weights in rules/weights.py DAILY), best windows (good
  choghadiya not overlapping Rahu kaal / Yamaganda), focus life areas.
- Moment: rising sign now, hora, choghadiya, Rahu kaal check, KP ruling
  planets, prana dasha.
- engine/daily_report.py: Hindi + English day guide (sample_daily.txt).
Verified: tithi, tithi end time, nakshatra, yoga and Rahu kaal match a
published New Delhi panchang for 1-6 Dec 2026 within 2 minutes.

## Stage 5: build-out of the coverage map
New modules (all tested, tests/test_extras.py):
- engine/vargas.py: all 16 divisional charts D1-D60, Vimshopaka (20-pt).
- engine/classical.py: Ishta/Kashta, avasthas (baladi, jagradadi,
  lajjitadi), upagrahas (Gulika, Mandi, Dhuma...), special lagnas,
  elements & gunas, Sudarshana, AV shodhana & pinda, Nabhasa / Moon-Sun /
  wealth / ascetic yogas, livelihood, body areas to look after,
  inauspicious-birth checks (amavasya, gandanta, sankranti, eclipse...),
  maturity ages, bhava bala (simplified).
- engine/jaimini.py: rashi drishti, chara karakas, karakamsa, arudha
  padas, upapada, chara dasha.
- engine/annual.py: Yogini, Ashtottari, varshaphal (solar return to 1"),
  muntha, year lord, mudda dasha, sahams, Tajika Ithasala/Ishrafa.
- engine/transits.py: slow planets on natal points, Jupiter+Saturn double
  transit, sign changes & retro stations, eclipses on natal points,
  Jupiter/Venus combust, vrat days (incl. skipped tithis).
- engine/matching.py: 36-guna matching, manglik, basic synastry.
- engine/kp.py: KP event judgement (9 events) + KP horary 1-249.
- engine/muhurta.py: muhurta shortlist for 6 event types (+ second-best
  dates) and best start time for remedies.
- rules/texts.py: Phaladeepika ch.8, 18, 20 paraphrased with verse
  numbers; client wording softened (no lifespan/death statements).
- engine/full_report.py: one report, life -> year -> day -> right now.
Rule added from Phaladeepika 20.28: sub-period lord hostile to the main
period lord or lagna lord lowers the dasha score.

## Stage 6: teacher's notes (Heer Chhabriaa, 37 files) checked and adopted
Read all 32 unique files (5 were duplicates). Each rule was checked
against higher sources and weighted (rules/teacher_notes.py):
A = classical text confirms (x1.0), B = established practice (x0.7),
C = teacher-only / single secondary source (x0.4). Only rules that held
up were added (27). Where notes and a classical text differed, the
classical version was used. New module engine/notes_layer.py; tests in
tests/test_notes.py.

## Stage 7: problem solver (engine/solver.py)
Ask in English/Hindi/Hinglish ("shaadi mein deri", "naukri nahi mil rahi").
16 problems mapped (rules/problems.py) to houses, karakas, KP event,
muhurta event, domain remedies and the practical step.
1. Diagnosis: 8 factors with weights (rules/weights.py SOLVER): house
   promise, house lords, karakas, yogas, KP promise, running dasha (down to
   pratyantar), transits, annual chart. Each factor shows value x weight.
2. Root planets: relevance to the problem x net effect x running-period boost.
3. Windows: better and harder dasha periods ahead; dates to act (muhurta).
4. Remedy plan: practical step, mantra (BPHS 84 japa count -> malas/day),
   homa (BPHS 84 wood, 108/28 offerings), puja/stotra, daan (items, amount,
   day, weeks), behaviour, Lal Kitab (43 days), fast, gem (finger, metal,
   day, size rule) - each with impact % = need x remedy-type priority x
   source tier x timing. Core plan vs optional, daily minutes estimate.
   Safety gates still apply (no gem for blocking planets etc.).
Also: BPHS 84 japa counts verified from the Sanskrit; vedha table verified
(Venus 11/12 corrected; Rahu/Ketu added).

## Stage 8: remedy evaluator + remedy knowledge base
engine/remedy_eval.py weighs ANY remedy text (e.g. "Feed jaggery to bull on
every tuesday") for a person and purpose: ingredients (action, item, animal,
tree, gem, metal, finger, day) -> planet vector (rules/remedy_ontology.py,
each ingredient with a source tier) -> pacify/propitiate/strengthen value for
that chart's root planets -> score /100 vs the best remedy our planner finds.
rules/source_registry.py lists all text families with weight and status.
Fixes from the owner test: gem gate now follows BPHS 34 (12th lordship alone
does not block a gem; 6th lord, or 8th lord without a kona, does).
Personal test cases are kept out of this public repo.

## Stage 9: timeline + validation (honest confidence)
- engine/timeline.py: past / now / ahead per life area (dasha MD-AD-PD + Jupiter/Saturn double transit + slow transits).
- engine/validate.py: event backtest (timing percentile, direction hit), random-birth-time baseline (p-value), birth-time rectification, leave-one-person-out weight calibration.
- Rule: a rule or weight stays only if it beats the random baseline on held-out people.
- First single-person run (3 events): no better than random birth times.

## Volunteer data (Google Form)
- tools/create_google_form.gs: paste into script.google.com, run createKundliForm -> public form + response sheet.
- engine/volunteers.py responses.csv: parses rows (offline city lookup, historical time zones, dd/mm vs mm/dd detection),
  runs per-person real-vs-random test and calibration (from 5 usable people; trust weights from 20+).

## Stage 10: content and guidance modes (02-12-2026)
After testing (see data/public/README.md) the engine is NOT used for dated predictions.
- engine/reels.py: weekly Tarot Talk reel script (Hindi + English) from real transits, vrat days and daily practices,
  12 rashi lines, on-screen disclaimer. `python3 engine/reels.py 2026-12-07`
- engine/remedy_answer.py: problem text -> practical step first, then safe traditional remedies (mantra, stotra,
  conduct, small daan) with start dates; safety filter drops animal harm, alcohol, gems, costly homa; pro-help line
  for health / money / legal / mental concerns; disclaimer on every answer.
- engine/rashi_week.py: 12-rashi weekly content for the Tarot Talk horoscope videos/carousel - sections (work, friends,
  family, kids, decisions, love, travel), tone from classical gochar, Hinglish voice lines, English on-screen lines,
  cover (good days, good points), one simple safe remedy, footer disclaimer. `python3 engine/rashi_week.py 2026-12-07 [--json]`
## Stage 11 - Links layer (numerology, Vastu, Lal Kitab)
`rules/links.py` adds tradition links, each with a source tier (A classical, B established, C popular):
- Numerology: mulank / bhagyank / name number (Chaldean + Pythagorean) -> planet (tier C).
- Vastu: 8 directions -> planet + deity (tier B); rooms -> planet (toilet Rahu, bathroom Moon: tier C); a free home tip per planet. Ketu's direction is marked contested.
- Lal Kitab: pakka ghar, friends/enemies, relatives per planet (tier B); animal links marked weak (C).
- `remedy_answer.answer(text, birth)` now adds a "home and number links" block.
- `python3 engine/mulank_series.py [--json]` prints the 9-reel "Mulank ke upay, reason ke saath" data.
These links are for content and remedies. They were not tested as predictors.

## Full check (1 Jan 2027)

`engine/full_check.py` runs the fixed list of 22 checks for one life area and returns one row per check (done or failed, what it shows, which way
it leans, which planet it rests on). `ask.py` attaches it to every answer with a birth chart (table for the astrologer; the client sees one line,
only when a clear majority goes against the verdict). Report builders call `for_report` and `require`, which refuses to go on when a check is
missing. Leans use plain thresholds written in the file, not fitted to outcomes, and never change a verdict. `rules/full_check_base.json` holds
house scores of 1,000 random charts (`--build-base` rebuilds it; do so after a change to house scoring in `analysis.py`).
