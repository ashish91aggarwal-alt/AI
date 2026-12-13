"""
LIFE-AREA (DOMAIN) MAP - how the SAME chart is read differently for each
area of life. Run: python3 rules/ontology_domains.py -> writes rules/domains.json

Each domain says, with sources:
  houses      primary {house: weight} and secondary {house: weight} (from lagna)
  reference   'lagna', 'moon' or 'both' (BPHS: judge from lagna and Moon; mind and
              emotions lean on the Moon chart)
  karakas     natural significators {planet: weight}; gender_karaka for spouse
  chara       Jaimini chara karaka for the area (AK, AmK, BK, MK, PiK, PK, GK, DK)
  varga       the divisional chart that confirms the area (BPHS 6-7) and which
              house of it to read
  arudha      arudha padas that show how the area appears to the world
  special     special points (Indu lagna for wealth, Moon chart, etc.)
  polarity    how planet roles are re-weighted for this area, e.g. natural
              malefics in upachaya 3/6/10/11 help win over enemies/debt (BPHS 34,
              PD 8); the 12th lord helps foreign travel and moksha
  sensitive   wording rules (health: no death/longevity predictions; doctor first)
  remedies    area-specific practices (name, how, tier C = classical text, D = later tradition;
              no tier A/B here: those are kept for research in remedy_catalog) + the practical action
  legacy      the old rules/problems.py key this replaces (kept for compatibility)
"""
import json
import os

Dm = {}


def D(id, en, hi, group, prim, sec, karakas, *, ref="lagna", chara=None, varga=None, arudha=(),
      special=(), polarity=(), sensitive=None, remedies=(), practical="", legacy=None, kp=None,
      muhurta=None, keywords=(), src="", gender_karaka=False, invert=False, parent=None, score_mode="scored"):
    Dm[id] = dict(en=en, hi=hi, group=group, houses=dict(primary=prim, secondary=sec), reference=ref,
                  karakas=karakas, gender_karaka=gender_karaka, chara=chara, varga=varga,
                  arudha=list(arudha), special=list(special), polarity=list(polarity), sensitive=sensitive,
                  remedies=[dict(name=n, how=h, tier=t) for n, h, t in remedies], practical=practical,
                  legacy=legacy, kp=kp, muhurta=muhurta, keywords=list(keywords), src=src, invert=invert,
                  parent=parent, score_mode=score_mode)


UPACHAYA_MALEFIC = "natural malefics occupying 3/6/10/11 count as helping (upachaya rule, BPHS 34 / PD 8)"
VIPAREETA = "lord of 6/8/12 placed in 6/8/12 counts as helping (vipareeta raja yoga, BPHS 36 / PD 6)"
DUSTHANA_LORD_HURTS = "lords of 6/8 are extra negative for this area"
TWELFTH_HELPS = "12th lord and 12th-house occupants count as helping (foreign/moksha matters)"
KETU_HELPS = "Ketu counts as helping (moksha karaka)"
MARAKA_CARE = "maraka (2nd/7th lord) in its own period = health-care period only, never a death prediction"

# ---------------- self, body, mind
D("self_personality", "Self, confidence, personality", "स्वयं, आत्मविश्वास, व्यक्तित्व", "self",
  {1: 1.0}, {9: 0.4, 5: 0.3}, {"Sun": 0.6, "Moon": 0.4}, ref="both", chara="AK", varga=("D9", [1]), arudha=["AL"],
  remedies=[("Surya arghya at sunrise", "daily, 40 days", "D")],
  practical="one daily commitment kept without fail; exercise; clear goals",
  legacy="general", keywords=["confidence", "personality", "self", "aatmavishwas", "आत्मविश्वास"],
  src="BPHS 11 (1st house), 32 (AK)")
D("health_physical", "Physical health", "शारीरिक स्वास्थ्य", "body",
  {1: 1.0, 6: 0.8}, {8: 0.6, 12: 0.3}, {"Sun": 0.6, "Moon": 0.4}, ref="both", chara="GK", score_mode="care_only",
  varga=("D30", [1, 6]), polarity=[DUSTHANA_LORD_HURTS, MARAKA_CARE],
  sensitive="never predict death, longevity or a specific disease; say 'health-care period'; see a qualified doctor first",
  remedies=[("Mahamrityunjaya mantra", "त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम्। उर्वारुकमिव बन्धनान्मृत्योर्मुक्षीय माऽमृतात्॥ (Rigveda 7.59.12) - 108 daily", "C"),
            ("Aditya Hridayam", "Sunday mornings", "D")],
  practical="see a qualified doctor first; follow treatment, sleep, food and movement - remedies only support",
  legacy="health", kp="recovery_from_illness", src="BPHS 11, 17 (6th), 19 (8th); PD 14 (diseases); BPHS 6-7 (D30)")
D("mental_health", "Mind, stress and emotional balance", "मन, तनाव, भावनात्मक संतुलन", "mind",
  {4: 1.0, 1: 0.5}, {5: 0.4, 12: 0.4, 8: 0.3}, {"Moon": 0.8, "Mercury": 0.5, "Jupiter": 0.3}, ref="moon", score_mode="care_only", polarity=[DUSTHANA_LORD_HURTS],
  sensitive="never diagnose; if low mood lasts over two weeks or there is any thought of self-harm, see a professional now",
  remedies=[("Om Namah Shivaya with slow breathing", "15 minutes every morning", "D"),
            ("Chandra mantra on Mondays", "108", "D")],
  practical="sleep routine, daylight, exercise, talk to someone trusted; counsellor if it persists",
  legacy="mental_peace", src="BPHS 11, 14 (4th = mind), 32 (Moon = manas)")
