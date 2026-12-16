# Engine knowledge map

Built by `python3 engine/knowledge_map.py` from the engine's own tables (full data: `engine_map.json`).

## How a reading is weighed (top wins)
- 0 safety gate: hard yes/no, nothing outweighs it (safety_gate.py, corpus GATE, client rules per area)
- 1 promise: functional nature by lagna (BPHS 34), house lords, occupants, aspects, yogas -> domain_model F
- 2 capacity: shadbala, dignity, combustion, relations multiply (0.4..1.8), never flip the sign
- 3 timing: maha/antar/pratyantar switch promises on (weights above)
- 4 trigger: transits, ashtakavarga, double transit, Sade Sati: small modulation
- layers: books +/-0.15, yogas +/-0.10, KP votes; none can reverse a clear promise (summary_engine)

## Planets

| Planet | Exalted | Own | Debilitated | Friends | Enemies | Naisargika | Required rupas | Vimshottari yrs |
|---|---|---|---|---|---|---|---|---|
| Sun | Aries | Leo | Libra | Jupiter, Mars, Moon | Saturn, Venus | 60.0 | 6.5 | 6 |
| Moon | Taurus | Cancer | Scorpio | Mercury, Sun | - | 51.43 | 6.0 | 10 |
| Mars | Capricorn | Aries, Scorpio | Cancer | Jupiter, Moon, Sun | Mercury | 17.14 | 5.0 | 7 |
| Mercury | Virgo | Gemini, Virgo | Pisces | Sun, Venus | Moon | 25.7 | 7.0 | 17 |
| Jupiter | Cancer | Sagittarius, Pisces | Capricorn | Mars, Moon, Sun | Mercury, Venus | 34.28 | 6.5 | 16 |
| Venus | Pisces | Taurus, Libra | Virgo | Mercury, Saturn | Moon, Sun | 42.85 | 5.5 | 20 |
| Saturn | Libra | Capricorn, Aquarius | Aries | Mercury, Venus | Mars, Moon, Sun | 8.57 | 5.0 | 19 |
| Rahu | - | - | - | - | - | - | - | 18 |
| Ketu | - | - | - | - | - | - | - | 7 |

## Houses (life areas each house carries, with weight)

