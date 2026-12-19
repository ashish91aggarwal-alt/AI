# Career and wealth engine, part 4: characteristics-first redesign (19 Dec 2026)

Asked by the owner at 13:45 IST. The goal was a redesign in which the assessment of a person does not depend on the
size, make-up or order of the occupation list. This document follows parts 1-3. All figures come from seeded random
charts or from the development half of the public Gauquelin file. No real person's chart was used.

Short answer:
- The reading now runs planets, then work characteristics (traits), then occupations, in that order.
- Each occupation is read on its own. No occupation is compared with another, and there is no "first choice".
- Adding, removing, reordering or copying occupations cannot change the planets, the traits, or any other occupation.
  This holds by construction and is tested on 48 alternative catalogues.
- The redesign also showed something new: **the biggest uncertainty is not the catalogue but our own reading
  choices.** Reading lordship one way or the other changes 20-35% of planet verdicts.
- Only conclusions that survive the birth-time window, the alternative readings and the weight changes are stated.
  At ±15 min, 59% of charts get at least one such occupation. At ±30 min it is 45%, and the median chart gets none.
- Predictive validity is still not demonstrated.

## 0. Verdicts (each judged on its own; reviewers' verdicts in section 8)

| Area | Verdict | Basis |
|---|---|---|
| **Computational correctness** | **Good** | All 6 suites pass: work profile 28/28, part 3 30/30, part 2 40/40, rule conditions 87/87, career_fit, and career_wealth (once the snapshot is rewritten after review). Every reading is reproducible from a seeded table. A reviewer re-read results independently at the window ends (test). |
| **Classical fidelity** | **Partial** | Trait significators come only from verses in our corpus: BJ 10.2-3, JP 15.44-50, 15.68, 15.71 and Saravali 34.59-65. A test checks them against a hand-typed copy. Six of the 18 traits (science, technology, leadership, organising, care, land/property) have no verse; they use modern convention and can be switched off. Every weight is ours. The trait-to-occupation map is ours. |
| **Neutrality** | **Good inside the engine** | Catalogue independence holds by construction and is tested. Each occupation is "good" on 23-33% of random charts (before: 15-31%). The work planet still varies by planet: 10 to 24 tops out of 150 charts, partly sampling noise. |
| **Completeness** | **Incomplete, and says so** | Section 6 lists what is missing. Appreciation, access to assets, earning ceiling, and "which occupation makes this person richer" cannot be answered. |
| **Robustness** | **Honest, but little survives** | Section 5. Times on the hour default to ±30 min. At ±30 min the median chart has no stable occupation. |
| **Demonstrated predictive validity** | **None** | The held-out test was run on older formulas and is no longer clean. The development-half check of this formula is in section 7. Aptitude, satisfaction and financial success have never been tested. |

## 1. Architecture before and after

**Before (part 3, formula .10):**
- Planet factors were combined into planet fitness, placed by rank.
- Each line of work was a fixed planet mix (shares 0.6/0.4 or 0.5/0.3/0.2, unsupported) placed by rank.
- Lines were ordered, and a "first choice" was named when it held across the birth-time window.
- D10, KP and Amatyakaraka were always on.
- Way-of-working rules could demote a line when every way needed capital or stock, and some titles fixed the way.
- Catalogue effects: the first place and the base rates depended on which lines existed (part 3, section 4).

**After (part 4):**

```
chart -> planet factor FAMILIES (lordship read two ways, house, six-fold strength; switchable: D10, KP,
         Amatyakaraka, in-10th lift)                                  engine/work_profile.families
      -> planet work fitness, placed by rank among 1,500 random charts  work_profile.read (table: rules/work_profile_table.json)
      -> TRAITS (18 work characteristics): mean placed score of the verse significators, placed by rank
      -> OCCUPATIONS (40, rules/work_ontology.json): mean placed score of their traits, placed by rank,
         each on its own; never ranked against one another
      -> ways of working (8, work_model): exposure and cautions per way; never change an occupation's verdict
      -> money goals (wealth.py): the same reading for every occupation
robust(): every conclusion is re-read at each birth time in the window x 11 readings (default, 3 alternative readings,
          8 weight changes); stated only if identical in every cell; convention layers shown with and without
```

