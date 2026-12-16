# Summary engine: the complete guideline

Code: `engine/summary_engine.py`. Test: `tests/test_summary_engine.py`.

```
python3 engine/summary_engine.py --date YYYY-MM-DD --time HH:MM --lat .. --lon .. [--tz 5.5] [--today YYYY-MM-DD] \
        [--name ..] [--gender ..] [--json out.json] [--md out.md]
```

The engine reads one chart in about 16 seconds. For every life area in `rules/domains.json` (65 areas), it gives:

- the final effect;
- the weight of each rule layer behind it;
- the area's priority;
- every inference with its source;
- tentative timing windows.

It also gives the running period, Sade Sati and Dhaiya spans (with bindus), and a life timeline, period by period.
Each window carries its bindu and vedha rating, its strongest pratyantar stretch and how many timing systems agree. This is the
astrologer's view. It keeps everything, sensitive areas too, and labels each area with what a client copy may show.

## 1. Order of judgement

The layers are applied in a fixed order. A weaker layer can never overturn a stronger one: when the books and
yogas would turn a clear promise (|B| of 0.05 or more) the other way, the final effect is set to 0 (mixed) instead.
Book placement rules look at the same planets as the promise, so they are a second reading of the same
facts, not fully independent proof; that is why their cap is small.

| Step | Layer | What it holds | How it counts |
|---|---|---|---|
| 0 | Gates | Birth-time stability (lagna and the divisional charts that shift within the checked minutes); safety-only areas | If the lagna shifts, lagna and house book rules are skipped. If D9 shifts, navamsa and drekkana rules are skipped. Safety-only areas are not read. |
| 1 | Promise | `domain_model.domain_reading`, which covers: planets (lordship, occupation, aspect, karaka, Jaimini chara karaka, varga, arudha, node dispositor); houses (SAV, multi-step chains); `classical_links` patterns (dhana, raja, parivartana, badhaka...); capacity (baladi avastha) | The base score B, from -1 to +1. |
| 2 | Books | `classical_match.read`: corpus placement rules that hold for the chart. Each is weighed by dignity, needs 2 or more books agreeing, and must beat the base rate of 400 charts. | Signal = sum of (tone x score, capped at 2). Adjustment = 0.15 x tanh(signal / 2). |
| 3 | Yogas | Rule-yogas from `yoga_registry`. The tone (good, hard, neutral) is read from the yoga's name (`HARD`, `NEUTRAL` lists), because the registry tags them all good. Cancelled, popular, neutral and conflicting yogas are listed, not scored. Yogas that are life-area patterns already inside the promise are not scored again. | Each yoga = weight x rarity (1 - base rate) x sign. Adjustment = 0.10 x tanh(3 x signal). |
| 4 | Votes | The sign of each layer, plus the KP cusp sub-lord promise | Changes only the agreement label ("k of n layers agree"), never the score. |
| 5 | Notes | Jaimini rules (AK-AmK, karakamsha, AL, UL), argala, the KP cross-check, the double transit now | Shown, never scored. |

The final effect is F = clip(B + books + yogas, -1, 1). Labels come from `weights.label` (favourable, mixed,
challenging...). Care-only areas (health, mind, conception, safety, grief, addiction, divorce) keep their numbers,
but they get no verdict.

Why this order:

- A period gives only what the birth chart promises (the BPHS dasha principle). So the promise is the base.
- Agreed book lines and rare yogas confirm or temper that base, but they cannot replace it.
- Engine yogas and lord-link patterns are already inside the promise. They are listed, not scored twice.

## 2. Priority

Priority P = 0.6 x |F| + 0.4 x |pull of the running period on the area|.

- The tiers are high (0.40 or more, and for scored areas a final effect of at least 0.15 either way), medium (0.22 or more) and low.
- Care-only areas use the period pull alone, because they carry no verdict.
- The areas are listed in priority order, so the reading starts where the chart is both marked and active now.

## 3. Timing (tentative)

