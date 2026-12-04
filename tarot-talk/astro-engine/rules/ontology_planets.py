"""
PLANET ONTOLOGY - every attribute axis of the nine grahas, with sources.
Run: python3 rules/ontology_planets.py  -> writes rules/planets.json

Axes (same keys for every planet):
  identity        names, symbol
  classification  natural nature, guna, element, gender, varna, dosha, cabinet, age
  correspondences deity, direction, colour, metal, gem, grain, taste, season, abode, day, cloth
  body            dhatu (tissue), body parts, sense, diseases (traditional)
  dignity         exaltation/debilitation (degree), moolatrikona, own signs, friendships
  motion          mean daily motion, time per sign, retrogression, combustion orb, stations
  multiplication  how it amplifies/interacts: aspects, dig bala, time strength,
                  maturity age, dasha years, nakshatras, naisargika bala, war,
                  karaka-bhava-nashaya, how conjunction partners change it
  karakatva       what it signifies, grouped by life domain (same keys as domains.json)
  karma           what it rewards and what provokes its harsh side (behaviour axis)
  remedies        by kind; points to rules/remedies.py for verified BPHS 84 data
  sources         source tag per axis

Source tiers used in `src`:
  A  classical text, verse family named (BPHS = Brihat Parashara Hora Shastra,
     PD = Phaladeepika, BJ = Brihat Jataka, SV = Saravali)
  B  established practice, several independent authorities agree
  C  popular / Lal Kitab-style / single tradition; never used for hard gates
Where schools differ, the alternative is recorded under "variants".
"""
import json
import os

DOM = ["self", "health", "mind", "money", "debt", "career", "business", "status",
       "love", "marriage", "children", "education", "family", "siblings", "mother",
       "father", "property", "vehicles", "travel_foreign", "legal_enemies", "friends_gains",
       "spirituality", "speech", "sudden_events", "expenses_losses"]

P = {}

P["Sun"] = dict(
    identity=dict(hi="सूर्य", sanskrit=["Surya", "Ravi", "Aditya", "Bhanu"], symbol="☉"),
    classification=dict(natural="malefic (mild, krura)", guna="sattva", element="fire (agni)",
                        gender="male", varna="kshatriya", dosha="pitta", cabinet="king",
                        age_years=50, governs="soul (atma)"),
    correspondences=dict(deity_bphs="Agni", deity_worship="Surya (Aditya Hridayam)", direction="East",
                         colour="copper-red", metal="copper (also gold)", gem="ruby",
                         grain="wheat", taste="pungent (katu)", season="grishma (summer)",
                         abode="temple", day="Sunday", cloth="coarse red/saffron"),
    body=dict(dhatu="bones (asthi)", parts=["heart", "bones", "right eye (male)", "head", "spine"],
              sense="sight", diseases=["fevers", "bile disorders", "heart trouble", "eye trouble",
                                       "bone weakness", "headache", "burns", "low vitality"]),
    dignity=dict(exalt=("Aries", 10), debil=("Libra", 10), moolatrikona=("Leo", 0, 20), own=["Leo"],
                 friends=["Moon", "Mars", "Jupiter"], neutral=["Mercury"], enemies=["Venus", "Saturn"]),
    motion=dict(mean_deg_per_day=0.9856, per_sign="about 30 days", retrograde="never",
                combust_orb=None, note="defines combustion for others"),
    multiplication=dict(aspects=[7], dig_bala_house=10, strong_when=["day birth", "uttarayana", "in 10th"],
                        maturity_age=22, vimshottari_years=6, nakshatras=["Krittika", "Uttara Phalguni", "Uttara Ashadha"],
                        naisargika_virupa=60.0, required_shadbala_rupa=6.5,
                        karaka_bhava_nashaya="Sun in 9th can harm father matters (karaka in own karaka-house)",
                        conjunction_effect="burns (combusts) planets near it: they lose independent voice but join its authority",
                        result_style="quick, visible, through authority and status"),
    karakatva=dict(self=["vitality", "confidence", "soul", "willpower"], health=["heart", "eyes", "bones", "immunity"],
                   father=["father", "paternal line"], career=["government", "administration", "leadership", "politics", "medicine"],
                   status=["fame", "authority", "honour from rulers"], money=["income through state or seniors"],
                   spirituality=["dharma through duty", "Surya worship"]),
    karma=dict(rewards=["honesty and integrity", "taking responsibility", "respecting father and seniors", "punctuality", "fair leadership"],
               provokes=["ego and arrogance", "cheating the state or employer", "disrespecting father", "avoiding duty"]),
    bhava_karaka=[1, 9, 10], sthira_karaka="father",
    src=dict(classification="A: BPHS 3; PD 2", dignity="A: BPHS 3", motion="astronomical",
             multiplication="A: BPHS 3, 27 (dig bala), PD 2 (maturity ages)", body="A: BPHS 3; PD 2; B for disease list",
             karakatva="A: BPHS 32-33; PD 2", karma="C: popular / Lal Kitab-style teaching"))