- **1**: self_personality 1.0, health_physical 1.0, mental_health 0.5, status_reputation 0.7, fitness_nutrition 1.0, healthy_ageing 0.8, leadership 0.5, purpose_meaning 0.6, general 1.0; secondary: speech_communication 0.3, career_job 0.3, marriage_timing 0.3, marital_harmony 0.3, family_harmony 0.3, mother 0.2, father 0.2, luck_fortune 0.4, accidents_safety 0.4, grief_loss 0.3, addiction_recovery 0.5, entrepreneurship 0.4, public_image_online 0.4, productivity_time 0.3
- **2**: speech_communication 1.0, money_income 0.8, savings_retention 1.0, marital_harmony 0.6, family_harmony 1.0, fraud_cyber 0.6, insurance_protection 0.6; secondary: debt_loans 0.4, expenses_losses 0.4, career_job 0.4, business 0.4, marriage_timing 0.5, children_conception 0.3, property_home 0.3, inheritance_sudden 0.4, education_school 0.4, separation_divorce 0.3, in_laws 0.3, tax_compliance 0.4, inheritance_disputes 0.3, sales_negotiation 0.5, creative_expression 0.3
- **3**: speech_communication 0.7, siblings 1.0, relocation 0.6, entrepreneurship 0.8, sales_negotiation 0.8, public_image_online 0.6, creative_expression 0.6, productivity_time 0.6; secondary: business 0.3, friends_networks 0.4, enemies_competition 0.5, accidents_safety 0.3, travel_foreign 0.4, loneliness 0.4, fitness_nutrition 0.4, fraud_cyber 0.3, home_construction 0.3, community_belonging 0.4
- **4**: mental_health 1.0, family_harmony 0.8, mother 1.0, property_home 1.0, vehicles_comforts 1.0, education_school 1.0, in_laws 0.6, elder_care 0.8, grief_loss 0.8, loneliness 0.6, domestic_safety 1.0, inheritance_disputes 0.8, home_construction 1.0, rental_tenancy 0.8, relocation 0.6, immigration_settlement 0.5, competitive_exams 0.6; secondary: savings_retention 0.3, marital_harmony 0.4, higher_education 0.4, spirituality 0.5, addiction_recovery 0.4, sleep_recovery 0.5, burnout_stress 0.5, insurance_protection 0.4, pets_animals 0.3, general 0.4
- **5**: love_romance 1.0, children_conception 1.0, children_wellbeing 1.0, education_school 1.0, higher_education 0.7, competitive_exams 0.6, creative_expression 1.0, purpose_meaning 0.5; secondary: self_personality 0.3, mental_health 0.4, money_income 0.3, luck_fortune 0.5, spirituality 0.4
- **6**: health_physical 0.8, debt_loans 1.0, career_job 0.6, legal_disputes 1.0, enemies_competition 1.0, accidents_safety 0.5, addiction_recovery 0.8, fitness_nutrition 0.6, burnout_stress 0.8, tax_compliance 0.6, competitive_exams 0.8, pets_animals 0.8, productivity_time 0.6; secondary: government_authority 0.4, elder_care 0.3, sleep_recovery 0.3, healthy_ageing 0.4, inheritance_disputes 0.6, rental_tenancy 0.4, leadership 0.4, service_giving 0.4
- **7**: business 1.0, love_romance 0.6, marriage_timing 1.0, marital_harmony 1.0, separation_divorce 1.0, intimacy_wellbeing 1.0, domestic_safety 0.8, entrepreneurship 0.6, sales_negotiation 0.8; secondary: friends_networks 0.3, legal_disputes 0.5, travel_foreign 0.4, in_laws 0.5, rental_tenancy 0.5, immigration_settlement 0.3
- **8**: inheritance_sudden 1.0, accidents_safety 1.0, healthy_ageing 0.5, insurance_protection 0.6, inheritance_disputes 0.8; secondary: health_physical 0.6, mental_health 0.3, debt_loans 0.5, expenses_losses 0.4, marital_harmony 0.4, spirituality 0.4, legal_disputes 0.3, travel_foreign 0.3, separation_divorce 0.4, intimacy_wellbeing 0.3, grief_loss 0.5, fraud_cyber 0.4, tax_compliance 0.4
- **9**: government_authority 0.5, father 1.0, higher_education 1.0, luck_fortune 1.0, spirituality 1.0, travel_foreign 0.7, elder_care 0.8, purpose_meaning 0.8, service_giving 0.8; secondary: self_personality 0.4, money_income 0.4, savings_retention 0.3, status_reputation 0.4, children_conception 0.5, children_wellbeing 0.4, education_school 0.4, relocation 0.4, immigration_settlement 0.5, competitive_exams 0.3, community_belonging 0.4, general 0.4
- **10**: career_job 1.0, business 0.8, status_reputation 1.0, government_authority 1.0, father 0.4, in_laws 0.6, burnout_stress 0.6, tax_compliance 0.5, entrepreneurship 0.8, leadership 1.0, public_image_online 0.8, productivity_time 0.6; secondary: speech_communication 0.3, money_income 0.5, mother 0.3, purpose_meaning 0.4, general 0.4
- **11**: money_income 1.0, savings_retention 0.5, siblings 0.7, friends_networks 1.0, loneliness 0.8, community_belonging 1.0; secondary: debt_loans 0.3, career_job 0.4, business 0.6, status_reputation 0.4, government_authority 0.3, love_romance 0.4, marriage_timing 0.5, children_conception 0.3, children_wellbeing 0.3, family_harmony 0.3, property_home 0.4, vehicles_comforts 0.3, inheritance_sudden 0.3, luck_fortune 0.3, legal_disputes 0.3, enemies_competition 0.4, insurance_protection 0.3, home_construction 0.4, entrepreneurship 0.5, leadership 0.4, sales_negotiation 0.4, public_image_online 0.4, competitive_exams 0.4, service_giving 0.4, general 0.4
- **12**: expenses_losses 1.0, marital_harmony 0.5, spirituality 1.0, travel_foreign 1.0, grief_loss 0.8, addiction_recovery 0.8, sleep_recovery 1.0, fraud_cyber 0.6, immigration_settlement 1.0, service_giving 0.6; secondary: health_physical 0.3, mental_health 0.4, savings_retention -0.6, debt_loans 0.4, love_romance 0.3, property_home 0.3, higher_education 0.3, legal_disputes 0.4, separation_divorce 0.4, intimacy_wellbeing 0.6, elder_care 0.4, loneliness 0.4, burnout_stress 0.4, home_construction 0.3, relocation 0.5, creative_expression 0.3, purpose_meaning 0.3

