# Audit: profession, career suitability and wealth (2026-12-19)

Scope: `engine/career_fit.py`, `engine/life_path.py`, `profession-report/run.py` and `money_map.py`, and the parts of
`engine/analysis.py`, `notes_layer.py` and `kp.py` they lean on. Started from the assumption that none of the existing
rules, weights or conclusions was correct. No real person's chart is used in code, tests or this file.

**Headline.** The engine is now internally consistent, neutral by construction, explicit about birth-time
sensitivity, and it separates earning from keeping money. It is **not** shown to predict careers or wealth: on
public data (see 6) it does not pick out real professions better than chance. Use it as a structured, sourced,
traditional reading for reflection, never as a forecast or a ranking of someone's best job.

## 1. Problems found and their root causes

| # | Problem | Evidence (before) | Root cause |
|---|---|---|---|
| P1 | Planets that are functional malefics for the lagna were rated top for work | 85% of 300 random charts had a BPHS-34 malefic with work fitness >= 1.0; on average 2.3 lines per chart were "good" while led by a functional malefic (e.g. Venus, malefic for the sample lagna, at +1.49) | Lordship was read only as "what the owned houses mean for work"; BPHS 34 functional nature was never used, so the two classical readings disagreed silently |
| P2 | Dignity counted twice | exalted/own +0.3-0.4 added on top of Shadbala | Shadbala already contains uchcha and saptavargaja bala |
| P3 | Combustion counted twice (life_path) | -0.15 on top of the strength cut | `analysis` already multiplies S by 0.6 for combustion |
| P4 | Built-in preference for some planets and lines | mean work fitness Mars 1.14, Saturn 1.12 vs Rahu 0.62, Ketu 0.63, Moon 0.77; one-planet "luxury goods" topped 23% of charts; 10 of 25 lines (including the node-led tech/travel lines) never topped | Asymmetric placement bonuses (malefics +0.4 in 3/6/11, others +0.3), nodes at half lordship, hand-tuned shares (one line 100% Venus) and absolute thresholds (1.2 / 0.5) |
| P5 | Catalogue tailored and narrow | 25 lines, mostly apparel, GST/accounts, property, AI services, astrology-tech; no medicine, law, defence, sports, arts, media, science, religion, banking, management | Built from one client's history; per-line planet shares tuned by hand |
| P6 | "Uncancelled debilitation" gate almost never fired | 224 of 235 debilitated planets (95%) had at least one neecha-bhanga condition | One condition (e.g. sign lord in a kendra from lagna OR Moon) was treated as full cancellation |
| P7 | Birth-time-sensitive factors decided verdicts | D10 houses (the D10 lagna changes sign about every 12 minutes) and KP cusp links were scored; top choice changed at +-5 min in 27% of charts | No stability check |
| P8 | No wealth model | only lists of inflow/outflow channels | Earning, keeping, debt, shocks and assets were never separated |
| P9 | Job vs business read from the running dasha | "6th-lord mahadasha => job" | Timing layers have not beaten chance on public data (data/public/README.md); the 7th-lord partner rule also ignored neecha bhanga |
| P10 | House rules, intake facts and modern mappings looked like astrology | "never" (speculation/lending) and "not now" (debt) shown as chart verdicts | No layer labels |
| P11 | life_path mixed numerology into jyotish fitness and used invented practical priors | +0.05 per numerology number; capital/regularity/scale/age priors with no source | Not separated or labelled |
| P12 | Tests checked only self-consistency | one test file, rules A-D only | No neutrality, sensitivity, citation or regression tests |
| P13 | No empirical check of profession choice | public Gauquelin data (with occupations) already in the repo | Never run |

Reviewers' earlier note (reviews/career_blind_result_2026-12-19.md) found P1 (Mars +0.70 though a Libra malefic),
the work_mode neecha-bhanga gap (P9), D10 time sensitivity (P7) and the tailored look of the WORK list (P5). All confirmed.

## 2. Corrections implemented

**career_fit.py (rebuilt, same output keys so the kundli and profession reports keep working)**
- Lordship read once: mean of the work reading of owned houses and BPHS-34 functional nature. If they point opposite
  ways the planet is `contested` and cannot carry a "good" line alone (P1).
