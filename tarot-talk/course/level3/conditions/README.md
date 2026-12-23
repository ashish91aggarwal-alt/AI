Condition lists of Level 3. `python3 ../lists.py en` and `python3 ../lists.py hi` (from level3) write them into the chapters, before the practice part.

- `NN.txt` (English) and `hi/NN.txt` (Hinglish): one file for each chapter. `## heading` starts a list, `condition :: meaning` is a row,
  `+` marks a special combination, `=` says what several conditions mean when they meet or disagree (printed as `!together`), `^` gives the outside books for the rows above it.
- `marks.txt`: for each list the weight and one sign per row (`+` support, `-` pressure, `~` mixed). `T` is a plain table without points. Lists are a, b, c in order, and `+` stands for the special combinations.
- `extras.txt`: what makes a row stronger (`~+`), weaker (`~~`) or cancels it (`~x`), in both languages.
- `cases.txt`: one weighed case for a chapter. `down=1` means that the first chosen row is weaker.
Rows come from the engine's rule files (astro-engine/rules/corpus) or from the book named in `^`. Change them here and never in the chapters.
- `weigh.txt`: for each chapter the meaning of much support | much pressure | both close.
- `closing.txt`: for each chapter the common mistakes (`- wrong :: right`) and the points to remember (`*`).
- `together-sources.txt`: outside sources of the `=` rows (`NN = row,row | source`). A row that is not named there is modern practice.
The quick notes print all of this from the main book with the kit line `%guide`: build the main book, run `python3 ../quick.py en|hi`, build the notes.
