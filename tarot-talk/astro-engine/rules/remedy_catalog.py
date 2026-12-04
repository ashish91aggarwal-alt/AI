"""
REMEDY CATALOG: every life dimension x every planet, graded by evidence.

Why: a client's problem is touched by everything they are and do (name, thoughts, speech,
habits, food, money, things they own, home, clothes, people, giving, worship, desires ...).
Classical texts give each planet a signification in most of these; research gives evidence
for many real-world habits. This file joins both and grades every entry so the ranking is
honest: what is shown to work in studies comes before what tradition says.

Evidence tiers (weight used in ranking)
  A 1.00  randomised trials or meta-analyses show the OUTCOME improves
  S 0.90  standard professional practice (medicine, law, accounting); not an astrology claim
  B 0.75  real research on a close mechanism, or strong observational data (not proof of outcome)
  C 0.50  prescribed in a classical text (BPHS, Phaladeepika); no outcome research
  D 0.30  later or folk tradition (Lal Kitab, popular practice); no outcome research
An entry with both research and classical backing gets its best tier + 0.05.

Direction (which planets an entry is for)
  strengthen  only for a weak helpful planet (wearing its colour, keeping its metal, its gem)
  calm        only for a planet pressing on the area (giving away its items, its fast)
  both        good conduct for that planet whatever its state (always safe)
Gems are NOT here: they stay behind the gem gate in domain_model.

Build: python3 rules/remedy_catalog.py  ->  rules/remedy_catalog.json
"""
from __future__ import annotations

import hashlib
import json
import os

TIER_W = {"A": 1.0, "S": 0.9, "B": 0.75, "C": 0.5, "P": 0.45, "D": 0.3}
TIER_ORDER = "ASBCPD"                                # ranking is lexicographic in this order
COST_W = {0: 1.0, 1: 0.9, 2: 0.7, 3: 0.4}          # free, small, medium, costly