- Dignity only through six-fold strength (S); uncancelled debilitation stays as a gate. Cancellation needs 2+
  neecha-bhanga conditions (`NB_MIN`, an interpretation, stated as such) (P2, P6).
- Symmetric placement bonus (+0.3 in kendra, trikona, 11th; malefics also +0.3 in 3/6) (P4).
- Birth-time gate: D10 sign/house, KP links, livelihood planet (Brihat Jataka 10.1-3) and Amatyakaraka are used only when
  identical at -5, 0 and +5 minutes; dropped factors are listed. Lagna change in the window is reported. Every line
  carries `time_stable` (verdict same at both ends) (P7).
- Neutral ranking: each planet's fitness is turned into z against 3,000 random charts and each line's score is
  standardised against its own spread (`rules/career_baseline.json`, `tools/career_baseline.py`). Verdicts use the
  relative score (`rel`): good >= +0.5, avoid < -0.5 (P4).
- Catalogue: 41 lines, each with `function`, `industry` and `basis` (classical karakatva vs our modern mapping); planet
  shares follow one rank scheme (0.6/0.4, 0.5/0.3/0.2) (P5).
- `layer` on every line: chart / policy (never) / practical (not now) (P10).
- `work_structure`: employment, own practice, partnership and own-capital business, each from its own sourced evidence
  (Brihat Jataka 23.17 as classical; BPHS 18.4-5, 18.16, 21.22 and Uttara Kalamrita 4.10-11 as interpretation), plus the wealth reading for the
  capital test; ordered by place among random charts; time-checked (P9).

**wealth.py (new)**: seven separate readings, never summed into one number: earning, surplus after normal outflow,
protection from shocks, debt creation, debt recovery, retention, assets. Every item cites a text in our corpus
(tests check each ref exists) or is labelled `interpretation` / `classical-gen`. Each fact sits in one dimension only,
except a planet that rules two money houses (see round 3).
Contradictory texts are shown side by side (12th lord in 6/8: Uttara Kalamrita 4.22 says viparita gain,
BPHS 23.5-6 says trouble from expenses). Each dimension gets a band, a place among random charts, and a +-5 min check.
Amounts (income, costs, tax, obligations, shocks, returns) are always "unknown" (P8).

**life_path.py**: combustion no longer subtracted twice; KP facts only when stable at +-5 min; numerology off by
default (`profile["numerology"]`); output states that PROF's practical numbers are unvalidated priors and that the 15
kinds of work are a shortlist (P3, P11).

**profession-report/run.py**: the pack now carries `wealth` and the structure reading.

**Round 2, after the second independent review (formula 2026-12-19.4, wealth 2026-12-19.3)**
- Work capacity is pure strength: Shadbala ratio x combustion (not Venus/Saturn, Uttara Kalamrita 4.15) x marana
  karaka sthana x pushkara x cancellation (upward only, 2+ conditions). `analysis.S` was not used because it divides
  strength for a functional malefic whose debilitation is cancelled and its relation factors depend on F.
- Livelihood follows Brihat Jataka 10.1-3: the 10th is counted from the strongest of lagna, Moon and Sun; planets in that
  10th also count; the navamsa lord of its lord gives the kind of work.
- Lines with the same planet mix (e.g. defence/sports, teaching/banking) are declared as `same_planets_as`: the chart
  cannot tell them apart, and the report must say so instead of picking one by list order.
- Wealth rules re-checked against their verses. A rule keeps the `classical` label only when the verse's own
  conditions hold (dhana 2-11 only as exchange or together in a kendra/trikona, BPHS 13.4; 11th lord in 6/8/12 only
  with a malefic, BPHS 22.11; viparita only when the lord is free of other planets and in the houses the verse names,
  Uttara Kalamrita 4.22; BPHS 13.5 needs Jupiter AND Venus or the 11th lord in a trine; Jataka Parijata 10.56 is one
  joint 10-11-12-lagna condition). Otherwise the item is `interpretation`. Verses about the spouse (BPHS 18) used for
  business partners, a dated loss (BPHS 17.26) and the Bhrigu 4th-lord verse are now `interpretation`. The 4th lord in
  the 3rd is shown as a contested pair (Uttara Kalamrita 4.11 good vs Bhrigu bad).