These steps run for every sub-period from today up to 30 years ahead:

1. **Pull.** The area's pull = 0.6 x c(main-period lord) + 0.4 x c(sub-period lord), divided by the largest |c| in the
   area. Here c is the planet's contribution in the promise layer.
2. **Switched on.** A period is switched on when its activation (the same sum taken in absolute values) is in the top
   quarter of the person's life (birth to 100, counted by duration), and the sub-period lord itself carries at least
   a quarter of the area's largest |c|. So one main period does not switch on all its sub-periods by itself.
3. **Good or hard.** A pull above +0.2 reads good, below -0.2 reads hard, and anything in between reads mixed.
   Care-only areas read "care period" only.
4. **Narrowing.** Saturn and Jupiter are checked month by month. If both touch the same main house of the area (by
   sign or by aspect), that double transit narrows the window. Months when only Jupiter touches it are listed as support.
5. **Bindus.** Each double-transit span (`double_transit_rated`) and each Jupiter-support span (`jupiter_support_rated`)
   shows the planet's own BAV bindus in the transit sign and that sign's SAV (`strength.ashtakavarga`). Step per
   planet: 5 or more own bindus +1, 4 usual 0, 3 or fewer -1; SAV 30 or more one step better, 24 or less one step
   worse; the step is kept within -1..+1.
6. **Vedha.** Jupiter and Saturn are also counted from the natal Moon (gochara, `daily.GOCHARA_GOOD`), on four
   sample days a month. When the house is a good one and another planet stands in its vedha house (`daily.VEDHA`,
   with the `NO_VEDHA_PAIRS` exceptions; the Moon is left out because it crosses a sign in 2.5 days), the good
   transit is obstructed. A span is "good" when at least half its samples are in a good house and fewer than half
   of those are obstructed; "good, obstructed by vedha" when half or more are obstructed.
   Span score = bindu steps + (+1 good, -1 good but obstructed, 0 not a good house). Rating: strong (2 or more, nothing
   obstructed), weakened (-1 or less, or obstructed with no bindu help), else usual. The window's `transit_rating` is
   the best double-transit span's rating (None without a double transit). The old `strength` label is kept.
7. **Strongest stretch (pratyantar).** Each switched-on sub-period is split into its nine pratyantars (same order and
   shares as `chart.vimshottari`, years / 120). Of those not yet over, the one whose lord most supports the area
   (good window), most presses it (hard window), or has the largest |c| (mixed and care windows) is
   `strongest_stretch`, with its c share, role and whether it matches the window. Tentative.
8. **Agreement.** Yogini dasha (`annual.yogini_dasha`) always, and each BPHS conditional dasha whose condition holds
   (`extra_dashas.conditions`, `conditional_dasha`), are checked against every window. Vimshottari made the window,
   so it counts. Another system agrees when its period lord with the most overlap is itself active for the area
   (|c| / max |c| of at least 0.25, AD_CUT) in the window's direction (any direction for mixed and care windows).
   Chara and Narayana dashas (Jaimini) are added through `jaimini_score.jaimini_votes`: each sign period carries a
   vote per area in -1..+1 from the dasha sign's quality (occupants, rashi drishti, argala from the 2nd/4th/11th and
   5th unless obstructed from the 12th/10th/3rd and 9th; malefics in the 3rd give argala) and the area's main houses
   counted from that sign, scaled by relevance (the sign is a main house of the area, holds or aspects its chara
   karaka, or holds its arudha). An area with no relevance in the sign abstains (vote 0, not agreeing). Such a
   period agrees when its vote passes the same AD_CUT in the window's direction.
   `agreement` = {count, of, label "k of n timing systems", systems}. These systems only rate existing windows;
   they never make new ones. The summary lists them under `timing_systems`.
9. **Tradition's reading.** The book period rules for that main and sub-period (`classical_match.read_period`) are
   attached to each window.