# ---------------------------------------------------------------- evidence registry
# every research claim here was checked against the paper or its abstract (Dec 2026)
EVIDENCE = {
    "implementation_intentions": dict(tier="A", claim="If-then plans ('if it is 7 am, then I ...') raise goal attainment; meta-analysis of 94 tests, d = 0.65",
        cite="Gollwitzer & Sheeran 2006, Advances in Experimental Social Psychology 38", url="https://kops.uni-konstanz.de/entities/publication/2e749bfb-8533-437c-8203-7e788c910c5f"),
    "commitment_savings": dict(tier="A", claim="Being OFFERED a locked savings account (28% took it) raised average savings balances by 81 percentage points vs control after 12 months (Philippines, randomised)",
        cite="Ashraf, Karlan & Yin 2006, Quarterly Journal of Economics 121(2)", url="https://isps.yale.edu/research/publications/isps06-009"),
    "earmarking": dict(tier="A", claim="Splitting cash savings into labelled envelopes raised savings among Indian construction workers (field experiment)",
        cite="Soman & Cheema 2011, Journal of Marketing Research", url="https://www.russellsage.org/sites/default/files/u137/jmr-C-s014-s021-online.pdf"),
    "save_more_tomorrow": dict(tier="B", claim="At one US firm, offering pre-commitment of future raises lifted average saving from 4.4% to 10.6% of income (causal quality rated low)",
        cite="Thaler & Benartzi 2004, Journal of Political Economy 112(S1)", url="https://clear.dol.gov/study/save-more-tomorrow%E2%84%A2-using-behavioral-economics-increase-employee-saving-thaler-benartzi-2004"),
    "debt_small_wins": dict(tier="B", claim="Among ~6,000 debt-settlement clients, closing small accounts early was associated with clearing all debt (observational, not proof). Paying the highest rate first costs the least interest.",
        cite="Gal & McShane 2012, Journal of Marketing Research; Kellogg summary", url="https://www.kellogg.northwestern.edu/news_articles/2012/snowball-approach.aspx"),
    "financial_education": dict(tier="A", claim="Financial education improves knowledge (~0.2 SD) and money behaviour (~0.1 SD); 76 RCTs, 160,000 people",
        cite="Kaiser, Lusardi, Menkhoff & Urban 2022, Journal of Financial Economics 145(2)", url="https://www.nber.org/papers/w27057"),
    "prosocial_spending": dict(tier="A", claim="Spending even small sums on others raised the giver's happiness more than spending on oneself (randomised)",
        cite="Dunn, Aknin & Norton 2008, Science 319", url="https://www.gsb.stanford.edu/insights/spending-happiness"),
    "rhythmic_chanting": dict(tier="B", claim="Reciting a mantra or the rosary slowed breathing to ~6 a minute and raised baroreflex sensitivity (23 adults)",
        cite="Bernardi et al. 2001, BMJ 323", url="https://pubmed.ncbi.nlm.nih.gov/11751348/"),
    "meditation": dict(tier="A", claim="Mindfulness programmes gave small-to-moderate drops in anxiety, depression and pain; evidence for mantra-meditation programmes was insufficient",
        cite="Goyal et al. 2014, JAMA Internal Medicine 174(3)", url="https://pubmed.ncbi.nlm.nih.gov/24395196/"),
    "exercise_mood": dict(tier="A", claim="Walking or jogging, yoga and strength training reduced depressive symptoms in 218 trials; confidence varied; a complement to, not a replacement for, treatment",
        cite="Noetel et al. 2024, BMJ 384:e075847", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC10870815/"),
    "nature_120": dict(tier="B", claim="People with 120+ minutes a week in nature more often reported good health and wellbeing (20,000 people; correlational)",
        cite="White et al. 2019, Scientific Reports 9:7730", url="https://ore.exeter.ac.uk/repository/handle/10871/37706?show=full"),
    "ritual_anxiety": dict(tier="A", claim="Performing a ritual before a stressful task lowered anxiety and improved performance (series of experiments)",
        cite="Brooks et al. 2016, Organizational Behavior and Human Decision Processes 137", url="https://econpapers.repec.org/RePEc:eee:jobhdp:v:137:y:2016:i:c:p:71-85"),
    "community_worship": dict(tier="B", claim="US female nurses attending services more than weekly had 33% lower mortality than never-attenders over 16 years (observational; not proof that worship extends life)",
        cite="Li, Stampfer, Williams & VanderWeele 2016, JAMA Internal Medicine 176(6)", url="https://pubmed.ncbi.nlm.nih.gov/27183175/"),
    "declutter": dict(tier="B", claim="Women who described their homes as cluttered had flatter daily cortisol and more low mood (60 spouses; correlational)",
        cite="Saxbe & Repetti 2010, Personality and Social Psychology Bulletin 36(1)", url="https://pubmed.ncbi.nlm.nih.gov/19934011/"),
    "gratitude": dict(tier="A", claim="Expressing gratitude gave a small rise in subjective wellbeing vs neutral comparison groups (25 RCTs, g = 0.22)",
        cite="Expressed gratitude meta-analysis 2023, Int J Applied Positive Psychology 8; Davis et al. 2016", url="https://link.springer.com/10.1007/s41042-023-00086-6"),
    "sleep_regularity": dict(tier="B", claim="Regular sleep-wake timing predicted lower mortality more strongly than sleep length (UK Biobank, 60,977 people)",
        cite="Windred et al. 2023, SLEEP", url="https://www.ukbiobank.ac.uk/publications/sleep-regularity-is-a-stronger-predictor-of-mortality-risk-than-sleep-duration-a-prospective-cohort-study/"),
    "relationship_education": dict(tier="A", claim="Couple and relationship education improves relationship quality (d ~0.3) and communication (d ~0.45); 117 studies",
        cite="Hawkins et al. 2008, Journal of Consulting and Clinical Psychology 76(5)", url="https://pubmed.ncbi.nlm.nih.gov/18837590/"),
    "study_methods": dict(tier="A", claim="Self-testing and spaced practice have the highest utility of 10 study methods; rereading and highlighting do not",
        cite="Dunlosky et al. 2013, Psychological Science in the Public Interest 14(1)", url="https://scholars.duke.edu/publication/954654"),
    "job_search": dict(tier="A", claim="Job-search programmes raised the odds of getting a job 2.67 times; best with skills, self-presentation and goal setting (47 studies)",
        cite="Liu, Huang & Wang 2014, Psychological Bulletin 140(4)", url="https://research.monash.edu/en/publications/effectiveness-of-job-search-interventions-a-meta-analytic-review/"),
    "social_media_limit": dict(tier="A", claim="Limiting social media to ~30 minutes a day for 3 weeks reduced loneliness and depression (143 students, randomised)",
        cite="Hunt et al. 2018, Journal of Social and Clinical Psychology", url="https://penntoday.upenn.edu/news/social-media-use-increases-depression-and-loneliness"),
    "enclothed": dict(tier="B", claim="Clothes can shift how the wearer thinks and acts; the first lab-coat study failed to replicate, later studies hold up",
        cite="Horton, Adam & Galinsky 2023, Personality and Social Psychology Bulletin 51(2)", url="https://researchportal.bath.ac.uk/en/publications/evaluating-the-evidence-for-enclothed-cognition-z-curve-and-meta-/"),
    "practical_advice": dict(tier="P", claim="Common-sense practical advice; not studied as such", cite="practical advice", url=""),
    # standard practice (not astrology claims, not trials)
    "medical_care": dict(tier="S", claim="Diagnosis and treatment by a qualified doctor", cite="standard of care", url=""),
    "legal_counsel": dict(tier="S", claim="Advice from a qualified lawyer; keep documents", cite="standard professional practice", url=""),
    "accounting": dict(tier="S", claim="Written records, written contracts, separate accounts", cite="standard professional practice", url=""),
    "counselling": dict(tier="S", claim="Professional counselling or therapy for persistent distress", cite="standard of care", url=""),
    "due_diligence": dict(tier="S", claim="Title check, inspection, comparing options before a big purchase", cite="standard professional practice", url=""),
    # classical and tradition
    "bphs84": dict(tier="C", claim="Graha shanti: Vedic mantra japa counts, samidh woods, dakshina for a troubling planet", cite="BPHS ch. 84", url=""),
    "bphs_karaka": dict(tier="C", claim="Planet significations (people, things, places, colours, directions)", cite="BPHS ch. 3 and 32", url=""),
    "dharma_texts": dict(tier="C", claim="Conduct taught in classical dharma and jyotish texts (truth, service, respect for elders)", cite="BPHS 84 intro; Phaladeepika 26", url=""),
    "lal_kitab": dict(tier="D", claim="Lal Kitab upaay (folk tradition, 1939-52)", cite="Lal Kitab", url=""),
    "tradition": dict(tier="D", claim="Popular devotional or folk practice (planet-day offerings, stotras linked to planets)", cite="tradition", url=""),
    "vastu": dict(tier="D", claim="Vastu direction rules (tradition)", cite="Vastu tradition; BPHS 3 directions", url=""),
}

# which kind of outcome each research or professional source actually measured; when an entry is
# used for a different kind of problem, its research counts only as a related mechanism (tier B)
OUTCOMES = {
    "implementation_intentions": "*", "commitment_savings": "money", "earmarking": "money", "save_more_tomorrow": "money",
    "debt_small_wins": "money", "financial_education": "money", "accounting": "money work home",
    "prosocial_spending": "health mind_learning relations", "rhythmic_chanting": "health", "meditation": "health mind_learning",
    "exercise_mood": "health mind_learning", "nature_120": "health mind_learning", "ritual_anxiety": "work health mind_learning",
    "community_worship": "health relations", "declutter": "health home", "gratitude": "health relations mind_learning",
    "sleep_regularity": "health mind_learning", "relationship_education": "relations", "study_methods": "mind_learning work",
    "job_search": "work money", "social_media_limit": "health mind_learning relations", "enclothed": "work",
    "medical_care": "health relations", "legal_counsel": "work home money relations", "counselling": "health relations",
    "due_diligence": "home money",
}
for _k, _o in OUTCOMES.items():
    EVIDENCE[_k]["outcomes"] = _o

# ---------------------------------------------------------------- the 20 life dimensions
DIMENSIONS = [
    ("name", "Name and identity", "नाम और पहचान"),
    ("thoughts", "Thoughts and beliefs", "विचार"),
    ("speech", "Speech", "वाणी"),
    ("conduct", "Actions and conduct", "आचरण"),
    ("habits", "Daily habits and routine", "दिनचर्या"),
    ("body", "Body and health care", "शरीर"),
    ("food", "What you eat and consume", "भोजन और उपभोग"),
    ("giving", "What you give", "दान और सेवा"),
    ("money", "How you handle money", "धन व्यवहार"),
    ("assets", "Things you own and keep", "वस्तुएँ और संपत्ति"),
    ("space", "Home and the space you take", "घर और स्थान"),
    ("clothing", "What you wear", "पहनावा"),
    ("people", "People in your life", "रिश्ते"),
    ("nature", "Animals, plants and nature", "प्रकृति और जीव"),
    ("worship", "Worship and inner practice", "उपासना"),
    ("time", "Timing: days and hours", "समय"),
    ("desires", "Desires and goals", "इच्छाएँ और लक्ष्य"),
    ("digital", "Phone, screens and media", "मोबाइल और मीडिया"),
    ("work", "Work and profession", "काम"),
    ("learning", "Learning", "सीखना"),
]
DIM_KEYS = [d[0] for d in DIMENSIONS]


def E(planet, dim, direction, text, how="", ev=("bphs_karaka",), cost=0, safety=""):
    return dict(planet=planet, dim=dim, direction=direction, text=text, how=how, evidence=list(ev),
                cost=cost, safety=safety)


# ---------------------------------------------------------------- planet x dimension
# text = what to do, written for the client; ev = evidence keys (first = main basis)
R = []
add = R.append

# ----- Sun: self, father, authority, vitality, recognition
for e in [
    E("Sun", "name", "both", "Keep your name and signature consistent and honourable; never let your name be used for anything dishonest", ev=("dharma_texts",)),
    E("Sun", "thoughts", "both", "Build confidence from facts and work done, not from others' approval; drop ego battles", ev=("dharma_texts",)),
    E("Sun", "speech", "both", "Speak briefly, truthfully, with facts first; no boasting, no talking down", ev=("dharma_texts",)),
    E("Sun", "conduct", "both", "Keep every promise; follow rules and pay government dues on time", ev=("dharma_texts",)),
    E("Sun", "habits", "both", "Wake before sunrise and get morning daylight; same wake time every day", "daily", ev=("sleep_regularity", "bphs_karaka")),
    E("Sun", "body", "both", "Age-appropriate check-ups as your doctor advises; a daily walk", "", ev=("medical_care",)),
    E("Sun", "food", "calm", "Avoid eating in anger or haste; keep wheat and jaggery for giving on Sundays", ev=("lal_kitab",)),
    E("Sun", "giving", "calm", "Give wheat, jaggery or a copper item on Sundays, small and affordable", "Sunday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Sun", "money", "both", "Keep tax, government and official papers in order; no shortcuts with authorities", ev=("accounting",)),
    E("Sun", "assets", "strengthen", "Keep a clean copper kalash for worship (tradition)", ev=("tradition",), cost=1),
    E("Sun", "space", "both", "Keep the east of your home open, clean and well lit", ev=("vastu",)),
    E("Sun", "clothing", "strengthen", "Wear saffron, orange or copper tones for important meetings", ev=("bphs_karaka", "enclothed"), cost=1),
    E("Sun", "people", "both", "Respect and serve your father or father figures; take their blessing; be fair with bosses", ev=("bphs_karaka", "dharma_texts")),
    E("Sun", "nature", "both", "Offer water to the rising Sun (Surya arghya) without looking at the Sun", "sunrise", ev=("bphs84", "ritual_anxiety")),
    E("Sun", "worship", "both", "Aditya Hridayam or Gayatri at sunrise", "daily or Sunday", ev=("tradition", "ritual_anxiety")),
    E("Sun", "time", "both", "Do important work in the morning hours; never delay legal, medical or money deadlines for a good day", ev=("tradition",)),
    E("Sun", "desires", "both", "Seek respect through service and results, not titles", ev=("dharma_texts",)),
    E("Sun", "digital", "both", "No public arguments online; post only what you would sign your name to", ev=("dharma_texts",)),
    E("Sun", "work", "both", "Take ownership of one visible responsibility and deliver it fully", ev=("job_search", "dharma_texts")),
    E("Sun", "learning", "both", "Learn leadership and public speaking in a structured course", ev=("job_search",), cost=1),
]: add(e)

# ----- Moon: mind, mother, sleep, water, public
for e in [
    E("Moon", "name", "both", "Use your name with warmth; let people feel cared for when they hear it", ev=("dharma_texts",)),
    E("Moon", "thoughts", "both", "Name your feelings before acting on them; write worries down at night", ev=("meditation",)),
    E("Moon", "speech", "both", "Soft, kind words at home; no hurtful sarcasm", ev=("dharma_texts",)),
    E("Moon", "conduct", "both", "Care for those who depend on you; keep your word to your mother", ev=("dharma_texts",)),
    E("Moon", "habits", "both", "Fixed sleep and wake times; no screens in the last hour before sleep", "daily", ev=("sleep_regularity", "social_media_limit")),
    E("Moon", "body", "both", "Drink enough water; rest when tired; see a doctor for sleep or mood trouble that lasts", ev=("medical_care", "sleep_regularity")),
    E("Moon", "food", "both", "Light, regular meals; milk, rice and water; avoid alcohol", ev=("bphs_karaka", "tradition")),
    E("Moon", "giving", "calm", "Give rice, milk, white cloth or water to those in need on Mondays", "Monday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Moon", "money", "both", "Keep an emergency fund of a few months' expenses in a separate, labelled account", ev=("earmarking", "commitment_savings")),
    E("Moon", "assets", "strengthen", "Keep a small silver item, clean (tradition)", ev=("tradition",), cost=2),
    E("Moon", "space", "both", "Keep the north-west airy; any water pot at home clean and covered", ev=("vastu",)),
    E("Moon", "clothing", "strengthen", "Wear white or pearl tones on Mondays", ev=("bphs_karaka", "enclothed")),
    E("Moon", "people", "both", "Spend time with your mother or mother figures; touch her feet, take her blessing", ev=("bphs_karaka", "dharma_texts")),
    E("Moon", "nature", "both", "Time near water or greenery, two hours a week in total", "weekly", ev=("nature_120",)),
    E("Moon", "worship", "both", "Shiva puja or Om Namah Shivaya with slow breathing on Mondays", "Monday", ev=("tradition", "rhythmic_chanting")),
    E("Moon", "time", "both", "Make emotional or family decisions after a night's sleep, not late at night", ev=("sleep_regularity",)),
    E("Moon", "desires", "both", "Want security, not certainty; plan for what you can control", ev=("dharma_texts",)),
    E("Moon", "digital", "both", "Turn off news and social feeds after 9 pm", ev=("social_media_limit",)),
    E("Moon", "work", "both", "Worth exploring if it fits your skills: Work that serves people directly (keep a steady routine at work)", ev=("bphs_karaka",)),
    E("Moon", "learning", "both", "Learn a calming skill: music, breathing or a meditation course", ev=("meditation",), cost=1),
]: add(e)

# ----- Mars: courage, energy, siblings, land, debt, anger
for e in [
    E("Mars", "name", "both", "Let your name stand for courage used fairly; never for threats", ev=("dharma_texts",)),
    E("Mars", "thoughts", "both", "Pause 10 seconds before reacting; turn anger into a plan", ev=("implementation_intentions",)),
    E("Mars", "speech", "both", "No harsh words or shouting, especially about money and at home", ev=("dharma_texts", "relationship_education")),
    E("Mars", "conduct", "both", "Protect the weak; use your energy for disciplined work, never for fights", ev=("dharma_texts",)),
    E("Mars", "habits", "both", "Strength training or brisk exercise three times a week, adapted to your fitness and any medical advice", "3x a week", ev=("exercise_mood",)),
    E("Mars", "body", "both", "Exercise adapted to your fitness; donate blood only if the blood bank finds you eligible", "", ev=("medical_care",)),
    E("Mars", "food", "calm", "Cut down very spicy food, alcohol and eating in anger", ev=("tradition",)),
    E("Mars", "giving", "calm", "Give red lentils (masoor) or jaggery on Tuesdays, small and affordable", "Tuesday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Mars", "money", "both", "List every debt with its rate; pay the highest rate first to save interest, or the smallest first if you need quick wins", ev=("debt_small_wins", "accounting")),
    E("Mars", "assets", "both", "Keep property papers and tools in order; no property bought on heavy loans", ev=("due_diligence",)),
    E("Mars", "space", "both", "Keep the south of your home clean; no clutter or broken items there (no structural changes needed)", ev=("vastu", "declutter")),
    E("Mars", "clothing", "strengthen", "Wear red or coral tones for sport or bold tasks", ev=("bphs_karaka", "enclothed")),
    E("Mars", "people", "both", "Support your brothers and siblings; settle disputes with them calmly and in writing", ev=("bphs_karaka", "accounting")),
    E("Mars", "nature", "both", "Time outdoors in sport; khadira is Mars's BPHS samidh, for a supervised havan only", "", ev=("bphs84", "nature_120")),
    E("Mars", "worship", "both", "Hanuman Chalisa on Tuesdays; Rin Mochan Mangal Stotra when in debt", "Tuesday", ev=("tradition", "ritual_anxiety")),
    E("Mars", "time", "both", "Do hard, physical or competitive tasks in the morning; avoid big money moves when angry", ev=("implementation_intentions",)),
    E("Mars", "desires", "both", "Channel the urge to win into sport or skill goals, not arguments", ev=("exercise_mood",)),
    E("Mars", "digital", "both", "Do not argue in comments or chats; step away and reply next day", ev=("social_media_limit",)),
    E("Mars", "work", "both", "Worth exploring if it fits your skills: Hands-on, technical or field work (set clear, measurable targets)", ev=("implementation_intentions",)),
    E("Mars", "learning", "both", "Learn a physical or technical skill with practice tests, not only reading", ev=("study_methods",)),
]: add(e)

# ----- Mercury: intellect, speech, trade, accounts, younger people
for e in [
    E("Mercury", "name", "both", "Write your name and signature clearly on every agreement", ev=("accounting",)),
    E("Mercury", "thoughts", "both", "Check facts before deciding; write pros and cons on paper", ev=("financial_education",)),
    E("Mercury", "speech", "both", "Clear, honest words; never mislead in trade; keep promises in writing", ev=("accounting", "dharma_texts")),
    E("Mercury", "conduct", "both", "Honest dealing in every transaction; no half-truths", ev=("dharma_texts",)),
    E("Mercury", "habits", "both", "Read or learn 20 minutes daily; review your accounts every week", "daily / weekly", ev=("study_methods", "financial_education")),
    E("Mercury", "body", "both", "Enough sleep and water; see a doctor for symptoms that last", ev=("medical_care",)),
    E("Mercury", "food", "both", "Green vegetables and moong; regular meal times", ev=("tradition",)),
    E("Mercury", "giving", "calm", "Give books or stationery to students, or green moong, on Wednesdays", "Wednesday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Mercury", "money", "both", "Keep a written budget and record every inflow and outflow; read one personal-finance course", ev=("financial_education", "accounting")),
    E("Mercury", "assets", "both", "Keep phone, laptop, books and documents organised and backed up", ev=("accounting",)),
    E("Mercury", "space", "both", "Keep the north of your home and your desk clean and uncluttered", ev=("vastu", "declutter")),
    E("Mercury", "clothing", "strengthen", "Wear green on Wednesdays or for negotiations", ev=("bphs_karaka", "enclothed")),
    E("Mercury", "people", "both", "Stay close to sisters, maternal relatives and younger people; mentor someone", ev=("bphs_karaka",)),
    E("Mercury", "nature", "both", "Keep green plants at home and feed birds (tradition); apamarga is Mercury's BPHS samidh", ev=("tradition", "bphs84")),
    E("Mercury", "worship", "both", "Vishnu Sahasranama or Ganesha puja on Wednesdays", "Wednesday", ev=("tradition", "ritual_anxiety")),
    E("Mercury", "time", "both", "Sign agreements and do paperwork on Wednesday mornings", ev=("tradition",)),
    E("Mercury", "desires", "both", "Set learning and skill goals with a date and a test", ev=("implementation_intentions", "study_methods")),
    E("Mercury", "digital", "both", "Keep digital accounts, passwords and bills organised; unsubscribe from noise", ev=("accounting",)),
    E("Mercury", "work", "both", "Worth exploring if it fits your skills: Trade, writing, analysis or teaching (keep written records of every deal)", ev=("accounting",)),
    E("Mercury", "learning", "both", "Study with self-tests and spaced revision", ev=("study_methods",)),
]: add(e)

# ----- Jupiter: wisdom, teachers, children, wealth, dharma
for e in [
    E("Jupiter", "name", "both", "Earn a name for good advice and fairness", ev=("dharma_texts",)),
    E("Jupiter", "thoughts", "both", "Hold a long view; ask what is right before what is profitable", ev=("dharma_texts",)),
    E("Jupiter", "speech", "both", "Speak with wisdom and encouragement; never mock teachers or elders", ev=("dharma_texts",)),
    E("Jupiter", "conduct", "both", "Respect teachers, elders and the learned; keep your ethics in money matters", ev=("dharma_texts",)),
    E("Jupiter", "habits", "both", "A short morning prayer or reading of a sacred or wisdom text", "daily", ev=("ritual_anxiety", "bphs84")),
    E("Jupiter", "body", "both", "Age-appropriate check-ups as your doctor advises; walk daily", "", ev=("medical_care",)),
    E("Jupiter", "food", "both", "Simple, sattvic food; avoid overeating and rich food", ev=("tradition",)),
    E("Jupiter", "giving", "calm", "Give chana dal, turmeric or books, or support a child's education, on Thursdays", "Thursday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Jupiter", "money", "both", "Invest for the long term through regulated, understood products; no lending without paper", ev=("financial_education", "accounting")),
    E("Jupiter", "assets", "strengthen", "Keep sacred books and a small gold or brass item in a clean place", ev=("lal_kitab",), cost=2),
    E("Jupiter", "space", "both", "Keep the north-east corner clean, light and free of heavy objects", ev=("vastu", "declutter")),
    E("Jupiter", "clothing", "strengthen", "Wear yellow on Thursdays", ev=("bphs_karaka", "enclothed")),
    E("Jupiter", "people", "both", "Serve teachers, priests and elders; spend time teaching your children", ev=("bphs_karaka", "dharma_texts")),
    E("Jupiter", "nature", "both", "Water a peepal tree on Thursdays (pippala is Jupiter's BPHS samidh; the practice itself is tradition)", "Thursday", ev=("tradition",)),
    E("Jupiter", "worship", "both", "Vishnu Sahasranama or Guru stotra on Thursdays", "Thursday", ev=("tradition", "ritual_anxiety")),
    E("Jupiter", "time", "both", "Begin study, advice-giving or long-term plans on Thursday mornings", ev=("tradition",)),
    E("Jupiter", "desires", "both", "Aim for growth that helps others too", ev=("prosocial_spending",)),
    E("Jupiter", "digital", "both", "Follow teachers, not trolls; one hour a week of serious learning online", ev=("social_media_limit",)),
    E("Jupiter", "work", "both", "Worth exploring if it fits your skills: Advising, teaching, finance, law or counselling", ev=("bphs_karaka",)),
    E("Jupiter", "learning", "both", "Take one serious course a year; teach what you learn", ev=("study_methods",), cost=1),
]: add(e)

# ----- Venus: spouse, love, comfort, beauty, women, vehicles
for e in [
    E("Venus", "name", "both", "Be known for grace and fairness in relationships", ev=("dharma_texts",)),
    E("Venus", "thoughts", "both", "Appreciate what you have; notice and say what you value in your partner", ev=("gratitude",)),
    E("Venus", "speech", "both", "Thank and appreciate your spouse daily; no criticism in front of others", ev=("gratitude", "relationship_education")),
    E("Venus", "conduct", "both", "Respect women; be faithful; keep shared money transparent with your partner", ev=("dharma_texts",)),
    E("Venus", "habits", "both", "Daily grooming and clean surroundings; time for music or art", ev=("bphs_karaka",)),
    E("Venus", "body", "both", "Enough water; regular check-ups as your doctor advises", ev=("medical_care",)),
    E("Venus", "food", "both", "Curd, rice and fresh food in moderation; sweets only small", ev=("tradition",)),
    E("Venus", "giving", "calm", "Give white sweets, rice, curd or clothes to women in need on Fridays", "Friday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Venus", "money", "both", "Set a monthly cap on comforts and luxuries; a 24-hour wait before any big purchase", ev=("implementation_intentions", "financial_education")),
    E("Venus", "assets", "both", "Keep your vehicle and home things clean and working; mend rather than replace", ev=("declutter",)),
    E("Venus", "space", "both", "Keep the bedroom and the south-east of the home tidy, fragrant and calm", ev=("vastu", "declutter")),
    E("Venus", "clothing", "strengthen", "Clean, pleasant clothes in white or pastel; a light fragrance", ev=("bphs_karaka", "enclothed"), cost=1),
    E("Venus", "people", "both", "Weekly time alone with your spouse; a couple's course if conflicts repeat", "weekly", ev=("relationship_education",)),
    E("Venus", "nature", "both", "Feed a cow on Fridays (tradition)", "Friday", ev=("lal_kitab",)),
    E("Venus", "worship", "both", "Lakshmi puja or Sri Suktam on Fridays", "Friday", ev=("tradition", "ritual_anxiety")),
    E("Venus", "time", "both", "Plan family outings, art and purchases for comfort on Fridays", ev=("tradition",)),
    E("Venus", "desires", "both", "Want harmony more than winning at home", ev=("relationship_education",)),
    E("Venus", "digital", "both", "No comparing your life with others' posts; mute accounts that make you envious", ev=("social_media_limit",)),
    E("Venus", "work", "both", "Worth exploring if it fits your skills: Design, arts, hospitality or customer-facing work", ev=("bphs_karaka",)),
    E("Venus", "learning", "both", "Learn an art, music or design skill", ev=("bphs_karaka",), cost=1),
]: add(e)

# ----- Saturn: discipline, work, workers, elders, delay, endurance
for e in [
    E("Saturn", "name", "both", "Earn a name for reliability: on time, every time", ev=("dharma_texts",)),
    E("Saturn", "thoughts", "both", "Accept slow progress; measure effort, not quick results", ev=("implementation_intentions",)),
    E("Saturn", "speech", "both", "Few words, no complaints; never insult workers or the poor", ev=("dharma_texts",)),
    E("Saturn", "conduct", "both", "Honesty, punctuality and hard work; pay workers fully and on time", ev=("dharma_texts", "bphs84")),
    E("Saturn", "habits", "both", "A fixed daily schedule with if-then plans for the hard tasks", "daily", ev=("implementation_intentions", "sleep_regularity")),
    E("Saturn", "body", "both", "Stretching and walking; regular dental check-ups", ev=("medical_care",)),
    E("Saturn", "food", "calm", "Avoid alcohol and heavy non-vegetarian food (tradition); use sesame", ev=("lal_kitab",)),
    E("Saturn", "giving", "calm", "Give black sesame, mustard oil or a blanket to the poor or workers on Saturdays", "Saturday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Saturn", "money", "both", "After a small emergency fund, automate a fixed saving on payday into a separate account", "monthly", ev=("commitment_savings", "save_more_tomorrow")),
    E("Saturn", "assets", "both", "Maintain machines and iron things; clear out old, broken, unused items", ev=("declutter",)),
    E("Saturn", "space", "both", "Keep the west of your home clean; no junk or leaking water there", ev=("vastu", "declutter")),
    E("Saturn", "clothing", "strengthen", "Simple, dark, durable clothes for work days", ev=("bphs_karaka",)),
    E("Saturn", "people", "both", "Serve the elderly, workers and the poor; be fair to staff and helpers", ev=("bphs_karaka", "prosocial_spending")),
    E("Saturn", "nature", "both", "Water a peepal tree and feed crows on Saturdays (tradition)", "Saturday", ev=("lal_kitab", "tradition")),
    E("Saturn", "worship", "both", "Hanuman Chalisa or Dasharatha Shani Stotra on Saturdays", "Saturday", ev=("tradition", "ritual_anxiety")),
    E("Saturn", "time", "both", "Long tasks and reviews on Saturdays; start long-term plans with patience", ev=("tradition",)),
    E("Saturn", "desires", "both", "Set long-term goals (5-10 years) and break them into weekly steps", ev=("implementation_intentions",)),
    E("Saturn", "digital", "both", "One fixed time a day for messages; no endless scrolling", ev=("social_media_limit",)),
    E("Saturn", "work", "both", "Worth exploring if it fits your skills: Systems, operations, manufacturing or service work (build slowly)", ev=("bphs_karaka",)),
    E("Saturn", "learning", "both", "Learn by steady, spaced practice over months", ev=("study_methods",)),
]: add(e)

# ----- Rahu: ambition, foreign, technology, illusion, addiction
for e in [
    E("Rahu", "name", "both", "Do not inflate who you are; let your real record speak", ev=("dharma_texts",)),
    E("Rahu", "thoughts", "both", "Question big promises and schemes; sleep on every big decision", ev=("financial_education",)),
    E("Rahu", "speech", "both", "No lies, no exaggeration, no gossip", ev=("dharma_texts",)),
    E("Rahu", "conduct", "both", "No shortcuts, no deceit; follow the law even when no one checks", ev=("dharma_texts",)),
    E("Rahu", "habits", "both", "Cut intoxicants and late nights (if you depend on alcohol, stop only with medical help); set screen-time limits", ev=("social_media_limit", "sleep_regularity")),
    E("Rahu", "body", "both", "Avoid tobacco, alcohol and self-medication; get unclear symptoms checked", ev=("medical_care",)),
    E("Rahu", "food", "calm", "No alcohol, tobacco or stale food", ev=("tradition",)),
    E("Rahu", "giving", "calm", "Give a blanket, coconut or black urad to the needy on Saturdays", "Saturday", ev=("tradition", "prosocial_spending"), cost=1),
    E("Rahu", "money", "both", "No speculation, betting or unverified schemes; never sign as guarantor without reading", ev=("financial_education", "accounting")),
    E("Rahu", "assets", "both", "Keep electrical things working; do not keep broken gadgets or junk", ev=("declutter",)),
    E("Rahu", "space", "both", "Keep the south-west clean and uncluttered; no junk under the stairs (no structural changes needed)", ev=("vastu", "declutter")),
    E("Rahu", "clothing", "both", "Plain, clean clothes; avoid flashy display to impress", ev=("dharma_texts",)),
    E("Rahu", "people", "both", "Be clear and fair with in-laws, outsiders and foreign contacts; get terms in writing", ev=("accounting",)),
    E("Rahu", "nature", "calm", "Offer durva grass at a Ganesha shrine (durva is Rahu's BPHS samidh; the offering is tradition)", ev=("tradition",)),
    E("Rahu", "worship", "both", "Durga Saptashati (Argala or Kavach) or Bhairava worship on Saturdays", "Saturday", ev=("tradition", "ritual_anxiety")),
    E("Rahu", "time", "both", "Do not start important things in Rahu kaal", ev=("tradition",)),
    E("Rahu", "desires", "both", "Write down why you want each big goal; drop the ones that are only to impress", ev=("implementation_intentions",)),
    E("Rahu", "digital", "both", "Limit social media to about 30 minutes a day; no online gambling or trading tips", ev=("social_media_limit",)),
    E("Rahu", "work", "both", "Worth exploring if it fits your skills: Technology, research, foreign trade (ethically)", ev=("bphs_karaka",)),
    E("Rahu", "learning", "both", "Learn new technology properly, with tests, before investing money in it", ev=("study_methods",)),
]: add(e)

# ----- Ketu: detachment, spirituality, research, sudden events
for e in [
    E("Ketu", "name", "both", "Let go of the need for credit; quiet good work is enough", ev=("dharma_texts",)),
    E("Ketu", "thoughts", "both", "Practise letting go of what you cannot change", ev=("meditation",)),
    E("Ketu", "speech", "both", "Speak less, listen more; no cutting remarks", ev=("dharma_texts",)),
    E("Ketu", "conduct", "both", "Finish what you start; do not abandon commitments suddenly", ev=("implementation_intentions",)),
    E("Ketu", "habits", "both", "A daily 10-15 minute meditation", "daily", ev=("meditation",)),
    E("Ketu", "body", "both", "Do not ignore small, odd symptoms; get them checked", ev=("medical_care",)),
    E("Ketu", "food", "both", "Simple food; occasional light fasting only if your doctor agrees", ev=("tradition",), safety="no fasting with diabetes, pregnancy or medical advice against it"),
    E("Ketu", "giving", "calm", "Give a multi-coloured blanket, or support a local animal shelter", ev=("tradition",), cost=1),
    E("Ketu", "money", "both", "No sudden large decisions; keep a cooling-off week before big commitments", ev=("financial_education",)),
    E("Ketu", "assets", "both", "Own less; give away what you do not use", ev=("declutter",)),
    E("Ketu", "space", "both", "Keep one quiet corner at home for prayer or silence", ev=("tradition", "ritual_anxiety")),
    E("Ketu", "clothing", "both", "Simple, clean clothes", ev=("tradition",)),
    E("Ketu", "people", "both", "Respect spiritual teachers and family elders", ev=("tradition",)),
    E("Ketu", "nature", "both", "Help dogs through an animal-welfare group (tradition); kusha is Ketu's BPHS samidh, for a supervised havan only", ev=("tradition", "bphs84")),
    E("Ketu", "worship", "both", "Ganesha worship; Om Gan Ganapataye Namah with slow breathing", ev=("tradition", "rhythmic_chanting")),
    E("Ketu", "time", "both", "Use quiet early mornings for reflection and planning", ev=("tradition",)),
    E("Ketu", "desires", "both", "Keep fewer, deeper goals", ev=("dharma_texts",)),
    E("Ketu", "digital", "both", "One screen-free day or half-day a week", "weekly", ev=("social_media_limit",)),
    E("Ketu", "work", "both", "Worth exploring if it fits your skills: Research, healing, spiritual or detailed technical work", ev=("bphs_karaka",)),
    E("Ketu", "learning", "both", "Study philosophy, spirituality or a deep technical subject", ev=("bphs_karaka",)),
]: add(e)


# ----- safe 'both' entries so every planet speaks to food, clothing and timing whatever its state
for e in [
    E("Sun", "food", "both", "Regular meals, never skipping breakfast; less salt and fried food for heart health", ev=("medical_care", "bphs_karaka")),
    E("Moon", "food", "both", "Enough water through the day; no alcohol to calm the mind", ev=("medical_care", "bphs_karaka")),
    E("Mars", "food", "both", "Balanced meals before exercise; no alcohol when angry or tired", ev=("medical_care",)),
    E("Mercury", "food", "both", "Fresh vegetables daily; regular meal times", ev=("medical_care", "bphs_karaka")),
    E("Jupiter", "food", "both", "Moderate portions; limit sugar and rich food", ev=("medical_care", "bphs_karaka")),
    E("Venus", "food", "both", "Fresh, home-cooked food; sweets only small", ev=("medical_care", "bphs_karaka")),
    E("Saturn", "food", "both", "Simple, regular meals; limit alcohol", ev=("medical_care", "bphs_karaka")),
    E("Rahu", "food", "both", "Avoid alcohol, tobacco and stale or junk food", ev=("medical_care",)),
    E("Ketu", "food", "both", "Simple, clean food; eat mindfully without screens", ev=("medical_care",)),
    E("Sun", "clothing", "both", "Neat, well-fitted clothes for official and public settings", ev=("enclothed", "bphs_karaka")),
    E("Moon", "clothing", "both", "Clean, comfortable clothes; light colours at home", ev=("enclothed", "bphs_karaka")),
    E("Mars", "clothing", "both", "Proper sportswear for exercise; no aggressive display in dress", ev=("enclothed",)),
    E("Mercury", "clothing", "both", "Neat, practical clothes for meetings and trade", ev=("enclothed",)),
    E("Jupiter", "clothing", "both", "Modest, clean clothes for teaching, temple and elders", ev=("enclothed", "dharma_texts")),
    E("Venus", "clothing", "both", "Clean, pleasant clothes; mend rather than discard", ev=("enclothed",)),
    E("Saturn", "clothing", "both", "Clean, mended work clothes; never torn or dirty", ev=("enclothed", "tradition")),
    E("Sun", "time", "both", "A fixed wake-up time every day, including weekends", ev=("sleep_regularity",)),
    E("Mercury", "time", "both", "A fixed weekly slot for paperwork and accounts", ev=("implementation_intentions", "accounting")),
    E("Jupiter", "time", "both", "A fixed weekly study or reflection hour", ev=("implementation_intentions",)),
    E("Venus", "time", "both", "A fixed weekly family or couple time", ev=("relationship_education",)),
    E("Saturn", "time", "both", "A fixed weekly review of goals and money", ev=("implementation_intentions",)),
    E("Rahu", "time", "both", "No big decisions late at night; decide after sleep", ev=("sleep_regularity",)),
    E("Ketu", "time", "both", "A fixed quiet time each morning", ev=("implementation_intentions",)),
]: add(e)


# ----- ordinary service and safe possessions: good whatever a planet's state (reviewers: conduct must not depend on planets)
for e in [
    E("Sun", "giving", "both", "Help someone with official paperwork or a job application, for free", ev=("dharma_texts",)),
    E("Moon", "giving", "both", "Give time to someone who is unwell or alone", ev=("dharma_texts",)),
    E("Mars", "giving", "both", "Offer physical help: shifting, repairs or coaching a sport", ev=("dharma_texts",)),
    E("Mercury", "giving", "both", "Teach a skill or help a student for free", ev=("dharma_texts",)),
    E("Jupiter", "giving", "both", "Guide someone's studies or career with your time", ev=("dharma_texts",)),
    E("Venus", "giving", "both", "Host or help with a meal or gathering that brings people together", ev=("dharma_texts",)),
    E("Saturn", "giving", "both", "Volunteer at an elder-care home or help a worker in need", ev=("dharma_texts",)),
    E("Rahu", "giving", "both", "Warn and help someone who is being drawn into a scam or bad scheme", ev=("dharma_texts",)),
    E("Ketu", "giving", "both", "Quiet service without credit, at a temple, gurudwara or shelter", ev=("dharma_texts",)),
    E("Sun", "assets", "both", "Keep IDs, certificates and official papers in one safe place, with copies", ev=("accounting",)),
    E("Moon", "assets", "both", "Keep a home first-aid kit and family contacts ready", ev=("medical_care",)),
    E("Jupiter", "assets", "both", "Keep a will, nominations and important papers up to date", ev=("legal_counsel",)),
    E("Rahu", "nature", "both", "Do not harm snakes or wildlife; keep your surroundings clean", ev=("tradition",)),
]: add(e)

# beej mantra per planet, from the planet ontology (BPHS 84 gives japa counts; the beej form is later tradition)
_P = json.load(open(os.path.join(os.path.dirname(__file__), "planets.json"), encoding="utf-8"))
for _p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
    add(E(_p, "worship", "both", f"{_p} mantra {_P[_p]['remedies']['mantra']}, 108 times a day with slow, even breathing",
          "daily", ev=("bphs84", "rhythmic_chanting")))

PLANET_ENTRIES = R

# entries whose research shows a related effect, not this exact practice: research counts as tier B at most
MECHANISM_ONLY = [(p, "clothing") for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]] + \
    [("Rahu", "time"), ("Venus", "time")] + [(p, "worship") for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]] + [('Jupiter', 'desires'), ('Jupiter', 'digital'), ('Jupiter', 'giving'), ('Jupiter', 'habits'), ('Jupiter', 'worship'), ('Ketu', 'conduct'), ('Ketu', 'digital'), ('Ketu', 'money'), ('Ketu', 'space'), ('Ketu', 'thoughts'), ('Mars', 'desires'), ('Mars', 'digital'), ('Mars', 'giving'), ('Mars', 'speech'), ('Mars', 'thoughts'), ('Mars', 'time'), ('Mars', 'work'), ('Mars', 'worship'), ('Mercury', 'giving'), ('Mercury', 'thoughts'), ('Mercury', 'worship'), ('Moon', 'digital'), ('Moon', 'giving'), ('Moon', 'thoughts'), ('Rahu', 'desires'), ('Rahu', 'giving'), ('Rahu', 'thoughts'), ('Rahu', 'worship'), ('Saturn', 'digital'), ('Saturn', 'giving'), ('Saturn', 'people'), ('Saturn', 'thoughts'), ('Saturn', 'worship'), ('Sun', 'giving'), ('Sun', 'learning'), ('Sun', 'nature'), ('Sun', 'work'), ('Sun', 'worship'), ('Venus', 'desires'), ('Venus', 'digital'), ('Venus', 'worship')]
