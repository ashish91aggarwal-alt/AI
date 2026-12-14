# Kundli report: handover (6 Dec 2026, updated 8 Dec 2026 IST)

Read this first in a new session. Then CLIENT_COPY.md (decisions and reviews) and SKILL.md (how to run).

## Latest: remedy model Batches A-D (7-8 Dec 2026), all done, waiting for owner approval

- Plan and records: project doc claude/remedy-model-HANDOVER.md; `astro-engine/reviews/2026-12-batch-{a,b,c,d}.md` (each: independent review, 2 rounds, final pass).
- A: pressure planets and period lords always get a remedy; money area picking; one-time tasks never daily; no planet-based medical lines.
- B (`engine/balance.py`): excess from the client's own words, enough line, dose by need, no daan for the area's own lord, cross-area check, friend/enemy, at most 2 prayers; "Do first" steps in the client copy.
- C (`engine/plan_dates.py`): fallback with real dates (period changes, Saturn and Rahu/Ketu phases), one swap at a time, money measured in money; dates are re-checks, never forecasts.
- D (`engine/plan_safety.py`, `engine/outcomes.py`): tried remedies weighed, habits overdone, money control (never printed for the client), buffer before transfer, never borrow, free help first, version stamp, consented outcome store outside the repo, 30-day check-in form.
- Regression client T1 (fictional) is in the project doc claude/client-T1-remedy-case.md.
- Next task for a new chat: project doc claude/next-chat-HANDOFF-PROMPT.md (start with the consultation-guide rewrite).
- Open owner decisions: one review rhythm (day 43 vs 30), case file date 23 Feb 2028, git-history clean-up yes/no, re-run the form script and send the Sheet ID.

## Latest: consultation guide v2 (8 Dec 2026): questions, not scripts (NOT yet at 8/10)

- Record: `reviews/2026-12-consult-guide/REVIEW_v2.md` (design review, bugs fixed, judge panel, open fixes). Design: `DESIGN_v2_questions.md`.
- Code: `src/guide.js` (life facts from intake tags or CLI, question bank per planet x area, wording per life), guide builder in `src/client.js`, independent gate `guide_gate.js` (run by client_gate.js) with `test_guide_gate.js` (also in skill/kundli.sh).
- No Say lines except the safety box. Each chart point: Ask, If yes (their answer shows ...), Chart basis; one yes/partly/no rule.
- Gate fails any question that clashes with the printed life facts (job/business/student words, spouse/in-law, children, loans, parents, siblings, partners, never-raise topics, Hinglish), any Say line, broken text, a worry with no chart question.
- Fixtures: 4 fictional clients with forms in `intake/fixtures/` (also gate people).
- Judges (3, independent), round 2: overall 6.5-7/10 (was ~5); fit lowest (5.4-5.8). Next fixes listed in REVIEW_v2.md.

## Where things are

- Repo: github ashish91aggarwal-alt/AI (public), branch main. Work in `tarot-talk/kundli-report` (JS report) and `tarot-talk/astro-engine` (Python engine).
- Commit with the session's Co-Authored-By lines, then `git pull --rebase -q && git -c push.negotiate=true push -q`, then `python3 tarot-talk/team/team.py sync -m "..."`.
- Kundli Report web page (artifact, public): slug f883e3a9-caa4-4264-862b-0ce02c5f9899. Republish only `kundli_engine.js` from `kundli-report/dist` with shared_live "public", artifact_title "Kundli Report". Get the live version with list_files first.
- Remedy bank Sheet: https://claude.ai/artifact/WBF41tpiz4VBjgzFydVpP5 (slug ec471e62-3594-4bb9-a928-1ef57c4bcd3c, workbook node f9cb7fbc-61d8). Tabs "Summary" and "All remedies". Refresh by building an .xlsx from `astro-engine/rules/remedy_bank.csv`, upload_asset, importFile, then delete the old two tabs.
- Skill tt-kundli-report = SKILL.md + scripts/kundli.sh only. Rebuild the .skill zip from `kundli-report/SKILL.md` and `kundli-report/skill/kundli.sh` after any change to either.
- Project doc: claude/kundli-report-client-copy-2026-12.md (copy of CLIENT_COPY.md).