10. **Saturn from the Moon.** Sade Sati and Dhaiya spans come from monthly Saturn positions that start 10 years before
   today and run 10 years past the horizon (`SS_EXTRA_YEARS`), so a span that starts inside the horizon is shown to
   its real end and a running one from its real start. Retrograde gaps of up to 12 months (`SPAN_GAP`) are merged
   into one span (no more one-month spans). Spans that ended before today or start after the horizon are dropped.
   `sade_sati_detail` and `dhaiya_detail` give each span's phases (sign, months, Saturn's own bindus, SAV) and a load
   label: lighter, usual or heavier by the bindu step above (Saturn over a sign with many bindus is lighter), and
   for the whole span by the month-weighted mean (+-0.34). `horizon` states what was listed. Each phase also shows
   `saturn_reduced_bindus` (Saturn's BAV after trikona and ekadhipatya shodhana, BPHS 67-69, `av_reduced.py`) and the
   result carries `saturn_shodhya_pinda` (rashi, graha and shodhya pinda). These are data only: the load label still
   uses the plain bindus.

**Honesty rule.** The engine's blind tests on about 10,000 public life events found no timing method that beat chance
(`data/public/README.md`). So the windows are for preparation and attention, never dated predictions. Every output
carries this caveat.

## 4. What a client copy may show

These owner rules apply to every client copy:

- Each area is marked, from its parent area: "astrologer only" (physical and mental health and every sub-area, conception,
  divorce, intimacy, accidents, domestic safety); "general reading only, no timing and no book lines" (marriage, love,
  children, family, parents, siblings and their sub-areas); "care steps only" (other care-only areas such as fraud);
  or "allowed through the report gates". In the life timeline, † marks the first two kinds.
- Client reports still go through their own gates: rule-only reports, no source names, no fear, gem or guarantee wording.

## 5. Coverage, stated plainly

The corpus holds 17,205 rules. 2,700 of them are encoded as chart conditions and can be checked by code. The rest are
definitions, tables, remedies, conduct or rules not yet encoded. They are counted in the output under
`rules_used`, so the summary never claims to have checked what it has not.

Other parts of the engine are not inside this summary:

- remedies (fault funnel, balance, arbiter);
- annual charts (varshphal);
- Kalachakra dasha (Yogini, Chara, Narayana and the conditional dashas that hold only rate windows, see 3.8);
- KP timing (`engine/kp_timing.py`: dasha-bhukti-antara windows and ruling planets, run separately);
- Tajika month charts, tri-pataki, pancha-vargiya bala and patyayini (`engine/tajika_more.py`);
- Lal Kitab house readings.

Those modules feed the client reports directly. Adding them here is the next step. Every summary prints this list
under "Not included".

## 6. Weights at a glance

All weights are engineering priors written down here. None of them are fitted to outcomes.

| Name | Value | Meaning |
|---|---|---|
| W_BOOKS | 0.15 | The largest move that agreed book lines can make on an area |
| W_YOGAS | 0.10 | The largest move that rule-yogas can make |
| PRIORITY | 0.6 / 0.4 | Share of the effect size and of the running-period pull |
| TIER | 0.40 / 0.22 | Cut-offs for high and medium priority |
| LEVELS | 0.6 / 0.4 | Share of the main period and the sub-period in a period's pull |
| Switched on | top 25% | Of the person's own lifetime activation for that area |
| HORIZON_YEARS | 30 | How far ahead windows are listed |
| SS_EXTRA_YEARS | 10 | Saturn positions run this far before today and past the horizon for Sade Sati / dhaiya |
| SPAN_GAP | 12 months | Retrograde gaps merged into one Sade Sati / dhaiya span |
| AV_BAV | 5 / 4 | Own bindus for a +1 / 0 step (below 4: -1) |
| AV_SAV | 30 / 24 | SAV for one step better / worse |
| VEDHA_SAMPLE_DAYS | 1, 8, 15, 22 | Days of each month checked for vedha |
| Promise inner weights | see `domain_model.py` | planet part 0.6, house part 0.4, patterns 0.5, capacity 0.85-1.10 |
