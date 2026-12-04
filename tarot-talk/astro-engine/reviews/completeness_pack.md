# Completeness review pack: Vedic astrology life-area and remedy model

Purpose: find what is MISSING from these lists (not whether existing items are correct). The model reads one birth chart separately for each life area and builds remedies across every part of a person's life.

## 1. Node types the engine models today
- 9 planets (Sun..Ketu), 12 houses, 12 signs (only as placement), nakshatras (as attributes), 16 vargas D1-D60 (as placements), Jaimini chara karakas (AK..DK), arudha padas A1-A12 + UL, special lagnas (hora, ghati, bhava), upagrahas (Gulika/Mandi etc.)

## 2. Relationship (edge) types between nodes

Relationship graph of the whole kundali.

Nodes: 9 planets (P:Sun ...) and 12 houses (H1..H12).
Edges (typed, weighted, signed, each with a source):
  planet-planet : natural / temporal / compound friendship, conjunction,
                  graha drishti (sputa strength), mutual aspect, exchange
                  (parivartana), dispositor, nakshatra (star) lord,
                  positional pairs (6/8, 2/12, 5/9, 3/11, 4/10, 1/7),
                  navamsa conjunction, planetary war, eclipse (luminary+node)
  planet-house  : owns, occupies, aspects, karaka, argala on a house
  house-house   : lord of A placed in B (bhava-bhavesh), lord exchange,
                  common lord, the six axes (1-7 ... 6-12)
Multi-step   : dispositor chain -> final dispositor, star-lord chain,
               influence propagation with decay + top explanation paths
Hyper (3+ members): stelliums, papa/shubha kartari, node axis groups,
               yogas, KP house-significator sets.


## 3. Planet attribute axes (per planet, 12 groups)
identity.hi, identity.sanskrit, identity.symbol, classification.natural, classification.guna, classification.element, classification.gender, classification.varna, classification.dosha, classification.cabinet, classification.age_years, classification.governs, correspondences.deity_bphs, correspondences.deity_worship, correspondences.direction, correspondences.colour, correspondences.metal, correspondences.gem, correspondences.grain, correspondences.taste, correspondences.season, correspondences.abode, correspondences.day, correspondences.cloth, body.dhatu, body.parts, body.sense, body.diseases, dignity.exalt, dignity.debil, dignity.moolatrikona, dignity.own, dignity.friends, dignity.neutral, dignity.enemies, motion.mean_deg_per_day, motion.per_sign, motion.retrograde, motion.combust_orb, multiplication.aspects, multiplication.dig_bala_house, multiplication.strong_when, multiplication.maturity_age, multiplication.vimshottari_years, multiplication.nakshatras, multiplication.naisargika_virupa, multiplication.required_shadbala_rupa, multiplication.planetary_war, multiplication.karaka_bhava_nashaya, multiplication.conjunction_effect, multiplication.result_style, karakatva.career, karakatva.health, karakatva.debt, karakatva.property, karakatva.spirituality, karakatva.self, karakatva.legal_enemies, karakatva.mind, karakatva.money, karakatva.business, karakatva.status, karakatva.love, karakatva.marriage, karakatva.children, karakatva.education, karakatva.family, karakatva.siblings, karakatva.mother, karakatva.father, karakatva.vehicles, karakatva.travel_foreign, karakatva.friends_gains, karakatva.speech, karakatva.sudden_events, karakatva.expenses_losses, karma.rewards, karma.provokes, bhava_karaka, sthira_karaka, src.classification, src.dignity, src.motion, src.multiplication, src.body, src.karakatva, src.karma, remedies.mantra, remedies.japa_bphs84, remedies.day, remedies.daan, remedies.fast, remedies.gem, remedies.behaviour, remedies.lal_kitab, remedies.samidh_bphs84, remedies.dakshina_bphs84, remedies.deity, remedies.stotra, remedies.src

## 4. Life areas (34)
- self_personality: Self, confidence, personality
- health_physical: Physical health
- mental_health: Mind, stress and emotional balance
- speech_communication: Speech and communication
- money_income: Earning and income
- savings_retention: Saving and keeping money
- debt_loans: Debt and loans
- expenses_losses: Expenses and losses
- career_job: Job and career
- business: Business and trade
- status_reputation: Respect, status, reputation
- government_authority: Dealings with government and authority
- love_romance: Love and romance
- marriage_timing: Getting married, delays
- marital_harmony: Married life harmony
- children_conception: Having children
- children_wellbeing: Children's wellbeing and relationship
- family_harmony: Family peace
- mother: Mother and her support
- father: Father and his support
- siblings: Brothers and sisters
- friends_networks: Friends, networks, gains from people
- property_home: Property and home
- vehicles_comforts: Vehicles and comforts
- inheritance_sudden: Inheritance and sudden events
- education_school: Studies and exams
- higher_education: Higher education and research
- luck_fortune: Luck and fortune
- spirituality: Spiritual growth and peace
- legal_disputes: Court cases and disputes
- enemies_competition: Enemies and competition
- accidents_safety: Safety and injuries (care only)
- travel_foreign: Foreign travel and settling abroad
- general: Overall wellbeing

## 5. Life dimensions for remedies (24): everything a person "is made of"
- name: Name and identity
- thoughts: Thoughts and beliefs
- speech: Speech
- conduct: Actions and conduct
- habits: Daily habits and routine
- body: Body and health care
- food: What you eat and consume
- giving: What you give
- money: How you handle money
- assets: Things you own and keep
- space: Home and the space you take
- clothing: What you wear
- people: People in your life
- nature: Animals, plants and nature
- worship: Worship and inner practice
- time: Timing: days and hours
- desires: Desires and goals
- digital: Phone, screens and media
- work: Work and profession
- learning: Learning
- safety: Safety and boundaries
- rest: Rest and recovery
- review: Tracking and review
- environment: Support around you

## 6. Remedy kinds
practical conduct, devotional (stotra), tradition (colours, metals, planet-day offerings), teacher-only (beej mantra), gems (gated, never in plans)

## Questions
1. Node types: which Vedic nodes are missing (e.g. sign lords as nodes, nakshatra lords, sub-lords, sensitive points, Bhrigu bindu, yogi/avayogi, sahams, gulika, Indu lagna, arudha of planets...)?
2. Relationship types: which pairwise and N-node relationships are missing (e.g. 3+ planet combinations, house-sign-nakshatra chains, varga-to-D1 links, karaka-to-karaka, transit-to-natal, dasha-lord-to-house, sambandha types, kartari, argala/virodhargala, yoga families)?
3. Planet attribute axes: which axes are missing (e.g. avasthas, rays, bodily constitution, professions, places, animals, plants, numbers, sounds, shapes, ages of maturity, karmic themes, psychological traits, modern significations)?
4. Life areas: which areas a client can bring are missing (e.g. divorce, in-laws, addiction, pets, investments, job loss, career change, immigration, reputation online, longevity questions handled safely, fertility, menopause, exams, court, debt recovery, partnerships, inheritance disputes, retirement)?
5. Life dimensions: what else makes up a person for this world (e.g. persona/public image, online identity, beliefs/values, emotions, energy, sexuality handled respectfully, body image, skills, network, reputation, legacy, purpose, finances by asset class, time use, environment, ancestry/lineage, community, culture, language)?
6. Anything else needed for completeness. Give a prioritised list: MUST add / SHOULD add / NICE to have, with one line why and the classical source where relevant.
