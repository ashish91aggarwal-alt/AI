"""Build rules/work_ontology.json: the occupational ontology, written WITHOUT astrology (audit part 5, 2026-12-19).

Run: python3 tools/build_work_ontology.py   (writes rules/work_ontology.json; tests check the file matches this script)

What is in here, and where each piece comes from
  axes             the 17 dimensions the owner listed (cognitive ... ownership and financial exposure)
  characteristics  one entry per work characteristic, each on ONE axis and of ONE kind:
                     ability   what a worker must be able to do (O*NET Abilities / Skills)
                     activity  what the work consists of (O*NET Generalized Work Activities, ESCO transversal skills)
                     context   the conditions the work happens in (O*NET Work Context)
                     style     how the work must be approached (O*NET Work Styles)
                     arrangement / exposure   how the work is contracted and what the worker puts at stake
                                (ILO ICSE-18 status in employment; read through engine/work_model.py ways, not occupations)
                   `refs` names the framework element each one follows. Wording is ours.
  subjects         what the work is ABOUT or handles (goods, materials, beings, information). Not a characteristic of
                   the work: it is kept apart so that two functions in one field (surgeon, hospital manager) differ in
                   characteristics while sharing a subject. The classical livelihood verses mostly name subjects.
  industries       ISIC Rev. 5 sections (UN 2023): where the employer sits. Never used to read a chart.
  occupations      each one: ISCO-08 unit group, ISIC section, the characteristics it needs (core), what it handles
                   (subjects), its environments, the ways it can be worked (work_model.MODELS), goods / capital flags.
                   'traits' = core + subjects + environments: the list the engine reads.
  audit_part4      what each of the 18 part-4 traits really was (industry, subject, activity, environment, mixture)
                   and where it went.

No planet, sign or house appears anywhere in this file (tested). Astrological evidence for each characteristic is in
rules/work_evidence.json, built by tools/build_work_evidence.py, and classified there.
"""
from __future__ import annotations

import json
import os

VERSION = "2026-12-19.p5.1"
OUT = os.path.join(os.path.dirname(__file__), "..", "rules", "work_ontology.json")

AXES = {
    "cognitive": "Cognitive abilities",
    "analytical": "Analytical and investigative functions",
    "technical": "Technical functions",
    "financial": "Financial functions",
    "operational": "Operational responsibilities",
    "communication": "Communication requirements",
    "interpersonal": "Interpersonal demands",
    "decision": "Decision-making responsibilities",
    "leadership": "Leadership and authority",
    "creativity": "Creativity",
    "commercial": "Commercial responsibilities",
    "risk": "Risk and uncertainty",
    "environment": "Work environments",
    "demands": "Physical and intellectual demands",
    "independence": "Independence and collaboration",
    "arrangement": "Working arrangements",
    "exposure": "Ownership and financial exposure",
}