P["Moon"] = dict(
    identity=dict(hi="चंद्र", sanskrit=["Chandra", "Soma", "Indu"], symbol="☽"),
    classification=dict(natural="benefic when waxing, malefic when waning (krishna paksha)", guna="sattva",
                        element="water (jala)", gender="female", varna="vaishya", dosha="kapha and vata",
                        cabinet="queen", age_years=70, governs="mind (manas)"),
    correspondences=dict(deity_bphs="Varuna (water)", deity_worship="Shiva, Parvati", direction="North-west",
                         colour="white", metal="silver", gem="pearl", grain="rice", taste="salty",
                         season="varsha (rains)", abode="watery places", day="Monday", cloth="new white"),
    body=dict(dhatu="blood (rakta)", parts=["mind", "chest and lungs fluids", "left eye (male)", "breasts", "stomach fluids"],
              sense="taste", diseases=["colds and cough", "water retention", "anaemia", "sleep and mood problems",
                                       "anxiety", "menstrual irregularity", "lung congestion"]),
    dignity=dict(exalt=("Taurus", 3), debil=("Scorpio", 3), moolatrikona=("Taurus", 4, 30), own=["Cancer"],
                 friends=["Sun", "Mercury"], neutral=["Mars", "Jupiter", "Venus", "Saturn"], enemies=[]),
    motion=dict(mean_deg_per_day=13.18, per_sign="about 2.25 days", retrograde="never", combust_orb=12,
                note="paksha (phase) changes its nature every fortnight"),
    multiplication=dict(aspects=[7], dig_bala_house=4, strong_when=["night birth", "waxing", "near full"],
                        maturity_age=24, vimshottari_years=10, nakshatras=["Rohini", "Hasta", "Shravana"],
                        naisargika_virupa=51.43, required_shadbala_rupa=6.0,
                        karaka_bhava_nashaya="Moon in 4th is generally fine; most texts do not apply the rule strongly",
                        conjunction_effect="absorbs the nature of planets with it (mind takes their colour)",
                        result_style="fluctuating, emotional, through public and mother"),
    karakatva=dict(mind=["mind", "emotions", "peace", "sleep", "memory"], mother=["mother", "nurturing"],
                   health=["body fluids", "chest", "stomach"], property=["home comfort"],
                   status=["public popularity"], career=["public-facing work", "hospitality", "dairy, water, liquids"],
                   travel_foreign=["short journeys over water"]),
    karma=dict(rewards=["caring for mother", "emotional honesty", "giving water and food", "calm routines"],
               provokes=["neglecting mother", "emotional manipulation", "insulting elderly women"]),
    bhava_karaka=[4], sthira_karaka="mother",
    src=dict(classification="A: BPHS 3; PD 2", dignity="A: BPHS 3", motion="astronomical",
             multiplication="A: BPHS 3, 27; PD 2", body="A: BPHS 3; B for disease list",
             karakatva="A: BPHS 32-33; PD 2", karma="C: popular teaching"))

