# Role assessment: fit and wealth by role (19 Dec 2026)

Request: Ashish, 19 Dec 2026 22:19 IST. Engine version `role_assessment 2026-12-19.ra1`.
Commits: daf4f48 (build), 97b2fcc (review fixes), then the recheck fixes in the release commit.

## 1. Changed files
- `astro-engine/engine/role_assessment.py` (new). It holds:
  - the coverage rule and fit levels
  - 15 suitability aspects and 12 wealth dimensions
  - working arrangements and their exposure
  - timing and sensitivity
  - the comparison
- `astro-engine/tests/test_role_assessment.py` (new): 366 checks.
- `profession-report/role_report.py` (new): the readable comparison (Markdown), plus a CLI. Output may not be written inside the repo.
- `profession-report/run.py`: the pack now carries `role_assessment`, and each band carries `fit_level`. It also writes `<out>_roles.md`.
- `astro-engine/engine/career_robust.py`: the "robust" text no longer names occupations read on fewer than half their essential duties as supported. They are listed as "judgement withheld".

## 2. Commands and actual results (19 Dec 2026)

| command (from astro-engine/) | result |
|---|---|
| `python3 tests/test_role_assessment.py` | 366/366 passed |
| `python3 tests/test_evidence_p6.py` | 56 of 56 pass |
| `python3 tests/test_work_ontology_p5.py` | 46 of 46 pass |
| `python3 tests/test_work_profile.py` | 38 of 38 pass |
| `python3 tests/test_career_fit.py` | PASS |
| `python3 tests/test_career_part2.py` | 40 of 40 pass |
| `python3 tests/test_career_part3.py` | 30 of 30 pass |
| `python3 tests/test_career_wealth.py` | PASS |
| `python3 tests/test_rule_conditions.py` | 87 of 87 pass |
| `python3 ../profession-report/run.py --date 1990-03-15 --time 10:20 --lat 26.91 --lon 75.79 --tz 5.5 --today 2026-12-19 --out /tmp/ra/pack.json` | the pack and `pack_roles.md` were written, with all 212 roles assessed (58 s) |

The existing suites ran before the review fixes. The fixes touched only `role_assessment.py`, `role_report.py` and the new test, which no other suite imports. The reviewer re-ran `test_career_part3` and `test_work_profile` after the fixes, and both passed.

## 3. The design in brief
- **A role is its essential duties.**
  - Duties come from the catalogue core, or from a description of a role that is not in the catalogue.
  - Each duty is in one state: favourable, neutral, adverse, conflicting (evidence both ways) or unknown (no planet reads it, or the text was not matched).
  - Unknown duties are counted, never scored.
- **Coverage rule, fixed before any result was looked at:**
  - under half of the essential duties read: withheld;
  - "supported" needs every duty read, no duty split, and a verdict that holds over birth time and the alternative readings;
  - otherwise the most a role can get is "conditionally supported".
  - A positive level needs at least one favourable essential duty. A negative level needs at least one adverse duty.
  - Subjects and environments never stand in for a duty.
- **Levels:** supported, conditionally supported, neutral, conflicting, not supported, withheld, excluded by policy.
  - "Absent" is separate: the role is not in the catalogue, it is not assessed, and no neighbouring role is substituted.
  - "Confidence in the reading" is high, medium or low by a stated rule. It is not a number.
- **Wealth: 12 dimensions.** Each `wealth.py` item maps to exactly one dimension.
  - Income continuity, appreciation and accessibility have no verse, so they stay Unknown.
  - Sustainability is read only as which dimensions hold over the window.
  - Outflow (12th) and unexpected loss (8th, under leakage) are kept apart.
  - The chart-wide reading is shown once. It is never used as comparative evidence.
  - Role-specific chart evidence exists only for earning: the gain verses whose domain is one of the role's duties.
  - Arrangement exposure is a practical business fact. Examples: stock and credit mean debt and leakage exposure; capital means capital intensity; online means digital; cross-border means international.
