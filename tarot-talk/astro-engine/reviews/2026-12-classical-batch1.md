# Review: classical book rules in the Tarot Talk astro engine (15 Dec 2026)
Reviewer: independent (Jyotish + code). No repo files edited. Scripts in /tmp/cl (sample.py, stats.py, sweep.py, base.py, five.py); sample dump /tmp/cl/sample.txt.

## Verdicts
| Area | Verdict |
|---|---|
| 1. Condition fidelity (80 rules, seed 2026) | FIX (small): 75/80 exact; 5 errors, 3 of them one systemic class |
| 2. Trait fidelity (same 80; 45 carry traits) | FIX (small): 4 clear drifts + 1 borderline |
| 3. Weighing logic vs cited verses | FIX: 2 real bugs, 1 dead-rule class, several citation and weight issues |
| 4. Client wording (147 client keys) | FIX (light): nothing hurtful or fatalistic; Hindi is firmer than English; a few awkward or edge lines |
| 5. Tests + 5 charts | PASS for the tests; the readings are sound but lean flattering (see below) |

## 1. Condition fidelity. Sample: `random.Random(2026).sample(rules, 80)`
Errors:
- saravali_b_22_45 (Sun in Sag/Pis aspected by Venus), saravali_b_28_13 and saravali_b_28_19 (Venus aspected by Sun): **these can never happen**. Venus and Mercury never sit 7th from the Sun, or from each other. The encoding is literal but the rules never fire. Across the whole file **45 rules** have such an impossible aspect, about 20 of them with client traits (saravali_b_22_12/14/43/45, saravali_b_26_13/17/23/25/35/41/47, saravali_b_28_22/25/28/31/43/48/51, jataka_parijata_d_12_28#b, jataka_parijata_gaps_15_79b#b). Commentators read these as conjunction. Map them to `with`, or mark them dead.
- bhrigu_sutras_5_1 (Jupiter in lagna, own sign): Sagittarius is left out, because `dignity_of` returns "moolatrikona" for it, not "own". The cause is a code bug (see B1).
- phaladeepika_a_7_26: only 3 of the verse's 4 raja yogas are encoded. "Malefics in 3/6/11 from the lagna lord or Moon" is missing, so the rule is over-narrow.
- Minor, no client effect: jataka_parijata_e_14_9#b has an "enemy sign" branch for the Moon that can never fire (the Moon has no enemies), and its combust clause is missing. bhavartha_ratnakara_1_1 encodes the "combination" as conjunction or mutual aspect only, with no exchange.
- Correct examples ("aspected" vs "joined" right in every sampled case): saravali_b_31_51, saravali_b_33_18, saravali_b_34_18 (alone + aspect), hora_sara_b_22_2#e (10th from lagna, Sun or Moon), jataka_parijata_d_13_2#a (in or aspecting the 5th), phaladeepika_a_10_6#a/#b.

## 2. Trait fidelity (same sample)
- saravali_b_30_58: "greater than his father" became `self_made` ("build your own way"). That is a different claim.
- hora_sara_b_22_2#e: "money through elder or teacher" became `guided_by_teacher` ("a mentor may shape your path"). The money source turned into mentoring.
- jataka_parijata_c_8_147#d: "deceptive, unsteady, miserable" became `secretive` ("keep things private"), which changes the meaning. The rule should not be advisable at all: "deceptive" and "miserable" slip past corpus_loader.GATE, which only catches "deceitful" and "misery".
- saravali_b_23_32: "superior among people" became `famous`. That overreaches; `respected` fits.
- Borderline: uttara_kalamrita_4_9#e, where "Ketu best in 3rd" became `fortunate` (a generalisation).
- Private keys only, but worth fixing: saravali_b_27_50 maps "high birth" to `happy_family`. hora_sara_b_21_34 (Mars in 8th, "left by wife and sons") is marked advisable.
- Everything else was a fair reading: brihat_jataka_b_17_6, saravali_b_26_9, saravali_b_23_24, saravali_b_22_6 and others.
- Policy point: every negative client line adds advice that is not in the books ("a simple budget helps", "gratitude helps"). The owner's rule says every line traces to a book. Either accept this as house style in writing, or drop the advice.

## 3. Weighing logic (classical_match.py) vs the verses in rules/corpus
Verified as correct:
- Saravali 5.25 (saravali_a_5_19): GOOD_W follows the fractions exactly.
- BAD_W follows 5.26 (saravali_a_5_20) in direction.
- Hora Sara 3.36 (hora_sara_a_3_22) is applied as combust = no good results.
- Phaladeepika 9.20 (phaladeepika_a_9_21): vargottama = own sign.
- Uttara Kalamrita 6.20-21 (uttara_kalamrita_6_24): nodes take their sign lord's strength.
- The BPHS natural friendship tables are correct.
- The aspects (7th, plus Mars 4/8, Jupiter 5/9, Saturn 3/10) are correct.
- The base rate reproduces exactly: recomputed p80 equals the stored value for all 202 keys.

Bugs and issues:
- **B1 (bug).** The `dignity: own` atom fails in a planet's moolatrikona sign. `{"dignity":["Sun","own"]}` can never be true, because Leo is classified as moolatrikona. Mars Aries, Jupiter Sagittarius, Venus Libra, Saturn Aquarius and Mercury Virgo (exalted) are missed the same way. That affects 26 rules, including bhrigu_sutras_1_37, bhrigu_sutras_1_45#b, bhrigu_sutras_5_1, brihat_jataka_b_18_13/35/39/55 and bhavartha_ratnakara_7_9. Fix: let "own" also match MOOLA (and exalted where the sign is also an own sign).
- **B2 (bug).** MIN_BOOKS counts a book even when its weight is 0 (the planet is combust or debilitated). In a 200-chart sweep, 10 of 1,114 client lines rested on only one book with weight > 0. Example: `eloquent` from jataka_parijata_c_8_144#a (1.0) plus saravali_b_30_53 (0.0). The report then prints "2 books agreeing". Fix: count only families with w > 0, or above a floor.
- B3: the 45 rules with impossible aspects (area 1) are dead weight.
- B4: Phaladeepika 9.20 is only half applied. Its retrograde clause ("exaltation-like results even in enemy or debility sign") is ignored. Phaladeepika 9.19 (phaladeepika_a_9_20) says a planet in a neutral sign gives "no marked result", yet BAD_W["neutral"] = 0.5 gives a neutral planet more bad result than its own (0.18) or a friend's (0.25) sign. Lower it, or justify it.
- B5: Uttara Kalamrita 7.9 is a prashna (query) verse; 7.8 shows the chapter is horary. It also gives friend's sign as half, against Saravali's quarter. Only the ordering is used. Cite it as support, not as the source.
- B6: In Brihat Jataka 17.13 (brihat_jataka_b_17_18), the sign-lord test is for **sign** results. The code applies it to the Moon in every rule, including house rules. The "lagna results follow the lagna lord" step (`@lagna`) is not in the corpus paraphrase of the verse, which names only "other planets". Check the translation or re-cite it.
- B7: Moolatrikona and exaltation are judged at sign level, so all of Leo counts as Sun moolatrikona (0.75) and all of Taurus as Moon exalted. This overstates them. Minor.
- B8: Tone-0 traits always weigh 0.5, whatever the dignity. That makes `lives_abroad` the most-shown line (46 of 200 charts).
- B9: Some `opposes` pairs are not real opposites: secretive vs truthful, self_disciplined vs low_energy, generous vs jealous. They can drop a good line wrongly. Separately, private keys (hard_life, health_watch) silently knock out client lines (enjoys_comforts was dropped in 3 of 5 test charts). Acceptable, but should be documented.
- B10: "Two books agree" is weaker than it sounds. Hora Sara, Brihat Jataka and Saravali share a lineage, as do Jataka Parijata and Phaladeepika.
- Only natural friendship is used, not the temporary or five-fold kind. This is an acceptable simplification; say so in the docstring.

## 4. Client wording (147 client keys)
- Nothing hurtful, fatalistic, caste-based or medical. Negatives are softened ("Watch-point").
- The Hindi is firmer than the English. It often drops "tend to / may" and states a fact: learned "हासिल करते हैं", intelligent "आप होशियार हैं", hardworking "आप मेहनती हैं", truthful "आप सच्चे और ईमानदार हैं", loyal_friend, owns_vehicles "सुख मिलता है", fortunate "किस्मत का साथ मिलता है", calm, gentle, polite. Add "अक्सर / प्रवृत्ति / हो सकता है".
- Awkward Hindi:
  - wealthy "धन ... आने की प्रवृत्ति रहती है". Try "धन और लाभ के अच्छे योग रहते हैं".
  - artistic "सच्चा कलात्मक पक्ष". Try "सचमुच कलात्मक पक्ष".
  - playful "चंचल" can read as fickle. Try "हँसमुख, मज़ेदार".
- Awkward English: communication_work "carrying messages" sounds dated; logical_mind "number-friendly".
- Edge lines against the no-health/family rule: healing_skill, home_needs_care ("peace at home"), respects_elders, happy_later_life. Consider making them private.
- Strong promises, though hedged with "tend to / may": wealthy, fortunate, famous, high_position. Acceptable as worded.
- report.js (`w_books`) prints only `l.en`; the `hi` lines are never shown, even in a Hindi report.

## 5. Test run and five charts
`python3 astro-engine/tests/test_classical_match.py` gives PASS (1,532 rules, 202 keys). In its 60-chart sweep, the median is 6 lines and 3 charts get no lines.

Five charts (built with analyse() and read(); script /tmp/cl/five.py):
| Chart | Lines shown | Note |
|---|---|---|
| 1988-03-21 06:15 Mumbai, Aqu lagna | 2 | change your mind often (−), kind. Balanced but thin; 13 clashes. |
| 1975-11-02 23:40 Delhi, Can lagna | 6 | worrier (−), dutiful, advisor, learned, impressive presence, high position. Good, believable mix. |
| 1996-08-15 13:05 Bengaluru, Sco lagna | 7 | All positive: eloquent, helpful, intelligent, generous, artistic, presence, respected. Flattering. |
| 2001-01-09 04:50 Kolkata, Sag lagna | 0 | 20 clashes drop everything; the client gets an empty section. |
| 1969-07-20 18:00 Kanpur, Sag lagna | 5 | fine things, successful, honest, artistic, kind. All positive. |

200-chart sweep (seed 777):
- Lines by tone: 80% positive, 10% neutral, 10% negative.
- 8% of charts get no line.
- Shown lines never contradict each other: one near-opposite pair in 200 charts (reserved with eloquent).

Judgement: the lines are sound and traceable, and they read like a gentle professional reading. But they lean flattering: the same praise words recur (leadership, wealthy, intelligent, fortunate), and the strict clash rule leaves some charts empty. Suggestions:
- Show a fallback line when the list is empty.
- Show at most one watch-point per chart when its score clears the bar.
- Fix B2, so that "books agreeing" counts are honest.

## Fix list, in priority order
1. B1: the `own` dignity atom should include the moolatrikona sign (26 rules).
2. B2: count only books with weight > 0 toward MIN_BOOKS.
3. The 45 impossible-aspect rules: remap them to conjunction or mark them dead.
4. Trait drifts: saravali_b_30_58, hora_sara_b_22_2#e, jataka_parijata_c_8_147#d (also add "deceptive" and "miserable" to the GATE), saravali_b_23_32, hora_sara_b_21_34 (advisable flag).
5. BAD_W neutral, the Moon sign-lord step, the lagna-lord citation, the UK 7.9 citation, and the retrograde clause of Phaladeepika 9.20.
6. `opposes` cleanup (secretive/truthful and the others). Hindi hedging; use `hi` in report.js; the edge keys go private.
7. Empty-section fallback, and decide the house policy on advice tails.

## Fixes applied (15 Dec 2026)
- B1 own-sign atom now accepts the moolatrikona sign. B2 a book at zero weight no longer counts.
- 43 rules with an aspect that cannot happen (Sun, Mercury, Venus aspecting each other) removed; impossible OR
  branches dropped.
- Neutral weight lowered on both sides (Phaladeepika 9.19); retrograde clause of Phaladeepika 9.20 applied;
  Brihat Jataka 17.13 applied only to rules naming a sign; the lagna-lord step removed (not in the text).
- Neutral-tone traits now need a planet able to give them.
- Trait drifts fixed: saravali_b_30_58, hora_sara_b_22_2#e, saravali_b_23_32. jataka_parijata_c_8_147 and
  hora_sara_b_21_34 set advise false in the corpus; "deceptive" and "miserable" added to the GATE.
- Opposes pairs removed: secretive/truthful, self_disciplined/low_energy, generous/jealous.
- Advice tails removed from watch-point lines (only what the books say); low_mood and home_needs_care hidden.
- Empty section now says so plainly instead of disappearing.
- Not done: Hindi hedging (Hindi not printed yet), phaladeepika_a_7_26 fourth yoga, uttara_kalamrita_4_9#e.