P["Mars"] = dict(
    identity=dict(hi="मंगल", sanskrit=["Mangala", "Kuja", "Bhauma", "Angaraka"], symbol="♂"),
    classification=dict(natural="malefic", guna="tamas", element="fire (agni)", gender="male",
                        varna="kshatriya", dosha="pitta", cabinet="commander", age_years=16,
                        governs="strength and courage"),
    correspondences=dict(deity_bphs="Skanda (Kartikeya)", deity_worship="Hanuman, Kartikeya", direction="South",
                         colour="blood-red", metal="copper", gem="red coral", grain="red lentil (masoor)",
                         taste="bitter (tikta)", season="grishma (summer)", abode="place of fire", day="Tuesday",
                         cloth="red"),
    body=dict(dhatu="marrow (majja)", parts=["blood", "muscle energy", "head injuries", "genitals (with Venus)"],
              sense="sight (with Sun)", diseases=["cuts and wounds", "burns", "fevers", "inflammation",
                                                  "high blood pressure", "accidents", "surgery"]),
    dignity=dict(exalt=("Capricorn", 28), debil=("Cancer", 28), moolatrikona=("Aries", 0, 12),
                 own=["Aries", "Scorpio"], friends=["Sun", "Moon", "Jupiter"], neutral=["Venus", "Saturn"],
                 enemies=["Mercury"]),
    motion=dict(mean_deg_per_day=0.524, per_sign="about 45 days (months when retrograde)",
                retrograde="about 2 to 2.5 months, every 26 months", combust_orb=17),
    multiplication=dict(aspects=[4, 7, 8], dig_bala_house=10, strong_when=["night birth", "in 10th", "in own or exalted sign"],
                        maturity_age=28, vimshottari_years=7, nakshatras=["Mrigashira", "Chitra", "Dhanishta"],
                        naisargika_virupa=17.14, required_shadbala_rupa=5.0, planetary_war=True,
                        karaka_bhava_nashaya="Mars in 3rd can harm sibling matters",
                        conjunction_effect="adds heat, speed and conflict to what it touches",
                        result_style="fast, forceful, sudden starts"),
    karakatva=dict(siblings=["younger siblings"], property=["land", "real estate"], legal_enemies=["courage against enemies", "police, army, litigation"],
                   career=["engineering", "army, police", "surgery", "sports", "real estate"], health=["blood", "injuries"],
                   debt=["debt repayment drive (Rin Mochan)"], self=["courage", "energy", "drive"]),
    karma=dict(rewards=["disciplined courage", "protecting the weak", "exercise", "helping brothers"],
               provokes=["anger and violence", "fighting with siblings", "reckless risk"]),
    bhava_karaka=[3, 6], sthira_karaka="younger siblings, land",
    src=dict(classification="A: BPHS 3; PD 2", dignity="A: BPHS 3", motion="astronomical",
             multiplication="A: BPHS 3, 26-27; PD 2", body="A/B", karakatva="A: BPHS 32-33", karma="C"))

