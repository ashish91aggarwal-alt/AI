# Lessons: misses caught by the owner, and the permanent check each became

| Date | Miss | Permanent check |
| --- | --- | --- |
| 2026-12-11 | Said "avoid Venus work", then suggested an apparel commission agent (still Venus work) | career_fit rule A + tests/test_career_fit.py |
| 2026-12-11 | Work scoring used only each job's own planets; house lords (Moon as 10th lord, Sun as 11th, Venus as 1st) were left out | coverage.py H*.lord items; life-path natal score includes house lords |
| 2026-12-11 | 61 of 147 career facts were unused (nakshatra lords, conjunctions, D9, yogas found by the engine itself, KP cusps, Jaimini points, Saturn return, varshaphal, Lal Kitab, numerology) | coverage.check() must be empty before a report |
| 2026-12-11 | Debt settlement and stock clearance were missing until the owner raised them | coverage.situation_items: an intake fact (debt / stock) forces those sections |
| 2026-12-11 | Two engine layers disagreed (month view "Feb 2027 money better" vs dasha view "care") and the report did not say so | plan rule 6: name both and reconcile |
| 2026-12-11 | Hard words (lumpier, ceiling, retainer, capital-heavy) in a client report | plain-language scan of every report |