D("speech_communication", "Speech and communication", "वाणी, संवाद", "self",
  {2: 1.0, 3: 0.7}, {1: 0.3, 10: 0.3}, {"Mercury": 0.8, "Jupiter": 0.3}, arudha=["A2"],
  remedies=[("Saraswati vandana", "daily before work", "D"), ("Budha mantra", "Wednesdays, 108", "D")],
  practical="say the point first; practise short, factual speaking; listen fully before replying",
  src="BPHS 12 (2nd = speech), 13 (3rd = communication)")

# ---------------- money
D("money_income", "Earning and income", "कमाई, आय", "money",
  {11: 1.0, 2: 0.8}, {10: 0.5, 9: 0.4, 5: 0.3}, {"Jupiter": 0.6, "Venus": 0.3, "Mercury": 0.3},
  varga=("D2", [1, 2, 11]), arudha=["A11", "A2"], special=["indu_lagna", "2nd_and_11th_from_AL"],
  remedies=[("Sri Suktam (Lakshmi)", "Fridays", "C"), ("Kubera mantra", "ॐ यक्षाय कुबेराय वैश्रवणाय धनधान्याधिपतये - 108 on Thursdays", "D")],
  practical="build one steady income source; price your work properly; track every inflow",
  legacy="money_debt", kp="business_gain", src="BPHS 12 (2nd), 22 (11th), 6-7 (D2), 29 (arudha); PD 6 (dhana yogas)")
D("savings_retention", "Saving and keeping money", "बचत, पैसा टिकना", "money",
  {2: 1.0, 11: 0.5}, {12: -0.6, 4: 0.3, 9: 0.3}, {"Jupiter": 0.6, "Venus": 0.3}, varga=("D2", [1, 2]),
  arudha=["A2"], special=["2nd_and_12th_from_AL"],
  polarity=["a negative secondary weight means strength there drains this area (12th = outflow)"],
  remedies=[("Sri Suktam / Lakshmi puja", "Fridays", "C"), ("Kanakadhara Stotram", "Fridays", "D")],
  practical="pay yourself first: move a fixed share to savings the day income arrives; separate business and personal money",
  src="BPHS 12 (2nd = accumulated wealth), 23 (12th = expenditure)")
D("debt_loans", "Debt and loans", "कर्ज, ऋण", "money",
  {6: 1.0}, {8: 0.5, 12: 0.4, 2: 0.4, 11: 0.3}, {"Mars": 0.5, "Saturn": 0.4, "Jupiter": 0.3},
  polarity=[UPACHAYA_MALEFIC, VIPAREETA],
  remedies=[("Rin Mochan Mangal Stotra", "Tuesdays, 11 weeks", "D"), ("Hanuman Chalisa", "daily", "D")],
  practical="list all debts with rates; keep minimum payments current; attack the costliest first; negotiate settlements",
  legacy="money_debt", src="BPHS 17 (6th = debts), 34 (upachaya), 36 (vipareeta); Rin Mochan: Skanda Purana attribution (B)")
D("expenses_losses", "Expenses and losses", "खर्च, हानि", "money",
  {12: 1.0}, {2: 0.4, 8: 0.4}, {"Saturn": 0.4, "Venus": 0.3, "Ketu": 0.3},
  polarity=["benefic influence on the 12th = spending on good causes; malefic influence = losses"],
  remedies=[("Kanakadhara Stotram", "Fridays", "D"), ("Saturday seva to workers", "weekly", "D")],
  practical="monthly cap on discretionary spending; 24-hour rule before any big purchase",
  src="BPHS 23 (12th = expenditure, losses). Not inverted: benefic influence on the 12th = spending on good causes (+), malefic influence = losses/leakage (-)")

# ---------------- work
D("career_job", "Job and career", "नौकरी, करियर", "work",
  {10: 1.0, 6: 0.6}, {2: 0.4, 11: 0.4, 1: 0.3}, {"Sun": 0.5, "Saturn": 0.5, "Mercury": 0.3, "Jupiter": 0.3},
  chara="AmK", varga=("D10", [1, 10]), arudha=["A10"],
  remedies=[("Surya arghya + Aditya Hridayam", "daily, 40 days", "D")],
  practical="update skills and CV, deliver visible results, network, apply on good days",
  legacy="career_job", kp="job_career", muhurta="business_start", src="BPHS 21 (10th), 6-7 (D10), 32 (AmK)")
D("business", "Business and trade", "व्यापार", "work",
  {7: 1.0, 10: 0.8}, {11: 0.6, 2: 0.4, 3: 0.3}, {"Mercury": 0.6, "Jupiter": 0.3, "Venus": 0.3},
  varga=("D10", [7, 10]), arudha=["A7", "A10"],
  remedies=[("Ganesha + Lakshmi puja at the workplace", "Wednesday/Friday morning", "D")],
  practical="review pricing, costs and customers; fix cash flow before expanding; written partnership terms",
  legacy="business_loss", kp="business_gain", muhurta="business_start", src="BPHS 18 (7th = trade), 21 (10th)")
D("status_reputation", "Respect, status, reputation", "मान-सम्मान, प्रतिष्ठा", "work",
  {10: 1.0, 1: 0.7}, {11: 0.4, 9: 0.4}, {"Sun": 0.7, "Jupiter": 0.4}, varga=("D10", [1, 10]), arudha=["AL", "A10"],
  remedies=[("Surya arghya + Aditya Hridayam", "daily", "D")],
  practical="speak early and briefly with facts; keep every promise; visible consistent work",
  legacy="reputation", src="BPHS 21, 29 (AL = image)")
D("government_authority", "Dealings with government and authority", "सरकार, अधिकारी", "work",
  {10: 1.0, 9: 0.5}, {6: 0.4, 11: 0.3}, {"Sun": 0.9}, varga=("D10", [10]),
  remedies=[("Surya arghya", "daily", "D")], practical="keep documents complete; follow procedure; respectful persistence",
  src="BPHS 3, 32 (Sun = king/government)")

