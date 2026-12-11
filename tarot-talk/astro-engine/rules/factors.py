"""
REGISTRY OF EVERYTHING THAT CAN AFFECT A PERSON (in the traditions we cover).

Built by walking the tables of contents of the main texts, not from memory:
BPHS (97 ch.), Phaladeepika (28 ch.), Jaimini Upadesa Sutras, Tajika
Neelakanthi (annual), Muhurta Chintamani (timing), Prashna Marga (question
charts), Brihat Samhita (omens / mundane), KP readers' method list, Lal Kitab
concepts. Plus a short list of life basics outside astrology that a
consultant should always ask about.

Each factor:
  scope   : when it acts  -> life, year, month, day, hour, moment
  areas   : which part of life
  needs   : birth | birth+date | birth+date+place | question_time |
            observation (cannot be computed) | partner_birth | book
  status  : built | partial | next | later | needs_book | not_computable |
            outside_astrology
"""

AREAS = ["self_health", "mind", "wealth", "career", "marriage", "children",
         "education", "home_property", "travel_foreign", "siblings",
         "parents", "enemies_legal_debt", "spiritual", "all"]


def F(id, name, hi, system, scope, areas, source, needs, status, note=""):
    return {"id": id, "name": name, "name_hi": hi, "system": system,
            "scope": scope, "areas": areas, "source": source,
            "needs": needs, "status": status, "note": note}


L, Y, M, D, H, MO = "life", "year", "month", "day", "hour", "moment"
ALL = ["all"]

