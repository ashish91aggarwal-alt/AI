# Independent review: remedy_universe.py, remedy_systems.py, vastu16.py, links.py (12 Dec 2026)
Reviewer did not write these files. No repo edits made.

Sources used:
- Japa counts: https://vedicmarga.com/navagraha-beej-mantras/ (7k/11k/10k/9k/19k/16k/23k/18k/17k; Mars 10k vs 11k in some BPHS translations)
- Beej mantras: https://sanskritdocuments.org/doc_z_misc_navagraha/navagrahajapamantra.html
- Navadhanya (grain per planet): https://en.wikipedia.org/wiki/Navadhanya
- Samidha: https://www.hindu-blog.com/2020/01/sacred-plants-associated-with-navagrahas.html ; Agni Purana ch.164 https://www.wisdomlib.org/hinduism/book/the-agni-purana/d/doc1083393.html
- Nakshatra vriksha: https://en.wikipedia.org/wiki/Nakshatravana
- Nakshatra deities: https://www.wikipedia.org/wiki/Nakshatra ; https://vedicmarga.com/nakshatra-deities/
- Navagraha mandala placement: https://en.wikipedia.org/wiki/Navagraha_temples ; https://www.hindu-blog.com/2026/05/significance-of-position-of-navagrahas.html
- 16 zones: https://online-compass.com/blog/vastu-shastra-16-zones-online-compass-guide ; https://www.kaarwan.com/blog/architecture/16-directions-vastu-shastra-architecture?id=505
- Lal Kitab karakas: https://www.onlinejyotish.com/articles/lal-kitab-lessons/english/lal-kitab-lesson-15-karaka-items-relatives-business.php (did NOT give a full animal table; LK animal items below need a check against the 1952 text)

## Verified correct (no action)
- All 9 beej mantras (Hraam..Sraam forms).
- Japa counts as the common BPHS-derived set (Mars 10,000 vs 11,000 disputed, see below).
- All 9 samidha (Arka, Palasha, Khadira, Apamarga, Ashvattha, Udumbara, Shami, Durva, Kusha).
- Classical 8-direction roster (links.DIRECTION_PLANET) and dikpala deities.
- Corner elements NE water, SE fire, SW earth, NW air, centre space.
- 16 zones: equal 22.5 deg zones centred on N=0; zone_of()/degrees() math correct (N = 348.75-11.25).
- 16 zone meanings match MahaVastu (N money, NNE health, NE mind, ENE fun, E social, ESE churning/anxiety, SE cash, SSE power, S fame/rest, SSW disposal, SW relationships/skills, WSW education/savings, W gains, WNW depression/detox, NW support/banking, NNW attraction).
- Nakshatra trees: 27 entries match the common Nakshatravana list (variants noted below).
- Nakshatra deities: 25/27 match the jyotish list; mapping is fine.
- Colours, days, numbers, mukhi mapping 1-9/12/14 (popular, tier C correctly).

