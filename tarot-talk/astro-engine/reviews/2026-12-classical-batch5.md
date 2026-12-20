# Book rules batch 5: Hora Ratnam (b), Nadi (b, c) and batch-4 leftovers, 16 Dec 2026 (IST)

Books: Hora Ratnam part b (hora_ratnam_b), Nadi parts b and c (nadi_b, nadi_c), plus what batch 4 left in Jataka Tattva, Mansagari (chapters 3-4) and Sarvartha Chintamani (rules/corpus/*.json). Same pipeline as batch 4: candidates by kind (rule/yoga) not already encoded, keyword screen (natal only: no transit, prashna, muhurta, lifespan, female chart), hand curation in a compact notation, a build script to JSON, max 4 atoms per branch, traits only for advisable rules (advise true and no gate hit), every entry `"batch": 5`.

## Counts
| Book | Candidates | After keyword screen | Rules encoded | Entries | Period entries | Entries with traits |
|---|---|---|---|---|---|---|
| Hora Ratnam b | 1,569 | 903 | 702 | 702 | 0 | 332 |
| Nadi b | 945 | 718 | 581 | 582 | 0 | 421 |
| Nadi c | 673 | 497 | 371 | 371 | 0 | 304 |
| Jataka Tattva (leftovers) | 1,848 | 1,254 | 205 | 207 | 0 | 196 |
| Mansagari ch 3-4 (leftovers) | 572 | 398 | 37 | 37 | 0 | 37 |
| Sarvartha Chintamani (leftovers) | 957 | 428 | 25 | 32 | 12 | 32 |
| **All** | **6,564** | **4,198** | **1,921** | **1,931** | **12** | **1,322** |

- 1,931 entries, 4,142 condition branches, every branch 1 to 4 atoms. The JSON file now holds 5,939 rules.
- 2,456 traits on 200 distinct existing keys. No new natal or period keys.
- Bundled verses are split with #a, #b (rule field keeps the corpus id).
- Non-advisable rules keep their condition only (for the private sacred reading).

## How the conditions were made
- Hora Ratnam b chapters 3-4 are short, regular lines ("Mars in Cancer aspected by Mercury", "Jupiter in Moon's drekkana", "Mercury debilitated"). Their conditions were drafted by a pattern reader on the rule's `for` field, then checked; the traits for the 329 advisable ones were assigned by hand. 10 irregular lines were encoded by hand. 201 lines did not fit any placement pattern (definitions, birth circumstances, method notes) and are out.
- Nadi, Jataka Tattva, Mansagari and Sarvartha rules were read and encoded by hand.
- Jataka Tattva, Mansagari and Sarvartha: only the advisable leftovers were read (572, 103, 147). The non-advisable leftovers (682, 295, 281) were not re-read in this batch.
- Nadi conventions: "X meets / reaches Y (first)" = meets_first; "Y next to / after X" = Y 2nd from X; "behind" = 12th; "exchange" = each in the other's sign; "X, Y, Z in that order" = X meets Y first and Y meets Z first.
- Nadi rules about relatives (father, mother, wife, children, siblings) carry only private family, marriage or children keys. Client keys stay only where the same verse gives a result for the native. Three were corrected in curation: nadi_b_92_4 (son abroad) and nadi_b_97_1 (father's income) now carry no traits, and nadi_b_223_3 (father's high post) now carries prominent_father only.
- Branches that cannot happen (a planet "with" itself after a lagna list, two signs for one planet, an aspect from a house the planet cannot reach) are dropped by the build.

## Rules left out after the keyword screen (2,277)
| Reason | Rules |
|---|---|
| Not advisable, not re-read (Jataka Tattva, Mansagari, Sarvartha leftovers) | 1,258 |
| Hora Ratnam b line is not a placement (definition, method, birth circumstance) | 201 |
| Read, not encoded: other vargas, shashtyamsa, strength types, named yogas with no condition, method notes (Sarvartha 122, Mansagari 65; reasons not logged one by one) | 187 |
| Needs more than 4 atoms | 144 |
| Other vargas, shashtyamsa or degrees | 94 |
| Needs an atom we do not have (lord of a navamsa lord, friendship of lords, hemming, node-axis sides, sign groups like "dry" or "commercial") | 110 |
| Female chart, transit, lifespan or counts of planets | 82 |
| No chart rule of its own (method, name only, cancellation note) | 71 |
| Other | 50 |
| No fitting or safe key (body marks, eating habits, caste or harsh wording) | 45 |
| Unclear text | 35 |

Keyword screen (2,366 candidates out before curation): avastha or strength 535, lifespan or death 552, other vargas 363, transit 246, timing by age 293, karaka 160, female chart 114, counts of planets 80, nakshatra 23.

## New atoms (engine/classical_match.py)
- `meets_first [X, Y]`: counting forward from X's sign, the first sign that holds any planet holds Y. X's own sign does not count. Used by 116 branches (Nadi).
- `empty_from [X, n]`: no planet in the nth sign from X. 51 branches.
- `lord_strong h`, `lord_weak h`: the lord of house h is strong or weak (the same strong/weak as batch 2). They are in HOUSE_ATOMS, so they are skipped when the lagna is unsure. 59 and 24 branches.
- 172 rules use at least one new atom.
- Tests: 12 new atom cases on the test chart; lord_strong / lord_weak need the lagna; both planets of meets_first are weighed; the lord is weighed for lord_strong.

## Sample check (60 random batch-5 entries, seed 5050, each re-derived from the rule text alone)
The re-derived condition was compared with the stored one on 20,000 random charts (same truth on every chart = match).
- 54 of 60 matched at the first check.
- 5 were wrong in the stored entry and are fixed:
  - jataka_tattva_G_155: Cancer as 5th is a Pisces lagna, not Scorpio.
  - jataka_tattva_G_139: a Jupiter sign as 5th is a Leo or Scorpio lagna (stored Scorpio, Aquarius).
  - nadi_b_125_2: "Mercury and Venus next" to Jupiter was missing.
  - nadi_b_213_1: split; the pandit result no longer needs Venus in Gemini (#a learned), the Venus part keeps wealthy (#b).
  - nadi_b_73_6: "Moon, Jupiter, Saturn in that order" was read as three signs in a row; now Moon meets Jupiter first and Jupiter meets Saturn first.
- 1 was my re-derivation error (jataka_tattva_G_190: Capricorn as 5th is a Virgo lagna; stored entry right).
- After the fixes, 60 of 60 match.
- The two lagna-list errors led to a check of every "sign as Nth" lagna list in this batch: jataka_tattva_G_130 was also wrong (Leo as 5th is an Aries lagna, not Capricorn) and is fixed. The others are right.

## Over-firing checks (200 random charts, one period each, seed 4040; before = batch 4 data and base rate)
| | Before | After |
|---|---|---|
| Birth lines per chart, mean / median | 8.6 / 10 | 9.4 / 12 (the cap) |
| Charts with no birth line | 2 | 2 |
| Most frequent birth key | eloquent, spiritual_study 19% | intelligent 18%, multiple_income 17%, religious 16% |
| Period lines per chart, mean / median | 2.4 / 3 | 2.4 / 3 |
| Most frequent period key | wealthy 38% | wealthy 38%, high_position 25% |

- No birth key is above 25% and no period key is above 40%, so no traits were dropped.
- 1,308 of the 1,873 birth lines in the sweep cite at least one batch-5 rule. A chart matches a median of 115 batch-5 rules (mostly Hora Ratnam sign and aspect lines).
- The 12 new period entries (Sarvartha) are single-book, so read_period needs a second book for them; period figures did not move.

## Tests
- `python3 engine/classical_match.py --build-base`: rules/classical_base_rate.json rebuilt (239 traits).
- `python3 tests/test_classical_match.py`: PASS (5,939 rules, 239 keys).
  - Sweep: birth lines min 1, median 11, max 12, no chart without lines.
  - Period sweep: median 4, 8 of 60 charts with none.

## Limits and open points
- Birth lines now reach the 12-line cap in most charts (median 12 in the 200-chart sweep). Showing fewer lines, or a higher base-rate bar, is an owner choice.
- The non-advisable leftovers of Jataka Tattva, Mansagari and Sarvartha (1,258) were not re-read. They would only add conditions for the sacred reading.
- The Sarvartha and Mansagari advisable rules that were read but not encoded (187) have no per-rule reason logged. Most need other vargas, shashtyamsa or strength types.
- "Waning Moon" is encoded as a weak Moon, which also includes a Moon in Scorpio.
- jataka_tattva_N_145 drops "Moon in Pisces" (5 atoms needed). Its lagna, Saturn, Mars and Sun parts are kept.
- Earlier oddity, not changed: hora_ratnam_5_582 (batch 4) has branches with the Sun in both the 8th and the 12th, so it can never fire.