P["Mercury"] = dict(
    identity=dict(hi="बुध", sanskrit=["Budha", "Saumya"], symbol="☿"),
    classification=dict(natural="benefic; malefic when joined with malefics", guna="rajas", element="earth (prithvi)",
                        gender="neuter", varna="vaishya (mixed in some texts)", dosha="all three (tridosha)",
                        cabinet="prince", age_years=20, governs="speech and intellect"),
    correspondences=dict(deity_bphs="Vishnu", deity_worship="Vishnu, Ganesha", direction="North", colour="green",
                         metal="bell-metal / brass", gem="emerald", grain="green gram (moong)", taste="mixed",
                         season="sharad (autumn)", abode="playground / market", day="Wednesday", cloth="black-green"),
    body=dict(dhatu="skin (tvak)", parts=["nervous system", "skin", "speech organs", "lungs (breath)", "arms"],
              sense="smell", diseases=["nervous complaints", "skin trouble", "speech problems", "anxiety", "allergies"]),
    dignity=dict(exalt=("Virgo", 15), debil=("Pisces", 15), moolatrikona=("Virgo", 16, 20), own=["Gemini", "Virgo"],
                 friends=["Sun", "Venus"], neutral=["Mars", "Jupiter", "Saturn"], enemies=["Moon"]),
    motion=dict(mean_deg_per_day=1.38, per_sign="about 2 to 8 weeks", retrograde="about 3 weeks, 3-4 times a year",
                combust_orb=14, combust_orb_retro=12),
    multiplication=dict(aspects=[7], dig_bala_house=1, strong_when=["always (day or night)", "in 1st", "in own or exalted sign"],
                        maturity_age=32, vimshottari_years=17, nakshatras=["Ashlesha", "Jyeshtha", "Revati"],
                        naisargika_virupa=25.70, required_shadbala_rupa=7.0, planetary_war=True,
                        karaka_bhava_nashaya="not strongly applied",
                        conjunction_effect="takes the nature of its companions: good with benefics, harmful with malefics",
                        result_style="adaptive, through communication, trade and documents"),
    karakatva=dict(speech=["speech", "writing", "communication"], education=["learning", "mathematics", "analysis"],
                   business=["trade", "accounts", "commerce", "negotiation"], career=["writing", "teaching", "IT", "accounting", "media"],
                   health=["nerves", "skin"], family=["maternal uncle", "sisters, aunts, daughters (popular)"],
                   money=["accounts and bookkeeping"]),
    karma=dict(rewards=["honest trade and speech", "keeping accounts", "learning", "respect for sisters, aunts, daughters"],
               provokes=["lying", "cheating in trade", "gossip", "misusing intellect"]),
    bhava_karaka=[4, 10], sthira_karaka="maternal relatives",
    src=dict(classification="A: BPHS 3; PD 2", dignity="A: BPHS 3", motion="astronomical",
             multiplication="A: BPHS 3, 27; PD 2", body="A/B", karakatva="A: BPHS 32-33; PD 2", karma="C"))

P["Jupiter"] = dict(
    identity=dict(hi="गुरु / बृहस्पति", sanskrit=["Guru", "Brihaspati", "Jeeva"], symbol="♃"),
    classification=dict(natural="great benefic", guna="sattva", element="ether (akasha)", gender="male",
                        varna="brahmin", dosha="kapha", cabinet="minister / guru", age_years=30,
                        governs="wisdom and happiness"),
    correspondences=dict(deity_bphs="Indra", deity_worship="Vishnu, Brihaspati, Dakshinamurthy", direction="North-east",
                         colour="yellow", metal="gold", gem="yellow sapphire", grain="chickpea (chana dal)",
                         taste="sweet", season="hemanta (pre-winter)", abode="treasury", day="Thursday", cloth="yellow"),
    body=dict(dhatu="fat (vasa/meda)", parts=["liver", "fat", "thighs", "ears", "arteries"], sense="hearing",
              diseases=["liver trouble", "obesity", "diabetes (with Venus)", "ear trouble", "growths"]),
    dignity=dict(exalt=("Cancer", 5), debil=("Capricorn", 5), moolatrikona=("Sagittarius", 0, 10),
                 own=["Sagittarius", "Pisces"], friends=["Sun", "Moon", "Mars"], neutral=["Saturn"],
                 enemies=["Mercury", "Venus"]),
    motion=dict(mean_deg_per_day=0.083, per_sign="about 1 year", retrograde="about 4 months every year", combust_orb=11),
    multiplication=dict(aspects=[5, 7, 9], dig_bala_house=1, strong_when=["day birth", "in 1st", "in own or exalted sign"],
                        maturity_age=16, vimshottari_years=16, nakshatras=["Punarvasu", "Vishakha", "Purva Bhadrapada"],
                        naisargika_virupa=34.29, required_shadbala_rupa=6.5, planetary_war=True,
                        karaka_bhava_nashaya="Jupiter in 5th can delay or reduce children (karaka in its own house)",
                        conjunction_effect="protects and expands what it touches; its aspect is the main shield in a chart",
                        result_style="expanding, gradual, through teachers, advice and ethics"),
    karakatva=dict(children=["children (putra karaka)"], money=["wealth", "treasury", "banking"], education=["higher learning", "scriptures"],
                   spirituality=["guru", "dharma", "faith"], marriage=["husband (in a woman's chart)"],
                   career=["teaching", "law", "finance", "counselling", "priesthood"], friends_gains=["gains (11th karaka)"],
                   status=["respect as a wise person"]),
    karma=dict(rewards=["learning and teaching", "respecting gurus and elders", "ethics", "charity", "keeping promises"],
               provokes=["disrespecting teachers", "hypocrisy", "misusing trust", "false advice"]),
    bhava_karaka=[2, 5, 9, 10, 11], sthira_karaka="children, guru",
    src=dict(classification="A: BPHS 3; PD 2", dignity="A: BPHS 3", motion="astronomical",
             multiplication="A: BPHS 3, 26-27; PD 2", body="A/B", karakatva="A: BPHS 32-33; PD 2", karma="C"))

