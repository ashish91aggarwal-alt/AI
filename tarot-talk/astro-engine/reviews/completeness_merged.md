# Completeness review, merged (Dec 2026)

Pack sent: `reviews/completeness_pack.md`. Reviewers: ChatGPT (Review A completeness, Review B logic audit),
Gemini (MUST/SHOULD list). This file lists what they asked for and what we did. Status: DONE = built and
tested now; EARLIER = already built before this review; LATER = recorded, not built, with the reason.

## 1. Life areas (34 -> 65, now hierarchical)
Every area may name a `parent`, so a client can ask broadly ("money") or narrowly ("insurance").

| Asked for | Status | Area key |
|---|---|---|
| Separation and divorce | DONE | separation_divorce (UL, A7; never predicts divorce) |
| In-laws (bhavat bhavam) | DONE | in_laws |
| Intimacy (respectful, private) | DONE | intimacy_wellbeing |
| Elder care | DONE | elder_care |
| Grief and bereavement | DONE | grief_loss (care only, no verdict) |
| Loneliness | DONE | loneliness |
| Addiction and recovery | DONE | addiction_recovery (care only; doctor before stopping alcohol) |
| Sleep | DONE | sleep_recovery |
| Fitness and nutrition | DONE | fitness_nutrition (no fasting rule without a doctor) |
| Burnout | DONE | burnout_stress |
| Healthy ageing (instead of longevity) | DONE | healthy_ageing |
| Domestic abuse and coercion | DONE | domestic_safety (safety only: 112, 181; no chart reading) |
| Fraud, cyber safety | DONE | fraud_cyber (1930, cybercrime.gov.in) |
| Insurance and protection | DONE | insurance_protection |
| Tax and compliance | DONE | tax_compliance |
| Inheritance disputes | DONE | inheritance_disputes |
| Home construction | DONE | home_construction |
| Rental and tenancy | DONE | rental_tenancy |
| Domestic relocation | DONE | relocation |
| Immigration and residence (split from travel) | DONE | immigration_settlement (D4 moved here) |
| Entrepreneurship | DONE | entrepreneurship |
| Leadership | DONE | leadership |
| Negotiation and sales | DONE | sales_negotiation |
| Public image, social media, persona | DONE | public_image_online (AL) |
| Competitive exams | DONE | competitive_exams |
| Creative expression | DONE | creative_expression |
| Purpose and meaning | DONE | purpose_meaning (karakamsha) |
| Community belonging | DONE | community_belonging |
| Philanthropy and service | DONE | service_giving |
| Pets | DONE | pets_animals |
| Time and productivity | DONE | productivity_time |
| Infertility, pregnancy, menopause, chronic illness, disability, surgery, trauma | LATER | medical topics: kept under health_physical / children_conception with "doctor first"; separate areas need a clinician review of the wording |
| Younger vs elder siblings | LATER | siblings stays one area; 3rd vs 11th split planned |
| Court defence vs claim, licensing, admissions, research, sports, cybersecurity as own areas | LATER | covered by legal_disputes, competitive_exams, higher_education, fraud_cyber |

Fixes to old areas (Review B1): speech no longer re-counts D1; inheritance no longer re-counts D1; mental health no
longer uses D9 as a "mind" chart; spirituality adds the 4th (moksha trine); foreign travel no longer uses D4 (moved
to settling abroad); accidents is now care-only (no verdict).

## 2. Parts of a person (24 -> 44, grouped in 8 layers)
Layers (ChatGPT A5): Inner self, Body, Habits and conduct, People, Money and things, Surroundings, Growth and work,
Meaning and roots. Every part sits in one layer; the client's life plan is printed layer by layer.

- DONE, planet-linked (one safe line for each of the 9 planets): feelings, values, skills, movement, creativity,
  community, persona (how you present yourself), roots/culture/language, caring for others, rest and play, legacy.
