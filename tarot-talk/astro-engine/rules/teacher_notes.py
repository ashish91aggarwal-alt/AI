"""
Rules adopted from the course notes of Heer Chhabriaa (37 files, 32
unique), after checking each against higher sources.

SOURCE WEIGHT (truthfulness), applied as a multiplier on the rule's effect:
  A  1.0  classical text confirms (BPHS, Phaladeepika, Prashna Marga, Jataka
          Parijata ...)
  B  0.7  established practice: several independent modern authorities agree
  C  0.4  teacher-only or single secondary source; plausible and harmless
Only rules that passed this check are listed. Where the notes and a
classical text disagreed, the classical version was used.
"""

WEIGHT = {"A": 1.0, "B": 0.7, "C": 0.4}

ADOPTED = [
 ("bhavat_bhavam_lord", "B", "House lord placed 6/8/12 from its own house harms it; 12th from itself = loss of that house", "Phaladeepika 15 principle; notes (marriage, child)"),
 ("badhaka", "A", "Badhaka lord: 11th for movable, 9th for fixed, 7th for dual lagna", "Prashna Marga; notes (gem rules)"),
 ("marana_karaka_sthana", "B", "Sun 12, Moon 8, Mars 7, Mercury 7, Jupiter 3, Venus 6, Saturn 1, Rahu 9, Ketu 4 weaken the planet", "widely used modern practice; notes PDF 5"),
 ("neecha_bhanga_multi", "A", "Debility cancelled by: dispositor/exaltation-lord/planet exalted there in kendra from lagna or Moon; dispositor aspecting; exchange; conjunct dispositor", "Phaladeepika 7 / BPHS; notes PDF 8"),
 ("pushkara", "B", "Pushkara navamsa (fire 7th & 9th, earth 3rd & 5th, air 6th & 8th, water 1st & 3rd) and Pushkara bhaga strengthen", "Jataka Parijata 1.58 (bhaga); several sources (navamsa)"),
 ("dasha_association", "A", "Planets joined with kona lords give good results in each other's periods; joined with 6/8/12 lords give trouble", "Phaladeepika 20.42-49; notes (dasha)"),
 ("viparita_named", "A", "Harsha (6th lord), Sarala (8th lord), Vimala (12th lord) in 6/8/12", "classical (Uttara Kalamrita); notes PDF 8 (names corrected to classical)"),
 ("amala_parvata_chamara", "A", "Amala: benefic in 10th from lagna/Moon; Parvata: benefics in kendras, 6/8 empty or benefic; Chamara: exalted lagna lord in kendra aspected by Jupiter", "Phaladeepika 6 / BPHS 36; notes PDF 8"),
 ("popular_conjunctions", "B", "Budhaditya (Sun+Mercury not deep-combust), Guru-chandal (Jupiter+Rahu), Angaraka (Mars+Rahu)", "popular practice; notes PDF 8"),
 ("bija_kshetra_sphuta", "A", "Bija sphuta = Sun+Venus+Jupiter (good in odd sign & odd navamsa); Kshetra = Moon+Mars+Jupiter (good in even sign & even navamsa)", "Phaladeepika 12; notes (child: male Sun/Jup/Ven, female Moon/Mars/Jup)"),
 ("child_order", "B", "1st child 5th house, 2nd 7th, 3rd 9th (bhavat bhavam)", "bhavat bhavam principle; notes (child)"),
 ("karaka_bhava_bindus", "B", "Bindus in the karaka's own Ashtakavarga, counted from the karaka: Sun 9th father, Moon 4th mother, Mars 3rd siblings, Mercury 2nd speech, Jupiter 5th children, Venus 7th spouse", "BPHS 70 approach; notes (Ashtakavarga)"),
 ("sav_flow", "B", "SAV: 10th > 9th, 11th > 10th, 12th < 11th shows effort paying off and income above spending", "Ashtakavarga practice; notes (Ashtakavarga)"),
 ("sav_transit_months", "A", "Sun/planet transiting signs with high own bindus = good months to start important work", "BPHS 70; notes (Ashtakavarga)"),
 ("moon_av_matching", "A", "Partner's Moon sign should carry good bindus (>=4) in one's Moon Ashtakavarga, and vice versa", "BPHS 70; notes (Ashtakavarga, match making)"),
 ("sensitive_22d_64n", "A", "22nd drekkana lord and 64th navamsa are sensitive points (shown only as health-care timing)", "BPHS 44; notes (panchang)"),
 ("panchang_yogas", "B", "Amrit siddhi, Ravi yoga, Yamaghanta, Jwalamukhi, Aanandadi 28 yogas", "Muhurta tradition (several sources); notes (panchang)"),
 ("manglik_from_venus", "B", "Manglik checked from lagna, Moon and Venus", "South Indian practice; notes (marriage)"),
 ("synastry_venus_mars", "B", "Venus of one in the sign of the other's Mars = attraction", "common synastry practice; notes (match making)"),
 ("synastry_venus_rahu", "C", "Venus of one in the sign of the other's Rahu = friction", "notes (match making)"),
 ("synastry_7l_lagna", "C", "7th lord sign of one = lagna of the other", "notes (match making)"),
 ("love_marriage", "B", "5th and 7th lords linked (conjunction, exchange, mutual aspect)", "modern practice; notes (marriage)"),
 ("double_transit_events", "B", "Jupiter+Saturn both on a house switches on its event: 7 marriage, 5 children, 4 property, 10 career, 11 gains, 12 foreign/investment", "K.N. Rao school; notes (finance, marriage)"),
 ("gem_rules", "B", "Gem only for well-placed yogakaraka/benefic; never maraka, badhaka, 6/8/12 lord; no gems of enemy planets together; finger, metal and day per planet", "standard practice; notes PDF 9"),
 ("lk_rin", "C", "Lal Kitab rin from planet-house patterns; family contribution remedy", "Lal Kitab via notes + astrosage/other secondary sources; not yet checked against 1952 edition"),
 ("careers_nodes_subjects", "B", "Rahu: technology, aviation, foreign, research; Ketu: research, healing, occult, spiritual; study subject from strongest of 4th/5th lord", "modern practice; notes (career)"),
 ("jaimini_karaka_houses", "B", "AK 1st, AmK 2/10/11, BK 3/9, MK 4, PK 5, GK 6/8/12, DK 7; GK joined with another karaka hurts that karaka's matters", "Jaimini practice; notes (Jaimini)"),
]
