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

```bash
python3 -m venv /tmp/venv && /tmp/venv/bin/pip install setuptools pyswisseph numpy
/tmp/venv/bin/python tarot-talk/sacred/sacred_report.py --name "<Name>" --date YYYY-MM-DD --time HH:MM \
  --lat <lat> --lon <lon> --tz 5.5 --gender <male|female> --today YYYY-MM-DD --out "/mnt/project-files/sacred/<name>/"
```

It writes the report and a second file with every held-back rule that holds. No text is written by hand: do not add
lines, soften or sharpen them. Without a birth time, stop and say so.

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