## Life areas: 65

Client rule per area: gates 40, never 13, no_timing 11, care_only 1

## Dasha systems

- Vimshottari (120 yr, Moon nakshatra): main timing in every report and the summary engine (`engine/chart.py vimshottari`)
- Yogini (36 yr): cross-check (`engine/annual.py yogini_dasha`)
- Ashtottari (108 yr): cross-check (conditional, Mansagari: bright-half birth) (`engine/annual.py ashtottari`)
- Mudda (Tajika annual): year view (`engine/annual.py mudda_dasha`)
- Kalachakra: astrologer view (`engine/extra_dashas.py kalachakra`)
- Narayana (Jaimini sign dasha): astrologer view (`engine/extra_dashas.py narayana`)
- Chara (Jaimini): astrologer view (`engine/jaimini.py`)
- KP sub-lord timing: votes only in the summary engine (`engine/kp.py`)
- Conditional dashas (BPHS 46): astrologer view; each applies only when its birth condition holds (`engine/extra_dashas.py conditional_dasha`)

Weights:
- weights.DASHA (maha / antar share): {'md': 0.6, 'ad': 0.4, 'ad_in_6_8_12_from_md': -0.25, 'ad_in_kendra_kona_from_md': 0.15, 'active_boost': 1.5, 'ad_hostile': -0.2}
- domain_model dasha_levels (maha, antar, pratyantar): [0.45, 0.35, 0.2]
- domain_model active_boost (area of the running lords): 1.3
- summary_engine LEVELS (main, sub share of period pull): [0.6, 0.4]
- summary_engine AD_CUT (sub-lord must reach this share of max to switch on): 0.25
- weights.YOGA_DORMANT (yoga outside its dasha): 0.5
- weights.VALIDATE (timing activation): {'levels': [0.5, 0.3, 0.2], 'dasha': 0.6, 'double_transit': 0.25, 'slow_transit': 0.15}

- A period gives only what the birth chart promises (weights.TIERS: promise before timing).
- Timing methods did not beat chance on ~10,000 events (README), so every window is tentative.
- No timing is given to clients for health, marriage, children, family or the mind.

## Shadbala

- Sthana bala (position): Uchcha (exaltation, from deep exaltation point); Saptavargaja (dignity in 7 vargas, virupas by relation); Ojha-yugma (odd/even sign and navamsa); Kendradi (kendra 60, panaphara 30, apoklima 15); Drekkana (sex of planet)
- Dig bala (direction): strongest in its own kendra: Jupiter/Mercury 1st, Sun/Mars 10th, Saturn 7th, Moon/Venus 4th
- Kala bala (time): Nathonnatha (day/night); Paksha; Tribhaga; Abda / Masa / Vara / Hora lords; Ayana; Yuddha (planet war)
- Cheshta bala (motion): BPHS eight motion types from real speed (Mars to Saturn); Sun/Moon via ayana/paksha
- Naisargika bala (natural)
- Drik bala (aspects): 1/4 of (benefic aspects - malefic aspects)
- Required rupas: {'Sun': 6.5, 'Moon': 6.0, 'Mars': 5.0, 'Mercury': 7.0, 'Jupiter': 6.5, 'Venus': 5.5, 'Saturn': 5.0}
- Used as capacity S: {'weights.STRENGTH (capacity multiplier S, never flips sign)': {'ratio_min': 0.4, 'ratio_max': 1.8, 'combust_factor': 0.6, 'node_from_dispositor': 0.9}, 'weights.RELATION_MOD': {'war_loser': 0.6, 'eclipsed': 0.8, 'papa_kartari': 0.85, 'shubha_kartari': 1.1, 'vargottama': 1.1, 'decay': 0.5, 'max_steps': 3, 'network_scale': 1.0}}

