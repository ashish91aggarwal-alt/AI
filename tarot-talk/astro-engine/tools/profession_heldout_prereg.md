# Held-out profession test: pre-registration (written 2026-12-19, before the held-out half was scored)

Purpose: audit part 2, item 10. Check, on people the engine was never tuned on, whether (a) the career ranking and
(b) the new classical combination layer pick out real professions better than chance. Wealth is not tested: no public
dataset links timed births to wealth, so its validity stays **unknown**.

Frozen before running:
- Engine: career_fit FORMULA_VERSION 2026-12-19.7 (first run), profession_combos as committed with this file.
- Data: data/public/ogdb-time.csv (Open Gauquelin Database), occupations mapped by tools/profession_empirical.py GROUP
  (unchanged since part 1; 9 groups have usable births: defence_police, management, medicine, performing_arts,
  politics, science, sports, visual_arts, writing_media).
- Split: sha256(OGID) first hex digit 0-7 = development half, 8-f = held-out half. Nothing in part 2 was tuned on
  either half (part 1 ran the whole file once, with no tuning on it). Only the held-out half is scored, once.
- Birth-time window 5 min (stable combinations only; ranking uses career_fit's own +-5 min check).
- H1 (ranking): mean rank of the person's true line among the 10 study lines (ties share the better rank) is lower
  than under 1,000 within-birth-year shuffles of the labels. Success: one-sided p < 0.05.
- H2 (combinations): share of people for whom a time-stable combination names their true line is higher than under
  1,000 within-birth-year shuffles. Success: one-sided p < 0.05. Per-line rates are reported with no correction claimed
  (descriptive only; about 1 in 20 per-line results will cross p < 0.05 by chance).
- H3 (cancellations): people whose chart carries a JP 15.6/15.7 cancellation are not tested (no ground truth for
  "no livelihood"); reported as a count only.
- No change to the engine follows from these results in this round. If a result is negative it is reported as negative.

## Honest notes added after review 1 (2026-12-19), before any further scoring
- This file was committed in the same commit as the first held-out results (65f710c), so its timing cannot be shown
  from git. The engine and the hypotheses above were not changed after that run.
- Part 1 of the audit had already scored the WHOLE file once (with no tuning), so the held-out half is not unseen in
  the strict sense; it is unseen by every change made in part 2.
- The first run found the true line ranked WORSE than the within-year shuffles (H1 mean rank 5.383 vs 5.304, about
  2.8 SD). That direction is reported as found.

## Amendment 1 (committed before it is run)
- H1b / H2b: the same statistics with labels shuffled within (country, birth year) cells instead of birth year only,
  1,000 times, seed 20261220. Reason: in the Gauquelin data occupation goes with country (and so latitude, and the
  civil-register time conventions), which a year-only shuffle does not control; that confound could produce a shift in
  either direction. Cells with one person keep their label. Same held-out half, same engine.
- Reported whatever the result. No engine change follows from it in this round.
- The engine version for the amendment run is the post-review-1 one (FORMULA_VERSION / WEALTH_VERSION as committed
  with this amendment); the original H1/H2 are re-run on it too, and both runs are kept.
