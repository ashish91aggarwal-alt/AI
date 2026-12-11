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
