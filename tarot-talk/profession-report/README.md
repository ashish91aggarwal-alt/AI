# Profession & 50-year life-path report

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

## Path planner (simple graphical version)

One interactive page: pick a way of work and see net worth, income, home costs,
saving, debt-free year, home-buy years and 50 colour strips (work, money, career,
health care, mind, family, careful periods, good buying months, child events).
Every page of the full written report is folded in below, so nothing is lost.

```
python3 run.py ... --out /tmp/work/pack.json            # as above
python3 planner.py --pack /tmp/work/pack.json --plan /tmp/work/plan.json \
  --full /tmp/work/report.html --out /tmp/work/planner.html
```

- `plan.json`: money figures (the page lets the person edit them) and 2-4 ways of work,
  each as phases (`mult` = x take-home, `rel` = x last year, `growth_add` over the pay rise).
  See `example/plan.sample.json` (fictional).
- Gates (the build fails if any fails): every line of the full report must appear in the
  page (preservation), plain words, no prediction words.
- Astrology only tilts yearly income (default +-8%) and gives timing; rupees come from
  the person's own figures. Money ranges are shown, never one exact number.
- Output is a client file: keep it outside the repo; publish it as a private artifact.

## Gating a hand-built report

A report written by hand (not from TEMPLATE.md) still goes through every gate:

```
python3 html2content.py /tmp/work/report.html /tmp/work/report.content.json
python3 checks.py /tmp/work/report.content.json /tmp/work/pack.json /tmp/work/decl.json
```
`decl.json` must declare every coverage item as `used` or `no effect: <reason>`.
The best-vs-careful gate looks for "best / strongest / good for work" within 70 characters of a year that has a careful flag.
