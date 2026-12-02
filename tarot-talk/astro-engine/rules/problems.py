"""
Problem map: what to look at for each life problem, plus problem-specific
(domain) remedies and the practical action that must go with them.

houses: primary (weight 1.0) and secondary (0.5); karakas; KP event;
muhurta event for 'when to act'; keywords in English / Hindi / Hinglish.
tier: A classical text, B established practice, C popular/teacher.
"""

PROBLEMS = {
 "marriage_delay": dict(
    en="Delay or obstacles in marriage", hi="विवाह में देरी/बाधा",
    keywords=["marriage", "shaadi", "shadi", "vivah", "rishta", "delay in marriage", "not getting married", "विवाह", "शादी", "रिश्ता"],
    primary=[7], secondary=[2, 11, 1], karakas=["Venus", "Jupiter"], kp="marriage", muhurta="marriage",
    domain=[("Katyayani mantra (for a bride-to-be)", "ॐ कात्यायनि महामाये महायोगिन्यधीश्वरि। नन्दगोपसुतं देवि पतिं मे कुरु ते नमः॥ (Bhagavata 10.22.4) - 108 daily for 40 days", "B"),
            ("For a groom-to-be", "पत्नीं मनोरमां देहि मनोवृत्तानुसारिणीम्। तारिणीं दुर्गसंसारसागरस्य कुलोद्भवाम्॥ (Durga Saptashati, Argala) - 108 daily for 40 days", "B"),
            ("Gauri-Shankar / Parvati puja on Mondays", "with family; light ghee lamp", "B")],
    practical="widen the search, update profile/photos, involve family and trusted matchmakers, meet people"),
 "marital_discord": dict(
    en="Problems in married life", hi="वैवाहिक जीवन में तनाव",
    keywords=["fight with husband", "fight with wife", "marital", "divorce", "talaq", "jhagda", "pati", "patni", "spouse", "तलाक", "झगड़ा"],
    primary=[7], secondary=[1, 2, 4, 12], karakas=["Venus", "Jupiter", "Moon"], kp="marriage", muhurta=None,
    domain=[("Uma-Maheshwar puja (couple together)", "on a Monday or Pradosh", "B")],
    practical="calm talks at a fixed time weekly, couples counselling if conflict repeats"),
 "career_job": dict(
    en="Job / career problems", hi="नौकरी/करियर की समस्या",
    keywords=["job", "naukri", "career", "promotion", "boss", "office", "unemployed", "work", "नौकरी", "करियर", "प्रमोशन"],
    primary=[10], secondary=[6, 2, 11, 1], karakas=["Sun", "Saturn", "Mercury"], kp="job_career", muhurta="business_start",
    domain=[("Surya arghya at sunrise + Aditya Hridayam", "daily, 40 days", "B")],
    practical="update CV and skills, apply on good days, network, deliver visible results at work"),
 "business_loss": dict(
    en="Business loss / slow business", hi="व्यापार में घाटा/मंदी",
    keywords=["business", "vyapar", "dhandha", "shop", "dukan", "loss in business", "client", "व्यापार", "धंधा"],
    primary=[7, 10], secondary=[11, 2], karakas=["Mercury", "Jupiter", "Venus"], kp="business_gain", muhurta="business_start",
    domain=[("Ganesha + Lakshmi puja at the workplace", "Wednesday/Friday morning", "B")],
    practical="review pricing, costs and customers; fix cash flow before expanding"),
 "money_debt": dict(
    en="Money stuck / debt", hi="धन रुका / कर्ज",
    keywords=["money", "paisa", "debt", "loan", "karz", "karza", "emi", "finance", "savings", "पैसा", "कर्ज", "ऋण"],
    primary=[2, 11], secondary=[6, 12, 9], karakas=["Jupiter", "Venus"], kp="business_gain", muhurta=None,
    domain=[("Rin Mochan Mangal Stotra (for debt)", "Tuesdays, 11 weeks", "B"),
            ("Sri Suktam (Lakshmi)", "Fridays", "A")],
    practical="list all debts, pay highest-interest first, cut one expense, speak to a financial advisor"),
 "health": dict(
    en="Health problems", hi="स्वास्थ्य समस्या",
    keywords=["health", "bimari", "illness", "disease", "sick", "hospital", "surgery", "बीमारी", "स्वास्थ्य", "रोग"],
    primary=[1], secondary=[6, 8], karakas=["Sun", "Moon"], kp="recovery_from_illness", muhurta=None,
    domain=[("Mahamrityunjaya mantra", "त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम्। उर्वारुकमिव बन्धनान्मृत्योर्मुक्षीय माऽमृतात्॥ (Rigveda 7.59.12) - 108 daily", "A")],
    practical="see a qualified doctor first; follow treatment, sleep, food and movement - remedies only support"),
 "mental_peace": dict(
    en="Stress, anxiety, low mood", hi="तनाव, चिंता, मन अशांत",
    keywords=["stress", "tension", "anxiety", "depression", "sad", "peace", "mann", "chinta", "neend", "sleep", "तनाव", "चिंता", "डिप्रेशन"],
    primary=[4], secondary=[1, 5, 12], karakas=["Moon", "Mercury"], kp=None, muhurta=None,
    domain=[("Om Namah Shivaya / Chandra mantra with slow breathing", "morning 15 minutes", "B")],
    practical="talk to a counsellor or doctor if it lasts over two weeks; sleep routine, daylight, exercise"),
 "children": dict(
    en="Child / progeny concerns", hi="संतान संबंधी चिंता",
    keywords=["child", "baby", "santan", "pregnancy", "conceive", "putra", "bachcha", "संतान", "बच्चा", "गर्भ"],
    primary=[5], secondary=[9, 2, 11], karakas=["Jupiter"], kp="children", muhurta=None,
    domain=[("Santan Gopal mantra", "ॐ देवकीसुत गोविन्द वासुदेव जगत्पते। देहि मे तनयं कृष्ण त्वामहं शरणं गतः॥ - 108 daily", "B")],
    practical="consult a fertility specialist; both partners' health checks"),
 "education": dict(
    en="Studies / exams", hi="पढ़ाई/परीक्षा",
    keywords=["study", "exam", "education", "padhai", "result", "college", "admission", "पढ़ाई", "परीक्षा", "शिक्षा"],
    primary=[4, 5], secondary=[9, 2], karakas=["Mercury", "Jupiter"], kp="education", muhurta="study_start",
    domain=[("Saraswati vandana before study", "daily", "B")],
    practical="fixed study timetable, practice tests, sleep before exams"),
 "legal_dispute": dict(
    en="Court case / dispute", hi="कोर्ट केस/विवाद",
    keywords=["court", "case", "legal", "dispute", "kesh", "mukadma", "police", "कोर्ट", "मुकदमा", "विवाद"],
    primary=[6], secondary=[7, 11, 12], karakas=["Mars", "Saturn"], kp="win_dispute", muhurta=None,
    domain=[("Hanuman Chalisa", "daily, Tuesdays and Saturdays 7 times", "B")],
    practical="good lawyer, keep documents ready, try settlement where sensible"),
 "property_home": dict(
    en="Property / home / vehicle", hi="संपत्ति/मकान/वाहन",
    keywords=["property", "house", "ghar", "makan", "flat", "land", "plot", "vehicle", "car", "मकान", "घर", "जमीन", "संपत्ति"],
    primary=[4], secondary=[11, 12, 3], karakas=["Mars", "Venus", "Moon"], kp="property_home", muhurta="griha_pravesh",
    domain=[("Bhumi / Vastu puja before purchase or move", "on a chosen muhurta", "B")],
    practical="legal title check, budget within means, compare 3 options"),
 "foreign_travel": dict(
    en="Foreign travel / settling abroad", hi="विदेश यात्रा/विदेश में बसना",
    keywords=["foreign", "abroad", "videsh", "visa", "pr", "immigration", "usa", "canada", "uk", "विदेश", "वीज़ा"],
    primary=[12], secondary=[9, 3, 7], karakas=["Rahu", "Saturn"], kp="foreign_travel_settle", muhurta="travel",
    domain=[("Durga Saptashati path (Rahu)", "Saturdays", "B")],
    practical="complete documents early, language/credential tests, apply in the right window"),
 "enemies_competition": dict(
    en="Enemies / competition", hi="शत्रु/प्रतियोगिता",
    keywords=["enemy", "competition", "rival", "dushman", "shatru", "jealous", "शत्रु", "दुश्मन"],
    primary=[6], secondary=[3, 11], karakas=["Mars", "Sun"], kp="win_dispute", muhurta=None,
    domain=[("Hanuman Chalisa", "daily", "B")],
    practical="document everything, avoid open confrontation, build allies"),
 "family_peace": dict(
    en="Family conflict", hi="परिवार में कलह",
    keywords=["family", "parivar", "ghar mein kalah", "in-laws", "sasural", "parents fight", "परिवार", "कलह", "ससुराल"],
    primary=[2, 4], secondary=[1, 11], karakas=["Moon", "Jupiter"], kp=None, muhurta=None,
    domain=[("Family aarti together on Thursdays", "weekly", "C")],
    practical="one calm family meeting a week; avoid money arguments at meals"),
 "reputation": dict(
    en="Name, fame, status", hi="मान-सम्मान, प्रतिष्ठा",
    keywords=["fame", "respect", "reputation", "naam", "izzat", "status", "मान", "सम्मान", "प्रतिष्ठा"],
    primary=[10, 1], secondary=[11, 9], karakas=["Sun", "Jupiter"], kp="job_career", muhurta=None,
    domain=[("Surya arghya + Aditya Hridayam", "daily", "B")],
    practical="consistent visible work, keep promises, public speaking practice"),
 "spiritual": dict(
    en="Spiritual growth / peace", hi="आध्यात्मिक उन्नति",
    keywords=["spiritual", "meditation", "moksha", "sadhana", "dhyan", "आध्यात्मिक", "साधना", "ध्यान"],
    primary=[9, 12], secondary=[5, 8], karakas=["Jupiter", "Ketu"], kp=None, muhurta=None,
    domain=[("Guru mantra / ishta devata japa", "daily", "B")],
    practical="fixed daily sadhana time, a trusted teacher, seva"),
    "general": dict(
    en="Overall wellbeing (no specific problem)", hi="समग्र कल्याण",
    keywords=["general", "overall", "sab theek", "life"],
    primary=[1], secondary=[4, 9, 10, 11], karakas=["Sun", "Moon", "Jupiter"], kp=None, muhurta=None,
    domain=[("Daily prayer of your ishta devata", "morning", "B")],
    practical="sleep, health, savings and relationships basics"),
}


def detect_problem(text: str) -> list:
    import re
    t = text.lower()
    scores = []

    def hit(k):
        k = k.lower()
        if len(k) <= 4 and k.isascii():          # short words: whole-word match only
            return re.search(r"\b" + re.escape(k) + r"\b", t) is not None
        return k in t
    for pid, p in PROBLEMS.items():
        s = sum(1 for k in p["keywords"] if hit(k))
        if s:
            scores.append((s, pid))
    scores.sort(reverse=True)
    return [pid for _, pid in scores] or []