## Yogas

- Named yogas, doshas and points checked on every chart (yoga_registry): 331 (yoga_rules_more alone has 315 rules); plus whole families (all 66 lord pairs, all parivartana pairs, Malika, yuti, varga charts) counted once each in the catalogue.
- Book yoga rules (from the texts): 4060 across 38 texts; 2280 advisable.
- Book cancellation rules found: 613.
- Total yoga definitions held: 699 named in the catalogue + 4060 book yoga rules + 5939 chart checks from the books = 10698.
- Catalogue status: {'built': 447, 'family': 177, 'built_sensitive': 75, 'waiting': 10}

Groups: raja 54, mind 44, wealth 38, bhava 37, marriage 24, body 21, family 15, jaimini 15, children 13, curse 12, property 10, longevity 10, chandra 9, info 8, popular 4, surya 1

Weights: weights.YOGA_RELATION: {'exchange': 1.0, 'conjunction': 0.9, 'mutual_aspect': 0.8}; weights.YOGA_DORMANT: 0.5; summary_engine: yoga layer cap: +/-0.10, cannot reverse the promise; summary_engine: hard yogas: names matching HARD count as negative, NEUTRAL as 0

### Cancellations

- Conflicting pairs (both found: neither shown): 13
- Engine bhanga rules: Raja Yoga Bhanga, Shakata Bhanga, Kalatra Nasha / Vivaha Bhanga / Dampatya Viyoga (separation risk), Arishta Bhanga / Balarishta Bhanga, Dhana Yoga Bhanga, Shakata Bhanga, Arishta Bhanga / Balarishta Bhanga, Mangal Dosha Bhanga (popular)
- Superseded: Anapatya / Aputra / Vamsacheda (children delayed or denied), Dushkriti (wrong deeds), Mriti (8th-house stress), Pamara (low conduct), Raja Yoga Bhanga, Yuddhat Pashchad Druta (wavers after a fight)
- Book cancellation rules (full list in engine_map.json): 613

## Book rules

- Corpus: 31694 rules in 81 files; 16609 advisable, rest kept for the private reading.
- Chart checks: {'rules': 5939, 'by_batch': {'1': 1433, '2': 672, '3': 595, '4': 1308, '5': 1931}, 'trait_keys': 239, 'period_keys': 108}
- GOOD_W (good result, by dignity, Saravali 5.25-26): {'exalted': 1.0, 'moolatrikona': 0.75, 'own': 0.5, 'friend': 0.25, 'neutral': 0.15, 'enemy': 0.12, 'debilitated': 0.0}
- BAD_W (bad result, by dignity): {'exalted': 0.0, 'moolatrikona': 0.12, 'own': 0.18, 'friend': 0.25, 'neutral': 0.15, 'enemy': 0.75, 'debilitated': 1.0}
- MIN_BOOKS (birth-chart line): 2
- base rate: score must beat the 80th percentile of 400 random charts
- period line: BPHS alone, else two books; opposites dropped; cap 4
- book layer in summary engine: +/-0.15, cannot reverse the promise
- source tier (weights.TIER): {'A': 1.0, 'B': 0.7, 'C': 0.4, 'D': 0.3}