FACTORS = [
# ------------------------------------------------ natal foundations
F("lagna", "Ascendant (lagna)", "लग्न", "vedic", [L], ALL, "BPHS 4-5", "birth", "built"),
F("planet_sign_house", "Planet in sign and house", "ग्रह राशि-भाव", "vedic", [L], ALL, "BPHS 3, Phaladeepika 8", "birth", "built"),
F("nakshatra_pada", "Nakshatra and pada of each planet", "नक्षत्र-पद", "vedic", [L], ALL, "BPHS 3", "birth", "built"),
F("dignity", "Exaltation, debility, own, moolatrikona", "उच्च-नीच-स्वगृह", "vedic", [L], ALL, "BPHS 3", "birth", "built"),
F("combustion", "Combustion (asta)", "अस्त", "vedic", [L, Y, D], ALL, "classical", "birth", "built"),
F("retrograde", "Retrograde planets", "वक्री", "vedic", [L, M, D], ALL, "BPHS 27 (chesta)", "birth", "built"),
F("functional_nature", "Functional benefic/malefic by lagna", "कारक-अकारक", "vedic", [L], ALL, "BPHS 34", "birth", "built"),
F("bhava_lords", "Effects of house lords placed in houses", "भावेश फल", "vedic", [L], ALL, "BPHS 24", "birth", "built", "house-lord placement read for all 12 houses in plain words (BPHS 24 principle, rule-based); verse text still to add"),
F("bhava_effects", "Effects of each of the 12 houses", "भाव फल", "vedic", [L], ALL, "BPHS 11-23, Phaladeepika 15-16", "birth", "built", "house verdicts and bhava bala ranks with house-lord text (report_pack)"),
F("karakas_fixed", "Fixed significators (karakatwa)", "स्थिर कारक", "vedic", [L], ALL, "BPHS 32-33", "birth", "built"),
F("shadbala", "Six-fold strength", "षड्बल", "vedic", [L], ALL, "BPHS 27", "birth", "built", "all six balas incl. abda, masa, vara, hora, yuddha (Kali ahargana convention)"),
F("ishta_kashta", "Ishta/Kashta phala (good vs bad capacity)", "इष्ट-कष्ट फल", "vedic", [L], ALL, "BPHS 28", "birth", "built"),
F("bhava_bala", "House strength (bhava bala)", "भाव बल", "vedic", [L], ALL, "BPHS 27", "birth", "built", "Raman method: lord's shadbala, dig by sign kind, drishti on cusp, occupation"),
F("vimshopaka", "Vimshopaka 20-point varga strength", "विंशोपक बल", "vedic", [L], ALL, "BPHS 7", "birth", "built"),
F("avasthas", "Planet states (baladi, jagradadi, deeptadi, lajjitadi)", "अवस्था", "vedic", [L], ALL, "BPHS 45", "birth", "built", "baladi, jagradadi, deeptadi (Phaladeepika 3), lajjitadi"),
F("vargas_16", "16 divisional charts D1-D60", "षोडश वर्ग", "vedic", [L], ALL, "BPHS 6-7", "birth", "built", "D1,D2,D3,D7,D9,D12,D30 built"),
F("d9", "Navamsa (marriage, inner strength)", "नवांश", "vedic", [L], ["marriage", "spiritual"], "BPHS 6-7", "birth", "built"),
F("d10", "Dasamsa (career)", "दशमांश", "vedic", [L], ["career"], "BPHS 6-7", "birth", "built"),
F("d4_d7_d12_d24", "D4 property, D7 children, D12 parents, D24 education", "चतुर्थांश आदि", "vedic", [L], ["home_property", "children", "parents", "education"], "BPHS 6-7", "birth", "built"),
F("d60", "Shashtiamsa (past karma)", "षष्ट्यंश", "vedic", [L], ALL, "BPHS 6-7", "birth+exact time", "built", "needs birth time within ~1 minute"),
F("special_lagnas", "Hora, ghati, bhava, varnada lagna", "विशेष लग्न", "vedic", [L], ["wealth", "career"], "BPHS 5", "birth", "built"),
F("upagrahas", "Gulika, Mandi and other shadow points", "उपग्रह (गुलिक, मांदी)", "vedic", [L, D], ALL, "BPHS 25, Phaladeepika 25", "birth", "built"),
F("rashi_drishti", "Sign aspects (rashi drishti)", "राशि दृष्टि", "jaimini", [L], ALL, "BPHS 8, Jaimini 1.1", "birth", "built"),
F("graha_drishti", "Planet aspects with strength", "ग्रह दृष्टि", "vedic", [L], ALL, "BPHS 26", "birth", "built"),
F("argala", "Argala (intervention) and obstruction", "अर्गला", "vedic", [L], ALL, "BPHS 31", "birth", "built"),
F("arudha_padas", "Arudha padas (image/perception of each house)", "आरूढ़ पद", "jaimini", [L], ALL, "BPHS 29, Jaimini 1.1", "birth", "built"),
F("upapada", "Upapada (spouse and marriage)", "उपपद", "jaimini", [L], ["marriage"], "BPHS 30", "birth", "built"),
F("chara_karakas", "Chara karakas (atmakaraka etc.)", "चर कारक", "jaimini", [L], ALL, "BPHS 32, Jaimini 1.1", "birth", "built"),
F("karakamsa", "Karakamsa (soul's direction, career, deity)", "कारकांश", "jaimini", [L], ["spiritual", "career"], "Jaimini 1.2", "birth", "built"),
F("relations_graph", "All planet/house relationships, chains, axes", "संबंध", "vedic", [L], ALL, "BPHS 3,26,31,34", "birth", "built"),
F("ashtakavarga", "Ashtakavarga bindus", "अष्टकवर्ग", "vedic", [L, Y, M, D], ALL, "BPHS 66-72", "birth", "built"),
F("av_shodhana", "Trikona/ekadhipatya shodhana, pinda", "शोधन, पिंड", "vedic", [L], ALL, "BPHS 67-69", "birth", "built", "trikona and ekadhipatya shodhana, rashi and graha pinda (BPHS 67-69 rules)"),
F("rays", "Planetary rays (rashmi)", "रश्मि", "vedic", [L], ALL, "BPHS 73", "birth", "built", "linear rashmi; total bands (BPHS 73); own-sign doubling not applied"),
F("sudarshana", "Sudarshana chakra (lagna, Moon, Sun together)", "सुदर्शन चक्र", "vedic", [L, Y], ALL, "BPHS 74", "birth", "built", "year house from lagna, Moon and Sun (BPHS 74); scoring is our design"),
F("elements_gunas", "Elements and gunas of the chart", "तत्व, गुण", "vedic", [L], ["mind", "self_health"], "BPHS 76-77", "birth", "built"),
F("yogas_raja", "Raja yogas", "राज योग", "vedic", [L], ["career", "wealth"], "BPHS 34,39-40", "birth", "built", "kendra-kona, 5-9, viparita family, neecha bhanga; weighted by the weakest member planet"),
F("yogas_nabhasa", "Nabhasa yogas (32 shape patterns)", "नाभस योग", "vedic", [L], ALL, "BPHS 35", "birth", "built", "all 32 (ashraya 3, dala 2, akriti 20, sankhya 7)"),
F("yogas_moon_sun", "Moon and Sun yogas (sunapha, anapha, vesi...)", "चंद्र-सूर्य योग", "vedic", [L], ["mind", "wealth"], "BPHS 37-38", "birth", "built"),
F("yogas_wealth_penury", "Wealth and poverty combinations", "धन-दारिद्र्य योग", "vedic", [L], ["wealth"], "BPHS 41-42", "birth", "built", "BPHS 41-42 general rules; poverty shown only as a tendency"),
F("yogas_mahapurusha", "Pancha mahapurusha", "पंच महापुरुष", "vedic", [L], ALL, "BPHS 75", "birth", "built"),
F("yogas_ascetic", "Renunciation/spiritual yogas", "संन्यास योग", "vedic", [L], ["spiritual"], "BPHS 79, Phaladeepika 27", "birth", "built", "BPHS 79 pravrajya with the 10th lord; path by the strongest planet"),
F("conjunction_results", "Results of two-planet conjunctions", "युति फल", "vedic", [L], ALL, "Phaladeepika 18", "birth", "built", "Phaladeepika 18, paraphrased"),
F("livelihood", "Source of livelihood / profession", "आजीविका", "vedic", [L], ["career"], "Phaladeepika 5", "birth", "built", "Phaladeepika 5 method in the report; skipped when D9 is birth-time sensitive"),
F("career_fit", "Which work fits and which to avoid, with reasons", "कार्य उपयुक्तता", "vedic", [L], ["career"], "Phaladeepika 5, BPHS 34, D10, KP, Jaimini", "birth", "built", "engine/career_fit.py: same rules for every line of work; shown in the Kundli Phal business section"),
F("disease", "Disease tendencies (for health care, not diagnosis)", "रोग प्रवृत्ति", "vedic", [L, Y], ["self_health"], "Phaladeepika 14, Prashna Marga", "birth", "built", "consultant only: body areas for check-ups, never a diagnosis"),
F("female_horoscopy", "Female horoscopy chapters", "स्त्री जातक", "vedic", [L], ["marriage", "children"], "BPHS 80, Phaladeepika 11", "birth", "built", "modern scope only: gender-aware karakas (Jupiter for husband); dated chapters left out on purpose"),
F("seventh_house", "7th house / marriage matters", "विवाह", "vedic", [L], ["marriage"], "Phaladeepika 10", "birth", "built", "7th lord, Venus (and Jupiter for women), planets in 7th, upapada; married-life harmony area"),
F("children", "Birth of children (5th house)", "संतान", "vedic", [L], ["children"], "Phaladeepika 12, BPHS 16", "birth", "built", "5th lord, Jupiter, putrakaraka, 5th from Moon, SAV; doctor first"),
F("longevity", "Longevity calculations", "आयु", "vedic", [L], ["self_health"], "BPHS 43, Phaladeepika 13", "birth", "not_computable", "INTERNAL ONLY: never told to clients"),
F("maraka", "Maraka periods -> shown only as 'health care period'", "मारक", "vedic", [L], ["self_health"], "BPHS 44", "birth", "built"),
F("inauspicious_birth", "Inauspicious birth: amavasya, krishna chaturdashi, bhadra, gandanta, sankranti, eclipse, mula/jyeshtha", "अशुभ जन्म", "vedic", [L], ALL, "BPHS 85-94", "birth", "built", "with their shanti remedies"),
F("past_curses", "Curses from previous birth (putra dosha etc.)", "पूर्वजन्म शाप", "vedic", [L], ["children"], "BPHS 83", "birth", "built", "BPHS 83 indications, consultant only, never shown as a curse"),
F("remedies_bphs", "Remedies for malefic planets", "ग्रह शांति", "vedic", [L, Y, D], ALL, "BPHS 84", "birth", "built", "japa counts, homa wood, dakshina verified in Sanskrit"),
F("lost_horoscopy", "Lost horoscope / birth time rectification", "नष्ट जातक", "vedic", [L], ALL, "BPHS 78", "question_time", "built", "rectification aid from the client's life events (readings_extra.rectify)"),
F("moles_body", "Moles, marks, body features (samudrika)", "तिल, सामुद्रिक", "samudrika", [L], ALL, "BPHS 81-82", "observation", "not_computable"),
# ------------------------------------------------ dashas (time)
F("vimshottari", "Vimshottari mahadasha / antardasha", "विंशोत्तरी दशा", "vedic", [L, Y], ALL, "BPHS 46-60", "birth", "built"),
F("pratyantar", "Pratyantar dasha (weeks-months)", "प्रत्यंतर दशा", "vedic", [M], ALL, "BPHS 61", "birth+date", "built"),
F("sookshma_prana", "Sookshma and prana dasha (days-hours)", "सूक्ष्म, प्राण दशा", "vedic", [D, H], ALL, "BPHS 62-63", "birth+date", "built"),
F("yogini", "Yogini dasha", "योगिनी दशा", "vedic", [L, Y], ALL, "BPHS 46", "birth", "built"),
F("conditional_dashas", "Ashtottari, Dwisaptati, Shodashottari etc.", "सशर्त दशाएँ", "vedic", [L], ALL, "BPHS 46", "birth", "built", "8 conditional dashas with BPHS conditions (JHora counting conventions)"),
F("kalachakra", "Kalachakra dasha", "कालचक्र दशा", "vedic", [L], ALL, "BPHS 49,64, Phaladeepika 22", "birth", "built", "savya/apasavya pada tables checked against paramayus; gati jumps not applied"),
F("chara_dasha", "Chara dasha (sign periods)", "चर दशा", "jaimini", [L, Y], ALL, "BPHS 50, Jaimini", "birth", "built"),
F("rashi_dashas", "Narayana, shoola, sthira etc.", "राशि दशाएँ", "jaimini", [L], ALL, "BPHS 46-50", "birth", "built", "Narayana dasha (Sanjay Rath reading); other rashi dashas not added"),
F("dasha_effects_text", "Text results for each MD-AD pair", "दशा फल", "vedic", [L, Y], ALL, "BPHS 52-60, Phaladeepika 19-21", "birth", "built", "Phaladeepika 20 house-lord dashas + bhukti rules"),
# ------------------------------------------------ year
F("varshaphal", "Annual chart (solar return)", "वर्षफल", "tajika", [Y], ALL, "Tajika Neelakanthi", "birth+date+place", "built"),
F("muntha", "Muntha (progressed lagna, 1 sign/year)", "मुंथा", "tajika", [Y], ALL, "Tajika Neelakanthi", "birth+date", "built"),
F("year_lord", "Lord of the year", "वर्षेश", "tajika", [Y], ALL, "Tajika Neelakanthi", "birth+date+place", "built", "Tajika year chart in the report: varsha lagna, year lord, muntha, mudda dasha"),
F("tajika_yogas", "16 Tajika yogas (ithasala etc.)", "ताजिक योग", "tajika", [Y], ALL, "Tajika Neelakanthi", "birth+date+place", "built", "all 16, retrograde-aware"),
F("sahams", "Sahams (sensitive points per life area)", "सहम", "tajika", [Y], ALL, "Tajika Neelakanthi", "birth+date+place", "built", "17 sahams with the 30-degree rule"),
F("mudda_dasha", "Mudda dasha (dasha inside the year)", "मुद्दा दशा", "tajika", [Y, M], ALL, "Tajika Neelakanthi", "birth+date", "built"),
F("age_progression", "Planet maturity ages / age periods", "ग्रह परिपक्वता आयु", "vedic", [L], ALL, "Phaladeepika 2 (ages of planets)", "birth", "built"),
# ------------------------------------------------ transits (month/day)
F("gochara_moon", "Transits counted from natal Moon (good/bad houses)", "गोचर (चंद्र से)", "vedic", [Y, M, D], ALL, "Phaladeepika 26", "birth+date", "built"),
F("vedha", "Vedha (obstruction of transit results)", "वेध", "vedic", [M, D], ALL, "Phaladeepika 26", "birth+date", "built", "verified against two independent tables; Venus 11/12 corrected"),
F("av_transit", "Transit bindus from Ashtakavarga", "अष्टकवर्ग गोचर", "vedic", [Y, M, D], ALL, "BPHS 70", "birth+date", "built"),
F("sade_sati", "Sade sati and dhaiya (Saturn from Moon)", "साढ़े साती, ढैय्या", "vedic", [Y], ALL, "popular, from gochara rules", "birth+date", "built"),
F("transit_over_natal", "Slow planets over natal planets/lagna", "ग्रहों पर गोचर", "vedic", [Y, M], ALL, "classical gochara", "birth+date", "built"),
F("double_transit", "Jupiter+Saturn both touching a house", "दोहरा गोचर", "modern", [Y], ALL, "modern (K.N. Rao school)", "birth+date", "built"),
F("eclipses", "Eclipses on natal points", "ग्रहण", "vedic", [Y, D], ALL, "Brihat Samhita 5; BPHS 91", "birth+date", "built"),
F("ingress_stations", "Sign changes, retro stations of planets", "राशि परिवर्तन, वक्री", "vedic", [M, D], ALL, "ephemeris", "date", "built"),
# ------------------------------------------------ day / hour / moment
F("tithi", "Tithi (lunar day)", "तिथि", "panchang", [D], ALL, "Muhurta Chintamani 1", "date+place", "built"),
F("vara", "Weekday (vara)", "वार", "panchang", [D], ALL, "Muhurta Chintamani 1", "date+place", "built"),
F("day_nakshatra", "Moon's nakshatra of the day", "दिन का नक्षत्र", "panchang", [D], ALL, "Muhurta Chintamani 2", "date+place", "built"),
F("nitya_yoga", "Yoga (Sun+Moon)", "योग", "panchang", [D], ALL, "Muhurta Chintamani 1", "date+place", "built"),
F("karana", "Karana (half tithi), Bhadra/Vishti", "करण, भद्रा", "panchang", [D, H], ALL, "Muhurta Chintamani 1", "date+place", "built"),
F("tarabala", "Tarabala (day star vs birth star)", "ताराबल", "muhurta", [D], ALL, "Muhurta Chintamani; BPHS 44", "birth+date", "built"),
F("chandrabala", "Chandrabala (day Moon from birth Moon)", "चंद्रबल", "muhurta", [D], ALL, "Muhurta Chintamani", "birth+date", "built"),
F("rahu_kaal", "Rahu kaal, Yamaganda, Gulika kaal", "राहुकाल, यमगंड, गुलिक काल", "muhurta", [H], ALL, "regional panchang practice", "date+place", "built"),
F("choghadiya", "Choghadiya (8 day + 8 night slots)", "चौघड़िया", "muhurta", [H], ALL, "North/West Indian practice", "date+place", "built"),
F("hora", "Planetary hour (hora)", "होरा", "muhurta", [H], ALL, "BPHS 27 (hora lord)", "date+place", "built"),
F("abhijit", "Abhijit muhurta (midday window)", "अभिजीत मुहूर्त", "muhurta", [H], ALL, "Muhurta Chintamani", "date+place", "built"),
F("panchaka", "Panchaka (Moon in Dhanishta 2nd half to Revati)", "पंचक", "muhurta", [D], ["home_property", "travel_foreign"], "Muhurta Chintamani", "date", "built"),
F("guru_shukra_asta", "Jupiter/Venus combust (no marriage etc.)", "गुरु-शुक्र अस्त", "muhurta", [M], ["marriage"], "Muhurta Chintamani 6", "date", "built"),
F("event_muhurta", "Muhurta for marriage, griha pravesh, travel, business, vehicle, surgery date", "कार्य मुहूर्त", "muhurta", [D, H], ALL, "Muhurta Chintamani 6+", "date+place", "built"),
F("moment_lagna", "Rising sign right now", "वर्तमान लग्न", "muhurta", [MO], ALL, "Muhurta Chintamani: lagna removes other defects", "place+moment", "built"),
F("kp_ruling", "KP ruling planets of the moment", "KP शासक ग्रह", "kp", [MO], ALL, "KP readers", "place+moment", "built"),
F("prashna", "Prashna (question chart)", "प्रश्न कुंडली", "prashna", [MO], ALL, "Prashna Marga", "question_time", "built", "question chart with Tajika links (engine/prashna.py); KP horary in kp.py"),
F("kp_horary", "KP horary number 1-249", "KP प्रश्न", "kp", [MO], ALL, "KP readers", "question_time", "built"),
F("omens", "Omens, nimitta, ashtamangala", "शकुन, निमित्त", "prashna", [MO], ALL, "Prashna Marga, Brihat Samhita", "observation", "not_computable"),
F("festivals_vrat", "Festivals, ekadashi, vrat days", "त्योहार, व्रत", "panchang", [D], ["spiritual"], "panchang", "date", "built", "amanta months, adhika skipped, kala vyapti (udaya, madhyahna, pradosh, nishita)"),
# ------------------------------------------------ KP
F("kp_cusps_subs", "KP cusps, star/sub/sub-sub lords", "KP भाव, उपस्वामी", "kp", [L], ALL, "KP", "birth", "built"),
F("kp_significators", "KP 4-level significators", "KP कारकत्व", "kp", [L], ALL, "KP", "birth", "built"),
F("kp_judgement", "Cusp sub-lord promise rules per event", "KP निर्णय", "kp", [L, Y], ALL, "KP readers", "birth", "built"),
# ------------------------------------------------ Lal Kitab
F("lk_teva", "Lal Kitab teva and pakka ghar", "लाल किताब टेवा, पक्का घर", "lal_kitab", [L], ALL, "Lal Kitab", "birth", "built"),
F("lk_sleeping", "Sleeping planets and houses (soya grah/ghar)", "सोया ग्रह", "lal_kitab", [L], ALL, "Lal Kitab", "book", "built", "from free secondary sources (AstroSage): sleeping planets and houses with waking planets"),
F("lk_blind_minor", "Andha teva, nabalig teva, dharmi teva", "अंधा, नाबालिग टेवा", "lal_kitab", [L], ALL, "Lal Kitab", "book", "built", "nabalig and dharmi rules; andha only in the documented form (Sun 4, Saturn 7)"),
F("lk_rin", "Rin (karmic/ancestral debts)", "ऋण (पितृ ऋण आदि)", "lal_kitab", [L], ["parents", "all"], "Lal Kitab", "book", "built", "from secondary sources agreed by 2+ sites; check against the 1952 edition"),
F("lk_house_effects", "Planet-in-house effects and remedies", "ग्रह-भाव फल, उपाय", "lal_kitab", [L], ALL, "Lal Kitab farmans; remedies via AstroSage e-book pages (rules/lal_kitab.py)", "book", "built", "108 planet-in-house effects in our own words (AstroSage pages) plus safety-filtered remedies"),
F("lk_varshphal", "Lal Kitab varshphal (120-year table)", "लाल किताब वर्षफल", "lal_kitab", [Y, M], ALL, "Lal Kitab", "book", "partial", "rows 1-4 of the 120-year table from a free source; the rest needs the book"),
F("lk_dasha", "Lal Kitab 35-year planet cycle", "लाल किताब दशा", "lal_kitab", [L], ALL, "Lal Kitab", "book", "built", "35-year cycle as published by astromitra"),
F("lk_aspects_friendship", "Lal Kitab aspects and friendship tables", "लाल किताब दृष्टि, मैत्री", "lal_kitab", [L], ALL, "Lal Kitab", "book", "built", "LK drishti (100/50/25 percent) and friendship table (links.py)"),
# ------------------------------------------------ relationships with others
F("ashtakoota", "Marriage matching (36 gunas)", "अष्टकूट मिलान", "muhurta", [L], ["marriage"], "Muhurta Chintamani 6", "partner_birth", "built"),
F("mangal_matching", "Mangal dosha matching and cancellation", "मांगलिक मिलान", "popular", [L], ["marriage"], "popular", "partner_birth", "built"),
F("synastry", "Chart-to-chart links (spouse, partner, child)", "कुंडली तुलना", "vedic", [L, Y], ["marriage", "career", "children"], "derived", "partner_birth", "built", "sign links, house overlays, lagna-lord temperaments, ashtakoota in matching.py"),
# ------------------------------------------------ remedies (all systems)
F("remedy_ranking", "Ranked, gated remedies", "उपाय क्रम", "all", [L, Y, D], ALL, "BPHS 84 + practice", "birth", "built"),
F("remedy_timing", "When to start a remedy (day, hora, nakshatra)", "उपाय का समय", "muhurta", [D, H], ALL, "practice", "birth+date", "built"),
# ------------------------------------------------ outside astrology (consultant must ask)
F("life_sleep", "Sleep and daily routine", "नींद, दिनचर्या", "life_basics", [D], ["self_health", "mind"], "evidence-based", "observation", "outside_astrology", "ask; refer if needed"),
F("life_medical", "Medical check-ups and treatment", "चिकित्सा", "life_basics", [Y], ["self_health"], "evidence-based", "observation", "outside_astrology", "never replace with remedies"),
F("life_mental", "Stress, anxiety, low mood -> counsellor", "मानसिक स्वास्थ्य", "life_basics", [D], ["mind"], "evidence-based", "observation", "outside_astrology", "refer, don't predict"),
F("life_money", "Debt, savings, money habits", "धन प्रबंधन", "life_basics", [M], ["wealth"], "evidence-based", "observation", "outside_astrology", "refer to financial advisor"),
F("life_relationships", "Family/partner communication", "संबंध", "life_basics", [D], ["marriage", "parents", "children"], "evidence-based", "observation", "outside_astrology"),
F("life_skills_work", "Skills, effort, job search", "कौशल, प्रयास", "life_basics", [M], ["career", "education"], "evidence-based", "observation", "outside_astrology"),
]