- Each item names its chart `fact`; a fact is read in one dimension only (12th lord -> surplus, 8th lord -> protection,
  6th lord -> debt). Tests key uniqueness on the fact, not the item id.
- "Earning vs keeping" and the own-capital test use each dimension's place among random charts, not absolute bands
  (the earning rules fire far more often than the asset rules). Before: 125 vs 23 of 300 charts one way; after round 2: 62 vs 73 (after round 3: 80 vs 59, see section 3).
- life_path now uses fitness centred on each planet's random-chart mean.

**Round 3, after the third independent review (formula 2026-12-19.5, wealth 2026-12-19.4)**
- A planet that rules two money houses (e.g. Jupiter as 8th and 11th lord for Taurus) has its placement read once per
  house it rules, as BPHS 34 judges a planet by every house it owns. This is deliberate, not hidden: such items carry
  `dual_lord`, and a test fails if one placement speaks in two dimensions without it.
- Four more labels corrected: `debt.dhana_spoiled` (Uttara Kalamrita 4.28 dates debts to periods and asks for strong
  lords) and `ast.4th_links` (BPHS 15.10-14 speaks of vehicles) are now `interpretation` with weight 1;
  `surp.l11_l12` is classical only for conjunction or mutual aspect, not sign exchange; a 4th lord exalted or own sign
  but in 6/8/12 is now a contested pair (Uttara Kalamrita 4.11 vs 4.10) instead of silently counting as good.
- 11th lord in the 12th scored negative now carries a `conflict` note: Bhavartha Ratnakara 13.13 reads it as good.
- `st.l1_strong` (interpretation) weight 2 -> 1; structure lists `employment` as one-sided (only supporting rules).
- Births beyond 66 degrees latitude are refused with a clear message (Placidus-based Shadbala and KP are undefined
  there) instead of crashing inside swisseph.
- "Earning vs keeping" says "not judged" when no rule applies, instead of wrongly blaming a missing baseline.
- Tests: rules A-D now report failures instead of always passing; a missing snapshot fails; new checks for dual-lord
  labelling, the round-3 verse conditions and polar refusal. `tools/audit_metrics.py` reproduces section 3.

## 3. Before and after (300 random charts from `tools/audit_metrics.py`, births from random.Random(0..299); rerun after round 3)

"Before" is the pre-audit engine with only the life_path pre-1960 crash patched. Rows from other sources: planet
fitness spread and flat chart from `tests/test_career_wealth.py`; life_path from a 16/48-chart run of `life_path.run`.

| Measure | Before | After |
|---|---|---|
| Charts with a BPHS-34 malefic at work fitness >= 1.0 | 85% | 10.3% |
| "Good" lines per chart led by a functional malefic | 2.34 | 0.38 |
| Spread of top line (entropy / max, in nats) | 2.24 / 3.22 (15 of 25 lines topped at least once) | 3.25 / 3.71 (30 of 41 lines topped at least once in 300 charts) |
| Mean planet fitness, max - min | 0.52 (Mars 1.14 vs Rahu 0.62) | z: all within +-0.25 of 0 |
| Flat chart (all planets equal): lines tied | yes | yes (within 0.05) |
| Top line unchanged at +-5 min / +-15 min | 73% / 57% | 68% / 47% |
| Top-3 set unchanged at +-5 min / +-15 min | 57% / 35% | 48% / 32% (worse: more lines now compete closely, so the top 3 reshuffle more) |
| Verdict mix (good / okay / avoid / never) | 22 / 56 / 14 / 8 % | 23 / 38 / 34 / 5 % |
| Earning stronger than keeping / the reverse / same way / not judged | no such reading | 80 / 59 / 158 / 3 (round 1 had 125 / 23: a tilt, fixed in round 2) |
| Wealth dimensions | none | 7, each sourced, banded, time-checked |
| life_path winner on random charts (prior bias) | 16 charts: creative 5, teaching 4, property 4 (13 of 16 in 3 of 15 paths) | 48 charts: teaching 15, creative 14, property 8 (37 of 48 in 3 of 15 paths): NOT fixed, see section 8 |