- **One table for every configuration.** The random-chart table stores each planet's factor families, not finished
  scores. Any layer switch, alternative reading, weight change or new occupation is placed against the same 1,500
  charts without rebuilding a baseline. This replaced the per-line baselines, so the engine got simpler.
- **Removed as unsupported or contradictory:**
  - the planet shares 0.6/0.4 (now equal shares through the traits);
  - "weak part" and "contested main" downgrades (now shown as conflicts);
  - stock, capital and debt demotions (now cautions on the ways they concern);
  - way-named lines: apparel_stock and apparel_commission are now one occupation, "apparel", with both ways;
    property_broker became real_estate, construction_stock became construction, sales_job became sales (old keys still
    work as aliases);
  - the legacy EXPOSURE table;
  - the first-choice and "wins" machinery.
- **Kept, now as one rule:** the owner's consistency rule. Work that runs through a planet that works against the person
  (debilitated without cancellation, or fitness -0.5 or lower) is never called good.

## 2. The ontology (asks 2, 3)

`rules/work_ontology.json`, loaded and validated by `engine/work_ontology.py`:
- **traits (18):** label, plain gloss, environments, responsibilities, and significators.
  - Classical significators are read straight from the verse tables in profession_combos (no second copy to drift).
  - Modern significators are a separate field.
- **occupations (40):** traits, function, industry, environment, ways of working, whether it deals in goods (stock when
  owned), whether owning it needs heavy capital, never-advised flag, old-key aliases.
- **dimensions:** functions (18), industries (31), environments (28), employment structures (4), ownership (4), capital
  exposure (5) and income mechanisms (6).
- **Extending:**
  - Add an entry, and validation refuses unknown traits or ways.
  - A new occupation is read with no baseline rebuild (tested with an invented "drone_pilot").
  - Twins (same traits) are named as tied. The chart cannot tell teaching from religious work, or performing arts from
    visual arts, and says so.

## 3. Characteristics before occupation names (asks 1, 6)

`work_profile.assess()` returns, before any occupation:
- **planets:** fitness, placed score, verdict (strong / middling / weak), and whether it fails;
- **traits:** placed score, verdict, the significators with their own verdicts, and "split" when one significator is
  strong and another weak;
- **characteristics:**
  - supported traits, limited traits, strengths (strong planets) and limitations (weak planets);
  - conflicting tendencies (split traits);
  - the environments and responsibilities of the supported traits;
  - traits that cannot be assessed;
- **interactions** (ask 6), per planet and read together:
  - planets conjunct or aspecting it, split into helpers (functional benefics that do not fail) and harmers
    (functional malefics, or planets that fail);
  - a state: helped, harmed, mixed or unaffected;
  - its dispositor and that dispositor's reading, and the full dispositor chain;
  - its own conflicts: contested lordship, debilitation and cancellations, combustion;
  - combination cancellations (JP 15.6-7) still come from profession_combos.

**Interactions are shown, not scored.** The texts give no weights for them. Scoring them would add exactly the
unsupported complexity the brief rules out. A tested invariant confirms that no verdict reads them.

## 4. Catalogue independence (asks 3, 7)

- **By construction.** Planets and traits never look at the catalogue. An occupation is placed only against random
  charts for that same occupation.
- **Tests** (`tests/test_work_profile.py`, section 3, on unseen charts with seed 99; the table uses seed 1):
  - 48 alternative catalogues (random subsets plus invented occupations with random trait sets) on 12 charts: planets,
    traits and every shared occupation are identical;
  - 30 copies of one occupation do not change it;
  - reversing the order or removing an occupation changes nothing else;
  - a brand-new occupation is read with no new baseline.