# ------------------------------------------------ added from teacher's notes (verified, weighted)
FACTORS += [
F("badhaka", "Badhaka (obstruction) lord", "बाधकेश", "vedic", [L, Y], ALL, "Prashna Marga", "birth", "built"),
F("marana_karaka", "Marana karaka sthana", "मारक कारक स्थान", "popular", [L], ALL, "modern practice (tier B)", "birth", "built"),
F("pushkara", "Pushkara navamsa / bhaga", "पुष्कर नवांश", "vedic", [L, MO], ALL, "Jataka Parijata 1.58", "birth", "built"),
F("neecha_bhanga_full", "Debility cancellation (all main conditions)", "नीच भंग", "vedic", [L], ALL, "Phaladeepika 7", "birth", "built"),
F("named_viparita", "Harsha / Sarala / Vimala yogas", "हर्ष, सरल, विमल", "vedic", [L], ["enemies_legal_debt"], "Uttara Kalamrita", "birth", "built"),
F("amala_parvata_chamara", "Amala, Parvata, Chamara yogas", "अमला, पर्वत, चामर", "vedic", [L], ["career"], "Phaladeepika 6, BPHS 36", "birth", "built"),
F("bija_kshetra", "Bija / kshetra sphuta (child capacity, consultant only)", "बीज, क्षेत्र स्फुट", "vedic", [L], ["children"], "Phaladeepika 12", "birth", "built"),
F("karaka_bindus", "Life areas from karaka Ashtakavarga", "कारक बिंदु", "vedic", [L], ALL, "BPHS 70", "birth", "built"),
F("sav_flow", "Effort-gain-spend flow (SAV 9-12)", "प्रयास-लाभ-व्यय", "vedic", [L], ["wealth", "career"], "Ashtakavarga practice", "birth", "built"),
F("solar_months", "Best months by Sun's bindus", "शुभ मास", "vedic", [Y, M], ALL, "BPHS 70", "birth", "built"),
F("sensitive_points", "22nd drekkana, 64th navamsa (health-care timing)", "22वां द्रेष्काण, 64वां नवांश", "vedic", [L, Y], ["self_health"], "BPHS 44", "birth", "built"),
F("panchang_special_yogas", "Amrit siddhi, Ravi, Yamaghanta, Jwalamukhi, Aanandadi", "विशेष योग", "muhurta", [D, L], ALL, "Muhurta tradition", "date+place", "built"),
F("dasha_association", "Dasha companions (kona lords help, 6/8/12 lords hurt)", "दशा संगति", "vedic", [Y, M], ALL, "Phaladeepika 20.42-49", "birth", "built"),
F("bhavat_bhavam", "House lord counted from its own house", "भावात् भावम्", "vedic", [L], ALL, "Phaladeepika 15 principle", "birth", "built"),
F("study_subject", "Study field from 4th/5th lords", "अध्ययन क्षेत्र", "vedic", [L], ["education"], "modern practice", "birth", "built"),
F("gem_wearing", "Gem finger, metal, day; no enemy gems together", "रत्न धारण", "vedic", [L], ALL, "standard practice", "birth", "built"),
F("dt_event_map", "Double transit -> event mapping", "दोहरा गोचर घटना", "modern", [Y], ALL, "K.N. Rao school", "birth+date", "built"),
F("jaimini_karaka_houses", "Karaka houses, Gnatikaraka alerts, soul theme", "कारक भाव", "jaimini", [L], ALL, "Jaimini practice", "birth", "built"),
]