# id: (axis, kind, label, definition, refs)
C = {
    # ---- cognitive abilities (O*NET 1.A.1)
    "verbal_comprehension": ("cognitive", "ability", "Verbal comprehension", "Understand spoken and written language and arguments.", ["O*NET 1.A.1.a.1-3"]),
    "quantitative_reasoning": ("cognitive", "ability", "Quantitative reasoning", "Work with numbers, arithmetic and mathematical relations.", ["O*NET 1.A.1.c"]),
    "logical_reasoning": ("cognitive", "ability", "Logical reasoning", "Draw sound conclusions from rules (deductive) and from cases (inductive).", ["O*NET 1.A.1.b.4-5"]),
    "memory": ("cognitive", "ability", "Memory", "Hold and recall large amounts of information exactly.", ["O*NET 1.A.1.d"]),
    "spatial_reasoning": ("cognitive", "ability", "Spatial reasoning", "Picture objects, layouts and movement in space.", ["O*NET 1.A.1.f"]),
    "perceptual_accuracy": ("cognitive", "ability", "Perceptual accuracy", "Notice small details and differences quickly and correctly.", ["O*NET 1.A.1.e"]),
    "sustained_attention": ("cognitive", "ability", "Sustained attention", "Keep attention on one task for long periods without lapses.", ["O*NET 1.A.1.g"]),
    "learning_agility": ("cognitive", "ability", "Learning and acquiring knowledge", "Take in new bodies of knowledge and keep learning.", ["O*NET 2.A.2.b Active Learning", "ESCO T1 core skills"]),
    # ---- analytical and investigative
    "data_analysis": ("analytical", "activity", "Analysing data", "Break information into parts, find patterns, check figures.", ["O*NET 4.A.2.a.4"]),
    "research_investigation": ("analytical", "activity", "Research and investigation", "Systematic inquiry: form questions, gather evidence, test.", ["O*NET 2.A.1.f Science", "RIASEC Investigative"]),
    "diagnosis_troubleshooting": ("analytical", "activity", "Diagnosis and troubleshooting", "Find the cause of a fault, illness or failure.", ["O*NET 2.B.3.j Troubleshooting"]),
    "inspection_quality": ("analytical", "activity", "Inspection and quality checking", "Examine materials, work or premises against a standard.", ["O*NET 4.A.1.b.2"]),
    "estimation_forecasting": ("analytical", "activity", "Estimation and forecasting", "Estimate sizes, costs, quantities or future values.", ["O*NET 4.A.1.b.3"]),
    "textual_interpretation": ("analytical", "activity", "Interpreting texts and rules", "Read laws, scriptures, standards or contracts and apply them to cases.", ["O*NET 4.A.4.a.1", "ISCO 261, 2636"]),
    # ---- technical
    "machine_operation": ("technical", "activity", "Operating machines and processes", "Run and control machines or plant.", ["O*NET 4.A.3.a.3"]),
    "vehicle_operation": ("technical", "activity", "Operating vehicles", "Drive, pilot or steer vehicles, aircraft or vessels.", ["O*NET 4.A.3.a.4"]),
    "repair_maintenance": ("technical", "activity", "Repair and maintenance", "Keep mechanical, electrical or electronic equipment working.", ["O*NET 4.A.3.b.4-5"]),
    "construction_fabrication": ("technical", "activity", "Building and fabricating", "Build structures or make parts with tools and materials.", ["O*NET 4.A.3.a.2", "ISCO 71-72"]),
    "craft_handwork": ("technical", "activity", "Skilled handcraft", "Make or finish objects by hand to a skilled standard.", ["ISCO 73 Handicraft and printing workers"]),
    "software_development": ("technical", "activity", "Programming and software", "Write, test and maintain software.", ["O*NET 2.B.3.e Programming", "ISCO 251"]),
    "technical_design": ("technical", "activity", "Technical design and drafting", "Specify and draw technical devices, systems or buildings.", ["O*NET 4.A.3.b.2"]),
    "materials_processing": ("technical", "activity", "Handling chemicals and biological materials", "Prepare, mix, test or process substances.", ["ISCO 3111, 3141, 8131"]),
    "food_preparation": ("technical", "activity", "Preparing food", "Cook and prepare food and drink.", ["ISCO 3434, 5120, 9411"]),
    "computer_use": ("technical", "activity", "Working with computers", "Use computers and software as the main tool.", ["O*NET 4.A.3.b.1"]),
    # ---- financial
    "bookkeeping_accounting": ("financial", "activity", "Bookkeeping and accounting", "Record, reconcile and report money flows.", ["ISCO 2411, 3313, 4311"]),
    "budgeting_cost_control": ("financial", "activity", "Budgeting and cost control", "Plan and control spending against a budget.", ["O*NET 2.B.5.b"]),
    "valuation_investment": ("financial", "activity", "Valuation and investment analysis", "Value assets and judge investments.", ["ISCO 2413"]),
    "credit_assessment": ("financial", "activity", "Credit and lending assessment", "Judge whether to lend and on what terms; recover dues.", ["ISCO 3312"]),
    "cash_handling": ("financial", "activity", "Handling cash and transactions", "Receive, pay out and account for money directly.", ["ISCO 421, 523"]),
    "financial_compliance": ("financial", "activity", "Tax, audit and financial compliance", "Check money records against law and rules.", ["ISCO 2411, 3352"]),
    # ---- operational
    "scheduling_coordination": ("operational", "activity", "Scheduling and coordinating", "Plan who does what and when; keep work moving.", ["O*NET 4.A.2.b.5, 4.A.4.b.1"]),
    "process_compliance": ("operational", "activity", "Running to procedure", "Make work follow set procedures and standards.", ["O*NET 4.A.2.a.3"]),
    "logistics_inventory": ("operational", "activity", "Logistics and inventory", "Store, move and account for goods.", ["O*NET 2.B.5.c", "ISCO 4321"]),
    "record_keeping": ("operational", "activity", "Record keeping and documentation", "Keep accurate written or digital records.", ["O*NET 4.A.3.b.6"]),
    "safety_monitoring": ("operational", "activity", "Monitoring safety and security", "Watch premises, people or processes for danger and act on it.", ["O*NET 4.A.1.b.1", "ISCO 54"]),
    # ---- communication
    "oral_expression": ("communication", "ability", "Speaking", "Put ideas across clearly in speech.", ["O*NET 1.A.1.a.3, 2.A.1.d"]),
    "written_expression": ("communication", "ability", "Writing", "Put ideas across clearly in writing.", ["O*NET 1.A.1.a.4, 2.A.1.c"]),
    "public_presentation": ("communication", "activity", "Presenting to an audience", "Speak or appear before groups or the public.", ["O*NET 4.A.4.a.8"]),
    "teaching_instructing": ("communication", "activity", "Teaching and instructing", "Help others learn knowledge or skills.", ["O*NET 4.A.4.b.3, 2.B.1.e"]),
    "languages_translation": ("communication", "ability", "Languages and translation", "Work in more than one language; translate.", ["O*NET 2.C.7.b", "ISCO 2643"]),
    "explaining_information": ("communication", "activity", "Explaining information to others", "Turn specialist information into something others understand and use.", ["O*NET 4.A.4.a.1"]),
    "persuasion": ("communication", "ability", "Persuasion", "Change what others think or do by argument.", ["O*NET 2.B.1.c"]),
    "recitation_ceremony": ("communication", "activity", "Recitation and ceremony", "Recite set texts and conduct ceremonies or rites.", ["ISCO 2636, 3413"]),
    # ---- interpersonal
    "caring_assisting": ("interpersonal", "activity", "Caring for people", "Give personal care and help to people who need it.", ["O*NET 4.A.4.a.5"]),
    "service_orientation": ("interpersonal", "style", "Serving clients", "Look for ways to meet other people's needs.", ["O*NET 2.B.1.f"]),
    "advising_consulting": ("interpersonal", "activity", "Advising and counsel", "Give expert advice that others act on.", ["O*NET 4.A.4.b.6"]),
    "counselling_support": ("interpersonal", "activity", "Counselling and emotional support", "Help people with personal problems through talk.", ["O*NET 2.B.1.b Social perceptiveness", "ISCO 2634, 2635"]),
    "negotiation": ("interpersonal", "activity", "Negotiation", "Bring parties to agreement and settle terms.", ["O*NET 2.B.1.d"]),
    "conflict_handling": ("interpersonal", "context", "Handling conflict and difficult people", "Deal with angry, hostile or distressed people.", ["O*NET 4.A.4.a.7, 4.C.1.d.3"]),
    "public_contact": ("interpersonal", "context", "Constant contact with the public", "Deal with members of the public all day.", ["O*NET 4.A.4.a.8, 4.C.1.b.1.f"]),
    "relationship_building": ("interpersonal", "activity", "Building and keeping relationships", "Build networks and keep long working relationships.", ["O*NET 4.A.4.a.4"]),
    # ---- decision-making
    "judgement_decisions": ("decision", "ability", "Judgement and decision making", "Weigh options and choose well.", ["O*NET 2.B.4.e"]),
    "consequence_of_error": ("decision", "context", "High cost of error", "Mistakes harm people or cost much.", ["O*NET 4.C.3.a.1"]),
    "decision_autonomy": ("decision", "context", "Freedom to decide", "Decides without approval from above.", ["O*NET 4.C.3.a.4"]),
    "time_pressure": ("decision", "context", "Decisions under time pressure", "Must decide and act fast.", ["O*NET 4.C.3.d.1"]),
    "adjudication_enforcement": ("decision", "activity", "Judging and enforcing rules", "Decide disputes or enforce laws and rules on others.", ["ISCO 2612, 335, 5412"]),
    "custody_integrity": ("decision", "style", "Trust and custody", "Hold other people's money, secrets or property honestly.", ["O*NET Work Styles: Integrity"]),
    # ---- leadership and authority
    "people_supervision": ("leadership", "activity", "Supervising people", "Direct, motivate and check the work of others.", ["O*NET 4.A.4.b.4"]),
    "organisational_direction": ("leadership", "activity", "Directing an organisation", "Set goals and strategy and answer for results.", ["O*NET 4.A.2.b.4", "ISCO 1"]),
    "public_authority": ("leadership", "context", "Public or state authority", "Exercise powers of the state or a public office.", ["ISCO 111, 335"]),
    "command_forces": ("leadership", "activity", "Command in uniformed forces", "Command people in armed forces, police or emergency services.", ["ISCO 01, 0110"]),
    "representation": ("leadership", "activity", "Representing an organisation", "Speak and act for an organisation outside it.", ["O*NET 4.A.4.a.3"]),
    "mentoring": ("leadership", "activity", "Developing others", "Coach and build up the people one leads.", ["O*NET 4.A.4.b.5"]),
    # ---- creativity
    "visual_art": ("creativity", "activity", "Visual art", "Create pictures, sculpture or other visual work.", ["O*NET 2.C.7.c", "ISCO 2651"]),
    "performance": ("creativity", "activity", "Performing (music, dance, acting)", "Perform before an audience.", ["ISCO 265"]),
    "literary_composition": ("creativity", "activity", "Literary composition", "Compose poems, stories or other original writing.", ["ISCO 2641"]),
    "design_innovation": ("creativity", "ability", "Original ideas and design", "Come up with new ideas, products or ways of doing things.", ["O*NET 1.A.1.b.2, 4.A.2.b.2"]),
    "aesthetic_styling": ("creativity", "activity", "Styling and adornment", "Make people, spaces or goods look good.", ["ISCO 2163, 3432, 5142"]),
    # ---- commercial
    "selling": ("commercial", "activity", "Selling", "Sell goods or services to buyers.", ["O*NET 4.A.4.c.1"]),
    "buying_sourcing": ("commercial", "activity", "Buying and sourcing", "Find, judge and buy goods or services.", ["ISCO 3323"]),
    "marketing_promotion": ("commercial", "activity", "Marketing and promotion", "Make products or people known and wanted.", ["ISCO 2431"]),
    "brokering": ("commercial", "activity", "Acting as go-between", "Bring buyer and seller together for a fee or commission.", ["ISCO 3324, 3334"]),
    "pricing_dealmaking": ("commercial", "activity", "Pricing and deal making", "Set prices and structure deals.", ["ISCO 1420"]),
    "profit_responsibility": ("commercial", "context", "Answerable for profit and loss", "Own result depends on the business making money.", ["ISCO 14, 1420"]),
    # ---- risk and uncertainty
    "physical_danger": ("risk", "context", "Physical danger", "Exposure to injury: weapons, fire, heights, machines, violence.", ["O*NET 4.C.2.c"]),
    "market_volatility": ("risk", "context", "Market price risk", "Income or stock value moves with market prices.", ["ISCO 3311"]),
    "income_irregularity": ("risk", "context", "Irregular income", "Earnings vary from month to month.", ["ICSE-18 dependent/independent status"]),
    "speculation": ("risk", "activity", "Taking speculative positions", "Stake money on uncertain price moves.", ["ISCO 3311"]),
    "liability_exposure": ("risk", "context", "Professional liability", "Can be held legally answerable for harm from one's work.", ["ISCO 221, 261"]),
    "uncertain_outcomes": ("risk", "context", "Uncertain outcomes", "Work whose results cannot be known in advance (research, creation, ventures).", ["O*NET Work Styles: Adaptability"]),
    # ---- work environments (O*NET 4.C.2 physical work conditions; ISCO settings)
    "env_office": ("environment", "context", "Office", "Indoors at a desk.", ["O*NET 4.C.2.a.1"]),
    "env_outdoor": ("environment", "context", "Outdoors", "Outdoors, exposed to weather.", ["O*NET 4.C.2.a.1"]),
    "env_site": ("environment", "context", "Field or work site", "Construction, mining or project sites.", ["ISCO 71, 81"]),
    "env_factory_workshop": ("environment", "context", "Factory or workshop", "Production floor or workshop.", ["ISCO 7, 8"]),
    "env_laboratory": ("environment", "context", "Laboratory", "Laboratory work.", ["ISCO 21, 31"]),
    "env_clinical": ("environment", "context", "Clinic or hospital", "Healthcare settings.", ["ISCO 22, 32"]),
    "env_retail_market": ("environment", "context", "Shop or market", "Shops, showrooms and markets.", ["ISCO 52"]),
    "env_home": ("environment", "context", "Home or client homes", "Works from home or in other people's homes.", ["ICSE-18 home-based"]),
    "env_vehicle": ("environment", "context", "In vehicles", "Works in or from a vehicle, aircraft or ship.", ["ISCO 83, 315"]),
    "env_online": ("environment", "context", "Online or remote", "Works mainly online or remotely.", ["O*NET Work Context 2026 draft: remote work"]),
    "env_stage_venue": ("environment", "context", "Stage or venue", "Stages, studios, venues, grounds.", ["ISCO 265, 342"]),
    "env_institution": ("environment", "context", "Public institution", "Government offices, courts, schools, places of worship.", ["ISIC O, P"]),
    "env_hazardous": ("environment", "context", "Hazardous setting", "Contaminants, extreme heat, deep earth or similar.", ["O*NET 4.C.2.b, 4.C.2.c"]),
    "env_cross_border": ("environment", "context", "Across borders or far from home", "Abroad, at ports or travelling between regions.", ["ISCO 4221, 3331"]),
    "env_water": ("environment", "context", "On or near water", "Seas, rivers, water works.", ["ISCO 622, 3152"]),
    "env_farm_rural": ("environment", "context", "Farm or countryside", "Fields, orchards, herds.", ["ISCO 6"]),
    "env_kitchen": ("environment", "context", "Kitchen", "Kitchens and food production rooms.", ["ISCO 512, 941"]),
    # ---- physical and intellectual demands
    "physical_exertion": ("demands", "context", "Physical strength and stamina", "Lifting, carrying, long hours on foot.", ["O*NET 1.A.3"]),
    "manual_dexterity": ("demands", "ability", "Manual dexterity", "Steady, precise use of hands and fingers.", ["O*NET 1.A.2.a"]),
    "sensory_acuity": ("demands", "ability", "Sensory acuity", "Fine sight, hearing, taste or smell.", ["O*NET 1.A.4"]),
    "sedentary_screen": ("demands", "context", "Sitting and screen work", "Long hours seated at a screen.", ["O*NET 4.C.2.d.1"]),
    "cognitive_load": ("demands", "context", "Heavy intellectual load", "Complex, abstract problems most of the day.", ["ISCO skill level 4"]),
    "emotional_demand": ("demands", "context", "Emotional strain", "Regular contact with suffering, grief or anger.", ["O*NET Work Context 2026 draft"]),
    "irregular_hours": ("demands", "context", "Irregular hours or shifts", "Nights, weekends, on-call or seasonal peaks.", ["O*NET 4.C.3.d.3"]),
    "endurance_persistence": ("demands", "style", "Persistence", "Keep going through long, slow or hard work.", ["O*NET Work Styles: Persistence"]),
    # ---- independence and collaboration
    "independent_work": ("independence", "style", "Working alone", "Works mostly alone, without others close by.", ["O*NET Work Styles: Independence"]),
    "team_collaboration": ("independence", "context", "Teamwork", "Works closely in a group or team.", ["O*NET 4.C.1.b.1.e"]),
    "self_direction": ("independence", "style", "Self-direction", "Sets own tasks and pace.", ["O*NET Work Styles: Initiative"]),
    "directed_service": ("independence", "context", "Working under direction", "Works to another person's orders.", ["ICSE-18 employees", "O*NET 4.C.3.b.8"]),
    "cross_unit_coordination": ("independence", "activity", "Coordinating across groups", "Gets separate groups to work together.", ["O*NET 4.A.4.b.1"]),
    # ---- working arrangements (ILO ICSE-18; read through work_model ways)
    "arr_employee": ("arrangement", "arrangement", "Employee", "Works for an employer for pay.", ["ICSE-18 employees"]),
    "arr_own_account": ("arrangement", "arrangement", "Own-account worker", "Works for self without employees.", ["ICSE-18 independent workers without employees"]),
    "arr_employer": ("arrangement", "arrangement", "Employer", "Runs an enterprise that employs others.", ["ICSE-18 employers"]),
    "arr_commission": ("arrangement", "arrangement", "Paid by commission", "Paid a share of what is sold or arranged.", ["ICSE-18 dependent contractors"]),
    "arr_partnership": ("arrangement", "arrangement", "Partnership", "Shares ownership and decisions with partners.", ["ICSE-18 owner-operators of corporations"]),
    "arr_gig_performance": ("arrangement", "arrangement", "Engagement by engagement", "Paid per show, match, project or booking.", ["ICSE-18"]),
    # ---- ownership and financial exposure (read through work_model ways)
    "exp_no_capital": ("exposure", "exposure", "No own capital at stake", "Puts in time and skill, not money.", ["work_model"]),
    "exp_inventory": ("exposure", "exposure", "Holds stock", "Money tied up in goods held for sale.", ["work_model"]),
    "exp_fixed_capital": ("exposure", "exposure", "Heavy fixed capital", "Money tied up in plant, land or projects.", ["work_model"]),
    "exp_credit_given": ("exposure", "exposure", "Gives credit", "Customers owe money; dues to recover.", ["work_model"]),
    "exp_shared_capital": ("exposure", "exposure", "Shared capital", "Money staked jointly with partners.", ["work_model"]),
    "exp_market_position": ("exposure", "exposure", "Own market positions", "Own money in traded positions.", ["work_model"]),
}