| Text file | Rules | Advisable |
|---|---|---|
| jataka_tattva | 2280 | 1201 |
| hora_ratnam_b | 1714 | 840 |
| mansagari | 1284 | 535 |
| sarvartha_chintamani | 1238 | 649 |
| saravali_b | 1194 | 626 |
| prashna_marga_b | 1169 | 636 |
| hora_ratnam | 1061 | 473 |
| nadi_b | 961 | 731 |
| bphs_w5b | 908 | 526 |
| lal_kitab_1941_b | 790 | 583 |
| prashna_marga_a | 765 | 290 |
| kalaprakashika_b | 705 | 440 |
| nadi_c | 687 | 521 |
| brihat_samhita_w5b | 675 | 309 |
| jataka_parijata_c | 671 | 475 |
| brihat_samhita_w5a | 660 | 247 |
| hora_sara_b | 616 | 265 |
| saravali_c | 555 | 306 |
| jataka_parijata_e | 502 | 199 |
| lal_kitab_1941_a | 494 | 346 |
| vishwakarma_prakash | 493 | 260 |
| deva_keralam_d | 488 | 188 |
| deva_keralam_b | 449 | 143 |
| hora_sara_a | 427 | 156 |
| deva_keralam_c | 422 | 106 |
| jaimini_sutras | 414 | 132 |
| phaladeepika_b | 412 | 200 |
| brihat_samhita_w5c | 408 | 199 |
| saravali_a | 407 | 214 |
| jataka_parijata_b | 405 | 73 |
| jataka_parijata_d | 405 | 237 |
| mantra_mahodadhi_b | 393 | 164 |
| brihat_jataka_b | 374 | 231 |
| mantra_mahodadhi_a | 372 | 64 |
| prashna_tantra | 372 | 192 |
| mayamata | 341 | 252 |
| bhavartha_ratnakara | 339 | 267 |
| bphs_w5a | 325 | 146 |
| nadi | 323 | 235 |
| bphs_w5c | 311 | 85 |
| phaladeepika_a | 280 | 202 |
| remedy_leftovers | 271 | 183 |
| manasara | 246 | 188 |
| brihat_jataka_a | 233 | 153 |
| kalaprakashika | 232 | 117 |
| muhurta_chintamani_b | 223 | 129 |
| lal_kitab_1952_grammar | 218 | 162 |
| bhrigu_sutras | 215 | 73 |
| swarodaya | 212 | 135 |
| numerology | 206 | 134 |
| uttara_kalamrita | 197 | 126 |
| ayurveda_links | 180 | 0 |
| lal_kitab_1940 | 179 | 149 |
| deva_keralam_e | 161 | 85 |
| laghu_parashari | 153 | 103 |
| samarangana | 148 | 91 |
| brihat_samhita_remedy | 144 | 35 |
| tajika_neelakanthi | 133 | 111 |
| chamatkar_chintamani | 127 | 47 |
| garuda_ratnapariksha | 99 | 0 |
| mayamata_b | 95 | 81 |
| kp_reader_3 | 91 | 69 |
| agni_purana_graha | 81 | 53 |
| muhurta_chintamani_c | 68 | 49 |
| shatpanchasika | 61 | 33 |
| bphs_91_97 | 60 | 14 |
| jataka_parijata | 60 | 47 |
| matsya_93_94 | 60 | 20 |
| vrata_texts_graha | 51 | 32 |
| jataka_parijata_gaps | 50 | 25 |
| kp_reader_4 | 45 | 0 |
| kp_reader_6 | 40 | 32 |
| bphs_85_90 | 39 | 15 |
| kp_reader_1 | 39 | 39 |
| kp_reader_2 | 39 | 32 |
| kp_reader_5 | 34 | 29 |
| mantra_texts_graha | 33 | 24 |
| navagraha_stotras | 33 | 29 |
| brihat_samhita_47_pushyasnana | 31 | 11 |
| yajnavalkya_grahashanti | 15 | 7 |
| lal_kitab_original | 3 | 3 |