- **What still depends on the catalogue:**
  - only what the person is shown: how many occupations express a supported trait;
  - nothing is ranked, and there is no "first".
- **Base rates are now nearly even.** Each occupation is "good" on 23-33% of 150 unseen charts (before: 15-31%). The
  spread left comes from the consistency rule, which caps more often for occupations whose traits have many
  significators.

## 5. Sensitivity and stability (asks 5, 8)

**Ablation of switchable layers** (150 unseen charts, seed 77; share of verdicts that change when the layer is switched
from its default):

| Layer (default) | Planets | Traits | Occupations |
|---|---|---|---|
| D10 (off) | 7.9% | 10.5% | 9.5% |
| KP (off) | 12.1% | 12.3% | 13.6% |
| Amatyakaraka (off) | 4.0% | 6.7% | 6.9% |
| in-10th lift (on) | 3.4% | 3.9% | 4.1% |
| modern significators (on) | 0% | 35% | 21.5% |

**Alternative readings and weight changes:**

| Variant | Planets | Traits | Occupations |
|---|---|---|---|
| lordship: functional nature only | 19.3% | 20.6% | 19.8% |
| lordship: house meaning only | 35.1% | 28.5% | 25.1% |
| traits: strongest significator, not mean | 0% | 22.3% | 23.8% |
| lordship weight x0.5 / x1.5 | 17.7% / 6.2% | 16.8% / 7.0% | 15.4% / 7.4% |
| house weight x0.5 / x1.5 | 7.1% / 7.9% | 9.5% / 8.0% | 9.8% / 7.0% |
| strength weight x0.5 / x1.5 | 5.6% / 6.4% | 6.4% / 6.0% | 6.0% / 6.5% |
| in-10th lift x0.5 / x1.5 | 1.6% / 1.6% | 1.7% / 1.8% | 1.5% / 1.5% |

**Finding.** The largest source of uncertainty is our own interpretive choices:
- how lordship is read (the BPHS 34 functional nature against what the owned houses mean for work);
- how a trait combines its planets.

Both are larger than any convention layer and larger than ±5 min of birth time. The texts do not settle either choice,
so the engine now states only what survives both.

**Stability.** "Supported" means the same verdict at every grid time and under every reading and weight change.

| Window | Charts with a supported occupation | Median supported occupations | Charts with a supported trait | Charts with some stable strong planet | Occupation keeps its verdict over time only |
|---|---|---|---|---|---|
| ±5 min | 69% | 3 | 75% | 83% | 91% |
| ±15 min | 59% | 2 | 63% | 73% | 77% |
| ±30 min | 45% | 0 | 46% | 54% | 57% |

**Same charts, birth time only, old engine and new engine:**

| Window | Old: charts with a line good at every time | New: charts with an occupation good at every time | Old: line keeps its verdict | New: occupation keeps its verdict | Old: first choice stable |
|---|---|---|---|---|---|
| ±5 | 95% (median 7) | 92% (median 9) | 84% | 91% | 67% |
| ±15 | 87% (median 5) | 85% (median 7) | 68% | 77% | 40% |
| ±30 | 71% (median 2) | 75% (median 3) | 49% | 57% | 18% |

- The new engine is somewhat more stable over birth time.
- Adding the alternative readings cuts what can be stated by about a third.
- That cut is the honest price of not trusting our own weights.

**Old against new.** On the same 150 charts, old and new verdicts agree on 54% of occupation-chart pairs, and 5.6%
flip outright between good and avoid. Verdicts from this engine depend heavily on design choices the texts do not
make. That fits with the empirical null (section 7).

Raw figures: `data/public/work_profile_metrics.json`, written by `tools/work_profile_metrics.py`.

## 6. Coverage and gaps (asks 6, 9, 10)