# subjects: what the work handles or is about. id: (label, definition)
SUBJECTS = {
    "subj_metals_iron": ("Iron and base metals", "Iron, steel, copper and other base metals and tools of them."),
    "subj_precious_metals": ("Gold and silver", "Gold, silver and articles of them."),
    "subj_gems_jewellery": ("Gems, pearls and jewellery", "Precious stones, pearls, ornaments."),
    "subj_textiles_clothing": ("Cloth and clothing", "Fabric, garments, wool, dress."),
    "subj_perfume_cosmetics": ("Perfumes and cosmetics", "Scents, flowers for adornment, beauty products."),
    "subj_food_grain": ("Food and grain", "Grain, cooked food, sweets, edible produce."),
    "subj_dairy_livestock": ("Cattle and dairy", "Cows, buffaloes, other livestock, milk."),
    "subj_water_marine": ("Water and water products", "Water, aquatic produce, pearls from water, shipping on water."),
    "subj_crops_farming": ("Crops and farming", "Growing crops, fruit, flowers; farm tools."),
    "subj_wood_timber": ("Wood and timber", "Wood, forest produce, carpentry materials."),
    "subj_land_property": ("Land and buildings", "Land, houses, buildings as property."),
    "subj_fire_fuel_energy": ("Fire, fuel and energy", "Fire, fuel, power generation."),
    "subj_minerals_mining": ("Minerals and mines", "Ores, stone, minerals from the earth."),
    "subj_weapons_arms": ("Weapons and arms", "Arms and the use of force."),
    "subj_vehicles": ("Vehicles and conveyances", "Carriages, vehicles, aircraft, vessels."),
    "subj_medicines": ("Medicines and remedies", "Drugs, herbs and treatments."),
    "subj_chemicals": ("Chemicals and poisons", "Chemicals, poisons, reagents."),
    "subj_money_credit": ("Money and credit", "Money as the thing handled: deposits, loans, treasury."),
    "subj_law_documents": ("Law and documents", "Laws, contracts, records."),
    "subj_information_data": ("Information and data", "News, data, information systems."),
    "subj_machines_electronics": ("Machines and electronics", "Mechanical, electrical and electronic equipment."),
    "subj_scripture_learning": ("Scripture and learning", "Sacred texts, doctrines, books of learning."),
    "subj_religious_rites": ("Religious rites and places", "Worship, sacrifices, temples, rituals."),
    "subj_human_body_health": ("The human body and health", "Bodies of patients, clients, athletes."),
    "subj_people_households": ("People and households", "Women, children, families, households as the people served."),
    "subj_animals": ("Animals", "Animals other than farm livestock (pets, horses, wild animals)."),
    "subj_entertainment_events": ("Festivities and entertainment", "Festivals, celebrations, shows, recreation places."),
    "subj_buildings_materials": ("Building materials and structures", "Stone, brick, cement, structures under construction."),
    "subj_software_digital": ("Software and digital products", "Programs, platforms and digital content."),
    "subj_travel_movement": ("Travel and movement of people or goods", "Journeys, transport of people and goods."),
    "subj_astrology_divination": ("Astrology and divination", "Reading charts, omens and auspicious times."),
}

# ISIC Rev. 5 sections (UN Statistical Commission 2023)
INDUSTRIES = {
    "A": "Agriculture, forestry and fishing", "B": "Mining and quarrying", "C": "Manufacturing",
    "D": "Electricity, gas, steam and air conditioning supply", "E": "Water supply; sewerage, waste management and remediation",
    "F": "Construction", "G": "Wholesale and retail trade", "H": "Transportation and storage",
    "I": "Accommodation and food service activities", "J": "Publishing, broadcasting, and content production and distribution activities",
    "K": "Telecommunication, computer programming, consulting, computing infrastructure and other information service activities",
    "L": "Financial and insurance activities", "M": "Real estate activities", "N": "Professional, scientific and technical activities",
    "O": "Administrative and support service activities", "P": "Public administration and defence; compulsory social security",
    "Q": "Education", "R": "Human health and social work activities", "S": "Arts, sports and recreation",
    "T": "Other service activities", "U": "Activities of households as employers", "V": "Activities of extraterritorial organizations and bodies",
}

# ways shorthand (work_model.MODELS)
W = {"S": "salaried", "F": "fee_practice", "C": "commission", "P": "partnership", "K": "stock_business", "J": "capital_project",
     "R": "performance", "T": "own_trading"}

