Public test set (open data only)
- Birth times: Open Gauquelin Database (opengauquelin.org), 24,540 timed births from civil registers.
- Life events: Wikidata (via QLever), matched by surname + birth date: positions held / team start (career start),
  awards (career rise), marriages (spouse start), children's births, degrees. Month precision or better only.
- 8,211 people matched, 917 with >= 3 usable events (4,856 events).
- First result (02-12-2026): real chart 51.9 vs random birth time 52.1 (z = -0.36); direction 48% vs 50.5%.
  The current timing scorer shows no signal on public data. Next: screen single classical rules one by one.

Single-rule screen (02-12-2026): 2,565 people, 6,947 events, 15 classical rules x 5 event types (~70 tests).
- Only one rule passed both halves and beat random: career start in the MD/AD of the 10th lord
  (O/E 1.059, z 2.33; halves 1.073 / 1.048). With ~70 tests, ~3 such hits are expected by chance,
  so this is a candidate only and must replicate on held-out data.
- Children in the 5th-lord AD came LESS often than chance (O/E 0.85, z -2.19). Marriage in the 7th-lord AD: 0.90.
- Conclusion: none of the tested textbook timing rules shows a reliable effect on this data.

ML model (02-12-2026), engine/ml.py: 918,601 person-months, 6,959 events (public + 4 volunteers).
Split by person; 30% lockbox untouched; 5-fold CV on the rest. Metric = percentile of the true month (50 = chance).
- Age only (no astrology): 51-57. Real birth chart added: 49-54. Random birth time added: 48-52.
- Real chart is not consistently better than a random birth time. Adding chart features makes it worse than age alone (noise).
- Only candidate: marriage with boosted trees (real 53.8 vs random 49.5, 259 events) - too few events; recheck on lockbox when marriage data grows.

ML run 2 (02-12-2026): public data only. + marriage_end and career_end (Wikidata), + D9/D7/D10 features.
1,372,136 person-months, 10,395 events. Boosted trees, 5-fold CV by person, lockbox unopened.
Real chart vs random time: job start 52.2/52.3, career end 51.3/50.7, child 51.8/52.4, promotion 49.0/51.2,
marriage 50.0/50.4, marriage end 53.7/53.4. Age alone does as well or better. The earlier marriage hint disappeared with more data.

ML run 3 (02-12-2026): + KP significators of dasha lords (event house groups), Yogini dasha, Jaimini chara dasha.
209 chart features. Real vs random: job start 52.9/52.1, career end 51.0/52.0, child 51.9/52.0, promotion 49.7/51.8,
marriage 51.4/54.3, marriage end 52.1/53.2. No family of rules lifts the real chart above random. Lockbox still unopened
(nothing earned a final test). Astro-Databank blocks automated access (browser check), so Indian AA charts were not added.

Bhrigu Nandi Nadi test (02-12-2026): Jupiter/Saturn/Rahu transit over the natal karaka sign or its trines
(Venus-marriage, Jupiter-children, Saturn-career, Mercury-education). No birth time needed.
Real O/E 0.73-1.10, all |z| < 2.4, no rule above chance; control (another person's birth date) similar. No signal.

Free-text rules test (02-12-2026). Sources: Jagadeesan & Jothimani 2022 (BNN basic rules, CC BY 4.0, zenodo 7489854);
"Nadi Jyotisha Vol 1" (archive.org).
- Nadi progression (Jupiter 1 sign/yr, Saturn 1 sign/2.5 yr, Rahu 1 sign/1.5 yr backward) reaching the karaka sign:
  39 tests, all near chance except Rahu-progression on Venus sign for marriage endings (1.73, z 3.19, 204 events).
- Fresh replication on 12,212 NEW Wikidata people (12,565 marriage-end events, never used before): ratio 0.972, z -0.96.
  The hit was luck. Rule rejected.
- BNN Saturn-sign -> profession (8 rule groups, 24,540 Gauquelin births, adjusted for birth year): 2027 vs 2026.4, ratio 1.000.

Gochar test (02-12-2026): Ashtakavarga (SAV/BAV of transit signs), vedha (Jupiter/Saturn), Sade Sati, Dhaiya,
Mars/Sun transit on event house, tara of Jupiter/Saturn from birth star. 14 rules x 7 event types + pooled = 109 tests.
- Pooled over all events every rule sits at 0.98-1.03.
- Top hit: Dhaiya at marriage endings 1.50 (z 3.32). Fresh replication on 12,982 new events: 0.98 (z -1.07). Rejected.
- Weak candidate: Mars transiting/aspecting the event house, pooled 1.03 (z 2.32, random time 0.99). Needs timed fresh data to check.
