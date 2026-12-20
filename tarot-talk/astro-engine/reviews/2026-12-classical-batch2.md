# Review B2: classical rules batch 2 (Tarot Talk astro engine), 15 Dec 2026
Independent reviewer (Jyotish + code). No repo files edited. Scripts and dumps are in /tmp/cl/rb2/:
atoms.py, stats.py, sample.py, sample.txt, aslord.py, fire.py, rates.json, impact.py, imposs.py, base.py, four.py.
Batch 2 has 678 rules, 288 of them with traits.

## Verdicts
| Area | Verdict |
|---|---|
| 1. Atom code, planets_in(), weights() | FIX: 2 real bugs (lords_exchange, planets_in for lord_in), 3 smaller gaps |
| 2. Condition fidelity (70 rules, seed 20261215) | FIX (small): 65/70 exact or acceptably narrow; 3 real errors, 2 minor |
| 3. Trait fidelity (same 70; 23 carry traits) | PASS: 0 drifts, 1 borderline |
| 4. Over-firing (300 charts, seed 4242) | PASS with notes: 11 rules fire in more than 40% of charts; all are literal to the text; 1 needs a decision |
| 5. Tests and 4 readings | PASS: tests pass, base rate in sync; readings are sound but lean flattering, and lagna-only lord rules ignore the lord's state |

## 1. Code (classical_match.py)
I ran 33 hand checks on made-up charts (atoms.py). These are correct:
- House lord, lord_in, lords_together (false when one planet owns both houses) and lord_with (false when the planet is that lord).
- lord_dignity: moolatrikona counts as own.
- lord_aspected_by, benefic_in, malefic_in, no_*_in and house_aspected_by_* (the 7th aspect plus special aspects, and a planet does not aspect its own house).
- strong and weak (combust handled), kendra, trikona, dusthana and lord_kendra/trikona/dusthana.
- Waxing Moon from longitudes. The benefic and malefic sets match the brief.

Bugs:
- **C1 (bug): lords_exchange checks planets, not houses.**
  - The code tests `LORD[sign[a]] == b and LORD[sign[b]] == a`. Mars, Venus, Mercury, Jupiter and Saturn each own two signs, so any Venus–Saturn swap counts as a "1–10 exchange" for a Taurus lagna, even when Venus sits in the 9th (Capricorn).
  - Test case: Taurus lagna, Venus in Capricorn, Saturn in Taurus. `{"lords_exchange":[1,10]}` returns True. The true exchange is 1–9.
  - Over 300 sample charts, 265 of the 385 exchange atoms that came out true were the wrong house pair (69%).
  - Rules affected: jataka_parijata_d_11_21 (trait `fortunate`) and bphs_w5c_83_38 (no traits).
  - Fix: `c.house(a) == v[1] and c.house(b) == v[0]` (keep `a != b`).
- **C2 (bug): planets_in() adds the lord of the house a lord sits in.**
  - For `lord_in: [10, 4]` it returns [lord10, lord4]. Only lord10 belongs there; the code treats both numbers as houses whose lords count.
  - The dignity of an uninvolved planet is then averaged into the weights.
  - In 1,490 firings of lord_in rules (300 charts), weights changed in 392 cases, by more than 0.2 in 260 of them.
  - Fix: for lord_in, take only `c.lord(v[0])`.

Smaller gaps:
- C3. Rules that name only the lagna come out as `@lagna`, with no planet and a flat 0.5 weight. Many batch-2 rules of the form "Venus as 11th lord" (lagna list) therefore ignore the lord's own state.
  - Example: jataka_parijata_e_15_71#e (11th lord Venus gives gains through women and luxury) was shown in test chart 1, where Venus is combust. Hora Sara 3.36 says it should give nothing.
  - Fix: tag these rules with the lord (e.g. `"lord_of": 11`), or have planets_in add lord(N) for them.
- C4. The Moon's strength is judged by sign only. With these atoms, a weak Moon is the Moon in Scorpio (it has no enemies and is rarely combust), and a strong Moon is the Moon in Taurus or Cancer.
  - In classical texts, Moon strength is mainly paksha (waxing or waning, near the Sun).
  - Four rules use it: jataka_parijata_e_14_8b#a/#b, hora_sara_b_24_43#a, jataka_parijata_d_12_48#d.
  - Suggest: strong Moon = waxing and not in Scorpio; weak Moon = waning or in Scorpio.