# key: (en, hi, isco, isic, core characteristics, subjects, environments, ways, goods, capital_heavy, never, aliases)
OCC = {
    # --- part 4 keys kept (meaning made specific where the part 4 line was a whole field)
    "apparel": ("Clothing and fashion trade", "कपड़े और फैशन का व्यापार", "5221", "G", ["selling", "buying_sourcing", "aesthetic_styling", "pricing_dealmaking"], ["subj_textiles_clothing"], ["env_retail_market"], "SCKP", True, False, False, ["apparel_stock", "apparel_commission"]),
    "luxury_goods": ("Jewellery, perfume and luxury goods trade", "गहने, इत्र और लग्ज़री सामान का व्यापार", "5221", "G", ["selling", "buying_sourcing", "aesthetic_styling", "custody_integrity"], ["subj_gems_jewellery", "subj_perfume_cosmetics"], ["env_retail_market"], "SCKP", True, False, False, []),
    "events": ("Event planning", "इवेंट प्लानिंग", "3332", "N", ["scheduling_coordination", "aesthetic_styling", "negotiation", "time_pressure"], ["subj_entertainment_events"], ["env_stage_venue"], "SFP", False, False, False, []),
    "food": ("Food business: catering and food products", "खाने का कारोबार: कैटरिंग और खाद्य उत्पाद", "1412", "I", ["food_preparation", "selling", "logistics_inventory", "profit_responsibility"], ["subj_food_grain"], ["env_kitchen"], "SFKP", True, False, False, []),
    "software": ("Software development", "सॉफ़्टवेयर डेवलपमेंट", "2512", "K", ["software_development", "logical_reasoning", "technical_design", "sustained_attention"], ["subj_software_digital"], ["env_office", "env_online"], "SFP", False, False, False, []),
    "ai_services": ("AI and automation services", "एआई और ऑटोमेशन सेवाएँ", "2519", "K", ["software_development", "data_analysis", "design_innovation", "explaining_information"], ["subj_software_digital", "subj_information_data"], ["env_online"], "SFP", False, False, False, []),
    "digital_marketing": ("Digital marketing", "डिजिटल मार्केटिंग", "2431", "J", ["marketing_promotion", "written_expression", "computer_use", "data_analysis"], ["subj_information_data"], ["env_online"], "SFP", False, False, False, []),
    "accounts": ("Accountant", "अकाउंटेंट", "2411", "N", ["bookkeeping_accounting", "quantitative_reasoning", "record_keeping", "financial_compliance"], ["subj_money_credit"], ["env_office"], "SFP", False, False, False, []),
    "data_research": ("Data analyst", "डेटा एनालिस्ट", "2511", "K", ["data_analysis", "quantitative_reasoning", "computer_use", "explaining_information"], ["subj_information_data"], ["env_office"], "SF", False, False, False, []),
    "astro_tech": ("Astrology services and software", "ज्योतिष सेवा और सॉफ़्टवेयर", "5161", "T", ["advising_consulting", "textual_interpretation", "software_development", "explaining_information"], ["subj_astrology_divination", "subj_software_digital"], ["env_online"], "FS", False, False, False, []),
    "teaching": ("School teacher", "स्कूल शिक्षक", "2330", "Q", ["teaching_instructing", "oral_expression", "explaining_information", "public_presentation"], ["subj_scripture_learning"], ["env_institution"], "SF", False, False, False, []),
    "operations": ("Operations manager", "ऑपरेशंस मैनेजर", "1219", "O", ["scheduling_coordination", "process_compliance", "people_supervision", "budgeting_cost_control"], [], ["env_office"], "SF", False, False, False, []),
    "real_estate": ("Real estate agent or broker", "प्रॉपर्टी एजेंट या ब्रोकर", "3334", "M", ["brokering", "negotiation", "selling", "relationship_building"], ["subj_land_property"], ["env_site"], "CJS", False, True, False, ["property_broker"]),
    "construction": ("Construction contractor", "निर्माण ठेकेदार", "1323", "F", ["construction_fabrication", "people_supervision", "estimation_forecasting", "budgeting_cost_control"], ["subj_buildings_materials", "subj_land_property"], ["env_site", "env_outdoor"], "SFKJ", True, True, False, ["construction_stock"]),
    "manufacturing": ("Manufacturing business or production manager", "मैन्युफैक्चरिंग व्यवसाय या प्रोडक्शन मैनेजर", "1321", "C", ["machine_operation", "process_compliance", "people_supervision", "logistics_inventory"], ["subj_machines_electronics", "subj_metals_iron"], ["env_factory_workshop"], "SKP", True, True, False, []),
    "logistics": ("Logistics manager", "लॉजिस्टिक्स मैनेजर", "1324", "H", ["logistics_inventory", "scheduling_coordination", "process_compliance", "time_pressure"], ["subj_travel_movement"], ["env_office", "env_vehicle"], "SPJ", False, True, False, []),
    "travel": ("Travel agent or tour operator", "ट्रैवल एजेंट या टूर ऑपरेटर", "4221", "N", ["service_orientation", "scheduling_coordination", "selling", "public_contact"], ["subj_travel_movement"], ["env_cross_border", "env_office"], "SCF", False, False, False, []),
    "import_export": ("Import-export trader", "आयात-निर्यात व्यापारी", "3331", "G", ["buying_sourcing", "selling", "negotiation", "logistics_inventory", "market_volatility"], ["subj_travel_movement"], ["env_cross_border"], "SCK", True, False, False, []),
    "engineering": ("Mechanical or industrial engineer", "मैकेनिकल या इंडस्ट्रियल इंजीनियर", "2144", "N", ["technical_design", "quantitative_reasoning", "diagnosis_troubleshooting", "spatial_reasoning"], ["subj_machines_electronics", "subj_metals_iron"], ["env_factory_workshop", "env_office"], "SFP", False, False, False, []),
    "government": ("Civil service administrator", "सरकारी प्रशासनिक अधिकारी", "2422", "P", ["public_authority", "process_compliance", "record_keeping", "judgement_decisions"], ["subj_law_documents"], ["env_institution"], "S", False, False, False, []),
    "sales": ("Sales representative", "सेल्स प्रतिनिधि", "3322", "G", ["selling", "persuasion", "relationship_building", "public_contact"], [], ["env_retail_market"], "SC", False, False, False, ["sales_job"]),
    "agriculture": ("Crop farmer", "फसल किसान", "6111", "A", ["physical_exertion", "endurance_persistence", "estimation_forecasting", "uncertain_outcomes"], ["subj_crops_farming", "subj_food_grain"], ["env_farm_rural", "env_outdoor"], "SKJ", True, True, False, []),
    "lending": ("Moneylender", "साहूकार / ब्याज पर पैसा देने वाला", "3312", "L", ["credit_assessment", "cash_handling", "custody_integrity"], ["subj_money_credit"], ["env_office"], "J", False, True, False, []),
    "speculation": ("Share, crypto or commodity trading on own account", "शेयर, क्रिप्टो या कमोडिटी ट्रेडिंग (अपने पैसे से)", "3311", "L", ["speculation", "market_volatility", "data_analysis", "time_pressure"], ["subj_money_credit"], ["env_online"], "T", False, True, True, []),
    "medicine": ("Physician", "डॉक्टर (फ़िज़िशियन)", "2211", "R", ["diagnosis_troubleshooting", "judgement_decisions", "consequence_of_error", "learning_agility", "liability_exposure"], ["subj_human_body_health", "subj_medicines"], ["env_clinical"], "SFP", False, False, False, []),
    "nursing_care": ("Nurse", "नर्स", "2221", "R", ["caring_assisting", "process_compliance", "emotional_demand", "irregular_hours"], ["subj_human_body_health", "subj_medicines"], ["env_clinical"], "SF", False, False, False, []),
    "law": ("Lawyer", "वकील", "2611", "N", ["textual_interpretation", "oral_expression", "persuasion", "advising_consulting", "written_expression"], ["subj_law_documents"], ["env_institution", "env_office"], "SFP", False, False, False, []),
    "defence_police": ("Police or armed forces officer", "पुलिस या सेना अधिकारी", "0110", "P", ["command_forces", "physical_danger", "adjudication_enforcement", "physical_exertion"], ["subj_weapons_arms"], ["env_outdoor", "env_institution"], "S", False, False, False, []),
    "sports": ("Professional athlete", "पेशेवर खिलाड़ी", "3421", "S", ["physical_exertion", "endurance_persistence", "physical_danger", "public_presentation"], ["subj_human_body_health"], ["env_stage_venue", "env_outdoor"], "SR", False, False, False, []),
    "performing_arts": ("Performer: actor, musician or dancer", "कलाकार: अभिनेता, संगीतकार या नर्तक", "2655", "S", ["performance", "public_presentation", "memory", "income_irregularity"], ["subj_entertainment_events"], ["env_stage_venue"], "SR", False, False, False, []),
    "visual_arts": ("Visual artist", "चित्रकार / दृश्य कलाकार", "2651", "S", ["visual_art", "design_innovation", "manual_dexterity", "independent_work"], [], ["env_home"], "SFR", False, False, False, []),
    "writing_media": ("Writer or journalist", "लेखक या पत्रकार", "2641", "J", ["written_expression", "literary_composition", "research_investigation", "time_pressure"], ["subj_information_data"], ["env_office", "env_home"], "SFR", False, False, False, []),
    "science": ("Research scientist", "शोध वैज्ञानिक", "2111", "N", ["research_investigation", "logical_reasoning", "quantitative_reasoning", "uncertain_outcomes"], ["subj_information_data"], ["env_laboratory"], "S", False, False, False, []),
    "religious": ("Priest or religious officiant", "पुरोहित / पुजारी", "2636", "T", ["recitation_ceremony", "textual_interpretation", "memory", "advising_consulting"], ["subj_religious_rites", "subj_scripture_learning"], ["env_institution"], "SF", False, False, False, []),
    "banking_finance": ("Bank officer", "बैंक अधिकारी", "3312", "L", ["credit_assessment", "process_compliance", "custody_integrity", "record_keeping"], ["subj_money_credit"], ["env_office"], "SF", False, False, False, []),
    "management": ("General manager or company head", "जनरल मैनेजर / कंपनी प्रमुख", "1120", "N", ["organisational_direction", "people_supervision", "judgement_decisions", "representation"], [], ["env_office"], "SP", False, False, False, []),
    "politics": ("Politician or legislator", "राजनेता", "1111", "P", ["public_authority", "public_presentation", "persuasion", "representation", "relationship_building"], [], ["env_institution"], "R", False, False, False, []),
    "mining_energy": ("Mining or energy plant operations", "खनन या ऊर्जा संयंत्र संचालन", "3121", "B", ["machine_operation", "safety_monitoring", "people_supervision", "physical_danger"], ["subj_minerals_mining", "subj_fire_fuel_energy"], ["env_site", "env_hazardous"], "SJ", False, True, False, []),
    "chemicals_pharma": ("Chemical or pharmaceutical production", "केमिकल या फार्मा उत्पादन", "3133", "C", ["materials_processing", "process_compliance", "inspection_quality", "safety_monitoring"], ["subj_chemicals", "subj_medicines"], ["env_factory_workshop", "env_laboratory"], "SJ", False, True, False, []),
    "aviation_shipping": ("Pilot or ship's officer", "पायलट या जहाज़ अधिकारी", "3153", "H", ["vehicle_operation", "consequence_of_error", "time_pressure", "safety_monitoring"], ["subj_vehicles", "subj_travel_movement"], ["env_vehicle", "env_cross_border"], "S", False, False, False, []),
    # --- healthcare: separate functions in one field
    "surgeon": ("Surgeon", "सर्जन", "2212", "R", ["manual_dexterity", "consequence_of_error", "time_pressure", "judgement_decisions", "liability_exposure"], ["subj_human_body_health"], ["env_clinical"], "SFP", False, False, False, []),
    "dentist": ("Dentist", "दंत चिकित्सक", "2261", "R", ["manual_dexterity", "diagnosis_troubleshooting", "public_contact"], ["subj_human_body_health"], ["env_clinical"], "SFP", False, True, False, []),
    "pharmacist": ("Pharmacist", "फार्मासिस्ट", "2262", "R", ["process_compliance", "advising_consulting", "perceptual_accuracy", "selling"], ["subj_medicines"], ["env_retail_market", "env_clinical"], "SK", True, False, False, []),
    "lab_technologist": ("Medical laboratory technologist", "मेडिकल लैब टेक्नोलॉजिस्ट", "3212", "R", ["materials_processing", "inspection_quality", "perceptual_accuracy", "process_compliance"], ["subj_human_body_health", "subj_chemicals"], ["env_laboratory"], "S", False, False, False, []),
    "hospital_admin": ("Hospital administrator", "अस्पताल प्रशासक", "1342", "R", ["organisational_direction", "budgeting_cost_control", "scheduling_coordination", "people_supervision"], [], ["env_clinical", "env_office"], "S", False, False, False, []),
    "medical_rep": ("Pharmaceutical sales representative", "मेडिकल रिप्रेज़ेंटेटिव", "2433", "G", ["selling", "persuasion", "relationship_building", "explaining_information"], ["subj_medicines"], ["env_clinical", "env_retail_market"], "SC", False, False, False, []),
    "paramedic": ("Paramedic", "पैरामेडिक", "3258", "R", ["caring_assisting", "time_pressure", "physical_danger", "consequence_of_error"], ["subj_human_body_health"], ["env_vehicle", "env_outdoor"], "S", False, False, False, []),
    "physiotherapist": ("Physiotherapist", "फ़िज़ियोथेरेपिस्ट", "2264", "R", ["caring_assisting", "manual_dexterity", "teaching_instructing", "physical_exertion"], ["subj_human_body_health"], ["env_clinical"], "SF", False, False, False, []),
    "traditional_medicine": ("Traditional medicine practitioner (e.g. Ayurveda)", "पारंपरिक चिकित्सक (जैसे आयुर्वेद)", "2230", "R", ["diagnosis_troubleshooting", "textual_interpretation", "materials_processing", "advising_consulting"], ["subj_medicines", "subj_human_body_health"], ["env_clinical"], "SFK", True, False, False, []),
    "psychologist": ("Psychologist or counsellor", "मनोवैज्ञानिक या काउंसलर", "2634", "R", ["counselling_support", "diagnosis_troubleshooting", "emotional_demand", "custody_integrity"], ["subj_people_households"], ["env_clinical", "env_office"], "SF", False, False, False, []),
    "medical_researcher": ("Medical researcher", "चिकित्सा शोधकर्ता", "2131", "N", ["research_investigation", "data_analysis", "materials_processing", "uncertain_outcomes"], ["subj_human_body_health", "subj_medicines"], ["env_laboratory"], "S", False, False, False, []),
    # --- finance: separate functions
    "auditor": ("Auditor", "ऑडिटर", "2411", "N", ["financial_compliance", "inspection_quality", "custody_integrity", "quantitative_reasoning"], ["subj_money_credit", "subj_law_documents"], ["env_office"], "SFP", False, False, False, []),
    "financial_analyst": ("Financial or investment analyst", "वित्तीय / निवेश विश्लेषक", "2413", "L", ["valuation_investment", "data_analysis", "estimation_forecasting", "quantitative_reasoning"], ["subj_money_credit"], ["env_office"], "SF", False, False, False, []),
    "financial_advisor": ("Financial advisor", "वित्तीय सलाहकार", "2412", "L", ["advising_consulting", "valuation_investment", "relationship_building", "custody_integrity"], ["subj_money_credit"], ["env_office"], "SFC", False, False, False, []),
    "bank_teller": ("Bank teller or cashier", "बैंक कैशियर", "4211", "L", ["cash_handling", "perceptual_accuracy", "custody_integrity", "public_contact"], ["subj_money_credit"], ["env_office"], "S", False, False, False, []),
    "insurance_agent": ("Insurance agent", "बीमा एजेंट", "3321", "L", ["selling", "persuasion", "relationship_building", "explaining_information"], ["subj_money_credit"], ["env_office"], "SC", False, False, False, []),
    "stock_broker": ("Securities broker (for clients)", "शेयर ब्रोकर (ग्राहकों के लिए)", "3311", "L", ["brokering", "market_volatility", "time_pressure", "relationship_building"], ["subj_money_credit"], ["env_office", "env_online"], "SC", False, False, False, []),
    "tax_consultant": ("Tax consultant", "टैक्स सलाहकार", "2411", "N", ["financial_compliance", "textual_interpretation", "advising_consulting", "bookkeeping_accounting"], ["subj_money_credit", "subj_law_documents"], ["env_office"], "SF", False, False, False, []),
    "treasurer": ("Treasurer or finance manager", "कोषाध्यक्ष / फ़ाइनेंस मैनेजर", "1211", "L", ["budgeting_cost_control", "custody_integrity", "organisational_direction", "valuation_investment"], ["subj_money_credit"], ["env_office"], "S", False, False, False, []),
    # --- technology
    "systems_admin": ("Systems or network administrator", "सिस्टम / नेटवर्क एडमिनिस्ट्रेटर", "2522", "K", ["repair_maintenance", "diagnosis_troubleshooting", "computer_use", "irregular_hours"], ["subj_software_digital", "subj_machines_electronics"], ["env_office"], "SF", False, False, False, []),
    "it_support": ("IT support technician", "आईटी सपोर्ट तकनीशियन", "3512", "K", ["diagnosis_troubleshooting", "service_orientation", "explaining_information", "computer_use"], ["subj_machines_electronics"], ["env_office"], "SF", False, False, False, []),
    "cybersecurity": ("Information security specialist", "साइबर सुरक्षा विशेषज्ञ", "2529", "K", ["safety_monitoring", "diagnosis_troubleshooting", "logical_reasoning", "custody_integrity"], ["subj_software_digital", "subj_information_data"], ["env_office", "env_online"], "SF", False, False, False, []),
    "ux_designer": ("Product or UX designer", "प्रोडक्ट / यूएक्स डिज़ाइनर", "2166", "K", ["design_innovation", "visual_art", "research_investigation", "computer_use"], ["subj_software_digital"], ["env_office", "env_online"], "SF", False, False, False, []),
    "it_project_manager": ("IT project manager", "आईटी प्रोजेक्ट मैनेजर", "1330", "K", ["scheduling_coordination", "people_supervision", "cross_unit_coordination", "budgeting_cost_control"], ["subj_software_digital"], ["env_office"], "SF", False, False, False, []),
    "tech_sales": ("Technology sales", "टेक्नोलॉजी सेल्स", "2434", "G", ["selling", "explaining_information", "relationship_building", "negotiation"], ["subj_software_digital"], ["env_office"], "SC", False, False, False, []),
    "electronics_technician": ("Electronics technician", "इलेक्ट्रॉनिक्स तकनीशियन", "7421", "C", ["repair_maintenance", "manual_dexterity", "diagnosis_troubleshooting", "perceptual_accuracy"], ["subj_machines_electronics"], ["env_factory_workshop"], "SFK", True, False, False, []),
    # --- education and learning
    "professor": ("University teacher", "प्रोफ़ेसर", "2310", "Q", ["teaching_instructing", "research_investigation", "written_expression", "public_presentation"], ["subj_scripture_learning"], ["env_institution"], "S", False, False, False, []),
    "tutor": ("Private tutor or coach", "ट्यूटर", "2359", "Q", ["teaching_instructing", "explaining_information", "self_direction"], ["subj_scripture_learning"], ["env_home", "env_online"], "FS", False, False, False, []),
    "school_principal": ("School principal", "प्रधानाचार्य", "1345", "Q", ["organisational_direction", "people_supervision", "public_authority", "conflict_handling"], [], ["env_institution"], "S", False, False, False, []),
    "vocational_trainer": ("Vocational trainer", "व्यावसायिक प्रशिक्षक", "2320", "Q", ["teaching_instructing", "manual_dexterity", "mentoring"], [], ["env_factory_workshop", "env_institution"], "SF", False, False, False, []),
    "librarian": ("Librarian or archivist", "लाइब्रेरियन / अभिलेखपाल", "2622", "Q", ["record_keeping", "perceptual_accuracy", "service_orientation"], ["subj_scripture_learning", "subj_information_data"], ["env_institution"], "S", False, False, False, []),
    # --- law and public administration
    "judge": ("Judge", "न्यायाधीश", "2612", "P", ["adjudication_enforcement", "textual_interpretation", "judgement_decisions", "public_authority"], ["subj_law_documents"], ["env_institution"], "S", False, False, False, []),
    "paralegal": ("Legal clerk or paralegal", "लीगल क्लर्क", "3411", "N", ["record_keeping", "written_expression", "textual_interpretation", "directed_service"], ["subj_law_documents"], ["env_office"], "S", False, False, False, []),
    "tax_officer": ("Tax or customs officer", "कर / सीमा शुल्क अधिकारी", "3352", "P", ["financial_compliance", "adjudication_enforcement", "public_authority", "inspection_quality"], ["subj_money_credit", "subj_law_documents"], ["env_institution", "env_cross_border"], "S", False, False, False, []),
    "diplomat": ("Diplomat", "राजनयिक", "1112", "P", ["representation", "negotiation", "languages_translation", "public_authority"], [], ["env_cross_border", "env_institution"], "S", False, False, False, []),
    "police_constable": ("Police constable", "पुलिस कांस्टेबल", "5412", "P", ["adjudication_enforcement", "physical_danger", "conflict_handling", "directed_service"], ["subj_weapons_arms"], ["env_outdoor"], "S", False, False, False, []),
    "soldier": ("Soldier (other ranks)", "सैनिक", "0310", "P", ["physical_exertion", "physical_danger", "directed_service", "team_collaboration"], ["subj_weapons_arms"], ["env_outdoor", "env_hazardous"], "S", False, False, False, []),
    "security_guard": ("Security guard", "सिक्योरिटी गार्ड", "5414", "N", ["safety_monitoring", "directed_service", "irregular_hours"], [], ["env_outdoor"], "S", False, False, False, []),
    "firefighter": ("Firefighter", "फ़ायरफ़ाइटर", "5411", "P", ["physical_danger", "physical_exertion", "time_pressure", "team_collaboration"], ["subj_fire_fuel_energy"], ["env_hazardous"], "S", False, False, False, []),
    "clerk": ("Office clerk", "ऑफ़िस क्लर्क", "4110", "O", ["record_keeping", "computer_use", "directed_service", "process_compliance"], ["subj_law_documents"], ["env_office"], "S", False, False, False, []),
    "hr_manager": ("Human resources manager", "एचआर मैनेजर", "1212", "N", ["people_supervision", "negotiation", "conflict_handling", "mentoring"], ["subj_people_households"], ["env_office"], "S", False, False, False, []),
    "social_worker": ("Social worker", "सामाजिक कार्यकर्ता", "2635", "R", ["counselling_support", "caring_assisting", "emotional_demand", "conflict_handling"], ["subj_people_households"], ["env_home", "env_institution"], "S", False, False, False, []),
    # --- media, arts and design
    "journalist": ("Journalist or reporter", "पत्रकार", "2642", "J", ["research_investigation", "written_expression", "time_pressure", "public_contact"], ["subj_information_data"], ["env_outdoor", "env_office"], "SF", False, False, False, []),
    "author": ("Author or poet", "लेखक / कवि", "2641", "J", ["literary_composition", "written_expression", "independent_work", "income_irregularity"], [], ["env_home"], "FR", False, False, False, []),
    "editor": ("Editor", "संपादक", "2642", "J", ["written_expression", "perceptual_accuracy", "judgement_decisions"], ["subj_information_data"], ["env_office"], "SF", False, False, False, []),
    "translator": ("Translator or interpreter", "अनुवादक / दुभाषिया", "2643", "N", ["languages_translation", "written_expression", "oral_expression"], [], ["env_home", "env_online"], "SF", False, False, False, []),
    "musician": ("Musician or singer", "संगीतकार / गायक", "2652", "S", ["performance", "sensory_acuity", "memory", "income_irregularity"], ["subj_entertainment_events"], ["env_stage_venue"], "SR", False, False, False, []),
    "dancer": ("Dancer or choreographer", "नर्तक / कोरियोग्राफ़र", "2653", "S", ["performance", "physical_exertion", "memory"], ["subj_entertainment_events"], ["env_stage_venue"], "SR", False, False, False, []),
    "film_director": ("Film or stage director/producer", "फ़िल्म / नाटक निर्देशक-निर्माता", "2654", "J", ["design_innovation", "people_supervision", "organisational_direction", "uncertain_outcomes"], ["subj_entertainment_events"], ["env_stage_venue"], "SRP", False, True, False, []),
    "photographer": ("Photographer or videographer", "फ़ोटोग्राफ़र / वीडियोग्राफ़र", "3431", "S", ["visual_art", "machine_operation", "aesthetic_styling"], ["subj_entertainment_events"], ["env_outdoor", "env_stage_venue"], "SFR", False, False, False, []),
    "graphic_designer": ("Graphic designer", "ग्राफ़िक डिज़ाइनर", "2166", "N", ["visual_art", "design_innovation", "computer_use"], ["subj_software_digital"], ["env_office", "env_online"], "SF", False, False, False, []),
    "fashion_designer": ("Fashion designer", "फ़ैशन डिज़ाइनर", "2163", "C", ["design_innovation", "aesthetic_styling", "visual_art"], ["subj_textiles_clothing"], ["env_factory_workshop"], "SFK", True, False, False, []),
    "interior_designer": ("Interior designer or decorator", "इंटीरियर डिज़ाइनर", "3432", "N", ["aesthetic_styling", "spatial_reasoning", "design_innovation", "negotiation"], ["subj_buildings_materials"], ["env_site"], "SF", False, False, False, []),
    "architect": ("Architect", "आर्किटेक्ट", "2161", "N", ["technical_design", "spatial_reasoning", "design_innovation", "liability_exposure"], ["subj_buildings_materials", "subj_land_property"], ["env_office", "env_site"], "SFP", False, False, False, []),
    "pr_specialist": ("Public relations specialist", "जनसंपर्क विशेषज्ञ", "2432", "J", ["persuasion", "relationship_building", "written_expression", "representation"], ["subj_information_data"], ["env_office"], "SF", False, False, False, []),
    "broadcaster": ("Broadcaster or presenter", "एंकर / प्रस्तुतकर्ता", "2656", "J", ["oral_expression", "public_presentation", "time_pressure"], ["subj_information_data"], ["env_stage_venue"], "SR", False, False, False, []),
    # --- trade
    "shopkeeper": ("Shopkeeper (own shop)", "दुकानदार (अपनी दुकान)", "5221", "G", ["selling", "cash_handling", "logistics_inventory", "public_contact", "profit_responsibility"], [], ["env_retail_market"], "K", True, False, False, []),
    "retail_salesperson": ("Shop salesperson", "दुकान सेल्समैन", "5223", "G", ["selling", "public_contact", "directed_service"], [], ["env_retail_market"], "S", False, False, False, []),
    "purchasing_agent": ("Purchasing agent or buyer", "परचेज़ एजेंट / खरीदार", "3323", "G", ["buying_sourcing", "negotiation", "estimation_forecasting"], [], ["env_office"], "S", False, False, False, []),
    "wholesale_trader": ("Wholesale trader", "थोक व्यापारी", "1420", "G", ["buying_sourcing", "pricing_dealmaking", "logistics_inventory", "negotiation"], [], ["env_retail_market"], "KP", True, True, False, []),
    "trade_broker": ("Commodity or trade broker", "कमोडिटी / व्यापार दलाल", "3324", "G", ["brokering", "negotiation", "market_volatility"], ["subj_food_grain"], ["env_retail_market"], "C", False, False, False, []),
    "ecommerce_seller": ("Online seller", "ऑनलाइन विक्रेता", "5244", "G", ["selling", "marketing_promotion", "logistics_inventory", "computer_use"], ["subj_software_digital"], ["env_online"], "K", True, False, False, []),
    "goldsmith": ("Goldsmith or jeweller (making)", "सुनार / जौहरी (बनाने वाला)", "7313", "C", ["craft_handwork", "manual_dexterity", "custody_integrity", "perceptual_accuracy"], ["subj_precious_metals", "subj_gems_jewellery"], ["env_factory_workshop"], "SFK", True, False, False, []),
    "gem_dealer": ("Gem dealer", "रत्न व्यापारी", "5221", "G", ["buying_sourcing", "selling", "perceptual_accuracy", "custody_integrity"], ["subj_gems_jewellery"], ["env_retail_market"], "KC", True, True, False, []),
    # --- hospitality and food
    "chef": ("Chef or cook", "शेफ़ / रसोइया", "3434", "I", ["food_preparation", "time_pressure", "sensory_acuity", "physical_exertion"], ["subj_food_grain"], ["env_kitchen"], "SF", False, False, False, []),
    "restaurant_owner": ("Restaurant owner", "रेस्टोरेंट मालिक", "1412", "I", ["profit_responsibility", "people_supervision", "service_orientation", "logistics_inventory"], ["subj_food_grain"], ["env_kitchen", "env_retail_market"], "KP", True, True, False, []),
    "hotel_manager": ("Hotel manager", "होटल मैनेजर", "1411", "I", ["service_orientation", "people_supervision", "scheduling_coordination", "conflict_handling"], ["subj_travel_movement"], ["env_office"], "SP", False, False, False, []),
    "tour_guide": ("Tour guide", "टूर गाइड", "5113", "N", ["explaining_information", "public_contact", "languages_translation", "physical_exertion"], ["subj_travel_movement"], ["env_outdoor", "env_cross_border"], "SF", False, False, False, []),
    "baker_confectioner": ("Baker or sweet maker", "बेकर / हलवाई", "7512", "C", ["food_preparation", "craft_handwork", "irregular_hours"], ["subj_food_grain", "subj_dairy_livestock"], ["env_kitchen"], "SK", True, False, False, []),
    # --- crafts and skilled trades
    "tailor": ("Tailor", "दर्ज़ी", "7531", "C", ["craft_handwork", "manual_dexterity", "service_orientation"], ["subj_textiles_clothing"], ["env_factory_workshop"], "SFK", True, False, False, []),
    "weaver": ("Weaver", "बुनकर", "7318", "C", ["craft_handwork", "manual_dexterity", "endurance_persistence"], ["subj_textiles_clothing"], ["env_factory_workshop", "env_home"], "SK", True, False, False, []),
    "carpenter": ("Carpenter", "बढ़ई", "7115", "F", ["construction_fabrication", "manual_dexterity", "spatial_reasoning"], ["subj_wood_timber"], ["env_site", "env_factory_workshop"], "SF", False, False, False, []),
    "metalworker": ("Blacksmith or metalworker", "लोहार / धातुकर्मी", "7221", "C", ["construction_fabrication", "physical_exertion", "physical_danger"], ["subj_metals_iron", "subj_fire_fuel_energy"], ["env_factory_workshop", "env_hazardous"], "SFK", True, False, False, []),
    "electrician": ("Electrician", "इलेक्ट्रीशियन", "7411", "F", ["repair_maintenance", "physical_danger", "diagnosis_troubleshooting"], ["subj_machines_electronics", "subj_fire_fuel_energy"], ["env_site"], "SF", False, False, False, []),
    "mechanic": ("Vehicle or machine mechanic", "मैकेनिक", "7231", "C", ["repair_maintenance", "diagnosis_troubleshooting", "manual_dexterity", "physical_exertion"], ["subj_vehicles", "subj_machines_electronics"], ["env_factory_workshop"], "SFK", True, False, False, []),
    "mason": ("Mason or bricklayer", "राजमिस्त्री", "7112", "F", ["construction_fabrication", "physical_exertion", "directed_service"], ["subj_buildings_materials"], ["env_site", "env_outdoor"], "SF", False, False, False, []),
    "potter_artisan": ("Potter or handicraft artisan", "कुम्हार / हस्तशिल्पी", "7314", "C", ["craft_handwork", "manual_dexterity", "visual_art"], [], ["env_factory_workshop"], "FK", True, False, False, []),
    "barber_beautician": ("Barber, hairdresser or beautician", "नाई / ब्यूटीशियन", "5141", "T", ["aesthetic_styling", "manual_dexterity", "public_contact", "service_orientation"], ["subj_perfume_cosmetics", "subj_human_body_health"], ["env_retail_market"], "SFK", False, False, False, []),
    "laundry_worker": ("Laundry or dry-cleaning worker", "धोबी / ड्राई-क्लीनर", "9121", "T", ["physical_exertion", "service_orientation", "process_compliance"], ["subj_textiles_clothing", "subj_water_marine"], ["env_factory_workshop"], "SK", False, False, False, []),
    "butcher": ("Butcher or meat processor", "कसाई / मांस प्रसंस्करण", "7511", "C", ["food_preparation", "physical_exertion", "manual_dexterity"], ["subj_dairy_livestock", "subj_food_grain"], ["env_factory_workshop"], "SK", True, False, False, []),
    "machine_operator": ("Factory machine operator", "फ़ैक्टरी मशीन ऑपरेटर", "8100", "C", ["machine_operation", "directed_service", "sustained_attention", "physical_danger"], ["subj_machines_electronics"], ["env_factory_workshop"], "S", False, False, False, []),
    "labourer": ("General labourer (loading, carrying)", "मज़दूर (लादना, ढोना)", "9333", "H", ["physical_exertion", "endurance_persistence", "directed_service"], ["subj_travel_movement"], ["env_site", "env_outdoor"], "S", False, False, False, []),
    "domestic_worker": ("Domestic worker", "घरेलू कामगार", "9111", "U", ["service_orientation", "directed_service", "physical_exertion"], ["subj_people_households"], ["env_home"], "S", False, False, False, []),
    "childcare_worker": ("Childcare worker", "बाल देखभाल कर्मी", "5311", "Q", ["caring_assisting", "teaching_instructing", "emotional_demand"], ["subj_people_households"], ["env_home", "env_institution"], "SF", False, False, False, []),
    "elder_care_worker": ("Personal or elder care worker", "बुज़ुर्ग देखभाल कर्मी", "5322", "R", ["caring_assisting", "physical_exertion", "emotional_demand"], ["subj_human_body_health", "subj_people_households"], ["env_home"], "SF", False, False, False, []),
    # --- engineering and construction
    "civil_engineer": ("Civil engineer", "सिविल इंजीनियर", "2142", "N", ["technical_design", "estimation_forecasting", "inspection_quality", "liability_exposure"], ["subj_buildings_materials", "subj_land_property"], ["env_site", "env_office"], "SFP", False, False, False, []),
    "electrical_engineer": ("Electrical or electronics engineer", "इलेक्ट्रिकल / इलेक्ट्रॉनिक्स इंजीनियर", "2151", "N", ["technical_design", "quantitative_reasoning", "diagnosis_troubleshooting"], ["subj_machines_electronics", "subj_fire_fuel_energy"], ["env_office", "env_site"], "SF", False, False, False, []),
    "chemical_engineer": ("Chemical engineer", "केमिकल इंजीनियर", "2145", "N", ["technical_design", "materials_processing", "safety_monitoring", "quantitative_reasoning"], ["subj_chemicals"], ["env_factory_workshop", "env_laboratory"], "SF", False, False, False, []),
    "property_developer": ("Property developer", "प्रॉपर्टी डेवलपर", "1323", "M", ["profit_responsibility", "negotiation", "budgeting_cost_control", "organisational_direction"], ["subj_land_property", "subj_buildings_materials"], ["env_site"], "J", False, True, False, []),
    "surveyor": ("Land surveyor", "भूमि सर्वेक्षक", "2165", "N", ["estimation_forecasting", "spatial_reasoning", "perceptual_accuracy"], ["subj_land_property"], ["env_outdoor", "env_site"], "SF", False, False, False, []),
    # --- transport
    "driver": ("Driver (car, bus or truck)", "ड्राइवर", "8322", "H", ["vehicle_operation", "sustained_attention", "directed_service", "irregular_hours"], ["subj_vehicles", "subj_travel_movement"], ["env_vehicle"], "SK", False, False, False, []),
    "warehouse_worker": ("Warehouse or stores worker", "गोदाम कर्मी", "4321", "H", ["logistics_inventory", "record_keeping", "physical_exertion"], [], ["env_factory_workshop"], "S", False, False, False, []),
    "courier": ("Courier or delivery worker", "कूरियर / डिलीवरी कर्मी", "9621", "H", ["physical_exertion", "time_pressure", "directed_service"], ["subj_travel_movement"], ["env_outdoor", "env_vehicle"], "SC", False, False, False, []),
    "sailor_fisher": ("Fisher or deck crew", "मछुआरा / नाविक", "6222", "A", ["physical_exertion", "physical_danger", "uncertain_outcomes"], ["subj_water_marine"], ["env_water", "env_outdoor"], "SK", True, False, False, []),
    # --- agriculture
    "dairy_farmer": ("Dairy or livestock farmer", "डेयरी / पशुपालक", "6121", "A", ["caring_assisting", "physical_exertion", "endurance_persistence"], ["subj_dairy_livestock"], ["env_farm_rural"], "SKJ", True, True, False, []),
    "horticulturist": ("Gardener or horticulturist", "माली / बागवान", "6113", "A", ["physical_exertion", "aesthetic_styling", "endurance_persistence"], ["subj_crops_farming"], ["env_outdoor", "env_farm_rural"], "SFK", True, False, False, []),
    "agronomist": ("Agricultural scientist or adviser", "कृषि वैज्ञानिक / सलाहकार", "2132", "N", ["research_investigation", "advising_consulting", "data_analysis"], ["subj_crops_farming"], ["env_farm_rural", "env_laboratory"], "SF", False, False, False, []),
    "forestry_worker": ("Forestry worker", "वन कर्मी", "6210", "A", ["physical_exertion", "physical_danger", "endurance_persistence"], ["subj_wood_timber"], ["env_outdoor"], "S", False, False, False, []),
    "aquaculture": ("Fish or aquaculture farmer", "मछली पालक", "6221", "A", ["caring_assisting", "estimation_forecasting", "uncertain_outcomes"], ["subj_water_marine", "subj_food_grain"], ["env_water", "env_farm_rural"], "KJ", True, True, False, []),
    # --- mining and energy
    "miner": ("Miner or quarry worker", "खनिक / खदान मज़दूर", "8111", "B", ["physical_exertion", "physical_danger", "machine_operation", "directed_service"], ["subj_minerals_mining"], ["env_hazardous", "env_site"], "S", False, False, False, []),
    "mining_engineer": ("Mining engineer or geologist", "खनन इंजीनियर / भूविज्ञानी", "2146", "N", ["technical_design", "research_investigation", "safety_monitoring"], ["subj_minerals_mining"], ["env_site", "env_office"], "SF", False, False, False, []),
    # --- science
    "chemist": ("Chemist", "रसायनज्ञ", "2113", "N", ["research_investigation", "materials_processing", "quantitative_reasoning"], ["subj_chemicals"], ["env_laboratory"], "S", False, False, False, []),
    "statistician": ("Statistician or actuary", "सांख्यिकीविद् / एक्चुअरी", "2120", "N", ["quantitative_reasoning", "data_analysis", "estimation_forecasting"], ["subj_information_data"], ["env_office"], "SF", False, False, False, []),
    "biologist": ("Biologist", "जीवविज्ञानी", "2131", "N", ["research_investigation", "inspection_quality", "data_analysis"], ["subj_animals", "subj_crops_farming"], ["env_laboratory", "env_outdoor"], "S", False, False, False, []),
    "veterinarian": ("Veterinarian", "पशु चिकित्सक", "2250", "R", ["diagnosis_troubleshooting", "caring_assisting", "manual_dexterity"], ["subj_animals", "subj_dairy_livestock", "subj_medicines"], ["env_clinical", "env_farm_rural"], "SF", False, False, False, []),
    # --- religion, spiritual, divination
    "astrologer": ("Astrologer", "ज्योतिषी", "5161", "T", ["advising_consulting", "textual_interpretation", "quantitative_reasoning", "counselling_support"], ["subj_astrology_divination"], ["env_home", "env_online"], "F", False, False, False, []),
    "yoga_teacher": ("Yoga or meditation teacher", "योग / ध्यान शिक्षक", "3423", "S", ["teaching_instructing", "physical_exertion", "counselling_support"], ["subj_human_body_health", "subj_religious_rites"], ["env_stage_venue", "env_online"], "SF", False, False, False, []),
    "temple_administrator": ("Temple or trust administrator", "मंदिर / ट्रस्ट प्रबंधक", "1439", "T", ["organisational_direction", "custody_integrity", "budgeting_cost_control"], ["subj_religious_rites", "subj_money_credit"], ["env_institution"], "S", False, False, False, []),
    # --- sport and fitness
    "sports_coach": ("Sports coach", "खेल कोच", "3422", "S", ["teaching_instructing", "mentoring", "people_supervision"], ["subj_human_body_health"], ["env_stage_venue", "env_outdoor"], "SF", False, False, False, []),
    "fitness_trainer": ("Fitness trainer", "फ़िटनेस ट्रेनर", "3423", "S", ["teaching_instructing", "physical_exertion", "service_orientation"], ["subj_human_body_health"], ["env_stage_venue"], "SF", False, False, False, []),
    # --- management and enterprise
    "entrepreneur_employer": ("Business owner employing others", "व्यवसाय मालिक (कर्मचारियों के साथ)", "1420", "G", ["organisational_direction", "profit_responsibility", "people_supervision", "uncertain_outcomes"], [], ["env_office"], "KPJ", True, True, False, []),
    "management_consultant": ("Management consultant", "मैनेजमेंट सलाहकार", "2421", "N", ["advising_consulting", "data_analysis", "explaining_information", "persuasion"], [], ["env_office", "env_cross_border"], "SFP", False, False, False, []),
    "project_manager": ("Project manager", "प्रोजेक्ट मैनेजर", "1219", "N", ["scheduling_coordination", "cross_unit_coordination", "budgeting_cost_control", "time_pressure"], [], ["env_office", "env_site"], "SF", False, False, False, []),
    "ngo_manager": ("Non-profit manager", "एनजीओ प्रबंधक", "1439", "T", ["organisational_direction", "relationship_building", "representation", "budgeting_cost_control"], ["subj_people_households"], ["env_office"], "S", False, False, False, []),
}

