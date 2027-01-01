---
name: sacred
description: Use when Ashish or Sakshi asks for a "sacred" (or "secret") report from birth details - the private, astrologer-only reading of the rules held back from client reports, for Tarot Talk By Sakshi. Never for a client.
---

# Sacred report: what we hold back from clients

Private reading for Ashish and Sakshi. It takes the rules the client reports never show (death, illness, children, partner,
harsh labels, unsafe remedies), tests them on one chart, weighs them, and explains each one that stands out.

Owner's words: "keep dropped rules in sacred reading" (15 Dec 2026); "those rules and reporting and inference we left for
not showing to the client directly" (22 Dec 2026).

## Make one

The report people read is written in full sentences by you, from engine data, and passed through a gate. Ashish rejected
the raw engine output on 22 Dec 2026: "uneasy to read, short sentences, cut midway, not inferred properly with review".
Never send him the engine notes or a list of quoted verses as the report.

```bash
python3 -m venv /tmp/venv && /tmp/venv/bin/pip install setuptools pyswisseph numpy
D=/mnt/project-files/sacred/<name>; R=tarot-talk/sacred/readable.py
/tmp/venv/bin/python $R data --name "<Name>" --date YYYY-MM-DD --time HH:MM --lat <lat> --lon <lon> --tz 5.5 \
  --gender <male|female> --today YYYY-MM-DD --out $D/data.json
/tmp/venv/bin/python $R todo $D/data.json          # every marked finding, its rules and the other side
# write $D/reading.json (below)
/tmp/venv/bin/python $R render $D/data.json $D/reading.json "$D/Sacred report <Name>.md"     # runs the gate first
```

Then have a separate helper compare the report with data.json line by line, fix what it finds, render again, and give it as
a Claude Doc. `sacred_report.py` (same inputs, `--out $D/`) writes the engine notes and the list of all matching rules, for
checking a source. Without a birth time, stop and say so.

### reading.json

`name`, `on` and `lagna` (as in the data), `short` (about six sentences), `parts` (headings, in order), `items`, and `aside`
({finding key: reason in full sentences}). About ten items; every marked finding is in one item's `covers` or in `aside`.

Each item: `part`, `title`, `trust` (serious, mind, undecided, aside), `covers`, `rules` and `other` (rule ids for and
against), `school` (an axis, optional), `step` ({planet, text} copied from `steps`, or {theme, text} from `handle`),
`period: true` for the period item, and five fields in full sentences:
- `says`: what the books claim, retold completely in plain words. Many verses list several cases: tell only the part that applies.
- `cause`: which planet is where, and what that house or planet stands for.
- `against`: what in the same chart says otherwise, and how strong it is.
- `reading`: the conclusion you draw from both sides. Say "we read this as" when no rule says it.
- `helps`: why this step fits this planet and this problem.

What the reviewers caught on the first two charts, so check it yourself first:
- Several books repeating one placement are one voice. Count different placements, not verses.
- Compare the scores before writing "stronger", "equal" or "many". A finding's `against` can be about something wider (health, not long life).
- A finding's label can be wrong for its verse. Read the verse.
- Do not add life details, motives or habits that no rule gives.

## Rules

- **Never in this repo** (it is public) and never to a client. The script refuses a folder inside a git repository.
- **Never copy a line into** the kundli, padmini, 50-year or any other client report. `tests/test_sacred.py` fails if client code imports it.
- Lifespan, illness, children and family lines carry no dates. Do not work them out.
- Remedies meant to hurt someone or an animal are counted, not printed.

## How it decides (astro-engine/engine/sacred.py)

1. Held back = `corpus_loader.sacred_reading()`: marked never-advise by a reader or checker, or stopped by the word gate.
2. Each coded birth and period rule is tested on the chart. Rules with a part the test cannot see are counted, never read.
3. Findings are weighed with `coded_weigh` (book tier, agreement, how specific) and compared with 300 random charts.
   "Marked" = top fifth and two or more book families. "Very marked" = top twentieth. The opposite side is always shown.
4. The parts of life clients never see are also read school by school (`paths.py`).
5. Steps come from `remedy_path.py`, the same source the client reports use.

After corpus or coded rules change, rebuild the comparison (about 25 seconds) and run the test:
`python engine/sacred.py --base && python tests/test_sacred.py` in `tarot-talk/astro-engine`. The test fails when the comparison is out of date.

## All 22 checks (Ashish, 1 Jan 2027)

Every run also works through the 22 checks of `astro-engine/engine/full_check.py` for each life area. No report is written if one is missing.
The private sheet `<report>.22-checks.md` is saved beside the output: read it before writing, use what bears on each point, and never let a
reading stand against a clear majority of the checks without saying so. The sheet is for Ashish and Sakshi, never for a client. It names what is
still needed (the person's past events). The other person's chart is added only when the question is about them.