P["Venus"] = dict(
    identity=dict(hi="शुक्र", sanskrit=["Shukra", "Bhrigu", "Kavi"], symbol="♀"),
    classification=dict(natural="benefic", guna="rajas", element="water (jala)", gender="female",
                        varna="brahmin", dosha="kapha and vata", cabinet="minister (guru of asuras)", age_years=16,
                        governs="desire, love and comforts"),
    correspondences=dict(deity_bphs="Shachi / Indrani", deity_worship="Lakshmi", direction="South-east",
                         colour="white / variegated", metal="silver", gem="diamond", grain="rice, white beans (popular)",
                         taste="sour", season="vasanta (spring)", abode="bedroom", day="Friday", cloth="fine white silk"),
    body=dict(dhatu="reproductive tissue (shukra)", parts=["reproductive system", "kidneys", "face and complexion", "throat"],
              sense="taste (with Moon)", diseases=["reproductive and urinary trouble", "kidney trouble",
                                                   "diabetes (with Jupiter)", "hormonal imbalance", "skin lustre loss"]),
    dignity=dict(exalt=("Pisces", 27), debil=("Virgo", 27), moolatrikona=("Libra", 0, 15), own=["Taurus", "Libra"],
                 friends=["Mercury", "Saturn"], neutral=["Mars", "Jupiter"], enemies=["Sun", "Moon"]),
    motion=dict(mean_deg_per_day=1.2, per_sign="about 4 weeks", retrograde="about 6 weeks, every 19 months",
                combust_orb=10, combust_orb_retro=8),
    multiplication=dict(aspects=[7], dig_bala_house=4, strong_when=["day birth", "in 4th", "in own or exalted sign"],
                        maturity_age=25, vimshottari_years=20, nakshatras=["Bharani", "Purva Phalguni", "Purva Ashadha"],
                        naisargika_virupa=42.86, required_shadbala_rupa=5.5, planetary_war=True,
                        karaka_bhava_nashaya="Venus in 7th can strain marriage matters",
                        conjunction_effect="adds charm, comfort and appetite; with malefics, indulgence",
                        result_style="pleasant, through relationships, beauty and comfort"),
    karakatva=dict(love=["romance", "attraction"], marriage=["wife (in a man's chart)", "marital happiness"],
                   vehicles=["vehicles", "luxuries"], money=["comforts that wealth buys", "jewellery"],
                   career=["arts", "fashion", "textiles", "beauty", "hospitality", "design"],
                   health=["reproductive health", "kidneys"], expenses_losses=["bed pleasures and spending (12th)"]),
    karma=dict(rewards=["respecting spouse and women", "cleanliness", "art and beauty", "balanced pleasure"],
               provokes=["infidelity", "exploiting women", "over-indulgence", "uncleanliness"]),
    bhava_karaka=[7], sthira_karaka="spouse",
    src=dict(classification="A: BPHS 3; PD 2", dignity="A: BPHS 3", motion="astronomical",
             multiplication="A: BPHS 3, 27; PD 2", body="A/B", karakatva="A: BPHS 32-33; PD 2", karma="C"))