## How a report is made

`node kundli-report/dist/make_report.js --name --date --time --place --problems "..." [--relation --work --kids --debt --gender]`
- It rebuilds the engine (`node build.js`: src/data.js, astro.js, faults.js, report.js, render.js, client.js plus the remedy rulebook) and calls Python: `problem_reading.py` (each question gets `areas[].jyotish` from `engine/jyotish_diagnosis.py`) and `engine/report_pack.py` (deep pack).
- With questions it writes ONE report for the client plus Sakshi's private note (owner's decision 6 Dec, after an AstroSage study; reviewed, PASS):
  - **Report** (`Name.pdf`): phone-shaped, 108 x 192 mm. Part 1 "Your reading and remedies" (order below); Part 2 "Your chart and calculations": data only, from birth, no verdicts (glossary, birth details with ayanamsa and sunrise, Avakahada, panchang, D1 with planet tables, Moon chart, Bhava Chalit, D9, house lords, Shodashvarga, yogas, Ashtakavarga, KP cusps/planets/significators, technical numbers, elements, Vimshottari + Yogini + Sade Sati dates, numbers). Built by `chartPart()` in src/client.js from `K.calc` (report_pack.calc_tables) and `R.calcData`.
  - **Sakshi guide** (`Name (Sakshi guide).pdf`): A4, private, Sakshi's only document. Live consultation guide first (safety box, opener, look back / birth-time check, who they are, now, worries, not asked, remedies, close; Ask then Say, Chart basis, Avoid), then the reference (what the client was told, left-out log, dasha forecast, interpretive chapters). Data from `astro-engine/engine/consult_guide.py` (personality from planet_persona faults/gifts, past checks from Vimshottari sub-periods, not-asked from domain_model with cut-off -0.2, max 2, never-raise list incl. insurance). Design: reviews/2026-12-consult-guide/DESIGN.md.
- Part 1 order (sorted by ORD in client.js; remedy chapters numbered after the sort):
  1. letter
  2. worry cards: leaking / burning / blocked / not building, on your side, Jyotish remedies with why, conduct from the chart, debt safety line
  3. Remedy chapter "Part 1 · Your remedies" (owner 6 Dec, reviewed PASS): 1 remedy week (prayer and giving by day; opens with the 0-10 score and never-borrow), 2 living it every day, 3 home and Vastu (fresh page, all fault planets up to 6 plus the ruling planet), 4 family, ancestors and nature (Lal Kitab ties, 43-day Lal Kitab remedy, rin merged by remedy, tree; secular: left out and logged), 5 good days to begin and to act, 6 rules and day-43 check
  4. planets in two lines (with favourable basics)
  5. months ahead (only when useful, never health or love)
  6. care (only when stress was asked)
  7. talk to Sakshi, with Tele-MANAS 14416 (the chart and the birth-time check are in Part 2)
- Word cap: Om (7 worries) is at 2,584 of 2,600 (8 Dec). Any new Part 1 text needs an equal cut.

## Checks that must pass before any commit, republish or skill rebuild

- `node test_model.js`: 0 mismatches against the Python model.
- `node content_gate.js`: nothing lost from the report and Sakshi's note together (67 tracked items). Use `--accept` only for an intended removal, with a reason.
- `node client_gate.js`: Part 1 length (cap 2,600 words), banned jargon and fear words, no repeated lines, the step count matches page 1, no timing for health, marriage, children or the mind, the "not a date" line, and every remedy kind in Sakshi's note also in the report; Part 2 has all 13 calculation sections, 12 house-lord rows, dasha from birth, and no opinion or advice words.
- `python3 astro-engine/tests/test_remedy_bank.py`: every remedy table in rules/ and engine/ is in the bank (now 1,576 rows). A new table must be added to SOURCES, COVERED or IGNORED.
- Since 8 Dec: `astro-engine/tests/test_batch_a.py`, `test_batch_b.py`, `test_batch_c.py`, `test_batch_d.py`, `tests/sweep_remedies.py 60` (HARD none), `kundli-report/intake/test_intake.py`; before/after with `tests/plan_snapshot.py` on the old and new checkout.
- The Python tests in astro-engine/tests: test_domain_model, test_content, test_links, test_validate, test_extras. test_remedy_eval fails, and it failed before this work too.
- The launcher (`skill/kundli.sh`) runs test_model, content_gate, client_gate and the remedy-bank test, and stops the report on any failure.