AUDIT_P4 = {
    "state_service": {"was": "mixture: an employer sector (government) plus an authority role", "kind": ["industry", "context"], "now": ["public_authority", "env_institution", "industry P"]},
    "trade": {"was": "mixture: an activity (buy, sell, broker) used as an industry", "kind": ["activity", "industry"], "now": ["selling", "buying_sourcing", "brokering", "pricing_dealmaking", "industry G"]},
    "agriculture": {"was": "industry and subject (crops, cattle, water products)", "kind": ["industry", "subject"], "now": ["subj_crops_farming", "subj_dairy_livestock", "subj_water_marine", "env_farm_rural", "industry A"]},
    "learning": {"was": "mixture: an ability (learning), an activity (teaching), and a domain (religion)", "kind": ["ability", "activity", "subject"], "now": ["learning_agility", "teaching_instructing", "textual_interpretation", "recitation_ceremony", "subj_scripture_learning", "subj_religious_rites"]},
    "arts": {"was": "mixture: visual art, performance, poetry and craft in one", "kind": ["activity"], "now": ["visual_art", "performance", "literary_composition", "craft_handwork"]},
    "metals_weapons": {"was": "mixture: materials (metal, fire), a subject (weapons) and a risk (daring)", "kind": ["subject", "context"], "now": ["subj_metals_iron", "subj_weapons_arms", "subj_fire_fuel_energy", "physical_danger", "command_forces"]},
    "medicine": {"was": "industry and subject; said nothing about the function (doctor vs nurse vs sales)", "kind": ["industry", "subject"], "now": ["subj_medicines", "subj_human_body_health", "industry R"]},
    "luxury": {"was": "subject (gems, perfumes, clothes, silver)", "kind": ["subject"], "now": ["subj_gems_jewellery", "subj_perfume_cosmetics", "subj_textiles_clothing", "subj_precious_metals", "aesthetic_styling"]},
    "manual_work": {"was": "mixture: a demand (strength) and an arrangement (working under orders)", "kind": ["context", "arrangement"], "now": ["physical_exertion", "endurance_persistence", "directed_service", "craft_handwork"]},
    "writing_speech": {"was": "mixture: two abilities (writing, speaking) and an activity (accounts)", "kind": ["ability", "activity"], "now": ["written_expression", "oral_expression", "bookkeeping_accounting", "record_keeping", "recitation_ceremony"]},
    "mines": {"was": "industry and subject", "kind": ["industry", "subject"], "now": ["subj_minerals_mining", "industry B"]},
    "foreign": {"was": "environment", "kind": ["context"], "now": ["env_cross_border", "languages_translation"]},
    "science": {"was": "mixture: an activity (research) and abilities (calculation)", "kind": ["activity", "ability"], "now": ["research_investigation", "quantitative_reasoning", "data_analysis", "logical_reasoning"]},
    "technology": {"was": "mixture: an industry (IT) and an activity (building systems)", "kind": ["industry", "activity"], "now": ["software_development", "computer_use", "technical_design", "subj_software_digital", "industry K"]},
    "leadership": {"was": "characteristic (a real one)", "kind": ["activity"], "now": ["people_supervision", "organisational_direction", "representation", "mentoring"]},
    "organising": {"was": "characteristic (a real one, but broad)", "kind": ["activity"], "now": ["scheduling_coordination", "process_compliance", "logistics_inventory", "record_keeping"]},
    "care": {"was": "characteristic (activity)", "kind": ["activity"], "now": ["caring_assisting", "counselling_support", "service_orientation"]},
    "land_property": {"was": "subject and industry", "kind": ["subject", "industry"], "now": ["subj_land_property", "subj_buildings_materials", "industry M"]},
}


