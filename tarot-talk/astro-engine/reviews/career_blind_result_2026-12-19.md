# Career blind review result (brief: career_blind.md)

Date: 2026-12-19 IST. Engine rev 335a743. Lahiri, whole-sign D1, mean node.
Birth inputs: kept private (not written here; repo is public).
Status: lead analysis + separate reviewer (fresh context). Reviewer verdict: REVISE -> accepted.
Not a financial forecast. No dated predictions.

## Contamination disclosure
- Lead analyst was NOT blind: knew the subject's past work history before the run. Ran `career_fit` with `debt=False` and argued only from chart facts.
- Reviewer was blind to biography, but both saw `engine/career_fit.py`, whose WORK list and `debt` flag look tailored to one case. Agreement between the two does not validate the result.

## Modules run
`chart.vedic_chart`, `chart.kp_chart`, `vargas.all_vargas`, `strength.d2`, `strength.shadbala`, `analysis.analyse`, `notes_layer.neecha_bhanga`, `career_fit.career_fit` / `planet_fitness` / `work_mode`, `kp.significations`, `jaimini.chara_karakas`, `classical.livelihood`. Times checked: given time, -5 min, +5 min.

## Method (fixed before naming any work)
1. Arrangement: employment (6th/10th), fee practice with no stock (3rd/10th), business ownership (7th, stock, capital).
2. Work type: engine `career_fit` (modernised mapping from classical.PROFESSION; a leap to modern jobs; weights are untested priors).
3. Five wealth criteria mapped to houses: earning 10/11/2; surplus 11 vs 12; protect 6/8/12; build 4/2/11; preserve 4/2 vs 8/12. Ratings: Strong / Mixed / Weak / Unknown only.

## Key chart facts (stable at ±5 min)
- Libra lagna 15.6°.
- Sun debilitated in 1st, with neecha bhanga in 3 ways.
- Mars (2nd/7th lord) in 1st, combust (1.35° from Sun).
- Saturn yogakaraka in own sign in 4th: strongest (S 1.58, E +2.37); Shasha yoga.
- Moon (10th lord, Amatyakaraka) and Venus (debilitated, no neecha bhanga) in 12th; Sarala viparita yoga.
- Jupiter (3rd/6th) in 11th, strong; 12th lord Mercury in 2nd.
- Livelihood planet = Mercury (Phaladeepika 5).
- SAV: 10th 42, 11th 36, 2nd 30, 4th 30, 7th 26, 6th 22, 3rd 21, 12th 21.
- Excluded as unstable: D10 lagna and D10 houses, Moon's D10 sign, D2 lagna, all KP cusp sub-lords (2/6/7/10/11).
- Stable: D1, D10 signs of the other planets, D2 planet horas, and the top-7 order in `career_fit`.

## Verdict
- **Best overall: operations / process and systems work (Saturn + Mercury), as a salaried job or retainer.**
- Runner-up: accounts / GST / compliance (Mercury is the livelihood planet).
- Strongest earning option: UNKNOWN. Manufacturing vs brokerage; turnover is not the same as personal income.
- Arrangement order: job/retainer > fee practice with no stock > business with stock or capital (the last ranks lowest on protecting and preserving money).

## Five roles
| # | Role (sector) | Daily tasks | Support | Against | Engine |
|---|---|---|---|---|---|
| 1 | Operations / process manager (industry/services) | schedules and SOPs; catch delays and leaks | Saturn, Mercury | 10th lord in 12th | 1.59 |
| 2 | Accounts / GST / compliance (finance) | reconcile books; filings | Mercury livelihood, Saturn | 12th lord Mercury | 1.34 |
| 3 | Property / real estate as employee (property) | site and document coordination | Saturn in 4th | Mars combust; engine over-scores Mars | 1.73 |
| 4 | Own small manufacturing unit (industry) | run production; manage inventory | Saturn | stock, loans, 12th outflow | 1.82 |
| 5 | Logistics / procurement (transport) | find vendors; dispatch planning | Saturn, Moon | Moon in 12th | 1.37 |

Engine "avoid": all Venus-led work (clothes, luxury, events, food), because Venus is debilitated without cancellation.

## Five wealth criteria
| Option | Earning | Surplus | Protect | Build | Preserve |
|---|---|---|---|---|---|
| Operations (job/retainer) | Strong-Mixed, recurring | Unknown | Strong | Mixed | Strong |
| Accounts practice | Mixed, mostly recurring | Unknown | Mixed-Strong | Mixed | Mixed-Strong |
| Brokerage (commission) | Strong but uneven | Unknown | Mixed | Mixed | Mixed |
| Own stock/capital business | High ceiling, unknown | Unknown | Weak | Mixed | Weak |

- Surplus is Unknown everywhere: household costs, existing obligations and pay are not known.
- Ordinary year: operations gives steady pay; accounts depends on clients.
- Adverse year: operations may lose income, but carries no stock or loan tail. Accounts draws on savings when clients drop. A stock business carries the highest risk of pledging or selling assets.

## Runner-up and what would reverse the ranking
- Runner-up: accounts loses because Saturn's support is stronger than Mercury's.
- The ranking reverses if the livelihood planet is weighted above the yogakaraka, or if the accounts work becomes a finance-operations role.
- A theme in the chart is not proof of earning a living in that field.

## Reviewer record
- Phase 1, blind: operations, employment. Runner-up: accounts.
- Phase 2 audit: REVISE. Strongest objection: Venus was counted twice (as 1st and 8th lord), and the Sun's neecha bhanga was ignored in the business argument.
- Changes accepted: runner-up changed to accounts, double count removed, Sun's neecha bhanga added, strongest earning option marked Unknown.
- Unresolved: manufacturing vs brokerage on earning; whether "business last" carries bias from the catalogue.

## Engine defects found (engine not changed)
- `career_fit.planet_fitness` gives Mars +0.70 even though Mars is a functional malefic for Libra (BPHS 34).
- `work_mode` ignores the Sun's neecha bhanga.
- The score uses D10 houses, which depend on birth time.
- `analyse` returns None for the `combust` key, though combustion is applied internally.