FACTORS += [
F("remedy_evaluator", "Weigh any remedy (trees, animals, food, gems, days) out of 100 for a chart", "उपाय मूल्यांकन", "all", [L, Y], ALL, "this system + remedy ontology", "birth+remedy", "built"),
F("tree_remedies", "Tree planting/worship remedies (samidh trees, neem, nakshatra trees)", "वृक्ष उपाय", "vedic", [L], ALL, "BPHS 84.21; popular; Brihat Samhita planned", "birth", "built", "nakshatra trees (Nakshatravana list) and planet samidha trees, with safety notes"),
F("uparatna", "Substitute gems (uparatna)", "उपरत्न", "vedic", [L], ALL, "modern ratna practice", "birth", "built"),
F("problem_solver", "Problem -> weighted diagnosis -> remedy plan with impact %", "समस्या समाधान", "all", [L, Y, D], ALL, "this system", "birth+problem", "built"),
]

def coverage():
    from collections import Counter
    st = Counter(f["status"] for f in FACTORS)
    by_scope = {}
    for f in FACTORS:
        for s in f["scope"]:
            by_scope.setdefault(s, Counter())[f["status"]] += 1
    return st, by_scope


# factors whose result reaches the client kundli report (5 Dec 2026). tools_coverage prints the gap.
IN_REPORT = {"lagna", "planet_sign_house", "nakshatra_pada", "dignity", "combustion", "retrograde", "functional_nature",
             "karakas_fixed", "shadbala", "vimshopaka", "ishta_kashta", "bhava_lords", "yogas_raja", "yogas_nabhasa",
             "yogas_moon_sun", "yogas_mahapurusha", "yogas_wealth_penury", "livelihood", "seventh_house", "varshaphal", "muntha",
             "year_lord", "tajika_yogas", "mudda_dasha", "vimshottari", "pratyantar", "yogini", "conditional_dashas", "sade_sati",
             "gochara_moon", "double_transit", "eclipses", "arudha_padas", "upapada", "chara_karakas", "karakamsa", "chara_dasha",
             "special_lagnas", "badhaka", "pushkara", "neecha_bhanga_full", "named_viparita", "sav_flow", "solar_months",
             "study_subject", "lk_pakka_ghar" if False else "lk_teva", "lk_rin", "lk_house_effects", "remedy_ranking", "remedy_timing",
             "d9", "vargas_16", "argala", "graha_drishti", "kp_judgement", "relations_graph", "tithi", "vara", "day_nakshatra", "nitya_yoga", "karana",
             "life_sleep", "life_medical", "life_mental", "life_money", "life_relationships", "life_skills_work", "avasthas",
             # used inside the scores or the timing, not printed as their own section
             "ashtakavarga", "av_transit", "vedha", "rashi_drishti", "d10", "d4_d7_d12_d24", "maraka",
             "dasha_association", "gem_wearing", "tarabala", "hora", "elements_gunas", "karaka_bindus", "dt_event_map",
             "conjunction_results", "dasha_effects_text", "amala_parvata_chamara", "panchang_special_yogas", "transit_over_natal",
             "ingress_stations", "upagrahas", "jaimini_karaka_houses", "age_progression",
             "bhava_effects", "bhava_bala", "rays", "yogas_ascetic", "children", "kalachakra", "rashi_dashas", "sahams",
             "festivals_vrat", "lk_house_effects", "lk_sleeping", "lk_blind_minor", "lk_dasha", "lk_aspects_friendship", "tree_remedies", "av_shodhana"}

