---
name: tt-kundli-report
description: Use when asked for a kundli, janam patrika or astrology report for a person from their birth details (name, date, time, place) for Tarot Talk By Sakshi, in any scope (complete, remedy, general, overall, life, periods, year, month), or when the owner names this skill.
---

# Kundli report (Tarot Talk By Sakshi)

Makes a planned, sectioned kundli report from a person's details. One engine does the maths and writes every section, so the report is the same here and on the Kundli Report web page. You run the engine. You do not write the report by hand.

## 0. Intake form (preferred way to take the details)

Clients fill the Google Form "Tarot Talk By Sakshi: your kundli details" (made by `intake/create_intake_form.gs`, run once from the owner's Google account). Answers land in the private Google Sheet "TT Kundli intake responses (private)"; its Sheet ID is in the project doc `claude/kundli-intake-form.md`.

To make a report from a form:
1. Read the Sheet with the Google Sheets connector (`get_values`, range `Form Responses 1!A1:BZ`), find the client's row, and save it as JSON `{header: value}` in /tmp (never in the repo, project docs or memory).
2. `python3 <repo>/tarot-talk/kundli-report/intake/intake_to_args.py /tmp/row.json --out-json /tmp/intake_<name>.json` prints the report arguments (birth, live place, relation, work, kids, debt, worries, preferences, safety flags) and writes the full life profile with tags.
3. Run `bash scripts/kundli.sh <those arguments> --out "Kundli report <Name>.pdf"`. The guide opens with the client's form facts and tags; every question must fit them.
4. If the row has no consent, stop. If "going through something very hard" is Yes, the guide starts with safety.

## 1. Take the details

Ask once for whatever is missing, then go with what you have. Never block on missing details. The report adjusts its depth by itself.

| Depth | Details given | What the report covers |
|---|---|---|
| 1 | Name only | Name number |
| 2 | Date of birth | Numbers, planets in signs, Moon sign if it did not change that day, year and month themes |
| 3 | Date and time | Exact Moon sign and nakshatra, birth panchang, dasha periods, Moon chart, life areas from the Moon |
| 4 | Date, time and place | Lagna, full kundli, houses, yogas, life areas from the lagna, Lal Kitab and Vastu notes |

If the person is unsure of the birth time, treat it as unknown and say the report is at depth 2. A guessed time gives a wrong lagna.

### About the person (optional, makes the report specific)

Ask only if it comes up naturally, or use what the person already said. Never press for these.

| Argument | Values | What it changes |
|---|---|---|
| `--relation` | single, committed, married | Wording of the love area and the 7th-house reading |
| `--work` | student, job, business, homemaker, notworking | Wording and planets of the work area, the 10th-house reading |
| `--kids` | yes, no, planning | Family lines and the 5th-house reading |
| `--debt` | yes, no | Adds debt lines to money and a 6th-house debt reading |
| `--focus` | love, work, money, health, family, growth | That area is shown first everywhere |

### The person's questions (optional, the most useful part for a paid reading)

If the person names problems ("money is not staying", "shaadi mein deri", "sehat"), pass them as `--problems "money, marriage, health"` with `--gender male|female` if known. Simple words in English or Hinglish work (money, savings, debt, kharcha, job, business, izzat, love, shaadi, married life, children, health, stress, family, property, padhai, abroad, court, divorce, sasural, grief, nasha, neend, burnout, scam, insurance, tax, rent, visa, startup, instagram, upsc, purpose, seva ...). 65 areas in all; each reading shows how sure it is (high, medium, low). Grief, addiction and accidents are care-only, abuse at home is safety-only: no verdict, helplines first.

Each problem gets its own reading from the life-area model in the repo's `tarot-talk/astro-engine` (34 areas, each with its own houses, signifying planets and divisional chart): a tone, the period now, why (the two planets pressing on it and the one helping), then a ranked plan in a fixed order: **Important** safety lines that always show (Tele-MANAS 14416 / 112 for mind, doctor first for health, abuse safety for relationships, money limits on offerings), **Start with these** (one step per problem, up to 5 habits, up to 2 practices), and per problem **Do first** (tested in research or professional standard), **Live by** (practical conduct the chart points to, one per life part), **Practice** (at most two stotras) and **Optional** (colours, metals, planet-day offerings, beej mantra only with a teacher). Then a whole-life reference across 24 parts of life and the list of studies. Research supports the practice, never its link to a planet. Gems are never suggested; the part lists only the gems to stay away from. The order is research first, classical text next, folk tradition last (see `references/DOMAIN_MODEL.md`).

Needs date, time and place, and Python with `pyswisseph` (`pip install pyswisseph`). Without them the part is left out and the rest of the report is unchanged. The web page does not make this part (no Python there); make it here.

## 2. Pick the scope (the hierarchy)

The four the web page offers:

| `--scope` | What the person gets |
|---|---|
| `complete` | Full report in reader-first order (default). From October it also carries next year |
| `month` | One month: tone, six area readings, what each planet touches, Moon-day calendar, dasha to pratyantar, sky events. Takes `--year --month` |
| `year` | One year: overall energy, six areas with lighter and go-steady months, month-by-area grid, every slow transit with what it touches and its remedy for those months, cautions, dasha, sky events. Takes `--year` |
| `transition` | Year change: closing the year (what it was about, what to leave behind, what changes), December, then the full next year. `--year` is the year being closed |

Extra scopes for the skill only: `overall` (chart), `life`, `periods`, `general`, and `remedy`.

`--scope phal --lang en|hi` (needs `--problems` and date, time, place) is the **Kundli Phal**: the direct, organised client report the owner asked for on 9 Dec 2026, AstroSage-style. Make both languages (two PDFs). Chapters, each fact said once: at a glance (chart picture, lagna, rashi, nakshatra, running dasha, strongest planet, planet that needs care), your nature, your nine planets (what each gives, houses it rules and looks at, its periods, do, avoid, do not donate, do not wear), life areas (money, work, marriage, home, children or learning, health as care only), periods (sub-periods and pratyantars with what will happen, next mahadashas), remedies in one place (weekly, daily, donate, do not donate with reasons, gems not to wear, Vastu, the 30-day check), Lal Kitab (all planets, do and don't), doshas, numbers, one disclaimer. Text: `src/phal.js` (Hindi written in Hindi; Lal Kitab Hindi in `astro-engine/rules/lal_kitab_hi.py`). Gate: `node phal_gate.js`.

`--scope remedy` (needs `--problems` and date, time, place) is the short remedy plan: Part 1's plan (letter, questions, remedy week, daily conduct, Vastu, family, rules), then **Your periods and what they do** (mahadasha, sub-periods and every pratyantar from now to the end of the next sub-period, each with the timeline model's reading for money, work and the asked areas, and how the plan treats that period's planet) and **Each planet: how it works and how we treat it** (sign, house, strength, role for the lagna, houses it rules, planets with it, its drishti cast and received, the periods it runs, DO steps with the system each comes from, optional Vastu, don'ts, how many usual remedies are left out, expected result with a day-30 check, and the channel), then doshas, Lal Kitab and numbers. The complete report carries the same two chapters in Part 2. Data: `astro-engine/engine/planet_mechanism.py` via `report_pack.py`.

Reading order in the complete report (what the reader cares about comes first):
1. Your snapshot 2. Where you are now (period, month, year) 3. Your life areas 4. Simple remedies 5. Who you are 6. Your chart in detail 7. Your life timeline 8. About this report.

Full template and theme rules: `tarot-talk/kundli-report/TEMPLATE.md` in the repo.

## 0. Where the report comes from (rule)

- Drishti is whole-sign (BPHS 26): all planets the 7th, Mars 4/8, Jupiter 5/9, Saturn 3/10; Rahu and Ketu 5/9 is common practice and is labelled so. Period readings never cover health, mind or children (care only).
- With date, time and place, every chart chapter reads the **deep model** (`astro-engine/engine/report_pack.py`): six-fold strength with each planet's role for the lagna, classical yogas weighed by their weakest planet, house lords (BPHS 24), work direction (Phaladeepika 5), the 7th-house chapter, the Tajika year chart and Yogini dasha, transits with vedha and Ashtakavarga points, a birth-time check, good days to begin remedies, and a "For your astrologer" appendix. The web page (no Python) shows the simple view and says so.
- Consultant tools in the same repo (run with python3 from `tarot-talk/astro-engine/engine`): `prashna.prashna(question, when, lat, lon)` for a question chart, `readings_extra.rectify(...)` to test a doubtful birth time against the client's life events, `matching.match(...)` / `synastry(...)` for two charts, `festivals.year_calendar(year, lat, lon)` for festival and vrat dates, `lal_kitab_rules.analyse_teva(...)` for the Lal Kitab teva. Use them when asked; their results are guidance, never a verdict.
- `rules/factors.py` records, for every built factor, whether it reaches the report or is kept out on purpose (with the reason); a test fails if any has no decision.

- This skill holds **no copy** of the engine, the remedies or any report text. Only this file and `scripts/kundli.sh`.
- Every run, `scripts/kundli.sh` takes the live AI repo (the session's copy, or a fresh clone of github.com/ashish91aggarwal-alt/AI), builds the engine from `src/` and the **remedy rulebook** (`tarot-talk/astro-engine/rules/remedy_rulebook.json`, rebuilt from its Python sources each time), runs `test_model.js`, `content_gate.js` (nothing lost from the full copy) `client_gate.js` (client copy: length, no jargon or fear words, no repeated lines, safety and honesty lines) and `astro-engine/tests/test_remedy_bank.py` (every remedy table in the engine is in the remedy bank, `astro-engine/rules/remedy_bank.csv`), and only then makes the report.
- If the repo cannot be reached, or a gate fails, there is **no report**. Say so; never write a report by hand or from an old file.
- The rulebook is the only place remedy text lives: planet persona and fault remedies, daan, seva, worship, Lal Kitab, Vastu, family ties, classical practice per life area (Rin Mochan for debt ...), transit advice. Change remedies only in its Python sources in the repo.

## 3. Run it

Needs Node 18 or newer. PDF also needs Python with Playwright (Chromium).

```
bash scripts/kundli.sh --name "Full Name" --date 1995-02-14 --time 10:20 --place Jaipur \
  --scope complete --out "Kundli report Full Name.pdf"
```

- The default deliverable is a PDF. The file type follows `--out` (`.pdf`, `.html`) or `--format pdf|html|text|json`.
- If Playwright is missing the command leaves the HTML report and says so. Send that, or install with `pip install playwright && playwright install chromium`.
- Leave out `--time` or `--place` when not known.
- `--notes "client's own words"` is read by a safety gate first: crisis or violence stops the reading and shows only safety steps.
- `--minutes 20 --budget free|small|any --preference both|secular|devotional --faith hindu|other --flags pregnant,medical,minor,breastfeeding,eating` shape one manageable plan (once / daily / weekly, review on day 30, stop rules).
- Your questions opens with one card per planet pressing on the questions, always in four steps, each heading once: (1) who the planet is (role, what it looks after, best and strained side), (2) how it behaves in this chart (sign, house in plain words, houses it manages, planets with it, each fault as a plain-word metaphor and what it can show as), (3) your strategy (rules, why, a day-30 yes/no check), (4) what to do (green tags = in the plan, grey = extra with how often). A 'How to read the cards' box explains houses and tags once. No jargon without its meaning. Persona data: `scripts/astro-engine/rules/planet_persona.json`.
- Every plan ends with a fallback ladder: rate each problem 0-10 on day 1 and day 30; if steps were not done, shrink the plan; if done and no change, plan 2 adds professional help and swaps in the next-best steps; day 60 brings a full review with Sakshi and a second professional opinion. Never escalates to costly pujas or gems.
- Lal Kitab house remedies (free web source, safety-filtered, rules/lal_kitab.py) appear as optional folk tradition only for a planet the area is calming.
- `--problems "money, health"` adds "Your questions" right after the snapshot (scopes `complete` and `life`). `--gender` sharpens marriage readings.
- Place not found: pass `--lat 28.79 --lon 76.14 --tz Asia/Kolkata` (or `--tz 5.5`).
- Where the person lives now: `--live-place Mumbai` (or `--live-lat --live-lon --live-tz`). All good-day times (remedy start, loan repayment, job, business, home, travel, study) are local to it; default is the birth place. Ask for it when the person lives in another city or abroad.
- "Good days to act" (report, Part 1): the next three clean days in 90 days for the step each worry asks for (repay a loan: Tuesday, Sankranti or Vriddhi yoga in the Mars hour; job, business, home, vehicle, travel, study: the Muhurta star lists), checked for Rikta tithi, bad yoga, Bhadra, eclipse, Kharmas and the person's own star and Moon. Elective timing only: never for marriage, children, health or the mind, and it never promises the result. The long-range dasha "good period" model stays in Sakshi's copy (it did not beat chance).
- `--format text` gives a chat or WhatsApp version.
- Reports look forward from today: the current year starts from this month (in December the month part covers it), and the dasha timeline, sub-periods, Sade Sati and sky events leave out what is already over. Add `--past` to include them; `--scope year` for a named year and `--scope transition` show the whole year as asked.
- `--year 2027 --month 3` choose the period for the year and month parts. `--today YYYY-MM-DD` fixes "now" for a repeatable run.

## 4. Deliver

When the person asked questions (`--problems`), the run writes **one report** for the client plus a private note for Sakshi (owner's decision, 6 Dec 2026, after studying AstroSage's layout):
- `Name.pdf`: the **report**, phone-shaped, in two parts.
  - **Part 1, Your reading and remedies** (about 23 pages, held to the phone-reading rules by `client_gate.js`): each worry answered by the chart itself (`astro-engine/engine/jyotish_diagnosis.py`): where it is **leaking, burning, blocked or not building**, what is **on your side**, **Jyotish remedies aimed at those planets** and **conduct from the chart**, each with its reason; then one remedy chapter (owner, 6 Dec): 1 remedy week (prayer and giving by day, opening with the 0-10 score and never-borrow line), 2 living it every day, 3 home and Vastu (fresh page, every planet behind the worries, up to 6, plus the ruling planet), 4 family, ancestors and nature (Lal Kitab ties, the 43-day Lal Kitab remedy, rin, tree; left out in secular mode, logged), 5 good days to begin and to act, 6 rules and the day-43 check; then planets in two lines with favourable basics, months ahead, care, talk to Sakshi.
  - **Part 2, Your chart and calculations** (data only, from birth, no verdicts; AstroSage-style calculation block): glossary, birth details (place, ayanamsa, sunrise), Avakahada chakra, birth panchang, kundli with planet tables (R, star lord, state), Moon chart, Bhava Chalit, Navamsa, house lords, 16 divisional charts, yogas, Ashtakavarga (BAV, SAV), KP cusps, planets and significators, technical numbers, elements, Vimshottari and Yogini dates, Sade Sati dates, numbers.
- `Name (Sakshi guide).pdf`: **private**, Sakshi's only document (owner, 6 Dec). First the **live consultation guide** (English): read-first safety box (crisis, abuse, low mood), 1 opener (their words first), 2 a look back (past periods that test the birth time, with the re-check process), 3 who they are (rising sign, Moon, strengths, habits to watch), 4 where they are now, 5 their worries one by one, 6 what the chart shows that they did not ask (at most 2, never-raise list), 7 remedies walk-through, 8 closing. Each item: Ask first, then Say, Chart basis (not read aloud), Avoid; common client questions with ready answers. Then the **reference**: what the report told the client, everything left out (and why), the dasha forecast per area (not for the client: it did not beat chance), and the interpretive chapters. Data: `astro-engine/engine/consult_guide.py`.
`--copy client` or `--copy sakshi` makes just one. Without questions there is one report (the full report).

1. Send the report. Give a short summary in chat: one line per question (its tone and the first step), the current phase, and the one remedy.
2. If the report shows the birth-time check (Part 2, Birth details), tell the person plainly and ask them to confirm the birth time.
3. For a consultation, Sakshi follows her guide from section 0 (safety) to 8 (closing); the reference at the back has every detail.

## 5. Rules that do not bend

- Never change numbers, dates, signs or tones by hand. If something looks wrong, rerun or report the bug.
- Never add a prediction the engine did not write. No death, illness, accident, divorce or pregnancy predictions. The Kundli Phal (owner 9 Dec 2026) speaks directly ("you are", "money will be under pressure in this period") under one clear disclaimer; other scopes keep "tradition reads this as".
- No fear, no secrecy, no guaranteed results. No medical, legal or investment advice.
- Health, mind, children, parents and safety questions keep their care line as printed (doctor or counsellor first, no disease, death or accident predictions).
- No gemstone, costly puja or yantra from a report. Remedies are the free ones the engine prints.
- The owner's tests found that astrological timing does not beat chance on public birth data. The report is traditional guidance for reflection, and it says so. Do not present it as a tested forecast.
- A client's birth details are private. Never put them in the public repo, in project docs, or in memory. Delete the working copy when the person asks.
- CTA stays as printed: WhatsApp 70429 07118, guidance from ₹99.

## 6. What makes this better than the big sites (keep it that way)

- Reader-first order: the answer and the present come before the chart tables.
- Depth follows the details given, with a "Locked" note saying what the next detail adds.
- One strength score feeds every part, so parts cannot contradict each other.
- Edge warnings for birth-time sensitivity instead of silent guesses.
- Two transit layers named separately: base tone from slow planets, month movement from fast planets.
- No source labels or chips on the page (owner's decision). The honesty lines live in "About this report". Do not add badges back.

## 6b. Theme (owner approved direction: not blue, research-led)

- Dark text on a light ivory ground. Reading studies favour dark-on-light for normal vision.
- Body text 17px, line height 1.6, lines near 65 characters. Never shrink body text below 16px.
- The report PDF uses a **phone-shaped page** (108 x 192 mm, about 400 px wide) so a phone shows it at full size with no pinching: body 19px, notes 17px, nothing below 15.5px. Sakshi's copy stays A4. `--page phone|a4` overrides.
- Every text colour must reach 4.5:1 contrast on its background. The check list is in the repo's `tarot-talk/kundli-report/TEMPLATE.md`.
- Kumkum maroon for the header, titles and the one main button. Haldi gold for rules. Green, amber and terracotta only for the three tones, always with the word next to the colour.
- Fonts: Mukta for body (Hindi and English in one family), Rozha One only for the big titles.

## 7. The web page and the engine

- Web page: the "Kundli Report" artifact. Its source is the repo's `tarot-talk/kundli-report/site/index.html`; publish it with `dist/kundli_engine.js` and `dist/cities.json` from a fresh build.
- Engine source, build and tests live in the AI repo at `tarot-talk/kundli-report/`. Change report wording or layout only in `src/`, and remedies only in the rulebook's Python sources in `tarot-talk/astro-engine/rules/`. Then run `node build.js`, `node test_model.js` (0 sign, house, nakshatra and dasha-lord mismatches) `node content_gate.js` (must print PASS; an intended removal needs `--accept` and a reason in the commit) and `node client_gate.js` (must print PASS). Republish the page from the fresh `dist/` build.
- The page makes its PDF in the browser (html2canvas and jsPDF) and cuts pages only between cards, rows and blocks. The skill makes its PDF with the repo's `dist/to_pdf.py`.
- Never edit `dist/kundli_engine.js` by hand and never keep a copy of it anywhere; it is rebuilt on every run.

## All 22 checks (Ashish, 1 Jan 2027)

Every run also works through the 22 checks of `astro-engine/engine/full_check.py` for each life area. No report is written if one is missing.
The private sheet `<report>.22-checks.md` is saved beside the output: read it before writing, use what bears on each point, and never let a
reading stand against a clear majority of the checks without saying so. The sheet is for Ashish and Sakshi, never for a client. It names what is
still needed (the person's past events). The other person's chart is added only when the question is about them.