- DONE, the same for everyone: purpose, decisions, attention, alcohol/tobacco, self-image, debts and duties,
  emergency buffer and insurance, how you spend your hours, care for the environment. Consent joined "safety".
- LATER: aesthetic taste, music, household organisation, personal archives (NICE).

## 3. Chart factors now used by the life-area model (new corroboration layer)
`engine/corroboration.py`; each check is per area, capped at +-0.12 in total; the raw score is kept next to it.

| Factor | Status |
|---|---|
| Sarvashtakavarga of the area's main houses (8/12 reversed) | DONE |
| House - lord - karaka agreement -> confidence high/medium/low | DONE |
| Vargottama of the main house lord | DONE |
| Baladi avastha of the main house lord | DONE |
| Karakamsha for spirituality, purpose, career, service | DONE |
| AL (and 10th/11th from AL) for image and status; UL and 2nd from UL for marriage | DONE |
| Mahadasha-antardasha lords' places from each other | DONE (timing note) |
| Birth-time stability (lagna and vargas) | EARLIER |
| Dhana, parivartana, viparita, raja yogas, badhaka | EARLIER |
| Yogakaraka, lord condition, upachaya per link, D1 not re-counted | EARLIER |
| Sahams per area, argala/virodhargala, transit activation, Shadbala components, full avasthas, KP sub-lord cross-check | LATER: computed elsewhere in the engine; wiring them needs per-area rules and another test round |
| School precedence rules (Parashari vs Jaimini vs KP vs Lal Kitab) | PARTIAL: Parashari is the scoring base; Jaimini only corroborates; KP not scored; Lal Kitab only in remedies (needs book tables) |
| Outcome-specific polarity (e.g. 6th = win over rivals vs disputes) | PARTIAL: areas are now split finer; a full constructive/adverse split per area is LATER |

## 4. Remedy system
DONE: new study and standard-care keys (social connection, volunteering, expressive writing, deliberate practice,
WHO activity guideline, addiction treatment, grief support, women's helpline 181, cyber helpline 1930, insurance,
occupational health, vet care); safety lines for every new sensitive area; every area's first step is research or
professional standard (luck the only exception, honestly marked).
EARLIER: fixed tier order A > S > B > C > P > D; beej mantras only "with a teacher"; no gems for nodes; daan only as
voluntary giving; no impact percentages.
LATER: affordability and time budget per client, completion/stop rules for long practices, religious/secular preference.

## 5. Honest limits (unchanged)
Blind tests found no timing signal, so every number is an internal rule-aggregation score, not a probability.
The model structures a reading and chooses safe actions; it does not predict.

## 6. Re-review (ChatGPT, same day) and what changed
Scores given: life areas 88%, parts of a person 92%, chart factors used 65%, remedy safety 76% (reviewer's
estimates). Helplines 112, 181, 1930, 14416 verified correct. Study claims: Holt-Lunstad, Frattaroli, WHO pass;
Okun limited to older adults (already worded so); Macnamara now includes education 4%; WHO now includes the
vigorous-activity option.

Fixed now:
- Ashtakavarga, vargottama and baladi are CAPACITY only (x0.85..1.10 on the score, never flip direction);
  8/12 bindu reversal removed (houses 8 and 12 skipped); Vriddha added.
- Karakamsha read in D9 (swamsha) with signs de-duplicated; purpose and service marked "modern extension".
- Jaimini benefic-minus-malefic counting removed from the score: karakamsha, AL (1st, 10th, 11th kept
  separate) and UL (1st, 2nd) are shown as notes only.
- Period lords: only 6/8 and 2/12 reported (friction); other distances no longer called "cooperating".
- Agreement uses the lord's own condition and weighted karakas; missing birth-time data = low; an unstable
  varga lowers it one step. Shown as "how much the chart signals agree", not confidence in an outcome.
- Physical and mental health are now care-only (no verdict), like accidents, grief and addiction.
- Safety lines: 112 vs Tele-MANAS separated; benzodiazepine withdrawal and emergency signs added; grief adds
  112; abuse adds safe-device, children and not-warning steps; fraud gives the 1930 -> bank -> evidence ->
  portal order; fasting rule extended (minors, breastfeeding, medicines, past eating problems); sleep adds
  "never stop prescribed medicine".