# ---------------- love and family
D("love_romance", "Love and romance", "प्रेम, रोमांस", "relationships",
  {5: 1.0, 7: 0.6}, {11: 0.4, 12: 0.3}, {"Venus": 0.8, "Moon": 0.3, "Mars": 0.3},
  varga=("D9", [5, 7]), arudha=["A7"],
  remedies=[("Shukra mantra", "Fridays, 108", "D"), ("Radha-Krishna or Gauri-Shankar worship", "Fridays/Mondays", "C")],
  practical="honest communication, shared time, respect boundaries",
  src="BPHS 16 (5th = romance), 18 (7th); PD 16")
D("marriage_timing", "Getting married, delays", "विवाह, देरी", "relationships",
  {7: 1.0}, {2: 0.5, 11: 0.5, 1: 0.3}, {"Venus": 0.8}, gender_karaka=True, chara="DK",
  varga=("D9", [1, 7]), arudha=["UL", "A7"],
  remedies=[("Katyayani mantra (for a bride-to-be)", "ॐ कात्यायनि महामाये महायोगिन्यधीश्वरि। नन्दगोपसुतं देवि पतिं मे कुरु ते नमः॥ (Bhagavata 10.22.4) - 108 daily for 40 days", "D"),
            ("For a groom-to-be", "पत्नीं मनोरमां देहि मनोवृत्तानुसारिणीम्। तारिणीं दुर्गसंसारसागरस्य कुलोद्भवाम्॥ (Durga Saptashati, Argala) - 108 daily for 40 days", "D")],
  practical="widen the search, involve family and trusted matchmakers, meet people",
  legacy="marriage_delay", kp="marriage", muhurta="marriage", src="BPHS 18, 30 (upapada), 32 (DK); K.N. Rao double transit")
D("marital_harmony", "Married life harmony", "वैवाहिक सुख", "relationships",
  {7: 1.0, 2: 0.6, 12: 0.5}, {4: 0.4, 8: 0.4, 1: 0.3}, {"Venus": 0.7, "Moon": 0.3}, gender_karaka=True, chara="DK",
  varga=("D9", [1, 7]), arudha=["UL"], special=["2nd_from_UL"],
  remedies=[("Uma-Maheshwar puja (couple together)", "on a Monday or Pradosh", "D")],
  practical="weekly calm talk at a fixed time; couples counselling if conflict repeats",
  legacy="marital_discord", kp="marriage", src="BPHS 18, 30 (2nd from UL = sustenance of marriage)")
D("children_conception", "Having children", "संतान प्राप्ति", "relationships",
  {5: 1.0}, {9: 0.5, 2: 0.3, 11: 0.3}, {"Jupiter": 0.8}, chara="PK", varga=("D7", [1, 5]), arudha=["A5"],
  sensitive="never predict childlessness; medical consultation first", score_mode="care_only",
  remedies=[("Santan Gopal mantra", "ॐ देवकीसुत गोविन्द वासुदेव जगत्पते। देहि मे तनयं कृष्ण त्वामहं शरणं गतः॥ - 108 daily", "D")],
  practical="consult a fertility specialist; both partners' health checks",
  legacy="children", kp="children", src="BPHS 16 (5th), 6-7 (D7), 32 (PK)")
D("children_wellbeing", "Children's wellbeing and relationship", "संतान का सुख", "relationships",
  {5: 1.0}, {9: 0.4, 11: 0.3}, {"Jupiter": 0.8}, chara="PK", varga=("D7", [5]),
  remedies=[("Guru mantra / Vishnu worship", "Thursdays", "D")],
  practical="time and attention, encouragement, support studies",
  src="BPHS 16")
D("family_harmony", "Family peace", "परिवार में शांति", "relationships",
  {2: 1.0, 4: 0.8}, {11: 0.3, 1: 0.3}, {"Moon": 0.5, "Jupiter": 0.5},
  remedies=[("Family aarti together", "Thursdays", "C")],
  practical="one calm family meeting a week; no money arguments at meals",
  legacy="family_peace", src="BPHS 12 (2nd = family), 14 (4th = home)")
D("mother", "Mother and her support", "माता", "relationships",
  {4: 1.0}, {10: 0.3, 1: 0.2}, {"Moon": 0.9}, chara="MK", varga=("D12", [4]),
  sensitive="no predictions about a parent's death; speak of health-care periods only",
  remedies=[("Chandra mantra / Durga worship", "Mondays", "D")], practical="regular time, care and health checks for her",
  src="BPHS 14, 32 (MK), 6-7 (D12)")
D("father", "Father and his support", "पिता", "relationships",
  {9: 1.0, 10: 0.4}, {1: 0.2}, {"Sun": 0.9}, chara="PiK", varga=("D12", [9]),
  sensitive="no predictions about a parent's death",
  remedies=[("Surya arghya", "daily", "D"), ("Pitru tarpan on Amavasya (for ancestors)", "monthly", "D")],
  practical="respect, regular contact, help with his work or health",
  src="BPHS 20 (9th = father), 32 (PiK); 10th as father in some schools")
D("siblings", "Brothers and sisters", "भाई-बहन", "relationships",
  {3: 1.0, 11: 0.7}, {}, {"Mars": 0.8, "Jupiter": 0.3}, chara="BK", varga=("D3", [3, 11]),
  remedies=[("Hanuman Chalisa", "Tuesdays", "D")], practical="clear money terms with siblings; regular contact",
  src="BPHS 13 (3rd = younger), 22 (11th = elder), 32 (BK), 6-7 (D3)")
D("friends_networks", "Friends, networks, gains from people", "मित्र, नेटवर्क", "relationships",
  {11: 1.0}, {3: 0.4, 7: 0.3}, {"Jupiter": 0.4, "Mercury": 0.3, "Venus": 0.3}, arudha=["A11"],
  remedies=[("Ganesha worship", "Wednesdays", "C")], practical="give before asking; keep in touch; no lending to friends without terms",
  src="BPHS 22 (11th)")

