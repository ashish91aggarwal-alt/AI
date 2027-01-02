---
name: padmini
description: Use when asked for a "padmini" report, or for every planet's good and bad side with dos, don'ts and remedies explained as full inference chains (problem, cause in the chart, rule, solution, how it helps, how the engine chose it) from a person's birth details, for Tarot Talk By Sakshi.
---

# Padmini: every planet, good and bad side, as inference chains

A planet-by-planet report. For each of the nine planets it gives the strengths to keep and the problems to reduce. Every item is one **end-to-end chain**. Remedies come only from engine rules. Gems, daan and prayer appear only where the balance check allows them.

The owner's rules behind it (Ashish, Dec 2026):
- Nothing goes in that an engine rule does not give.
- No one-line points. Every item explains what the problem is, what in the chart causes it, the rule linking the two, the solution, how it helps, and how that solution was derived.
- Items without a full chain are dropped.
- **A solution is a remedy a granth gives, with its verse and its weight** (23 Dec 2026). A habit or a money tip never stands as the solution. See "Granth remedies" below.
- Every planet, house and finding is covered, even if nobody asked about it.

## What makes two runs agree

There are three steps. Only step 2 is written by you.

1. `padmini_data.py` dumps every engine layer to one JSON file. The same engine commit, inputs and `--today` always give a byte-identical file. **Never edit it, and never write a number that is not in it.**
2. You write `CHAINS.json` (format below) from that file only.
3. `padmini_build.py check` is the gate. It fails if:
   - a planet has no section;
   - a chain field is missing or under 5 words;
   - a rule names no book or engine rule;
   - a ref does not exist in the data;
   - any of these appear:
     - a gem that is not marked never;
     - daan or prayer for a planet whose balance says no;
     - a third prayer at the same time (B7);
     - a strength number that is not the engine's;
   - an engine finding is neither covered nor dropped with a reason. Findings are every fault, every shown book trait, every wealth rating, and every yoga;
   - an item names a personal fact that was not declared (tarot, clients, reels, wife and similar words, plus the `words` of each context entry);
   - a solution is not a granth remedy, misses its verse, gives a wrong weight, or uses one the balance holds back without saying so;
   - the heaviest allowed remedy of a planet is used nowhere in its section;
   - a `TODO` from the template is left.

   `render` refuses to write the report until the check passes.

## Steps

1. **Environment.** System Python 3.13 cannot build pyswisseph. Use a venv:
   ```bash
   python3 -m venv /tmp/venv && /tmp/venv/bin/pip install pyswisseph numpy scipy pandas scikit-learn pytest
   cd <repo> && git pull
   ```
2. **Data.** Take the name, date, time, place (lat, lon, tz) and gender. Ask once for anything missing. A guessed birth time is not allowed: without a time, stop and say so. Pin `--today` to the day you run.
   ```bash
   /tmp/venv/bin/python tarot-talk/padmini/padmini_data.py --name "<Name>" --date YYYY-MM-DD --time HH:MM \
     --lat <lat> --lon <lon> --tz 5.5 --gender <male|female> --today YYYY-MM-DD \
     [--problems "money, debt, career, ..."] [--relation married] [--debt yes] [--preference secular] \
     --out /tmp/padmini_<name>.json
   ```
   It prints a one-line card per planet: house, sign, S, balance action and dose, and whether prayer and daan are allowed. Keep the sha256 and engine commit it prints.
3. **Read before writing:**
   - `cards.<Planet>`: the facts for each planet.
   - `problem_reading.balance` and `problem_reading.why_not`: what is allowed.
   - `classical.traits_shown`: book traits that passed the gates, with their verse refs.
   - `wealth.ratings` and `wealth.evidence`: the money dimensions, with their verses.
   - `pack.yogas`, `pack.mechanism`, `pack.lal_kitab`.
   - `cards.<Planet>.granth_remedies`: the remedies the books give, weighed. The solutions come from here.
   - `problem_reading.start_with` and `faults`: the faults to explain, and habit steps (for `support` only).
   - Print the checklist of findings you must cover:
     `python -c "import json,sys;sys.path.insert(0,'tarot-talk/padmini');import padmini_build as B;[print(k,'|',v) for k,v in B.coverage_targets(json.load(open('/tmp/padmini_<name>.json'))).items()]"`
4. **Start from the template:** `python tarot-talk/padmini/padmini_build.py scaffold /tmp/padmini_<name>.json CHAINS.json`.
   This writes the skeleton described in `TEMPLATE.md`: planets in the engine's order, with one TODO item for every finding. It holds no reading and no verse; you fill each TODO from the data. Findings the scaffold could not place (wealth ratings, pattern yogas) are listed under `_place_me`. Put each one into an item, `yogas` or `dropped`, then delete `_place_me` and `_facts`.
   **Facts about the person** that are not in the chart (their work, marriage, family, platform) go in `context` with their source, for example: intake form, earlier chat, or what you know from this project. Every item that uses one gets `"uses_context": true`. The report then shows them openly in a "What this report knew about you" box. If you have no such facts, write neutral examples.