- Evidence grading: implementation intentions no longer credited for every outcome; reputation course and
  phone-away step graded as practical advice; legacy ontology tiers A/B renamed C/D so they can never look
  like research.
- Crisis words (suicide, khudkushi, self harm) now always route to the mental-health safety line.

Still LATER (reviewer's top 5, honest): full outcome-specific polarity per area; one person-level remedy
arbiter (affordability, time budget, contraindications, stop rules, religious/secular preference); rule-based
Jaimini (rashi drishti, karaka relations) instead of notes; an evidence ledger that removes double counting
between house scores and planet links; Tajika/KP/Lal Kitab integration.

## 7. Efficiency round (the reviewer's top 5 MUSTs)
1. Outcome-specific sides: every area names what its helping planets bring and what its pressing planets bring
   (e.g. debt: "ability to repay" vs "pressure of borrowing"; legal: "winning or settling" vs "getting pulled into
   disputes"), each rated light / moderate / strong (tertiles of 150 random readings). Shown as "Both sides".
   Limit: this splits planet contributions by sign; a full rule per manifestation is still open.
2. Safety-first gate (`engine/safety_gate.py`): reads the client's own words (English, Hinglish, Hindi) before
   any chart work. Crisis or violence now -> no chart reading, no remedies, the report keeps only birth details
   and safety steps. Fraud just happened or medical emergency signs -> safety steps on top. Pregnancy,
   breastfeeding, age under 18, medical condition, eating problem -> passed to the arbiter.
3. Typed Jaimini rules (`engine/jaimini_rules.py`): AK-AmK link (conjunction, rashi drishti, kendra); Ketu,
   benefics or malefics in the 12th from karakamsha; 10th from karakamsha; 11th, 12th, 3rd and 6th from AL;
   UL and the 2nd from UL; all with rashi drishti and contextual Moon/Mercury. Shown as notes, not scored.
4. Evidence ledger: each area returns every chart fact once with where it is counted. The house part now uses
   only what the planet part does not already count (ashtakavarga bindus and multi-step chains); the house lord,
   occupants, aspects and karaka are not counted twice. SAV left the capacity checks for the same reason.
5. Person-level arbiter (`engine/arbiter.py`): one plan across all problems with a daily-minutes budget
   (default 20), a money budget (free / small / any; doctors and lawyers are never budgeted away, free options
   such as NALSA 15100 and government hospitals are named), secular / devotional preference, other faiths
   (own-tradition prayer instead of Hindu stotras), contraindications (fasting, special food or drink, fire with
   minors), planet direction conflicts across problems, once / daily / weekly slots, a day-30 review and stop rules.

## 8. Independent review of the efficiency round (fresh reviewer, same day) and fixes
- Safety gate widened: ~40 more English, Hinglish and Hindi crisis, violence, fraud and medical phrases; word
  boundaries; NFC normalisation; Devanagari matras handled. Negated phrases ("I don't want to die") now show the
  line and continue gently instead of withholding the reading. False positives fixed ("stroke of luck",
  "not scammed", "12 lakh", "15 years married", "class 10" for a child, "binge watch", "not pregnant").
  Every phrase is a regression test.
- Arbiter: faith and secular filters now apply to every list, not just the start list; faith is case-insensitive;
  one own-tradition prayer replaces Hindu practices; "offer" no longer drops "offer physical help"; practical
  lines with a side note on tradition stay; under-10-minute budgets get a shortened start; real-world steps are
  one-time unless they read as a habit; planet conflicts drop only calm/strengthen lines, keeping safe ones;
  devotional preference puts practices first; more contraindications (nirjala, ekadashi, roza, herbs, cold baths,
  breath-holding, vigorous exercise in pregnancy or illness).
- Areas matched by key, not position; the unused combined routine removed; career ideas only for work and income
  questions.
- Classical: baladi shares now 1/4, 1/2, full, 1/4, nil (as classical.py); vargottama removed (already in
  shadbala); AK-AmK link includes trines; karakamsha itself read for work, 10th from it marked a modern extension;
  AL 12th uses aspects; benefics in 3rd/6th from AL read; mixed 11th from AL; malefics aspecting the 2nd from UL
  counted; D9 benefic test uses D9 signs.
- Double counting: badhaka is shown, not scored (its lord is already the main pressure); both-sides levels are
  normalised by relevance and cut at new tertiles.
- Fraud, conception and separation are now care-only (no chart verdict); accidents and inheritance disputes got
  safety lines; every area has its own two sides.
- Known overlaps kept and documented: dhana and raja yogas re-use lordships as a capped (x0.5, max 0.3)
  combination bonus; node dispositor links may also appear in multi-step chains of the house part.
- Cannot improve without outcome data: all weights, side thresholds, capacity factors, agreement levels, any score
  weight for Jaimini, period friction, and any claim that a remedy works through the chart.

## 9. Verification round (same reviewer) and last fixes
- Reviewer confirmed every earlier finding fixed; found a negation regression and missed phrases. Fixed:
  negation now counts only inside the same clause (a comma, full stop, "but", "lekin" or "par" breaks it), so
  "I'm not okay, I want to die" stops the reading; typo and slang forms (suside, khudkhushi, mar jau, kms,
  unalive, took 20 pills, zindagi khatam, सुसाइड, मर जाऊं); third person ("my friend wants to die") gets a
  line for the helper; more violence (thappad, gala dabaya, forces me), fraud (gave OTP, account hacked) and
  medical (chest me dard, bleeding after delivery) phrases; harmful false positives removed (pita hai, dahej
  alone, rapeseed, kidney beans, "sab khatam kar diya business ne"). All are regression tests.
- One line per helpline in the safety list; other-faith and secular clients lose Hindu side notes inside
  practical lines; setup steps ("Set goals ...") are one-time.
- More chart factors as notes: argala / virodhargala on the main house, a KP cusp sub-lord cross-check, and
  the Jupiter-Saturn double transit over the area's houses.
- Reviewer's final estimates before this last fix: life areas 90%, parts of a person 92%, chart factors used
  72%, remedy safety 80%, client-plan usability 82%. Not measurable upward without outcome data: weights,
  thresholds, capacity factors, agreement levels, period friction, any remedy effect through the chart.

## 10. Lal Kitab and fallback plan (owner request, Dec 2026)
- Lal Kitab: the book (1939-52) is still under copyright in India (author d. 1982), so no copy is downloaded.
  The best free source with a full planet-in-house remedy set is AstroSage's Lal Kitab e-book pages. Their 108
  cells were read and rewritten in our own words in `rules/lal_kitab.py` (107/108 cells have a safe item;
  the empty one falls back to Lal Kitab general rules). Left out by rule: intimate or spouse/child orders,
  marriage-age orders, anything thrown into water, milk to snakes, monkeys, deer, cow urine, heated gold in milk,
  medicines, lead, cremation-ground rites, and discriminatory lines. Offered as tier D, optional, only for a
  planet being calmed in the client's problem area, by its house. Registry: lk_house_effects -> partial.
- Fallback plan (`arbiter.fallback`): rate each problem 0-10 on day 1 and day 30. Improved by 2+: keep going.
  Done on fewer than 2 days in 3: shrink to the top 2 steps, tie them to fixed times, 30 more days. Done and no
  change: plan 2 adds the professional step for each problem group, swaps in the next-best unused steps and one
  alternative practice. Day 60 still no change: plan 3 is a full review with Sakshi (birth time, reading,
  ratings), a second professional opinion, more next steps, optional free/low-cost Lal Kitab items. Never
  escalates to costly pujas, gems or 'dosha removal'; anything worse = stop and get help.