_NO_CREDIT = [list(x) for x in MECHANISM_ONLY]
for _e in PLANET_ENTRIES:
    # research counts only when the study tested this very practice; a related study gives no credit
    _e["research"] = [] if [_e["planet"], _e["dim"]] in _NO_CREDIT else [k for k in _e["evidence"] if EVIDENCE[k]["tier"] in "ASB"]
    _e["basis"] = [k for k in _e["evidence"] if EVIDENCE[k]["tier"] in "CD"]
    _e["mechanism_only"] = not _e["research"]
    if "mantra" in _e["text"] and _e["dim"] == "worship":
        _e["kind"] = "teacher"           # beej mantras: traditionally learned from a teacher, never auto-prescribed
    elif _e["dim"] == "worship":
        _e["kind"] = "devotional"
    elif not _e["research"] and _e["basis"] and all(EVIDENCE[k]["tier"] == "D" for k in _e["basis"]):
        _e["kind"] = "tradition"
    elif _e["direction"] in ("strengthen", "calm") and not _e["research"]:
        _e["kind"] = "tradition"         # colours, metals, offerings: symbolic
    else:
        _e["kind"] = "practical"
    _e["id"] = _e["planet"] + "_" + _e["dim"] + "_" + hashlib.md5(_e["text"].encode()).hexdigest()[:6]