- **Interactions:** a planet that supports earning but also appears in adverse outflow, leakage, debt or retention evidence. The limits of how planets are read are stated in the report.
- **Timing:**
  - Vimshottari maha and antar periods for 20 years. Each lord is linked to the wealth dimensions and the roles' essential duties it takes part in.
  - The natal reading never changes with the period.
  - Period end dates are recomputed at ± the birth-time window, and the shift is reported. The order of periods is reported too when it changes.
- **Trace for each wealth item:** chart fact, rule (reference and corpus ids), layer, our mapping, inference, weight, planets, limitation.
- **Never shown:** an amount, a salary, a surplus, a return, a guarantee, budgeting advice, or a ranking by score.

## 4. Before and after (fictional chart 1990-03-15 10:20, 26.91 N 75.79 E; reading date 19 Dec 2026)

**Before** (the `profession_compare` and bands of the previous pack):
- Each line had a verdict (good, okay, avoid), whatever share of its duties could be read.
- Every line carried the same 11 money ratings:
  - earning: Weak
  - surplus, protection, debt creation, debt recovery: No indication
  - retention: Strong
  - asset creation: Strong
  - preservation: Mixed
  - assets: Strong
  - appreciation and access: Unknown
- The old text admitted this ("Every money goal is the same chart reading for every line"), but it still showed the ratings per line.

**After** (`/tmp/ra/pack_roles.md`, `/tmp/ra/after.md`):

| role | before | after | why |
|---|---|---|---|
| Software development | good (2 of 4 read) | conflicting | one essential duty for, one against |
| Wholesale trader | good (1 of 4 read) | withheld | under half the essential duties read |
| Priest / religious officiant | okay | neutral | no duty favourable; one adverse, one split |
| Physician | avoid | not supported, low confidence | one duty adverse, two split, two unknown |
| Prompt engineer (described by its duties) | could not be assessed | conditionally supported, medium | 2 of 3 duties favourable; "negotiate with clients" was ambiguous (business development or service orientation), so it stays unknown |
| nonexistent_role | silently missing | absent, with a note | no listed role substituted |

Across all 212 catalogue roles:
- Before: good 73, okay 91, avoid 32, not assessable 14, never 2.
- After:
  - withheld 86
  - neutral 59
  - conditionally supported 35
  - not supported 17
  - conflicting 13
  - excluded by policy 2
  - supported 0
- 24 roles that were "good" are now withheld, because they are read on fewer than half their duties.
- 8 roles that were "good" are now neutral, because their "good" rested on subjects or environments.

Wealth:
- Only earning capacity differs between roles, through gain verses.
- On the other 11 dimensions the comparison says "no role-specific chart evidence separates these roles", and it withholds a difference.
- Two old labels changed meaning, so the wording is corrected:
  - the old "surplus" items are now "retention" (what remains after ordinary life);
  - the old "retention" items (2nd house, building up) are now "accumulation".
- So on this chart, "retention: Strong" in the old pack reads now as "accumulation: Strong (conflicting evidence)" and "retention: No indication".
- 17 trade-offs are stated, where a gain verse names a role's domain but its owned arrangements carry capital, debt and leakage exposure.

## 5. Requirement by requirement