# ---------------- home and assets
D("property_home", "Property and home", "संपत्ति, मकान", "assets",
  {4: 1.0}, {11: 0.4, 12: 0.3, 2: 0.3}, {"Mars": 0.5, "Venus": 0.3, "Moon": 0.3, "Saturn": 0.3},
  varga=("D4", [1, 4]), arudha=["A4"],
  remedies=[("A simple family prayer (Bhumi / Vastu pujan) before purchase or move, only if the family wishes; no costly ritual needed", "on a chosen muhurta", "D")],
  practical="legal title check; budget within means; compare 3 options; no heavy loans",
  legacy="property_home", kp="property_home", muhurta="griha_pravesh", src="BPHS 14 (4th), 6-7 (D4)")
D("vehicles_comforts", "Vehicles and comforts", "वाहन, सुख-सुविधा", "assets",
  {4: 1.0}, {11: 0.3}, {"Venus": 0.8}, varga=("D16", [1, 4]),
  remedies=[("Shukra mantra", "Fridays", "D")], practical="buy within budget; maintain and insure",
  src="BPHS 14, 6-7 (D16)")
D("inheritance_sudden", "Inheritance and sudden events", "विरासत, अचानक घटनाएं", "assets",
  {8: 1.0}, {2: 0.4, 11: 0.3}, {"Saturn": 0.5, "Rahu": 0.3, "Ketu": 0.3},
  sensitive="no predictions of death or accidents; frame as uncertainty and preparedness",
  remedies=[("Pitru tarpan on Amavasya", "monthly", "D")], practical="clear wills and documents; insurance; emergency fund",
  src="BPHS 19 (8th)")

# ---------------- learning and dharma
D("education_school", "Studies and exams", "पढ़ाई, परीक्षा", "learning",
  {4: 1.0, 5: 1.0}, {2: 0.4, 9: 0.4}, {"Mercury": 0.6, "Jupiter": 0.5}, varga=("D24", [1, 4, 5]),
  remedies=[("Saraswati vandana before study", "daily", "D")], practical="fixed study timetable, practice tests, sleep",
  legacy="education", kp="education", muhurta="study_start", src="BPHS 14, 16; 6-7 (D24)")
D("higher_education", "Higher education and research", "उच्च शिक्षा", "learning",
  {9: 1.0, 5: 0.7}, {4: 0.4, 12: 0.3}, {"Jupiter": 0.7, "Mercury": 0.3}, varga=("D24", [9]),
  remedies=[("Dakshinamurthy / Guru stotra", "Thursdays", "D")], practical="mentor, structured research plan, applications on time",
  src="BPHS 20 (9th = higher learning)")
D("luck_fortune", "Luck and fortune", "भाग्य", "learning",
  {9: 1.0}, {5: 0.5, 1: 0.4, 11: 0.3}, {"Jupiter": 0.7, "Sun": 0.3}, varga=("D9", [9]),
  remedies=[("Vishnu Sahasranama", "Thursdays", "D")], practical="respect teachers and elders; act on opportunities promptly",
  src="BPHS 20 (9th = bhagya)")
D("spirituality", "Spiritual growth and peace", "आध्यात्मिक उन्नति", "learning",
  {9: 1.0, 12: 1.0}, {4: 0.5, 5: 0.4, 8: 0.4}, {"Jupiter": 0.6, "Ketu": 0.6}, chara="AK", varga=("D20", [1, 9]),
  special=["karakamsa"], polarity=[TWELFTH_HELPS, KETU_HELPS],
  remedies=[("Guru mantra / ishta devata japa", "daily", "D")], practical="fixed daily sadhana time, a trusted teacher, seva",
  legacy="spiritual", src="BPHS 20, 23 (12th = moksha); Jaimini (karakamsa)")

# ---------------- conflict and travel
D("legal_disputes", "Court cases and disputes", "कोर्ट केस, विवाद", "conflict",
  {6: 1.0}, {7: 0.5, 12: 0.4, 8: 0.3, 11: 0.3}, {"Mars": 0.5, "Saturn": 0.4, "Sun": 0.2}, chara="GK",
  polarity=[UPACHAYA_MALEFIC, VIPAREETA],
  remedies=[("Hanuman Chalisa", "daily; 7 times on Tuesdays and Saturdays", "D"), ("Baglamukhi worship (with a teacher)", "as advised", "C")],
  practical="good lawyer, documents ready, try settlement where sensible",
  legacy="legal_dispute", kp="win_dispute", src="BPHS 17 (6th = litigation), 32 (GK)")
D("enemies_competition", "Enemies and competition", "शत्रु, प्रतियोगिता", "conflict",
  {6: 1.0}, {3: 0.5, 11: 0.4}, {"Mars": 0.6, "Sun": 0.3}, chara="GK", polarity=[UPACHAYA_MALEFIC],
  remedies=[("Hanuman Chalisa", "daily", "D")], practical="document everything; avoid open confrontation; build allies",
  legacy="enemies_competition", kp="win_dispute", src="BPHS 17, 34")
D("accidents_safety", "Safety and injuries (care only)", "सुरक्षा, चोट से बचाव", "conflict",
  {8: 1.0, 6: 0.5}, {1: 0.4, 3: 0.3}, {"Mars": 0.6, "Saturn": 0.4, "Rahu": 0.3}, varga=("D30", [1, 8]),
  sensitive="never predict an accident; only advise extra care in a period", score_mode="care_only",
  remedies=[("Hanuman Chalisa", "daily", "D")], practical="safe driving, helmets/seatbelts, rest when tired",
  src="BPHS 19; PD 14")
