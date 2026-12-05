# Final check: engine v1.3.0 reports (Neha, Priya, Rohit)

## Part A: Scholar

**Fixed (checked against the text and the engine output)**
- Neha: Saturn (viparita, 9th lord) no longer shown as damage; Venus now "not building" (combust), not "strong".
- Neha's Rahu in the 11th and Priya's Mars/Saturn in the 6th are no longer "burn".
- Priya: Moon no longer called strong; Mars is shown as the ruler of the marital home, with no in-law person named.
- Neecha bhanga is shown in the text (Neha and Rohit Jupiter).
- Rohit: lagna lord Saturn is supported, not "leaking"; Venus (yogakaraka) is now "on your side".
- One Lal Kitab remedy per report. Jupiter gets one direction (support). Debt safety line kept.

**Still open**
- Priya: Om Namah Shivaya now appears **3 times** on Monday (it was 2). Neha: Aditya Hridayam appears twice on Sunday.
- Missing supports: Gajakesari for Neha (the engine detects it, but a weak Raja yoga in the 6th with combust Venus is picked). Harsha yoga and Jupiter's aspect on the 4th for Priya.
- Rohit: there is no birth-time caution, though the lagna is at 2.9°. The exalted 6th lord (Moon in the 4th) is still not read for debt.
- Neha: the Jupiter MD is the 7th lord's own period, but it is shown only as "blocked, active now".
- No safety note on the oil lamp under a peepal (Rohit).

**New wrong fact (top issue)**
- The reason "X works for your chart" is false by the engine's own role table. It is used for Neha's Jupiter (role malefic) and Sun (malefic), Priya's Venus (malefic, badhakesh for Cancer) and Rohit's Jupiter and Mars (both malefic). The code supports any build lord or karaka (`support = p in build_lords_g or p in kar_g ...`), which is a defensible choice. The stated reason is wrong.
- Rohit: Mars "burns your savings" (it aspects the 2nd from the 8th), yet the report says "Support Mars, it works for your chart". This contradicts itself.
- Neha: Mercury is "strong, on your side" in Part 1, but Part 4 says "hidden part of the chart, gifts show late".
- Priya: Part 1 lists the Moon under In-laws, but the Part 2 In-laws block drops that line and still gives a Moon remedy.

**Unsafe:** nothing. All giving is small, and the doctor, distress and debt lines are present.

## Part B: Clients

| | This is MY chart | Trust remedies | Worth ₹499 |
|---|---|---|---|
| Neha | 7 | 7 | 6 |
| Priya | 7 | 6 | 6 |
| Rohit | 7 | 6 | 6 |

- **Neha:** "Mercury is strong, then two pages later its gifts come late. And my running period is shown as blocked, with nothing hopeful about it. Aditya Hridayam is listed twice."
- **Priya:** "Om Namah Shivaya three times on one Monday looks copy-pasted. Rahu 'burning' in my marriage house, with nothing gentle about my husband, worries me."
- **Rohit:** "Mars burns my savings, but I should support Mars because it 'works for me'? Which is it?"

## Verdict

**Ready for a real human phone read: YES**, with Sakshi reading it with the client, once fix 1 is made (a text change only). It is not yet ready as an unsupervised ₹499 PDF.

**Top 3 fixes**
1. **Make the support reason true.** Use "it rules what you asked about" (build lord) or "it is the natural giver of X" (karaka), never "works for your chart" when the role is malefic. For a planet that is both a burn line and a build lord (Rohit's Mars), choose one stance: a propitiation stotra plus conduct, worded as calming its haste.
2. **Remove repeats in the remedy week.** Merge remedies by deity and day, so there is one Shiva line on Monday and one Surya line on Sunday. Keep the Part 2 lines the same as the Part 1 summary.
3. **Fix the support and context picks.** Pick the yoga that fits the worry first (Gajakesari for marriage, Harsha for family) over a Raja yoga sitting in a dusthana. Do not call a planet "strong" when Part 4 calls it hidden or late. Add a birth-time caution when the lagna is under 3° or over 27°. Read the 6th lord's strength for debt, and say that the 7th lord's own period is traditionally marriage-supporting.
