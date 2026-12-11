# Review: Kundli Phal, the direct client report in English and Hindi (9 Dec 2026)

Owner's request: the old report was disorganised and repetitive, with AI-style punctuation, bold labels and headings, and less
useful than AstroSage. Make it direct ("you are like this, this is happening, do this, don't do that"), with one clear disclaimer
and no repetition, in Hindi and English. A concrete miss: AstroSage says not to donate white things (Moon); ours buried it.

Research: AstroSage's report and Lal Kitab pages (structure: chart, ascendant, nakshatra phal, planets, dasha, remedies; Lal Kitab
Moon in the 12th: never offer milk or food to sadhus). Our engine already decided "no Moon daan" (Moon rules the 10th, sits at
the enough line), but only inside the long catalogue.

Built: `--scope phal --lang en|hi` (src/phal.js). Chapters, each fact once: glance with chart picture; nature; nine planets with
do / avoid / do not donate / do not wear; life areas; periods table (sub-periods and pratyantars) and next mahadashas; remedies in
one place; Lal Kitab (filtered against do-not-donate, no gold, no diet rules); doshas; numbers; one disclaimer. Hindi written
in Hindi (lal_kitab_hi.py for Lal Kitab). New Lal Kitab rule: Moon 12, never offer milk or food to wandering sadhus.
Gate: phal_gate.js (9 planet cards, no repeated sentence, no bold or em dash, one disclaimer, no banned prediction, no gem
advised, no digit runs, Hindi stays Hindi, secular has no prayer or Lal Kitab, debt guard).

Rule change approved by the owner: direct statements are allowed in this report under its one disclaimer. Still never death,
illness, accident, divorce or pregnancy predictions; health is care only; no gems, costly pujas or yantras.

Independent review (separate helper): round 1 APPROVE WITH FIXES (Lal Kitab lines clashing with do-not-donate, gold items,
secular leak in period bullets, donation lists not matching the catalogue, repetition across chapters, several disclaimers,
wrong "first planet", Hindi oblique forms and agreement). Round 2: APPROVE; three small wording leftovers fixed after.
Gates: phal_gate, client_gate, content_gate, test_guide_gate, test_planet_mechanism all PASS.

## Batch 1 depth review (2026-12-09)
Independent reviewer: FAIL with 15 points. Fixed: 43-day rule everywhere; "How long" and a "Do" line on every planet card; "in balance" wording replaced so it no longer contradicts weak-sign cards; per sub-period "During it" line; period legend only shows words the table uses; glossed 1st-house ruler, career/marriage house ruler, Lal Kitab 35-year cycle, personal year, popular-rule doshas, Sade Sati, neech; plain "parts of life in focus" sentences; Hasta neutral line; English and Hindi agreement; Moon aspect example. Kept on purpose: the honesty line about timing tests (skill rule, section 5). Gates: phal, client, content, guide all PASS.

## Career fit (2026-12-11)
Owner complaint: the earlier advice said "avoid Venus work" and then suggested an apparel commission agent. The engine had no avoid-list at all. New engine/career_fit.py gives one verdict per line of work, using the same rules for all of them. Independent review round 1 FAILED it on 12 points, all fixed:
- rule A now covers every planet weighing 0.3 or more, not only the main one
- maraka status is left out of the work score
- each chart fact is counted once
- D10 is at half weight, with no penalty for its 6th house
- KP reads the work/income houses and names the 10th cusp sub-lord
- the Phaladeepika livelihood planet and the Jaimini Amatyakaraka were added
- there is a job-vs-business and partnership note
- every "avoid" gives a reason
- tie-breaking is explicit
tests/test_career_fit.py checks consistency on 15 random charts. All gates pass.