# ---------------------------------------------------------------- area-level actions (not planet-specific)
# the real-world steps for each problem; ranked first because they act on the problem directly
def A(text, how="", ev=("tradition",), cost=0, dim="conduct"):
    return dict(text=text, how=how, evidence=list(ev), cost=cost, dim=dim)


AREA_ACTIONS = {
    "self_personality": [A("Write one if-then plan for the habit you most want to change", "today", ("implementation_intentions",), dim="habits"),
                         A("Exercise three times a week", "", ("exercise_mood",), dim="body"),
                         A("Keep a short daily list of what went well", "nightly", ("gratitude",), dim="thoughts")],
    "health_physical": [A("See a qualified doctor first; follow the treatment", "", ("medical_care",), dim="body"),
                        A("Walk, jog or do strength training most days", "", ("exercise_mood",), 0, "body"),
                        A("Same sleep and wake time every day", "", ("sleep_regularity",), dim="habits")],
    "mental_health": [A("If low mood lasts over two weeks, or there is any thought of self-harm, see a professional now", "", ("counselling",), dim="body"),
                      A("Exercise: walking, yoga or strength training", "3x a week", ("exercise_mood",), dim="body"),
                      A("A meditation programme, about 2-3 hours a week", "", ("meditation",), dim="worship"),
                      A("Limit social media to about 30 minutes a day", "", ("social_media_limit",), dim="digital"),
                      A("Two hours a week in nature", "weekly", ("nature_120",), dim="nature")],
    "speech_communication": [A("Practise key talks out loud beforehand; speak facts first, briefly", "", ("practical_advice",), dim="speech"),
                             A("Join a speaking or communication course", "", ("job_search",), 1, "learning")],
    "money_income": [A("Build one steady income source; price your work properly", "", ("practical_advice",), dim="work"),
                     A("Take a short personal-finance course", "", ("financial_education",), 1, "learning"),
                     A("Track every rupee that comes in", "weekly", ("accounting",), dim="money")],
    "savings_retention": [A("Keep a small emergency fund you can reach; then move a fixed share to a locked or separate account the day income arrives", "monthly", ("commitment_savings",), dim="money"),
                          A("Split savings into labelled envelopes or accounts (emergency, children, home)", "", ("earmarking",), dim="money"),
                          A("Pre-commit a share of every future raise to savings", "", ("save_more_tomorrow",), dim="money")],
    "debt_loans": [A("List every debt with its rate and minimum payment; keep all minimums current", "", ("accounting", "financial_education"), dim="money"),
                   A("Put spare money on the highest-rate debt (least interest), or clear the smallest first if quick wins keep you going", "", ("debt_small_wins", "accounting"), dim="money"),
                   A("Negotiate rates or settlements in writing; consolidate only if it clearly costs less in total; free debt counselling if overwhelmed", "", ("accounting",), dim="money")],
    "expenses_losses": [A("A written monthly cap for wants; a 24-hour wait before any big purchase", "", ("implementation_intentions", "financial_education"), dim="money"),
                        A("Keep spending money in a separate account from savings", "", ("earmarking",), dim="money")],
    "career_job": [A("Structured job search or growth plan: skills, self-presentation, weekly goals", "weekly", ("job_search",), dim="work"),
                   A("If-then plans for the daily work habit you keep missing", "", ("implementation_intentions",), dim="habits")],
    "business": [A("Written partner terms, separate business and personal accounts, monthly profit and loss", "", ("accounting",), dim="money"),
                 A("Fix pricing and cash flow before expanding", "", ("accounting",), dim="money")],
    "status_reputation": [A("Deliver one visible result every month and keep every promise", "", ("practical_advice",), dim="conduct"),
                          A("Prepare and rehearse key talks; facts first, briefly", "", ("practical_advice",), dim="speech")],
    "government_authority": [A("Keep every official paper, tax and licence in order; use a professional", "", ("accounting", "legal_counsel"), dim="money")],
    "love_romance": [A("Weekly time together with phones away; say what you appreciate", "weekly", ("gratitude", "relationship_education"), dim="people")],
    "marriage_timing": [A("Meet through family and trusted networks; be clear about what you want", "", ("practical_advice",), dim="people"),
                        A("Work on your own health, finances and habits now", "", ("practical_advice",), dim="habits")],
    "marital_harmony": [A("A couple's relationship course or counselling if conflicts repeat", "", ("relationship_education",), 1, "people"),
                        A("A weekly calm talk at a fixed time; appreciate one thing daily", "", ("gratitude", "relationship_education"), dim="speech")],
    "children_conception": [A("Both partners see a fertility specialist; health checks", "", ("medical_care",), 2, "body")],
    "children_wellbeing": [A("Daily one-to-one time with each child; praise effort", "daily", ("practical_advice",), dim="people"),
                           A("Regular sleep and limited screens for children", "", ("practical_advice",), dim="habits")],
    "family_harmony": [A("One calm family meeting a week; no money arguments at meals", "weekly", ("relationship_education",), dim="people"),
                       A("Family time in nature or at a place of worship together", "weekly", ("nature_120", "community_worship"), dim="people")],
    "mother": [A("Regular time and calls with your mother; share her health care", "", ("medical_care",), dim="people")],
    "father": [A("Regular time with your father; help with his papers and health checks", "", ("medical_care",), dim="people")],
    "siblings": [A("Settle shared money or property with siblings in writing, calmly", "", ("accounting", "legal_counsel"), dim="people")],
    "friends_networks": [A("Meet friends in person regularly; join one group or community", "weekly", ("community_worship",), dim="people")],
    "property_home": [A("Title check, compare three options, budget within means, no heavy loans", "", ("due_diligence",), dim="assets"),
                      A("Declutter the home one room at a time", "", ("declutter",), dim="space")],
    "vehicles_comforts": [A("Buy within budget after comparing; service on schedule", "", ("due_diligence",), dim="assets")],
    "inheritance_sudden": [A("Keep wills, nominations and insurance up to date", "", ("legal_counsel",), dim="assets")],
    "education_school": [A("Self-testing and spaced revision instead of rereading", "", ("study_methods",), dim="learning"),
                         A("Fixed study times with if-then plans", "", ("implementation_intentions",), dim="habits")],
    "higher_education": [A("Self-testing and spaced revision; a study plan to the exam date", "", ("study_methods",), dim="learning")],
    "luck_fortune": [A("Act promptly on openings; respect teachers and elders", "", ("practical_advice", "dharma_texts"), dim="conduct"),
                     A("Give a little to others regularly", "", ("prosocial_spending",), dim="giving")],
    "spirituality": [A("A daily practice at a fixed time; join satsang or worship with others", "", ("ritual_anxiety", "community_worship"), dim="worship"),
                     A("A meditation programme", "", ("meditation",), dim="worship")],
    "legal_disputes": [A("Get a qualified lawyer; keep every document; prefer settlement where fair", "", ("legal_counsel",), 2, "conduct")],
    "enemies_competition": [A("Document everything; stay calm in public; improve your own skills", "", ("legal_counsel", "job_search"), dim="conduct")],
    "accidents_safety": [A("Seatbelt or helmet always; no driving tired or after drinking; insurance in order", "", ("medical_care",), dim="habits")],
    "travel_foreign": [A("Check visas, documents and employers through official channels only", "", ("due_diligence",), dim="assets")],
    "general": [A("If-then plans for your top three goals", "", ("implementation_intentions",), dim="habits"),
                A("Regular sleep, exercise and time in nature", "", ("sleep_regularity", "exercise_mood", "nature_120"), dim="body")],
}