P["Saturn"] = dict(
    identity=dict(hi="शनि", sanskrit=["Shani", "Manda", "Sauri"], symbol="♄"),
    classification=dict(natural="great malefic", guna="tamas", element="air (vayu)", gender="neuter",
                        varna="shudra", dosha="vata", cabinet="servant", age_years=100, governs="sorrow and endurance"),
    correspondences=dict(deity_bphs="Brahma (Yama in some texts)", deity_worship="Shani, Hanuman, Shiva", direction="West",
                         colour="black / dark blue", metal="iron", gem="blue sapphire", grain="sesame, black urad",
                         taste="astringent", season="shishira (winter)", abode="refuse places", day="Saturday",
                         cloth="old, black"),
    body=dict(dhatu="sinews (snayu)", parts=["joints", "legs and knees", "teeth", "nerves (vata)", "bones (with Sun)"],
              sense="touch", diseases=["chronic illness", "arthritis and joint pain", "nerve weakness", "paralysis",
                                       "dental trouble", "fatigue and depression"]),
    dignity=dict(exalt=("Libra", 20), debil=("Aries", 20), moolatrikona=("Aquarius", 0, 20), own=["Capricorn", "Aquarius"],
                 friends=["Mercury", "Venus"], neutral=["Jupiter"], enemies=["Sun", "Moon", "Mars"]),
    motion=dict(mean_deg_per_day=0.033, per_sign="about 2.5 years", retrograde="about 4.5 months every year", combust_orb=15),
    multiplication=dict(aspects=[3, 7, 10], dig_bala_house=7, strong_when=["night birth", "in 7th", "in own or exalted sign"],
                        maturity_age=36, vimshottari_years=19, nakshatras=["Pushya", "Anuradha", "Uttara Bhadrapada"],
                        naisargika_virupa=8.57, required_shadbala_rupa=5.0, planetary_war=True,
                        karaka_bhava_nashaya="Saturn in 8th is an exception: it tends to give long life",
                        conjunction_effect="delays, restricts and makes durable what it touches",
                        result_style="slow, late, lasting; rewards persistence"),
    karakatva=dict(career=["service", "labour", "manufacturing", "mining", "oil", "agriculture", "law and justice systems"],
                   health=["chronic conditions", "longevity (only as health care)"], debt=["long-term obligations"],
                   property=["old property", "land (with Mars)"], spirituality=["renunciation through hardship"],
                   self=["discipline", "patience", "endurance"], legal_enemies=["servants, workers"]),
    karma=dict(rewards=["hard work", "honesty", "serving workers, the poor and elderly", "patience", "punctuality"],
               provokes=["exploiting workers", "laziness", "cheating", "alcohol", "cruelty to the weak"]),
    bhava_karaka=[6, 8, 12], sthira_karaka="longevity, servants",
    src=dict(classification="A: BPHS 3; PD 2", dignity="A: BPHS 3", motion="astronomical",
             multiplication="A: BPHS 3, 26-27; PD 2", body="A/B", karakatva="A: BPHS 32-33; PD 2", karma="C"))

