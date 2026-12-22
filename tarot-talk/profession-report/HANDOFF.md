# Profession and 50-year reports: handoff (11 Dec 2026, IST)

Role: `astro`. Owner: Ashish. Reply in short, plain Hindi/Hinglish bullets, times in IST.

## What exists (all committed; last commit 26fc090)

**Engine** (`tarot-talk/astro-engine/engine`)
- `life_path.py`
  - 50-year score for 15 kinds of work.
  - 8 money gates and the gates for moving from a job to your own business.
- `yoga_registry.py` + `yoga_rules_more.py`: about 309 yogas checked on every chart.
  - Each yoga carries `conf`, `base_rate`, `conflict` and `sensitive`.
  - BPHS 83 curse branches: Brahmana, Matula, Patni.
- `yoga_catalogue.py`: outside list of 709 names.
  - built 447, family 177, built_sensitive 75, waiting 10, **not built 0**.
- `rare_more.py`
  - 15 rare dashas, Pindayu/Amsayu/AV longevity (sensitive).
  - Sarvatobhadra (straight vedha only), Dagdha, Vighati lagna.
  - Harsha / Pancha-vargeeya / Dwadasha-vargeeya bala, Prastara AV.
- `kp.py`: Placidus houses. New events `loan_get` and `loan_repay` (common KP reading; a KP reader should verify).
- `coverage.py`: 318 items for the owner's chart; every report must declare each one.

**Report kit** (`tarot-talk/profession-report`)
- `run.py`: builds the pack.
- `checks.py`: gates.
  - Profiles: `life`, and `path` (adds: no rupee forecasts, no planet page).
  - Keyword-label gate.
  - "Best" claimed inside a careful transit (Sade Sati and similar) without saying so.
  - Plain words, decimals, safety.
- `design.py`: PDF renderer.
- `html2content.py`: lets the gates run on hand-built reports.
- `path_report.py`: one report per way of work, 50 years, written period by period.
  - One card per sub-period.
  - Score out of 5 against the person's own 50 years.
  - Dates inside each period, buying months, child events, health theme (each written once).
  - Next five years as change moments only.
  - Milestones, a health page, how it was checked.

**Tests**
- All 23 engine tests pass. `test_engine` needs `pip install astropy de421 jplephem`.
- After a test run, restore the generated files: `git checkout -- tarot-talk/astro-engine/rules/remedy_bank.csv tarot-talk/astro-engine/rules/remedy_rulebook.json tarot-talk/kundli-report/dist/kundli_engine.js`.

## Owner's rules for these reports (Dec 2026)
- No rupee forecasts. The interactive money planner was deleted at the owner's request.
- No keyword labels: write plain sentences of cause, then effect, then what to do.
- No repeated lines across tables.
- No planet-by-planet page.
- Health: name the body area and the test. Never forecast an illness.
- Every date comes from the engine.
- 14 Dec 2026 (replaces the readings.json rule): no suggestion that is not evident from the engine. Every sentence comes from a named rule in `astro-engine/rules/path_rules.py`; gate 9 (`rule-only`) fails any hand-written word. No session-written readings, no plan text.
- One score out of 5 per period, never two clashing comparisons.

## Delivered to the owner (his own chart; files are in that session only)
- 50 Year Life Path v7 PDF. Gates pass.
- Operations 50-Year Plan PDF and Property 50-Year Plan PDF, 22 pages each. Gates pass.
- The inputs to rebuild them are in the claude.ai project doc `claude/profession-report-inputs-owner.md`: plans, readings, intake. Birth details are in the owner's memory profile, never in this repo.

## Pending
1. **Book:** 71 `bvr` rules wait for the owner's purchased copy of B.V. Raman's *Three Hundred Important Combinations*.
   - Buy from MLBD (mlbd.com, mlbd.in) or Flipkart with seller MLBD.
   - The 10 `waiting` catalogue names also wait for the book or for a named source. Adhana lagna can never be built: it needs the conception time.
