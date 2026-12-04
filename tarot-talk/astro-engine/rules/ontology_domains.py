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
  remedies    area-specific practices (name, how, tier) + the practical action
  legacy      the old rules/problems.py key this replaces (kept for compatibility)
"""
import json
import os

Dm = {}


def D(id, en, hi, group, prim, sec, karakas, *, ref="lagna", chara=None, varga=None, arudha=(),
      special=(), polarity=(), sensitive=None, remedies=(), practical="", legacy=None, kp=None,
      muhurta=None, keywords=(), src="", gender_karaka=False, invert=False):
    Dm[id] = dict(en=en, hi=hi, group=group, houses=dict(primary=prim, secondary=sec), reference=ref,
                  karakas=karakas, gender_karaka=gender_karaka, chara=chara, varga=varga,
                  arudha=list(arudha), special=list(special), polarity=list(polarity), sensitive=sensitive,
                  remedies=[dict(name=n, how=h, tier=t) for n, h, t in remedies], practical=practical,
                  legacy=legacy, kp=kp, muhurta=muhurta, keywords=list(keywords), src=src, invert=invert)


UPACHAYA_MALEFIC = "natural malefics occupying 3/6/10/11 count as helping (upachaya rule, BPHS 34 / PD 8)"
VIPAREETA = "lord of 6/8/12 placed in 6/8/12 counts as helping (vipareeta raja yoga, BPHS 36 / PD 6)"
DUSTHANA_LORD_HURTS = "lords of 6/8 are extra negative for this area"
TWELFTH_HELPS = "12th lord and 12th-house occupants count as helping (foreign/moksha matters)"
KETU_HELPS = "Ketu counts as helping (moksha karaka)"
MARAKA_CARE = "maraka (2nd/7th lord) in its own period = health-care period only, never a death prediction"

# ---------------- self, body, mind
D("self_personality", "Self, confidence, personality", "स्वयं, आत्मविश्वास, व्यक्तित्व", "self",
  {1: 1.0}, {9: 0.4, 5: 0.3}, {"Sun": 0.6, "Moon": 0.4}, ref="both", chara="AK", varga=("D9", [1]), arudha=["AL"],
  remedies=[("Surya arghya at sunrise", "daily, 40 days", "B")],
  practical="one daily commitment kept without fail; exercise; clear goals",
  legacy="general", keywords=["confidence", "personality", "self", "aatmavishwas", "आत्मविश्वास"],
  src="BPHS 11 (1st house), 32 (AK)")
D("health_physical", "Physical health", "शारीरिक स्वास्थ्य", "body",
  {1: 1.0, 6: 0.8}, {8: 0.6, 12: 0.3}, {"Sun": 0.6, "Moon": 0.4}, ref="both", chara="GK",
  varga=("D30", [1, 6]), polarity=[DUSTHANA_LORD_HURTS, MARAKA_CARE],
  sensitive="never predict death, longevity or a specific disease; say 'health-care period'; doctor first",
  remedies=[("Mahamrityunjaya mantra", "त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम्। उर्वारुकमिव बन्धनान्मृत्योर्मुक्षीय माऽमृतात्॥ (Rigveda 7.59.12) - 108 daily", "A"),
            ("Aditya Hridayam", "Sunday mornings", "B")],
  practical="see a qualified doctor first; follow treatment, sleep, food and movement - remedies only support",
  legacy="health", kp="recovery_from_illness", src="BPHS 11, 17 (6th), 19 (8th); PD 14 (diseases); BPHS 6-7 (D30)")
D("mental_health", "Mind, stress and emotional balance", "मन, तनाव, भावनात्मक संतुलन", "mind",
  {4: 1.0, 1: 0.5}, {5: 0.4, 12: 0.4, 8: 0.3}, {"Moon": 0.8, "Mercury": 0.5, "Jupiter": 0.3}, ref="moon",
  varga=("D9", [4]), polarity=[DUSTHANA_LORD_HURTS],
  sensitive="never diagnose; if low mood lasts over two weeks or there is any thought of self-harm, see a professional now",
  remedies=[("Om Namah Shivaya with slow breathing", "15 minutes every morning", "B"),
            ("Chandra mantra on Mondays", "108", "B")],
  practical="sleep routine, daylight, exercise, talk to someone trusted; counsellor if it persists",
  legacy="mental_peace", src="BPHS 11, 14 (4th = mind), 32 (Moon = manas)")
D("speech_communication", "Speech and communication", "वाणी, संवाद", "self",
  {2: 1.0, 3: 0.7}, {1: 0.3, 10: 0.3}, {"Mercury": 0.8, "Jupiter": 0.3}, varga=("D1", [2]),
  remedies=[("Saraswati vandana", "daily before work", "B"), ("Budha mantra", "Wednesdays, 108", "B")],
  practical="say the point first; practise short, factual speaking; listen fully before replying",
  src="BPHS 12 (2nd = speech), 13 (3rd = communication)")

# ---------------- money
D("money_income", "Earning and income", "कमाई, आय", "money",
  {11: 1.0, 2: 0.8}, {10: 0.5, 9: 0.4, 5: 0.3}, {"Jupiter": 0.6, "Venus": 0.3, "Mercury": 0.3},
  varga=("D2", [1, 2, 11]), arudha=["A11", "A2"], special=["indu_lagna", "2nd_and_11th_from_AL"],
  remedies=[("Sri Suktam (Lakshmi)", "Fridays", "A"), ("Kubera mantra", "ॐ यक्षाय कुबेराय वैश्रवणाय धनधान्याधिपतये - 108 on Thursdays", "B")],
  practical="build one steady income source; price your work properly; track every inflow",
  legacy="money_debt", kp="business_gain", src="BPHS 12 (2nd), 22 (11th), 6-7 (D2), 29 (arudha); PD 6 (dhana yogas)")
D("savings_retention", "Saving and keeping money", "बचत, पैसा टिकना", "money",
  {2: 1.0, 11: 0.5}, {12: -0.6, 4: 0.3, 9: 0.3}, {"Jupiter": 0.6, "Venus": 0.3}, varga=("D2", [1, 2]),
  arudha=["A2"], special=["2nd_and_12th_from_AL"],
  polarity=["a negative secondary weight means strength there drains this area (12th = outflow)"],
  remedies=[("Sri Suktam / Lakshmi puja", "Fridays", "A"), ("Kanakadhara Stotram", "Fridays", "B")],
  practical="pay yourself first: move a fixed share to savings the day income arrives; separate business and personal money",
  src="BPHS 12 (2nd = accumulated wealth), 23 (12th = expenditure)")
D("debt_loans", "Debt and loans", "कर्ज, ऋण", "money",
  {6: 1.0}, {8: 0.5, 12: 0.4, 2: 0.4, 11: 0.3}, {"Mars": 0.5, "Saturn": 0.4, "Jupiter": 0.3},
  polarity=[UPACHAYA_MALEFIC, VIPAREETA],
  remedies=[("Rin Mochan Mangal Stotra", "Tuesdays, 11 weeks", "B"), ("Hanuman Chalisa", "daily", "B")],
  practical="list all debts with rates; keep minimum payments current; attack the costliest first; negotiate settlements",
  legacy="money_debt", src="BPHS 17 (6th = debts), 34 (upachaya), 36 (vipareeta); Rin Mochan: Skanda Purana attribution (B)")
D("expenses_losses", "Expenses and losses", "खर्च, हानि", "money",
  {12: 1.0}, {2: 0.4, 8: 0.4}, {"Saturn": 0.4, "Venus": 0.3, "Ketu": 0.3},
  polarity=["benefic influence on the 12th = spending on good causes; malefic influence = losses"],
  remedies=[("Kanakadhara Stotram", "Fridays", "B"), ("Saturday seva to workers", "weekly", "B")],
  practical="monthly cap on discretionary spending; 24-hour rule before any big purchase",
  src="BPHS 23 (12th = expenditure, losses). Not inverted: benefic influence on the 12th = spending on good causes (+), malefic influence = losses/leakage (-)")

# ---------------- work
D("career_job", "Job and career", "नौकरी, करियर", "work",
  {10: 1.0, 6: 0.6}, {2: 0.4, 11: 0.4, 1: 0.3}, {"Sun": 0.5, "Saturn": 0.5, "Mercury": 0.3, "Jupiter": 0.3},
  chara="AmK", varga=("D10", [1, 10]), arudha=["A10"],
  remedies=[("Surya arghya + Aditya Hridayam", "daily, 40 days", "B")],
  practical="update skills and CV, deliver visible results, network, apply on good days",
  legacy="career_job", kp="job_career", muhurta="business_start", src="BPHS 21 (10th), 6-7 (D10), 32 (AmK)")
D("business", "Business and trade", "व्यापार", "work",
  {7: 1.0, 10: 0.8}, {11: 0.6, 2: 0.4, 3: 0.3}, {"Mercury": 0.6, "Jupiter": 0.3, "Venus": 0.3},
  varga=("D10", [7, 10]), arudha=["A7", "A10"],
  remedies=[("Ganesha + Lakshmi puja at the workplace", "Wednesday/Friday morning", "B")],
  practical="review pricing, costs and customers; fix cash flow before expanding; written partnership terms",
  legacy="business_loss", kp="business_gain", muhurta="business_start", src="BPHS 18 (7th = trade), 21 (10th)")
D("status_reputation", "Respect, status, reputation", "मान-सम्मान, प्रतिष्ठा", "work",
  {10: 1.0, 1: 0.7}, {11: 0.4, 9: 0.4}, {"Sun": 0.7, "Jupiter": 0.4}, varga=("D10", [1, 10]), arudha=["AL", "A10"],
  remedies=[("Surya arghya + Aditya Hridayam", "daily", "B")],
  practical="speak early and briefly with facts; keep every promise; visible consistent work",
  legacy="reputation", src="BPHS 21, 29 (AL = image)")
D("government_authority", "Dealings with government and authority", "सरकार, अधिकारी", "work",
  {10: 1.0, 9: 0.5}, {6: 0.4, 11: 0.3}, {"Sun": 0.9}, varga=("D10", [10]),
  remedies=[("Surya arghya", "daily", "B")], practical="keep documents complete; follow procedure; respectful persistence",
  src="BPHS 3, 32 (Sun = king/government)")

# ---------------- love and family
D("love_romance", "Love and romance", "प्रेम, रोमांस", "relationships",
  {5: 1.0, 7: 0.6}, {11: 0.4, 12: 0.3}, {"Venus": 0.8, "Moon": 0.3, "Mars": 0.3},
  varga=("D9", [5, 7]), arudha=["A7"],
  remedies=[("Shukra mantra", "Fridays, 108", "B"), ("Radha-Krishna or Gauri-Shankar worship", "Fridays/Mondays", "C")],
  practical="honest communication, shared time, respect boundaries",
  src="BPHS 16 (5th = romance), 18 (7th); PD 16")
D("marriage_timing", "Getting married, delays", "विवाह, देरी", "relationships",
  {7: 1.0}, {2: 0.5, 11: 0.5, 1: 0.3}, {"Venus": 0.8}, gender_karaka=True, chara="DK",
  varga=("D9", [1, 7]), arudha=["UL", "A7"],
  remedies=[("Katyayani mantra (for a bride-to-be)", "ॐ कात्यायनि महामाये महायोगिन्यधीश्वरि। नन्दगोपसुतं देवि पतिं मे कुरु ते नमः॥ (Bhagavata 10.22.4) - 108 daily for 40 days", "B"),
            ("For a groom-to-be", "पत्नीं मनोरमां देहि मनोवृत्तानुसारिणीम्। तारिणीं दुर्गसंसारसागरस्य कुलोद्भवाम्॥ (Durga Saptashati, Argala) - 108 daily for 40 days", "B")],
  practical="widen the search, involve family and trusted matchmakers, meet people",
  legacy="marriage_delay", kp="marriage", muhurta="marriage", src="BPHS 18, 30 (upapada), 32 (DK); K.N. Rao double transit")
D("marital_harmony", "Married life harmony", "वैवाहिक सुख", "relationships",
  {7: 1.0, 2: 0.6, 12: 0.5}, {4: 0.4, 8: 0.4, 1: 0.3}, {"Venus": 0.7, "Moon": 0.3}, gender_karaka=True, chara="DK",
  varga=("D9", [1, 7]), arudha=["UL"], special=["2nd_from_UL"],
  remedies=[("Uma-Maheshwar puja (couple together)", "on a Monday or Pradosh", "B")],
  practical="weekly calm talk at a fixed time; couples counselling if conflict repeats",
  legacy="marital_discord", kp="marriage", src="BPHS 18, 30 (2nd from UL = sustenance of marriage)")
D("children_conception", "Having children", "संतान प्राप्ति", "relationships",
  {5: 1.0}, {9: 0.5, 2: 0.3, 11: 0.3}, {"Jupiter": 0.8}, chara="PK", varga=("D7", [1, 5]), arudha=["A5"],
  sensitive="never predict childlessness; medical consultation first",
  remedies=[("Santan Gopal mantra", "ॐ देवकीसुत गोविन्द वासुदेव जगत्पते। देहि मे तनयं कृष्ण त्वामहं शरणं गतः॥ - 108 daily", "B")],
  practical="consult a fertility specialist; both partners' health checks",
  legacy="children", kp="children", src="BPHS 16 (5th), 6-7 (D7), 32 (PK)")
D("children_wellbeing", "Children's wellbeing and relationship", "संतान का सुख", "relationships",
  {5: 1.0}, {9: 0.4, 11: 0.3}, {"Jupiter": 0.8}, chara="PK", varga=("D7", [5]),
  remedies=[("Guru mantra / Vishnu worship", "Thursdays", "B")],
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
  remedies=[("Chandra mantra / Durga worship", "Mondays", "B")], practical="regular time, care and health checks for her",
  src="BPHS 14, 32 (MK), 6-7 (D12)")
D("father", "Father and his support", "पिता", "relationships",
  {9: 1.0, 10: 0.4}, {1: 0.2}, {"Sun": 0.9}, chara="PiK", varga=("D12", [9]),
  sensitive="no predictions about a parent's death",
  remedies=[("Surya arghya", "daily", "B"), ("Pitru tarpan on Amavasya (for ancestors)", "monthly", "B")],
  practical="respect, regular contact, help with his work or health",
  src="BPHS 20 (9th = father), 32 (PiK); 10th as father in some schools")
D("siblings", "Brothers and sisters", "भाई-बहन", "relationships",
  {3: 1.0, 11: 0.7}, {}, {"Mars": 0.8, "Jupiter": 0.3}, chara="BK", varga=("D3", [3, 11]),
  remedies=[("Hanuman Chalisa", "Tuesdays", "B")], practical="clear money terms with siblings; regular contact",
  src="BPHS 13 (3rd = younger), 22 (11th = elder), 32 (BK), 6-7 (D3)")
D("friends_networks", "Friends, networks, gains from people", "मित्र, नेटवर्क", "relationships",
  {11: 1.0}, {3: 0.4, 7: 0.3}, {"Jupiter": 0.4, "Mercury": 0.3, "Venus": 0.3}, arudha=["A11"],
  remedies=[("Ganesha worship", "Wednesdays", "C")], practical="give before asking; keep in touch; no lending to friends without terms",
  src="BPHS 22 (11th)")

# ---------------- home and assets
D("property_home", "Property and home", "संपत्ति, मकान", "assets",
  {4: 1.0}, {11: 0.4, 12: 0.3, 2: 0.3}, {"Mars": 0.5, "Venus": 0.3, "Moon": 0.3, "Saturn": 0.3},
  varga=("D4", [1, 4]), arudha=["A4"],
  remedies=[("Bhumi / Vastu puja before purchase or move", "on a chosen muhurta", "B")],
  practical="legal title check; budget within means; compare 3 options; no heavy loans",
  legacy="property_home", kp="property_home", muhurta="griha_pravesh", src="BPHS 14 (4th), 6-7 (D4)")
D("vehicles_comforts", "Vehicles and comforts", "वाहन, सुख-सुविधा", "assets",
  {4: 1.0}, {11: 0.3}, {"Venus": 0.8}, varga=("D16", [1, 4]),
  remedies=[("Shukra mantra", "Fridays", "B")], practical="buy within budget; maintain and insure",
  src="BPHS 14, 6-7 (D16)")
D("inheritance_sudden", "Inheritance and sudden events", "विरासत, अचानक घटनाएं", "assets",
  {8: 1.0}, {2: 0.4, 11: 0.3}, {"Saturn": 0.5, "Rahu": 0.3, "Ketu": 0.3}, varga=("D1", [8]),
  sensitive="no predictions of death or accidents; frame as uncertainty and preparedness",
  remedies=[("Pitru tarpan on Amavasya", "monthly", "B")], practical="clear wills and documents; insurance; emergency fund",
  src="BPHS 19 (8th)")

# ---------------- learning and dharma
D("education_school", "Studies and exams", "पढ़ाई, परीक्षा", "learning",
  {4: 1.0, 5: 1.0}, {2: 0.4, 9: 0.4}, {"Mercury": 0.6, "Jupiter": 0.5}, varga=("D24", [1, 4, 5]),
  remedies=[("Saraswati vandana before study", "daily", "B")], practical="fixed study timetable, practice tests, sleep",
  legacy="education", kp="education", muhurta="study_start", src="BPHS 14, 16; 6-7 (D24)")
D("higher_education", "Higher education and research", "उच्च शिक्षा", "learning",
  {9: 1.0, 5: 0.7}, {4: 0.4, 12: 0.3}, {"Jupiter": 0.7, "Mercury": 0.3}, varga=("D24", [9]),
  remedies=[("Dakshinamurthy / Guru stotra", "Thursdays", "B")], practical="mentor, structured research plan, applications on time",
  src="BPHS 20 (9th = higher learning)")
D("luck_fortune", "Luck and fortune", "भाग्य", "learning",
  {9: 1.0}, {5: 0.5, 1: 0.4, 11: 0.3}, {"Jupiter": 0.7, "Sun": 0.3}, varga=("D9", [9]),
  remedies=[("Vishnu Sahasranama", "Thursdays", "B")], practical="respect teachers and elders; act on opportunities promptly",
  src="BPHS 20 (9th = bhagya)")
D("spirituality", "Spiritual growth and peace", "आध्यात्मिक उन्नति", "learning",
  {9: 1.0, 12: 1.0}, {5: 0.4, 8: 0.4}, {"Jupiter": 0.6, "Ketu": 0.6}, chara="AK", varga=("D20", [1, 9]),
  special=["karakamsa"], polarity=[TWELFTH_HELPS, KETU_HELPS],
  remedies=[("Guru mantra / ishta devata japa", "daily", "B")], practical="fixed daily sadhana time, a trusted teacher, seva",
  legacy="spiritual", src="BPHS 20, 23 (12th = moksha); Jaimini (karakamsa)")

# ---------------- conflict and travel
D("legal_disputes", "Court cases and disputes", "कोर्ट केस, विवाद", "conflict",
  {6: 1.0}, {7: 0.5, 12: 0.4, 8: 0.3, 11: 0.3}, {"Mars": 0.5, "Saturn": 0.4, "Sun": 0.2}, chara="GK",
  polarity=[UPACHAYA_MALEFIC, VIPAREETA],
  remedies=[("Hanuman Chalisa", "daily; 7 times on Tuesdays and Saturdays", "B"), ("Baglamukhi worship (with a teacher)", "as advised", "C")],
  practical="good lawyer, documents ready, try settlement where sensible",
  legacy="legal_dispute", kp="win_dispute", src="BPHS 17 (6th = litigation), 32 (GK)")
D("enemies_competition", "Enemies and competition", "शत्रु, प्रतियोगिता", "conflict",
  {6: 1.0}, {3: 0.5, 11: 0.4}, {"Mars": 0.6, "Sun": 0.3}, chara="GK", polarity=[UPACHAYA_MALEFIC],
  remedies=[("Hanuman Chalisa", "daily", "B")], practical="document everything; avoid open confrontation; build allies",
  legacy="enemies_competition", kp="win_dispute", src="BPHS 17, 34")
D("accidents_safety", "Safety and injuries (care only)", "सुरक्षा, चोट से बचाव", "conflict",
  {8: 1.0, 6: 0.5}, {1: 0.4, 3: 0.3}, {"Mars": 0.6, "Saturn": 0.4, "Rahu": 0.3}, varga=("D30", [1, 8]),
  sensitive="never predict an accident; only advise extra care in a period",
  remedies=[("Hanuman Chalisa", "daily", "B")], practical="safe driving, helmets/seatbelts, rest when tired",
  src="BPHS 19; PD 14")
D("travel_foreign", "Foreign travel and settling abroad", "विदेश यात्रा, विदेश में बसना", "travel",
  {12: 1.0, 9: 0.7}, {3: 0.4, 7: 0.4, 8: 0.3}, {"Rahu": 0.6, "Saturn": 0.3, "Moon": 0.2},
  varga=("D4", [12]), polarity=[TWELFTH_HELPS],
  remedies=[("Durga Saptashati path (Rahu)", "Saturdays", "B")], practical="documents early; language/credential tests; apply in the right window",
  legacy="foreign_travel", kp="foreign_travel_settle", muhurta="travel",
  src="BPHS 20 (9th = long journeys), 23 (12th = foreign lands); D4 12th = leaving the home base (B)")

D("general", "Overall wellbeing", "समग्र कल्याण", "self",
  {1: 1.0}, {4: 0.4, 9: 0.4, 10: 0.4, 11: 0.4}, {"Sun": 0.4, "Moon": 0.4, "Jupiter": 0.4}, ref="both",
  remedies=[("Daily prayer of your ishta devata", "morning", "B")], practical="sleep, health, savings and relationships basics",
  legacy="general", src="BPHS 11")


def build():
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from problems import PROBLEMS
    for k, d in Dm.items():           # inherit legacy keywords so text detection keeps working
        if d["legacy"] and d["legacy"] in PROBLEMS:
            d["keywords"] = sorted(set(d["keywords"]) | set(PROBLEMS[d["legacy"]]["keywords"]))
    meta = {"version": "1.0", "date": "2026-12-05", "count": len(Dm),
            "weights_note": "house and karaka weights are expert priors from the cited chapters, not fitted to outcomes",
            "chara_karakas": {"AK": "self", "AmK": "career", "BK": "siblings", "MK": "mother",
                              "PiK": "father", "PK": "children", "GK": "enemies, disease", "DK": "spouse"}}
    path = os.path.join(os.path.dirname(__file__), "domains.json")
    json.dump({"_meta": meta, **Dm}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return path


if __name__ == "__main__":
    print(build(), len(Dm), "domains")
