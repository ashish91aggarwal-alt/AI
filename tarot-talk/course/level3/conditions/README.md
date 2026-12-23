Condition lists of Level 3. `python3 ../lists.py en` and `python3 ../lists.py hi` (from level3) write them into the chapters, before the practice part.

- `NN.txt` (English) and `hi/NN.txt` (Hinglish): one file for each chapter. `## heading` starts a list, `condition :: meaning` is a row,
  `+` marks a special combination, `=` marks a weighing step, `^` gives the outside books for the rows above it.
- `marks.txt`: for each list the weight and one sign per row (`+` support, `-` pressure, `~` mixed). `T` is a plain table without points. Lists are a, b, c in order, and `+` stands for the special combinations.
- `extras.txt`: what makes a row stronger (`~+`), weaker (`~~`) or cancels it (`~x`), in both languages.
- `cases.txt`: one weighed case for a chapter. `down=1` means that the first chosen row is weaker.
Rows come from the engine's rule files (astro-engine/rules/corpus) or from the book named in `^`. Change them here and never in the chapters.