# more standard-practice steps the reviewers found missing (Dec 2026)
EVIDENCE.update({
    "cbt": dict(tier="S", claim="Cognitive behavioural therapy and behavioural activation are first-line talking treatments for depression and anxiety", cite="standard of care (e.g. NICE guidance)", url="", outcomes="health mind_learning"),
    "cbt_i": dict(tier="S", claim="CBT for insomnia is the first-line treatment for chronic insomnia", cite="standard of care (e.g. ACP 2016 guideline)", url="", outcomes="health"),
    "debt_counselling": dict(tier="S", claim="Free or low-cost debt counselling helps build a repayment plan and talk to lenders", cite="standard practice", url="", outcomes="money"),
    "parenting_programme": dict(tier="S", claim="Structured parenting programmes are standard support for children's behaviour and family stress", cite="standard practice", url="", outcomes="relations"),
    "digital_safety": dict(tier="S", claim="Two-factor login, a password manager and verifying payment requests prevent most account fraud", cite="standard cybersecurity guidance", url="", outcomes="money work"),
    "crisis_line": dict(tier="S", claim="Tele-MANAS: free 24x7 Government of India mental-health helpline, 14416 or 1-800-891-4416; emergency 112", cite="Ministry of Health and Family Welfare", url="https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/oct/doc20241013415701.pdf", outcomes="health relations mind_learning"),
})
AREA_ACTIONS["status_reputation"].append(A("A structured course in communication and self-presentation", "", ("job_search",), 1, "learning"))
AREA_ACTIONS["marriage_timing"].append(A("A pre-marriage relationship education course once a match is near", "", ("relationship_education",), 1, "people"))
AREA_ACTIONS["mental_health"].insert(1, A("Talking therapy such as CBT or behavioural activation with a qualified professional", "", ("cbt",), 1, "body"))
AREA_ACTIONS["mental_health"].append(A("For sleep trouble lasting weeks, ask for CBT for insomnia before sleeping pills", "", ("cbt_i",), 1, "habits"))
AREA_ACTIONS["debt_loans"].append(A("If repayments feel impossible, get free debt counselling before borrowing more", "", ("debt_counselling",), 0, "money"))
AREA_ACTIONS["children_wellbeing"].append(A("A structured parenting programme if behaviour or stress at home is hard", "", ("parenting_programme",), 1, "people"))
AREA_ACTIONS["business"].append(A("A 13-week cash-flow forecast; collect dues on time; control stock", "", ("accounting",), 0, "money"))
AREA_ACTIONS["money_income"].append(A("Two-factor login and a password manager; verify every payment request by phone", "", ("digital_safety",), 0, "digital"))