D("travel_foreign", "Foreign travel and settling abroad", "विदेश यात्रा, विदेश में बसना", "travel",
  {12: 1.0, 9: 0.7}, {3: 0.4, 7: 0.4, 8: 0.3}, {"Rahu": 0.6, "Saturn": 0.3, "Moon": 0.2},
  polarity=[TWELFTH_HELPS],
  remedies=[("Durga Saptashati path (Rahu)", "Saturdays", "D")], practical="documents early; language/credential tests; apply in the right window",
  legacy="foreign_travel", kp="foreign_travel_settle", muhurta="travel",
  src="BPHS 20 (9th = long journeys), 23 (12th = foreign lands); settling abroad is now its own area (immigration_settlement)")

# ---------------- added after the Dec 2026 completeness review (ChatGPT A4, Gemini): finer areas,
# each with a parent so a client can ask broadly ('money') or narrowly ('insurance').
SAFETY_FIRST = "safety first: no chart reading decides this; give the helpline and practical steps only"
D("separation_divorce", "Separation and divorce", "अलगाव, तलाक", "relationships",
  {7: 1.0}, {8: 0.4, 12: 0.4, 2: 0.3}, {"Venus": 0.5}, arudha=["UL", "A7"], parent="marital_harmony", score_mode="care_only",
  sensitive="never predict divorce; support the person's own decision; legal advice and counselling first",
  remedies=[("Gauri-Shankar prayer for peace of mind", "Mondays", "D")], practical="counselling, a lawyer for rights, children's wellbeing first",
  src="BPHS 18 (7th), Jaimini UL", keywords=["divorce", "talaq", "separation", "alag"])
D("in_laws", "In-laws", "ससुराल", "relationships",
  {4: 0.6, 10: 0.6}, {7: 0.5, 2: 0.3}, {"Moon": 0.3, "Saturn": 0.3}, parent="family_harmony",
  remedies=[], practical="agree boundaries as a couple first; calm, respectful, brief talks",
  src="bhavat bhavam: 4th from 7th (spouse's mother) = 10th, 9th from 7th (spouse's father) = 3rd", keywords=["in-laws", "sasural", "saas"])
D("intimacy_wellbeing", "Closeness and intimacy in the couple", "दाम्पत्य निकटता", "relationships",
  {7: 1.0}, {12: 0.6, 8: 0.3}, {"Venus": 0.8, "Mars": 0.3}, parent="marital_harmony",
  sensitive="private: no explicit detail, consent always, medical help for physical problems",
  remedies=[], practical="talk openly, rest, health check if a physical issue, couple counselling if needed",
  src="BPHS 23 (12th = bed pleasures), 18 (7th)", keywords=["intimacy"])
D("elder_care", "Caring for elderly parents", "बुज़ुर्ग माता-पिता की देखभाल", "relationships",
  {4: 0.8, 9: 0.8}, {12: 0.4, 6: 0.3}, {"Moon": 0.4, "Sun": 0.4, "Saturn": 0.3}, parent="family_harmony",
  sensitive="never predict a parent's death or illness; care and planning only",
  remedies=[], practical="share care among siblings in writing; medical papers, insurance and wills in order; respite for the carer",
  src="BPHS 14 (4th mother), 20 (9th father)", keywords=["parents care", "elder care", "budhape"])
D("grief_loss", "Grief and loss", "शोक, बिछोह", "mind",
  {4: 0.8, 12: 0.8}, {8: 0.5, 1: 0.3}, {"Moon": 0.8, "Saturn": 0.3}, ref="moon", parent="mental_health", score_mode="care_only",
  sensitive="never say a death was destined; never predict more loss; support and professional help",
  remedies=[("Gita chapter 2 reading", "daily", "D")], practical="talk to people you trust, grief support, routines, see a doctor if sleep or appetite fail for weeks",
  src="BPHS 14 (4th = peace), 23 (12th = loss)", keywords=["grief", "loss", "death in family", "shok"])
D("loneliness", "Loneliness and isolation", "अकेलापन", "relationships",
  {11: 0.8, 4: 0.6}, {3: 0.4, 12: 0.4}, {"Moon": 0.6, "Mercury": 0.3}, ref="moon", parent="friends_networks",
  remedies=[], practical="one regular group activity; call one person a day; volunteer",
  src="BPHS 22 (11th = friends), 14 (4th)", keywords=["lonely", "akela", "loneliness"])
D("addiction_recovery", "Addiction and recovery", "लत से मुक्ति", "body",
  {12: 0.8, 6: 0.8}, {1: 0.5, 4: 0.4}, {"Moon": 0.5, "Rahu": 0.5, "Venus": 0.3}, parent="health_physical", score_mode="care_only",
  sensitive="never blame planets; treatment and support groups first; never stop alcohol suddenly without a doctor",
  remedies=[], practical="doctor or de-addiction centre; support group; remove triggers; a person to call",
  src="BPHS 17, 23", keywords=["addiction", "nasha", "alcohol", "sharab", "smoking", "gambling"])
D("sleep_recovery", "Sleep and recovery", "नींद", "body",
  {12: 1.0}, {4: 0.5, 6: 0.3}, {"Moon": 0.6, "Saturn": 0.3}, ref="moon", parent="health_physical",
  sensitive="if poor sleep lasts weeks, see a doctor (CBT for insomnia first)",
  remedies=[], practical="fixed wake time, no screens in bed, daylight in the morning",
  src="BPHS 23 (12th = sleep, bed)", keywords=["sleep", "neend", "insomnia"])
D("fitness_nutrition", "Fitness and food", "फिटनेस, आहार", "body",
  {1: 1.0, 6: 0.6}, {3: 0.4}, {"Sun": 0.4, "Mars": 0.5, "Moon": 0.3}, parent="health_physical",
  sensitive="no fasting or diet rules for anyone with a medical condition, pregnancy or an eating problem without a doctor",
  remedies=[], practical="150 minutes of movement a week, strength twice, plain home food",
  src="BPHS 11 (1st = body), 17", keywords=["fitness", "weight", "gym", "diet"])