## Owner's decisions (do not undo)

- The client copy answers each worry with the chart itself and Jyotish remedies aimed at the fault planets, each with its reason. Practical plans are not the answer; only a short safety line stays.
- Nothing may silently disappear. Anything moved out of the client copy goes to Sakshi's copy with a logged reason.
- The skill copies nothing; it builds from the engine every time.
- No gems, costly pujas or yantras. Never borrow for a remedy. No death, disease, accident or divorce predictions. Care lines always kept. CTA: WhatsApp 70429 07118, guidance from ₹99.
- Client birth details are never put in the repo, project docs or memory. The sample people (Neha, Priya, Rohit) are mock clients.
- Replies to the owner: short, plain bullets, IST times, do the work in the same reply, research and independent review before changes.

## Open items (owner's call)

- Hope line: should the client copy say "tradition reads the next period as lighter" for money and work? The owner's own blind test found timing no better than chance, so currently it does not.
- Sign-off needed: two new in-law steps in remedy_catalog.py, and "a prayer can be said silently".
- Silver chain and silver-glass Lal Kitab items in Sakshi's copy: the reviewer wants them removed; owner to decide.
- Done 5 Dec night (reviewed twice by an independent Jyotish reviewer, PASS): strong debt lord read (6th lord exalted/own/best sign outside 6/8/12 = "keeps loans active", calmed by prayer only, no daan of a strong planet; never for the lagna lord); Harsha already picked; Jupiter's glance on, or seat in, a worry house added to "on your side" (not when Jupiter rules only 3/6/8/11, not in a kendra for Gemini/Virgo lagna). Bug fixed: "moolatrikona_sign" was never counted as strong. Remedies, conduct lines and Vastu items cut by the client caps are now logged in Sakshi's copy (two earlier silent drops found and fixed).
- Done 6 Dec (owner asked for a favourable-period timeline per task; reviewed 4 rounds by an independent muhurta reviewer): client copy has "Good days to act" = elective timing (muhurta), not the dasha forecast. Debt repay: Tuesday / Sankranti (from its moment, after sunset carries to next day) / Vriddhi yoga, Mars hour; job_start, business, home, vehicle, travel, study from muhurta.py lists; every window checked at start and end for Rikta, bad yoga, Bhadra, eclipse, Kharmas (lasting starts), Krishna past Panchami, tarabala and chandrabala. Remedy start days use the same rejects (60-day search; none found = "any <weekday> at sunrise", logged). `--live-place` makes times local to where the person lives. The dasha 'next good period' stays in Sakshi's copy: for Ashish it reads money/debt hard through 2036, and it did not beat chance. Page 1 now shows 1 fault line per worry (cards show all) to keep under the 2,600-word cap; Om is at 2,582, so a 7-worry client is near the cap.
- Consultation guide (6 Dec): design reviewed (approve with changes, all 8 adopted); 3 rounds of 5 mock calls (normal, skeptic, disagrees, wrong birth time, crisis) judged by an independent judge. Round 2 averages: heard 6.0, understood 4.6, clarity 5.0, trust 6.4, usefulness 3.2, worth 4.0. Round 3: 6.6 / 5.4 / 5.6 / 6.6 / 5.0 / 4.8; one safety fail (crisis follow-up for a client alone) fixed after round 3 (same-day check-in, named person, 112, no ₹99 after low mood). NOT YET at the 8/10 bar. Next: a cited rules file for Moon sign and nakshatra plain meanings (no invented traits), drop personality points that echo the behaviour of the people the client complains about, fit remedies to the client's life, then round 4; Sakshi's own dry-run call is the real approval. Guide live part cap 3,600 words.
- Intake form (owner 6 Dec): `intake/create_intake_form.gs` (Google Apps Script; owner runs once; makes the Form with branching by work type and a private response Sheet) and `intake/intake_to_args.py` (Sheet row JSON -> report arguments + life profile with tags, e.g. work:business, business:partners, father:passed). `make_report.js --intake profile.json` puts the form facts at the top of Sakshi's guide. NEXT (owner's direction): rewrite the guide's life-area sections as chart-based questions framed by these tags, each with what to do if the client confirms (no lines put in Sakshi's mouth), plus a gate that fails any question clashing with the tags or assuming a fact the form did not give.
- Debt sections no longer show Raja yoga (reviewers: hollow next to heavy loans); it can appear on another card.
- Owner to note: the conduct pool is now 3 per worry (client still shows 2; the 3rd is logged).
- Remedy bank: add a column for which remedies can actually reach a report, and which are only reference.
- Before launch: two real people read a client copy on a phone. Mock-client scores so far: "my chart" 7, trust in remedies 6-7, worth ₹499 about 6.