# built but kept out of the client report on purpose (reason shown by tools_coverage)
NOT_IN_REPORT_ON_PURPOSE = {
    "inauspicious_birth": "consultant only: easily read as fear", "bija_kshetra": "consultant only: fertility",
    "sensitive_points": "consultant only: health timing", "d60": "needs birth time within a minute",
    "ashtakoota": "separate product: kundli matching", "mangal_matching": "separate product: kundli matching",
    "kp_cusps_subs": "consultant only", "kp_significators": "consultant only", "kp_horary": "question charts, not birth reports",
    "kp_ruling": "daily product", "moment_lagna": "daily product", "rahu_kaal": "daily product", "choghadiya": "daily product",
    "abhijit": "daily product", "panchaka": "daily product", "chandrabala": "daily product", "sookshma_prana": "daily product",
    "guru_shukra_asta": "event muhurta product", "event_muhurta": "event muhurta product", "uparatna": "no gems from a report",
    "remedies_bphs": "costly rituals are not suggested from a report", "problem_solver": "replaced by problem_reading",
    "remedy_evaluator": "internal test tool", "marana_karaka": "used only as a caution inside scores",
    "bhavat_bhavam": "no client-safe reading written yet",
    "disease": "consultant only: health", "female_horoscopy": "covered by gender-aware karakas; no separate section",
    "past_curses": "consultant only: fear-prone", "lost_horoscopy": "a consultant tool, run when the birth time is doubtful",
    "prashna": "a separate tool for question charts", "synastry": "a separate product: matching", "sudarshana": "used by the consultant; overlaps the Tajika year chart",
}

