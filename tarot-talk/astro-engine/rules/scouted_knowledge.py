"""Knowledge adopted (and rejected) by the knowledge scout. Owner's ask, 15 Dec 2026: scout teachers, learn
their topics, validate each against better sources, include what passes, and keep doing it daily.

Same tiers as teacher_notes.py: A 1.0 classical text, B 0.7 several independent modern authorities,
C 0.4 single teacher or lists that disagree. Teacher claims are restated in our words. Guarantees
("100%", "definitely") are never adopted; where a teacher and a text differ, the text wins.
The daily run appends here (see tarot-talk/scouting/knowledge-scout/). Code lives in the module named.
"""

WEIGHT = {"A": 1.0, "B": 0.7, "C": 0.4}

# (id, tier, what the engine now knows, source, scouted from, engine module)
ADOPTED = [
 ("navatara_full", "A", "Nine taras from the birth star in three rounds (1/10/19 Janma ... 7/16/25 Naidhana, 8/17/26 Mitra, 9/18/27 Parama Mitra); full table per person",
  "Muhurta Chintamani tarabala", "@officiallovegautam DgKnZqwzBX0, DgcM4boTiXo, DanU87CzlFx, DZxdESIzm1p", "engine/nakshatra_lore.py navatara"),
 ("tara_days_conduct", "B", "On Naidhana-tara days avoid starting big purchases, loans or lending; Mitra/Parama Mitra days suit starts",
  "tarabala in muhurta practice (Muhurta Chintamani); conduct wording ours", "@officiallovegautam DgKnZqwzBX0", "engine/daily.py tarabala (already); nakshatra_lore.navatara"),
 ("dasha_lord_tara", "C", "Tara of the dasha lord's nakshatra from the birth star colours the dasha (Mitra good, Naidhana hard)",
  "modern schools (SJC); no classical verse found", "@officiallovegautam DZxdESIzm1p", "engine/nakshatra_lore.py dasha_lord_tara"),
 ("special_nakshatras", "A", "Special stars from janma: Karma 10, Adhana 19, Vainashika 23 (A); Sanghatika 16, Samudayika 18 (B); Jati 26, Desha 27 (C, counts differ); malefic vedha harms the matter, benefic helps",
  "Phaladeepika 26.28 (Janma, Karma, Adhana, Vainashika); Sarvatobhadra passage of ch.26 and modern lists for the rest", "@officiallovegautam DewqWRYTkxs (called it 'Labh nakshatra'), DePWLUET0q0", "engine/nakshatra_lore.py special_nakshatras"),
 ("manasa_nakshatra", "C", "Manasa (mind) star, 25th from janma; malefic transit there disturbs the mind",
  "modern SJC teaching (25th; some 11th); teacher counts 25th with Abhijit", "@officiallovegautam DeMyFGjzH9c, DePWLUET0q0", "engine/nakshatra_lore.py special_nakshatras"),
 ("transit_on_special", "B", "Malefic transiting a special star is flagged for that matter (occupation only; full Sarvatobhadra vedha queued)",
  "Phaladeepika 26 Sarvatobhadra passage, simplified", "@officiallovegautam DePWLUET0q0", "engine/nakshatra_lore.py transit_on_special"),
 ("nakshatra_mukha", "A", "Urdhva / Adho / Tiryak mukha stars (9 each) and the kind of work each suits",
  "Muhurta Chintamani / Narada Samhita", "@officiallovegautam De_VVVET4jH", "engine/nakshatra_lore.py nakshatra_mukha"),
 ("nakshatra_lochana", "B", "Andha / Manda / Madhya / Sulochana stars (4-cycle with Abhijit from Rohini) for lost-object questions",
  "prashna and muhurta tradition, several texts agree", "@officiallovegautam DeG23wIzp0y (his list had two slips; corrected)", "engine/nakshatra_lore.py nakshatra_lochana"),
 ("janma_paya", "C", "Paya from Moon's house: 1/6/11 gold, 2/5/9 silver, 3/7/10 copper, 4/8/12 iron",
  "panchang practice; no verse traced; readings of each paya differ between sources", "@officiallovegautam Dbk0VN-TbB1", "engine/nakshatra_lore.py janma_paya"),
 ("sav_trikona", "C", "SAV totals of Dharma(1,5,9) Artha(2,6,10) Kama(3,7,11) Moksha(4,8,12) trikonas show where life effort leans",
  "modern Ashtakavarga teaching; trikona groups are classical", "@officiallovegautam DYZC427TklJ", "engine/nakshatra_lore.py sav_trikona"),
 ("sav_wealth_balance", "C", "SAV(2nd)+SAV(11th)-SAV(12th) as a wealth balance number; no bands adopted",
  "modern teaching; extends sav_flow (B)", "@officiallovegautam DcYGDoVzQnO", "engine/nakshatra_lore.py sav_wealth_balance"),
 ("sav_income_house", "C", "The house that has the highest-SAV house as its 11th points to the field of best income",
  "single modern teacher; logic from bhavat bhavam (B)", "@officiallovegautam DgkcjVPvkMv", "engine/nakshatra_lore.py sav_income_house"),
 # 16 Dec 2026 daily run
 ("d9_seventh_partner_nature", "C", "Planet in the D9 7th hints the partner's temperament: Venus romantic/stylish, Mars energetic/protective, Rahu intense/clever, Ketu detached/spiritual",
  "single modern teacher; no classical verse (texts read the 7th lord's navamsha)", "@officiallovegautam DT9ZhIWk2Rn", "engine/nakshatra_lore.py d9_seventh_partner_nature"),
 ("star_class_work", "A", "Each star class suits its own work: sthira lasting starts, laghu trade and learning, mridu friendship and clothes, chara travel; tikshna and ugra work held back",
  "Brihat Samhita 98.6-11 (classes Kalaprakasika 21); BS 98.11 chara list has Hasta, not Punarvasu (kept as fallback)", "topic_queue build, 18 Dec 2026", "engine/nakshatra_lore.py star_class_work"),
 # 19 Dec 2026 daily run
 ("bhava_lord_verse", "A", "What each house lord gives in each of the 12 houses (all 144 placements), e.g. 9th lord in 4th: home, vehicles, devoted to mother; 9th lord in 12th: loss of fortune, spends on good acts",
  "BPHS 24.1-144 (Santhanam), rules/corpus/bphs_24.json, coded", "@officiallovegautam DcvLpK4TsFM (9th lord by house); text wins where they differ", "engine/nakshatra_lore.py bhava_lord_verse"),
 # 20 Dec 2026 daily run
 ("upagraha_house_verse", "A", "What each upagraha (Dhuma, Vyatipata, Paridhi, Chapa, Dhwaja, Gulika, Pranapada) gives in each house, e.g. Dhuma in 9th: sons, fortune, religious; judge through its depositor",
  "BPHS 25.2-87 (Santhanam), rules/corpus/bphs_25_31.json, coded", "BPHS read-list audit (topic_queue)", "engine/nakshatra_lore.py upagraha_house_verse"),
 # 21 Dec 2026 daily run
 ("chara_karakas_8", "A", "Eight-karaka variant: Sun to Saturn plus Rahu (Rahu counted as 30 minus his degrees), highest degree is Atmakaraka, then Amatya, Bhratru, Matru, Pitru, Putra, Gnati, Dara; same degree shares a karaka",
  "BPHS 32.3-8, 32.13-17 (Santhanam), rules/corpus/bphs_32_34_39_40.json, coded", "BPHS read-list audit (topic_queue)", "engine/nakshatra_lore.py chara_karakas_8"),
 ("ashwini_healing_theme", "C", "Ashwini's deities are the Ashvini Kumaras, physicians of the gods; it is a swift (laghu) star, so its themes are healing, help and quick starts",
  "Deity: Taittiriya Brahmana (rules/remedy_universe.py); laghu class: engine/muhurta.py; healing link in several modern authorities", "officiallovegautam DY1n_IsT3mb", "theme only, no health claim; deity (A) and laghu class (A) are facts, the healing theme joins them (C); 'their presence heals others' not adopted"),
 # 22 Dec 2026 daily run
 ("lord_amsa_verse", "A", "What a kendra lord, the 5th lord or the 9th lord gives by its count of good vargas out of ten, e.g. kendra lord in Parijatamsa (2): liberal; 5th lord in Uttamamsa (3): excellent learning",
  "BPHS 41.18-27, count from BPHS 6.42-53 (Santhanam), rules/corpus/bphs_11_41_42_45.json, coded", "BPHS read-list audit (topic_queue)", "engine/nakshatra_lore.py lord_amsa_verse, good_vargas"),
 ("house_wellbeing", "A", "Supports and strains of a house: benefic in or on it, lord youthful, awake or in the 10th; against it, lord not aspecting it, lord with a malefic or evil lord, lord old, last or asleep",
  "BPHS 11.14-16 (Santhanam), rules/corpus/bphs_11_41_42_45.json, coded", "BPHS read-list audit (topic_queue)", "engine/nakshatra_lore.py house_wellbeing"),
 ("lajjitadi_verse_fix", "A", "Six moods of a planet now follow the verse: Garvita only in exaltation or moolatrikona, Kshudhita also with Saturn, Mudita also with a benefic, Kshobhita also with a malefic or an enemy's aspect",
  "BPHS 45.11-18 (Santhanam)", "BPHS read-list audit (topic_queue)", "engine/classical.py avasthas (was marked verse_to_verify)"),
 # 23 Dec 2026 daily run
 ("shayanadi_verse", "A", "What each planet gives in each of its twelve states, e.g. Jupiter in Sabha: eloquent, wealthy, learned; many verses are held back (illness, poverty, harsh labels). Needs a birth time good to the ghati; not weighed in reports yet",
  "BPHS 45.40-146 (Santhanam), rules/corpus/bphs_45b.json, coded", "BPHS read-list audit (topic_queue)", "engine/nakshatra_lore.py shayanadi_verse, shayanadi_state"),
 ("sav_house_bands", "A", "Total Ashtakavarga points: above 30 a house is raised, 25-30 middling, under 25 weakened; 11th above 10th, 12th below 11th and the lagna highest is the text's sign of wealth and comfort",
  "BPHS 72.3-8 (Santhanam), rules/corpus/bphs_66_72.json, coded", "BPHS read-list audit (topic_queue)", "engine/nakshatra_lore.py sav_house_bands"),
 ("life_thirds", "A", "Houses 1-4 childhood, 5-8 youth and adulthood, 9-12 old age: the part with more benefics is easier, equal numbers mixed",
  "BPHS 72.9-10 (Santhanam), rules/corpus/bphs_66_72.json, coded", "BPHS read-list audit (topic_queue)", "engine/nakshatra_lore.py life_thirds"),
 ("av_bphs_tables", "A", "The lagna's own Ashtakavarga (49 points), and BPHS's different points for the Moon and Venus, kept as the fallback to the Brihat Jataka tables; also BPHS's subtracting form of the same-lord reduction",
  "BPHS 66.16-68, 68.1-5 (Santhanam); his worked pindas 148, 115 and 197 reproduced", "BPHS read-list audit (topic_queue)", "engine/av_reduced.py ashtakavarga_bphs, ekadhipatya_bphs; rules/variants.py"),
 # 24 Dec 2026 daily run
 ("shashtiamsa_names", "A", "The 60 half-degree parts of a sign by name, kind or harsh; a house weakens when its lord is in a harsh one, and does well when its lord is in a benefic's D16. D60 needs an exact birth time", "BPHS 6.33-41, 7.7-8 (Santhanam; kind or harsh by his marks), rules/corpus/bphs_5_8_26_28.json, coded", "BPHS read-list audit (topic_queue)", "engine/bphs_strength.py shashtiamsa, house_lord_divisions"),
 ("vimshopaka_schemes", "A", "20-point strength in the 6, 7, 10 and 16 division schemes, and how to read it: under 5 cannot help, 5-10 some, 10-15 middling, above 15 wholly favourable", "BPHS 7.17-27 (Santhanam); his worked example, Venus 16.8, reproduced", "BPHS read-list audit (topic_queue)", "engine/bphs_strength.py vimshopaka_scheme, vimshopaka_band"),
 ("hora_and_sun_distance", "A", "Sun, Mars, Jupiter work in the Sun's hora, Moon, Venus, Saturn in the Moon's, Mercury in both; a planet opposite the Sun works fully, at his degree not at all", "BPHS 7.13-15, 7.28-29 (Santhanam)", "BPHS read-list audit (topic_queue)", "engine/bphs_strength.py hora_effect, sun_distance_share"),
 ("karaka_houses", "A", "The same house is also read from its planet: 9th, 10th, 11th from the Sun; 1st, 2nd, 4th, 9th, 11th from the Moon; 3rd from Mars, 6th from Mercury, 5th from Jupiter, 7th from Venus", "BPHS 7.39-43 (Santhanam)", "BPHS read-list audit (topic_queue)", "engine/bphs_strength.py karaka_houses"),
 ("bphs_strength_ways", "A", "BPHS's own way for Varnada, seven-division units, drekkana strength, special aspect values, aspect strength and ishta-kashta, each kept as the fallback to the engine's way; also the least strength needed part by part", "BPHS 5.10-13, 26.9-12, 27.2-6, 27.19, 27.31-36, 28.5-6 (Santhanam)", "BPHS read-list audit (topic_queue)", "engine/bphs_strength.py varnada_bphs and others; rules/variants.py"),
 ("head_rising_scorpio", "A", "Scorpio is a head-rising sign too; the engine's list had left it out", "Saravali 3.24, Hora Ratnam 1.36, Kalaprakasika 29", "BPHS read-list audit (topic_queue)", "engine/coded_eval.py HEAD_RISING (fixed)"),
 ("lagna_lord_aim", "C", "The lagna lord's group of houses (1-5-9 learning and principles, 2-6-10 work and earning, 3-7-11 wishes and relationships, 4-8-12 inner peace) as one hint of what draws a person", "house groups: common modern teaching (B); the lagna-lord reading: single teacher", "officiallovegautam Df_Xwaszy6O", "engine/nakshatra_lore.py lagna_lord_aim"),
 # 25 Dec 2026 daily run
 ("tajika_uchcha_deep_degree", "A", "Year-chart exaltation strength is measured from the deepest debility degree and divided by 9 (full 20 at the deep exaltation degree); the engine had measured from the start of the sign",
  "Tajika Neelakanthi, Samjna Tantra 1.31-32 (worked example: Sun 11s 0d 4m gives 15.56)", "topic queue", "engine/rare_more.py uchcha_20"),
 ("bhava_kutuhalam_houses_periods", "A", "Bhava Kutuhalam 4-5, 15 and 16: house-lord results, gains by the planet linked with the 11th, and period results by the lord's dignity",
  "Bhava Kutuhalam (Jivanatha), Sanskrit with Pathak's Hindi", "corpus reading", "rules/corpus/bhava_kutuhalam_c.json, rules/coded/bhava_kutuhalam_c.json"),
 ("luck_after_marriage_5_9_jupiter", "C", "7th lord in the 5th or 9th with Jupiter's aspect as a hint that luck improves after marriage (helper only, no report calls it yet)",
  "single teacher; the texts name the 3rd, 6th, 7th, 10th and 11th (Jataka Tattva M.73)", "@officiallovegautam DUKWOmrE2dB", "engine/nakshatra_lore.py luck_after_marriage"),
 # 26 Dec 2026 daily run
 ("bhava_kutuhalam_wealth_yogas", "A", "Named wealth links: an angle lord joined with a trine lord even when not strong (the strong form is promised as kingship and held back), and the lagna lord in its own sign in the lagna with its helpers, sign by sign",
  "Bhava Kutuhalam 14.14-26 (Jivanatha), Sanskrit with Pathak's Hindi", "corpus reading", "rules/corpus/bhava_kutuhalam_d.json, rules/coded/bhava_kutuhalam_d.json"),
 ("bhava_kutuhalam_debt_signs", "A", "Signs of loans: a lagna lord that is combust, fallen, in an unfriendly sign or in the 6th, 8th or 12th, joined with the 2nd or 7th lord and not helped by the 9th lord or a benefic; or one tied to the 6th, 8th or 12th lord with no benefic looking on; read as care with borrowing, never as a verdict",
  "Bhava Kutuhalam 14.31-32", "corpus reading", "rules/coded/bhava_kutuhalam_d.json"),
 ("bhava_kutuhalam_comfort_yogas", "A", "Comfort and standing from the 10th lord (from the lagna or the Moon) strong in an angle, trine or the 2nd, and from Jupiter, Venus or the 4th lord well placed",
  "Bhava Kutuhalam 7.21-43", "corpus reading", "rules/coded/bhava_kutuhalam_d.json"),
 ("house_lord_conditions", "A", "The engine can now ask a condition of any house lord, from the lagna or the Moon (joined, aspected, combust, dignity), count how many of a list hold, and test sign groups and own or exalted divisions",
  "needed by Bhava Kutuhalam 7 and 14, BPHS 39-40 and 43", "topic queue", "engine/coded_eval.py lord_token, count_at_least, all_in_signs, good_vargas_min"),
 # 27 Dec 2026 daily run
 ("mirror_house", "B", "Bhavat bhavam: count as many houses on from a house as its own number (5th to 9th, 10th to 7th, 11th to 9th, 4th to 7th); the house reached is a second place to look, never a verdict by itself",
  "Saral Jyotish Part I p.21-22 and common modern practice; Phaladeepika 15.20 has only the parent rule (treat any house as a lagna)", "@officiallovegautam DhIrTdnziZV", "engine/nakshatra_lore.py mirror_house (helper)"),
 ("node_exaltation_gemini", "A", "Rahu exalted in Gemini, Ketu in Sagittarius, with Virgo and Pisces as their own signs, kept as the fallback to the engine's Taurus and Scorpio",
  "Bhava Kutuhalam 1.9 (Jivanatha)", "corpus reading", "rules/variants.py node_exaltation"),
 ("bhava_kutuhalam_basics_women", "A", "Bhava Kutuhalam 1, 3, 6 and 9: basics, childhood dangers, children, women's charts; only learning, talents and comforts may reach a client line; the rest is held back and carries no client wording",
  "Bhava Kutuhalam (Jivanatha), Sanskrit with Pathak's Hindi", "corpus reading", "rules/corpus/bhava_kutuhalam_e.json, rules/coded/bhava_kutuhalam_e.json"),
 # 28 Dec 2026 daily run
 ("tajika_friendship_by_place", "B", "In the year chart friendship goes by place: 3rd, 5th, 9th, 11th friend; 2nd, 6th, 8th, 12th neutral; 1st, 4th, 7th, 10th enemy; used for the year lord since 29 Dec 2026",
  "verses quoted after Samjna Tantra 1.40 (Hillaja's view); the same grouping of aspects in 2.13", "text reading, topic queue", "engine/rare_more.py tajika_relation"),
 ("tajika_decanates_and_hadda", "A", "The year chart's decanate lords run in weekday order from Mars, the Sun and Venus; the text's hadda table differs from ours in Gemini and Sagittarius; used for the year lord since 29 Dec 2026",
  "Tajika Neelakanthi, Samjna Tantra 1.30 and 1.33-38; confirmed 29 Dec 2026 by the critical edition of Hayanaratna 2.5, which has our engine's row for Aquarius", "text reading, topic queue", "engine/rare_more.py tajika_decanate_lord, HADDA_TN; tajika_more.year_balas way='tajika'"),
 # 29 Dec 2026 daily run
 ("tajika_tri_rashi_night_lords", "A", "Correction: in a year chart rising in Capricorn, Aquarius or Pisces the tri-rashi lord is Mars, Jupiter or the Moon by night as well as by day",
  "Tajika Neelakanthi, Samjna Tantra 1.60; Hayanaratna 5.7 (Manittha, Tejahsimha), Gansten 2020", "text reading", "engine/annual.py TRI_RASHI"),
 ("muntha_houses_corrected", "A", "Correction: the muntha helps in houses 1, 2, 3, 5, 9, 10 and 11 of the year chart and asks for effort and care in 4, 6, 7, 8 and 12 (4 and 7 were read as growth, 2 and 3 as mixed)",
  "Varsha Tantra 2.5-16 and Tejahsimha, quoted in Hayanaratna 5.3-5.4", "text reading", "engine/annual.py MUNTHA_GOOD; engine/report_pack.py month charts"),
 ("year_lord_grade", "B", "How much a year lord can deliver by its five-fold points of 20: under 5 powerless, up to 6 little, up to 12 middling, above 12 full",
  "Hayanaratna 2.5: Balabhadra for 6 and 12, Hillaja for under 5", "text reading", "engine/tajika_more.py year_lord_grade"),
 ("moon_as_year_lord", "A", "When the Moon is chosen year lord, the planet it applies to acts for it (the closest one is our tie-break), else the lord of the Moon's sign; the Moon acts itself in Cancer or when it is also the tri-rashi lord",
  "Hayanaratna 5.9 (Tajikamuktavali-tippani 4.6-8; Tejahsimha 14.3)", "text reading", "engine/tajika_more.py moon_rule"),
 ("hayanaratna_ch2_ch5", "A", "Hayanaratna chapters 2 and 5: Tajika aspects, dignities, strengths, muntha, year lord and year-chart combinations; those about danger, death, illness, loss or royal rank, and promises of a certain good result, are held back; nearly all wait for year-chart condition words",
  "Hayanaratna (Balabhadra, 1649), ed. and tr. Gansten, Brill 2020, CC BY 4.0", "corpus reading", "rules/corpus/hayanaratna.json, rules/coded/hayanaratna.json"),
 # 30 Dec 2026 daily run
 ("tajika_yogas_corrected", "A", "Correction: in the year chart Nakta needs a swifter planet leaving one lord and reaching the other, Yamaya a planet slower than both, Manau counts Mars or Saturn on either side of the swifter lord, Kamboola the Moon reaching either lord, two weak linked lords are helped by a dignified third planet, and Gairi-kamboola needs a Moon without links about to reach a dignified planet",
  "Samjna Tantra 2.25-36 with its examples; Hayanaratna 3.5-3.9 and 3.13 (Gansten 2020)", "text reading", "engine/annual.py tajika_yogas"),
 ("tajika_aspect_by_sign", "A", "Correction: a year-chart aspect is the one the two signs make; planets at the far ends of signs were linked by a neighbouring aspect; equal degrees, or less than one degree past, still count as coming together. Known gap: a link across a sign end is not made",
  "Hayanaratna 3.3-3.6 (aspect by place, then by orb); Samjna Tantra 2.18", "text reading", "engine/annual.py _tajika_link (also used by engine/prashna.py)"),
 ("saham_points_corrected", "A", "Correction: name, friends and greatness are built on the finished fortune point (with its extra sign), and ability is Jupiter less Mars when Mars rules the lagna; the fallback way of friends now follows the verse",
  "Samjna Tantra 3.5-3.9; Hayanaratna 4.2-4.3", "text reading", "engine/annual.py saham_point, sahams"),
 ("saham_full_table", "A", "Seventy-three sahams of the year-chart texts as points, day and night; private ones are marked held back; not used in reports yet",
  "Samjna Tantra 3.5-24; Yadava, Tajikamuktavali and Hillaja in Hayanaratna 4.3", "corpus reading", "engine/sahams_more.py saham_table"),
 ("saham_strength", "B", "A saham is strong when its lord or a benefic joins or sees it and its lord is sound; malefic joined but benefic seeing means trouble first, good later; poverty, death, illness, rivals, strife, dullness and debts are read in reverse",
  "Hayanaratna 4.6 (Romaka, Yadava, Samjna Tantra 3.33, 3.36); the three grades are our join of their rules", "corpus reading", "engine/sahams_more.py saham_reading"),
 ("ithasala_points", "B", "How strong a year-chart link is, of 20, by the swifter planet's orb, and Yadava's twelve days for each degree still to go; not tested as timing",
  "Hayanaratna 3.3-3.4 (Balabhadra's own verses, with his example); Tajikayogasudhanidhi 6.35", "corpus reading", "engine/tajika_more.py link_points"),
 ("hayanaratna_ch3_ch4", "A", "Hayanaratna chapters 3 and 4: the sixteen year-chart yogas and the sahams with their results; loss, danger, death, relatives, marriage, children and promises are held back; most results wait for year-chart condition words",
  "Hayanaratna (Balabhadra, 1649), ed. and tr. Gansten, Brill 2020, CC BY 4.0", "corpus reading", "rules/corpus/hayanaratna.json, rules/coded/hayanaratna.json"),
 # 31 Dec 2026 daily run
 ("year_house_judgement", "A", "In the year chart a house does well when its lord and benefics sit in it or see it and badly under malefics; the greater number wins; its lord in an angle from the lagna or from the house raises it, in the 6th, 8th or 12th lowers it; planets sitting in the 6th work the other way round",
  "Abdatantra (Varsha Tantra) 5.1 and Balabhadra in Hayanaratna 6.1, p.557-561 (Gansten 2020)", "text reading", "engine/year_houses.py house_state"),
 ("year_planet_in_house_two_books", "A", "What each planet from the Sun to Rahu gives in each house of the year chart, from two old lists that often agree and sometimes contradict (Mercury in the 8th, Venus in the 3rd); both are kept, health, birth, rival and hard halves are held back",
  "Tajikapadmakosha 1.1-8.12 and Manittha, quoted in Hayanaratna 6.2-6.13 (these Manittha verses are not in his standard text)", "text reading", "engine/year_houses.py house_lines"),
 ("year_travel_direction", "B", "A year or question journey goes by the sign of the strongest planet of the travel link: fire east, earth south, air west, water north; if equal, the planet in an angle; if none, the ninth sign",
  "Romaka and Balabhadra's rule, Hayanaratna 6.10, p.699", "text reading", "engine/year_houses.py travel_direction"),
 ("hayanaratna_ch6", "A", "Hayanaratna chapter 6, the twelve houses of the year chart, read in full: money, siblings, home, children, partner, travel, work, gains and spending; death, illness, birth, marriage and war forecasts are held back; most lord links wait for year-chart condition words",
  "Hayanaratna 6.1-6.13 (Gansten 2020, CC BY 4.0)", "corpus reading", "rules/corpus/hayanaratna.json, rules/coded/hayanaratna.json"),
 # 1 Jan 2027 daily run
 ("year_period_systems", "A", "A year can be divided among the planets in many ways: by degree differences, aspect strength, the houses, planetary hours, the lagna's haddas, natural days, the birth star (mudda) or the Moon's star at the year's start (Balarama); the text uses the one whose own mark is strong",
  "Hayanaratna 7.1-7.6, 7.9-7.11, p.743-881 (Gansten 2020), with worked examples", "text reading", "engine/year_periods.py (house periods not coded); not tested as timing"),
 ("mudda_first_period_balance", "A", "The first mudda period of a year is cut by the part of the birth star the Moon had crossed at birth, and the crossed part closes the year",
  "Tajikamuktavali 82-86 and tippani in Hayanaratna 7.9, p.841-845", "text reading", "engine/annual.py mudda_dasha way='balance' (fallback, rules/variants.py mudda_balance)"),
 ("mudda_dates_fill_the_year", "A", "The 360 days of the year periods are solar days, so their dates must be stretched to the calendar year; before this the last five days before each birthday had no mudda period",
  "Hayanaratna 7.1 and 7.5, p.747-753, 801", "text reading", "engine/annual.py mudda_dasha SOLAR_DAY"),
 ("hayanaratna_ch7", "A", "Hayanaratna chapter 7, the periods inside the year, read in full: what each planet's period gives at four strengths (two books) and its sub-periods in three systems; hard, health, birth, marriage and rival halves are held back",
  "Hayanaratna 7.1-7.11 (Gansten 2020, CC BY 4.0)", "corpus reading", "rules/corpus/hayanaratna.json, rules/coded/hayanaratna.json, engine/year_periods.py period_lines"),
]

