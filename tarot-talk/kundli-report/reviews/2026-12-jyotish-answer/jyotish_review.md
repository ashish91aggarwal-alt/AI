# Independent Jyotish + ethics review: diagnosis per worry (Neha, Priya, Rohit)

I checked the facts against engine output (`analyse`) and classical rules.

## 1. Wrong or misleading facts (ranked)
1. **Neha: Saturn shown as "Blocked" and "Calm Saturn".** Saturn is the 8th lord in the 6th. That is **Sarala viparita yoga**, and the engine detects it itself. Saturn is also the 9th lord (Aquarius, its moolatrikona). So it is a functional benefic (role = benefic). The viparita-before-ranking rule was not applied. Because of the 8th lordship, the code calms a trikona lord.
2. **Neha: "Venus is strong" is false.** Venus is combust, below 0.9 shadbala, 12th lord, and in the 6th. As the marriage karaka, Venus is a real fault line. Its NOT BUILDING line drops out at the top-3 cut, and the planet then gets picked as "on your side". Never pick a planet as support when `_state` returned bad.
3. **Priya: "Moon is strong" (In-laws) contradicts "Moon in its weakest sign" (Family).** The Moon is debilitated with no neecha bhanga. The `side` picker uses E only and ignores dignity.
4. **Neha: Rahu in the 11th shown as "Burning: gains".** Classically, Rahu in 3/6/11 (upachaya) gives gains. The same applies to **Priya's Mars and Saturn in the 6th**: malefics in the 6th are strong, and Saturn there is again Sarala. Malefics in 3/6/11 should not count as BURN.
5. **Neecha bhanga is dropped in the client copy.** For Neha (Jupiter, 4 reasons) and Rohit (Jupiter, 3 reasons), the engine finds the cancellation, but the `short` text drops it. Clients see only "blocked/leaking".
6. **Rohit: Saturn shown as "Leaking".** Saturn is the lagna lord, its moolatrikona is in the lagna, and it sits in the 10th. Lagna lordship should exempt it in the diagnosis, as it already does in remedies. The current text contradicts itself.
7. Rohit: calling Sun–Saturn (bitter enemies, Saturn combust) a "Raja yoga" support is weak. Venus is the better "on your side": yogakaraka, moolatrikona, 9th lord.

## 2. Design-review points
- Applied: Venus + 7th lord for every chart; Rin Mochan gated on Mars or the 6th lord (Rohit is correct); yogakaraka and lagna lord never calmed in remedies; debt safety lines (Rohit is good); no caste words (grep is clean); distress line.
- Not applied: viparita check before ranking; trikona lordship overriding 8th lordship; lordship before occupancy in the diagnosis (the lagna lord is flagged); avastha; Ashtakavarga used only for money.
- **Lal Kitab, one at a time, is broken.** Priya's week lists two LK remedies (Venus 6th and Mars 6th), and LK is mixed with Parashari remedies. Also, LK says do not remedy a well-placed planet, and Mars in the 6th is good in LK.

## 3. Remedy matching and safety
- Deities, days and daan items are all correct: Jupiter chana dal/turmeric on Thursday, Saturn sesame/oil on Saturday, Mars masoor/jaggery on Tuesday, Venus white items on Friday, Rahu with Durga.
- **"Calm Jupiter" for the 7th lord (Neha) and the 2nd/11th lord (Rohit) is self-contradictory.** It gives away Jupiter's items but also prescribes Vishnu worship, which strengthens. For a marriage or money worry, practice strengthens the debilitated build lord, especially with neecha bhanga. Pick one direction.
- Priya: "Om Namah Shivaya" is listed twice on Monday.
- Nothing is costly or unsafe. Minor point: say the oil lamp should be lit in the daytime or evening at a temple, never left unattended.

## 4. Misses a seasoned astrologer would flag
1. **Rohit's debt:** the 6th lord Moon is exalted in a kendra (the 4th). A strong debt lord is the key debt factor, and the rules never examine it. Kemadruma (detected) also bears on spending, but it should not be shown as fear.
2. **Rohit's lagna is at 2.9° Aquarius.** About 12 minutes earlier, the lagna becomes Capricorn. Add a birth-time caution.
3. **Neha:** Jupiter MD is the 7th lord's own period, which tradition counts as marriage-supporting. Gajakesari (Moon–Jupiter) is a support and is missing.
4. **Priya:** Jupiter (from the 12th) aspects the 4th house and the 6th-house group, a benefic shield on home peace that is missed. Jupiter as 6th lord in the 12th forms Harsha yoga. She also runs Mercury MD (12th lord) / Saturn AD (7/8 lord), and the engine marks it "very challenging". Handle it gently and do not hide it from Sakshi's copy.
5. Rahu aspects are disputed. Do not base a "burn" on Rahu's glance alone.

## 5. Ethics
1. **Priya:** "Mars rules your mother-in-law's side ... blocked" reads as blaming the MIL. Rephrase it as the house of the home you married into, with no person named.
2. "Our tests found timing does not beat chance" sits beside "active now" and "lighter months in 2027". Keep "active now" only as "tradition reads", or drop the months.
3. No fear words or "you will". This is good.
4. The ₹99 consultation line is a service plug, not a remedy upsell. It is acceptable, but keep it apart from the remedy text.
