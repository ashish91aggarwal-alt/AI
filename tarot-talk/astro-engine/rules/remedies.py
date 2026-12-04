"""
Remedies library. Every entry has: kind, effect (pacify / strengthen / both),
and a source_status so we never pass off unverified material as scripture.

source_status values:
  "traditional"   widely followed graha-shanti practice; not yet tied to a
                  verse we have checked
  "lk_secondary"  attributed to Lal Kitab by several modern sources; must be
                  checked against the 1939-52 volumes before client use
  "lk_rule"       Lal Kitab procedure rule confirmed across sources
                  (daytime, 40-43 days, one at a time, blood relative may do)
Planet x house specific Lal Kitab remedies are NOT included yet: they must
come from a verified edition (owner's copy), not from websites.
"""

PLANET_REMEDIES = {
 "Sun": {
  "mantra": "ॐ ह्रां ह्रीं ह्रौं सः सूर्याय नमः", "japa": 7000,
  "day": "Sunday / रविवार",
  "daan": "wheat, jaggery, copper, red/saffron cloth / गेहूं, गुड़, तांबा, लाल वस्त्र",
  "fast": "Sunday", "gem": "Ruby / माणिक्य",
  "behaviour": "respect and serve father and seniors; Surya arghya at sunrise / पिता व वरिष्ठों का सम्मान; सूर्य को अर्घ्य",
  "lalkitab": "flow a copper coin in running water / बहते पानी में तांबे का सिक्का प्रवाहित करें"},
 "Moon": {
  "mantra": "ॐ श्रां श्रीं श्रौं सः चन्द्रमसे नमः", "japa": 11000,
  "day": "Monday / सोमवार",
  "daan": "rice, milk, white cloth, silver / चावल, दूध, सफेद वस्त्र, चांदी",
  "fast": "Monday", "gem": "Pearl / मोती",
  "behaviour": "serve and take blessings of mother / माता की सेवा, आशीर्वाद",
  "lalkitab": "keep a small piece of silver; drink water from a silver glass / चांदी पास रखें, चांदी के गिलास में पानी"},
 "Mars": {
  "mantra": "ॐ क्रां क्रीं क्रौं सः भौमाय नमः", "japa": 10000,
  "day": "Tuesday / मंगलवार",
  "daan": "red lentils (masoor), jaggery, red cloth / मसूर दाल, गुड़, लाल वस्त्र",
  "fast": "Tuesday", "gem": "Red coral / मूंगा",
  "behaviour": "good relations with brothers; control anger / भाइयों से अच्छे संबंध, क्रोध पर नियंत्रण",
  "lalkitab": "offer sweets (e.g. batashe) in running water / बहते पानी में बताशे प्रवाहित करें"},
 "Mercury": {
  "mantra": "ॐ ब्रां ब्रीं ब्रौं सः बुधाय नमः", "japa": 9000,
  "day": "Wednesday / बुधवार",
  "daan": "green moong, green cloth / हरी मूंग, हरा वस्त्र",
  "fast": "Wednesday", "gem": "Emerald / पन्ना",
  "behaviour": "respect sisters, daughters, aunts; keep speech clean / बहन, बेटी, बुआ का सम्मान; वाणी शुद्ध रखें",
  "lalkitab": "feed green grass/spinach to a cow / गाय को हरा चारा खिलाएं"},
 "Jupiter": {
  "mantra": "ॐ ग्रां ग्रीं ग्रौं सः गुरवे नमः", "japa": 19000,
  "day": "Thursday / गुरुवार",
  "daan": "chana dal, turmeric, yellow cloth / चने की दाल, हल्दी, पीला वस्त्र",
  "fast": "Thursday", "gem": "Yellow sapphire / पुखराज",
  "behaviour": "respect teachers, elders, priests / गुरु, बुजुर्गों का सम्मान",
  "lalkitab": "apply saffron/turmeric tilak / केसर या हल्दी का तिलक"},
 "Venus": {
  "mantra": "ॐ द्रां द्रीं द्रौं सः शुक्राय नमः", "japa": 16000,
  "day": "Friday / शुक्रवार",
  "daan": "curd, ghee, white sweets, white cloth, perfume / दही, घी, सफेद मिठाई, सफेद वस्त्र, इत्र",
  "fast": "Friday", "gem": "Diamond / हीरा (or white sapphire)",
  "behaviour": "respect spouse and women; cleanliness / जीवनसाथी व स्त्रियों का सम्मान; स्वच्छता",
  "lalkitab": "feed a cow; donate jowar / गाय को भोजन, ज्वार दान"},
 "Saturn": {
  "mantra": "ॐ प्रां प्रीं प्रौं सः शनैश्चराय नमः", "japa": 23000,
  "day": "Saturday / शनिवार",
  "daan": "black sesame, mustard oil, black urad, iron, black cloth / काले तिल, सरसों तेल, उड़द, लोहा, काला वस्त्र",
  "fast": "Saturday", "gem": "Blue sapphire / नीलम",
  "behaviour": "help workers and the needy; honesty; no alcohol / मजदूरों व जरूरतमंदों की मदद; ईमानदारी; शराब से दूर",
  "lalkitab": "feed crows; offer mustard oil / कौओं को भोजन, सरसों तेल दान"},
 "Rahu": {
  "mantra": "ॐ भ्रां भ्रीं भ्रौं सः राहवे नमः", "japa": 18000,
  "day": "Saturday / शनिवार",
  "daan": "black/blue cloth, coconut, mustard, blanket / नीला-काला वस्त्र, नारियल, सरसों, कंबल",
  "fast": "Saturday", "gem": "Hessonite / गोमेद",
  "behaviour": "avoid deceit, intoxicants and shortcuts / छल, नशा, शॉर्टकट से बचें",
  "lalkitab": "flow a little barley in running water (no coal or other polluting items) / बहते पानी में थोड़े जौ प्रवाहित करें"},
 "Ketu": {
  "mantra": "ॐ स्रां स्रीं स्रौं सः केतवे नमः", "japa": 17000,
  "day": "Tuesday/Saturday",
  "daan": "multi-coloured blanket, sesame / कई रंगों का कंबल, तिल",
  "fast": "Tuesday", "gem": "Cat's eye / लहसुनिया",
  "behaviour": "spiritual practice; care for dogs / साधना; कुत्तों की देखभाल",
  "lalkitab": "feed a dog / कुत्ते को रोटी खिलाएं"},
}