# Already in the engine before scouting (counted, nothing to add)
KNOWN = [
 ("arudha_lagna_calc", "Arudha pada = as far from the lord as the lord is from the house; if that is the house itself it goes to the 10th from it, if the 7th it goes to the 4th (BPHS 29.1-5)", "engine/jaimini.py arudha (verses now cited in rules/corpus/bphs_25_31.json)"),
 ("argala_places", "Argala from 2nd, 4th, 11th (and 5th), obstructed by 12th, 10th, 3rd (9th) (BPHS 31.3-8)", "engine/corroboration.py _argala, engine/jaimini_score.py"),
 ("nakshatra_devata", "Deity of each nakshatra", "rules/remedy_universe.py NAKSHATRA (Taittiriya Brahmana)"),
 ("nakshatra_tree", "Tree of each nakshatra", "rules/remedy_universe.py (C, lists disagree)"),
 ("navagraha_beej", "Navagraha beej mantras", "rules/remedy_universe.py"),
 ("viparita_named", "Harsha / Sarala / Vimala", "rules/teacher_notes.py (A)"),
 ("starlord_theory", "A planet gives results through its nakshatra lord", "engine/kp.py, relations.py"),
 ("speculation_5_8_11", "5th speculation, 8th sudden gain, 11th gains", "engine/career_fit.py, classical.py"),
 ("panch_mahapurusha", "Ruchaka, Bhadra, Hamsa, Malavya, Shasha", "engine/yoga_registry.py"),
 ("vargottama", "Vargottama strength", "engine/vargas.py"),
 ("nakshatra_seven_classes", "Seven star classes (sthira, mridu, tikshna, chara, ugra, laghu, mishra = our sadharana); membership matches", "engine/muhurta.py STAR_GROUP (classes); work per class in rules/corpus/brihat_samhita_w5c.json BS 98.4-9 (BS chara list has Hasta, not Punarvasu)"),
 ("ninth_lord_star_loop", "9th lord in 6th placed in a star whose lord sits in the 9th links 6th and 9th matters", "same as starlord_theory: engine/kp.py, relations.py"),
 ("mahapurusha_effects", "Ruchaka/Bhadra/Hamsa/Malavya/Shasha natures (brave, clever speaker, respected, comforts, hardworking)", "rules/corpus/bphs_w5c.json (BPHS 75 traits); conditions engine/yoga_registry.py"),
 ("nakshatra_tree_table", "Tree of each nakshatra (Kuchila, Amla, Gular ... Mahua); the reel's list matches ours except Hasta (Reetha), Vishakha (Katran), Jyeshtha (Neem), P.Ashadha (Ashok): regional lists differ", "rules/trees.py NAK_TREE (Nakshatravana list; toxic ones swapped)"),
 ("sade_sati_12_1_2", "Sade Sati = Saturn transiting the 12th, 1st and 2nd sign from the natal Moon, in three phases; the reel's ingress table matches Lahiri (Saturn to Pisces 29 Mar 2025, to Aries 3 Jun 2027, to Taurus 8 Aug 2029, checked with swisseph; first ingresses only: Saturn is back in Pisces 20 Oct 2027 to 23 Feb 2028 and re-enters Aries 5 Oct 2029)", "engine/summary_engine.py sade_sati (officiallovegautam DY8-IfGT66K)"),
 ("ashwini_basics", "Ashwini is the 1st star, in Aries (Mars), lord Ketu", "engine/chart.py NAKSHATRAS, rules/remedy_universe.py (officiallovegautam DY1n_IsT3mb)"),
 ("shayanadi_calc", "Twelve states of a planet (shayanadi) by star, planet and navamsa number (BPHS 45.30-37); the sub-state is built only on the Bhava Kutuhalam reading", "engine/points_more.py special, engine/bk_avastha.py (sub-state)"),
 ("baladi_jagradadi", "Five age states by 6-degree parts and the awake / dreaming / asleep states (BPHS 45.3-6); 22 Dec: debilitated now counts as asleep; old state still 0.25 where the verse says negligible", "engine/classical.py avasthas"),
 ("lagna_lord_12_houses", "Lagna lord in each house: the reel's list agrees in the main with BPHS 24.1-12 for the 2nd, 3rd, 9th, 10th and 11th; the text's own lines are kept (e.g. 5th: honourable but quick to anger; 8th: scholar)", "engine/nakshatra_lore.py bhava_lord_verse (officiallovegautam DWzED2UkyWp)"),
 ("av_reductions_pinda", "Trikona and same-lord reductions, sign and planet factors, yoga pinda (BPHS 67-69)", "engine/classical.py av_pinda, engine/av_reduced.py; verses now in rules/corpus/bphs_66_72.json"),
 # 24 Dec 2026 daily run
 ("sixteen_vargas", "The sixteen divisions and their use (BPHS 6.2-33, 7.1-8)", "engine/vargas.py, strength.py d2-d30; verses now in rules/corpus/bphs_5_8_26_28.json"),
 ("special_lagnas_sign_aspects", "Bhava, Hora, Ghatika lagna (BPHS 5.2-8) and sign aspects (BPHS 8)", "engine/classical.py special_lagnas, engine/jaimini.py rashi_aspects"),
 ("aspect_values_shadbala", "Common aspect values out of 60 (BPHS 26.6-8; the special aspects differ, see variants special_aspect_values) and the six strengths (BPHS 27)", "engine/strength.py drishti_value, shadbala"),
 ("nakshatra_deity_mantra_table", "Deity of each star and its name mantra; the reel's table matches ours, except that it prints Indragni for Jyeshtha (its own mantra says Indra, which is right)", "rules/remedy_universe.py NAKSHATRA (officiallovegautam De3qFV8zEsu)"),
 ("star_lord_in_12th_expense", "A planet whose star lord sits in the 12th links its matters to spending", "engine/kp.py, relations.py (officiallovegautam DWQMVOaS7SX)"),
 # 25 Dec 2026 daily run
 ("luck_after_marriage_7th_lord", "7th lord in the 7th, 10th or 11th (also 3rd, 6th): luck improves after marriage (Jataka Tattva M.73)", "rules/corpus/jataka_tattva*.json, bharatiya_jyotish (officiallovegautam DUKWOmrE2dB)"),
 ("tenth_lord_star_lord", "The star lord of the 10th house planet shows how career matters open; the Moon stands for food, Saturn for oil and the disabled", "same as starlord_theory: engine/kp.py, relations.py (officiallovegautam DU5dV_nkrGj)"),
 ("lagna_lord_12_houses_again", "The lagna lord in twelve houses, a second reel with the same list", "engine/nakshatra_lore.py bhava_lord_verse; differences already ruled on 23 Dec (officiallovegautam DTRs8Mlk-R5)"),
 # 26 Dec 2026 daily run
 ("ninth_lord_house_and_star", "The 9th lord's house names the field where fortune opens, and its star lord shows how (Hasta: skill of the hands)", "BPHS 24.97-108 in engine/nakshatra_lore.py bhava_lord_verse; star lord as starlord_theory, engine/kp.py (officiallovegautam DhQEQSWBQn4)"),
 ("vipat_tara_days", "Vipat is the 3rd, 12th and 21st star from the birth star; do not begin large matters on those Moon days", "engine/nakshatra_lore.py navatara, engine/daily.py tarabala (officiallovegautam DhXzySizbpy)"),
 ("highest_sav_house_as_11th", "The house with the most points also serves the house from which it is the 11th", "engine/nakshatra_lore.py sav_income_house (officiallovegautam DhFb0xqTbL-)"),
 # 27 Dec 2026 daily run
 ("sav_11_vs_12", "Total points of the 11th above the 12th: income stays above spending; the reverse: money comes but does not stay", "engine/wealth.py surp.sav_10_11_12 (Jataka Parijata 10.56), rules/teacher_notes.py sav_flow (officiallovegautam DhAsRDRz-lB)"),
 ("sav_10_vs_11", "Total points of the 11th above the 10th: gains come easily for the effort; the reverse: more effort than gain", "same as sav_flow and Jataka Parijata 10.56 (officiallovegautam DhAsRDRz-lB; one line of the reel's own table prints the two the wrong way round)"),
 # 28 Dec 2026 daily run
 ("sampat_tara_wealth", "Sampat, the 2nd, 11th and 20th star from the birth star, is the wealth star of the nine; all three share one star lord", "engine/nakshatra_lore.py navatara (officiallovegautam DfUbvpNzGy2)"),
 ("samudrika_mark_lists", "Fish, umbrella, lotus, flag, plough and like marks on palm or sole as signs of rank and wealth", "Brihat Samhita 68-70 and Samudrik Bhagya in rules/corpus; Bhava Kutuhalam 8 says much the same"),
 # 1 Jan 2027 daily run
 ("tenth_lord_star_and_house", "The star lord of the 10th lord colours the work and its house the place (10th lord in a star of Mercury in the 8th: research, insurance, accounts, writing; in a star of Rahu in the 1st: technology, online work, abroad, advice)", "the star-lord part is in engine/kp.py, relations.py; the house as the place of the remedy is this teacher's own (officiallovegautam DhkRUHnzFNl)"),
]