def build() -> dict:
    chars = {}
    for k, (axis, kind, label, d, refs) in C.items():
        assert axis in AXES, k
        chars[k] = {"axis": axis, "kind": kind, "label": label, "definition": d, "refs": refs}
    subs = {k: {"axis": "subject", "kind": "subject", "label": l, "definition": d} for k, (l, d) in SUBJECTS.items()}
    occ = {}
    for k, (en, hi, isco, isic, core, subj, env, ways, goods, cap, never, al) in OCC.items():
        assert len(set(core)) == len(core), k
        bad = [c for c in core + env if c not in chars] + [s for s in subj if s not in subs]
        assert not bad, (k, bad)
        assert isic in INDUSTRIES, k
        occ[k] = {"en": en, "hi": hi, "isco08": isco, "isic5": isic, "industry": INDUSTRIES[isic],
                  "core": core, "subjects": subj, "environments": env, "traits": core + subj + env,
                  "function": chars[core[0]]["label"], "environment": env[0] if env else None,
                  "ways": [W[c] for c in ways], "goods": goods, "capital_heavy": cap, "never": never, "aliases": al,
                  "mapping_layer": "occupational description (ours, astrology-free): occupation -> characteristics, subjects, environments"}
    return {"version": VERSION,
            "note": ("Occupational ontology written without astrology (audit part 5). Characteristics follow O*NET (content "
                     "model, database 31.1), ESCO transversal skills, ISCO-08 / NCO-2015 skill levels and ILO ICSE-18; "
                     "industries are ISIC Rev. 5 sections. Astrological evidence is in rules/work_evidence.json."),
            "axes": AXES, "characteristics": chars, "subjects": subs, "industries": INDUSTRIES, "occupations": occ,
            "audit_part4": AUDIT_P4}


if __name__ == "__main__":
    O = build()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(O, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"wrote {OUT}: {len(O['characteristics'])} characteristics on {len(O['axes'])} axes, {len(O['subjects'])} subjects, "
          f"{len(O['industries'])} industries, {len(O['occupations'])} occupations")