# Lal Kitab item: does it give the planet's things away (pacify) or keep /
# wear them (strengthen)? Gates differ.
LK_EFFECT = {"Sun": "pacify", "Moon": "strengthen", "Mars": "pacify",
             "Mercury": "pacify", "Jupiter": "strengthen", "Venus": "pacify",
             "Saturn": "pacify", "Rahu": "pacify", "Ketu": "pacify"}

KIND_INFO = {   # kind: (effect, source_status)
    "behaviour": ("both", "traditional"),
    "mantra": ("both", "traditional"),
    "daan": ("pacify", "traditional"),
    "fast": ("both", "traditional"),
    "lalkitab": ("pacify", "lk_secondary"),
    "gemstone": ("strengthen", "traditional"),
}

LAL_KITAB_RULES = [
    "Do the remedy in daytime (sunrise to sunset) / सूर्योदय से सूर्यास्त के बीच",
    "Continue 40-43 days without a break; a missed day means restart / 40-43 दिन लगातार",
    "One remedy at a time / एक समय में एक ही उपाय",
    "A blood relative may do it on the person's behalf / रक्त संबंधी कर सकते हैं",
]

UNIVERSAL_CAUTIONS = [
    "Remedies support, they never replace a doctor, lawyer or financial advisor. / उपाय डॉक्टर, वकील या वित्त सलाहकार का विकल्प नहीं हैं।",
    "Gemstones only after a consultant reviews the chart; never on our engine's score alone. / रत्न केवल ज्योतिषी की समीक्षा के बाद।",
    "No remedy that harms a person, animal, the law, or puts the client in debt. / ऐसा कोई उपाय नहीं जिससे किसी को नुकसान हो।",
]


# BPHS 84 (Grahashanti), read in Sanskrit at sanskritdocuments.org:
# v.19-20 japa counts (x1000, from the Sun): 7, 11, 10, 9, 19, 16, 23, 18, 17
#   -> matches the 'japa' values above (status upgraded to classical)
# v.21 homa wood (samidh); v.22 offer 108 or 28 times with honey/ghee/curd/milk
# v.25 classical dakshina (modern symbolic equivalent in brackets)
BPHS84 = {
 "Sun": {"samidh": "Arka (aak)", "dakshina": "cow (or its value to a gaushala)"},
 "Moon": {"samidh": "Palasha", "dakshina": "conch"},
 "Mars": {"samidh": "Khadira (khair)", "dakshina": "bull (or support to a farmer)"},
 "Mercury": {"samidh": "Apamarga", "dakshina": "gold (small gold item)"},
 "Jupiter": {"samidh": "Pippala (peepal)", "dakshina": "cloth (yellow)"},
 "Venus": {"samidh": "Udumbara (gular)", "dakshina": "horse (or its value in charity)"},
 "Saturn": {"samidh": "Shami", "dakshina": "black cow (or its value)"},
 "Rahu": {"samidh": "Durva", "dakshina": "iron"},
 "Ketu": {"samidh": "Kusha", "dakshina": "goat (or its value to an animal shelter)"},
}
DEITY = {  # traditional deity / stotra per planet (tier B: widely followed)
 "Sun": ("Surya", "Aditya Hridayam"), "Moon": ("Shiva / Parvati", "Chandra kavach or Om Namah Shivaya"),
 "Mars": ("Hanuman / Kartikeya", "Hanuman Chalisa; Rin Mochan Mangal Stotra for debt"),
 "Mercury": ("Vishnu / Ganesha", "Vishnu Sahasranama"), "Jupiter": ("Brihaspati / Vishnu / Dakshinamurti", "Guru stotra; Vishnu Sahasranama"),
 "Venus": ("Lakshmi / Durga", "Sri Suktam"), "Saturn": ("Shani / Hanuman / Shiva", "Dasharatha Shani Stotra; Hanuman Chalisa"),
 "Rahu": ("Durga / Bhairava", "Durga Saptashati (Argala/Kavach) or Rahu stotra"), "Ketu": ("Ganesha", "Ganesh Atharvashirsha"),
}