# must-show lines: never ranked away, shown first
MANDATORY = {
    "mental_health": "If you feel unsafe or think of harming yourself, call Tele-MANAS 14416 (free, 24x7) or 112 now.",
    "health_physical": "See a qualified doctor for any health problem; nothing in this plan replaces treatment.",
    "relations": "If any relationship is abusive or unsafe, your safety comes first: these steps do not apply; call 112 or a local helpline.",
    "money": "Never give offerings or pay for rituals at the cost of food, rent, health or loan repayments.",
}

# four life dimensions the reviewers asked for; the same for everyone, not tied to a planet
UNIVERSAL = [
    dict(dim="safety", text="Your safety and consent come first in every relationship and deal; leave or get help where you are not safe", evidence=["crisis_line"]),
    dict(dim="rest", text="Protect sleep and recovery: a fixed sleep time and at least one lighter day a week", evidence=["sleep_regularity"]),
    dict(dim="review", text="Pick one number to track for each problem (e.g. total debt, sleep hours); review it every 30 days and drop what does not help", evidence=["implementation_intentions"]),
    dict(dim="environment", text="Not everything is in your hands: use the systems around you (bank, employer, doctor, legal aid, family) before blaming yourself", evidence=["accounting"]),
]
DIMENSIONS += [("safety", "Safety and boundaries", "सुरक्षा और सीमाएँ"), ("rest", "Rest and recovery", "आराम"),
               ("review", "Tracking and review", "समीक्षा"), ("environment", "Support around you", "आसपास का सहारा")]
