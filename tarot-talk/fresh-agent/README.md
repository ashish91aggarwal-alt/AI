# Clean engine for a fresh, blind reading

`clean-astro-engine.zip` is a copy of `astro-engine` (engine, rules, data, README) with no reviews, audits, samples,
tests or personal details. Give it to a new agent that must read a chart without earlier notes.

- It is a snapshot of main at `b21d2ee1`. After an engine change, rebuild it: copy `engine`, `rules`, `data`, `README.md`,
  cut `requirements.txt` to `pyswisseph` and `numpy`, search the copy for personal details, then zip.
- Birth details go in the prompt, never in this folder: this repo is public.
