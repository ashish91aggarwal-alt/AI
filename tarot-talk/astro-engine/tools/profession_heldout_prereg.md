# Held-out profession test: pre-registration (written 2026-12-19, before the held-out half was scored)

Purpose: audit part 2, item 10. Check, on people the engine was never tuned on, whether (a) the career ranking and
(b) the new classical combination layer pick out real professions better than chance. Wealth is not tested: no public
dataset links timed births to wealth, so its validity stays **unknown**.

Frozen before running:
- Engine: career_fit FORMULA_VERSION 2026-12-19.7, profession_combos as committed with this file.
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