DIM_KEYS = [d[0] for d in DIMENSIONS]

# how much each dimension matters for each group of areas (0..1); default 0.5
GROUP = {
    "money": ["money_income", "savings_retention", "debt_loans", "expenses_losses", "business", "luck_fortune", "inheritance_sudden"],
    "work": ["career_job", "status_reputation", "government_authority", "speech_communication", "self_personality", "enemies_competition", "legal_disputes"],
    "relations": ["love_romance", "marriage_timing", "marital_harmony", "family_harmony", "mother", "father", "siblings", "friends_networks", "children_wellbeing", "children_conception"],
    "health": ["health_physical", "mental_health", "accidents_safety"],
    "home": ["property_home", "vehicles_comforts", "travel_foreign"],
    "mind_learning": ["education_school", "higher_education", "spirituality", "general"],
}
DIM_WEIGHT = {
    "money": {"money": 1.0, "habits": 0.8, "conduct": 0.8, "giving": 0.6, "desires": 0.7, "digital": 0.6, "assets": 0.6, "work": 0.8, "speech": 0.5, "thoughts": 0.6},
    "work": {"work": 1.0, "speech": 0.9, "conduct": 0.9, "habits": 0.8, "learning": 0.8, "name": 0.6, "people": 0.6, "clothing": 0.5, "digital": 0.6, "thoughts": 0.7},
    "relations": {"people": 1.0, "speech": 0.9, "conduct": 0.8, "thoughts": 0.7, "habits": 0.6, "space": 0.6, "giving": 0.5, "digital": 0.6, "desires": 0.6},
    "health": {"body": 1.0, "habits": 0.9, "food": 0.9, "thoughts": 0.7, "nature": 0.7, "digital": 0.6, "worship": 0.5, "space": 0.5},
    "home": {"assets": 1.0, "space": 0.9, "money": 0.8, "conduct": 0.6, "time": 0.5},
    "mind_learning": {"learning": 1.0, "habits": 0.8, "worship": 0.8, "thoughts": 0.8, "digital": 0.7, "people": 0.6},
}