Neutrality here is an assumption we chose, not a finding: before the chart is read, every planet and every line is
given an equal chance (a uniform prior). Tests of "mean near 0" check that this is implemented, not that it is true.
The absolute classical reading stays visible next to the relative one (`score` and `fit` beside `rel` and `z`; wealth
`ratings` beside `relative`).

The top line still moves with birth time in about 3 charts in 10, because lordship itself changes when the lagna is near
a sign edge. That is a property of the chart, not a bug; the engine now says so instead of hiding it.

## 4. Tests

`tests/test_career_wealth.py` (160 seeded random charts, about 20 s): reproducibility; baseline current; fixed share
scheme; catalogue coverage; neutrality (planet z and line means near 0, no line tops more than 4x its share, every line
can be good, flat chart ties); monotonicity (raising one planet raises exactly the lines that use it); rules A-D;
debt flag moves only capital lines; dropped time-unstable factors are not scored; lagna change reported; one fact per
dimension; every cited ref exists in `rules/corpus`; valid layers; earning and retention not the same measure
(|r| < 0.6) and both "earns more than keeps" and the reverse occur; every dimension varies; relative bands not
lopsided; contradictory texts both shown; two rules re-derived independently from raw positions; structure modes
balanced; regression snapshot of a fictional chart (`tests/data/career_wealth_snapshot.json`). Round 2 added: one chart
fact read in one dimension (keyed on `fact`); `classical` only where the verse's conditions hold (checked on every
chart); capacity unchanged when functional nature is flipped; twin lines declared; reuse of the wealth reading in the
structure test labelled.
`tests/test_career_fit.py` (old) still passes. Results: 66 of 66 checks pass in `test_career_wealth.py`; `test_career_fit.py` passes.

Pre-existing failures, same on the code before this audit (not caused by it): `test_engine.py` (needs astropy/de421),
`test_remedy_bank.py` (7 unregistered remedy tables), `test_remedy_conflicts_f.py`.

## 5. Independent review

Each round used a separate reviewer with fresh context, given the code and the test output, not our conclusions.

**Round 1: REVISE (9 objections).** Main points: (a) wealth items read the same chart fact in two dimensions (double
count); (b) several items labelled `classical` did not meet the verse's own conditions; (c) capacity still leaked
functional nature (F) through `analysis.S`; (d) "earning above keeping" fired in 125 of 300 charts against 23 the other
way, a built-in tilt; (e) lines with identical planet mixes looked like separate findings; (f) structure reused the
wealth reading silently; (g) life_path still added combustion twice and ran KP facts that flip within minutes; (h)
numerology fed career scores by default; (i) neutrality tests only proved the uniform prior was implemented.
Resolution: all nine accepted. `fact` keys with a one-fact-per-dimension test; verse-condition checks run on every
chart; capacity now pure strength (test flips F and checks capacity is unchanged); contrast measured on relative
placement (62 / 73 after round 2); `TWINS` declared; structure items carry `fact: wealth:<dim>`; combustion double count and
unstable KP facts removed; numerology off unless asked; (i) stated in section 3 as an assumption.

**Round 2: REVISE.** Main points: the 2nd-11th dhana yoga fired as classical on a mere aspect; trikona dhana fired
with only one trikona lord; weak 8th lord and weak 6th lord carried `classical` without a verse; Aries lagna read
Mars as 10th and 11th lord twice; 6th lord in the 1st counted as debt and also as a self-link; empty debt evidence was
shown as "Low" (false reassurance); structure "lead" picked a mode with negative net; the fidelity test could not see
some of these; the kundli Phal page still gave dasha-based "job or business" advice; the partner caution could list
the 7th lord as afflicting itself; the baseline was not checked against the wealth version; the livelihood rule's
"strongest of lagna, Moon, Sun" is a commentary choice. The reviewer also said the Uttara Kalamrita 4.15 citation
(Venus and Saturn keep strength when combust) was wrong.
Resolution: all accepted except the citation, which is in our corpus as Uttara Kalamrita 4.15 (also Saravali 40.10)
and stays. Dhana classical only for literal 2-11 exchange of houses or both lords together in a good house; trikona
classical only when both 5th and 9th lords join; weak-lord items relabelled `interpretation`; Aries reads the 11th once;
6th lord in 1st/2nd/11th excluded; no debt evidence now reads "No indication"; lead only when net > 0 (15 of 160
charts have none); new fidelity checks; Phal page now uses the structure reader and says "no clear preference" when
there is none; partner caution names only other planets; baseline requires both versions to match; the livelihood
choice is noted in the code as commentary.

