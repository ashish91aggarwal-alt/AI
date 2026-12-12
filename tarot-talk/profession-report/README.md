# Profession & 50-year life-path report

Two skills share this folder (owner's order, 11 Dec 2026):
- `tt-profession-report`: the detailed profession analysis (which work fits, why, job vs own business, the 8 money gates). It also leaves a **base** in the client's work folder (outside the repo): `intake.json`, `pack.json`, `decl.json`, `base.json` (chosen ways of work and their stages).
- `tt-life-path-50yr`: the 50-year plan, one report per chosen way, built only from that base (`path_report.py` + `money_map.py`). It never re-runs the profession analysis or picks the ways itself.

`base.json`: `{"name": "..", "details": "Born .., .., ..", "ways": ["ops", "property"], "debt_until": 2031, "plans": {"ops": "plan_ops.json", "property": "plan_property.json"}, "readings_file": "readings.json"}`

Any session can make this report from birth details plus a short intake. Code only lives here. Client data never goes in the repo.

| File | What it does |
|---|---|
| `run.py` | Birth details + intake JSON in, `pack.json` out. The pack holds the career fit, 15 kinds of work scored for 50 years, bands, robustness, year plan, coverage list and job-to-business gates. |
| `design.py` | Turns `content.json` (written by the session) into a designed A4 PDF, using the Mukta and Rozha fonts and built-in charts (kundli, bands, life curve, year strip). It refuses to finish if any page overflows or the plain-word check fails. |
| `checks.py` | Runs eight gates: coverage, plain words, no false precision, best-vs-careful years, BUY years, safety, template pages, privacy. |
| `TEMPLATE.md` | The required pages and what each must hold. |
| `example/content.sample.json` | A fictional sample of the content format. |

Engine pieces used, all in `../astro-engine/engine`:

- `career_fit.py`
- `life_path.py`
- `year_plan.py`
- `coverage.py`
- `plain_words.py`

Lens lists:

- `../astro-engine/LENSES.md`, including section I, which came from the ChatGPT and Gemini attack.
- `../astro-engine/reviews/LESSONS.md`

## Intake (intake.json)
```json
{"name": "..", "debt": true, "debt_until": 2031, "stock": false, "business_failing": false, "partner_history": false,
 "family": true, "children_birth_years": [2024], "career_change": true, "money_plan": true, "age": true, "location": "city",
 "skills": {"ops": 0.8, "accounts": 0.6}, "exclude": [], "gates": {"cash": false}}
```
- Skill keys are the ones in `life_path.PROF`. A score of 0 means no skill; 1 means expert.
- `gates` marks which of the money gates are already met.

## Gating a hand-built report

A report written by hand (not from TEMPLATE.md) still goes through every gate:

```
python3 html2content.py /tmp/work/report.html /tmp/work/report.content.json
python3 checks.py /tmp/work/report.content.json /tmp/work/pack.json /tmp/work/decl.json
```
`decl.json` must declare every coverage item as `used` or `no effect: <reason>`.
The best-vs-careful gate looks for "best / strongest / good for work" within 70 characters of a year that has a careful flag.

## One-way 50-year plans (path reports)

Owner's rule (2026-12-11): one report per way of work (for example Operations, Property), everything by date,
no rupee forecasts, no planet-by-planet page, health as body area + test (never an illness forecast).

```
python3 path_report.py --date .. --time .. --lat .. --lon .. --pack /tmp/work/pack.json --plan /tmp/work/plan_ops.json --today YYYY-MM-DD --out /tmp/work/ops.content.json
python3 checks.py --profile path /tmp/work/ops.content.json /tmp/work/pack.json /tmp/work/decl.json
python3 design.py /tmp/work/ops.content.json /tmp/work/pack.json "/tmp/work/Operations 50-Year Plan <Name>.pdf"
```
Readings: the session writes `readings.json` (client file) with one entry per main period (`Saturn`) and sub-period
(`Saturn/Venus`): `why` = cause and effect in this chart (what rises, what falls, and because of what), and one line per way of
work (`ops`, `property`) on what to do. Put its path in the plan as `readings_file`. Without it the generator falls back to
template sentences, which the owner has rejected for client reports.

Timeline (default style, owner 12 Dec 2026): one row per sub-period with what is running (dasha, Saturn/Jupiter/Rahu, careful transits),
what to expect (work and money out of 5), do, don't, and a remedy (stotra from `rules/remedy_systems.py`, home step from `rules/vastu16.py`).
Plan key `"style": "detailed"` brings back the long period cards and the five-year table.

Money map (`money_map.py`, owner's ask 11 Dec): inflow channels (2nd/11th lords and planets, Jupiter) with how to grow each;
leak channels (12th/8th/6th lords, Rahu, planets in 8/12) with how to block each; every sub-period marked Grow / Clear / Build / Guard
with one money score out of 5; a build-up step per stage. A `money` key in readings.json overrides a period's line.

Pages: the answer (stages, best and hardest periods), main periods, every sub-period with what is running, chance for this
work (vs the person's 50 years and vs its own main period) and what to do; small periods for the first five years; every
sign change of Saturn, Jupiter and Rahu; milestones and property buying months; money and debt periods; health body areas
and tests; family dates; year by year; how it was checked. The `path` gate profile adds: no rupee forecasts, no planet page.