5. **Write CHAINS.json.** Follow the format and writing rules below. Copy the structure of the worked example: `/mnt/project-files/padmini/examples/ashish_2026-12-20.chains.json`, with its rendered `.md` beside it. It is a real client's chart, so it stays in the private project files and never goes in this public repo.
6. **Gate:** `python tarot-talk/padmini/padmini_build.py check /tmp/padmini_<name>.json CHAINS.json`. Fix every FAIL by changing the text or dropping the item with a reason. Never edit the data or the gate to get a pass.
7. **Render:** `python tarot-talk/padmini/padmini_build.py render DATA CHAINS OUT.md`. Then make a Claude Doc from OUT.md. The person reads a Doc, not a file. Keep the doc and the chains file in the private project files (`/mnt/project-files/padmini/<name>/`), never in the repo.
8. **Independent review.** Before sending, have a separate helper read the doc against the data file. It answers two questions: does any claim lack a source in the data, and does any item read as a bare point?

## Granth remedies (data version 3, 23 Dec 2026)

Owner: "Most of the solutions are nothing but commercial/financial advises or general habits. Nothing looks from the granths with
proper weights." `cards.<P>.granth_remedies` (from `astro-engine/engine/granth_remedies.py`) lists every remedy the books give for
that planet in this chart, heaviest first: id, `ref` (book and verse), the step, `kind` (prayer, vow, daan, conduct), `weight` 0-100
with its `parts` (the chart's call x the book x the fit x agreement), and `status` allowed or held with `held_why`.

- Every `problem` item carries `granth: [ids]`, names the verse and `weight N` in the solution, and its live acts carry the row's `id` and `kind`.
- Pick by cause: when another planet does the harm (it aspects, joins or hems in), its own remedy is the solution, even in this planet's section.
- A held remedy may be shown, with the words "held back" and the reason. Never give it as a live act.
- When nothing is allowed, say "Nothing usable now" and name what is held. When the books give nothing at all, use `granth_none` with the reason. Never fill the gap with a habit, and never attach a verse that does not give that remedy.
- If the text's condition is only partly met, say so (example: a sub-period remedy the verse gives for a 2nd or 7th lord).
- If you join two texts, shorten a rite or choose the weekday yourself, say that it is our step.
- A `strength` needs no solution: cause and rule are its chain.
- `support` (optional) holds an everyday habit, printed under its own label. Leave it out unless the person wants habits.
- List the held remedies in a "For you to decide" section (`left_out_title`), so the person sees where the balance and the books differ.
- Remedy paths, home corners and other habit findings can be `dropped` with that reason.

## Granth readings and the ten other sides (data version 4, 23 Dec 2026)

Owner: "Add complete proper readings from the granths", then "Is only by planets complete path?" and "Add all". `padmini_data.py` now writes `granth_readings` (from `astro-engine/engine/granth_readings.py`):
- `planets.<P>.rows[]`: every old-book verse that fires for the planet: `ref`, `cause`, `text` (English meaning), `weight` (its parts in `parts`), `cut` (a private clause was left out). `lagna`, `combinations` and `period` hold the rest. `summary` counts what is printed and what is not, with the reason.
- `views`: ten sides: `lagna`, `houses`, `combinations`, `birth_day`, `dasha`, `gochar`, `divisional`, `ashtakavarga`, `jaimini`, `lal_kitab`.
- `view_remedies.<view>`: `rows` (granth remedies for that side, ids `view:<view>:<x>`) and `none` (a sentence for a side where the books give no remedy).

The gate, for `data_version` 4:
- Every planet section has `granth_says`: `{"text": prose of 25 words or more that names at least 3 verses, "verses": [row ids]}`. Quote good and hard verses, say where books disagree, and end with a fair reading.
- `views` covers all ten sides, each with a `summary` and at least one item. Items follow the same chain rules as planet items. A problem takes `granth` ids from the planets or from `view_remedies`, or `granth_none`.
- Prayers in the sides count toward the same two-prayer cap.

Rules the gate cannot check:
- Say only what the row's `text` says. If a verse is for another condition than your cause (D9 against D10, 12th from the Sun against the 12th house), name that condition.
- Do not say "all books agree" without counting the rows.
- `views.points_to` is the engine's tally, not a verse. Say so.
- By the panchang, a birth before sunrise belongs to the day before.
- `padmini_build.py annex DATA OUT.md` writes every verse. Put it in its own tab or doc beside the report.

## The ranked remedy list (24 Dec 2026)

Owner: "a list of individual remedies in the starting with its descending score with all the issues it fixes". `render` writes it right after the first paragraph of `intro`, for every report with `granth_remedies`: each remedy, its score (weight), every problem whose `granth` names it, and whether it is in the plan, allowed or held. You write nothing for it, so list in each problem's `granth` every remedy that truly answers it. Keep the birth line as the first paragraph of `intro`. Say "issues it is for", never that a remedy will fix them.

Owner, same day: "Mark important timings of each remedy like it fall on some day/period. Then mark safe to continue. Also add starting muhurat and procedure." The data now has `remedy_calendar` (engine/remedy_calendar.py, sources in its docstring), and `render` prints it under each remedy, after a list of dates to mark:
- **Important time**: the verse's own day with its coming dates, else the planet's weekday (custom) and its dasha time.
- **Safe to continue?** is read as "once started, may it go on without a limit": yes; yes until a count or period ends; swap only; no, held back.
- **Start muhurta**: first day that passes the start rules, for allowed remedies only. Prayers that wait for a place are dated from `review_date` in CHAINS.json (set it to 30 days after the first start).
- **Procedure**: the verse's steps with their reference; anything else is marked "(our step)".
- Lal Kitab asks for one remedy at a time, 40 to 43 days, with the same gap: never put two of them in the plan as "now".

## The connected layer (data version 2, 21 Dec 2026)

Owner: "connect everything with kundli, padmini and the 50-year report". `padmini_data.py` now also writes `connected`
(from `astro-engine/engine/connected.py`):
- `connected.remedy_paths[]`: goal -> planet -> channel -> steps -> when -> check -> fallback (remedy_path.py). Each card lists its paths in `cards.<P>.remedy_paths` (indexes).
- `connected.lore`: what the daily knowledge scout adopted (plus `bk_second_reading`: Bhava Kutuhalam planet states beside the engine's own, astrologer data only, dropped when the lagna is unstable): BPHS 24 house-lord verses (`house_lord_verses`, indexed per planet in `cards.<P>.lord_verses`), BPHS 25 upagraha verses, Brihat Samhita star class, nakshatra mukha, eight chara karakas, navatara, special stars; tier C items (paya, dasha-lord tara, D9 7th partner nature, SAV trikona) are labelled tier C and are never a verdict.
- `connected.deep`: book remedies (`cards.<P>.book_remedies` too), birth shanti, numerology, Tajika year, masa, Sade Sati detail,
  and `muhurta` (property dates, and `starts`: good dates in the next 90 days to join a job, start a business, buy property,
  move home, buy a vehicle, start a course, from the person's own tarabala/chandrabala; when no day passes every check, the
  nearest days missing one small check are in `second` with that check named).
- `cards.<P>.vastu`: the planet's home direction (rules/vastu16.py, tier C steps). `mode: add` only when the balance says to build
  the planet up; otherwise `keep_clean` (keep that corner clean, add nothing), the same B1 rule as the kundli's home chapter.

Added 22 Dec 2026: `paths` (engine/paths.py: each school read alone, then weighed; every firm part of life is a
`school:<axis>` target), `connected.transits` (slow planets now from the birth Moon: `transit:<planet>` targets),
`connected.life_story` (who helps: `help:who` target; sub-period dates; job list), `connected.rulebook` (area practice,
remedy-scout remedies, and the never-advise list: a live act matching one fails the gate).

Not in padmini on purpose: house-layout Vastu (needs plot size, facing, door and rooms: ask.py / vastu_layout.py run it when
those are given), prashna (needs a question asked at a moment), milan (needs a second chart; marriage verdicts are barred for clients).

New scaffolds are stamped `meta.data_version: 2`, and the gate then also requires every remedy path (`path:<i>:<planet>`),
every BPHS 24 lord verse (`lordverse:<house>`), every non-sensitive birth-shanti condition (`shanti:<condition>`), each
planet's home direction (`vastu:<planet>`, a `vastu` act) and each start-date list (`muhurta:<event>`) to be covered or
dropped with a reason. Remedy-path steps go in as `conduct`/`money`/`care` acts; book remedies keep the same
balance rules as every other prayer or daan (prayer_ok, daan_ok, two-prayer cap). Chains written before this (no
`data_version`) still pass with a warning.

## CHAINS.json format

```json
{
 "title": "<Name>: every planet, good and bad side, from the engine",
 "context": [{"fact": "what you know about the person that is not in the chart", "source": "intake form / earlier chat / the person said so", "words": ["optional extra words the gate should watch for"]}],
 "intro": "Birth line + one sentence on what the doc is",
 "planets": [
  {"planet": "Saturn", "title": "your strongest helper", "summary": "where it sits, what it rules, S, for/against",
   "granth_says": {"text": "what the granths say about this planet here, with verses", "verses": ["row ids"]},
   "items": [
    {"kind": "problem|strength",
     "title": "plain-words name of the problem or strength",
     "notice":  "what the person sees in life (no astrology words)",
     "cause":   "what in the chart causes it (placement, lordship, aspect, combustion...)",
     "rule":    "the rule linking cause to effect, with its book + verse or engine rule id",
     "solution":"the steps, concrete: what, when, how often, how long",
     "helps":   "the mechanism: why this step answers this cause",
     "chosen":  "which engine layer picked it, and why other remedies were not allowed",
     "granth":  ["graha_shanti:Mars:mantra"],
     "support": "(optional) an everyday habit, printed under its own label",
     "covers":  ["fault:Saturn:afflicted", "trait:hard_hearted", "wealth:surplus", "yoga:<name>|<members>"],
     "acts":    [{"type": "prayer|vow|daan|conduct (live, with id) | gem|puja (never)", "id": "graha_shanti:Mars:mantra", "name": "...",
                  "when": "now|next|later|never", "planet": "(if not this section's)", "instead_of": "(alternative, not an extra prayer)"}],
     "refs":    ["cards.Saturn.balance", "classical.traits_shown", "wealth.ratings"],
     "uses_context": false},
    {"kind": "plan", "title": "Why no <gem>, daan or puja for <planet>", "cause": "...", "rule": "...", "so": "...", "acts": [], "refs": []}
   ]}
 ],
 "views_intro": "...",
 "views": [{"view": "lagna", "summary": "what this side is", "items": ["same shape as planet items"]}],
 "yogas": [{"name": "...", "cause": "...", "rule": "...", "promise": "...", "steps": "which items activate it", "covers": ["yoga:..."]}],
 "yoga_intro": "...", "yoga_note": "...",
 "dropped": [{"covers": ["yoga:Paasha|"], "why": "the reason the engine cannot complete a chain for it"}],
 "left_out_intro": "...", "left_out": [{"title": "Gemstones, all nine", "text": "why, per planet, from why_not"}],
 "sources_intro": "...", "limits": ["..."]
}
```

## Writing rules (the gate cannot check these, so check them yourself)

- Order the sections protect first, then strengthen, then calm. Within each, highest S first.
- Every strength or problem needs a cause in this chart. Don't add generic planet lore.
- The cause names a planet, house, sign or lordship that is in `cards`. The rule names its book and verse, or the engine rule (balance P1, B2, B4 or B7, a fault rule, the catalog, wealth, a Lal Kitab house).
- Solutions come only from:
  - `cards.<P>.granth_remedies` with status allowed, heaviest first (data version 3);
  - the engine's conduct steps (`start_with`, `faults`, catalog) only in `support`, never as the solution.
- Never add a remedy because it is popular. Cinnamon on Shiva, for example, is in no rule.
- Balance decides what kind of remedy is allowed:
  - **protect** means conduct only;
  - **strengthen** with a borderline planet means conduct only, and no prayer until the birth time is checked;
  - **calm** for the planet that rules what is asked for (B4) means prayer, never daan;
  - at most two prayers run at a time (B7). Others go to "later", or "instead of" for an alternative.
- Each planet with a gem, daan or puja that people commonly suggest gets a "Why no ..." plan item, written from `why_not` and `balance.why`.
- Plain words. Explain each astrology term once. One inference per sentence.
- No dates or timing promises beyond what the engine gives.
- Limits section, always:
  - predictive accuracy is not established;
  - list the planets that need a birth-time check;
  - the engine cannot say how much money will come or when;
  - review after 30 days;
  - no step replaces a doctor, lawyer or financial adviser.

## Files

| File | What it does |
|---|---|
| `padmini_data.py` | Engine to one deterministic JSON |
| `padmini_build.py` | `scaffold` (the template as a TODO skeleton), `check` (the gate), `render` (Markdown in a fixed layout) and `annex` (every granth verse as Markdown) |
| `TEMPLATE.md` | The report's fixed shape and the rules for filling it (no readings or verses in it) |
| `test_padmini.py` | Gate tests. They need the private example, and skip without it: `PADMINI_EXAMPLE=... python -m pytest tarot-talk/padmini/test_padmini.py` |

## All 22 checks (Ashish, 1 Jan 2027)

Every run also works through the 22 checks of `astro-engine/engine/full_check.py` for each life area. No report is written if one is missing.
The private sheet `<report>.22-checks.md` is saved beside the output: read it before writing, use what bears on each point, and never let a
reading stand against a clear majority of the checks without saying so. The sheet is for Ashish and Sakshi, never for a client. It names what is
still needed (the person's past events). The other person's chart is added only when the question is about them.