**Round 3:** REVISE. Main points: a planet ruling two money houses is read in two dimensions; four labels did not meet their
verses (UK 4.28, BR 13.13, BPHS 15.10-14, UK 4.11 vs 4.10); tests could pass while broken (rules A-D, snapshot,
citation by ref string only); crash at polar latitudes; a wrong "baseline missing" message; section 3 not reproducible;
absolute bands lopsided; one-sided employment mode and an interpretation at weight 2. Citations checked as correct:
BPHS 13.3-13.5, 22.2, 22.11, JP 10.56, BR 2.5, 13.9, UK 4.22. Resolution: all fixed as listed under "Round 3" in
section 2, except the dual-lord reading, which we keep as classical practice and now label (`dual_lord`), and corpus
citation ids and lopsided bands, which stay as stated limitations (section 8).

**Round 4: ACCEPT WITH NOTES.** The reviewer accepted the dual-lord position as defensible and honestly documented,
confirmed the four relabels, the stricter tests (66 pass), the polar refusal and the section 3 numbers, and found no
new bug. Notes, all resolved: fill the "before" top-3 stability (it got worse: 57/35% -> 48/32%, now stated); 10, not
7, of 25 old lines never topped; name the source of rows not made by `audit_metrics.py`; tag `dual_lord` only when one
placement really appears in two dimensions; the polar check now sits in `analyse()` so the kundli report is covered
too; the "lead with relative" rule is stated as not yet enforced.

## 6. Empirical check (public data)

`tools/profession_empirical.py`: 10 occupation groups in the Open Gauquelin Database mapped (before looking) to 10
career_fit lines (sports, defence_police, medicine, politics, visual_arts, performing_arts, science, writing_media,
religious, management). For each person: the rank of their true line among the 10 (5.5 = chance). Null: occupations
shuffled among people born in the same year, 200 times.

Result (formula 2026-12-19.4, rerun after round 2 with identical numbers; +-5 min gate, 19,961 people; `data/public/profession_results.json`; round 1 in brackets):

| | Value |
|---|---|
| Mean rank of the true line | 5.347 (5.352) |
| Shuffled within birth year (200 runs) | 5.308 +- 0.020 (5.317 +- 0.021) |
| z | +1.95 (+1.68): slightly *worse* than chance, not significant |
| Per line, top-3 rate vs shuffled | 8 of 9 lines within +-1.9 z; performing arts -2.2 (worse than chance; about 0.5 such results are expected from 9 tests). No line better than chance |

Catholic priests (881) carry no UT time or coordinates in the file, so the religious line had no test group.
**Conclusion: on this data the engine's profession ranking carries no detectable information about real
professions.** This matches the earlier timing tests (data/public/README.md). It does not prove astrology wrong
everywhere; it means no accuracy claim can be made for this engine.

## 7. Separation of layers

| Layer | What it is | Where |
|---|---|---|
| classical | a rule in a text we hold; `ref` checked against `rules/corpus` | wealth.py, structure evidence |
| classical-gen | a general classical principle whose verse is not in our corpus yet | marked, no ref |
| interpretation | our reading of a classical significance for modern money or jobs (e.g. "6th = debts touching the 2nd") | marked |
| modern | job-to-planet mapping not in the texts (e.g. software = Mercury/Ketu/Rahu) | `basis` on each line |
| practical | from the intake, not the chart (debt now) | `layer: practical` |
| policy | house rules (no speculation/lending advice) | `layer: policy` |
| empirical | tested on outcome data | only section 6; no rule has passed |