D("burnout_stress", "Work stress and burnout", "काम का तनाव", "mind",
  {6: 0.8, 10: 0.6}, {4: 0.5, 12: 0.4}, {"Saturn": 0.4, "Moon": 0.5}, parent="mental_health",
  sensitive="persistent exhaustion: see a doctor; never quit treatment for remedies",
  remedies=[], practical="fixed off-hours, one day off, talk to your manager about load, real breaks",
  src="BPHS 17 (6th = service, strain), 21 (10th)", keywords=["burnout", "work stress", "thakan"])
D("healthy_ageing", "Healthy ageing", "स्वस्थ बुढ़ापा", "body",
  {1: 0.8, 8: 0.5}, {6: 0.4}, {"Saturn": 0.5, "Sun": 0.3}, parent="health_physical",
  sensitive="never predict lifespan; regular check-ups only",
  remedies=[], practical="yearly check-ups, strength and balance exercise, social ties",
  src="BPHS 11, 19", keywords=["old age", "ageing"])
D("domestic_safety", "Safety at home (abuse, threats)", "घर में सुरक्षा", "relationships",
  {4: 1.0, 7: 0.8}, {}, {}, parent="family_harmony", score_mode="safety_only", sensitive=SAFETY_FIRST,
  remedies=[], practical="call 112 in danger; Women Helpline 181; a safe person and a safe place; keep documents ready",
  src="modern safeguarding; no astrological scoring", keywords=["abuse", "violence", "maarpeet", "unsafe at home"])
D("fraud_cyber", "Fraud and online safety", "धोखाधड़ी, साइबर सुरक्षा", "money",
  {2: 0.6, 12: 0.6}, {8: 0.4, 3: 0.3}, {"Mercury": 0.5, "Rahu": 0.4}, parent="expenses_losses", score_mode="care_only",
  sensitive="if money was taken: call 1930 or cybercrime.gov.in at once; never pay to 'remove a curse'",
  remedies=[], practical="two-factor login, never share OTPs, verify every payment request by phone",
  src="BPHS 23 (12th = losses), Rahu = deception (BPHS 3)", keywords=["fraud", "scam", "dhokha", "cyber", "otp"])
D("insurance_protection", "Insurance and protection", "बीमा, सुरक्षा कवच", "money",
  {8: 0.6, 2: 0.6}, {4: 0.4, 11: 0.3}, {"Saturn": 0.4, "Jupiter": 0.4}, parent="savings_retention",
  remedies=[], practical="health and term cover first; an emergency fund of 3-6 months",
  src="BPHS 19 (8th = joint/insured money), 12 (2nd)", keywords=["insurance", "bima"])
D("tax_compliance", "Tax and paperwork", "टैक्स, कागज़ात", "money",
  {6: 0.6, 10: 0.5}, {2: 0.4, 8: 0.4}, {"Saturn": 0.5, "Mercury": 0.4, "Sun": 0.3}, parent="government_authority",
  remedies=[], practical="file on time with a qualified accountant; keep every receipt",
  src="BPHS 17 (6th = dues), 21 (10th = state)", keywords=["tax", "itr", "gst", "notice"])
D("inheritance_disputes", "Inheritance and family property disputes", "पैतृक संपत्ति विवाद", "assets",
  {8: 0.8, 4: 0.8}, {6: 0.6, 2: 0.3}, {"Saturn": 0.4, "Mars": 0.4}, parent="inheritance_sudden",
  sensitive="never predict a death; legal advice first",
  remedies=[], practical="papers in order, a lawyer, written settlement among heirs",
  src="BPHS 19 (8th), 14 (4th), 17 (6th = disputes)", keywords=["inheritance dispute", "jaydad", "partition"])
D("home_construction", "Building or renovating a home", "घर बनाना, मरम्मत", "assets",
  {4: 1.0}, {11: 0.4, 12: 0.3, 3: 0.3}, {"Mars": 0.6, "Saturn": 0.3, "Venus": 0.3}, varga=("D4", [1, 4]), parent="property_home",
  remedies=[("A simple family Bhumi pujan before starting, only if the family wishes; no costly ritual needed", "on a chosen muhurta", "D")], practical="approved plan, licensed contractor, written contract, 15% buffer",
  muhurta="griha_pravesh", src="BPHS 14; Mars = land (BPHS 3)", keywords=["construction", "renovation", "makaan banana"])
D("rental_tenancy", "Renting and tenancy", "किराया", "assets",
  {4: 0.8}, {7: 0.5, 6: 0.4}, {"Moon": 0.3, "Saturn": 0.3}, parent="property_home",
  remedies=[], practical="registered rent agreement, police verification, receipts for every payment",
  src="BPHS 14 (4th = dwelling), 7th = the other party", keywords=["rent", "kiraya", "tenant", "landlord"])
D("relocation", "Moving city", "शहर बदलना", "travel",
  {4: 0.6, 3: 0.6}, {12: 0.5, 9: 0.4}, {"Moon": 0.4, "Rahu": 0.3}, parent="travel_foreign",
  remedies=[], practical="job or school fixed first, one visit before moving, budget for 3 months",
  src="BPHS 13 (3rd = short journeys), 14 (4th = home)", keywords=["shifting", "relocation", "transfer", "move city"])
D("immigration_settlement", "Settling abroad (visa, residence)", "विदेश में बसना", "travel",
  {12: 1.0, 4: 0.5}, {9: 0.5, 7: 0.3}, {"Rahu": 0.6, "Saturn": 0.4, "Moon": 0.2}, varga=("D4", [12]),
  polarity=[TWELFTH_HELPS], parent="travel_foreign",
  remedies=[], practical="official channels only, licensed advisers, documents and language tests early",
  src="BPHS 23 (12th = foreign lands); D4 12th = leaving the home base", keywords=["pr", "visa", "settle abroad", "green card", "immigration"])