2. **Outside attack:** ChatGPT/Gemini attack and a blind independent review of the two path reports have not been done.
3. **Privacy: done 11 Dec 2026 (owner said yes).** Fixtures now use a fictional Libra-lagna chart (22 Oct 1990, 06:50, Rohtak). Git history on every branch was rewritten with git filter-repo and force-pushed. **Every other session must re-clone; never rebase or push from an old clone.** Old commits may stay reachable on GitHub by hash until GitHub garbage-collects them.
4. **Skill update:** the tt-profession-report skill updates were proposed on cards; whether they were saved is unknown. This README and HANDOFF are the source of truth.
5. **Verification (11 Dec, partly done):**
   - KP: `loan_repay` now uses 12 with 5, 8 (KP house-group table; 5 = 12th from 6th). `loan_get` (6 with 2, 11) matched already.
   - Kala Dasha rewritten: four day-parts (dawn, day, dusk, night = sixths around sunrise and sunset); first cycle = 120 x share gone; planet k gets k/45 of its cycle. Sums to 120.
   - Chakra Dasha fixed: day birth from the lagna lord's sign, night from lagna, dawn/dusk from the 2nd (was lagna/Moon).
   - Dagdha rashi and nakshatra tables checked against the common table: they match.
   - Both dashas still `uncertain`: the only source is P.V.R. Narasimha Rao's reading of BPHS 46. Still open: Brahma, Padanadhamsa, Panchaswara, Ashtakavarga Dasha, Vighati lagna.
6. **Optional:** a Hindi version of the path reports.

## 11 Dec 2026 (evening): money map + blind review
- `money_map.py`: inflow channels, leak channels with how to block each, money per sub-period (score blends money and work so the two never point opposite ways), build-up order. Buying months are now dropped in careful-transit years and after age 75. Ages now count the birthday.
- Blind attack review (two critics) found 15 must-fix items; the review is in the claude.ai project doc `claude/profession-report-review-2026-12-11.md`. Fixed: buy-in-careful-time, money vs work clash, ages off by one, keyword money labels, debt line after the debt year, lending rule, reserve 3 then 6 months, insurance first.
- Still open from the review: the repeated "Careful time" line on many rows; "best part" given to two periods; the next-five-years table repeating the do-text; jargon (lagna, badhaka, Sankata, "8th from Moon", "goes back"); stage dates vs period dates; 2-month stub at the end listed as a hardest period; RERA escrow note for buyers' advances; health "tests" that are not tests.

## 13 Dec 2026: remedy engine batches E and F (owner: "keep working, decide on my behalf")
- Batch E: Vyasa Navagraha Stotra, nakshatra deity mantras, more doshas (free forms), Jaimini/KP notes.
- Batch F: one decision rules every remedy line. engine/remedy_audit.py: audit() (A1 daan, A2 prayer, A3 keep/wear, A4, A5 one Lal Kitab, A6 fasting, A7 excess) and reconcile()/gate_cards() applied inside problem_reading. Kundli report Vastu/worship follow balance. Sakshi guide 7b shows Jaimini/KP deities, eclipse days (giving per eclipse type), extra free practices. New jyotish lenses: children, legal (health/mind stay care-only).
- Gates: tests/test_remedy_conflicts.py and tests/test_remedy_conflicts_f.py (shared audit, excess texts, never-empty areas); test_remedy_bank.py (registry). Checklist rules/remedy_checklist.py: everything done except Lal Kitab 1952 animal check and Lal Kitab Varshphal (both need books).
- Reviews: astro-engine/reviews/2026-12-13-batchF-review.md, -rereview.md (round 2 running/added).

## 14 Dec 2026: rule-only path reports (owner: "anything not inferred from any rule shall not be in the report")
- `astro-engine/rules/path_rules.py`: rule registry (id, source, what it allows) + `Trace`. `path_report.py` and `money_map.py` rewritten so every sentence goes through `Trace.say`.
- `checks.py` gate 9 `rule-only`: strips traced lines and facts from every lead, cell, card, list and note; any word left = FAIL. Tested: an injected "Sell the clothes stock and learn AI tools." fails.
- Plan files with `headline`/`flow`/`stages`/`readings_file` are refused. Old owner inputs doc (`claude/profession-report-inputs-owner.md`) is now obsolete for building; only intake.json is still used.
- Owner's v11 PDFs (Operations, Property) built and passed; delivered in the project thread.
- Still open: a blind review of v11; the kundli report has not had the same rule-only gate yet.