- C5. house_aspected_by_malefic counts the 5th/9th aspects of Rahu and Ketu, and the default treats Mercury as always benefic. Both are defensible, but the docstring should say so. With nodes counted, most houses get a malefic aspect in most charts.
- Note: when no phase is given, the default waxing rule makes a Moon in the Sun's sign waning and a Moon in the 7th waxing. Real charts pass longitudes, so this only touches hand-made charts.
- Note: lord_dignity uses raw dignity_of, which ignores vargottama and combustion. Text that says "strong lord" was encoded as an exalted/own/moolatrikona list with no combust check (e.g. phaladeepika_a_7_22#b). A `lord_strong` atom would be cleaner.
- Two rules contain a self-aspect that can never be true: jataka_parijata_e_14_77#c and #d (`aspected_by: [Jupiter, Jupiter]`). They had no traits. In 60,000 synthetic charts, no other batch-2 rule was impossible.

## 2. Condition fidelity: `random.Random(20261215).sample(batch2, 70)`
Real errors (3):
- **phaladeepika_a_7_9**: "strong lagna lord in the 2nd (not debilitated or in an enemy sign) with Venus".
  - It is encoded as exalted, own or moolatrikona only. A lagna lord in the 2nd is in one of those signs only for a Capricorn lagna (Saturn in Aquarius), so the rule is almost dead.
  - The text admits friend and neutral signs. Use: in the 2nd, with Venus, not debilitated, not enemy.
- **bhrigu_sutras_1_42#a**: "Sun in the 10th in a malefic sign or with a malefic: career obstacles".
  - It lists Aries and Leo as "malefic signs". Exalted or own-sign Sun in the 10th (with dig bala) is a classic strong placement, so this reverses the meaning.
  - The "with a malefic" branch is dropped.
  - Advise is false, so no client effect.
- **jataka_parijata_d_11_21**: "lords of the 9th and 1st in their own houses or exchanged, with or aspected by Jupiter: lasting luck".
  - It can never fire for a Sagittarius or Pisces lagna, where Jupiter is itself the 1st lord: lord_with is false, and lord_aspected_by needs Jupiter to aspect itself.
  - The exchange branch also has bug C1.
  - It fired 0 times in 300 charts.

Minor (dropped clauses, narrower but not wrong):
- phaladeepika_a_10_1#a/#b: drops "the 9th or own lord aspecting" and "from the Moon".
- bphs_w5a_18_7: drops the "7th lord in a sign of Saturn or Venus, aspected by a benefic" branch.

Also narrower but acceptable:
- bhrigu_sutras_6_15#b drops "afflicted".
- bhavartha_ratnakara_10_1 drops "aspected by the 10th lord".
- jataka_parijata_d_12_120 drops "benefic 9th".

Checked and correct:
- "As Nth lord" lagna lists: jataka_parijata_d_11_96 (Sagittarius, Capricorn), bphs_w5a_17_6, bphs_w5c_83_9 (5th Aries or Scorpio, so Sagittarius or Cancer lagna), jataka_parijata_d_12_122.
  - In jataka_parijata_d_12_122, the Jupiter branch is rightly dropped because it is impossible. For Aquarius lagna the "9th lord in kendra/kona" clause is rightly left out, because Venus is itself the 9th lord.
  - Regex sweep of all batch-2 "X as/being Nth lord" texts: 13 checked, all lagna lists correct. phaladeepika_b_16_29 drops the Saturn-as-9th-lord branch (advise false).
- Multi-planet yogas: Saravali 32/33 sets, JP 14.78–84, Brihat Jataka 23.7, 25.7.
- Houses counted from another house: jataka_parijata_d_13_12a#b, where 6/8/12 from the 5th becomes houses 10/12/4.
- Sharada yoga (bphs_w5b_36_11) and bphs_w5a_20_28.

## 3. Trait fidelity (23 sampled rules with traits)
- No drifts. Good examples:
  - saravali_b_32_72 ("masters senses" → self_disciplined)
  - jataka_parijata_e_14_84#c ("king-like, money-making farmer" → high_position, land_and_water_work, money_making_skill)
  - phaladeepika_b_16_6#a ("far-sighted" → strategic)
  - phaladeepika_b_16_7#g (Ketu: stammering → unclear_speech)
- Borderline: jataka_parijata_d_12_120 has "ornaments and vehicles from many countries", which was read as `gains_from_travel`.
- Advisable flags fit every sampled rule. Curse, illness and conduct rules are false with no traits.

## 4. Over-firing (300 charts from sample_charts, seed 4242)
- 11 rules fire in more than 40% of charts, 16 in more than 30%, and 28 in more than 20%.
- 251 of 678 rules never fire in 300 charts. These are mostly 3–4 planet yogas, so that is expected; only 2 are truly impossible (see C).

| Rule | Rate | Trait (client?) | Matches text? |
|---|---|---|---|
| jataka_parijata_e_14_69a#a | 63% | none | yes: 9th held or aspected by its lord or a benefic |
| phaladeepika_a_10_1#a | 62% | children_blessed (private) | yes; a broad "prospers" rule by design |
| brihat_jataka_b_23_1#a | 62% | children_blessed (private) | yes |
| phaladeepika_a_10_1#b | 59% | happy_marriage (private) | yes |
| jataka_parijata_e_15_53#b | 59% | questionable_conduct (private) | literal, but see below |
| jataka_parijata_gaps_13_36 | 57% | none | yes |
| brihat_jataka_b_23_1#b | 57% | married (private) | yes |
| bphs_w5a_16_16 | 44% | children_blessed (private) | yes |
| jataka_parijata_e_15_53#a | 43% | helpful (client) | yes |
| jataka_parijata_c_7_151 | 43% | famous, lasting_wealth (client) | yes; the base rate p80 absorbs it |
| bphs_w5a_16_30 | 40% | none | yes |

- All 11 are literal to their texts, and the client-facing ones are absorbed by the base rate step (recomputed p80 equals the stored value for all 233 keys).
- One needs a decision: jataka_parijata_e_15_53#b tags 59% of charts with "given to evil deeds".
  - It counts the Sun in the 10th as a malefic there. Most texts treat the 10th-house Sun (dig bala) as a strength.
  - It is private now. Keep it private, or set advise false. It should never reach a client.

## 5. Tests and four readings
- `python3 astro-engine/tests/test_classical_match.py`: **PASS** (2,115 rules, 233 keys). The 60-chart sweep gave a median of 6 lines and 8 charts with none. By tone: 283 positive, 26 neutral, 30 negative.
- Four charts (four.py; rules marked * are batch 2):
  1. 1992-06-04 09:30 Delhi, Cancer lagna, Moon in the lagna.
     - Lines: leadership, peace near water, astrology, respected position, love of travel, beauty/luxury work*, gentle speech.
     - Moon in own lagna justifies the water, travel and gentle-speech lines.
     - The luxury line comes from the lagna-only rule jataka_parijata_e_15_71#e (11th lord Venus) while Venus is combust (C3). With that fixed, it would likely be held.
  2. 1983-12-25 02:10 Mumbai, Libra lagna, Venus in own sign and Saturn exalted in the 1st (Malavya + Sasa).
     - Lines: 8, all positive (position, leadership, fine things, self-made, wealthy, eloquent, cheerful, learned).
     - The strong lagna justifies them, but there is no watch-point despite Mars in the 12th, a combust Jupiter, Rahu in the 8th and a waning Moon. Flattering.
  3. 2004-09-17 17:45 Chennai, Aquarius lagna, Sun, Mars and Jupiter in the 8th.
     - Lines: pride (−), helpers, artistic, trade. Modest and believable.
  4. 1965-04-08 11:20 Lucknow, Gemini lagna, Sun/Mercury/Venus in Pisces in the 10th.
     - Lines: land/water work, likeable, keeps earnings, luck (Saturn in own sign in the 9th).
     - Sound, though the strong 10th house gives no career line.
- Judgement: the lines are professional, traceable and multi-book. Batch 2 adds useful lord-based support (leadership, fine things). They still lean positive. Fixing C3 would remove the main way a batch-2 line can wrongly appear.

## Fix list (priority)
1. C1: lords_exchange must test houses (`house(lord a) == b and house(lord b) == a`).
2. C2: in planets_in, lord_in weighs only lord(v[0]).
3. C3: lagna-only "X as Nth lord" rules should weigh that lord (combust/dignity).
4. Conditions: phaladeepika_a_7_9 (allow friend/neutral), bhrigu_sutras_1_42#a (drop Aries/Leo, add a with-malefic branch), jataka_parijata_d_11_21 (Sag/Pisces case), jataka_parijata_e_14_77#c/#d (self-aspect).
5. C4 Moon paksha for strong/weak; C5 document node aspects and Mercury in the benefic set; consider a lord_strong atom.
6. Keep jataka_parijata_e_15_53#b private or set advise false.

## Fixes applied (15 Dec 2026)
- C1 lords_exchange now compares houses. C2 lord atoms weigh only the lord the rule names.
- C3 a list of lagnas standing for "planet X as lord of N" is weighed by planet X.
- C4 Moon strong = waxing and not in Scorpio; weak = waning or in Scorpio. C5 written in the docstring.
- phaladeepika_a_7_9 now allows friend and neutral signs; jataka_parijata_d_11_21 and e_14_77#c/#d removed.
- bhrigu_sutras_1_42#a and jataka_parijata_e_15_53#b left as they are: neither prints for clients (advise false /
  private key).