D("entrepreneurship", "Starting a venture", "नया काम शुरू करना", "work",
  {3: 0.8, 10: 0.8, 7: 0.6}, {11: 0.5, 1: 0.4}, {"Mars": 0.4, "Mercury": 0.4, "Sun": 0.3}, varga=("D10", [1, 10]), parent="business",
  remedies=[], practical="test with real customers before quitting; 12 months' cash; written partner terms",
  src="BPHS 13 (3rd = initiative), 21, 18", keywords=["startup", "new business", "venture"])
D("leadership", "Leadership and managing people", "नेतृत्व", "work",
  {10: 1.0, 1: 0.5}, {6: 0.4, 11: 0.4}, {"Sun": 0.7, "Jupiter": 0.3}, chara="AmK", varga=("D10", [1, 10]), parent="career_job",
  remedies=[], practical="clear goals, weekly one-to-ones, credit given in public, feedback in private",
  src="BPHS 21; Sun = authority (BPHS 3)", keywords=["leadership", "manager", "team"])
D("sales_negotiation", "Sales and negotiation", "बिक्री, मोलभाव", "work",
  {3: 0.8, 7: 0.8}, {2: 0.5, 11: 0.4}, {"Mercury": 0.8}, parent="business",
  remedies=[], practical="prepare your walk-away number; listen first; follow up in writing",
  src="BPHS 13 (3rd), 18 (7th = trade, dealings)", keywords=["sales", "negotiation", "deal"])
D("public_image_online", "Public image, social media, persona", "सार्वजनिक छवि, सोशल मीडिया", "work",
  {10: 0.8, 3: 0.6}, {1: 0.4, 11: 0.4}, {"Sun": 0.4, "Mercury": 0.4, "Rahu": 0.3}, arudha=["AL"], parent="status_reputation",
  remedies=[], practical="post one useful thing on a fixed schedule; never argue in public; protect your accounts",
  src="Jaimini AL (how the world sees you), BPHS 13 (3rd = media)", keywords=["instagram", "social media", "followers", "image", "persona", "fame"])
D("competitive_exams", "Competitive exams", "प्रतियोगी परीक्षा", "learning",
  {6: 0.8, 4: 0.6, 5: 0.6}, {11: 0.4, 9: 0.3}, {"Mercury": 0.5, "Jupiter": 0.4, "Mars": 0.3}, varga=("D24", [1, 4, 5]), parent="education_school",
  polarity=[UPACHAYA_MALEFIC], remedies=[], practical="mock tests every week, error log, spaced revision, sleep before the exam",
  src="BPHS 17 (6th = competition), 14, 16", keywords=["upsc", "ssc", "neet", "jee", "competitive exam", "sarkari exam"])
D("creative_expression", "Creative work (art, writing, music)", "रचनात्मक काम", "learning",
  {5: 1.0, 3: 0.6}, {12: 0.3, 2: 0.3}, {"Venus": 0.6, "Moon": 0.4, "Mercury": 0.3}, parent="higher_education",
  remedies=[("Saraswati vandana before practice", "daily", "D")], practical="a daily practice block; finish and share small pieces",
  src="BPHS 16 (5th = intelligence, arts), 13 (3rd = skills)", keywords=["art", "music", "writing", "creative", "kala"])
D("purpose_meaning", "Purpose and meaning", "जीवन का उद्देश्य", "learning",
  {9: 0.8, 1: 0.6, 5: 0.5}, {10: 0.4, 12: 0.3}, {"Jupiter": 0.5, "Sun": 0.4}, chara="AK", varga=("D9", [1, 9]),
  special=["karakamsa"], parent="spirituality",
  remedies=[], practical="write what matters most to you; give one hour a week to it",
  src="BPHS 20 (9th = dharma); Jaimini karakamsa", keywords=["purpose", "meaning", "direction", "uddeshya"])
D("community_belonging", "Community and belonging", "समुदाय", "relationships",
  {11: 1.0}, {3: 0.4, 9: 0.4}, {"Saturn": 0.4, "Jupiter": 0.3}, parent="friends_networks",
  remedies=[], practical="one group that meets regularly (worship, sport, volunteer)",
  src="BPHS 22 (11th = groups)", keywords=["community", "samaj"])
D("service_giving", "Service and giving", "सेवा, दान", "learning",
  {9: 0.8, 12: 0.6}, {11: 0.4, 6: 0.4}, {"Jupiter": 0.5, "Saturn": 0.3}, parent="spirituality", polarity=[TWELFTH_HELPS],
  remedies=[], practical="a fixed small share of income or time for a cause you check first",
  src="BPHS 20 (9th = dharma), 23 (12th = giving)", keywords=["charity", "daan", "seva", "volunteer"])
D("pets_animals", "Pets and animal care", "पालतू जीव", "relationships",
  {6: 0.8}, {4: 0.3}, {"Mercury": 0.3, "Saturn": 0.3}, parent="family_harmony",
  remedies=[], practical="a vet you trust, vaccinations, daily walks",
  src="BPHS 17 (6th = small animals)", keywords=["pet", "dog", "cat"])
D("productivity_time", "Time and productivity", "समय, उत्पादकता", "work",
  {3: 0.6, 6: 0.6, 10: 0.6}, {1: 0.3}, {"Mercury": 0.5, "Saturn": 0.5}, parent="career_job",
  remedies=[], practical="plan tomorrow tonight; one deep-work block a day; phone in another room",
  src="BPHS 13, 17, 21", keywords=["productivity", "time management", "procrastination", "laziness"])

D("general", "Overall wellbeing", "समग्र कल्याण", "self",
  {1: 1.0}, {4: 0.4, 9: 0.4, 10: 0.4, 11: 0.4}, {"Sun": 0.4, "Moon": 0.4, "Jupiter": 0.4}, ref="both",
  remedies=[("Daily prayer of your ishta devata", "morning", "D")], practical="sleep, health, savings and relationships basics",
  legacy="general", src="BPHS 11")



