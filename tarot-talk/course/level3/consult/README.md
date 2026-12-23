# The six consultations (Chapter 42)
All six clients are made-up people. Their charts are calculated from the birth details in `people.json`.

1. `cd ../../kit; python charts.py ../level3/consult; python3 score.py ../level3/consult` writes `charts.json` and `score.json` (needs pyswisseph).
2. `python consult/consult_gen.py` writes `facts.json`: karakas, cusps, Nadi and Lal Kitab tables (needs pyswisseph).
3. Change the text in `en-42.src` and `hi-42.src`, never in `en/42.txt` or `hi/42.txt`.
4. `python3 consult/expand.py en` and `hi` write Chapter 42. Run them again after every change of the condition lists.

The remedies of the course are the `!rem` lines in the chapters. Chapter 41 explains how to choose one. Keep the same names in both languages.
