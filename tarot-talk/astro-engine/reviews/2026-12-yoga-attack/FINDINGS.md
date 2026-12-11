# Yoga rules attacked from three sides (2026-12-11)

## 1. Outside check: ChatGPT (strict) and Gemini
- Both were given all 202 rule definitions (`prompt.txt`).
- **ChatGPT** gave concrete corrections, mostly from B.V. Raman's *Three Hundred Important Combinations* (BVR numbers), Phaladeepika 6 and BPHS. It also showed that many of our chapter citations were wrong (Jataka Parijata chapter 10 is Ashtakavarga).
- **Gemini** mostly answered "verify the verse". It gave little that we could act on.
- **BPHS chapter 36** was also checked against the verse text (enjoylearningsanskrit.com). Where the two disagreed, BPHS won:
  - ChatGPT called our Shrinatha wrong, but the BPHS verse supports our reading.
  - Kahala has two forms: one in BPHS and one in Jataka Parijata. Both are kept.
- **Fixes made:** more than 120 rules were corrected in `engine/yoga_rules_more.py` (FIXES block). Each rule now carries a confidence tag:
  - `bphs`: checked against the verse
  - `bvr`: per Raman, as reported by the audit; still to be checked against the book
  - `classical`
  - `unverified`
- **Removed:** our home-made "Raja Yoga Bhanga" rule. It was not a classical rule; real cancellations are handled one by one.

## 2. Base-rate attack
- Every rule was run on 2,000 random charts. The results are in `rules/yoga_base_rates.json`.
- Under the corrected textbook definitions, 25 yogas form in more than 45% of charts. Examples: Bandhana 71%, Duryoga 56%, Bandhubhis Tyakta 68%.
- These are kept, because they are correct by the texts. Their base rate travels with them, so a common yoga is never read as special.
- 13 yogas never formed in 2,000 charts. They are rare by nature, for example Devendra and Rajadhiraja.

## 3. Contradiction attack
- Opposite yogas often form in the same chart. Examples:
  - Sharira Saukhya and Rogagrastha in 32% of charts
  - Bandhu Pujya and Bandhubhis Tyakta in 34%
- So a textbook yoga can never be stated alone. Both sides are now marked `conflict`, and the report must read them as mixed.

## What is still not built
- 39 of 709 catalogue names, listed in `engine/yoga_catalogue.py`:
  - most of the rarer dashas (Sudasha, Mandooka, Drig, Moola, Tara, Pindayu, Amsayu ...)
  - some Raman family yogas whose definitions we have not confirmed
  - Tajika balas
  - Sarvatobhadra

## 4. Second check from public sources (2026-12-11, evening)
- **Book not used:** Raman's *Three Hundred Important Combinations* is in print and under copyright, so no pirated PDF was used. Only free public pages were read.
- **Confirmed as coded:** BVR 29, 58, 59, 103, 104, 108-110, 112-113, 129 and 241.
- **Corrected:**
  - Rogagrastha (BVR 111): lagna lord in lagna with the 6th/8th/12th lord, or a weak lagna lord in a kendra or trine.
  - Bhagya (BVR 241): a strong benefic in the 1st, 3rd or 5th aspecting the 9th **house**.
  - Daridra (BVR 104): 11th lord in the 6th, 8th or 12th. Raman himself calls it common.
- **Variants added:** Kusuma (Jataka form), Bheri (second form).
- **Still to check:** 71 rules tagged `bvr` against the book itself.