**Covered:**
- 18 traits, 12 of them with verse significators;
- 40 occupations;
- all 8 ways of working, each on its own (`work_profile.arrangements`): structure reading, money goals strained, cautions;
- 8 money goals read the same for every occupation, plus 2 always Unknown (appreciation, access);
- livelihood verse (BJ 10) shown and gated by birth time;
- combinations (JP 15, BJ 14, 19, 23, Saravali 34) and cancellations (JP 15.6-7) listed;
- planet interactions and dispositor chains shown.

**Not covered, or cannot be answered:**
- maximum sustainable earning (no verse gives a ceiling);
- appreciation and future access of assets (no verse);
- which occupation makes a person richer (no rule);
- D10 (no verse in the corpus; switchable convention);
- D4 and D60 not used;
- Saravali 33.66-80 (livelihood by sign) and the Kalpadruma / BPHS 36 professional yogas are not coded;
- KP and Jaimini rules (switchable convention, off by default);
- no significator for science, technology, leadership, organising, care or land from a verse;
- nodes have no classical significance for any trait.

**Inconsistencies resolved (ask 10):**

| Item | Fix |
|---|---|
| Part 3 doc said "no line is demoted for a business-model reason when other ways exist", but way-named lines (apparel_stock...) still were | Way-named lines are merged; no way of working changes any verdict (tested) |
| `work_model.fixed_by_title` vs the "manufacturing" title | No titles fix ways any more |
| `profession_money.EXPOSURE` (legacy) contradicted `work_model` | Removed |
| `DOMAIN_LINES` hand list could drift from the catalogue | Now derived from the ontology |
| The 50-year report counted "wins" (first place), which the doc said was catalogue-dependent | Now shows each occupation's own stability share, from the same robust check |
| Doc claimed D10 "has no verse" while scoring it | D10 now off by default, shown with and without |

## 7. Empirical position (ask 12)

- **Traditional interpretation vs demonstrated validity.** Everything in sections 1-6 is traditional interpretation made
  consistent and transparent. None of it is evidence that the readings predict anything.
- **Held-out half.**
  - The pre-registered held-out test (part 2) ran on formulas .7 and .8, and its result is known.
  - The current formula has not been tested on that half, and re-running it there would no longer be a clean test.
  - A clean test of this redesign needs new data.
- **Development half** (`tools/empirical_design_check.py`, rerun with this formula, output data/public/empirical_design_check_part4.json): see the addendum at the end. It is
  a design check, not validation.
- **Separate targets (none tested):**
  - actual occupation: Gauquelin, eminent people only, a weak proxy;
  - aptitude: no dataset;
  - satisfaction: no dataset;
  - financial success: no dataset.

**Addendum: development half rerun with this formula** (9,939 people; held-out half untouched):

| Check | Result |
|---|---|
| Engine, all people | mean rank of the true group 5.32 against 5.34 under the year shuffle, z -0.53: chance |
| Engine, 1,146 people with times not on the hour or half hour | z -0.58: chance |
| Positive control (Gauquelin's Mars zones, sports) | z 3.08 (unchanged) |
| Power, planted top-3 relabels | 0.5% gives 0/100 detected, 1% gives 77/100, 2% gives 100/100 |

The positive control shows the data can carry a planet signal, and the power check shows the test would catch a small
one. The engine shows none. Visual and performing arts are now twins, so the test cannot separate those two groups.

## 8. Independent reviews and disagreements

Filled in after the fresh reviews (section 10).

## 9. Limitations on real-world use

- Do not use a verdict to choose or rule out a career. Readings are traditional interpretation, and the engine has
  shown no predictive power.
- For a time given on the hour, the median chart supports **no** occupation robustly. Say so rather than show a list.
- Every number is a place among random charts (a "relative" score), not a probability of success.
- Twins (for example teaching and religious work) cannot be told apart by the chart.
- Practical facts (skills, capital, debts, family, licences) decide the way of working. The chart only adds a structure
  reading.
- The interpretation-only traits (technology, science, ...) depend on modern convention. With that layer off, 35% of
  trait verdicts change.

## 10. Reviews and commits

(filled in after the reviews)