## 8. Remaining limitations and open disagreements

- **No predictive validity shown.** Nothing here may be sold or presented as a prediction of career success or wealth.
- Profession yogas from Saravali, Jataka Parijata 15 and Phaladeepika 5 (specific multi-planet combinations) are not
  encoded one by one; the catalogue reads planets, not combinations. Divisional D2 (hora) and D4 are not used.
- Weights inside career_fit (0.3 placement, 0.5 x strength, 0.4 livelihood, 0.2 KP/AmK) remain expert priors. They are
  now neutral across planets and lines, but not validated. The wealth bands use whole-number weights (1 minor, 2 major)
  and a cut of 2: also a convention.
- `NB_MIN = 2` (neecha bhanga) is our interpretation; texts differ on which conditions suffice.
- Contested lordship (work reading vs BPHS 34) is averaged and flagged rather than resolved; schools disagree.
- **life_path still favours the same three paths on random charts** (teaching, creative, property win 37 of 48).
  Centring planet fitness did not change this, so the pull comes from PROF's practical priors (long working-age
  windows, growth ceiling, regularity), which are unvalidated and the same for every chart. Its 15-way shortlist is
  also a fixed list, not the catalogue. Until PROF is rebuilt from the 41-line catalogue with sourced practical data,
  a life_path "winner" must not be read as chart-derived; compare paths with `career_fit` instead. Left open on purpose:
  rebuilding PROF changes the 50-year product and is the owner's call.
- money_map.py still lists channels from houses; it now has the wealth reading beside it in the pack but does not use it.
- The random-chart baseline uses births 1940-2010; clients born far outside that range get a slightly different reference.
- **Citations point at a ref string, not a unique verse id.** About 1,100 refs in the corpus are shared by more than
  one entry, and some refs are offset from entry ids. The test checks that a ref exists, not that the verse says what
  the rule claims; the verse match was checked by hand by reviewers (BPHS 13.3-13.5, 22.2, 22.11, JP 10.56, BR 2.5,
  13.9, UK 4.22 confirmed). Giving every corpus entry a unique id is corpus-wide work, left open.
- The verse-condition test covers about a dozen of the ~25 classical rules; the rest rely on review.
- **Absolute wealth bands are lopsided** (earning "Strong" in about half of charts, protection "Strong" in 1-2%),
  because some verses fire far more often than others. Any report must lead with `relative` (place among random
  charts), with the band as detail. This is not yet enforced in the profession pack, which carries both; the Phal page
  uses only the structure reading.
- One placement of a planet ruling two money houses speaks in two dimensions (labelled `dual_lord`). Reviewer round 3
  called this double counting; we keep it because each lordship carries its own house's results, but it does create
  some correlation between dimensions for those lagnas (e.g. Leo and Aquarius: earning and retention).
- Births beyond 66 degrees latitude are refused with a clear message (Placidus undefined) in `analyse()` and so in
  every report built on it; other modules that call swisseph directly (daily.py, kp.py) are unchanged.
- The Gauquelin sample is mostly European notables born before 1950; a null result there does not prove a null
  everywhere, and a positive result would not transfer automatically.

## 9. Reliability and readiness

- **Internally consistent and reproducible:** same input gives the same output; versions are checked against the
  baseline; 66 automated checks, a regression snapshot and four kundli-report gates pass.
- **Neutral by construction:** no planet, line or work mode is favoured before the chart is read (a stated assumption,
  measured on random charts). life_path is the exception and is flagged.
- **Traceable:** every wealth and structure item names its text or says it is our interpretation; contested verses
  are shown side by side.
- **Not predictive:** on 19,961 public births the career ranking did no better than chance (z +1.95), and the wealth
  rules have never been tested against real money outcomes.
- **Readiness:** fit to use as a transparent traditional reading (what the texts say about this chart, with sources and
  doubts shown). Not fit to present as a forecast of career success, income or wealth. The top career line changes
  with a 5-minute birth-time error in about 1 chart in 3, so unverified birth times must be flagged to the client.