## MUST-FIX (ranked)
1. remedy_universe.PLANET_SOURCES["daan"] tier "A" (BPHS graha shanti; Phaladeepika) -> WRONG tier. BPHS graha shanti dakshina is cow/conch/red bull/gold/yellow cloth/white horse/black cow/iron/goat, not the grain/cloth lists given. The given grains are the Navadhanya/popular list -> tier B, source "Navadhanya practice; popular daan lists" (https://en.wikipedia.org/wiki/Navadhanya). Same for remedy_systems SYSTEMS "Daan" tier A -> B.
2. PLANET["Rahu"].daan "blankets, coconut, barley, mustard" / food "barley" -> Navadhanya grain for Rahu is urad (black gram); barley (jau) is Lal Kitab. Fix: "urad, blanket, coconut (Lal Kitab: barley)".  Same clash: PLANET["Saturn"] daan has urad too -> Saturn's grain is black sesame; keep urad only as popular extra.
3. PLANET["Ketu"].daan/food "mixed grains" -> Navadhanya Ketu = horse gram (kulthi); add it, keep sesame/blanket.
4. PLANET["Venus"].daan/food -> Navadhanya Venus = white beans (lobia/rajma white); rice belongs to Moon. Add white beans; rice/curd/sugar as popular.
5. PLANET["Mars"].daan "red lentils (masoor)" -> Navadhanya Mars = toor/red gram (South) ; masoor is North-Indian popular. Mark disputed, list both.
6. links.KETU_DIRECTION contested list ["North-East","South-East"] and vastu16.PLANET_ZONE["Ketu"] note "(South-West, North-East)" -> missing the main variant NORTH-WEST (Agamic navagraha mandala: Ketu NW, Rahu SW). Correct contested list: North-West (mandala), South-West (shared with Rahu). Source: https://en.wikipedia.org/wiki/Navagraha_temples
7. PLANET["Jupiter"].animal "(Lal Kitab) feeding at temples" -> not an animal; Lal Kitab tables give lion for Jupiter (verify in LK 1952 text). PLANET["Rahu"].animal "dogs, birds" -> LK tables give elephant for Rahu (dog is Ketu). PLANET["Mars"].animal "monkeys" -> LK tables give cheetah/deer (Mars nek/bad); monkey-feeding is a Hanuman/Sun-type folk upay. PLANET["Sun"] "cow (LK: monkeys also)" -> LK Sun = monkey; cow (white) is Venus. PLANET["Moon"] "cow, horse" -> LK Moon = horse. Tier B for this block is too high until checked; set "C (verify)".
8. PLANET["Ketu"].stotra "Matsya stotra" -> no standard tradition links Ketu to Matsya; standard is Ganesha + Ketu stotra / Navagraha Stotra (Vyasa) "Palasha pushpa sankasham". Replace.
9. Owner rule "no costly": rudraksha 1 mukhi (Sun) and 14 mukhi (Saturn) are very costly and the most faked -> mark OUT or "cheap 12/7 mukhi only". remedy_universe.PLANET Sun "1 or 12", Saturn "7 or 14".
10. Safety: PLANET[*].vrat has no health guard at the planet level; planet_set() returns vrat with no caveat (the guard is only in OTHER["Fasting"]). Add the guard to planet_set output: no fasting if pregnant, diabetic, on medicine, elderly, under 18, or unwell; partial (one-meal/fruit) fast only.
11. Safety: NAKSHATRA trees Kuchla (Ashwini, Strychnos nux-vomica - toxic seeds) and Aak/Arka (Shravana, samidha Sun - toxic latex) appear in OTHER["Plants"] "plant or care for". Add warning: not near children/pets; Kuchla better as "visit/water" not plant at home.
12. Fear rule: DOSHA keys "Shrapit" (cursed) and "Grahan" and "Kaal Sarp" are fear labels. Also Kaal Sarp and Shrapit are not in BPHS (Shrapit is wholly modern). Tier for Shrapit -> C/modern and output wording should avoid "curse".
13. remedy_universe.PLANET["Venus"/"Jupiter"].metal: BPHS ch.3 metals are disputed (Sun copper, Moon gem/bell-metal, Mars gold, Mercury bronze/alloy, Jupiter silver?/gold, Venus pearl/silver, Saturn iron, Rahu lead, Ketu earthen pot). Current values are the popular list -> label tier C, not implied BPHS.
14. vastu16.vastu_plan tier: marks step "B" if the direction matches the classical planet, but the step text (objects, colours, sunrise picture) is modern 16-zone advice -> always "C" for the step; only "direction" field is B.
15. remedy_systems SYSTEMS "Vastu, 8 directions" source says "Classical graha-dik roster" and links.DIRECTION_TIER cites "Saravali/Brihat Jataka style" -> the roster is in BPHS ch.3 (dik of grahas, Sun E... Mercury N) and Brihat Jataka 2.5; cite BPHS ch.3 directly. Minor.
16. ZONE_REMEDY["WNW"] keep "toilet" and ["ESE"] avoid "bedroom": fine for MahaVastu but "toilet" placement is a building change -> engine must word as "if your toilet is already here, fine", not advice to move. Same for SE kitchen, S bedroom, SW master bed (rule: no building changes).
17. DOSHA["Manglik"] remedy "Match with another Manglik chart" -> fine, but add the classical cancellation (parihara) list source (Muhurta Martanda/ BPHS has no Kuja dosha chapter; dosha is from later texts) -> tier B ok, source wording wrong ("BPHS/Muhurta texts").

## DISPUTED (keep both, label)
- Mars japa 10,000 vs 11,000 (BPHS translations). Another school uses dasha-years x 1000 x 4 (Kali yuga) e.g. Sun 28,000; Venus 20,000 vs 16,000; Mercury 17,000 vs 9,000; Ketu 7,000 vs 17,000.
- Mukhi mapping: 4 mukhi Mercury vs Jupiter(Brahma); 5 mukhi Jupiter vs Rudra/general; 9 mukhi Ketu vs Durga.
- Nakshatra deities: Purva/Uttara Phalguni - Taittiriya Brahmana gives Aryaman (PPh) and Bhaga (UPh); later jyotish lists swap them (Bhaga PPh, Aryaman UPh). Chitra: Tvashtar (TB) = Vishvakarma (later) ok. Rohini: Prajapati (TB) vs Brahma. Ashlesha: Sarpas.
- Nakshatra trees: Ardra Agar (Krishna Agaru) vs Shisham; Hasta Chameli vs Reetha; Uttara Phalguni Pakar vs Rudraksha; Purva Ashadha Ashoka vs Jalvetas (Salix); Jyeshtha Semal vs Chir.
- Deities: Venus Lakshmi (popular) vs Indrani/Indra (BPHS adhidevata); Sun Shiva/Agni; Ketu Ganesha vs Chitragupta.
- Ketu day Tuesday vs Thursday/Saturday; Rahu/Ketu metals.
- Lal Kitab animals (see must-fix 7) - verify table in LK 1952 before shipping.

## MISSING (important)
- Navagraha Stotra (Vyasa, "Japakusuma sankasham") - the single most-used free navagraha stotra; absent from STOTRAS.
- Surya arghya / Surya namaskar at sunrise for Sun (free, very common, classical root in Sandhya).
- Nakshatra-deity mantra worship and the birth nakshatra Vedic mantra (only deity names listed, no use).
- Gandmool / Gandanta nakshatra shanti (very common dosha query: Ashwini, Ashlesha, Magha, Jyeshtha, Mula, Revati) - free version: deity prayer on the nakshatra day.
- Doshas missing: Angarak (Mars+Rahu), Vish yoga (Saturn+Moon), Nadi dosha and Bhakoot (matching), Chandal already, Pitru ok.
- Herbal snan (aushadhi snana per planet, Graha shanti texts) - cheap, traditional.
- Shiva abhishek / Rudrabhishek (free home version), Hanuman Chalisa already.
- Mantra for Navagraha as group (Om Brahma Murari...) Navagraha shloka.
- Pranayama / meditation and simple conduct remedies by planet (Moon: sleep routine, Mercury: speech) - partly in Seva.
- Rudraksha/yantra "energising" price-trap warning text.
- Safety rules missing: Lal Kitab jal-pravah (flowing items in rivers - pollution/legal), feeding dogs/crows with harmful food (bread with oil ok, not chocolate etc.), no burning/burying items.
- remedy_universe has no per-planet "health first" line; no line telling the user remedies are optional tradition, not cure (fear/medical safety).