P["Rahu"] = dict(
    identity=dict(hi="राहु", sanskrit=["Rahu", "Svarbhanu"], symbol="☊"),
    classification=dict(natural="malefic", guna="tamas", element="air (vayu)", gender="female (some texts)",
                        varna="outcaste (mleccha)", dosha="vata", cabinet="army", age_years=100,
                        governs="obsession, illusion and the foreign"),
    correspondences=dict(deity_bphs="Sarpa (serpent) in some texts", deity_worship="Durga, Bhairava", direction="South-west",
                         colour="smoky / dark blue", metal="lead", gem="hessonite (gomed)", grain="black urad, mustard",
                         taste="sour-pungent (popular)", season="-", abode="anthills, snake holes", day="Saturday",
                         cloth="multi-coloured / blue-black"),
    body=dict(dhatu="-", parts=["no fixed body; acts through its sign lord"], sense="-",
              diseases=["poisoning", "undiagnosed or confusing illness", "phobias", "addictions", "infections", "skin eruptions"]),
    dignity=dict(exalt=("Taurus", None), debil=("Scorpio", None), moolatrikona=None, own=["Aquarius (co-lord, some schools)"],
                 friends=["Venus", "Saturn", "Mercury"], neutral=["Jupiter"], enemies=["Sun", "Moon", "Mars"],
                 variants="exaltation Gemini / debilitation Sagittarius in some schools; friendships are popular, not BPHS"),
    motion=dict(mean_deg_per_day=-0.053, per_sign="about 18 months", retrograde="always (mean node)", combust_orb=None,
                note="true node wobbles; engine uses mean node unless asked"),
    multiplication=dict(aspects=[5, 7, 9], aspects_note="school-dependent; THIS ENGINE uses the 7th only (conservative Parashari); 5/9 kept as a listed variant",
                        dig_bala_house=10, strong_when=["in 3rd, 6th, 10th, 11th", "with its dispositor strong"],
                        maturity_age=42, vimshottari_years=18, nakshatras=["Ardra", "Swati", "Shatabhisha"],
                        naisargika_virupa=None, required_shadbala_rupa=None,
                        conjunction_effect="amplifies and distorts the planet it joins; eclipses Sun or Moon",
                        result_style="sudden, unconventional, exaggerated; gives the results of its sign lord (BPHS 34.16)"),
    karakatva=dict(travel_foreign=["foreign lands", "foreigners", "migration"], career=["technology", "media", "aviation", "research", "politics"],
                   money=["sudden gains", "speculation"], sudden_events=["sudden events", "scandal"],
                   family=["maternal grandfather (popular)"], mind=["obsession", "anxiety"]),
    karma=dict(rewards=["ethical research and innovation", "helping outcasts", "honest ambition"],
               provokes=["deceit", "shortcuts", "intoxicants", "betrayal"]),
    bhava_karaka=[], sthira_karaka="-",
    src=dict(classification="A/B: BPHS 3 (limited); B", dignity="B (schools differ)", motion="astronomical",
             multiplication="A: BPHS 34.16-17 (results via dispositor); B for aspects", body="B",
             karakatva="B", karma="C"))