def group_of(area):
    for g, areas in GROUP.items():
        if area in areas:
            return g
    return "mind_learning"


def dim_weight(area, dim):
    return DIM_WEIGHT[group_of(area)].get(dim, 0.4)


def evidence_weight(keys):
    tiers = [EVIDENCE[k]["tier"] for k in keys]
    best = max(TIER_W[t] for t in tiers)
    has_research = any(t in "ASB" for t in tiers)
    has_classical = any(t in "CD" for t in tiers)
    return round(min(1.0, best + (0.05 if has_research and has_classical else 0.0)), 3)


def best_tier(keys):
    return max((EVIDENCE[k]["tier"] for k in keys), key=lambda t: TIER_W[t])


def coverage():
    """completeness scorecard: every planet x dimension needs a safe entry ('both'), plus a
    strengthen entry or a calm entry where that direction makes sense for the dimension"""
    planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    planet_dims = [d for d in DIM_KEYS if d not in {u["dim"] for u in UNIVERSAL}]
    safe_cells = sum(1 for p in planets for d in planet_dims
                     if any(e["planet"] == p and e["dim"] == d and e["direction"] == "both" for e in PLANET_ENTRIES))
    cells = filled = 0
    missing = []
    for p in planets:
        for d in planet_dims:
            dirs = {e["direction"] for e in PLANET_ENTRIES if e["planet"] == p and e["dim"] == d}
            cells += 1
            if dirs:
                filled += 1
            else:
                missing.append((p, d))
    areas_ok = sum(1 for a in AREA_ACTIONS.values() if any(best_tier(x["evidence"]) in "ASB" for x in a))
    ev_ok = all(k in EVIDENCE for e in PLANET_ENTRIES for k in e["evidence"]) and \
        all(k in EVIDENCE for a in AREA_ACTIONS.values() for x in a for k in x["evidence"])
    research_ok = all(EVIDENCE[k]["tier"] in "ASB" for e in PLANET_ENTRIES for k in e["research"])
    return {"safe_both_cells_pct": round(100 * safe_cells / cells, 1), "universal_dimensions": len(UNIVERSAL),
            "research_credit_entries": sum(1 for e in PLANET_ENTRIES if e["research"]), "research_keys_valid": research_ok,
            "planet_dimension_cells": cells, "filled": filled, "pct": round(100 * filled / cells, 1), "missing": missing,
            "areas_with_research_action": areas_ok, "areas_total": len(AREA_ACTIONS),
            "every_entry_graded": ev_ok, "entries": len(PLANET_ENTRIES) + sum(len(a) for a in AREA_ACTIONS.values())}


def build():
    out = {"_meta": {"tiers": TIER_W, "costs": COST_W, "dimensions": DIMENSIONS,
                     "note": "Research tiers rank first; classical and tradition entries are kept but ranked lower."},
           "evidence": EVIDENCE, "planet_entries": PLANET_ENTRIES, "area_actions": AREA_ACTIONS,
           "dim_weight": DIM_WEIGHT, "groups": GROUP, "mandatory": MANDATORY, "universal": UNIVERSAL}
    p = os.path.join(os.path.dirname(__file__), "remedy_catalog.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return p


if __name__ == "__main__":
    print(build())
    print(coverage())