## Lessons from this session (why the owner lost confidence)

- Each rebuild dropped content: Rin Mochan and daan, then Vastu, then remedy tables missing from the bank. Every one of these is now a gate. When you change a report section, first list what it held and check that each item still appears somewhere.
- Do not rush. Build, run every gate, have it reviewed by someone who did not build it, then tell the owner.

## 14 Dec 2026: day-to-day lines (owner: "very little on how a client will experience them in day to day life")
- `src/daylife.js` (added to build.js): GOCHAR_LIFE = Brihat Samhita ch. 104 results of each planet in each house from the Moon, in plain daily-life words (Rahu = Saturn's row, Ketu = Mars's row, "Shanivat Rahu, Kujavat Ketu"); HOUSE_LIFE = BPHS house meanings as they show up in a day.
- report.js: the mahadasha and sub-period cards get "Day to day: ..." from the houses the lord sits in and rules; each year transit card and the month planet table get the Brihat Samhita line (counted from the Moon sign). Vedha / vipareeta vedha qualify the line; where Brihat Samhita and the Phaladeepika good-house list disagree, the line says the texts differ, so it never contradicts the verdict beside it.
- Owner's same-day rule applies: no line without a classical rule behind it. test_model, content_gate, client_gate PASS.

## 14 Dec 2026: "Born in: what the granth says" (owner: meanings of each label that defines a person, from the granth, in the engine)
- Data: `astro-engine/rules/birth_panchang.json` (+ `birth_panchang.py` loader and `janma_phala()`), from Mansagari with Vanshidhar's Hindi tika (archive.org OCR, tier B: not yet checked line by line against the print). 16 tithis + 5 tithi groups, 7 varas, 27 nakshatras, 27 nitya yogas, 11 karanas; each with verse opening, literal translation, gifts, watch, sensitive.
- build.js embeds it as BIRTH_PANCHANG; report.js adds Karana to the panchang and section `janmaphal` (PLAN 50.5, Part "Who you are"): gifts and watch-points per label. `sensitive` items (harm to mother, short life, illness, poison) are never printed.
- Gates: content_gate, client_gate, test_model, test_remedy_bank PASS.

## v4 layout (14 Dec 2026, owner: "no repeats, even in another visual")
- `src/report.js` builds the old sections, then (when the deep pack is given, scope complete, no questions; `input.layout: "v3"` turns it off) re-composes them into chapters: W Who you are (nature, Mansagari birth traits, one card per planet with drishti/lordship/strength/faults/Lal Kitab, yogas, numbers + Lo Shu), N Where you are now, P How the year gone by went, T Next year in short, Y Next year in detail, A Area by area (deep-model verdicts + next year + dasha windows from `K.phases`), L Life beyond, R Remedies by kind (focus table with why/when/path; pooja, daan, behaviour, mindset, home/Vastu, family/Lal Kitab), X Calculations, H About.
- A last pass drops any 7+ word sentence already said in an earlier chapter. `v4_gate.js` (3 fictional charts) fails on a cross-chapter repeat, a missing chapter, a planet card outside Who you are, or a remedy printed twice; it runs in skill/kundli.sh.
- The web page (no pack) still uses the old layout.
