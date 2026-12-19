# Audit part 3: architecture of the career and wealth engine (2026-12-19)

This audit follows parts 1 and 2 (`AUDIT_CAREER_WEALTH_2026-12-19.md` and `AUDIT_CAREER_WEALTH_PART2_2026-12-19.md`).

Scope and rules:
- The owner asked for an independent architectural audit. It had to keep four things apart: suitability for a kind of
  work, occupation-specific chart evidence, employment structure, and financial exposure.
- The owner's rules: no unsupported rules, no artificial precision, no invented differences between professions. Where
  there is no basis, say "cannot be answered".
- Passing tests do not make the engine complete.

Data and versions:
- Every number comes from seeded random charts or the public Gauquelin file. No client data was used.
- Engine versions: career_fit FORMULA_VERSION 2026-12-19.10, wealth 2026-12-19.8. The baseline was rebuilt from 3,000
  random charts.

## 0. Verdicts (each judged on its own)

| Area | Verdict | Basis |
|---|---|---|
| **Computational correctness** | **Fair to good.** | 4 suites pass: part 3 (31 checks), part 2 (40), rule conditions (87), career_fit and career_wealth. The career_wealth snapshot was rewritten only after review 2 explained each verdict change on the sample chart. Three reviewers each found real defects, all fixed (section 8); the third found the 50-year report ignoring the stated time window (fixed). Birth-time margins are accurate to ±1 min only. |
| **Classical fidelity** | **Partial.** | Every wealth and structure rule cites a unique verse id and has condition-level tests. The livelihood verses BJ 10.2-3 / JP 15.44-50 now name kinds of work. Not faithful: three score lifts have no verse naming kinds of work (Amatyakaraka and KP up to +0.2 each; D10 sign plus house up to +0.25; all now labelled convention in the reasons text). The texts give no weights, so every weight is ours. Domain-to-line mapping is ours. |
| **Neutrality** | **Good inside the scoring; the catalogue still shapes the result.** | Per line, every score is placed by rank among random charts. List order, adding a copy of a line, or removing a line changes no other line's reading (tested). Planets are now also placed by rank. But which line comes first depends on what lines exist: adding 5 Venus lines raised the share of charts led by a Venus line from 12% to 17%. The base rate for coming first runs from 0.4% (science) to 6.7% (religious). Each result now carries its base rate, and the work planet, which does not read the catalogue, is reported beside it. |
| **Completeness** | **Incomplete, and says so.** | Of the 9 money goals, 7 are read and 2 are "cannot be answered" (asset appreciation, future access). "Maximum sustainable earning" is not answerable either: the engine reads direction, not a ceiling or amount. "Which occupation makes this person richer" cannot be answered from the texts we hold. D10 and D4 have no verse here. |
| **Robustness to birth time** | **Poor for times given on the hour; fair for exact times.** | At ±15 min a line keeps its verdict 67% of the time and the first choice holds in 38% of charts (62% at ±5 min). At ±30 min, the realistic window for an on-the-hour time, the first choice holds in 18%, a line keeps its verdict 49% of the time, and for 29% of charts no line is good at every time. The robust method now states only what holds across the window, and a time on the hour defaults to ±30 min. For most such charts the honest answer is a short unordered list or "cannot be relied on". |
| **Demonstrated predictive validity** | **None demonstrated.** | Held-out Gauquelin test (10,022 people): no better than chance. The test can detect effects: on the other half of the data it finds Gauquelin's Mars effect (z 3.1) and a planted effect of 2%. So the null result is informative for *occupation among eminent people*. Aptitude, satisfaction and financial success were never tested, because no dataset exists. The held-out test ran on formulas .7/.8; the current formula (.10) has been run only on the development half (at chance), so it is untested on held-out data. |

## 1. Do different professions get different wealth readings? (asks 1, 4, 9)

**Measured** (150 random charts, a `/tmp` script; `tests/test_career_part3.py` checks that every line gets identical goals but does not recompute this table):
- Before this audit, every line showed **the same band** for each money goal.
- Lines only showed different **subsets** of that one reading: 5 subsets, picked by a fixed business model per line.
- The only line-specific chart item is a gain verse that names a *domain* (JP 15.68/71, Saravali 34). Reaching a line
  from that domain is our mapping. That gain verse covered between 0% and 88% of charts, depending on the line, and 15
  lines are never reached.

**Conclusion:**
- Professions do not produce different chart-derived wealth readings, and they cannot. No verse we hold grades wealth
  by occupation.