| # | requirement | status | where |
|---|---|---|---|
| 1 | Fit, earning, retention, protection and growth, compared against all goals together; not tuned to a person | met | `assess`, `compare`; no person-specific values in the code |
| 2 | Coverage: gaps; industry, duties, environment, earning mechanism and exposure kept separate; new roles by duties; ambiguous and missing matches shown; no substitution; absent ≠ adverse | met. Industry is recorded but never changes a verdict | `describe_role`, `match_duty`, `resolve`; tests c2, r4, r5 |
| 3 | 15 suitability aspects; essential duties; assessed vs unknown; effect of missing evidence | met. Longevity and recognition are Unknown, because the engine has no characteristic for them | `SUIT`, `fit` |
| 4 | 12 dimensions; chart-wide kept apart from role-specific; difference withheld when no basis; symbolic, not financial; no budgeting advice | met. Role-specific evidence exists only for earning | `chart_wide`, `compare`; tests c3, c7 |
| 5 | Interactions; earning vs loss on the same evidence; exposure by arrangement; domestic/international, physical/digital, capital | partly met. No cancellation logic in this module; planets are read from item text (limit stated) | `exposure`, `interactions` |
| 6 | Natal vs periods; birth-time and interpretive sensitivity; repeated runs measure sensitivity | met for fit, wealth bands and period dates. A period changes no natal verdict | `timing`, `sensitivity`; tests c6, r3, r7 |
| 7 | Coverage rule set first; no strong result from side traits; unknown, conflicting and neutral kept apart; trace; no duplicates or invented weights; ties allowed | met for wealth. Fit duties show state and planets, but not the full rule trace | `MIN_COVERAGE`, `CONFIDENCE_RULE`; tests c1, c5, r1 |
| 8 | Readable comparison and the 7 acceptance tests | met | `role_report.py`; tests c1 to c7 |
| 9 | Independent review | done: conditional pass, then fixes, then a recheck that gave a conditional pass on wording only; those wording fixes are made and tested | section 7 |

## 6. Unresolved limitations
- **Predictive validity is not established.** On a held-out Gauquelin test, career ranking did no better than chance. Wealth has never been tested.
- **No role-specific evidence beyond earning.** No verse in the corpus ties retention, debt, leakage and the other dimensions to an occupation. Those differences come only from arrangement exposure, which is a business fact, not astrology.
- **No cancellation logic.** This module carries no cancellation or exception logic of its own beyond what `wealth.py` and `profession_combos` already apply.
- **Planets in interactions and timing are read from each item's text.** One item in nine names no planet on the sample chart. A class rule (hora) links every planet it lists.
- **Duty matching is crude.** Free-text duties match by word overlap, needing at least half the words. Near-duplicate wordings count separately, and word matches are listed for the reader to check.
- **Fit traces are shorter than wealth traces.** Duties show state and planets, not the rule chain behind each trait (that lives in `work_profile`).
- **Constants not tied to any source:** 20 years of periods and at most 60 periods.
- **Small-print wording from `wealth.py`** ("2th lord") is unchanged.

## 7. Independent verification
- **Reviewer 1** (separate sonnet agent, given the requirements and code, no preferred verdict): CONDITIONAL PASS. It found 4 material defects and 2 moderate ones:
  1. The fit level could rest on subjects or environments, with no favourable duty. Reproduced on seeded chart 2/101.
  2. The sensitivity line said "nothing changes" when no check had been run.
  3. Period dates did not reflect the birth-time window.
  4. Two custom roles with the same name: one was dropped silently.
  5. Text matches of duties were hidden.
  6. The planet-from-text limit was not stated.
- All six were fixed (97b2fcc) and given their own tests.
- **Reviewer 2** (a separate agent, recheck): all six fixes confirmed by its own reproductions. Across 12 seeded charts × 4 roles, no invariant failed and nothing regressed. CONDITIONAL PASS, for wording only:
  - a "9999 days" sentinel showed in the text;
  - same-name roles were hard to tell apart in headings;
  - names differing only in case were treated as different roles;
  - model keys were case-sensitive.
- These were fixed and tested (r7, r8; 366/366). No third review was run on those wording fixes. They are verified by tests only.
- **Independently verified:** yes for the design and the six material fixes. The final wording fixes have self-checks only.

## 8. Release recommendation
- Release the role assessment into the profession pack as the source of fit levels and the wealth comparison.
- Evidence:
  - 366/366 new checks pass, and the 8 existing suites pass.
  - Two independent reviews were done. The verdict-level defects are closed and the second reviewer confirmed it.
  - On every chart tried, no role reaches a positive level without a favourable essential duty.
- It is a symbolic reading with no tested predictive validity. Present it as such.
- No change to planetary rules was made.
