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
**Rule-only (owner, 14 Dec 2026):** "Don't give any suggestions which are not evident from the engine." Every sentence is made by
`Trace.say(rule_id, text)` from `../astro-engine/rules/path_rules.py` (each rule names its source and what it allows). The plan holds
only `path`, `name`, `details`; `path_report.py` refuses a plan with `headline`, `flow`, `stages` or `readings_file`, and no
`readings.json` is written any more. `checks.py --profile path` gate 9 strips every traced sentence and plain facts from every cell
and FAILS on any word left (a hand-written suggestion). The last pages list each rule used, its source and how many lines it made.
Removed because no rule made them: plan stages and their "what" lines (sell stock, RERA, learn AI tools, will by 2060), session
readings, money "how to grow / how to block" tips, the build-up steps (insurance, PPF, reserve), the age screening table, and the
year-plan "college fund" line. Job vs own work per period now comes from rule `SIG.service_trade` (6th vs 7th house links).
To add any new kind of line: add a rule with its source to `path_rules.py` first.

**Connected layer (owner, 21 Dec 2026: "connect everything"):** `run.py` puts `connected` (scout lore from
`engine/nakshatra_lore.py` via `engine/connected.py`, and remedy paths from `engine/remedy_path.py`) and `books_weighed`
(the coded classical rules, weighed, for money, standing, property, spending, luck and drive) into the pack. The path report
prints them on "Remedy paths: money and the periods ahead" (rule `REMEDY.path`) and "What the classical books say about your
work and money" (rules `BPHS.lord_verse`, `BOOKS.weighed`, `BS.star_class`). Harsh-label verse halves are held back in
`connected.py`. The profession analysis can use the same pack keys.

Timeline (default style): one row per sub-period with what is running (dasha, Saturn/Jupiter/Rahu, careful transits),
what to expect (work and money out of 5, the period lord's houses), do (engine band; job or own work rule), don't (careful transit,
loss-house link), and a remedy from the balance engine. The old "detailed" style was removed.

Money map (`money_map.py`): inflow channels (2nd/11th lords and planets) and where extra spending goes (12th/8th/6th lords, Rahu,
planets in 8/12), each with the periods of that planet; every sub-period marked Grow / Clear / Build / Guard with one money score out of 5.

Pages: the answer (job or own work per main period, best and hardest periods), main periods, timeline, buying months,
family and child dates, money map, money by period, remedies, health body areas and tests, and where each line comes from. The `path` gate profile adds: no rupee forecasts, no planet page.

## All 22 checks (Ashish, 1 Jan 2027)

Every run also works through the 22 checks of `astro-engine/engine/full_check.py` for each life area. No report is written if one is missing.
The private sheet `<report>.22-checks.md` is saved beside the output: read it before writing, use what bears on each point, and never let a
reading stand against a clear majority of the checks without saying so. The sheet is for Ashish and Sakshi, never for a client. It names what is
still needed (the person's past events). The other person's chart is added only when the question is about them.