- The engine now shows **every money goal for every line**, as the same chart reading.
- It states "which occupation makes this person wealthier" as a question the engine **cannot answer**
  (`profession_compare.cannot_answer`).

Can the engine tell the nine goals apart?

| Goal | Read? | Rules | "No indication" share | Note |
|---|---|---|---|---|
| Maximum sustainable earning | **No** (direction only) | 9 earning rules | 0% | Reads whether earning is helped or hindered, not a ceiling or amount. |
| Surplus after lifestyle | Partly | 7 | 11% | 12th house and Ashtakavarga 10-11-12. |
| Protection against shocks | Partly | 5 | 39% | |
| Debt creation | Partly | 3 | 44% | Few rules. |
| Debt recovery | Partly | 3 | 52% | Few rules. |
| Retention | Yes | 8 | 1% | |
| Asset creation | Yes | 13 | 3% | 4th lord. |
| Asset appreciation | **Cannot be answered** | 0 | — | No verse. |
| Asset preservation | Partly | 3 | 35% | Never reads Strong; read its relative place. |
| Future access to assets | **Cannot be answered** | 0 | — | No verse. |

The goals are mostly distinct: pairwise correlations reach about 0.4 depending on the sample (|0.28| on seed 41, -0.41
earning vs debt recovery on seed 0). Distinct is not the same as valid.

## 2. Occupation vs way of working (asks 2, 3)

**Problem found:**
- Each line carried one fixed exposure. "Food" was always a capital business with stock, "medicine" always fees,
  "agriculture" always irregular income.
- The stock-in-the-12th rule and the debt-capital rule demoted the **occupation**, though they concern a **business
  model**.

**Change made: `engine/work_model.py`.** The layers are now kept apart:
- **Occupation:** what the work is, its industry and function. The chart is read for this.
- **Way of working:** salaried, fee practice, commission, partnership, stock business, capital project, performance, or
  own trading. Each way carries its own structure, ownership, capital, stock, credit and income mechanism. These are
  practical facts, the same for every chart.
