# Book rules batch 4: eight more books, 15 Dec 2026

Books: Sarvartha Chintamani, Jataka Tattva, Mansagari, Hora Ratnam, Laghu Parashari, Kalaprakashika, Nadi (Bhrigu Nandi Nadi, Deva Keralam), Jaimini Sutras (rules/corpus/*.json). Every rule was read and encoded by hand in a compact notation, then turned into JSON by a build script. Nothing was parsed from the text automatically.

## Counts
| Book | Candidates (rule/yoga) | Rules encoded | Entries | Period entries | Entries with traits |
|---|---|---|---|---|---|
| Sarvartha Chintamani | 1,132 | 175 | 220 | 122 | 216 |
| Jataka Tattva | 2,161 | 313 | 313 | 17 | 311 |
| Mansagari | 1,203 | 451 | 459 | 0 | 312 |
| Hora Ratnam | 979 | 88 | 88 | 0 | 73 |
| Laghu Parashari | 116 | 25 | 25 | 2 | 25 |
| Kalaprakashika | 182 | 17 | 32 | 0 | 25 |
| Nadi | 297 | 158 | 161 | 3 | 111 |
| Jaimini Sutras | 372 | 10 | 10 | 0 | 10 |
| **All** | **6,442** | **1,237** | **1,308** | **144** | **1,083** |

- 1,308 entries in total, with 2,978 condition branches; every branch has 1 to 4 atoms. The JSON file now holds 4,008 rules.
- Bundled verses are split with #a, #b and so on. The `rule` field keeps the corpus id, and each entry keeps its `ref` and has `"batch": 4`.
- Only advisable rules carry traits (advise true and no gate hit).
- Rules that are not advisable keep their condition only, for private sacred reading. Some advisable rules also carry no traits, where the verse gives nothing that a vocabulary key can say.

## Rules left out (5,205), by first matching reason (a keyword count, so approximate)
| Reason | Rules |
|---|---|
| Needs more than 4 atoms, an atom we do not have (empty or next occupied sign, "linked" lord-to-lord aspect, Moon-sign lord, hemming), or gives no usable result | 2,716 |
| Varga or amsa other than D9/D3 (saptamsa, dwadasamsa, trimsamsa, Vaisheshikamsa and similar) | 875 |
| Lifespan, death or arishta | 753 |
| Nakshatra, tithi, birth time, day or night birth | 270 |
| Degrees, combustion, retrograde, avastha or strength scores | 132 |
| Female chart (Jataka Tattva section S and others) | 112 |
| Counts of planets ("all planets in…", "three or more") | 102 |
| Karaka, arudha or other Jaimini devices | 102 |
| Transit, prashna or muhurta | 85 |
| Gulika, Mandi or upagrahas | 36 |
| Timing by age | 22 |

## New atom
- `from_planet [X, Y, n]`: X is in the nth sign counted from Y's sign (Y's own sign is the 1st). Both planets are weighed, and the @dasha/@bhukti stand-ins work.
- Used by the Nadi rules (for example Jupiter 2nd from Saturn) and by Jataka Tattva and Mansagari rules such as "Saturn 7th from Venus" or "Jupiter and Venus in trine".
- Tests in tests/test_classical_match.py:
  - five cases on the test chart
  - both planets are weighed
  - false when no dasha is running

## New trait keys
All four are natal vocab entries with client:false and no opposites:
- property_loss (home, -)
- technical_work (work, 0)
- career_changes (work, 0)
- ambitious (nature, +)

No period_vocab keys were added.

## How the rules were read
- "Benefic lord" and "cruel lord" of a house: the lagna list for which that house's sign is ruled by a natural benefic or a natural malefic.
- "Sign X on house n": the lagna is X counted back n-1 signs.
- "Linked" or "related": with, or aspected by. Where both sides are lords, only "together" is encoded, because no atom covers a lord aspecting a lord.
- Laghu Parashari good combinations: either together or in mutual aspect.
- Sarvartha antardasha rules: benefic sub-periods are Jupiter, Venus, Mercury and Moon; malefic ones are Sun, Mars, Saturn, Rahu and Ketu.

## Sample check (60 random batch-4 entries, seed 2026124, each re-derived from the rule text)
- 53 of 60 matched the text exactly.
- 4 were wrong and have been fixed:
  - jataka_tattva_F_128: Jupiter was missing from the benefics.
  - hora_ratnam_5_464: "Saturn navamsa" covers both Capricorn and Aquarius navamsa, not Capricorn alone.
  - jataka_tattva_T_3: the verse says "weak or debilitated", so a weak(@dasha) branch was added.
  - mansagari_4_127: the verse needs some planet in the 10th; this was added as nine branches.
- 3 encode only part of the verse on purpose, because the rest needs atoms we do not have:
  - sarvartha_chintamani_2_65: only the watery-lagna-with-benefic and Jupiter-aspect parts are encoded.
  - hora_ratnam_5_499: the nakshatra part is dropped.
  - sarvartha_chintamani_7_53: the "aspected by the 9th lord" part is dropped.

## Over-firing checks (200 random charts, one period each, seed 4040)
- Birth lines:
  - Lines per chart went up from about 3.3 to about 8.6. In the test sweep the median is 10 and the cap is 12.
  - No key shows in more than 20% of charts. The top ones are spiritual_study, eloquent, owns_vehicles, religious and intelligent.
- Period lines: wealthy rose from 34% to 54% at first. It is now 42%, after these fixes:
  - "wealthy" was removed from the generic house-lord dasha rules jataka_tattva_T_23, T_24, T_27, T_32 and T_33. Each of these fires for about 1 chart in 7.
  - "wealthy", "owns_property" and "owns_vehicles" were removed from sarvartha_chintamani_13_6 (a dasha lord in a friend's sign).
  - "wealthy" was removed from 13_5 (a dasha lord in its own sign).
- The rest of the rise comes from many period rules that each fire rarely. A period line needs only one book, so every new book raises how often period lines fire.

## Tests
- `python3 engine/classical_match.py --build-base` rebuilt rules/classical_base_rate.json (239 traits).
- `python3 tests/test_classical_match.py`: PASS (4,008 rules, 239 keys).
  - Sweep: lines per chart min 0, median 10, max 12; 1 chart with no lines.
  - Period sweep: median 4.
- Kundli-report gates were not run; none are listed for the classical lines.

## Limits and open points
- Jataka Tattva (2,161 candidates) was curated by section and only its clearer rules were encoded. Many small personality and family rules from sections B to H remain.
- Mansagari chapter 3 rules for houses 6 and 8 to 12 are mostly not advisable and were encoded only where the text is clean.
- Mansagari chapter 4 yogas beyond the selected ones were not encoded.
- Jaimini rules need karakas and arudhas, so only 10 natal-sign rules went in.
- Period wealthy at 42% is above the batch 3 figure (30% on a different sample). A period base rate, or two books for period lines, would fix this; that is an engine change for the owner to decide.
- Mansagari "planet in house" rules overlap with batch 1 books. They agree, so more lines now meet the two-book rule.

## Main-session decision (16 Dec)
Period "wealthy" at 42% after batch 4. Fix in `read_period`: one book is enough only when it is BPHS (main dasha
source); otherwise a period line needs two books. 200 random charts: "wealthy" back to 34% (pre-batch level),
period lines median 3, 55/200 charts with none.