# Outcome-specific sides (re-review MUST 1). Many houses have two faces: the 6th is beating rivals AND
# having disputes; the 12th is foreign residence AND loss. Each area names what its helping planets bring
# (constructive) and what its pressing planets bring (adverse), so a reading reports both instead of one
# net number. Fallback: "what supports this" / "what presses on this".
SIDES = {
    "debt_loans": ("ability to repay and to get fair credit", "pressure of borrowing and dues"),
    "expenses_losses": ("spending that builds (home, learning, giving)", "leaks and losses"),
    "savings_retention": ("keeping and growing savings", "drains on savings"),
    "money_income": ("earning power and gains", "irregular or blocked income"),
    "legal_disputes": ("winning or settling cases", "getting pulled into disputes"),
    "enemies_competition": ("strength to compete and win", "rivalry and hostility"),
    "competitive_exams": ("strength to compete and clear exams", "stress and setbacks in exams"),
    "travel_foreign": ("chances to go abroad", "costs and uprooting of travel"),
    "immigration_settlement": ("chances to settle abroad", "costs, delays and loneliness of moving"),
    "inheritance_sudden": ("joint money and inheritance", "sudden changes and disruption"),
    "inheritance_disputes": ("fair share and settlement", "disputes among heirs"),
    "marital_harmony": ("closeness and support in marriage", "friction and distance"),
    "separation_divorce": ("calm, fair handling of the decision", "conflict and strain"),
    "marriage_timing": ("support for marriage", "delays and obstacles"),
    "love_romance": ("attraction and affection", "confusion and heartbreak"),
    "career_job": ("work, rise and recognition", "pressure, delays and changes at work"),
    "business": ("trade and partnerships that grow", "losses and partner trouble"),
    "entrepreneurship": ("initiative and backing for a venture", "risk and overreach"),
    "siblings": ("help and courage from siblings", "rivalry with siblings"),
    "friends_networks": ("helpful friends and gains", "costly friends and over-ambition"),
    "spirituality": ("inner growth and letting go", "restlessness and isolation"),
    "property_home": ("home and property", "property trouble and unrest at home"),
    "status_reputation": ("respect and standing", "criticism and loss of face"),
    "public_image_online": ("reach and good name", "trolling and over-exposure"),
    "government_authority": ("support from authority", "trouble with authority"),
    "children_conception": ("support for children", "delays and worries"),
    "family_harmony": ("family support", "family friction"),
    "education_school": ("learning and results", "distraction and setbacks"),
    "higher_education": ("higher study and research", "breaks and obstacles in study"),
    "speech_communication": ("clear, kind speech", "harsh or careless words"),
    "self_personality": ("confidence and health of self", "self-doubt and strain"),
}

SIDES.update({
    "health_physical": ("recovery and vitality", "strain on the body"),
    "mental_health": ("calm and resilience", "worry and low mood"),
    "accidents_safety": ("care and protection", "risk moments"),
    "vehicles_comforts": ("comforts and vehicles", "costs and wear"),
    "mother": ("closeness with mother", "worry or distance"),
    "father": ("support from father", "friction or distance"),
    "children_wellbeing": ("bond with children", "worries about children"),
    "luck_fortune": ("support from fortune and elders", "missed chances"),
    "general": ("what supports your life overall", "what presses on it"),
    "in_laws": ("good ties with in-laws", "friction with in-laws"),
    "intimacy_wellbeing": ("closeness", "distance"),
    "elder_care": ("strength to care", "strain of caring"),
    "grief_loss": ("comfort and support", "weight of loss"),
    "loneliness": ("connection", "isolation"),
    "addiction_recovery": ("strength to recover", "pull of the habit"),
    "sleep_recovery": ("rest", "restless nights"),
    "fitness_nutrition": ("energy and fitness", "strain and low energy"),
    "burnout_stress": ("recovery from work", "work strain"),
    "healthy_ageing": ("vitality with age", "wear with age"),
    "domestic_safety": ("safety", "danger"),
    "fraud_cyber": ("alertness and protection", "exposure to fraud"),
    "insurance_protection": ("cover and buffers", "gaps in protection"),
    "tax_compliance": ("order in papers", "notices and penalties"),
    "home_construction": ("building smoothly", "delays and overruns"),
    "rental_tenancy": ("fair rent deals", "rent disputes"),
    "relocation": ("a good move", "costs and unsettling"),
    "leadership": ("ability to lead", "friction with teams"),
    "sales_negotiation": ("winning deals", "lost or bad deals"),
    "creative_expression": ("creative flow", "blocks"),
    "purpose_meaning": ("clarity of purpose", "drift"),
    "community_belonging": ("belonging", "feeling left out"),
    "service_giving": ("giving that helps", "giving beyond means"),
    "pets_animals": ("care for animals", "worries about pets"),
    "productivity_time": ("focus and output", "scatter and delay"),
})


def build():
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from problems import PROBLEMS
    for k, d in Dm.items():
        d["sides"] = list(SIDES.get(k, ("what supports this", "what presses on this")))
    for k, d in Dm.items():           # inherit legacy keywords so text detection keeps working
        if d["legacy"] and d["legacy"] in PROBLEMS:
            d["keywords"] = sorted(set(d["keywords"]) | set(PROBLEMS[d["legacy"]]["keywords"]))
    meta = {"version": "2.0", "hierarchy": "areas may name a parent area", "date": "2026-12-05", "count": len(Dm),
            "weights_note": "house and karaka weights are expert priors from the cited chapters, not fitted to outcomes",
            "chara_karakas": {"AK": "self", "AmK": "career", "BK": "siblings", "MK": "mother",
                              "PiK": "father", "PK": "children", "GK": "enemies, disease", "DK": "spouse"}}
    path = os.path.join(os.path.dirname(__file__), "domains.json")
    json.dump({"_meta": meta, **Dm}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return path


if __name__ == "__main__":
    print(build(), len(Dm), "domains")