- **What the work itself needs, whoever owns it:** a small factory holds stock in partnership too (`STOCK_LINES` and
  `CAPITAL_LINES` equal the catalogue's own flags, tested).
- Stock and capital rules now demote a line **only when every way of doing it needs them**. Otherwise they are a
  caution on those ways.
- 11 lines have a way of working fixed by their own title ("with stock", "commission", "job"). This is flagged, so it
  is never read as a chart finding.
- Every line is read against every goal. The property lines' own 4th-house tables in the 50-year report were removed,
  so all lines now use the same houses.

## 3. Interactions, dispositors, missing verses, divisional charts (asks 5, 6)

**Livelihood verse:**
- Brihat Jataka 10.2-3 and Jataka Parijata 15.44-50 name the **kind** of work from the navamsa lord of the 10th lord.
- Before, the engine only gave that planet +0.40, which lifted *every* line carrying it.
- Now the verse is an unscored item that names its domains. It is kept only when it holds at ±5 min. Its text is
  checked against the corpus.
- The domain mapping stays ours. Not mapped: Moon "debates", Mars "others' disputes" and Saturn "punishments" (no
  matching line). Sun "go-between" maps to trade.

**Other lifts without a kind-of-work verse:**
- Planets in the 10th: +0.2 (Hora Sara 22.1 supports "shapes livelihood"; the size of the lift is ours).
- Amatyakaraka: +0.2 (Jaimini school; no verse in our corpus).
- KP: +0.2 (KP school).
- D10: small.
- All are now labelled convention. Removing them is an owner decision.

**Source coverage:**
- 88 corpus entries mention livelihood or profession. Most are already used in substance, or are status statements
  such as "mean professions", "confined to birthplace" or "base livelihood" (JP 6.16, HS 24.17/22). We did not turn
  those into line verdicts: they are value-laden and name no kind of work.
- Saravali 33.66-80 (livelihood by sign) is left out because its context is unclear.
- There are no profession-specific secondary-house rules or dispositor-chain rules in our corpus. Adding any would
  invent rules.

**Contradictions and cancellations:** JP 15.6/15.7 cancellations, and conflicts between a combination and a
planet-by-planet verdict, are listed and never resolved silently.

**Divisional charts:**
- D9 is used only for the livelihood verse, behind the time gate.
- D2 (hora) is used for earning: planet horas, which are stable.
- D10 has no verse here, yet it is still scored (sign up to ±0.15, house ±0.10), labelled convention and gated by time.
- D4 and D60 are not used.

## 4. Catalogue composition (ask 7)

- The per-line scoring is invariant to the catalogue. Tested: reversing the order, adding a copy, or removing a line
  changes no other line's verdict or score.
- **Which line comes first is not invariant.** `tools/catalogue_effect.py` added 5 new Venus-led lines with their own
  baselines. Venus-led first places rose from 12% to 17%.
- The base rate for coming first varies about 17x (science 0.4%, religious 6.7%).
- **Response:**
  - Each line carries its base rate, and the 50-year report says it.
  - The **work planet** (strongest planet for work) is reported. It never reads the catalogue.
  - Planets are now placed by rank: top-planet spread was 1.9x; now about 1.5-1.6x on 1,500 charts (review 3: 1.63x),
    and 2.6x on the tool's 300-chart file (Ketu 5.3%, Mercury 13.7%). So the work planet is less catalogue-bound, not
    neutral across planets.
- The catalogue still contains owner-era lines (apparel_*, astro_tech, accounts). Changing it is an owner decision.

## 5. Birth-time stability and the robust method (ask 8)

`engine/career_robust.py` re-reads the chart at every 5 minutes, and at both ends, across the stated uncertainty. It
reads each time exactly as the report does. It names:
- a first choice only if it is the same at every time;
- otherwise the lines that are "good" at every time, unordered;
- lines that are good only at some times, as "depends on the exact birth time";
- the work planet, when it is stable.

On 150 random charts:

| Uncertainty | First choice stable | No line good at every time | Median lines good at every time |
|---|---|---|---|
| ±5 min | 62% | 7% | 8 |
| ±15 min | 38% | 16% | 5 |
| ±30 min (review 3) | 18% | 29% | 2 |

The work planet is stable at ±15 min in 49% of charts. A line keeps its verdict 67% of the time at ±15 min and 49% at
±30 min. Review 3 reran ±5 and ±15 on another seed and got 67%/5%/7 and 40%/13%/5.

In the Gauquelin file, 69% of local clock times are on the hour, so real-world uncertainty is often ±30 min or more.
The window comes from the intake (`time_uncertainty_min`); both the profession report and the 50-year report now use
it (review 3 found the 50-year report hard-coded ±15; fixed and tested). When the intake gives no window, a time on the
hour defaults to ±30 min and any other time to ±15 (`career_robust.default_window`, a practical default, not a verse).

## 6. The negative empirical result, examined (ask 10)

**What was tested:** actual occupation of eminent people (Gauquelin, 1777-1960, mostly Europe). It was **not** a test
of:
- aptitude (no data);
- career satisfaction (no data);
- financial success (no data).

So predictive validity for those targets is **unknown, not negative**. The occupation test also mixes aptitude with
eminence and social access.

**Design checks, run on the development half only** (`tools/empirical_design_check.py`); the held-out half was not
touched again:
- **Positive control.** Gauquelin's own claim, sports champions with Mars in his plus zones, shows in this file: 25.5%
  vs 22.8% under the year shuffle, z 3.1. So the data can carry a planet-position signal, at least at the resolution
  of about 40 minutes. The sectors are Swiss Ephemeris 'G' sectors, close to but not identical with Gauquelin's. This
  shows the method can detect a known pattern in this file, not that astrology is valid.
- **Power.** People relabelled to a random line from the engine's own top 3: 1% planted gives 23/100 detected; 2% gives
  100/100. Caveat: the null comes from year shuffles, and the held-out result was already 2.9 SD *worse* than that
  null, so the shuffle does not capture every confounder. "2% would be detected" is optimistic.
- **Rounded times.**
  - 69% of local times are on the hour; 83% are on the hour or half hour.
  - Factors gated at ±5 min are noise for those people.
  - Restricted to the 1,146 people with times not on the hour or half hour, the engine is still at chance (z -0.18).
    That subset still includes :15/:45 times, so some of it is rounded too.
- **On the development half the engine is at chance (z -0.36).** The held-out "worse than chance" (z +2.9) did not
  replicate there. This supports reading it as noise or confounding, not an inverse effect.

**Remaining confounders:**
- registry time conventions;
- season of birth by class;
- per-volume sampling;
- the 10-line restriction;
- defence and sports tie.

**Limits of the hypothesis:** the engine claims suitability, not destiny. Eminent people's occupations are a weak proxy
for that.

## 7. Before and after (300 random charts, `tools/audit_metrics.py`)

| Measure | Part 2 end | Part 3 |
|---|---|---|
| Entropy of the first line (max 3.71 for 41 lines) | 3.27 | 3.27 |
| Distinct first lines | 31 | 31 |
| Charts where a functional malefic still gets work fitness ≥ 1 | 10.3% | 4.0% |
| First line unchanged at ±5 / ±15 min | 66% / 46% | 69% / 49% |
| Money goals shown per line | 3 to 8 (5 subsets) | all 10 for every line |
| Lines demoted for a business-model reason when other ways exist | luxury, food, agriculture... | none (tested) |
| "Avoid" share range across lines | 33-43% | 33-43% (apparel_stock highest, a fixed stock line) |

Verdict changes on the fictional sample chart, each traced by review 2:
- manufacturing and mining_energy: okay → good. Rank placement, and no +0.40 lift for Jupiter, moved the line score
  from 0.31 to 0.53 (borderline).
- astro_tech: okay → avoid. Its Jupiter lost the livelihood lift (score -0.5007, borderline). A conflict note appears,
  because Jupiter's livelihood verse names learning.

## 8. Reviews (fresh sessions, given the code and not our conclusions)

**Review 1: accept with notes.** It found:
- the robust method read times on a different scale from the report;
- partnership dropped the stock and capital needs;
- speculation was shown without capital;
- the livelihood lift was still scored;
- property lines still had their own report tables;
- adversarial tests were partly tautological;
- the power test was an upper bound.

All are fixed in e8d882e.

**Review 2: accept with notes.** It confirmed the three verdict changes are intended, not bugs. It found:
- the 50-year report still used the old time check;
- the time grid missed the window's ends;
- the rounded-time count was understated (46%, really 69%), and the "unrounded" subset was mislabelled;
- other blanket lifts lacked a verse;
- some ways of working were mislabelled.

All are fixed. The robust checks remain partly true by construction (noted).

**Review 3: accept with notes.** See section 10.

## 9. Open decisions for the owner

- Whether to keep the Amatyakaraka, KP and D10 lifts (convention, no verse here).
- Whether to recommend by work planet first, with lines as examples, so that the catalogue cannot steer the answer.
- Whether to trim or rebalance the owner-era lines in the catalogue.
- The ±30 min default for on-the-hour times is now in place; the owner may change it.

## 10. Review 3 and commits

**Review 3 (fresh session, given commit 4a26375 and this write-up): accept with notes.** It reproduced the tests, the
audit metrics, section 4 and section 6 figures, and section 5 on a new seed. Its findings and what was done:

| # | Finding | Done |
|---|---|---|
| 1 | 50-year report hard-coded ±15 min, ignoring the intake window | Fixed: `life_path.run` reads `time_uncertainty_min`, same grid as `career_robust`; tested |
| 2 | ±30 min, the realistic case, left out | Added to section 5; robustness verdict lowered; ±30 default for on-the-hour times |
| 3 | Work-planet spread understated | Section 4 now says 1.5-1.6x (1,500 charts) and 2.6x (300 charts) |
| 4 | Goal correlation claim seed-specific; test does not rebuild the table | Section 1 corrected |
| 5 | D10 lift unlabelled; "each +0.2 or less" wrong | D10 reasons now say "no verse in our corpus, convention"; section 0 and 3 corrected |
| 6 | Entropy max wrong | 3.71 for 41 lines |
| 7 | manufacturing "fixed by title" too strong; politics/science choices | Kept: the line's title is "Small manufacturing unit", an owned unit (a factory job is engineering or operations); politics/science/defence/aviation marked as practical choices in `work_model.py` |
| 8 | Current formula untested on held-out data | Added to the predictive-validity verdict |
| 9 | Unrounded subset includes :15/:45; 'G' sectors approximate Gauquelin's | Added to section 6 |

Review 3's own verdicts matched ours except robustness (it judged ours too generous; now lowered) and classical fidelity
("partial", slightly generous). No formula or baseline change was needed: only reason texts, the time window and docs.

**Tests after the fixes:** part 3 31/31, part 2 40/40, rule conditions 87/87, career_fit PASS, career_wealth PASS.
Passing tests do not make the engine complete: see the verdicts in section 0 and the open decisions in section 9.

**Commits** (on main, each `[tt:astro] audit part 3 ...`): ways of working and robust method; review 1 fixes; review 2
fixes and write-up; review 3 notes.
