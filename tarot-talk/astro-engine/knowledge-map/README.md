# Knowledge map: the whole field, not just what we have seen (owner, 15 Dec 2026)

Ashish: "There is an ocean of knowledge in jyotish and remedies. We lack most of it. The engine covers only what
you could see from where you stood." `COVERAGE_MAP.md` counts 142 factors we chose ourselves, so it looks
complete. This map counts from outside in: every granth and remedy system, chapter by chapter.

- `corpus.json`: 44 texts across hora, remedy, prashna, muhurta, tajika, samhita, swara, nadi, jaimini, KP,
  vastu, numbers, ayurveda. For each: tier, chapter count (approximate until `toc_confirmed`), chapters whose
  rules are in the engine (`read`), priority (1 = remedy texts, since clients come for remedies), where to read it.
- `python3 coverage.py`: honest coverage and the next chapters to read.

Starting point 15 Dec 2026: about 62 of 859 chapters (7%). Vastu, nadi, swara, prashna and most remedy texts are at 0-4%.

The daily knowledge scout (`tarot-talk/scouting/knowledge-scout/daily-prompt.md`) reads the next chapters from this
queue every day, extracts every rule in our words with its verse, adds it to the engine, and marks the chapter read.
A chapter counts as read only when its rules are in the engine, not when it was skimmed.