# Not adopted, with the reason (so the daily run does not pick them up again)
REJECTED = [
 ("labh_nakshatra_19th", "The 19th star is Adhana in Phaladeepika 26.28, not a 'labh' star; the '100% income' claim is a guarantee"),
 ("ati_mitra_only_27th", "Parama Mitra is the 9th, 18th and 27th star, not the 27th alone"),
 ("lochana_for_business", "Lochana groups are used for lost objects, not for business launches or fame"),
 ("sarala_sudden_wealth", "Classical Sarala yoga gives long life, courage, learning and prosperity, not 'sudden massive wealth'"),
 ("vedha_100_percent", "'Three malefics on the janma star = 100% physical issue': guarantee and a health forecast"),
 ("loyal_partner_100", "'Mars or Rahu aspect on the 7th will surely trouble the marriage': fear framing; 7th-house factors already scored"),
 ("ati_mitra_gems", "Gem by nakshatra lord: gems are on the never-advise list"),
 ("sthira_lifetime_guarantee", "'Work begun in a sthira star will last a lifetime': guarantee; the texts only call these stars fit for lasting starts"),
 ("shani_tree_instant_relief", "'Worship the tree of Saturn's star and pain ends at once (Narada Purana)': verse not traced in 2 searches, and 'instant relief' is a guarantee; the tree care itself went to the remedy scout"),
 ("ugra_tikshna_modern_uses", "Litigation, police raids and debt recovery under ugra/tikshna stars: modern extensions; KP 21.18 even says money lent under them does not return, so not adopted"),
 ("hamsa_advice_never_harms", "'Advice from someone with Hamsa yoga will never harm you': a guarantee, and about another person's chart"),
 ("ninth_lord_12_foreign_luck", "9th lord in the 12th is not 'fortune through foreign travel' in BPHS 24.108: it gives loss of fortune and spending on good acts; text wins"),
 ("luck_instant_trigger", "'Feed dogs and cows and luck starts at once (haatho-haath)': guarantee of instant result; the remedies went to the remedy scout"),
 ("medical_case_reading", "Disease reading from D1/D30 nakshatra loops: health diagnosis is outside what we give"),
 ("trik_mahadasha_upheaval", "'Any 6th/8th/12th mahadasha brings major upheaval': blanket fear claim; BPHS judges a dasha by its lord's placement, strength and yogas (dusthana lords can even give Viparita results). The seva remedies went to the remedy scout"),
 ("ashwini_presence_heals", "'Just being near an Ashwini native heals people' and 'medicine daan on Tuesday will surely speed life like a rocket (yakeen maniye)': unproven claim and a guarantee; the daan went to the remedy scout"),
 ("shani_ten_signs", "Ten everyday signs (fewer friends, more duties, liking solitude...) that Saturn's dasha or Sade Sati will be '100% excellent': a guarantee, no text gives such signs; the texts judge Saturn by placement, strength and points"),
 ("lagna_lord_every_wish", "Lagna lord in the 11th 'fulfils every wish' and in the 7th 'fortune rises after marriage': BPHS 24.11 gives steady gains and fame, 24.7 gives a benefic lagna lord wandering or want unless strong; text wins"),
 ("lagna_lord_12_foreign", "Lagna lord in the 12th as 'settling abroad': BPHS 24.12 speaks of fruitless spending and lack of ease when no benefic helps, not of foreign lands; text wins"),
 ("prarabdha_fool", "'Who does not accept prarabdha is the biggest fool; nothing is in our hands': no chart rule in it, and fatalistic wording"),
 # 24 Dec 2026 daily run
 ("lagna_lord_only_purpose", "'Only the lagna lord tells why you were born, believe me': an absolute from one planet; kept only as a mild hint (lagna_lord_aim)"),
 ("eleventh_lord_bharani_kitchen", "11th lord in the 4th in Bharani as 'income from a commercial kitchen', and its star lord in the 12th as 'cloud kitchen': fitted to one client; BPHS 24.124 gives gains through the mother's side, house and land; text wins"),
 ("salt_and_box_circuit", "'Pink salt and a silver box close an energy circuit between the 2nd, 7th and 11th houses and raise income': no text, a promised result; the acts themselves went to the remedy scout"),
 # 25 Dec 2026 daily run
 ("feeding_100_percent_career", "'Feeding blind or leprosy-affected people on Saturdays gives a 100% benefit to career': a guarantee; the giving itself went to the remedy scout"),
 ("success_only_after_marriage", "'Your real success, in money and health, will come only after marriage': an absolute, and a health promise. For the 7th lord Jataka Tattva M.73 only says lucky after marriage (M.72 does say 'only', but of Venus); we keep the milder reading"),
 # 26 Dec 2026 daily run
 ("vipat_lord_gems_colours", "Gem and colour picked by the lord of the Vipat star: gems are on the never-advise list; the Ishta puja and giving went to the remedy scout"),
 ("vipat_partner_ban", "Refusing a business partner because their birth star is your Vipat: tara koota belongs to marriage matching, where it is one part among many; no text found that uses it alone to refuse a partner"),
 ("tenth_lord_12_only_hospital", "'100 percent confirmed: with the 10th lord in the 12th, career works only through hospital or foreign work': a guarantee; BPHS 24.120 speaks of spending through rulers and worry despite skill; text wins"),
 # 27 Dec 2026 daily run
 ("career_10th_alone_100_wrong", "'Judge career from the 10th alone without the 7th and you will be 100 percent wrong': an absolute; the mirror house is kept only as a second place to look"),
 ("sav_1_vs_8_health", "Lagna points above the 8th as 'good health', below as a health warning: a health forecast, and no text found for the pair"),
 ("sav_12_over_11_foreign", "12th points above the 11th as charity or foreign life: one teacher's reading of a plain sign of spending; no text found"),
 # 28 Dec 2026 daily run
 ("sampat_lord_100_wealth", "'Worship the deity of your Sampat star's lord and you will 100% build great wealth': a guarantee; the worship itself went to the remedy scout"),
 ("deity_table_venus_ganesha", "The reel's deity table gives Venus to Ganesha and Mercury to Lakshmi; ours keeps Venus with Lakshmi and Mercury with Vishnu or Ganesha (rules/remedy_universe.py PLANET); no source given in the reel"),
 ("womens_body_marks", "Bhava Kutuhalam 10 judges a woman's worth, conduct, fertility and her husband's life by her body: recorded as held back, never used; the symbolic marriage rite in 10.125-127 is not advised either"),
 # 1 Jan 2027 daily run
 ("remedy_only_by_star", "'A remedy gives fruit only when done by the planet's nakshatra': an absolute with no text found; our books give remedies by planet, period and house too. The tree and service acts went to the remedy scout (officiallovegautam DhkRUHnzFNl)"),
]