P["Ketu"] = dict(
    identity=dict(hi="केतु", sanskrit=["Ketu", "Shikhi"], symbol="☋"),
    classification=dict(natural="malefic", guna="tamas", element="fire (agni)", gender="neuter",
                        varna="mixed / outcaste", dosha="pitta", cabinet="army", age_years=100,
                        governs="detachment, liberation and past karma"),
    correspondences=dict(deity_bphs="Brahma / Chitragupta (texts differ)", deity_worship="Ganesha", direction="-",
                         colour="multi-coloured / smoky", metal="-", gem="cat's eye (lehsunia)", grain="sesame",
                         taste="-", season="-", abode="corners, ruins", day="Tuesday or Saturday", cloth="patched / variegated"),
    body=dict(dhatu="-", parts=["no fixed body; acts through its sign lord"], sense="-",
              diseases=["mysterious or viral illness", "wounds", "nervous complaints", "accidents", "parasites"]),
    dignity=dict(exalt=("Scorpio", None), debil=("Taurus", None), moolatrikona=None, own=["Scorpio (co-lord, some schools)"],
                 friends=["Mars", "Venus", "Saturn"], neutral=["Mercury", "Jupiter"], enemies=["Sun", "Moon"],
                 variants="exaltation Sagittarius in some schools"),
    motion=dict(mean_deg_per_day=-0.053, per_sign="about 18 months", retrograde="always (mean node)", combust_orb=None),
    multiplication=dict(aspects=[5, 7, 9], aspects_note="school-dependent; THIS ENGINE uses the 7th only; 5/9 kept as a listed variant", dig_bala_house=None,
                        strong_when=["in 3rd, 6th, 11th, 12th"], maturity_age=48, vimshottari_years=7,
                        nakshatras=["Ashwini", "Magha", "Mula"], naisargika_virupa=None, required_shadbala_rupa=None,
                        conjunction_effect="cuts off, detaches or spiritualises what it joins",
                        result_style="sudden cuts, separations, insight; gives the results of its sign lord"),
    karakatva=dict(spirituality=["moksha", "detachment", "intuition"], sudden_events=["sudden losses or cuts"],
                   health=["mysterious illness", "surgery (with Mars)"], career=["research", "occult", "healing"],
                   family=["paternal grandfather (popular)"], expenses_losses=["loss through neglect"]),
    karma=dict(rewards=["spiritual practice", "detachment", "caring for dogs", "honouring ancestors"],
               provokes=["neglecting spiritual duties or ancestors", "cruelty to animals"]),
    bhava_karaka=[12], sthira_karaka="-",
    src=dict(classification="A/B", dignity="B (schools differ)", motion="astronomical",
             multiplication="A: BPHS 34.16; B", body="B", karakatva="B", karma="C"))

# remedies: point to the verified library + give the kind matrix (strengthen vs calm)
REMEDY_KINDS = {
    "behaviour": "improves results; always allowed",
    "worship_stotra": "calms and steadies; always allowed",
    "seva": "calms; always allowed",
    "beej_mantra": "invokes; 108/day allowed for any planet; high counts with a teacher",
    "fast": "calms; only if health allows",
    "daan": "calms (propitiation); gated: not for a planet that is helping the chart (Lal Kitab precaution)",
    "yantra": "strengthen or protect depending on the yantra; gated like strengthening",
    "gemstone": "strengthens strongly; gated: only clear functional benefic / yogakaraka / lagna lord, not maraka, not 6/8/12 lord, after trial",
    "homa": "calms; costly; optional, one at a time",
}


def build():
    from remedies import PLANET_REMEDIES, BPHS84, DEITY
    out = {"_meta": {"version": "1.0", "date": "2026-12-05", "domains_vocabulary": DOM,
                     "remedy_kinds": REMEDY_KINDS,
                     "tiers": {"A": "classical text", "B": "established practice", "C": "popular / Lal Kitab-style"}}}
    for p, d in P.items():
        r = PLANET_REMEDIES[p]
        d["remedies"] = dict(mantra=r["mantra"], japa_bphs84=r["japa"], day=r["day"], daan=r["daan"],
                             fast=r["fast"], gem=r["gem"], behaviour=r["behaviour"], lal_kitab=r["lalkitab"],
                             samidh_bphs84=BPHS84[p]["samidh"], dakshina_bphs84=BPHS84[p]["dakshina"],
                             deity=DEITY[p][0], stotra=DEITY[p][1],
                             src="A: BPHS 84.19-25 (japa, samidh, dakshina); B: deity/stotra; C: Lal Kitab items")
        for k in DOM:
            d["karakatva"].setdefault(k, [])
        out[p] = d
    path = os.path.join(os.path.dirname(__file__), "planets.json")
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=list)
    return path


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    print(build())
