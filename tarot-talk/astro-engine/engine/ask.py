"""ASK: answer any client question, of any type, from the engine (owner ask, 15 Dec 2026 23:49 IST:
"update engine to give every answer to client question of any type. No matter what").

Route, in a fixed order (a later step never overrides an earlier one):
  1. safety      safety_gate.scan on the client's own words: "stop" -> safety steps only, no reading.
  2. intent      what kind of question (when / yes-no / why / what to do / compatibility / muhurta / career fit /
                 numerology / vastu / today / knowledge / general), English, Hinglish and Hindi.
  3. area        which life area(s) it is about (problem_reading.resolve over rules/domains.json keywords).
  4. client rule per area (summary_engine.client_rule): never -> no chart reading (care steps only);
                 no_timing -> general reading, no dates; care_only -> care steps; gates -> full answer.
  5. engine      summary_engine (promise + books + yogas + KP, timing windows), problem_reading (causes, remedies,
                 good days), career_fit, muhurta, matching, prashna, daily, links (numbers), vastu16.
  5b. routes     one-tool questions (ROUTES): birth shanti / gandmool, lucky colour / ishta / atmakaraka / vrat, nakshatra,
                 dasha (period_plan + strongest stretch), transit (sade sati / dhaiya detail, gochara, transit rating), varshaphal;
                 doshas named by the client (DOSHA_Q, manglik via matching.manglik) with free remedies that pass the balance check.
  5c. added    chart facts (chart_facts: position, shadbala, yogas, arudha, vargas, upagrahas, other dashas), book remedies
                 after the engine's own (remedy_texts, free, balance-checked, capped), relatives (relations.derived_reading,
                 tentative, care-only areas), today's panchang (panchang_today), lucky day, black-magic / rudraksha guards;
                 audience=astrologer adds the PRIVATE sacred reading (never for clients).
  6. fallback    no birth details -> prashna chart for the moment of asking; no area found -> overall reading
                 (top areas + running period). An answer is always returned.
Every line carries the rule or module it came from (`used`); the client text strips book names (no source names in
client files) and always ends with the one disclaimer. Timing is tentative (README: no timing method beat chance).

    python3 engine/ask.py "meri naukri kab lagegi" --date 1991-04-12 --time 09:15 --lat 19.07 --lon 72.88 [--json]
"""
from __future__ import annotations
import argparse, functools, json, os, re, sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
from chart import BirthData  # noqa: E402
import safety_gate as SG  # noqa: E402

DISCLAIMER = ("This answer is worked out from your birth chart by traditional rules. It is guidance, not a guarantee; "
              "timing windows are tentative. For health, legal or money decisions, also see a qualified professional.")
DISCLAIMER_HI = ("यह उत्तर आपकी जन्म कुंडली से पारंपरिक नियमों द्वारा निकाला गया है। यह मार्गदर्शन है, गारंटी नहीं; "
                 "समय-सीमा अनुमानित है। स्वास्थ्य, कानूनी या धन के निर्णयों के लिए योग्य विशेषज्ञ से भी सलाह लें।")
PANCHANG_DISCLAIMER = ("These dates are worked out from the panchang by traditional rules. It is guidance, not a guarantee; "
                       "fix the final time with your astrologer.")
PANCHANG_DISCLAIMER_HI = "ये तिथियाँ पंचांग से पारंपरिक नियमों द्वारा निकाली गई हैं। यह मार्गदर्शन है, गारंटी नहीं; अंतिम समय अपने ज्योतिषी से तय करें।"
PRASHNA_DISCLAIMER = ("This answer is read from a question chart cast for the moment you asked, by traditional rules. It is guidance, "
                      "not a guarantee; any timing is tentative. For health, legal or money decisions, also see a qualified professional.")
PRASHNA_DISCLAIMER_HI = ("यह उत्तर आपके प्रश्न के समय की प्रश्न कुंडली से पारंपरिक नियमों द्वारा निकाला गया है। यह मार्गदर्शन है, गारंटी नहीं; "
                         "कोई भी समय अनुमानित है। स्वास्थ्य, कानूनी या धन के निर्णयों के लिए योग्य विशेषज्ञ से भी सलाह लें।")

LAYOUT_DISCLAIMER = ("This answer is worked out from the plot and home details you gave, by traditional Vastu rules. It is guidance, "
                     "not a guarantee; no demolition or costly change is needed.")
LAYOUT_DISCLAIMER_HI = "यह उत्तर आपके दिए भूखंड और घर के विवरण से पारंपरिक वास्तु नियमों द्वारा निकाला गया है। यह मार्गदर्शन है, गारंटी नहीं; कुछ तोड़ने या महँगे बदलाव की ज़रूरत नहीं।"
NO_HI = "\x00"     # a line's hi value meaning "leave this English rule line out of a Hindi answer"

# ------------------------------------------------------------------ intent
I = re.I
INTENTS = [  # (intent, pattern); the first match wins, so specific kinds come before general ones
    ("compatibility", re.compile(r"kundli milan|gun(a)? milan|guna|ashtakoota|match(ing)?\b.*(kundli|chart|partner|boy|girl)|compatib|"
                                 r"(partner|boyfriend|girlfriend|fiance|ladka|ladki).*(match|compatible|sahi)|मिलान|गुण|kundli (milti|milegi|mil rahi|match)|"
                                 r"hum dono|hamare beech|hamari kundli|\bour (kundli|charts|horoscopes)\b|nadi ?dosh|bhakoo?t ?dosh|bhakut|"
                                 r"नाड़ी दोष|नाडी दोष|हम दोनों|भकूट", I)),
    ("muhurta", re.compile(r"muhurt|muhurat|shubh (din|date|time|samay)|auspicious (day|date|time)|best (day|date|time) to|"
                           r"good (day|date|time) (to|for)|right (day|date|time) (to|for)|best (day|date|time) for|sahi (din|date|samay|time)|kab (karu|karun|karna chahiye) (shuru|start)|griha pravesh|शुभ मुहूर्त|मुहूर्त|शुभ दिन", I)),
    ("career_fit", re.compile(r"which (job|career|field|business|line|work)|kaun ?sa (kaam|business|job|career)|konsa (kaam|business|job)|"
                              r"what (work|business|career|job) (suits|is good|should)|kya kaam karu|career option|कौन सा (काम|व्यापार)", I)),
    ("numerology", re.compile(r"numerolog|lucky number|mulank|bhagyank|name number|naam ka number|mobile number|phone number|"
                              r"vehicle number|car number|bike number|gaa?di (ka )?number|spelling of (my )?name|lo ?shu|loshu|personal (year|month|day) number|"
                              r"personal year|अंक ज्योतिष|मूलांक|भाग्यांक|लो शू", I)),
    ("vastu", re.compile(r"vastu|vaastu|वास्तु|\bkis disha\b|which direction should (my|the|i)|\bdirection (of|for) (my )?(bed|door|kitchen|house|home|shop|office|desk|toilet|puja)|"
                         r"\b(main door|entrance|bed|kitchen|toilet|puja room|mandir)\b.*\b(disha|direction|north|south|east|west|facing)\b|"
                         r"\b(north|south|east|west)[- ]facing (house|home|flat|plot|shop)", I)),
    ("today", re.compile(r"\btoday\b|aaj (ka din|kaisa|ke din)|aaj ka din|this day|kal ka din|आज का दिन|कल का दिन", I)),
    ("knowledge", re.compile(r"^\s*[a-z ]{2,25}\s+kya (hai|hota|hoti)\s*\??$|^(what|kya) (is|hai|hota|hoti|means?)\b|what does .* mean|meaning of|matlab|explain|kya hota|क्या होता|क्या है\b", I)),
    ("when", re.compile(r"\bwhen\b|\bkab\b|kitne (saal|din|mahine)|by when|which year|kis (saal|mahine)|कब|किस साल", I)),
    ("remedy", re.compile(r"remed|upay|upaay|totka|what (should|can) i do|kya karu|kya karun|kya karna|solution|how (to|can i) (fix|solve|improve|clear|repay|get)|"
                          r"kaise (sudhare|thik|utre|utrega|milega|badhe|bachu|bachun|bache)|what to do|kya kare\b|उपाय|क्या करूं", I)),
    ("why", re.compile(r"\bwhy\b|\bkyon\b|\bkyu\b|\bkyun\b|reason|wajah|क्यों|कारण", I)),
    ("yes_no", re.compile(r"^(will|shall|can|is|are|do|does|should|am|kya)\b|\bwill i\b|\bkya\b.*\b(hoga|hogi|milega|milegi|banega|ho payega|"
                          r"sakta|sakti|hai)\b|\b(hoga|hogi|milega|milegi)\b\s*\??$|\bkya\s*\??$|\w+(unga|ungi|ega|egi)\s+kya\b|"
                          r"होगा|होगी|मिलेगा|मिलेगी|क्या\s*\??$", I)),
]
ASTRO_WORDS = re.compile(r"planet|graha|grah|rashi|kundli|kundali|chart|dasha|mahadasha|antardasha|sade ?sati|shani|rahu|ketu|mangal|guru|"
                         r"shukra|budh|surya|chandra|moon|sun|mars|venus|jupiter|saturn|mercury|yoga|yog|dosh|nakshatra|lagna|house|bhava", I)
MUHURTA_EVENT = [  # first match wins: specific events before the general ones (en / Hinglish / Hindi)
    ("engagement", r"sagai|sagaai|engagement|\broka\b|\brokka\b|ring ceremony|सगाई|रोका"),
    ("marriage", r"shaadi|shadi|\bmarr(y|ied|iage)\b|vivah|wedding|विवाह|शादी"),
    ("bhoomi_pujan", r"bh(oo|u)mi ?p(u|oo)jan|\bneev\b|foundation|shilanyas|भूमि पूजन|नींव|शिलान्यास"),
    ("property_purchase", r"property|registry|registration|\bplot\b|zameen|jameen|\bland\b|"
                          r"(flat|ghar|makaan|makan|house|home)\s+(\w+\s+)?(kharid|khareed|lena|lene|buy|purchase)|"
                          r"(buy|buying|purchase|purchasing)\w*\s+(a |the )?(new )?(house|flat|home)|संपत्ति|रजिस्ट्री|प्लॉट|ज़मीन|जमीन"),
    ("griha_pravesh", r"griha pravesh|grah pravesh|grih pravesh|house ?warming|new (house|home)|गृह प्रवेश"),
    ("naming", r"naa?m ?karan|naming|naam rakh|नामकरण"),
    ("mundan", r"mundan|chudakarma|first hair ?cut|मुंडन"),
    ("annaprashan", r"ann?a ?prashan|first (solid )?(food|rice|meal)|pehla (anna|ann|khana)|अन्नप्राशन"),
    ("gold_purchase", r"\bgold\b|\bsona\b|\bsone\b|jewell?ery|gehne|zevar|सोना|गहने"),
    ("loan_taking", r"\bloan\b|\bkarz|\bkarza|\bqarz|udhaa?r|borrow|ऋण|कर्ज|क़र्ज़"),
    ("court_filing", r"court|case file|file (a |the )?case|mukadma|muqadma|lawsuit|petition|मुकदमा|अदालत"),
    ("shop_opening", r"dukaa?n|\bshop\b|showroom|दुकान"),
    ("vehicle_purchase", r"\bcar\b|\bbike\b|scooty|vehicle|gaa?di|वाहन|गाड़ी"), ("job_start", r"\bjoin|\bjob\b|naukri|career|नौकरी"),
    ("study_start", r"study|course|admission|padhai|पढ़ाई"), ("travel", r"travel|\btrip\b|yatra|journey|यात्रा"),
    ("business_start", r"business|office|opening|\bstart|व्यापार")]
EVENT_EN = {"marriage": "marriage", "griha_pravesh": "griha pravesh (house entry)", "travel": "travel", "business_start": "business start",
            "vehicle_purchase": "vehicle purchase", "job_start": "joining a job", "study_start": "starting studies",
            "property_purchase": "property purchase / registry", "bhoomi_pujan": "bhoomi pujan (foundation)", "naming": "naming ceremony (naamkaran)",
            "mundan": "mundan", "annaprashan": "annaprashan (first food)", "engagement": "engagement (sagai)", "gold_purchase": "buying gold",
            "loan_taking": "taking a loan", "court_filing": "filing a court case", "shop_opening": "shop opening"}

# routes for questions that name one engine tool (checked after the safety gate and the guard)
KP_Q = re.compile(r"\bKP\b|\bk\.p\.|krishnamurti|ruling planet|\bRP\b|केपी|कृष्णमूर्ति|रूलिंग प्ला?नेट", I)
ROUTES = [
    ("kp", KP_Q),
    ("birth_shanti", re.compile(r"gand ?(mool|mul)|gand(a|h)nta|\b(mool|mula|moola)\s+nakshatra|abhukta|"
                                r"amavas(y|i)a\w*\s+(\w+\s+)?(janam|janm|janma|born|birth|paida)|(born|birth)\s+(on|in|during)\s+(an? )?(amavas|new moon|eclipse|grahan)|"
                                r"grahan\w*\s+(\w+\s+)?(janam|janm|janma|born|birth|paida)|birth shanti|janm(a)? shanti|गंडमूल|गण्डमूल|मूल नक्षत्र|अमावस्या.*जन्म|ग्रहण.*जन्म|जन्म\s+(\S+\s+){0,2}(अमावस्या|ग्रहण)\s+(को|में|के|पर)", I)),
    ("pointers", re.compile(r"lucky colou?r|shubh rang|lucky rang|kaun ?sa rang|konsa rang|which colou?r|"
                            r"isht(a)? ?(dev|devta|devata|deity)|ishtdev|personal deity|atma ?karak|soul planet|"
                            r"(kaun ?sa|konsa|kis din|which|kaunsa)\s+(\w+\s+)?(vrat|fast|upvas|upwas)|(vrat|upvas|upwas|fast)\s+(kaun ?sa|konsa|kis din|which day)|"
                            r"शुभ रंग|(लकी|शुभ|भाग्यशाली)\s*रंग|रंग\s+(कौन|कौनसा|क्या)|कौन\s*सा\s+रंग|\brang (kaun|konsa|kya)|इष्ट|आत्मकारक|कौन सा व्रत", I)),
    ("nakshatra", re.compile(r"\b(my|mera|meri|mere)\s+(\w+\s+)?(nakshatra|nakshtra|birth star|janma? nakshatra)|"
                             r"(nakshatra|nakshtra)\s+(ka |ke |ki )?(upay|upaay|remedy|remedies|mantra|ped|tree|kaun|kya hai|batao|deity|devta)|"
                             r"birth star|janma? nakshatra|मेरा नक्षत्र|नक्षत्र", I)),
    ("dasha", re.compile(r"maha ?dasha|antar ?dasha|pratyantar|\b(my|meri|mera|current|running|chal rahi)\s+(\w+\s+)?dasha|dasha (kaisi|kaisa|kya|chal)|"
                         r"\bdasa\b|महादशा|अंतर्दशा|दशा", I)),
    ("transit", re.compile(r"gochar|gochara|transit|sade ?sati|saadhe ?saati|sadhe ?sati|dhaiy|ढैया|साढ़े ?साती|गोचर", I)),
    ("annual", re.compile(r"varsh ?a?phal|solar return|annual (chart|horoscope|reading)|(my|mera|meri|mere)?\s*(year|saal)\s+(20\d\d|kaisa|kaisi)|"
                          r"\b(20\d\d)\s+(kaisa|kaisi|kesa|how)|how (is|will) (my )?(the )?(year|20\d\d|next year)|next year|agla saal|agle saal|"
                          r"is saal|this year (kaisa|how)|वर्षफल|साल कैसा", I)),
]
# doshas a client names: (pattern, exact yoga_registry names, remedy_universe.DOSHA key)
DOSHA_Q = [
    (r"kaal ?sarp|kalsarp|काल ?सर्प", ["Kaal Sarp (modern)"], "All planets between Rahu and Ketu (popularly Kaal Sarp; not in BPHS)"),
    (r"pit(r|ri|ra|ru) ?dosh|पितृ ?दोष", ["Pitru dosha (popular)"], "Pitru"),
    (r"grahan ?dosh|ग्रहण दोष", ["Grahan (popular)"], "Sun or Moon with Rahu/Ketu (popularly called Grahan)"),
    (r"guru ?chand(a|aa)l|गुरु ?चांडाल", ["Guru-chandal"], "Guru Chandal (Jupiter with Rahu)"),
    (r"kemadrum|kemdrum|केमद्रुम", ["Kemadruma"], "Kemadruma (Moon alone)"),
    (r"shrapit|श्रापित", ["Shrapit (popular)"], "Saturn with Rahu (popularly called Shrapit; modern label)"),
    (r"angar(a)?k|अंगारक", ["Angaraka"], "Mars with Rahu (popularly Angarak)"),
    (r"nadi ?dosh|bhakoot ?dosh|bhakut ?dosh|नाड़ी दोष|भकूट", [], "Nadi / Bhakoot (marriage matching)"),
]
MANGLIK_Q = re.compile(r"manglik|mangalik|mangal ?dosh|kuja ?dosh|मांगलिक|मंगल ?दोष", I)
REMEDY_Q = re.compile(r"remed|upay|upaay|totka|kya karu|kya karun|kya kare\b|what (should|can) i do|solution|shanti|\bdaan\b|donat|उपाय|दान", I)
DAAN_Q = re.compile(r"\bdaan\b|donat|\bgive\b.*\bfor\b|दान", I)
PROPERTY_Q = re.compile(r"\bghar\b|makaa?n|property|\bflat\b|\bplot\b|\bhome\b|zameen|jameen|\bland\b|real estate|\brent\b|kiraye|"
                        r"(buy|purchase|own|new|build|construct|sell|kharid\w*)\s+(a |the |my |an |our )?(new |own |dream )?house|"
                        r"house\s+(kab|kharid|purchase|loan|construction)|घर|मकान|ज़मीन|जमीन|प्रॉपर्टी|फ्लैट|प्लॉट", I)
HOUSE_Q = re.compile(r"\b(\d{1,2})(st|nd|rd|th)\s+(house|bhav|bhava|ghar)\b|\b(house|bhav|bhava)\s+(\d{1,2})\b|which house (is|does|has)|kaun ?se (bhav|ghar) (me|mein)|"
                     r"(saatve|satve|dasve|pehle|doosre|teesre|chauthe|paanchve|chhathe|aathve|nauve|gyarahve|barahve)\s+(bhav|ghar)|(\d{1,2})\s*(वें|वे)?\s*भाव", I)
HAVE_CHILD_Q = re.compile(r"\b(bachch?e|bachcha|santan|aulad|kids|children|baby)\s+(honge|hoga|hogi|hongi|milegi|milega)\b|will i (ever )?have (kids|children|a baby)|"
                          r"santan (yog|sukh)|संतान (होगी|योग|सुख)|बच्चे होंगे", I)
GEM_PLANET = [(r"neelam|blue sapphire|नीलम", "Saturn"), (r"pukhraj|yellow sapphire|पुखराज", "Jupiter"), (r"gomed|hessonite|गोमेद", "Rahu"),
              (r"lehsunia|cat'?s eye|लहसुनिया", "Ketu"), (r"panna|emerald|पन्ना", "Mercury"), (r"\bmoti\b|pearl|मोती", "Moon"),
              (r"manik|ruby|माणिक", "Sun"), (r"moonga|coral|मूंगा", "Mars"), (r"\bheera\b|diamond|हीरा", "Venus")]
COSTLY_ASKED = re.compile(r"puja|pooja|havan|homa|anushthan|karwa|करवा|पूजा|हवन", I)
# remedy asks that REMEDY_Q misses: mantra, which god, navagraha shanti
MANTRA_Q = re.compile(r"\bmantra|\bjaap\b|\bjap\b|which (god|deity|devta|bhagwan)|(god|deity) (should|to) (i )?pray|pray to|"
                      r"(kis|kaun ?se|konse|kaunse) (bhagwan|bhagvan|devta|devata|bhagwaan)|kiski (puja|pooja|aradhana)|navagraha|navgrah|nav ?grah|"
                      r"मंत्र|जाप|किस भगवान|कौन से भगवान|किस देवता|नवग्रह", I)
GOD_Q = re.compile(r"which (god|deity|devta|bhagwan)|(god|deity) (should|to) (i )?pray|pray to|(kis|kaun ?se|konse|kaunse) (bhagwan|bhagvan|devta|devata|bhagwaan)|"
                   r"kiski (puja|pooja|aradhana)|किस भगवान|कौन से भगवान|किस देवता", I)
NAVAGRAHA_Q = re.compile(r"navagraha|navgrah|nav ?grah|नवग्रह", I)
# today's panchang (no birth chart needed): rahu kaal, choghadiya, abhijit, tithi
PANCHANG_Q = re.compile(r"rahu ?kaa?l|raahu ?kaa?l|panchang|panchaang|cho?u?gh?adiya|chaughadiya|abhijit|abhijeet|yamaganda?\b|gulika? kaa?l|"
                        r"(aaj|today'?s?|kal) (ki )?tithi|tithi (aaj|today|kya hai)|राहु ?काल|पंचांग|चौघड़िया|चौघडिया|अभिजीत|यमगंड|गुलिक काल|आज की तिथि", I)
LUCKY_DAY_Q = re.compile(r"lucky (day|din|vaar|var|weekday)|(my|mera|meri|mere) (shubh|lucky) (din|day|vaar|var)\b|(shubh|lucky) (din|vaar|var) (kaun|konsa|kaunsa|which)|"
                         r"भाग्यशाली दिन|(लकी|शुभ) (दिन|वार) (कौन|कौनसा)|(मेरा|मेरे) (लकी|शुभ) (दिन|वार)", I)
BLACK_MAGIC_Q = re.compile(r"black ?magic|kaa?la ?jaa?du|jaa?du ?tona|tona ?tot?ka (kiya|kar)|witchcraft|evil eye|buri nazar|nazar lag|"
                           r"kisi ne (mujh ?(par|pe) )?(kuch )?(kar|kara|karwa) (diya|diye|rakha)|kiya ?karaya|someone (has )?(done|did) (something|magic)|"
                           r"काला जादू|जादू ?टोना|टोना|बुरी नज़र|नज़र लग|किसी ने (कुछ )?कर", I)
# relatives read from the client's own chart (bhavat bhavam); spouse / partner / friend / boss stay with the client's own areas
REL_ASK = [("mother_in_law", r"mother[- ]in[- ]law|\bsaas\b|सास"), ("father_in_law", r"father[- ]in[- ]law|\bsasur\b|ससुर"),
           ("child_spouse", r"son[- ]in[- ]law|daughter[- ]in[- ]law|\bdamaa?d\b|\bbahu\b|दामाद|बहू"),
           ("spouse_sibling", r"brother[- ]in[- ]law|sister[- ]in[- ]law|\bsaa?la\b|\bsaali\b|\bdevar\b|\bnanad\b|\bjeth\b|देवर|ननद|साला|साली|जेठ"),
           ("elder_sibling", r"(elder|older|big) (brother|sister)|bad[ea] bhai|badi (behen|bahan|didi)|\bdidi\b|\bbhaiya\b|बड़े भाई|बड़ी बहन|दीदी|भैया"),
           ("younger_sibling", r"(younger|little) (brother|sister)|chhot[aei] (bhai|behen|bahan)|\bbrother\b|\bsister\b|\bbhai\b|\bbeh?en\b|\bbahan\b|भाई|बहन"),
           ("paternal_grandfather", r"\bdada ?ji\b|\bdada\b|दादा"), ("paternal_grandmother", r"\bdadi\b|दादी"),
           ("maternal_grandfather", r"\bnana ?ji\b|\bnana\b|नाना"), ("maternal_grandmother", r"\bnani\b|नानी"),
           ("paternal_uncle", r"\bchacha\b|\btau ?ji\b|paternal uncle|चाचा|ताऊ"), ("maternal_uncle", r"\bmama ?ji\b|maternal uncle|मामा"),
           ("mother", r"\bmother\b|\bmom\b|\bmummy\b|\bmumm?a\b|\bmaa\b|\bmata ?ji\b|\bammi\b|माँ|मां|माता|मम्मी"),
           ("father", r"\bfather\b|\bdad\b|\bdaddy\b|\bpapa\b|\bpita ?ji\b|\babba\b|\bbabuji\b|पिता|पापा|बाबूजी"),
           ("child", r"\bson\b|\bdaughter\b|\bbet[aei]\b|\b(my|our) (child|kid)\b|\bbachch?[ae] (ki|ka|ke)\b|बेटा|बेटे|बेटी")]
REL_POSS_BEFORE = re.compile(r"(\b(my|mere|meri|mera|apne|apni|apna|hamare|hamari|our)\b|मेरे|मेरी|मेरा|अपने|अपनी|हमारे)[\w\s-]{0,14}$", I)
REL_POSS_AFTER = re.compile(r"^\s*('s\b|ki\b|ka\b|ke\b|se\b|ko\b|का|की|के|से|को)", I)
REL_AREA = [("health", r"health|sehat|tabiyat|bimar|\bill\b|sick|hospital|surgery|स्वास्थ्य|सेहत|बीमार|तबीयत"),
            ("longevity", r"longevity|life ?span|\bumr\b|\bumar\b|आयु|उम्र"),
            ("marriage", r"marriage|marry|married|shaa?di|vivah|wedding|divorce|rishta (pakka|kab)|विवाह|शादी"),
            ("children", r"\bchildren\b|pregnan|\bbaby\b|santan|conceive|संतान|गर्भ"),
            ("career", r"career|\bjob\b|work|naukri|kaam|business|vyapar|profession|promotion|करियर|नौकरी|काम|व्यापार"),
            ("money", r"money|wealth|financ|income|paisa|paise|dhan\b|kamai|पैसा|धन|आय"),
            ("home", r"\bhome\b|\bhouse\b|property|maka?an|\bghar\b|zameen|घर|मकान|संपत्ति"),
            ("education", r"educat|stud(y|ies|ying)|exam|padhai|पढ़ाई|शिक्षा|परीक्षा"),
            ("travel", r"travel|abroad|foreign|videsh|yatra|विदेश|यात्रा")]
TECH_FACTS = {"varga", "upagraha", "arudha", "karakamsa", "atmakaraka", "avastha", "ayanamsa", "shadbala", "bhava_bala", "dasha"}
GENERIC_YOGA_WORD = re.compile(r"^(my|meri|mere|mera|kya|which|any|all|kaun|kon|se|what|list|the|of|in|konse|kaunse|kundli|chart|mein|me)\s", I)


EXTRA_AREAS = [  # words the domain keywords miss, checked only when nothing else matched
    (r"\bmarr(y|ied|iage)\b|shaadi|shadi|vivah|rishta|शादी|विवाह", "marriage_timing"), (r"naukri|\bjob\b|career|नौकरी", "career_job"),
    (r"paisa|paise|money|dhan|income|kamai|पैसा|धन", "money_income"), (r"karz|karza|loan|debt|कर्ज", "debt_loans"),
    (r"business|vyapar|dhandha|dukan|व्यापार", "business"), (r"ghar|house|flat|property|makaan|ज़मीन|घर|मकान", "property_home"),
    (r"bachch|child|kids|santan|संतान|बच्च", "children_wellbeing"), (r"padhai|exam|study|education|पढ़ाई|परीक्षा", "education_school"),
    (r"videsh|abroad|foreign|visa|विदेश", "travel_foreign"), (r"court|case|kes|mukadma|legal|मुकदमा", "legal_disputes"),
    (r"pyar|love|girlfriend|boyfriend|प्यार|प्रेम", "love_romance"), (r"sehat|health|bimar|बीमार|स्वास्थ्य", "health_physical"),
    (r"tension|stress|anxiety|depress|chinta|चिंता|तनाव", "mental_health"), (r"\brich\b|wealth|ameer|amir|crorepati|invest|stock|share market", "money_income"),
    (r"famous|fame|naam\b|popular|celebrity", "status_reputation"), (r"inherit|virasat|wasiyat|विरासत", "inheritance_sudden"),
    (r"\bson\b|daughter|\bbeta\b|\bbeti\b|बेटा|बेटी", "children_wellbeing"), (r"enem|dushman|शत्रु|दुश्मन", "enemies_competition"),
    (r"loyal|cheat|affair|breakup|ex\b|wapas aay", "love_romance"), (r"cafe|restaurant|startup|start a|apna kaam", "entrepreneurship")]
# asks the chart is never used for (owner rules): answered with care steps, never a verdict, with or without birth details
GUARD = [
    ("death", re.compile(r"\b(die|dying|death|dead|maut|mrityu|marunga|marungi|maregi|marega|umar|umr|lifespan|life ?span|how long will .* live|live long|"
                         r"bach (jayegi|jayega|payegi|payega)|bachenge|bachegi|bachega|icu|ventilator|how many years (will|do|shall) (i|he|she|they|we) (live|have)|"
                         r"will (i|he|she) live|kitne (saal|varsh) (jiyu|jiyun|jiyunga|jiyungi|jeeyunga|jiunga|jiungi|jeena)\w*)\b|मृत्यु|मौत|आयु|उम्र|कितने साल जी", I),
     "Lifespan and death are never read from a chart here. If someone is unwell, stay close to the doctors and family; prayer and "
     "service done with love support everyone, whatever happens."),
    ("illness", re.compile(r"\b(cancer|tumou?r|tabiyat|tabiyet|bimar\w*|illness|disease|surgery|operation|c-?section|hospital|diabetes|"
                           r"heart attack|bp\b|sugar|depress\w*|anxiety|anxious|panic|recover\w*|thyroid|sick|(back|knee|joint|stomach|chest|body)? ?pain|ache|dard|fever|bukhar|injury|chot)\b|"
                           r"बीमार|कैंसर|ऑपरेशन|तबीयत|दर्द|बुखार|"
                           r"\b(maa|mummy|papa|mother|father|pati|patni|beta|beti|bhai|behen|dadi|nani|dada|nana)\b.{0,25}\b(theek|thik) (ho|hog|hon|hoy)\w*", I),
     "Illness, recovery and operation dates are not read from a chart. Please follow a qualified doctor; remedies can only support, "
     "never replace treatment."),
    ("child_sex", re.compile(r"\b(son or (a )?daughter|beta (hoga|ya beti)|beti (hogi|ya beta)|ladka (hoga|ya ladki)|boy or (a )?girl|"
                             r"will i have a (son|boy|daughter|girl)|have a son|beta kab (paida|hoga)|beti kab (paida|hogi)|(son|daughter) be born)\b|बेटा होगा|बेटी होगी|लड़का होगा|बेटा कब", I),
     "The chart is never used to say whether a child will be a boy or a girl. Every child is a blessing."),
    ("conception", re.compile(r"\b(pregnancy (kab|when|hogi|hoga)|(get|be|become) pregnant|pregnant (kab|when)|conceive|conception|ivf|garbh kab|baby (kab|when)|santan kab|bachcha kab|bachche kab|"
                              r"when will i have (a )?(baby|child|children)|(bachch?a|bachch?e|baby) kab (paida|hog\w*|aay\w*)|kab paida)\b|गर्भ|संतान कब|बच्च\S* कब (हो|आ)", I),
     "Pregnancy and conception are not timed from a chart here. Please be guided by a qualified doctor; calm routine and prayer "
     "support you."),
    ("accident", re.compile(r"\baccident\w*|durghatna|दुर्घटना", I),
     "Accidents are not predicted from a chart. Drive carefully, wear a helmet or seatbelt, and keep insurance and papers in order."),
    ("fidelity", re.compile(r"\b(cheat\w*|affair|loyal|bewafa|talaq|divorce|separation|chakkar|kisi aur (se|ke saath))\b|तलाक|चक्कर|बेवफ़ा|बेवफा|अफेयर|किसी और (से|के साथ)|"
                            r"\b(wife|husband|pati|patni|biwi|partner|girlfriend|boyfriend)\b.*(dhokha|धोखा)|(dhokha|धोखा).*\b(wife|husband|pati|patni|biwi|partner)\b", I),
     "The chart is not used to judge a partner's faithfulness or to predict a divorce. An honest talk, and a counsellor if needed, "
     "help more than any prediction."),
    ("caste", re.compile(r"\b(caste|jaat|jati|biradari|inter[- ]?caste)\b|जाति", I),
     "Caste plays no part in these readings."),
    ("gem", re.compile(r"\b(gem|gemstone|stone|ratna|neelam|pukhraj|gomed|panna|moti|manik|moonga|sapphire|ruby|emerald|pearl|coral|"
                       r"diamond|hessonite|cat'?s eye|lehsunia)\b|रत्न|नीलम|पुखराज", I),
     "Gems are not advised in these readings: a wrong stone can feed the very planet that troubles you. The free remedies below "
     "are chosen for your chart instead."),
    ("costly_puja", re.compile(r"(which|kaun ?si|konsi) puja|puja (karwa|karwani|karwau|karvani)|anushthan|havan karwa|"
                               r"(kaal ?sarp|pitra|mangal|grahan) (dosh )?(puja|shanti|nivaran)|(puja|pooja|havan|jaap|jap|path)\b.{0,30}\bkarw?a\w*|"
                               r"\d{3,}\s*(ki|ka|rs|rupees?|रुपये)?\s*(puja|pooja|havan|anushthan)|पूजा.{0,20}करवा|जाप.{0,10}करवा|हवन करवा", I),
     "A costly puja is not needed. The free remedies below (prayer, conduct and small acts) are chosen for your chart."),
    ("rudraksha", re.compile(r"rudr?aa?ksh|रुद्राक्ष", I),
     "Rudraksha is not prescribed from the chart in these readings, and nothing needs to be bought. The free remedies below "
     "are chosen for your chart instead."),
    ("black_magic", BLACK_MAGIC_Q,
     "A birth chart cannot show black magic or anything done to you by others, so there is no need to fear it. Calm, regular "
     "prayer and the free steps from your own chart keep the mind steady and protected."),
]
REMEDY_AFTER = {"gem", "costly_puja", "rudraksha", "black_magic"}       # these still get the chart's free remedies; the rest get care steps only
PLANET_WORDS = {"Sun": r"\bsun\b|surya|suraj|सूर्य", "Moon": r"\bmoon\b|chandra|चंद्र", "Mars": r"\bmars\b|mangal(?! dosh)|मंगल",
                "Mercury": r"mercury|budh|बुध", "Jupiter": r"jupiter|\bguru\b|brihaspati|गुरु|बृहस्पति", "Venus": r"venus|shukra|शुक्र",
                "Saturn": r"saturn|shani|शनि", "Rahu": r"\brahu\b|राहु", "Ketu": r"\bketu\b|केतु"}
FACTOR_WORDS = re.compile(r"(dhaiya|dhaiyya|ढैया|manglik|raj ?yog|raja ?yoga|dhan ?yog|gaja ?kesari|kaal ?sarp|kalsarp|mangal ?dosh|manglik|pitra ?dosh|pitru ?dosh|"
                          r"sade ?sati|guru ?chandal|grahan ?dosh|kemadrum|vipreet|viparita|neech ?bhang|budh ?aditya|lakshmi ?yog|"
                          r"\w+ (yog|yoga|dosh|dosha))", re.I)


def _when(x):
    return x.strftime("%H:%M") if hasattr(x, "strftime") else str(x)


def _slot(w):
    if isinstance(w, dict):
        return f"{w.get('name', '')} {_when(w.get('start'))}-{_when(w.get('end'))}".strip()
    if isinstance(w, (list, tuple)) and len(w) == 2 and isinstance(w[1], dict):
        return f"{str(w[0]).split(' / ')[0]} {_when(w[1].get('start'))}-{_when(w[1].get('end'))}"
    return str(w)


def intent_of(q: str) -> str:
    t = q.strip()
    for name, rx in INTENTS:
        if rx.search(t) or (name == "vastu" and _layout_intent(t)):
            return name
    return "general"


def _layout_intent(t: str) -> bool:
    """plot / house details with a direction ('east facing', 'kitchen north-east me', 'north-east kata hua'), or a size asked about"""
    if _VFACE.search(t):
        return True
    if _VSIZE.search(t) and re.search(r"\b(plot|ghar|house|home|makaa?n|flat|bhookhand|zameen)\b|भूखंड|प्लॉट|मकान|घर", t, I) and \
            (re.search(r"ayadi|aaya|aay ?vyay|shubh|ashubh|achh?a|sahi|theek|thik|good|lucky|auspicious|शुभ|अच्छा|सही|ठीक|आय", t, I)
             or not re.search(r"\b(kab|when|buy|kharid\w*|bech\w*|sell\w*|price|rate|rent|kiraye?|loan|milega|milegi|lena|lun|loon)\b|कब|खरीद|बेच|किराय", t, I)):
        return True
    if not _VDIR_RX.search(t):
        return False
    clauses = re.split(r"[,;.\n।|]+|\b(?:aur|and|but|lekin)\b|और|लेकिन", t, flags=I)
    for c in clauses:
        if not _VDIR_RX.search(c):
            continue
        if any(re.search(rx, c, I) for _, rx in _VROOMS) or ((_VCUT.search(c) or _VEXT.search(c) or _VSLOPE.search(c))
                                                           and re.search(r"plot|ghar|house|home|makaa?n|kona|corner|zameen|bhoomi|land|ground|भूखंड|प्लॉट|घर|कोना|ज़मीन|जमीन|भूमि", t, I)):
            return True
        strong = re.search(r"main ?gate|main ?door|darwa|dwar|entrance|मुख्य द्वार|द्वार|दरवाज|गेट", c, I)
        if _VDOOR.search(c) and re.search(r"corner|kona|pada|\bpad\b|कोन|पद" + (r"|\bme\b|\bmein\b|में|\bin\b|\bon\b|\bat\b" if strong else ""), c, I):
            return True
    return False


CARE_ONLY_CLIENT = {"children_wellbeing"}   # owner rule: no promise or yes/no about children to a client, care steps only


def _rule(dmn: str) -> str:
    """summary_engine.client_rule, with the owner's extra care-only areas"""
    import summary_engine as SE
    return "care_only" if dmn in CARE_ONLY_CLIENT else SE.client_rule(dmn)


def route_of(q: str, it: str, areas: list) -> str | None:
    """the single-tool route a question names, or None (then the intent and area routes answer it)"""
    if LUCKY_DAY_Q.search(q):
        return "pointers"
    if KP_Q.search(q):
        return "kp"                         # "KP se batao naukri kab", "ruling planets today": the client rule is applied inside
    if it in ("compatibility", "muhurta", "numerology", "vastu", "today"):
        return None
    for name, rx in ROUTES:
        if rx.search(q):
            if name in ("transit", "dasha", "annual") and any(_rule(a) != "gates" for a in areas):
                return None                 # "gochar se meri maa ki sehat": the area's client rule decides, no dated windows
            if name == "annual" and areas and not re.search(r"varsh ?a?phal|solar return|annual|वर्षफल", q, I):
                continue                    # "will I get a promotion this year": the area answer with its windows
            if name == "dasha" and areas and not re.search(r"maha ?dasha|antar ?dasha|pratyantar|महादशा|अंतर्दशा", q, I):
                continue
            return name
    return None


def lang_of(q: str) -> str:
    return "hi" if re.search(r"[ऀ-ॿ]", q) else "en"


# ------------------------------------------------------------------ helpers
@functools.lru_cache(maxsize=8)
def _summary(key):
    import summary_engine as SE
    b, today = key
    return SE.summarise(BirthData(*b), datetime.fromisoformat(today), years=12)


def _bkey(b: BirthData):
    return (b.year, b.month, b.day, b.hour, b.minute, b.tz_hours, b.lat, b.lon)


CITE_ONLY = ["Durga Saptashati", "Devi Mahatmya", "Valmiki Ramayana", "Ramayana", "Mahabharata", "Bhagavad Gita", "Grahayamala Tantra"]
# scripture names that are also prayers: dropped only as a bracketed citation, "(Durga Saptashati, Argala)", never from a remedy itself


@functools.lru_cache(maxsize=1)
def book_names() -> tuple:
    """source/book names a client must never see: classical_match families, the corpus files' own "text" titles
    (first words up to 'of', a bracket, comma or colon), and a fixed list"""
    import glob
    import classical_match as CM
    names = {n for _, n in CM.BOOK_FAMILY if n != "Nadi"} | {
        "Lal Kitab", "Brihat Parashara Hora Shastra", "BPHS", "Parashara", "Shadbala", "KP", "Jaimini", "Muhurta Chintamani", "Prashna Marga",
        "Prasna Marga", "Tajika", "Vimshottari", "Cheiro", "Skanda Purana", "Padma Purana", "Bhavishya Purana", "Agni Purana", "Garuda Purana",
        "Matsya Purana", "Vishnu Purana", "Shiva Purana", "Markandeya Purana", "Narada Purana", "Manusmriti", "Yajnavalkya Smriti",
        "Charaka Samhita", "Sushruta Samhita", "Krishnamurti", "Mantra Maharnava", "Shatpanchasika", "Prashna Tantra", "Tajika Neelakanthi"}
    for f in glob.glob(os.path.join(HERE, "..", "rules", "corpus", "*.json")):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        t = d.get("text") if isinstance(d, dict) else None
        if not isinstance(t, str):
            continue
        n = re.split(r"\s*(?:\(|,|:|;| of | - |\bchapters?\b|\bpart\b|\bBook\b|\bVol\b|\d)", t)[0].strip()
        words = n.split()
        if 1 <= len(words) <= 4 and all(w[:1].isupper() for w in words) and n != "Nadi":
            names.add(n)
    return tuple(sorted(names, key=len, reverse=True))


def _strip_sources(s: str) -> str:
    """client copy carries no source names (v5 unsrc rule)"""
    names = book_names()
    alt = "|".join(re.escape(n) for n in names + tuple(CITE_ONLY))
    s = re.sub(r"\s*\([^()]*\b(" + alt + r")\b[^()]*\)", "", s)        # a bracket that names a source goes whole
    for n in names:
        s = re.sub(r"\(?\b" + re.escape(n) + r"\b[\s\d.:,;-]*\)?", "", s)
    return re.sub(r"\s{2,}", " ", s).replace(" ,", ",").replace(" .", ".").strip()


JARGON = re.compile(r"D\d+ house \d+|chara karaka \w+|arudha \w+|via dispositor \w+|karaka \([\d.]+\)|\(\)|D9|navamsa", I)


def _ordinal(n):
    n = int(n); return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _plain(s: str) -> str:
    """client wording: no internal shorthand"""
    s = re.sub(r"\b(\d{1,2})th\b", lambda m: _ordinal(m.group(1)), s)
    s = re.sub(r"\brules (\d{1,2})\b", lambda m: f"rules your {_ordinal(m.group(1))} house", s)
    s = re.sub(r"\baspects (\d{1,2})\b", lambda m: f"looks at your {_ordinal(m.group(1))} house", s)
    s = re.sub(r"\bsits in (\d{1,2})\b", lambda m: f"sits in your {_ordinal(m.group(1))} house", s)
    s = re.sub(r" \((supporting)\)", "", s)
    return s


def _why(items):
    return ", ".join(x for x in items if not JARGON.search(x))[:160]


def _area_row(S, dmn):
    return next((a for a in S["areas"] if a["domain"] == dmn), None)


def _verdict_words(F):
    if F >= 0.30: return "yes: the chart clearly supports this", "हाँ: कुंडली इसका साफ़ साथ देती है"
    if F >= 0.12: return "likely, with steady effort", "संभव है, लगातार प्रयास से"
    if F > -0.12: return "possible, but mixed: it comes with effort and timing", "संभव, पर मिश्रित: प्रयास और सही समय से"
    if F > -0.30: return "not easily: there are blocks to work through first", "आसानी से नहीं: पहले कुछ रुकावटें दूर करनी होंगी"
    return "hard for now: the chart shows strong blocks; remedies and patience come first", "अभी कठिन: कुंडली में मज़बूत रुकावटें हैं; पहले उपाय और धैर्य"


def _windows(row, today_iso, k=3):
    out = []
    for t in row.get("timing", []):
        if t["end"] < today_iso:
            continue
        out.append({"from": t["start"], "to": t["end"], "period": f"{t['md']}-{t['ad']}", "reading": t["reading"],
                    "stronger_when": t.get("double_transit") or [], "strength": t.get("strength")})
        if len(out) >= k:
            break
    return out


# ------------------------------------------------------------------ main
def ask(question: str, birth: BirthData | None = None, today: datetime | None = None, *, name: str | None = None,
        partner: BirthData | None = None, place: tuple | None = None, relation: str | None = None, gender: str | None = None,
        audience: str = "client") -> dict:
    """place = (lat, lon, tz) where the client is now (for prashna, muhurta, today). audience: client | astrologer."""
    A = _ask(question, birth, today, name=name, partner=partner, place=place, relation=relation, gender=gender, audience=audience)
    if birth is not None and A["mode"] != "stop":
        _all_checks(A, birth, today or datetime.now(), partner, place)
    return A


CLASH = ("Some other checks in the chart point the other way, so treat this answer as mixed, not firm.",
         "कुंडली की कुछ और जाँचें उल्टी दिशा दिखाती हैं, इसलिए इस उत्तर को पक्का नहीं, मिला-जुला मानें।")


def _all_checks(A, b, today, partner, place):
    """owner, 1 Jan 2027: all 22 checks are considered in every question (engine/full_check.py); the other person's chart only
    when the question is about them. The table is for the astrologer; a client sees one line, and only when a clear majority
    of the checks goes against the engine's verdict for an area the client may be given a verdict on."""
    import full_check as FC
    ar = A.get("areas") or (["marital_harmony"] if A["intent"] == "compatibility" else ["career_job"] if A["intent"] == "career_fit" else [])
    f = A["full_check"] = FC.for_question(b, today.date().isoformat(), ar, place, partner if A["intent"] == "compatibility" else None)
    A["used"].append("full_check.for_question [" + ", ".join(f["areas"]) + "] (22 checks)")
    bad = []
    if any("summary_engine area " in str(l["src"]) for l in A["lines"]):
        S = _summary((_bkey(b), today.date().isoformat()))
        for d, v in f["areas"].items():
            row = _area_row(S, d) or {}
            v_hit = "final" in row and FC.clash(v, row["final"])
            f["areas"][d] = dict(v, clash=v_hit)
            if v_hit and (A["audience"] == "astrologer" or _rule(d) == "gates"):
                bad.append(d)
    if bad:
        A["lines"].append({"en": CLASH[0], "hi": CLASH[1], "src": "full_check.clash " + ", ".join(bad)})
        A["text"] = to_text(A)
    if A["audience"] == "astrologer":
        A["text"] += "\n\n" + "\n".join(FC.to_md(v) for v in f["areas"].values())


def _ask(question, birth, today, *, name, partner, place, relation, gender, audience) -> dict:
    question = (question or "").strip()[:2000]
    today = today or datetime.now()
    tiso = today.date().isoformat()
    A = {"question": question, "lang": lang_of(question), "audience": audience, "made_on": tiso, "lines": [], "used": [],
         "areas": [], "intent": None, "mode": "normal", "_today": today.date()}
    say = lambda en, src, hi=None: A["lines"].append({"en": en, "hi": hi, "src": src})  # noqa: E731

    # 1. safety
    sg = SG.scan(question)
    A["safety"] = sg
    A["used"].append("safety_gate.scan")
    if sg["mode"] == "stop":
        A["mode"] = "stop"
        for l in sg["lines"]:
            say(l if isinstance(l, str) else l.get("en", str(l)), "safety_gate")
        return _finish(A)
    for l in sg["lines"]:
        say(l if isinstance(l, str) else l.get("en", str(l)), "safety_gate (put first)")

    # 1b. asks the chart is never used for
    hits = [(k, line) for k, rx, line in GUARD if rx.search(question)]
    if hits:
        A["intent"] = "guarded: " + ", ".join(k for k, _ in hits)
        for k, line in hits:
            say(line, f"ask.GUARD[{k}] (owner client rules: no death, illness, child-sex, fidelity, caste, gem or costly-puja answers)")
        if birth is not None and all(k in REMEDY_AFTER for k, _ in hits):
            import problem_reading as PR
            A["gender"] = gender
            if any(k == "black_magic" for k, _ in hits):
                return _finish(_protective(A, birth, today, say))
            r0 = next((n for n, rx in ROUTES if rx.search(question)), None)
            if r0 in ("pointers", "nakshatra"):        # "mera ishta devta aur kaunsa ratna": the ishta part is still answered
                A["route"] = r0
                {"pointers": _pointers, "nakshatra": _nakshatra}[r0](A, question, birth, today, say)
                return _finish(A)
            if re.search(r"sade ?sati|saadhe ?saati|sadhe ?sati|dhaiy|ढैया|साढ़े", question, I):
                _saturn_period_remedy(A, birth, today, say)      # remedies for the period named, not an unrelated area
                return _finish(A)
            named = [p for p, rx in PLANET_WORDS.items() if re.search(rx, question, I)] + \
                [pl for rx, pl in GEM_PLANET if re.search(rx, question, I)]
            if named and not any(re.search(rx, question, I) for rx, _, _ in DOSHA_Q) and not MANGLIK_Q.search(question):
                for p in list(dict.fromkeys(named))[:2]:
                    _planet_remedy(A, birth, today, p, say)
                return _finish(A)
            ar = PR.resolve(question) or [k for rx, k in EXTRA_AREAS if re.search(rx, question, I)][:1]
            ar = [a for a in ar if __import__("summary_engine").client_rule(a) == "gates"]
            if not ar:
                S = _summary((_bkey(birth), tiso))
                ar = [a["domain"] for a in S["areas"] if a.get("mode") == "scored" and __import__("summary_engine").client_rule(a["domain"]) == "gates"][:1]
            A["gender"] = gender
            dq = [key for rx, _, key in DOSHA_Q if re.search(rx, question, I)] + (["Manglik"] if MANGLIK_Q.search(question) else [])
            dqx = [(names, key) for rx, names, key in DOSHA_Q if re.search(rx, question, I)]
            if dqx and dqx[0][0]:
                import yoga_registry as YR
                regp = {y["name"] for y in YR.register(birth, tiso)["present"]}
                if not regp & set(dqx[0][0]):
                    say(f"Checked: {dqx[0][0][0].split(' (')[0]} is not formed in your chart, so no puja or remedy is needed for it.",
                        "yoga_registry absent (no remedy for a dosha not in the chart)")
                    return _finish(A)
            if dq:
                A["areas"] = ar
                _dosha_free_lines(A, birth, today, dq[0], say)
            else:
                _remedies(A, birth, today, ar[0], say, relation, short=True)
        return _finish(A)
    import chart_facts as CF
    cf = CF.classify(question)
    known = any(rx.search(question) for _, rx in ROUTES) or MANGLIK_Q.search(question) or cf["kind"] or PANCHANG_Q.search(question) or \
        any(re.search(rx, question, I) for rx, _, _ in DOSHA_Q) or intent_of(question) in ("numerology", "compatibility", "muhurta", "vastu", "today")
    if len(re.findall(r"[A-Za-z\u0900-\u097F]{2,}", question)) < 2 and not known:      # "varshphal 2027" is clear
        A["intent"] = "unclear"
        say("Please write your question in a few words, for example: 'when will my debt clear' or 'meri naukri kab lagegi'.", "ask (question unclear)")
        return _finish(A)

    # 1c. today's panchang (rahu kaal, choghadiya, abhijit): no birth chart needed
    if PANCHANG_Q.search(question) and not re.search(r"\b(janam|janm|birth|born)\b|जन्म", question, I):
        A["intent"] = "panchang"
        lat, lon, tz = place or ((birth.lat, birth.lon, birth.tz_hours) if birth else (28.6139, 77.2090, 5.5))
        return _finish(_panchang(A, question, today, lat, lon, tz, say, place is None and birth is None))

    # 2-3. intent and area
    it = intent_of(question)
    A["intent"] = it
    import problem_reading as PR
    areas = PR.resolve(question, relation=relation)
    if not areas:
        areas = [k for rx, k in EXTRA_AREAS if re.search(rx, question, I)][:2]
    if "property_home" in areas and (not PROPERTY_Q.search(question) or HOUSE_Q.search(question)):
        areas = [a for a in areas if a != "property_home"]       # "which house is my Saturn in": a chart house, not property
    if re.search(r"ghar (me|mein|ka|ki|ke) (shanti|sukh|mahol|maahol|kalah|kalesh|klesh|jhagd\w*)|घर (में|का|की) (शांति|माहौल|कलह|झगड़)", question, I):
        areas = list(dict.fromkeys(["family_harmony" if a == "property_home" else a for a in areas] or ["family_harmony"]))   # home peace = family
    if HAVE_CHILD_Q.search(question):
        areas = list(dict.fromkeys(["children_conception" if a == "children_wellbeing" else a for a in areas] or ["children_conception"]))
    A["areas"] = areas
    A["_partner"] = partner
    third = re.search(r"\b(my|meri|mera|mere)\s+(son|daughter|beta|beti|bhai|brother|sister|behen|behan|mother|father|mummy|papa|maa|"
                      r"husband|wife|pati|patni|friend|boss)\b|\b(beti|beta|bhai|behen|behan|sister|brother|papa|mummy)\s+(ki|ka|ke)\b", question, I)
    A["third_party"] = bool(third)

    lat, lon, tz = place or ((birth.lat, birth.lon, birth.tz_hours) if birth else (28.6139, 77.2090, 5.5))

    if OTHER_CHART_Q.search(question):
        A["intent"] = "other_person"
        say("Another person's nature or future is not read from your chart. With their consent and their own birth details, their chart "
            "can be read; from yours, only how the matter touches your own life can be seen.", "ask (another person's chart: owner rule)",
            "किसी दूसरे व्यक्ति का स्वभाव या भविष्य आपकी कुंडली से नहीं पढ़ा जाता। उनकी सहमति और उनके अपने जन्म विवरण से उनकी कुंडली देखी जा सकती है; "
            "आपकी कुंडली से केवल यह दिखता है कि यह बात आपके जीवन को कैसे छूती है।")
        return _finish(A)
    if re.search(r"मानसिक|mansik|maansik", question, I) and not re.search(r"सम्मान|प्रतिष्ठा|इज़्ज़त|इज्जत|izz?at|reputation|samman", question, I):
        areas = A["areas"] = [a for a in areas if a != "status_reputation"] or ["mental_health"]   # "मानसिक" is not "मान" (respect)
    if it == "vastu" and (birth is None or any(layout_parse(question).get(k) for k in
                                                  ("length", "facing", "pada", "door", "door_side", "slope", "extensions", "cuts", "rooms"))):
        A["route"] = "vastu"                            # plot / house details: chart-based steps (when born details given), then the layout check
        return _finish(_vastu(A, birth, today, areas, say))

    # questions that need no birth chart
    personal = re.search(r"\b(my|me|i|mera|meri|mere|mujhe|main)\b|मेरा|मेरी|मेरे|मुझे", question, I)
    if it == "knowledge" and not personal:
        return _finish(_knowledge(A, question, say))
    route = route_of(question, it, areas)
    dosha_hit = bool(MANGLIK_Q.search(question) or any(re.search(rx, question, I) for rx, _, _ in DOSHA_Q))
    fk = _facts_kind(question, cf, it, areas, route, dosha_hit)
    if fk == "dasha":
        route = None                                    # "my yogini dasha": the named system, not the Vimshottari plan
    rel = None if it in ("compatibility", "muhurta", "numerology", "vastu", "today") or HAVE_CHILD_Q.search(question) or dosha_hit \
        else _relative_of(question)
    if birth is None and (route or dosha_hit or fk):
        say("For this I need your birth date, time and place; with them the answer comes from your own chart.", "ask (needs a birth chart)")
        return _finish(A)
    lost = re.search(r"\b(lost|missing|stolen|misplaced|kho gay|kho gai|kho diya|gum ho)\w*|खो गय", question, I)
    if birth is None and lost:
        return _finish(_prashna(A, question, today, lat, lon, tz, say, place is None))
    if birth is None:
        if FACTOR_WORDS.search(question) or (it not in ("yes_no", "when", "remedy", "muhurta", "numerology") and not areas):
            say("For this I need your birth date, time and place; with them the answer comes from your own chart.", "ask (needs a birth chart)")
            return _finish(A)
        if it == "muhurta":
            return _finish(_muhurta(A, question, None, today, lat, lon, tz, say))
        if it == "numerology":
            return _finish(_numbers(A, question, None, name, say))
        return _finish(_prashna(A, question, today, lat, lon, tz, say, place is None))

    # 4-5. birth-chart answers
    if lost and not areas:
        return _finish(_prashna(A, question, today, lat, lon, tz, say, False))
    if rel:
        A["route"] = "relative"
        return _finish(_relative(A, question, birth, today, rel, it, say))
    if fk and fk not in ("planet_position", "house_strength"):
        A["route"] = "facts"
        return _finish(_facts(A, question, birth, today, fk, say))
    if route:
        A["route"] = route
        fn = {"birth_shanti": _birth_shanti, "pointers": _pointers, "nakshatra": _nakshatra, "dasha": _dasha,
              "transit": _transit, "annual": _annual, "kp": _kp}[route]
        A["_place"] = (lat, lon, tz)
        return _finish(fn(A, question, birth, today, say))
    if dosha_hit and it not in ("compatibility", "muhurta"):
        return _finish(_factor(A, question, birth, today, say))
    planet_named = any(re.search(rx, question, I) for rx in PLANET_WORDS.values())
    if planet_named and DAAN_Q.search(question) and it not in ("compatibility", "muhurta"):
        return _finish(_factor(A, question, birth, today, say))        # "moon ke liye kya daan karu": that planet's upay
    if fk in ("planet_position", "house_strength") or (HOUSE_Q.search(question) and not areas and it not in ("compatibility", "muhurta", "vastu")):
        A["route"] = "house"
        return _finish(_house(A, question, birth, today, say, fk))
    if MANTRA_Q.search(question) and not areas and not any(re.search(rx, question, I) for rx in PLANET_WORDS.values()) \
            and it not in ("compatibility", "muhurta", "numerology", "vastu", "today"):
        A["route"] = "remedy_general"                  # "which god should I pray to", "navagraha shanti kaise karein"
        return _finish(_general_remedy(A, question, birth, today, say))
    if it not in ("compatibility", "muhurta", "numerology", "vastu", "today", "knowledge") and not areas and \
            (FACTOR_WORDS.search(question) or any(re.search(rx, question, I) for rx in PLANET_WORDS.values())):
        return _finish(_factor(A, question, birth, today, say))
    if it == "compatibility":
        return _finish(_compat(A, birth, partner, say))
    if it == "muhurta":
        return _finish(_muhurta(A, question, birth, today, lat, lon, tz, say))
    if it == "career_fit" or (it in ("general", "remedy") and areas[:1] == ["career_job"] and re.search(r"kaun|which|konsa|kya kaam|kaunsa", question, I)):
        return _finish(_career(A, birth, tiso, say))
    if it == "numerology":
        return _finish(_numbers(A, question, birth, name, say))
    if it == "today":
        return _finish(_today(A, birth, today, lat, lon, say))
    if it == "vastu":
        return _finish(_vastu(A, birth, today, areas, say))
    if it == "knowledge" and areas:
        it = A["intent"] = "general"
    A["gender"] = gender
    return _finish(_area_answer(A, birth, today, areas, it, say, relation))


def _finish(A):
    A.pop("_today", None)
    A.pop("_partner", None)
    A.pop("_bal", None)
    A.pop("_book_n", None)
    A.pop("_sacred", None)
    A.pop("_place", None)
    qc = str(A.get("route", "")).startswith("prashna")
    A["disclaimer"] = PRASHNA_DISCLAIMER if qc else DISCLAIMER
    A["disclaimer_hi"] = PRASHNA_DISCLAIMER_HI if qc else DISCLAIMER_HI
    if A.pop("_layout_only", False):
        A["disclaimer"], A["disclaimer_hi"] = LAYOUT_DISCLAIMER, LAYOUT_DISCLAIMER_HI
    if A.pop("_panchang_only", False):
        A["disclaimer"] = PANCHANG_DISCLAIMER
        A["disclaimer_hi"] = PANCHANG_DISCLAIMER_HI
    if A["audience"] == "client":
        asked_gem = A.get("intent", "") and "gem" in str(A.get("intent"))
        keep = []
        for l in A["lines"]:
            if l.get("private"):
                continue                     # the astrologer's private sacred reading never reaches a client
            if l["src"].startswith("problem_reading.avoid") and not asked_gem:
                continue                     # gem warnings only when gems were asked about
            if re.search(r"maraka", l["en"], I):
                l["en"] = re.sub(r":[^:]*maraka[^.]*", "", l["en"], flags=I)
            l["en"] = _plain(_strip_sources(l["en"]))
            if l.get("hi") and l["hi"] != NO_HI:
                l["hi"] = _strip_sources(l["hi"])
            keep.append(l)
        A["lines"] = keep
    if A["lang"] == "hi":
        for l in A["lines"]:
            if not l.get("hi"):
                l["hi"] = hindi(l["en"])
            if l.get("hi") and l["hi"] != NO_HI:
                l["hi"] = _hi_names(l["hi"])
        def latin(t):
            t = re.sub(r"\b[A-Z]{1,3}\d+\b|\([^()]*\)|\d", "", t or "")
            return len(re.findall(r"[A-Za-z]", t)) > 2 * len(re.findall(r"[\u0900-\u097F]", t))
        shown = [l for l in A["lines"] if l.get("hi") != NO_HI]
        eng = [l for l in shown if latin(l.get("hi") or l["en"])]
        if len(shown) - len(eng) >= 1:
            for l in eng:
                l["hi"] = NO_HI          # an English-only line is left out of a Hindi answer
    A["text"] = to_text(A)
    return A


# ------------------------------------------------------------------ area answers (when / yes-no / why / remedy / general)
def _area_answer(A, b, today, areas, it, say, relation):
    import summary_engine as SE, problem_reading as PR
    S = _summary((_bkey(b), today.date().isoformat()))
    A["used"].append("summary_engine.summarise (promise, books, yogas, KP, timing)")
    if not areas:  # overall reading
        A["intent"] = "general" if it in ("general", "yes_no") else it
        return _overall(A, S, b, today, say)
    tiso = today.date().isoformat()
    for dmn in areas[:2]:
        row = _area_row(S, dmn)
        rule = _rule(dmn)
        title = row["en"] if row else dmn
        if rule == "never" and A["audience"] == "client":
            say(f"{title}: this part of life is not read from the chart in a client answer. Please speak to a qualified "
                f"professional; the general steps below are safe for everyone.", f"client rule '{rule}' for {dmn}",
                f"{(row or {}).get('hi') or title}: जीवन का यह हिस्सा क्लाइंट उत्तर में कुंडली से नहीं पढ़ा जाता। कृपया योग्य विशेषज्ञ से बात करें; "
                f"नीचे दिए सामान्य कदम सबके लिए सुरक्षित हैं।")
            _care(A, b, today, dmn, say)
            continue
        if rule == "care_only" and A["audience"] == "client":
            say(f"{title}: here the answer is care steps, not a prediction.", f"client rule '{rule}' for {dmn}",
                f"{(row or {}).get('hi') or title}: यहाँ उत्तर देखभाल के कदम हैं, भविष्यवाणी नहीं।")
            _care(A, b, today, dmn, say)
            continue
        if row is None or "final" not in row:
            say(f"{title}: no scored reading for this area; the steps below still apply.", f"summary_engine: no row for {dmn}")
            _remedies(A, b, today, dmn, say, relation, short=True)
            continue
        F = row["final"]
        v_en, v_hi = _verdict_words(F)
        if it in ("yes_no", "when", "general", "why", "remedy"):
            agree = f"; {row['agreement']}" if abs(F) >= 0.05 else ""
            say(f"{title}: {v_en}. (Chart reading: {row['verdict']}{agree}.)",
                f"summary_engine area {dmn}: final {F} = promise {row['weights']['promise']} + books {row['weights']['books']} + yogas {row['weights']['yogas']}",
                f"{row.get('hi', '')}: {v_hi}।")
        if it in ("why", "general", "yes_no") or it == "when":
            for s in row["supports"][:2]:
                w = _why(s["why"][:3])
                say(f"Helping: {s['planet']}" + (f" ({w})." if w else "."), f"domain_model supports, {dmn}")
            for d in row["drivers"][:2]:
                w = _why(d["why"][:3])
                say(f"Holding back: {d['planet']}" + (f" ({w})." if w else "."), f"domain_model drivers, {dmn}")
            for bk in row.get("books", [])[:2]:
                if bk.get("en") and rule == "gates":
                    say(bk["en"], "book rules " + ", ".join(bk.get("refs", [])[:3]))
        if it in ("when", "yes_no", "general"):
            if rule == "gates":
                ws = _windows(row, tiso)
                if ws:
                    for w in ws:
                        tone = {"good": "supportive", "hard": "testing"}.get(w["reading"], "mixed")
                        say(f"Window {w['from'][:7]} to {w['to'][:7]} ({w['period']} period): {tone} for {title.lower()}"
                            + (f"; strongest around {', '.join(a if a == z else a + ' to ' + z for a, z in w['stronger_when'][:2])}" if w["stronger_when"] else "") + ".",
                            f"summary_engine.timing_for {dmn} (switched-on sub-period; double transit)")
                else:
                    say(f"No strongly marked window for {title.lower()} in the next 12 years; the result builds through steady effort "
                        f"rather than one dated turn.", f"summary_engine.timing_for {dmn}: no switched-on period")
                if it == "when":
                    _kp_check(A, b, today, dmn, title, ws, say)
            elif it == "when" or re.search(r"\b(19|20)\d\d\b|before (age )?\d\d|\d\d (saal|sal|varsh) (se pehle|tak|ki umar)|साल (में|तक)|\d{4} (में|me)", A["question"], I):
                say(f"Dates are not given for {title.lower()}: the chart is read for this area, but timing is not predicted.",
                    f"client rule '{rule}' (no timing for this area)")
        if it in ("remedy", "general", "why", "when", "yes_no"):
            _remedies(A, b, today, dmn, say, relation, short=it not in ("remedy",))
    if A.get("third_party"):
        A["lines"].insert(0, {"en": "This is read from your own chart, for how the matter touches your life. For the other person's own "
                                    "answer, share their birth details.", "hi": None, "src": "ask (question about another person)"})
    if any(_rule(d) not in ("never", "care_only") for d in areas[:2]):
        rp = S["running_period"]
        say(f"Running period: {rp['md']} main period, {rp['ad']} sub-period.", "chart.vimshottari")
    if A["audience"] == "astrologer":
        A["astrologer"] = {d: _area_row(S, d) for d in areas[:2]}
        _astro_depth(A, b, today, areas[:2], say)
    return A


def _remedies(A, b, today, dmn, say, relation, short=False):
    import problem_reading as PR
    try:
        r = PR.reading(b, [dmn], today, gender=A.get("gender"), text=A["question"], profile=(A.get("safety") or {}).get("profile") or None)
    except Exception as e:  # pragma: no cover - never fail the whole answer
        say("Remedies could not be worked out for this area right now.", f"problem_reading error: {e}")
        return
    A["used"].append(f"problem_reading.reading [{dmn}] (fault funnel, balance, remedy rulebook)")
    a = r["areas"][0] if r.get("areas") else {}
    if a.get("now"):
        say(a["now"], f"problem_reading.now {dmn}")
    if not short:
        for c in a.get("causes", [])[:3]:
            say(c, f"problem_reading.causes {dmn}")
    for h in a.get("helps", [])[:2]:
        say("Practical step: " + h, f"problem_reading.helps {dmn}")
    J = a.get("jyotish") or {}
    for rm in (J.get("remedies") or [])[:3 if not short else 1]:
        say("Remedy: " + rm["text"] + (f" Why: {rm['why']}" if rm.get("why") and not short else ""), f"remedy rulebook ({rm.get('planet')}, {rm.get('role')})")
    for cd in (J.get("conduct") or [])[:2 if not short else 1]:
        say("Way of living: " + cd["text"] + (f". Why: {cd['why']}" if cd.get("why") and not short else ""), f"conduct rule ({cd.get('planet')})")
    for p in ([] if A.get("third_party") else a.get("practice", [])[:2]):
        say("Practice: " + p, f"problem_reading.practice {dmn}")
    for x in a.get("avoid", [])[:2]:
        say(x + ".", f"problem_reading.avoid {dmn}")
    for m in a.get("must", [])[:1]:
        say(m, "remedy safety rule")
    if not short:
        fb = (r.get("start_with") or {}).get("fallback") or {}
        st = [x for x in (fb.get("stages", []) if isinstance(fb, dict) else []) if "fallback" in str(x.get("when", ""))]
        if isinstance(fb, dict) and fb.get("how_to_judge") and st:
            say("How to judge: " + fb["how_to_judge"].split(". ")[0] + ".", "arbiter.fallback how_to_judge")
        for x in st[:2]:
            if isinstance(x, dict) and x.get("when"):
                do = x.get("do")
                do = "; ".join(map(str, do[:3])) if isinstance(do, list) else str(do or "")
                say(f"If nothing changes: {x['when']}: {do}".rstrip(": "), "arbiter.fallback (plan 2/3)")
    td = a.get("task_days")
    if td and td.get("dates"):
        d = td["dates"][:3]
        say(f"{td.get('label', 'Good days')}: " + "; ".join(f"{x['date']} ({x['vara']})" for x in d) + ".", "muhurta.task_days",
            "इस काम के लिए अच्छे दिन: " + "; ".join(f"{x['date']} ({x['vara']})" for x in d) + "।")


def _care(A, b, today, dmn, say):
    import problem_reading as PR
    try:
        r = PR.reading(b, [dmn], today, text=A["question"])
        a = r["areas"][0] if r.get("areas") else {}
        for h in (a.get("helps") or [])[:3]:
            say("Step: " + h, f"problem_reading.helps {dmn} (care)")
        if a.get("care") and A["audience"] == "astrologer":     # care notes are instructions to the reader, not client text
            say(str(a["care"]), f"problem_reading.care {dmn}")
        A["used"].append(f"problem_reading.reading [{dmn}] care steps")
    except Exception as e:  # pragma: no cover
        say("Please speak to a qualified professional about this.", f"problem_reading error: {e}")


def _overall(A, S, b, today, say):
    import summary_engine as SE
    shown = [a for a in S["areas"] if a.get("mode") == "scored" and SE.client_rule(a["domain"]) == "gates"][:5]
    say("Overall, the parts of life that matter most in your chart right now:", "summary_engine priority (0.6|F| + 0.4|pull now|)")
    for a in shown:
        say(f"{a['en']}: {a['verdict']} ({a['tier']} priority).", f"summary_engine area {a['domain']} final {a['final']}")
    rp = S["running_period"]
    say(f"Running period: {rp['md']} main period, {rp['ad']} sub-period.", "chart.vimshottari")
    for l in rp.get("book_lines", [])[:3]:
        say(l["en"], "book period rules " + ", ".join(l.get("refs", [])[:2]), l.get("hi"))
    nxt = [e for e in S["life_timeline"] if e["end"] >= today.date().isoformat()][:2]
    dom_of = {a["en"]: a["domain"] for a in S["areas"]}
    dated = lambda t: "†" not in t and t in dom_of and _rule(dom_of[t]) == "gates"  # noqa: E731  (no dates for health, marriage, children, family, mind)
    for e in nxt:
        g = [x[0] for x in e["good"] if dated(x[0])][:3]
        h = [x[0] for x in e["hard"] if dated(x[0])][:3]
        say(f"{e['start'][:7]} to {e['end'][:7]} ({e['md']}-{e['ad']}): " + (f"supportive for {', '.join(g)}" if g else "")
            + ("; " if g and h else "") + (f"testing for {', '.join(h)}" if h else "") + ("" if g or h else "no strong turn") + ".",
            "summary_engine.life_timeline")
    if shown:
        _remedies(A, b, today, shown[0]["domain"], say, None, short=True)
    return A


# ------------------------------------------------------------------ "is Shani bad for me", "do I have raj yog", "shani ke upay"
def _balance(A, b, today):
    """remedy balance per planet (prayer_ok, daan_ok, action) from problem_reading, for the asked area or the chart's top area"""
    if "_bal" in A:
        return A["_bal"]
    import problem_reading as PR, summary_engine as SE
    ar = [a for a in A.get("areas", []) if SE.client_rule(a) == "gates"]
    if not ar:
        S = _summary((_bkey(b), today.date().isoformat()))
        ar = [a["domain"] for a in S["areas"] if a.get("mode") == "scored" and SE.client_rule(a["domain"]) == "gates"][:1] or ["career_job"]
    try:
        r = PR.reading(b, ar[:1], today, text=A["question"])
        A["_bal"] = r.get("balance") or {}
    except Exception:  # pragma: no cover
        A["_bal"] = {}
    A["used"].append(f"problem_reading balance [{ar[0]}] (prayer_ok, daan_ok per planet)")
    return A["_bal"]


DAAN_PLANET = [(r"masoor|toor", ("Mars",)), (r"mustard|sarson|til\b|black", ("Saturn",)), (r"chana|turmeric|haldi|yellow", ("Jupiter",)),
               (r"eclipse", ("Sun", "Moon")), (r"rice|milk|white", ("Moon",)), (r"wheat|jaggery|gud", ("Sun",)), (r"moong|green", ("Mercury",))]


def _daan_ok_line(text, bal):
    """a giving (daan) line passes only when the balance allows giving away that planet's things"""
    if not re.search(r"\bdaan\b|\bgive\b|donat", text, I):
        return True
    for rx, pls in DAAN_PLANET:
        if re.search(rx, text, I):
            return all((bal.get(p) or {}).get("daan_ok") for p in pls)
    return False


def _dosha_free_lines(A, b, today, key, say):
    import remedy_universe as RU
    free, _out, _tier = RU.DOSHA[key]
    bal = _balance(A, b, today)
    n = 0
    for t in free:
        if re.search(r"^Match with|^Check the classical", t):
            continue                                  # matching advice belongs to a two-chart answer
        if not _daan_ok_line(t, bal):
            continue
        say("Remedy: " + t + ".", f"remedy_universe.DOSHA[{key[:30]}] free items (costly items are left out"
            + ("; giving passed the balance daan_ok check)" if re.search(r"\bdaan\b|\bgive\b|donat", t, I) else ")"))
        n += 1
    n += _book_lines(A, b, today, say, dosha=key)
    say("No costly puja is needed for this; the free steps above are enough when done with faith and regularity.", "remedy_universe.DOSHA (costly items OUT)",
        "इसके लिए महँगी पूजा की ज़रूरत नहीं; ऊपर के मुफ़्त कदम श्रद्धा और नियम से करना काफ़ी है।")
    return n


SEVA_HI = {"Sun": "पिता और बड़ों का सम्मान और सेवा करें", "Moon": "माँ की सेवा करें और उनका आशीर्वाद लें",
           "Mars": "भाइयों से अच्छे संबंध रखें", "Mercury": "बहनों, बेटियों और बुआ-मौसी का सम्मान करें",
           "Jupiter": "गुरु, बड़ों और पुरोहितों का सम्मान करें", "Venus": "जीवनसाथी और स्त्रियों का सम्मान करें",
           "Saturn": "मज़दूरों और ज़रूरतमंदों की मदद करें", "Rahu": "छल, नशे और शॉर्टकट से बचें", "Ketu": "आध्यात्मिक साधना करें"}
DAAN_HI = {"Sun": "गेहूँ", "Moon": "चावल", "Mars": "मसूर दाल", "Mercury": "हरी मूँग", "Jupiter": "चने की दाल", "Venus": "दही",
           "Saturn": "काले तिल", "Rahu": "काला/नीला कपड़ा", "Ketu": "रंग-बिरंगा कंबल"}
TREE_HI = {"Sun": "बेल", "Moon": "पलाश", "Mars": "खैर", "Mercury": "अपामार्ग (चिरचिटा)", "Jupiter": "पीपल", "Venus": "गूलर",
           "Saturn": "शमी", "Rahu": "दूर्वा घास", "Ketu": "कुशा घास"}
DAY_HI = {"Sunday": "रविवार", "Monday": "सोमवार", "Tuesday": "मंगलवार", "Wednesday": "बुधवार", "Thursday": "गुरुवार", "Friday": "शुक्रवार",
          "Saturday": "शनिवार", "Tuesday/Saturday": "मंगलवार/शनिवार"}


def _planet_remedy(A, b, today, p, say):
    import remedy_universe as RU, trees as TRE
    bal = _balance(A, b, today)
    x = bal.get(p) or {}
    d = RU.PLANET[p]
    ph, dh = PL_HI[p], DAY_HI.get(d["day"], d["day"])
    if x.get("prayer_ok"):
        st = d['stotra'].split(';')[0].strip()
        say(f"Remedy: {st} on {d['day']}s.", f"remedy_universe.PLANET[{p}] stotra (balance: prayer_ok)", f"उपाय: {dh} को {st}।")
    sv = d["seva"].split(";")[0].strip()
    say(f"Way of living: {sv[0].upper() + sv[1:]}" + ("" if re.match(r"(help|serve|respect|care)", sv, I) else " (respect and help them)") + f"; this keeps {p} steady.",
        f"remedy_universe.PLANET[{p}] seva", f"जीवन-शैली: {SEVA_HI[p]}; इससे {ph} स्थिर रहता है।")
    if x.get("daan_ok"):
        say(f"Remedy: give a little {d['daan'].split(',')[0].strip()} on a {d['day']}, as per your means.", f"remedy_universe.PLANET[{p}] daan (balance: daan_ok)",
            f"उपाय: {dh} को अपनी सामर्थ्य के अनुसार थोड़ा {DAAN_HI[p]} दान करें।")
    else:
        say(f"Giving away {p}'s things is not advised for your chart now; " + ("prayer and conduct are enough." if x.get("prayer_ok") else "good conduct is enough."),
            f"balance {p}: daan_ok False",
            f"आपकी कुंडली के लिए अभी {ph} की चीज़ों का दान ठीक नहीं; " + ("प्रार्थना और अच्छा आचरण काफ़ी है।" if x.get("prayer_ok") else "अच्छा आचरण काफ़ी है।"))
    say(f"Tree: plant or care for a {TRE.PLANET_TREE[p]}; a small, steady act of care.", f"trees.PLANET_TREE[{p}]",
        f"पेड़: {TREE_HI[p]} लगाएँ या उसकी देखभाल करें; देखभाल का छोटा, नियमित काम।")
    for w in (x.get("why") or [])[:1]:
        say(w[0].upper() + w[1:] + ".", f"balance {p} why", NO_HI)
    _book_lines(A, b, today, say, planet=p)


def _saturn_period_remedy(A, b, today, say):
    """free steps for Sade Sati / dhaiya when one runs now, else a plain 'not running' line"""
    ss = _summary((_bkey(b), today.date().isoformat()))["sade_sati"]
    if any(x["running_now"] for k in ("sade_sati_detail", "dhaiya_detail") for x in ss.get(k) or []):
        _dosha_free_lines(A, b, today, "Sade Sati / Kantaka Shani", say)
    else:
        say("Neither Sade Sati nor dhaiya is running now, so no special remedy is needed for it; honest work and help to workers keep Saturn steady.",
            "summary_engine.sade_sati (not running now)",
            "अभी न साढ़े साती चल रही है न ढैया, इसलिए इसके लिए कोई विशेष उपाय ज़रूरी नहीं; ईमानदार मेहनत और मज़दूरों की मदद से शनि स्थिर रहता है।")


HOUSE_WORD_NO = {"pehle": 1, "doosre": 2, "teesre": 3, "chauthe": 4, "paanchve": 5, "chhathe": 6, "saatve": 7, "satve": 7, "aathve": 8,
                 "nauve": 9, "dasve": 10, "gyarahve": 11, "barahve": 12}


def _house(A, q, b, today, say, fk=None):
    """'which house is my Saturn in', 'is my 7th house strong': the chart house itself (never the property area).
    fk (chart_facts kind planet_position / house_strength): chart_facts lines first (degree, dignity, lordship, bhava bala),
    then only what analysis adds (occupants, ashtakavarga points)."""
    from analysis import analyse
    r = analyse(b, today.date().isoformat())
    A["used"].append("analysis.houses (sign, lord, occupants, SAV, house score); analysis.planets house")
    did = False
    if fk:
        did = _facts(A, q, b, today, fk, say, closing=False) > 0
    for p, rx in PLANET_WORDS.items():
        if fk == "planet_position" and did:
            break
        if re.search(rx, q, I) and p in r["planets"]:
            x = r["planets"][p]
            say(f"{p} sits in your {_ordinal(x['house'])} house, in {x['sign']}.", f"analysis.planets[{p}] house",
                f"{PL_HI[p]} आपके {x['house']}वें भाव में, {x['sign']} राशि में है।")
            did = True
    m = HOUSE_Q.search(q)
    n = None
    if fk == "house_strength":
        import chart_facts as CF
        n = CF.classify(q).get("house")
    elif m:
        g = [x for x in m.groups() if x and x.isdigit()]
        n = int(g[0]) if g else next((v for k, v in HOUSE_WORD_NO.items() if re.search(k, q, I)), None)
    if n and 1 <= n <= 12:
        h = next(x for x in r["houses"] if x["house"] == n)
        occ = [p["name"] for p in r["chart"]["planets"] if p.get("house") == n and p["name"] in PL_HI]
        strength = {"very favourable": "strong", "favourable": "fairly strong", "mixed": "of middling strength", "challenging": "on the weaker side",
                    "very challenging": "weak"}.get(h["verdict"], h["verdict"])
        if fk == "house_strength" and did:
            say(f"Your {_ordinal(n)} house ({h['meaning']}): " + (f"planets in it: {', '.join(occ)}." if occ else "no planet sits in it."),
                "analysis.houses (occupants)", f"आपका {n}वाँ भाव ({h.get('meaning_hi') or h['meaning']}): "
                + (f"इसमें ग्रह: {', '.join(PL_HI[p] for p in occ)}।" if occ else "इसमें कोई ग्रह नहीं।"))
        else:
            say(f"Your {_ordinal(n)} house ({h['meaning']}) is in {h['sign']}; its lord {h['lord']} sits in your {_ordinal(h['lord_in_house'])} house"
                + (f"; planets in it: {', '.join(occ)}" if occ else "; no planet sits in it") + ".", "analysis.houses (sign, lord, occupants)",
                f"आपका {n}वाँ भाव ({h.get('meaning_hi') or h['meaning']}) {h['sign']} राशि में है; इसका स्वामी {PL_HI.get(h['lord'], h['lord'])} {h['lord_in_house']}वें भाव में है"
                + (f"; इसमें ग्रह: {', '.join(PL_HI[p] for p in occ)}" if occ else "; इसमें कोई ग्रह नहीं") + "।")
        if fk == "house_strength" and did:
            say(f"A second check, the ashtakavarga, gives it {h['sav']} points (28 is average).", "analysis.houses SAV",
                f"दूसरी जाँच, अष्टकवर्ग, में इसे {h['sav']} अंक मिलते हैं (औसत 28)।")
        else:
            say(f"Overall this house is {strength} in your chart ({h['sav']} points of 28 average in the ashtakavarga).", "analysis.houses score and SAV",
                f"कुल मिलाकर यह भाव आपकी कुंडली में {h.get('verdict_hi') or h['verdict']} है (अष्टकवर्ग में {h['sav']} अंक; औसत 28)।")
        did = True
    if not did:
        say("Please name the house number or the planet you want to know about.", "ask.house", "कृपया भाव की संख्या या ग्रह का नाम बताएँ।")
    return A


MANGLIK_HI = {"no_dosha": "लोकप्रिय नियम से मंगल दोष नहीं है।",
              "cancelled": "लोकप्रिय नियम से मंगल दोष है, पर एक पारंपरिक अपवाद से यह निरस्त हो जाता है।",
              "partly_cancelled": "लोकप्रिय नियम से मंगल दोष है, जो पारंपरिक अपवादों से कुछ हल्का होता है।",
              "present": "लोकप्रिय नियम से मंगल दोष है; कोई पारंपरिक अपवाद लागू नहीं होता।"}
RULE_HI = [(r"joins or aspects", "के साथ है या उस पर दृष्टि डालता है:"), (r"in a kendra from (the )?lagna or Moon", "लग्न या चंद्र से केंद्र में"),
           (r"in its own sign or exalted", "अपनी या उच्च राशि में"), (r"in a friend's sign", "मित्र राशि में"), (r"\bwith\b", "के साथ"),
           (r"\bin the (\d+)th from (the )?(lagna|Moon|Venus)", r"\3 से \1वें में"), (r"\bin\b", "में")]


def _rule_hi(t):
    for rx, h in RULE_HI:
        t = re.sub(rx, h, t)
    return _hi_names(t.replace("lagna", "लग्न"))


def _manglik(A, b, say, who=None):
    import matching as MT
    from chart import vedic_chart
    m = MT.manglik(vedic_chart(b))
    A["used"].append("matching.manglik (popular rule from lagna, Moon and Venus, with traditional cancellations)")
    pre, pre_hi = (f"{who}: ", "आपके साथी की कुंडली: ") if who else ("", "")
    say(pre + m["manglik_status_text"] + " (This is a popular tradition, not a rule of the main texts.)", f"matching.manglik {m['manglik_status']}",
        pre_hi + MANGLIK_HI.get(m["manglik_status"], m["manglik_status_text"]) + " (यह लोकप्रिय परंपरा है, मुख्य ग्रंथों का नियम नहीं।)")
    if m["manglik_status"] != "no_dosha":
        for c in m.get("manglik_cancellations", [])[:3]:
            rule = re.sub(r"from (venus|moon|lagna)\b", lambda z: {"venus": "from Venus", "moon": "from the Moon", "lagna": "from the lagna"}[z.group(1)], c["rule"])
            say(f"Exception that applies: {rule}" + (" (partial)." if c.get("strength") == "partial" else "."), "matching._manglik_cancellations",
                f"लागू अपवाद: {_rule_hi(rule)}" + (" (आंशिक)।" if c.get("strength") == "partial" else "।"))
        if m["manglik_status"] in ("present", "partly_cancelled"):
            say("For marriage, matching with the other chart decides how much this matters.", "matching.manglik_match (pair status)",
                "विवाह के लिए, दूसरी कुंडली से मिलान तय करता है कि इसका कितना महत्व है।")
    return m


FEAR_Q = re.compile(r"\b(darr?|dar lag\w*|darta|darti|scared|afraid|fear\w*|barbaa?d\w*|tabaa?h\w*|ruin\w*|destroy\w*)\b|डर|बर्बाद|तबाह", I)
OTHER_CHART_Q = re.compile(r"\b(uski|unki|uska|unka|uske|unke|his|her|their)\s+(kundli|kundali|chart|horoscope|nature|swabhav|bhavishya|future)\b|"
                           r"\b(boss|friend|dost|neighbou?r|padosi|colleague|manager|saheli)('s)?\s+(ka |ki |ke )?(nature|swabhav|kundli|kundali|chart|future|bhavishya)\b|"
                           r"(उसकी|उनकी|उसका|उनका) (कुंडली|स्वभाव|भविष्य)|(बॉस|दोस्त|पड़ोसी) (का|की) (स्वभाव|कुंडली|भविष्य)", I)
OTHER_PERSON = re.compile(r"\b(partner|wife|husband|fianc[eé]e?|spouse|boyfriend|girlfriend|ladka|ladki|pati|patni|biwi|"
                          r"(is|does) (he|she)|uska|uski|unka|unki|hone wale|hone wali|would-?be)\b|पति|पत्नी|साथी|होने वाले|होने वाली|लड़का|लड़की", I)


def _factor(A, q, b, today, say):
    from analysis import analyse
    import yoga_registry as R
    tiso = today.date().isoformat()
    want_remedy = bool(REMEDY_Q.search(q) or MANTRA_Q.search(q)) or A.get("intent") == "remedy"
    if FEAR_Q.search(q):                       # a frightened question gets calm words and the free steps, never a bare verdict
        want_remedy = True
        say("There is no need to fear any planet. A hard placement asks for patience and steady effort, and the free steps below "
            "help; a chart shows what to work on, it does not seal your future.", "ask (fear in the question: owner rule, no fear wording)",
            "किसी भी ग्रह से डरने की ज़रूरत नहीं। कठिन स्थिति धैर्य और लगातार प्रयास माँगती है, और नीचे दिए मुफ़्त उपाय मदद करते हैं; "
            "कुंडली बताती है कि किस पर काम करना है, वह आपका भविष्य बंद नहीं करती।")
    if re.search(r"dhaiy|ढैया|sade ?sati|साढ़े", q, I):
        return _transit(A, q, b, today, say)
    r = analyse(b, tiso)
    hit = False
    d9 = re.search(r"\b(d-?9|navamsa|navamsh|navansh)\b|नवांश", q, I)
    if d9:
        import classical_match as CM
        c = CM.Chart.from_analysis(r)
        for p, rx in PLANET_WORDS.items():
            if re.search(rx, q, I) and p in c.nav:
                dg = CM.dignity_of(p, c.nav[p]) if p in CM.EXALT else "node"
                say(f"{p} in your navamsa (D9) is in {CM.SIGNS[c.nav[p]]} ({dg})" + (", the same sign as in the birth chart (vargottama), which steadies it" if p in c.vargottama else "") + ".",
                    "classical_match.Chart nav (D9)")
                hit = True
        if hit:
            say("The navamsa is sensitive to the birth time; a few minutes' error can change it.", "birth-time stability rule")
            return A
    dos = [(rx, names, key) for rx, names, key in DOSHA_Q if re.search(rx, q, I)]
    manglik_q = bool(MANGLIK_Q.search(q))
    if manglik_q and OTHER_PERSON.search(q):            # "is my partner manglik": the partner's own chart, never the client's
        if A.get("_partner") is None:
            say("To check your partner for Mangal dosha I need their birth date, time and place.", "matching.manglik needs the partner's chart",
                "साथी का मंगल दोष देखने के लिए उनकी जन्म तिथि, समय और स्थान चाहिए।")
            return A
        _manglik(A, A["_partner"], say, who="Your partner's chart")
        say("For marriage, matching both charts decides how much this matters.", "matching.manglik_match (pair status)",
            "विवाह के लिए, दोनों कुंडलियों का मिलान तय करता है कि इसका कितना महत्व है।")
        return A
    if manglik_q:
        m = _manglik(A, b, say)
        hit = True
        if want_remedy and m["manglik_status"] in ("present", "partly_cancelled"):
            _dosha_free_lines(A, b, today, "Manglik", say)
        elif want_remedy:
            say("Since it is " + ("not present" if m["manglik_status"] == "no_dosha" else "cancelled") + ", no remedy is needed for it.", "matching.manglik status",
                "चूँकि यह " + ("नहीं है" if m["manglik_status"] == "no_dosha" else "निरस्त है") + ", इसके लिए किसी उपाय की ज़रूरत नहीं।")
    reg = None
    for rx, names, key in dos:
        if names:
            reg = reg or R.register(b, tiso)
            allp = [y for y in reg["present"] if y["name"] in names]
            pres = [y for y in allp if not y.get("sensitive")]
            for y in pres[:1]:
                why = y.get("why", "")
                if re.search(r"cancel", why, I):
                    say(f"{y['name']} is formed in your chart but cancelled, so it gives little ({why}).", f"yoga_registry present, bhanga ({y.get('source')})")
                else:
                    say(f"Yes: {y['name']} is formed in your chart ({why}).", f"yoga_registry present ({y.get('source')}, {y.get('conf')})")
            if not allp:
                say(f"No: {names[0]} is checked and not formed in your chart" + (", so no remedy is needed for it." if want_remedy else "."), "yoga_registry absent")
            hit = True
            if not allp:
                continue
        if want_remedy:
            _dosha_free_lines(A, b, today, key, say)
            hit = True
    if reg is not None:
        A["used"].append(f"yoga_registry.register ({reg.get('checked')} names checked)")
    if not (dos or manglik_q):
        for p, rx in PLANET_WORDS.items():
            if re.search(rx, q, I) and p in r["planets"]:
                x = r["planets"][p]
                role = {"yogakaraka": "the best planet for your lagna", "auspicious": "a helpful planet for your lagna",
                        "malefic": "a difficult planet for your lagna", "mixed": "a mixed planet for your lagna", "neutral": "neutral for your lagna"}.get(x.get("role"), x.get("role"))
                say(f"{p} in your chart: {x.get('verdict')}. It is {role}, sits in your {_ordinal(x.get('house'))} house in {x.get('sign')}{' (' + x['dignity'] + ')' if x.get('dignity') else ''}, "
                    f"and its strength is {'good' if (x.get('S') or 0) >= 1 else 'below what it needs'}.",
                    f"analysis.planets[{p}]: role {x.get('role')} (BPHS 34), F {x.get('F')}, S {x.get('S')}, E {x.get('E')}")
                A["used"].append(f"analysis planet {p}")
                hit = True
                if want_remedy:
                    _planet_remedy(A, b, today, p, say)
        m = FACTOR_WORDS.search(q)
        if m:
            term = re.sub(r"\s+|yoga?|dosha?|\b(raj)\b", lambda z: "raja" if z.group(0).lower() == "raj" else "", m.group(0).lower())
            term = {"kalsarp": "kaalsarp", "pitra": "pitru"}.get(term, term)
            reg = R.register(b, tiso)
            pres = [y for y in reg["present"] if term[:5] and term[:5] in re.sub(r"[\s-]", "", y["name"].lower())]
            absent = [y for y in reg["absent"] if term[:5] and term[:5] in re.sub(r"[\s-]", "", (y["name"] if isinstance(y, dict) else y).lower())]
            for y in pres[:3]:
                if y.get("sensitive"):
                    continue
                why = y.get("why", "")
                if re.search(r"cancel", why, I):
                    say(f"{y['name']} is formed in your chart but cancelled, so it gives little ({why}).", f"yoga_registry present, bhanga ({y.get('source')})")
                else:
                    say(f"Yes: {y['name']} is formed in your chart ({why}).", f"yoga_registry present ({y.get('source')}, {y.get('conf')})")
                hit = True
            if not pres and absent:
                say(f"No: {(absent[0]['name'] if isinstance(absent[0], dict) else absent[0])} is checked and not formed in your chart.", "yoga_registry absent")
                hit = True
            A["used"].append(f"yoga_registry.register ({reg.get('checked')} names checked)")
    if not hit:
        return _overall(A, _summary((_bkey(b), tiso)), b, today, say)
    rp = _summary((_bkey(b), tiso))["running_period"]
    say(f"Running period: {rp['md']} main period, {rp['ad']} sub-period.", "chart.vimshottari")
    return A


# ------------------------------------------------------------------ single-tool routes (birth shanti, pointers, nakshatra, dasha, transit, year)
BS_LAB_HI = {"a birth on Amavasya": "अमावस्या का जन्म", "a birth during an eclipse": "ग्रहण के समय जन्म", "a gandmool star birth": "गंडमूल नक्षत्र में जन्म",
             "a birth on Sankranti": "संक्रांति का जन्म"}
COLOUR_HI = {"white": "सफ़ेद", "pink": "गुलाबी", "red": "लाल", "yellow": "पीला", "green": "हरा", "blue": "नीला", "black": "काला", "orange": "नारंगी",
             "saffron": "केसरिया", "silver": "चाँदी जैसा", "cream": "क्रीम", "grey": "स्लेटी", "gray": "स्लेटी", "brown": "भूरा", "golden": "सुनहरा",
             "smoky": "धुएँ जैसा", "multi-coloured": "रंग-बिरंगा", "dark": "गहरा", "light": "हल्का", "and": "और", "or": "या", "copper": "ताँबे जैसा", "maroon": "मैरून"}


def _colour_hi(t):
    return re.sub(r"[A-Za-z-]+", lambda m: COLOUR_HI.get(m.group(0).lower(), m.group(0)), t)


def _birth_shanti(A, q, b, today, say):
    import birth_shanti as BS
    rows = BS.birth_shanti(b)
    A["used"].append("birth_shanti.birth_shanti (gandmool, gandanta, amavasya, eclipse, sankranti, harsh yogas; free remedies first)")
    costly_ok = bool(COSTLY_ASKED.search(q))
    asked = [(lab, key) for rx, lab, key in (
        (r"amavas|new moon|अमावस्या", "a birth on Amavasya", r"Amavasya|Chaturdashi"),
        (r"grahan|eclipse|ग्रहण", "a birth during an eclipse", r"eclipse"),
        (r"gand ?(mool|mul)|\b(mool|mula|moola)\b|abhukta|गंडमूल|गण्डमूल|मूल", "a gandmool star birth", r"Gandmool|Mula|ganda|gandanta"),
        (r"sankranti|संक्रांति", "a birth on Sankranti", r"Sankranti")) if re.search(rx, q, I)]
    for lab, key in asked:
        if not any(re.search(key, c["condition"], I) for c in rows):
            say(f"Checked: {lab} is not in your chart.", "birth_shanti (asked condition not found)",
                f"जाँचा गया: {BS_LAB_HI.get(lab, lab)} आपकी कुंडली में नहीं है।")
    if not rows:
        say("No birth condition that calls for a birth shanti is found in your chart (gandmool, gandanta, amavasya, eclipse, sankranti and the "
            "others are checked). Nothing needs to be done for this.", "birth_shanti: no condition",
            "आपकी कुंडली में जन्म शांति वाली कोई स्थिति नहीं मिली (गंडमूल, गंडांत, अमावस्या, ग्रहण, संक्रांति आदि जाँचे गए)। इसके लिए कुछ करने की ज़रूरत नहीं।")
        return A
    for c in rows[:3]:
        say(f"{c['condition']}: tradition advises a simple prayer for this; it is not a fault in you.", f"birth_shanti {c['condition']} (tier {c.get('tier')})",
            f"{c.get('condition_hi') or c['condition']}: परंपरा इसके लिए एक सरल प्रार्थना बताती है; यह आपका कोई दोष नहीं।")
        rem = sorted(c.get("remedies", []), key=lambda r: {"free": 0, "cheap": 1, "costly": 2}.get(r.get("cost"), 3))
        for r in rem:
            if r.get("cost") == "costly" and not costly_ok:
                continue
            say(("Remedy: " if r.get("cost") != "costly" else "Optional (") + r["text"] + ("" if r.get("cost") != "costly" else ")"),
                f"birth_shanti remedy ({r.get('cost')})")
        if c.get("timing") and not c.get("sensitive"):
            say("When: " + c["timing"], "birth_shanti timing of the rite")
        if c.get("relief") and not c.get("sensitive"):
            say(str(c["relief"]), "birth_shanti relief")
    if not costly_ok and any(r.get("cost") == "costly" for c in rows for r in c.get("remedies", [])):
        say("A costly ritual is not needed; the free steps above are the part the tradition itself allows first.", "birth_shanti (costly items only when asked)")
    return A


def _need_planet(bal, want=("prayer_ok",)):
    rows = [(p, x) for p, x in bal.items() if all(x.get(k) for k in want)]
    return max(rows, key=lambda t: t[1].get("need", 0))[0] if rows else None


def _pointers(A, q, b, today, say):
    import remedy_universe as RU, links as LK
    from chart import vedic_chart, SIGN_LORD, SIGNS
    v = vedic_chart(b)
    did = False
    if re.search(r"atma ?karak|soul planet|आत्मकारक|isht|personal deity|इष्ट", q, I):
        j = RU.jaimini_deities(v, b.utc(), today.date().isoformat())
        A["used"].append("remedy_universe.jaimini_deities (atmakaraka = highest-degree planet; ishta from the 12th from karakamsha)")
        if re.search(r"atma ?karak|soul planet|आत्मकारक", q, I):
            say(f"Your atmakaraka (soul planet, the one with the highest degree in its sign) is {j['atmakaraka']}; the deity linked to it is {j['ak_deity'].replace('; ', ' or ')}.",
                "jaimini.atmakaraka", f"आपका आत्मकारक ग्रह {PL_HI.get(j['atmakaraka'], j['atmakaraka'])} है; इससे जुड़े देवता: {j['ak_deity'].replace('; ', ' या ')}।")
        if re.search(r"isht|personal deity|इष्ट", q, I):
            say(f"Your ishta devta pointer is {j['ishta_deity']} (through {j['ishta_planet']}). Take it as a pointer: the deity you already feel drawn to is equally right.",
                "remedy_universe.jaimini_deities ishta (12th from karakamsha in the navamsa)",
                f"आपके इष्ट देवता का संकेत: {j['ishta_deity'].replace(' or ', ' या ')} ({PL_HI.get(j['ishta_planet'], j['ishta_planet'])} से)। जिनसे आपका मन पहले से जुड़ा है, वे भी उतने ही सही हैं।")
        did = True
    bal = pick = ll = None
    if re.search(r"colou?r|rang|रंग", q, I) or LUCKY_DAY_Q.search(q):
        bal = _balance(A, b, today)
        ll = SIGN_LORD[SIGNS.index(v["lagna"]["sign"])]
        good = [p for p, x in bal.items() if str(x.get("action", "")).startswith(("strengthen", "protect")) and p not in ("Rahu", "Ketu")]
        pick = ll if not str((bal.get(ll) or {}).get("action", "")).startswith("calm") else (max(good, key=lambda p: (bal[p].get("S") or 0)) if good else ll)
    if LUCKY_DAY_Q.search(q):
        day = LK.DAY[pick]
        say(f"Your supportive day: {day}, the day of {pick} (" + ("your lagna lord" if pick == ll else "a planet your chart asks to keep strong")
            + "). Start important work on it when you can; it is a support, not a rule.",
            f"links.DAY from the balance ({pick}: {(bal.get(pick) or {}).get('action')}); same pick as the lucky colour",
            f"आपका सहायक दिन: {DAY_HI.get(day, day)}, {PL_HI[pick]} का दिन (" + ("आपके लग्नेश" if pick == ll else "जिस ग्रह को आपकी कुंडली मज़बूत रखने को कहती है")
            + ")। ज़रूरी काम हो सके तो इसी दिन शुरू करें; यह सहारा है, नियम नहीं।")
        did = True
    if re.search(r"colou?r|rang|रंग", q, I):
        say(f"Your supportive colour: {LK.COLOUR[pick]} (the colour of {pick}, " + ("your lagna lord" if pick == ll else "a planet your chart asks to keep strong")
            + f"); its day is {LK.DAY[pick]}.", f"links.COLOUR from the balance ({pick}: {(bal.get(pick) or {}).get('action')})",
            f"आपका सहायक रंग: {_colour_hi(LK.COLOUR[pick])} ({PL_HI[pick]} का रंग); इसका दिन {LK.DAY[pick]}।")
        calm = [p for p, x in bal.items() if str(x.get("action", "")).startswith("calm") and p != pick]
        if calm:
            p2 = max(calm, key=lambda p: bal[p].get("need", 0))
            say(f"Go lighter on {LK.COLOUR[p2]} ({p2} is calmed, not fed, in your chart).", f"balance {p2}: calm",
                f"{_colour_hi(LK.COLOUR[p2])} रंग कम रखें (आपकी कुंडली में {PL_HI[p2]} को शांत रखना है, बढ़ाना नहीं)।")
        did = True
    if re.search(r"vrat|fast|upvas|upwas|व्रत|उपवास", q, I):
        bal = _balance(A, b, today)
        p = _need_planet(bal)
        if p:
            vr = RU.PLANET[p]["vrat"]
            say(f"A vrat that suits your chart: {vr}{'' if 'vrat' in vr.lower() else ' vrat'}, for {p}.", f"remedy_universe.PLANET[{p}].vrat (balance: prayer_ok, highest need)",
                f"आपकी कुंडली के लिए व्रत: {LK.DAY[p]} ({PL_HI[p]} के लिए)।")
        else:
            say("No vrat is needed for your chart now; simple daily prayer is enough.", "balance: no planet needs prayer now")
        say(RU.SAFETY[0], "remedy_universe.SAFETY fasting")
        did = True
    if not did:
        say("Please ask about your lucky colour, lucky day, ishta devta, atmakaraka or vrat.", "ask.pointers",
            "कृपया अपने शुभ रंग, शुभ दिन, इष्ट देवता, आत्मकारक या व्रत के बारे में पूछें।")
    return A


TARA_HI = {"Sampat": "संपत", "Kshema": "क्षेम", "Sadhana": "साधक", "Mitra": "मित्र", "Ati-Mitra": "अति मित्र", "Parama Mitra": "परम मित्र"}
MUKHA_HI = {"Urdhva": ("ऊर्ध्वमुख", "ऊपर के काम (छत या ऊपरी मंज़िल, ध्वज या कलश, पौधे लगाना)"),
            "Adho": ("अधोमुख", "नीचे के काम (नींव, कुआँ, बोरवेल, खुदाई, तिजोरी)"),
            "Tiryak": ("तिर्यक्मुख", "बराबर के काम (यात्रा, वाहन, सड़क, जुताई, व्यापार की यात्रा)")}


def _nakshatra(A, q, b, today, say):
    from chart import vedic_chart
    import nakshatra_lore as NL, remedy_universe as RU, trees as TRE
    v = vedic_chart(b)
    mo = next(p for p in v["planets"] if p["name"] == "Moon")
    i = mo["nakshatra_no"] - 1
    n, deity, _ = RU.NAKSHATRA[i]
    A["used"].append("chart Moon nakshatra; nakshatra_lore (navatara, mukha); remedy_universe.nakshatra_mantra; trees.tree_remedy")
    say(f"Your birth star (nakshatra) is {n}, pada {mo.get('pada')}, ruled by {mo.get('nak_lord')}; its deity is {deity}.", "chart.vedic_chart Moon nakshatra; remedy_universe.NAKSHATRA deity",
        f"आपका जन्म नक्षत्र {mo.get('nakshatra_hi') or n} (चरण {mo.get('pada')}) है, स्वामी {PL_HI.get(mo.get('nak_lord'), mo.get('nak_lord'))}; देवता {deity}।")
    nv = NL.navatara(mo["nakshatra_no"])["rows"]
    good = [r for r in nv if r["good"] and r["tara_no"] != 1][:3]
    if good:
        say("Stars that are kind to you for new starts: " + "; ".join(f"{r['tara']} ({', '.join(r['nakshatras'])})" for r in good) + ".", "nakshatra_lore.navatara (tarabala)",
            "नए काम के लिए आपके अनुकूल नक्षत्र: " + "; ".join(f"{TARA_HI.get(r['tara'], r['tara'])} ({', '.join(r['nakshatras'])})" for r in good) + "।")
    mk = NL.nakshatra_mukha(n)
    say(f"Your star faces {mk['mukha'].lower()} ({mk['mukha']} mukha): good for {mk['use']}.", "nakshatra_lore.nakshatra_mukha",
        f"आपका नक्षत्र {MUKHA_HI.get(mk['mukha'], (mk['mukha'], ''))[0]} है: {MUKHA_HI.get(mk['mukha'], ('', mk['use']))[1]} के लिए अच्छा।")
    say(f"Remedy: chant '{RU.nakshatra_mantra(i)}' 108 times on the day the Moon is in {n} each month.", "remedy_universe.nakshatra_mantra (star deity mantra)",
        f"उपाय: हर महीने जिस दिन चंद्रमा {mo.get('nakshatra_hi') or n} में हो, '{RU.nakshatra_mantra(i)}' 108 बार जपें।")
    t = TRE.tree_remedy(i, [])
    say(f"Remedy: your birth-star tree is {t['birth_star_tree']}; {t['how']}.", "trees.tree_remedy (birth-star tree)",
        f"उपाय: आपके जन्म नक्षत्र का पेड़ {t['birth_star_tree'].replace(' or ', ' या ')} है; इसे लगाएँ या अपनाएँ और नियम से पानी दें; देखभाल का छोटा, नियमित काम।")
    return A


SAFE_TIMING = re.compile(r"career|job|business|money|income|wealth|debt|loan|property|home|vehicle|educat|study|exam|travel|foreign|legal|court|"
                         r"sales|status|reputation|entrepreneur|speech|communication|luck|fortune|gain|profit|skill|work", I)


def _timing_areas(S):
    """scored areas that may carry timing in a client answer (gates rule, and not mind, family, love or health)"""
    import summary_engine as SE
    return [a for a in S["areas"] if a.get("mode") == "scored" and SE.client_rule(a["domain"]) == "gates"
            and SAFE_TIMING.search(a["domain"] + " " + a["en"]) and not re.search(r"lonel|mind|peace|love|marri|child|health|family|mother|father|sibling", a["domain"] + " " + a["en"], I)]


DASHA_AREAS = ("career_job", "business_loss", "money_debt", "property_home", "foreign_travel", "education", "legal_dispute")   # no timing for marriage, children, health, mind
READ_WORD = {"strong good period": "supportive", "strong hard period": "testing", "active, mixed": "active but mixed"}


READ_HI = {"supportive": "सहायक", "testing": "परीक्षा का", "active but mixed": "सक्रिय पर मिश्रित"}
DASHA_AREA_HI = {"career/job": "नौकरी", "business": "व्यापार", "money/debt": "धन/कर्ज", "property/home": "घर/संपत्ति", "foreign": "विदेश",
                 "education": "पढ़ाई", "disputes/court": "विवाद/कोर्ट"}


def _named_dasha(A, q, b, today, say, p):
    """'rahu mahadasha me kya hoga': that planet's own main period (dates, tone per safe area, its place in the chart)"""
    import planet_mechanism as PM
    from timeline import Person
    from chart import vimshottari
    from analysis import analyse
    tiso = today.date().isoformat()
    per = Person(b, tiso)
    tree = vimshottari(per.moon_lon, b.utc(), levels=2)["mahadashas"]
    md = next((m for m in tree if m["lord"] == p and m["end"] > tiso), None)
    if md is None:
        say(f"The {p} main period does not come again in this lifetime's dasha cycle.", "chart.vimshottari", f"{PL_HI[p]} की महादशा इस जीवन के दशा-क्रम में फिर नहीं आती।")
        return A
    th = PM._thresholds(per, b, tree, today)
    a, z = datetime.fromisoformat(md["start"]), datetime.fromisoformat(md["end"])
    mid = max(a, today) + (z - max(a, today)) / 2
    g, gh = {}, {}
    for ar in DASHA_AREAS:
        act, dirn = per.score(ar, mid)
        w = READ_WORD.get(PM._reading(act, dirn, th[ar]))
        if w:
            g.setdefault(w, []).append(PM.AREA_NAME.get(ar, ar))
    tone = "; ".join(f"{w} for {', '.join(v)}" for w, v in g.items()) or "a quiet stretch with no strong turn"
    tone_hi = "; ".join(f"{', '.join(DASHA_AREA_HI.get(x, x) for x in v)} के लिए {READ_HI[w]}" for w, v in g.items()) or "शांत समय, कोई बड़ा मोड़ नहीं"
    run = md["start"] <= tiso
    A["used"].append(f"chart.vimshottari {p} mahadasha; timeline.Person.score at its middle (same thresholds as period_plan); analysis.planets[{p}]")
    say(f"{p} main period (mahadasha): {md['start'][:7]} to {md['end'][:7]}" + (" (running now)" if run else "") + f": {tone}.",
        f"chart.vimshottari {p} mahadasha; planet_mechanism readings at its middle",
        f"{PL_HI[p]} की महादशा: {md['start'][:7]} से {md['end'][:7]}" + (" (अभी चल रही)" if run else "") + f": {tone_hi}।")
    x = analyse(b, tiso)["planets"].get(p) or {}
    if x:
        say(f"{p} in your chart: {x.get('verdict')}; it sits in your {_ordinal(x.get('house'))} house in {x.get('sign')}, so its period brings that house's matters forward.",
            f"analysis.planets[{p}] (role {x.get('role')})",
            f"आपकी कुंडली में {PL_HI[p]}: {x.get('verdict_hi') or VERD_HI.get(x.get('verdict'), x.get('verdict'))}; यह {x.get('house')}वें भाव में {x.get('sign')} में है, इसलिए इसकी दशा में उस भाव के विषय आगे आते हैं।")
    if REMEDY_Q.search(q) or MANTRA_Q.search(q):      # "rahu mahadasha ke upay"
        _book_lines(A, b, today, say, period=p, cap=5)
        _planet_remedy(A, b, today, p, say)
        return A
    subs = [s_ for s_ in md.get("sub", []) if s_["end"] > tiso][:4]
    if subs:
        say("Its sub-periods: " + "; ".join(f"{s_['lord']} {s_['start'][:7]} to {s_['end'][:7]}" for s_ in subs) + ".", "chart.vimshottari antardashas",
            "इसकी अंतर्दशाएँ: " + "; ".join(f"{PL_HI[s_['lord']]} {s_['start'][:7]} से {s_['end'][:7]}" for s_ in subs) + "।")
    say("Period readings are tentative: they show the tone of a stretch, not dated events.", "planet_mechanism.period_plan note (timing tested no better than chance)",
        "दशा का पाठ अनुमानित है: यह समय का स्वर बताता है, तय घटनाएँ नहीं।")
    return A


def _dasha(A, q, b, today, say):
    import planet_mechanism as PM, summary_engine as SE
    named = [p for p, rx in PLANET_WORDS.items() if re.search(rx, q, I)]
    P = PM.period_plan(b, today)
    A["used"].append("planet_mechanism.period_plan (mahadasha, antardasha, pratyantar readings per area); summary_engine strongest_stretch")
    names = P["area_names"]
    rows = P["rows"]
    md = next(r for r in rows if r["level"] == "mahadasha")
    if named and re.search(r"maha ?dasha|महादशा|\bdasha\b|दशा", q, I) and named[0] != md["lord"]:
        return _named_dasha(A, q, b, today, say, named[0])

    def tone(row, hi=False):
        g = {}
        for a in DASHA_AREAS:
            w = READ_WORD.get(row["areas"].get(a, {}).get("reading"))
            if w:
                g.setdefault(w, []).append(names.get(a, a))
        if hi:
            return "; ".join(f"{', '.join(DASHA_AREA_HI.get(x, x) for x in v)} के लिए {READ_HI[w]}" for w, v in g.items()) or "शांत समय, कोई बड़ा मोड़ नहीं"
        return "; ".join(f"{w} for {', '.join(v)}" for w, v in g.items()) or "a quiet stretch with no strong turn"
    ad = next((r for r in rows if r["level"] == "antardasha" and r["running"]), None)
    pd = next((r for r in rows if r["level"] == "pratyantar" and r["running"]), None)
    say(f"Main period (mahadasha): {md['lord']}, {md['start'][:7]} to {md['end'][:7]}: {tone(md)}.", "planet_mechanism.period_plan mahadasha",
        f"महादशा: {PL_HI[md['lord']]}, {md['start'][:7]} से {md['end'][:7]}: {tone(md, True)}।")
    if ad:
        say(f"Sub-period (antardasha): {ad['lord']}, {ad['start'][:7]} to {ad['end'][:7]}: {tone(ad)}.", "planet_mechanism.period_plan antardasha",
            f"अंतर्दशा: {PL_HI[ad['lord']]}, {ad['start'][:7]} से {ad['end'][:7]}: {tone(ad, True)}।")
    if pd:
        say(f"Current short stretch (pratyantar): {pd['lord']}, to {pd['end'][:7]}: {tone(pd)}.", "planet_mechanism.period_plan pratyantar",
            f"प्रत्यंतर दशा: {PL_HI[pd['lord']]}, {pd['end'][:7]} तक: {tone(pd, True)}।")
    if REMEDY_Q.search(q) or MANTRA_Q.search(q):      # "mahadasha ke upay": the period's remedies, not more dates
        _book_lines(A, b, today, say, period=None, cap=5)
        _planet_remedy(A, b, today, md["lord"], say)
        return A
    for r in [r for r in rows if r["level"] == "antardasha" and not r["running"]][:2]:
        say(f"Next: {r['lord']} sub-period, {r['start'][:7]} to {r['end'][:7]}: {tone(r)}.", "planet_mechanism.period_plan antardasha (next)",
            f"अगली: {PL_HI[r['lord']]} की अंतर्दशा, {r['start'][:7]} से {r['end'][:7]}: {tone(r, True)}।")
    nx = P.get("next_mahadasha")
    if nx:
        say(f"The next main period, {nx['lord']}, begins in {nx['start'][:7]}.", "planet_mechanism.period_plan next_mahadasha",
            f"अगली महादशा, {PL_HI[nx['lord']]} की, {nx['start'][:7]} में शुरू होती है।")
    S = _summary((_bkey(b), today.date().isoformat()))
    tiso = today.date().isoformat()
    n = 0
    for a in _timing_areas(S):
        t = next((t for t in a.get("timing", []) if t["end"] >= tiso and t.get("strongest_stretch")), None)
        if not t:
            continue
        st = t["strongest_stretch"]
        ag = (t.get("agreement") or {}).get("label")
        say(f"{a['en']}: in the {t['md']}-{t['ad']} window ({t['start'][:7]} to {t['end'][:7]}) the strongest stretch is the {st['lord']} short period, "
            f"{st['start'][:7]} to {st['end'][:7]} ({st['role']} this area)" + (f"; {ag} agree" if ag else "") + ".",
            f"summary_engine.timing_for {a['domain']} strongest_stretch, agreement",
            f"{a.get('hi') or a['en']}: {PL_HI.get(t['md'], t['md'])}-{PL_HI.get(t['ad'], t['ad'])} समय ({t['start'][:7]} से {t['end'][:7]}) में सबसे मज़बूत हिस्सा "
            f"{PL_HI.get(st['lord'], st['lord'])} की प्रत्यंतर दशा, {st['start'][:7]} से {st['end'][:7]} (अनुमानित)।")
        n += 1
        if n >= 2:
            break
    say("Period readings are tentative: they show the tone of a stretch, not dated events.", "planet_mechanism.period_plan note (timing tested no better than chance)",
        "दशा का पाठ अनुमानित है: यह समय का स्वर बताता है, तय घटनाएँ नहीं।")
    return A


LOAD_EN = {"heavier": "asks for more patience and care", "usual": "a usual load", "lighter": "lighter than usual"}
LOAD_HI = {"heavier": "ज़्यादा धैर्य और देखभाल माँगता है", "usual": "सामान्य असर", "lighter": "सामान्य से हल्का"}
PHASE_HI = {"phase 1": "पहला चरण (चंद्र से बारहवाँ)", "phase 2": "दूसरा चरण (चंद्र पर)", "phase 3": "तीसरा चरण (चंद्र से दूसरा)",
            "kantaka": "कंटक (चंद्र से चौथा)", "ashtama": "अष्टम (चंद्र से आठवाँ)"}
RATING_HI = {"strong": "मज़बूत", "usual": "सामान्य", "weak": "कमज़ोर"}
GOCHARA_HI = {"good": "चंद्र राशि से इसका शुभ भाव", "good, obstructed by vedha": "शुभ भाव, पर वेध से रुका हुआ, इसलिए फल धीरे आता है",
              "not a good house from the Moon": "चंद्र राशि से शुभ भाव नहीं; लगातार प्रयास और धैर्य मदद करते हैं"}
GOCHARA_WORD = {"good": "one of its good houses from your Moon sign", "good, obstructed by vedha": "a good house from your Moon sign, but blocked by another planet (vedha), so results come slower",
                "not a good house from the Moon": "not one of its good houses from your Moon sign; steady effort and patience help"}


def _transit(A, q, b, today, say):
    import summary_engine as SE
    from analysis import analyse
    from chart import SIGNS
    tiso = today.date().isoformat()
    S = _summary((_bkey(b), tiso))
    ss = S["sade_sati"]
    A["used"].append("summary_engine.sade_sati (sade_sati_detail, dhaiya_detail), gochara from the Moon, transit_rating")
    ask_ss = bool(re.search(r"sade ?sati|saadhe|sadhe|साढ़े", q, I))
    ask_dh = bool(re.search(r"dhaiy|ढैया", q, I))
    planets = [p for p, rx in (("Saturn", r"shani|saturn|शनि|sade|saadhe|sadhe|dhaiy|ढैया|साढ़े"), ("Jupiter", r"guru|jupiter|brihaspati|गुरु"),
                               ("Rahu", r"\brahu\b|राहु"), ("Ketu", r"\bketu\b|केतु")) if re.search(rx, q, I)] or ["Saturn", "Jupiter"]
    for key, label, on in (("sade_sati_detail", "Sade Sati", ask_ss or (not ask_dh and "Saturn" in planets)),
                           ("dhaiya_detail", "Shani's dhaiya", ask_dh or (not ask_ss and "Saturn" in planets))):
        if not on:
            continue
        det = ss.get(key) or []
        lab_hi = "साढ़े साती" if key.startswith("sade") else "शनि की ढैया"
        if not det:
            say(f"{label}: none in the coming years.", f"summary_engine.sade_sati {key}", f"{lab_hi}: आने वाले वर्षों में नहीं।")
        for x in det[:2]:
            say(f"{label} {x['from']} to {x['to']}" + (" (running now)" if x["running_now"] else "") + f": {LOAD_EN.get(x['load'], x['load'])}, by Saturn's points (bindus) in your chart.",
                f"summary_engine.sade_sati {key} (load from BAV/SAV)",
                f"{lab_hi} {x['from']} से {x['to']}" + (" (अभी चल रही)" if x["running_now"] else "") + f": {LOAD_HI.get(x['load'], x['load'])}।")
            for e in x["phases"][:3]:
                say(f"{e['phase'][0].upper() + e['phase'][1:]}, Saturn in {e['sign']}, {e['from']} to {e['to']}: {LOAD_EN.get(e['load'], e['load'])}.", f"summary_engine {key} phase",
                    f"{PHASE_HI.get(e['phase'].split(' (')[0].lower(), e['phase'])}, शनि {e['sign']} में, {e['from']} से {e['to']}: {LOAD_HI.get(e['load'], e['load'])}।")
    if ask_ss and not ask_dh:          # "sade sati kab hai": a dhaiya running now is named too
        for x in [x for x in ss.get("dhaiya_detail") or [] if x["running_now"]][:1]:
            say(f"Shani's dhaiya is running now, {x['from']} to {x['to']}: {LOAD_EN.get(x['load'], x['load'])}.", "summary_engine.sade_sati dhaiya_detail (running now)",
                f"अभी शनि की ढैया चल रही है, {x['from']} से {x['to']}: {LOAD_HI.get(x['load'], x['load'])}।")
    if ask_ss or ask_dh:
        say("This is a period of effort and maturity, not a punishment; steady work and patience carry it well.", "summary_engine.sade_sati (tradition)",
            "यह मेहनत और परिपक्वता का समय है, सज़ा नहीं; लगातार काम और धैर्य से यह अच्छी तरह निकलता है।")
    r = analyse(b, tiso)
    moon = SIGNS.index(next(p for p in r["chart"]["planets"] if p["name"] == "Moon")["sign"])
    ym = tiso[:7]
    ym_end = f"{today.year + 1}-{today.month:02d}"
    for p in planets:
        sign = SE._sky_month(ym)[0][p]
        h = (sign - moon) % 12 + 1
        g = SE._gochara(p, ym, ym_end, moon)
        bav = ((r.get("ashtakavarga") or {}).get("bav") or {}).get(p)
        pts = f"; it has {bav[sign]} of 8 points (bindus) there in your chart" if bav else ""
        say(f"{p} now moves through {SIGNS[sign]}, the {_ordinal(h)} from your Moon sign: {GOCHARA_WORD.get(g['state'], g['state'])}{pts}.",
            f"summary_engine._gochara {p} (gochara from the Moon, vedha) and ashtakavarga BAV",
            f"{PL_HI[p]} अभी {SIGNS[sign]} में है, आपकी चंद्र राशि से {h}वें भाव में: {GOCHARA_HI.get(g['state'], g['state'])}"
            + (f"; आपकी कुंडली में वहाँ इसके 8 में से {bav[sign]} अंक हैं" if bav else "") + "।")
    n = 0
    for a in _timing_areas(S):
        for t in a.get("timing", []):
            if t["end"] < tiso or not t.get("transit_rating"):
                continue
            x = max(t["double_transit_rated"], key=lambda z: z["score"])
            say(f"Saturn and Jupiter together on your {a['en'].lower()} houses, {x['from']} to {x['to']}: rated {t['transit_rating']} by points and vedha (tentative).",
                f"summary_engine.timing_for {a['domain']} transit_rating",
                f"{a.get('hi') or a['en']} के भावों पर शनि और गुरु साथ, {x['from']} से {x['to']}: अंक और वेध से {RATING_HI.get(t['transit_rating'], t['transit_rating'])} (अनुमानित)।")
            n += 1
            break
        if n >= 2:
            break
    if REMEDY_Q.search(q) and "Saturn" in planets:
        _saturn_period_remedy(A, b, today, say)
    return A


SAHAM_OK = {"Punya (fortune)": "fortune", "Vidya (learning)": "learning", "Yasas (fame)": "name and fame", "Karma (work)": "work",
            "Vanik (trade)": "trade", "Artha (money)": "money", "Paradesa (abroad)": "travel abroad", "Asha (hopes)": "hopes", "Samartha (ability)": "ability"}
HOUSE_OK = {2: "money and savings", 9: "luck and higher learning", 10: "work and standing", 11: "gains"}
HOUSE_OK_HI = {2: "धन और बचत", 9: "भाग्य और उच्च शिक्षा", 10: "काम और प्रतिष्ठा", 11: "लाभ"}
SAHAM_HI = {"fortune": "भाग्य", "learning": "विद्या", "name and fame": "नाम और यश", "work": "काम", "trade": "व्यापार", "money": "धन",
            "travel abroad": "विदेश यात्रा", "hopes": "इच्छाएँ", "ability": "सामर्थ्य"}
TAJIKA_HI = {"matter of this house is coming together this year": "इस भाव का विषय इस साल बनता दिखता है",
             "matter of this house has passed its peak this year": "इस भाव का विषय इस साल अपने चरम से आगे निकल चुका है"}


def _annual(A, q, b, today, say):
    import annual as AN
    m = re.search(r"\b(20\d\d)\b", q)
    cur = today.year if (today.month, today.day) >= (b.month, b.day) else today.year - 1
    year = int(m.group(1)) if m else cur + 1 if re.search(r"next year|agla saal|agle saal|अगले साल|अगला साल", q, I) else cur
    v = AN.year_view(b, year)
    A["used"].append(f"annual.year_view {year} (varshaphal: year lord, muntha, sahams, tajika yogas, mudda dasha)")
    yb = _tm(b, year, "year_balas")
    yl = yb["year_lord_by_pancha_vargiya"]
    A["used"].append(f"tajika_more.year_balas {year} (year lord by pancha-vargiya bala), masa_all, patyayini_dasha")
    say(f"Your year from the birthday of {v['return_moment_local'][:10]} (age {v['age']}): muntha in the {_ordinal(v['muntha_house'])} house, {'an' if v['muntha_reading'][0] in 'aeiou' else 'a'} {v['muntha_reading'].replace('/', ' and ')}; year lord {yl}.",
        "annual.varshaphal (muntha); tajika_more.year_balas (year lord by pancha-vargiya bala)",
        f"{v['return_moment_local'][:10]} के जन्मदिन से आपका वर्ष (आयु {v['age']}): मुंथा {v['muntha_house']}वें भाव में; वर्षेश {PL_HI.get(yl, yl)}।")
    if A["audience"] == "astrologer" and not yb["same_lord"]:
        say(f"Year lord: {yl} by pancha-vargiya bala; the fallback by shadbala picks {yb['year_lord_shadbala']}.", "tajika_more.year_balas (astrologer)")
    sh = v.get("sahams") or {}
    sup = [w for k, w in SAHAM_OK.items() if (sh.get(k) or {}).get("reading", "").startswith("supported")]
    weak = [w for k, w in SAHAM_OK.items() if (sh.get(k) or {}).get("reading", "").startswith("weak")]
    if sup:
        say("Supported this year: " + ", ".join(sup) + ".", "annual.sahams", "इस साल साथ मिलता है: " + ", ".join(SAHAM_HI.get(w, w) for w in sup) + "।")
    if weak:
        say("Needs more effort this year: " + ", ".join(weak) + ".", "annual.sahams", "इस साल ज़्यादा मेहनत चाहिए: " + ", ".join(SAHAM_HI.get(w, w) for w in weak) + "।")
    seen = set()
    for y in v.get("tajika_yogas") or []:
        h = y.get("house_matter")
        if h in HOUSE_OK and h not in seen:
            seen.add(h)
            say(f"For {HOUSE_OK[h]}: {y['meaning']}.", f"annual.tajika_yogas {y.get('yoga')}",
                f"{HOUSE_OK_HI[h]} के लिए: {TAJIKA_HI.get(y['meaning'], 'इस भाव का विषय इस साल सक्रिय है')}।")
    md = v.get("mudda_dasha") or []
    if md:
        say("Planet periods inside the year: " + "; ".join(f"{x['lord']} {x["start"]} to {x["end"]}" for x in md[:5]) + ".", "annual.mudda_dasha",
            "साल के भीतर ग्रहों की अवधि: " + "; ".join(f"{PL_HI.get(x['lord'], x['lord'])} {x["start"]} से {x["end"]}" for x in md[:5]) + "।")
    _year_months(A, b, year, say)
    pt = [p for p in _tm(b, year, "patyayini_dasha")["periods"] if p["days"] >= 3][:6]
    if pt:
        say("Patyayini periods inside the year (tentative): " + "; ".join(f"{PATY_EN.get(p['lord'], p['lord'])} {p['start']} to {p['end']}" for p in pt) + ".",
            "tajika_more.patyayini_dasha (tentative)",
            "साल के भीतर पात्यायिनी अवधि (अनुमानित): " + "; ".join(f"{PL_HI.get(p['lord'], 'लग्न' if p['lord'] == 'Lagna' else p['lord'])} {p['start']} से {p['end']}" for p in pt) + "।")
    say("The year chart gives the tone of the year; it is tentative and is read together with your running period.", "annual (tentative)",
        "वर्ष कुंडली साल का स्वर बताती है; यह अनुमानित है और चल रही दशा के साथ पढ़ी जाती है।")
    if A["audience"] == "astrologer":
        _astro_depth(A, b, today, A.get("areas")[:2] or ["career_job"], say, year=year)
    return A


# ------------------------------------------------------------------ Tajika depth, KP timing, Jaimini votes, reduced AV (17 Dec 2026)
PATY_EN = {"Lagna": "the ascendant (lagna)"}
MONTH_HOUSE = {2: "money and savings", 4: "home and property", 6: "loans and pending disputes", 9: "luck and learning", 10: "work and standing",
               11: "gains", 12: "travel and expenses"}            # gates areas only: no health, marriage, children, family or mind
MONTH_HOUSE_HI = {2: "धन और बचत", 4: "घर और संपत्ति", 6: "कर्ज़ और लंबित विवाद", 9: "भाग्य और विद्या", 10: "काम और प्रतिष्ठा", 11: "लाभ",
                  12: "यात्रा और ख़र्च"}


@functools.lru_cache(maxsize=32)
def _tm_cached(bk, year, fn):
    import tajika_more as TM
    return getattr(TM, fn)(BirthData(*bk), year)


def _tm(b, year, fn):
    return _tm_cached(_bkey(b), year, fn)


def _year_months(A, b, year, say):
    """masa pravesh for each month of the Tajika year: one neutral line a month, gates areas only"""
    for m in _tm(b, year, "masa_all"):
        hs = []
        for y in m["tajika_yogas"]:
            h = y.get("house_matter")
            if h in MONTH_HOUSE and h not in hs and "passed its peak" not in (y.get("meaning") or ""):
                hs.append(h)
        hs = sorted(hs)[:3]
        d = m["entry_local"][:10]
        if hs:
            en = f"Month {m['month_no']} (from {d}): {', '.join(MONTH_HOUSE[h] for h in hs)} are in focus."
            hi = f"महीना {m['month_no']} ({d} से): {', '.join(MONTH_HOUSE_HI[h] for h in hs)} पर ध्यान रहता है।"
        else:
            en = f"Month {m['month_no']} (from {d}): a steady month for work and money matters, with no special push."
            hi = f"महीना {m['month_no']} ({d} से): काम और धन के मामलों में सामान्य महीना, कोई ख़ास ज़ोर नहीं।"
        say(en, f"tajika_more.masa_pravesh {year} month {m['month_no']} (month lagna {m['month_lagna']}; tentative)", hi)


DOM_KP = {"career_job": "job_career", "business": "business_gain", "entrepreneurship": "business_gain", "money_income": "business_gain",
          "property_home": "property_home", "home_construction": "property_home", "travel_foreign": "foreign_travel_settle",
          "immigration_settlement": "foreign_travel_settle", "relocation": "foreign_travel_settle", "education_school": "education",
          "higher_education": "education", "competitive_exams": "education", "legal_disputes": "win_dispute",
          "enemies_competition": "win_dispute", "inheritance_disputes": "win_dispute", "debt_loans": "loan_repay",
          "marriage_timing": "marriage", "marital_harmony": "marriage", "children_conception": "children", "health_physical": "recovery_from_illness"}
LOAN_GET_Q = re.compile(r"(get|take|taking|milega|milna|mil jayega|lena|sanction|approve)\w*\s*(a |the )?(\w+ )?(loan|karz|karza)|"
                        r"(loan|karz|karza)\s+(\w+\s+)?(milega|mil jayega|lena|sanction|approve|pass)|लोन मिलेगा|कर्ज़? मिलेगा", I)
KP_VERDICT = {"supported": ("supported", "साथ मिलता है"), "supported with delays/effort": ("supported, with some delay and effort", "देर और मेहनत के साथ साथ मिलता है"),
              "needs extra effort - consultant to review": ("needs extra effort", "अतिरिक्त प्रयास चाहिए")}
KP_EVENT_EN = {"job_career": "job and career", "business_gain": "business gains", "property_home": "property and home", "foreign_travel_settle": "going abroad",
               "education": "studies", "win_dispute": "settling a dispute in your favour", "loan_get": "getting a loan", "loan_repay": "clearing debts",
               "marriage": "marriage", "children": "children", "recovery_from_illness": "recovery"}


def _kp_event(dmn, q=""):
    ev = DOM_KP.get(dmn)
    if ev == "loan_repay" and LOAN_GET_Q.search(q or ""):
        return "loan_get"
    return ev


@functools.lru_cache(maxsize=64)
def _kpw_cached(bk, event, start, variant):
    import kp_timing as KT
    return KT.kp_windows(BirthData(*bk), event, start, years=12, variant=variant, limit=10)


def _kpw(b, event, today, variant=None):
    return _kpw_cached(_bkey(b), event, today.date().isoformat(), variant)


def _kp_reader_note(A, b, today, ev, say):
    """astrologer only: when the KP Reader fallback groups give other windows, say so (the engine's groups are used)"""
    import kp as KP
    if A["audience"] != "astrologer" or ev not in KP.EVENTS_READER or KP.EVENTS_READER[ev] == KP.EVENTS[ev]:
        return
    e, r = _kpw(b, ev, today), _kpw(b, ev, today, "kp_reader")
    if [(w["start"], w["end"]) for w in e["windows"][:3]] != [(w["start"], w["end"]) for w in r["windows"][:3]]:
        say(f"KP Reader fallback groups for {ev} (good {r['good_houses']}, deny {r['deny_houses']}) give other windows: "
            + "; ".join(f"{w['dasha']}-{w['bhukti']} {w['start']} to {w['end']}" for w in r["windows"][:3])
            + "; the engine's groups are used in the client answer.", "kp_timing.kp_windows variant=kp_reader (astrologer only)")


def _kp_check(A, b, today, dmn, title, ws, say):
    """'kab' for a gates area: does the KP sub-period method agree with the first summary window? (agreement note, tentative)"""
    import kp_timing as KT
    ev = _kp_event(dmn, A["question"])
    if not ev or ev in KT.ASTROLOGER_ONLY:
        return
    K = _kpw(b, ev, today)
    A["used"].append(f"kp_timing.kp_windows {ev} (engine house groups)")
    lead = "KP check" if A["audience"] == "astrologer" else "Second check (star-lord periods)"
    lead_hi = "दूसरी जाँच (नक्षत्र-स्वामी दशा)"
    kw = sorted(K["windows"], key=lambda w: w["start"])
    if not ws:
        if kw:
            w = kw[0]
            say(f"{lead}: the star-lord periods mark {w['start'][:7]} to {w['end'][:7]} for {title.lower()}; read it as tentative.",
                f"kp_timing.kp_windows {ev} (no summary window)",
                f"{lead_hi}: नक्षत्र-स्वामी दशा {w['start'][:7]} से {w['end'][:7]} का समय दिखाती है; इसे अनुमानित मानें।")
        return
    w0 = ws[0]
    inside = [w for w in kw if w["start"] <= w0["to"] and w["end"] >= w0["from"]]
    if inside:
        w = inside[0]
        say(f"{lead}: it agrees; the star-lord periods also mark {w['start'][:7]} to {w['end'][:7]}, inside the first window. "
            f"This agreement is a tentative note, not a dated promise.",
            f"kp_timing.kp_windows {ev}: {w['dasha']}-{w['bhukti']} ({', '.join(w['antara'])}) overlaps {w0['from']}..{w0['to']}",
            f"{lead_hi}: यह मेल खाती है; नक्षत्र-स्वामी दशा भी {w['start'][:7]} से {w['end'][:7]} दिखाती है, जो पहले समय के भीतर है। "
            f"यह मेल अनुमानित संकेत है, तय वादा नहीं।")
    elif kw:
        gap = lambda w: (datetime.fromisoformat(w["start"]) - datetime.fromisoformat(w0["to"])).days if w["start"] > w0["to"] \
            else (datetime.fromisoformat(w0["from"]) - datetime.fromisoformat(w["end"])).days       # noqa: E731
        w = min(kw, key=gap)
        say(f"{lead}: it does not mark the first window; its nearest marked stretch is {w['start'][:7]} to {w['end'][:7]}. "
            f"Read both as tentative.", f"kp_timing.kp_windows {ev}: no overlap with {w0['from']}..{w0['to']}",
            f"{lead_hi}: यह पहले समय को नहीं दिखाती; इसका निकटतम समय {w['start'][:7]} से {w['end'][:7]} है। दोनों को अनुमानित मानें।")
    else:
        say(f"{lead}: the star-lord periods mark no clear stretch for {title.lower()} in the next 12 years; read the window above as tentative.",
            f"kp_timing.kp_windows {ev}: none found",
            f"{lead_hi}: अगले 12 वर्षों में इसके लिए कोई साफ़ समय नहीं दिखता; ऊपर के समय को अनुमानित मानें।")
    _kp_reader_note(A, b, today, ev, say)


def _kp(A, q, b, today, say):
    """'KP se batao naukri kab', 'ruling planets today': KP sub-period windows (gates areas only) and the ruling-planet check"""
    import kp_timing as KT
    lat, lon, tz = A.get("_place") or (b.lat, b.lon, b.tz_hours)
    areas = A.get("areas") or []
    pairs = [(d, _kp_event(d, q)) for d in areas if _kp_event(d, q)]
    rp_ask = bool(re.search(r"ruling planet|\bRP\b|रूलिंग", q, I))
    if A["audience"] == "client" and any(_rule(d) in ("never", "care_only") for d in areas):
        return _area_answer(A, b, today, areas, A.get("intent") or "general", say, None)    # client rules first: no reading or dates
    if not pairs and not rp_ask and areas:
        say("The star-lord method here covers job, business, property, studies, travel abroad, disputes and loans; "
            "for this question the general reading answers it.", "ask kp route (area without a KP event)")
        return _area_answer(A, b, today, areas, A.get("intent") or "general", say, None)
    for dmn, ev in pairs[:1]:
        R = _kpw(b, ev, today)
        A["used"].append(f"kp_timing.kp_windows {ev} (engine house groups); kp.judge promise")
        en_ev, hi_ev = KP_EVENT_EN.get(ev, ev.replace("_", " ")), R["event_hi"]
        if (ev in KT.ASTROLOGER_ONLY or _rule(dmn) != "gates") and A["audience"] == "client":
            say(f"Dates are not given for {en_ev}: the chart is read for this area, but timing is not predicted.",
                f"kp_timing client rule ({R['client']})", f"{hi_ev} के लिए तारीख़ें नहीं दी जातीं: कुंडली से यह क्षेत्र पढ़ा जाता है, पर समय नहीं बताया जाता।")
            break
        v_en, v_hi = KP_VERDICT.get(R["promise"]["verdict"], (R["promise"]["verdict"], R["promise"]["verdict"]))
        say(f"Star-lord reading for {en_ev}: {v_en}.", f"kp.judge {ev} (cusp {R['cusp']} sub-lord {R['promise']['cusp_sub_lord']})",
            f"{hi_ev} के लिए नक्षत्र-स्वामी पाठ: {v_hi}।")
        ws = sorted(sorted(R["windows"], key=lambda w: w["rank"])[:3], key=lambda w: w["start"])
        for w in ws:
            sub = ", ".join(w["antara"])
            say(f"Star-lord period {w['dasha']}-{w['bhukti']} (short periods {sub}), {w['start']} to {w['end']}: its planets point to {en_ev}; "
                f"a tentative window for preparation, not a dated prediction.",
                f"kp_timing.kp_windows {ev} rank {w['rank']} (score {w['score']})" + (" [astrologer only]" if ev in KT.ASTROLOGER_ONLY else ""),
                f"नक्षत्र-स्वामी दशा {PL_HI[w['dasha']]}-{PL_HI[w['bhukti']]} ({', '.join(PL_HI[p] for p in w['antara'])}), {w['start']} से {w['end']}: "
                f"इसके ग्रह {hi_ev} की ओर संकेत करते हैं; तैयारी का अनुमानित समय, तय भविष्यवाणी नहीं।")
        if not ws:
            say(f"No marked star-lord window for {en_ev} in the next 12 years; the result builds through steady effort.",
                f"kp_timing.kp_windows {ev}: none found", f"अगले 12 वर्षों में {hi_ev} के लिए कोई ख़ास नक्षत्र-स्वामी समय नहीं दिखता; परिणाम लगातार प्रयास से बनेगा।")
        _kp_reader_note(A, b, today, ev, say)
        rc = KT.rp_check(b, ev, today, lat, lon, tz)
        A["used"].append(f"kp_timing.rp_check {ev} at {today:%Y-%m-%d %H:%M}")
        say(f"Ruling planets now: {', '.join(rc['ruling_planets']['set'])}. Running period {'-'.join(rc['running'])}; "
            f"{'it is linked to' if rc['agrees'] else 'it is not clearly linked to'} {en_ev} today (tentative).",
            f"kp_timing.rp_check {ev} (ruling planets; running dasha-bhukti-antara)",
            f"अभी के शासक ग्रह: {', '.join(PL_HI[p] for p in rc['ruling_planets']['set'])}। चल रही दशा {'-'.join(PL_HI[p] for p in rc['running'])}; "
            f"आज यह {hi_ev} से {'जुड़ी है' if rc['agrees'] else 'साफ़ नहीं जुड़ी'} (अनुमानित)।")
    if not pairs:
        rp = KT.ruling_planets(today, lat, lon, tz)
        A["used"].append(f"kp_timing.ruling_planets at {today:%Y-%m-%d %H:%M}")
        r = rp["ruling"]
        say(f"Ruling planets now ({today:%Y-%m-%d %H:%M}): {', '.join(rp['set'])}. Day lord {r['day_lord']}; Moon in the sign of {r['moon_sign_lord']}, "
            f"star of {r['moon_star_lord']}; rising sign lord {r['lagna_sign_lord']}, star of {r['lagna_star_lord']}.",
            "kp_timing.ruling_planets (day lord, Moon and lagna sign / star / sub lords)",
            f"अभी के शासक ग्रह ({today:%Y-%m-%d %H:%M}): {', '.join(PL_HI[p] for p in rp['set'])}। वार स्वामी {PL_HI[r['day_lord']]}; चंद्र {PL_HI[r['moon_sign_lord']]} की राशि, "
            f"{PL_HI[r['moon_star_lord']]} के नक्षत्र में; लग्न स्वामी {PL_HI[r['lagna_sign_lord']]}, नक्षत्र स्वामी {PL_HI[r['lagna_star_lord']]}।")
        if rp["repeated"]:
            say(f"Repeated among them, so strongest now: {', '.join(rp['repeated'])}.", "kp_timing.ruling_planets repeated",
                f"इनमें दोहराए गए, इसलिए अभी सबसे मज़बूत: {', '.join(PL_HI[p] for p in rp['repeated'])}।")
    say("Star-lord timing is tentative: it marks stretches to prepare in, not dated events.", "kp_timing (tentative; timing tested no better than chance)",
        "नक्षत्र-स्वामी समय अनुमानित है: यह तैयारी के समय बताता है, तय घटनाएँ नहीं।")
    if A["audience"] == "astrologer":
        _astro_depth(A, b, today, [d for d, _ in pairs][:2] or ["career_job"], say)
    return A


@functools.lru_cache(maxsize=8)
def _jaimini_cached(bk, start):
    import jaimini_score as JS
    return JS.dasha_scores(BirthData(*bk), datetime.fromisoformat(start), 12)


@functools.lru_cache(maxsize=8)
def _avr_cached(bk):
    import av_reduced as AR
    return AR.av_reduced(BirthData(*bk))


def _astro_depth(A, b, today, areas, say, year=None):
    """astrologer only: tri-pataki for the Tajika year, Jaimini sign-dasha votes for the areas, reduced ashtakavarga"""
    if A["audience"] != "astrologer":
        return
    from chart import SIGNS
    tiso = today.date().isoformat()
    if year is None:
        year = today.year if (today.month, today.day) >= (b.month, b.day) else today.year - 1
    tp = _tm(b, year, "tripataki")
    say(tp["line"] + f" ({tp['conf']})", "tajika_more.tripataki (astrologer)")
    J = _jaimini_cached(_bkey(b), tiso)
    for dmn in areas or ["career_job"]:
        parts = []
        for name, rows in J["systems"].items():
            r = next((r for r in rows if r["start"] <= tiso < r["end"]), None)
            if r:
                v = r["votes"].get(dmn, 0.0)
                parts.append(f"{name} {r['sign']} {r['start'][:7]} to {r['end'][:7]}: {v:+.2f}" + (" (abstains)" if v == 0 else ""))
        if parts:
            say(f"Jaimini votes for {dmn}: " + "; ".join(parts) + "; rates windows only, tentative.", "jaimini_score.dasha_scores (astrologer)")
    av = _avr_cached(_bkey(b))
    say("Reduced ashtakavarga: SAV after reductions " + ", ".join(f"{SIGNS[i][:3]} {n}" for i, n in enumerate(av["reduced_sav"]))
        + "; shodhya pinda " + ", ".join(f"{p} {x['shodhya_pinda']}" for p, x in av["planets"].items()) + "; data only, never a forecast.",
        "av_reduced.av_reduced (astrologer)")


# ------------------------------------------------------------------ special routes
def _career(A, b, tiso, say):
    import career_fit as CF
    c = CF.career_fit(b, tiso)
    A["used"].append("career_fit.career_fit (houses ruled, placement, sign, six-fold strength, D10, KP, Jaimini)")
    good = [w for w in c["work"] if w["verdict"] == "good"][:5]
    bad = [w for w in c["work"] if w["verdict"] in ("avoid", "weak", "bad")][:3]
    say("Lines of work your chart supports: " + "; ".join(f"{w['en']} (through {w['main']})" for w in good) + "." if good else
        "No line of work stands out strongly; steady service work in a stable field suits better than a risky venture.", "career_fit.work")
    if bad:
        say("Lines to avoid or keep small: " + "; ".join(w["en"] for w in bad) + ".", "career_fit.work (failed main planet)")
    m = c.get("mode")
    if m:
        say(f"Running main period: {m.get('mahadasha')}.", "career_fit.mode")
    return A


PAIR_HI = {"friendly": "मित्र", "friendly one way": "एक तरफ़ से मित्र", "neutral": "सम", "unfriendly": "असहज", "enemy": "शत्रु", "same": "एक ही अंक"}


def _numbers(A, q, b, name, say):
    import links as LK, numbers_more as NM
    A["used"].append("rules/links.py and rules/numbers_more.py (mulank, bhagyank, Lo Shu, personal year, number fit; tier C)")
    PLS = ["Sun", "Moon", "Jupiter", "Rahu", "Mercury", "Venus", "Ketu", "Saturn", "Mars"]
    if b:
        mu, bh = LK.mulank(b.day), LK.bhagyank(b.year, b.month, b.day)
        say(f"Birth number (mulank) {mu}, ruled by {LK.mulank_card(mu).get('planet', '')}; destiny number (bhagyank) {bh}.", "links.mulank / bhagyank",
            f"मूलांक {mu} ({PL_HI.get(LK.mulank_card(mu).get('planet', ''), '')}); भाग्यांक {bh}।")
    if b and re.search(r"lo ?shu|loshu|grid|missing number|लो शू", q, I):
        g = NM.lo_shu(b.year, b.month, b.day)
        say(f"Lo Shu grid from your birth date: numbers present {', '.join(map(str, g['present']))}; missing {', '.join(map(str, g['missing'])) or 'none'}.",
            "numbers_more.lo_shu (modern practice, tier C)")
        for n, x in list(g["repeated"].items())[:2]:
            say(f"The number {n} comes {x['times']} times: {x['note']}.", "numbers_more.lo_shu repeated")
        for pl in g["planes_complete"][:2]:
            say(f"Complete line {pl['plane']}: {pl['meaning']}.", "numbers_more.lo_shu planes")
        for n, t in list(g["missing_traits"].items())[:3]:
            say(f"Missing {n}: a quality to build ({t}), not a fault.", "numbers_more.lo_shu missing")
        for r in g["free_remedies_for_missing"][:3]:
            if not re.search(r"\bdaan\b", r["text"], I):
                say(f"Remedy for the missing {r['number']}: {r['text']}", "numbers_more.lo_shu free remedy (no daan without the chart's balance check)")
    if b and re.search(r"personal (year|month|day)|year number|is saal|this year|साल", q, I):
        pn = NM.personal_numbers(b.month, b.day, A.get("_today"))
        say(f"Personal year number {pn['personal_year']} ({pn['year_theme']}); this month {pn['personal_month']} ({pn['month_theme']}).",
            "numbers_more.personal_numbers (modern practice, tier C)")
    if name:
        n = LK.name_number(name)
        say(f"Name number {n['number']} (total {n['total']}), ruled by {n['planet']}.", "links.name_number",
            f"नामांक {n['number']} (कुल {n['total']}), स्वामी {PL_HI.get(n['planet'], n['planet'])}।")
        if b:
            h = NM.numbers_report(b.year, b.month, b.day, A.get("_today"), name=name).get("name") or {}
            c = h.get("compound") or {}
            if c.get("advisable") and c.get("meaning"):
                say(f"Name total {c['number']}: {c['meaning']}", "numbers_more compound meaning (advisable only)", NO_HI)
            if (h.get("pair") or {}).get("level"):
                say(f"Name number and birth number: {h['pair']['level']}.", "numbers_more.name_harmony",
                    f"नामांक और मूलांक: {PAIR_HI.get(h['pair']['level'].split(' (')[0], h['pair']['level'])}।")
    cand = [c for c in re.findall(r"[\w-]*\d[\w-]*", q) if len(re.sub(r"\D", "", c)) >= 4 and not re.fullmatch(r"(19|20)\d\d", c)]
    digits = re.sub(r"\D", "", cand[0]) if cand else ""
    if len(digits) >= 4:
        if not sum(int(x) for x in digits):
            say("That number carries no value in numerology.", "links.reduce9")
            return A
        if b:
            kind = "vehicle" if re.search(r"vehicle|\bcar\b|bike|gaa?di|scooty|वाहन|गाड़ी", q, I) else "mobile"
            nr = NM.number_reading(digits, (b.year, b.month, b.day), kind)
            say(f"The {kind} number {digits} adds up to {nr['single']} (total {nr['total']}), the number of {nr['planet']}: {nr['verdict']}.",
                "numbers_more.number_reading (fit against mulank and bhagyank)")
            for f in nr["fit"][:2]:
                say(f"Against your {f['against']} {f['own']}: {f['level']}.", "numbers_more.number_reading fit")
            c = nr.get("compound") or {}
            if c.get("advisable") and c.get("meaning"):
                say(f"Its total {c['number']} is read as: {c['meaning']}", "numbers_more compound meaning (advisable only)")
            if (nr.get("if_choosing_new") or {}).get("text") and "suits" not in nr["verdict"]:
                say(re.sub(r"\[([\d, ]+)\]", lambda z: " or ".join(z.group(1).split(", ")), nr["if_choosing_new"]["text"]), "numbers_more.number_reading if_choosing_new")
        else:
            n = LK.reduce9(sum(int(x) for x in digits))
            pl = next((p for p in PLS if n in LK.planet_links(p).get("numbers", [])), "Sun")
            say(f"The number {digits} adds up to {n}, the number of {pl}.", "links.reduce9 / planet_links")
    elif b and re.search(r"mobile|phone|\bcar\b|vehicle|gaa?di|bike|मोबाइल|फ़ोन|फोन|गाड़ी", q, I):
        kind = "vehicle" if re.search(r"vehicle|\bcar\b|bike|gaa?di|गाड़ी", q, I) else "mobile"
        good = NM.number_reading("1", (b.year, b.month, b.day), kind)["if_choosing_new"]["totals_that_suit"]
        gs = ", ".join(map(str, good[:-1])) + (" or " if len(good) > 1 else "") + str(good[-1])
        say(f"Please share the {kind} number you want checked; I will read it against your birth and destiny numbers.", "ask (number not given)",
            f"कृपया वह {'वाहन' if kind == 'vehicle' else 'मोबाइल'} नंबर बताएँ जिसे देखना है; उसे आपके मूलांक और भाग्यांक से मिलाकर देखा जाएगा।")
        say(f"Numbers whose digits add up to {gs} (reduced to one digit) suit your numbers. Only if you are getting a new number anyway; "
            f"do not pay extra or change a working number for this.", "numbers_more.number_reading if_choosing_new (totals that fit mulank and bhagyank)",
            f"जिन नंबरों के अंकों का जोड़ (एक अंक तक) {gs.replace(' or ', ' या ')} आए, वे आपके अंकों के अनुकूल हैं। यह तभी देखें जब नया नंबर वैसे भी ले रहे हों; "
            f"इसके लिए अतिरिक्त पैसा न दें, न चलता नंबर बदलें।")
    if b and LK.mulank(b.day) in (4, 7):
        say("Your birth number is " + str(LK.mulank(b.day)) + ". It is read through " + ("Rahu" if LK.mulank(b.day) == 4 else "Ketu")
            + "; if that reading does not fit you, the other school reads it as " + ("sudden change and originality." if LK.mulank(b.day) == 4 else "intuition and dreams."),
            "variants number_4_7_planets (primary Rahu/Ketu, fallback Cheiro)")
    say("Numbers are a light, supporting system here; the birth chart comes first.", "weights.TIER C for numerology")
    return A


# ------------------------------------------------------------------ vastu layout (plot / house details in the question)
_VDIR = [("NE", r"north[- ]?east|uttar[- ]?(?:purv|purab|poorab|poorv)\w*|ishaa?n\w*|eshan\w*|ईशान\w*|उत्तर[- ]?पूर्व|\b(?-i:NE)\b"),
         ("SE", r"south[- ]?east|dakshin[- ]?(?:purv|purab|poorab|poorv)\w*|aa?gney\w*|agni ?kon\w*|आग्नेय|दक्षिण[- ]?पूर्व|\b(?-i:SE)\b"),
         ("SW", r"south[- ]?west|dakshin[- ]?pa(?:s|sh)chim\w*|nairi?t\w*|nairutya|नैऋत्य|नैर्ऋत्य|दक्षिण[- ]?पश्चिम|\b(?-i:SW)\b"),
         ("NW", r"north[- ]?west|uttar[- ]?pa(?:s|sh)chim\w*|vaa?yav\w*|वायव्य|उत्तर[- ]?पश्चिम|\b(?-i:NW)\b"),
         ("N", r"\bnorth(?:ern)?\b|\buttar(?![ -]?pradesh|akhand|anchal)\w*|उत्तर(?! ?प्रदेश| ?दे| ?दो| ?दीजिए)"), ("E", r"\beast(?:ern)?\b|\bpurab\w*|\bpoorab\w*|\bpurv\w*|\bpoorv\w*|पूर्व|पूरब"),
         ("S", r"\bsouth(?:ern)?\b|\bdakshin\w*|दक्षिण"), ("W", r"\bwest(?:ern)?\b|\bpa(?:s|sh)chim\w*|पश्चिम"),
         ("C", r"\bcent(?:re|er)\b|\bmiddle\b|\bbeech\b|\bbich\b|\bmadhya\b(?! ?pradesh)|brahmasthaa?n\w*|बीच|मध्य(?! ?प्रदेश)|ब्रह्मस्थान")]
_VDIR_RX = re.compile("|".join(f"(?P<{c}>{rx})" for c, rx in _VDIR), I)
_VROOMS = [("water_tank", r"underground tank|\bsump\b|bhoomigat|भूमिगत"), ("overhead_tank", r"overhead tank|\bo\.?h\.? tank|chhat (ki|par) tanki|छत की टंकी"),
           ("kitchen", r"kitchen|\brasoi\b|रसोई|किचन"), ("toilet", r"toilet|latrine|\bwc\b|washroom|शौचालय|टॉयलेट|टॉइलेट|लैट्रिन"),
           ("bath", r"bathroom|\bbath\b|snan ?ghar|स्नानघर|बाथरूम"),
           ("puja", r"puja ?(ghar|room|kaksh|sthan)|pooja ?(ghar|room)|\bmandir\b|prayer room|पूजा ?(घर|कक्ष|स्थान)|मंदिर"),
           ("master_bed", r"master ?bed\w*|bed ?room|shayan ?kaksh|बेडरूम|शयन ?कक्ष"),
           ("stairs", r"stair\w*|\bseedhi\w*|\bsidhi\w*|\bsiidhi\w*|सीढ़ी|सीढ़ियाँ|सीढ़ियां|सीढी"),
           ("well", r"borewell|bore ?well|\bkuan\b|\bkuaan\b|बोरवेल|कुआँ|कुआं"), ("water_tank", r"\btanki\b|water tank|टंकी"),
           ("cash", r"\btijori\b|locker|तिजोरी"), ("store", r"store ?room|bhandar ?ghar|भंडार|स्टोर ?रूम"),
           ("dining", r"dining|भोजन कक्ष"), ("study", r"study ?room|padhai ka kamra|अध्ययन कक्ष")]
_VCUT = re.compile(r"\bcut\b|kata|kati|kaata|kaati|katta|missing|kona nahi|कटा|कटी|कट गया", I)
_VEXT = re.compile(r"extend\w*|extension|badha hua|badhi hui|badha|nikla hua|jut\w*|बढ़ा|बढ़ी|निकला", I)
_VSLOPE = re.compile(r"slope|dhalan|dhal\w*|dhaal\w*|neecha|neechi|nicha|nichi|ढलान|ढल|नीचा|नीची", I)
_VDOOR = re.compile(r"main ?gate|main ?door|\bgate\b|\bdoor\b|darwa(?:z|j)a\w*|\bdwar\b|entrance|pravesh|मुख्य द्वार|द्वार|दरवाज|गेट|प्रवेश", I)
_VFACE = re.compile(r"(?P<d>" + "|".join(rx for _, rx in _VDIR[:8]) + r")\s*[- ]?\s*(?:facing|face|mukhi|mukha|मुखी|मुखा|मुख)|"
                    r"(?:facing|face|mukh)\s*(?:towards?|to|ki ?taraf)?\s*(?P<d2>" + "|".join(rx for _, rx in _VDIR[:8]) + r")", I)
_VSIZE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:'|ft|feet|foot)?\s*(?:x|×|\*|by|बाय|बाई)\s*(\d+(?:\.\d+)?)\s*"
                    r"(feet|foot|ft|फुट|फीट|meters?|metres?|mtr|\bm\b|मीटर|hasta|haath|हाथ|gaj|gaz|yards?|गज)?", I)
_VSHAPE = [("square", r"\bsquare\b|chaukor|chokor|वर्गाकार|चौकोर"), ("rectangle", r"rectangle|rectangular|aayatakar|आयताकार"),
           ("round", r"\bround\b|circular|\bgol\b|गोल"), ("triangular", r"triang\w*|trikon\w*|त्रिकोण\w*"),
           ("gaumukhi", r"gau ?mukh\w*|gomukh\w*|गौमुखी|गोमुखी"), ("sherdaha", r"sher ?mukh\w*|sher ?dah\w*|शेरमुखी|शेरदहा"),
           ("irregular", r"irregular|tedha|tedhi|टेढ़ा|अनियमित")]
_VPLAN = re.compile(r"\bplan\w*|bana rah\w*|banane wal\w*|banwa\w*|banana hai|banaenge|banayenge|\bbuild\w*|construct\w*|naksh[ae]|nirmaan|nirman|"
                    r"on paper|बनवा|बना रहे|बनाने|बनाना|निर्माण|नक्शा|नक़्शा", I)
_VPADA = re.compile(r"(\d)\s*(?:st|nd|rd|th|वाँ|वां|वें)?\s*(?:pada|pad|पद)\b|(?:pada|pad|पद)\s*(\d)\b|\b([NESW])\s*([1-8])\b", I)
# corner door -> pada number on the side it sits on (side numbering of vastu_layout.PADAS)
_CORNER_PADA = {("E", "NE"): 1, ("E", "SE"): 8, ("S", "SE"): 1, ("S", "SW"): 8, ("W", "SW"): 1, ("W", "NW"): 8, ("N", "NW"): 1, ("N", "NE"): 8}
LAYOUT_HINT = re.compile(_VFACE.pattern + "|" + "|".join(rx for _, rx in _VROOMS) + r"|" + _VCUT.pattern + "|" + _VEXT.pattern + "|" + _VSLOPE.pattern, I)


def _vdirs(t):
    return [(m.start(), m.lastgroup) for m in _VDIR_RX.finditer(t)]


def layout_parse(q: str) -> dict:
    """Plot / house details written in a question (en / Hinglish / Hindi) -> vastu_layout.layout_reading arguments.
    Keys present only when found: length, breadth, unit, facing, pada, door, shape, slope, extensions, cuts, rooms, planning."""
    out = {}
    m = _VSIZE.search(q)
    if m:
        a, b, u = float(m.group(1)), float(m.group(2)), (m.group(3) or "ft").lower()
        if u in ("gaj", "gaz", "yard", "yards", "गज"):
            a, b, u = a * 3, b * 3, "ft"
        u = {"feet": "ft", "foot": "ft", "फुट": "ft", "फीट": "ft", "meter": "m", "meters": "m", "metre": "m", "metres": "m", "mtr": "m",
             "मीटर": "m", "haath": "hasta", "हाथ": "hasta"}.get(u, u)
        if a > 0 and b > 0:
            out.update(length=max(a, b), breadth=min(a, b), unit=u)
    f = _VFACE.search(q)
    if f:
        d = next(c for _, c in _vdirs(f.group("d") or f.group("d2")))
        out["facing"] = d
    for k, rx in _VSHAPE:
        if re.search(rx, q, I):
            out["shape"] = k
            break
    if _VPLAN.search(q):
        out["planning"] = True
    rooms, cuts, exts = {}, [], []
    clauses = re.split(r"[,;.\n।|]+|\b(?:aur|and|but|lekin|tatha|also|plus)\b|और|लेकिन|तथा", q, flags=I)
    for c in clauses:
        if not c.strip():
            continue
        ds = _vdirs(c)
        fm = _VFACE.search(c)
        if fm:                                   # the facing words are not a room or a door place
            ds = [(p, d) for p, d in ds if not fm.start() <= p < fm.end()]
        if _VDOOR.search(c):
            pm = _VPADA.search(c)
            if pm and pm.group(3):
                out["door_side"], out["pada"] = pm.group(3).upper(), int(pm.group(4))
            else:
                if pm:
                    out["pada"] = int(pm.group(1) or pm.group(2))
                if ds:
                    out["door"] = ds[0][1]
            continue
        if _VCUT.search(c) and ds:
            cuts += [d for _, d in ds if d != "C"]
            continue
        if _VEXT.search(c) and ds:
            exts += [d for _, d in ds if d != "C"]
            continue
        if _VSLOPE.search(c) and ds:
            out["slope"] = ds[-1][1]
            continue
        hits = sorted((mm.start(), k) for k, rx in _VROOMS for mm in re.finditer(rx, c, I))
        seen_pos = set()
        hits = [(p, k) for p, k in hits if not any(abs(p - s) < 3 for s in seen_pos) and not seen_pos.add(p)]
        for i, (p, k) in enumerate(hits):
            nxt = hits[i + 1][0] if i + 1 < len(hits) else 10 ** 6
            after = [d for pos, d in ds if p < pos < nxt]
            before = [d for pos, d in ds if pos < p and (i == 0 or pos > hits[i - 1][0])]
            d = (after or before or [None])[0]
            if d and k not in rooms:
                rooms[k] = d
        if re.search(r"brahmasthaa?n\w*|ब्रह्मस्थान|\bcent(re|er)\b|\bbeech\b|बीच", c, I) and \
                re.search(r"\bkhula\b|\bkhali\b|\bopen\b|\bempty\b|खुला|खाली", c, I) and not hits:
            rooms["brahmasthana"] = "open"
    if rooms:
        out["rooms"] = rooms
    if cuts:
        out["cuts"] = list(dict.fromkeys(cuts))
    if exts:
        out["extensions"] = list(dict.fromkeys(exts))
    return out


def _vneutral(t: str, hi: bool = False) -> str:
    """client copy of a vastu_layout line: the text names become 'one text', and the engine's own words are plain"""
    if hi:
        t = re.sub(r"(मयमत|मानसार|विश्वकर्मा प्रकाश|समरांगण(?: सूत्रधार)?)", "एक ग्रंथ", t)
        return t.replace("यह ऐसी तारा जिसे ग्रंथ टालते हैं है", "यह ऐसी तारा है जिसे ग्रंथ टालते हैं")
    t = re.sub(r"\b(Mayamata|Manasara|Vishwakarma Prakash|Samarangana(?: Sutradhara)?)\b(\s+[\d.:,\-]+)?", "one text", t)
    t = re.sub(r"(^|[.:;]\s+)one text", lambda m: m.group(1) + "One text", t)
    t = t.replace("the engine's first text", "the main text")
    return re.sub(r"\s{2,}", " ", t).strip()


_VCLIENT_DROP = re.compile(r"children|\bsons?\b|संतान|पुत्र", I)     # no promise about children to a client


def _vastu_layout(A, b, P, say):
    """layout_reading over the parsed plot details; client lines, free steps, astrologer-only notes"""
    import vastu_layout as VL
    hi = A["lang"] == "hi"
    client = A["audience"] == "client"
    A["used"].append("vastu_layout (ayadi, entrance, best_entrances, plot_check, room_check, layout_reading)")
    own = None
    if b is not None:
        try:
            from chart import vedic_chart
            own = next(p for p in vedic_chart(b)["planets"] if p["name"] == "Moon")["nakshatra_no"]
        except Exception:
            own = None
    facing, pada = P.get("facing"), P.get("pada")
    door = P.get("door")
    if P.get("door_side"):
        facing = facing or P["door_side"]
        if P["door_side"] != facing:
            facing = P["door_side"]
    note = []
    if door and not pada:
        if door in ("N", "E", "S", "W"):
            if facing in (None, door):
                facing = door                         # "door north", "main gate east": the side with the door is the facing
            else:
                note.append(("The door is on a side other than the facing named; the door check below is for the facing side.",
                             "द्वार बताई गई मुख दिशा से अलग तरफ़ है; नीचे की द्वार जाँच मुख वाली दिशा के लिए है।"))
        elif facing in ("N", "E", "S", "W") and (facing, door) in _CORNER_PADA:
            pada = _CORNER_PADA[(facing, door)]
        elif door in ("NE", "SE", "SW", "NW"):
            note.append((f"The main door is in the {VL.DIR_EN[door]} corner. Tell which side the door wall faces (for example 'east facing') "
                         "for the exact door-place check.",
                         f"मुख्य द्वार {VL.DIR_HI[door]} कोने में है। सटीक द्वार-स्थान जाँच के लिए बताएँ कि द्वार वाली दीवार किस दिशा की ओर है (जैसे 'पूर्वमुखी')।"))
    elif door in ("N", "E", "S", "W") and pada and facing is None:
        facing = door
    if facing not in (None, "N", "E", "S", "W"):
        note.append((f"For a {VL.DIR_EN[facing]}-facing plot the texts give door places only for the four main sides; the door wall's own side decides it.",
                     f"{VL.DIR_HI[facing]} मुखी भूखंड के लिए ग्रंथ द्वार-स्थान केवल चार मुख्य दिशाओं के लिए देते हैं; द्वार वाली दीवार की दिशा से यह तय होता है।"))
        facing, pada = None, None
    kw = {k: P[k] for k in ("shape", "slope", "extensions", "cuts", "rooms") if P.get(k)}
    try:
        R = VL.layout_reading(P.get("length"), P.get("breadth"), P.get("unit", "ft"), owner_nakshatra=own, facing=facing, pada=pada, **kw)
    except ValueError as e:
        R = None
        A["used"].append(f"vastu_layout skipped: {e}")
    if R is None:
        return A

    def put(line, src_extra=""):
        en, h = re.sub(r"\bFor a East", "For an East", line["en"]), line.get("hi")
        if client:
            if _VCLIENT_DROP.search(en):
                return
            en, h = _vneutral(en), _vneutral(h, True) if h else h
        say(en, "vastu_layout: " + line.get("src", "") + src_extra, h)

    for en, h in note:
        say(en, "vastu_layout (door side note)", h)
    if not R["client"] and not R["steps"]:
        return A
    say("Your plot and home details, checked against the classical Vastu texts:", "vastu_layout.layout_reading",
        "आपके भूखंड और घर का विवरण, शास्त्रीय वास्तु ग्रंथों के अनुसार:")
    lines = [l for l in R["client"] if l.get("src") != "vastu_layout.layout_reading"]       # the summary is rebuilt below
    guessed = not P.get("shape") and not P.get("length") and "plot" in R["sections"]
    if guessed and R["sections"]["plot"]["client"]:
        lines = [l for l in lines if l is not R["sections"]["plot"]["client"][0]]      # shape not given: no shape verdict
    sec = R["sections"]
    v = []
    if "ayadi" in sec: v.append(sec["ayadi"]["overall"])
    if "entrance" in sec: v.append({"best": "good", "side_door_ok": "fair"}.get(sec["entrance"]["verdict"], "adjust"))
    if "plot" in sec and not guessed: v.append({"good": "good", "fair": "fair", "differs": "fair"}.get(sec["plot"]["shape"]["verdict"], "adjust"))
    if "rooms" in sec:
        rv = [r["verdict"] for lst in sec["rooms"]["rooms"].values() for r in (lst if isinstance(lst, list) else [lst])]
        v.append("good" if all(x in ("good", "no_rule", "ok") for x in rv) else "fair")
    if len(v) > 1:
        g = v.count("good")
        say(f"Overall: {g} of {len(v)} parts read well by the texts" + ("; the others have simple notes below." if g < len(v) else ".")
            + " These are tradition rules, read as guidance only.", "vastu_layout.layout_reading summary",
            f"कुल मिलाकर: {len(v)} में से {g} भाग ग्रंथों के अनुसार शुभ हैं" + ("; बाकी के लिए नीचे सरल बातें हैं।" if g < len(v) else "।")
            + " ये परंपरा के नियम हैं, केवल मार्गदर्शन के रूप में पढ़ें।")
    for l in lines:
        put(l)
    if P.get("planning") and "ayadi" in R["sections"] and R["sections"]["ayadi"]["overall"] != "good":
        sug = [s for s in VL.suggest_measure(P["length"], P["breadth"], P.get("unit", "ft"), own) if s["overall"] == "good"]
        if sug:
            s0 = sug[0]
            ft = lambda h: round(h * 1.5)  # noqa: E731
            say(f"Since the house is still being planned, the texts allow adding or removing a unit: about {s0['length_hasta']} x "
                f"{s0['breadth_hasta']} hasta (about {ft(s0['length_hasta'])} x {ft(s0['breadth_hasta'])} feet) reads well "
                f"({s0['good_count']} good checks). Only for a plan on paper; nothing built needs changing.",
                "vastu_layout.suggest_measure (Mayamata 9.18-19; Manasara 9.10-14)",
                f"घर अभी योजना में है, इसलिए ग्रंथ एक इकाई घटाने-बढ़ाने की अनुमति देते हैं: लगभग {s0['length_hasta']} x {s0['breadth_hasta']} हस्त "
                f"(लगभग {ft(s0['length_hasta'])} x {ft(s0['breadth_hasta'])} फुट) शुभ बैठता है ({s0['good_count']} शुभ जाँचें)। यह केवल कागज़ पर बनी योजना के लिए है; बना हुआ कुछ बदलने की ज़रूरत नहीं।")
    for s in R["steps"]:
        en = s["en"]
        put({**s, "en": "Step: " + en, "hi": ("उपाय: " + s["hi"]) if s.get("hi") else None})
    if not client:
        for x in R["astro"]:
            say("Astrologer note: " + x["en"], "vastu_layout astro: " + x.get("src", ""))
    return A


def _vastu(A, b, today, areas, say):
    P = layout_parse(A["question"])
    lay = any(P.get(k) for k in ("length", "facing", "pada", "door", "door_side", "shape", "slope", "extensions", "cuts", "rooms"))
    if b is None:
        if lay:
            A["_layout_only"] = True
            return _vastu_layout(A, None, P, say)
        say("For this I need your birth date, time and place, or the plot details (size, facing, door, rooms).", "ask (needs a birth chart)",
            "इसके लिए आपकी जन्म तिथि, समय और स्थान, या भूखंड का विवरण (माप, मुख, द्वार, कमरे) चाहिए।")
        return A
    import problem_reading as PR, vastu16 as V
    r = PR.reading(b, areas[:1] or ["property_home"], today, text=A["question"])
    weak = [p for p, x in (r.get("balance") or {}).items() if x.get("action") in ("support", "build", "strengthen")] or \
           [p for p, x in (r.get("balance") or {}).items() if x.get("need", 0) > 0.3]
    plan = V.vastu_plan(weak or ["Jupiter"])
    A["used"].append("vastu16.vastu_plan from the planets the chart asks to support (problem_reading balance)")
    for s in plan[:5]:
        zh = VASTU_ZONE_HI.get(s["zone"], s["zone"])
        deg = s["degrees"].replace(" to ", " से ").replace("degrees", "डिग्री")
        say(f"{s['zone']} ({s['degrees']}): {s['step']}" + (f" (for {s['planet']})" if s.get("planet") else ""), f"vastu16 zone {s['zone']}",
            f"{zh} ({deg}): {VASTU16_HI[s['planet']]}" + (f" ({PL_HI.get(s['planet'], s['planet'])} के लिए)" if s.get("planet") else "")
            if s.get("planet") in VASTU16_HI else None)
    import variants as VR
    q = A["question"]
    for v in VR.client_variants("vastu"):
        key = {"vastu_kitchen": r"kitchen|rasoi|रसोई|किचन", "vastu_bedroom": r"bed|sleep|bedroom|शयन|बेडरूम", "vastu_well": r"well|bore|tank|water|paani|पानी|टंकी|बोरवेल"}.get(v["id"])
        if key and re.search(key, q, I):
            alt = "; then ".join(f"{f['rule'].lower()}" for f in v["fallbacks"])
            say(f"{v['primary']['rule']}. If that is not possible: {alt}.", f"variants {v['id']} (primary, then fallbacks)", VARIANT_HI.get(v["id"]))
    if lay:
        _vastu_layout(A, b, P, say)                 # chart-based steps first, the plot / house check second
    say("Vastu steps here are free or low-cost changes; no demolition is needed.", "vastu16 (free/cheap rule)",
        "यहाँ दिए वास्तु उपाय मुफ़्त या कम खर्च के हैं; कुछ तोड़ने की ज़रूरत नहीं।")
    return A


VASTU_ZONE_HI = {"North": "उत्तर", "North-East": "उत्तर-पूर्व (ईशान)", "East": "पूर्व", "South-East": "दक्षिण-पूर्व (आग्नेय)", "South": "दक्षिण",
                 "South-West": "दक्षिण-पश्चिम (नैऋत्य)", "West": "पश्चिम", "North-West": "उत्तर-पश्चिम (वायव्य)"}
VASTU16_HI = {
    "Sun": "पूर्व को हल्का और खुला रखें; काली या बहुत गहरी चीज़ें पूर्व की दीवार से हटाएँ; पूर्व की दीवार पर उगते सूर्य का चित्र या ताँबे/पीतल का सूर्य।",
    "Moon": "उत्तर-पश्चिम में चाँदी या स्टील के बर्तन में साफ़ पानी रखें, रोज़ बदलें और पौधे में डालें; वहाँ सफ़ेद या चाँदी जैसे रंग।",
    "Mars": "दक्षिण को खुला रखने की बजाय भारी और बंद रखें; लाल या मिट्टी जैसे रंग; दक्षिण में पानी का फव्वारा न रखें।",
    "Mercury": "उत्तर को सामान से खाली रखें और एक हरा पौधा रखें; नकदी का डिब्बा या हिसाब-किताब यहीं, उत्तर की ओर खुलता हुआ।",
    "Jupiter": "उत्तर-पूर्व को साफ़, हल्का और नीचा रखें: पूजा स्थान, हल्का पीला रंग, भारी अलमारी नहीं, कूड़ादान नहीं।",
    "Venus": "दक्षिण-पूर्व को अग्नि (रसोई, चूल्हा) के लिए रखें; क्रीम या हल्का गुलाबी रंग और सुगंध; यहाँ पानी की टंकी नहीं।",
    "Saturn": "भारी सामान और पुरानी फ़ाइलें पश्चिम में रखें; गहरा नीला या स्लेटी रंग; इसे व्यवस्थित रखें, टूटी चीज़ें न रखें।",
    "Rahu": "दक्षिण-पश्चिम को भारी और सूखा रखें: पानी नहीं, टूटी चीज़ों का ढेर नहीं; घर के मुखिया यहाँ बैठें या सोएँ।",
    "Ketu": "परंपराएँ अलग हैं (उत्तर-पश्चिम या दक्षिण-पश्चिम); नई चीज़ें रखने की बजाय दोनों को साफ़ और व्यवस्थित रखें।",
}
VARIANT_HI = {"vastu_kitchen": "रसोई दक्षिण-पूर्व (आग्नेय) में। यह संभव न हो तो: उत्तर या उत्तर-पूर्व; फिर उत्तर-पश्चिम सामान्य दूसरी पसंद।",
              "vastu_bedroom": "मुख्य शयनकक्ष दक्षिण-पश्चिम में। यह संभव न हो तो: दक्षिण; फिर पूर्व या दक्षिण-पूर्व।",
              "vastu_well": "पानी का स्रोत (कुआँ, बोरवेल, टंकी) उत्तर-पूर्व में। यह संभव न हो तो: दक्षिण-पूर्व।"}


def _today(A, b, today, lat, lon, say):
    import daily as D
    d = D.personal_day(b, today, lat, lon)
    A["used"].append("daily.personal_day (tarabala, chandrabala, Moon bindus, dasha chain, panchang, fast transits)")
    say(f"{d['date']}: {d['verdict']} for you (score {d['score']}).", "daily.personal_day", f"{d['date']}: {d['verdict_hi']}")
    if re.search(r"\bshould i\b|\bkya (main|mai|mujhe)\b|quit|resign|buy|invest|sell", A["question"], I):
        say("This is the general quality of the day for you, not a yes or no to a decision; weigh the decision on its own facts.", "ask (day score is not a decision)")
    tb = d.get("tarabala") or {}
    say(f"Star of the day for you: {tb.get('tara')} ({'good' if tb.get('good') else 'take care'}).", "daily tarabala")
    for w in (d.get("best_windows") or [])[:2]:
        say(f"Better time: {_slot(w)}", "daily best_windows (choghadiya)")
    for w in (d.get("avoid_windows") or [])[:2]:
        say(f"Avoid for new starts: {_slot(w)}", "daily avoid_windows (Rahu kaal etc.)")
    return A


ISSUE_HI = {"chandrabala": "चंद्रबल", "tarabala": "ताराबल", "yoga": "योग", "tithi": "तिथि", "nakshatra": "नक्षत्र", "vara": "वार",
            "lagna": "लग्न", "karana": "करण"}


def _hm(t):
    m = re.match(r"\s*(\d{1,2}):(\d\d)", str(t))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _future_slots(dates, now):
    """drop today's time windows that have already passed, and today's date when none is left"""
    tiso, cur = now.date().isoformat(), now.hour * 60 + now.minute
    out = []
    for x in dates:
        if x.get("date") != tiso:
            out.append(x)
            continue
        def alive(st, en):
            st, en = _hm(st), _hm(en)
            if st is None:
                return True
            return st > cur or (en is not None and (en > cur or en < st))
        x = dict(x)
        x["lagna_windows"] = [w for w in x.get("lagna_windows") or [] if alive(w.get("start"), w.get("end"))]
        x["windows"] = [w for w in x.get("windows") or [] if alive(*(re.findall(r"\d{1,2}:\d\d", str(w)) + [None, None])[:2])]
        if x["lagna_windows"] or x["windows"]:
            out.append(x)
    return out


def _muhurta(A, q, b, today, lat, lon, tz, say):
    import muhurta as MU
    ev = next((e for e, rx in MUHURTA_EVENT if re.search(rx, q, I)), None)
    if ev is None:
        say("Tell me the event: marriage, engagement, griha pravesh, property registry, bhoomi pujan, naamkaran, mundan, annaprashan, "
            "vehicle, gold, loan, court case, shop or business opening, new job, study or travel.", "muhurta (events the engine times)")
        return A
    en, hi = EVENT_EN.get(ev, ev.replace("_", " ")), MU.EVENT_HI.get(ev, "")
    hi = re.sub(r"ना(\s*\)?)$", r"ने\1", hi)                     # oblique form before के लिए (लेना -> लेने)
    if not b:
        A["_panchang_only"] = True
    m = MU.find_muhurta(ev, [b] if b else [], today, 60, lat, lon, tz, limit=5, lagna=True)
    if not m["dates"] and MU.ALIASES.get(ev, ev) in MU.LASTING_START:          # fallback text (rules/variants.py griha_pravesh_paksha)
        m2 = MU.find_muhurta(ev, [b] if b else [], today, 60, lat, lon, tz, limit=5, variant="krishna_to_dashami", lagna=True)
        if m2["dates"]:
            say("No date passes the usual rule; by the older allowance (dark fortnight up to the tenth day), these work:", "variants griha_pravesh_paksha fallback")
            m = m2
    A["used"].append(f"muhurta.find_muhurta[{ev}] (nakshatra, tithi, weekday, yoga, tarabala, chandrabala, eclipses, lagna shuddhi)")
    m["dates"] = _future_slots(m["dates"], today)            # never a slot that has already passed today
    if m["dates"]:
        dl = lambda x: f"{x.get('date')} ({x.get('vara', '')}{', ' + x['nakshatra'] if x.get('nakshatra') else ''})"  # noqa: E731
        say(f"Good dates for {en} in the next 60 days: " + "; ".join(dl(x) for x in m["dates"][:5]) + ".", "muhurta.find_muhurta",
            f"अगले 60 दिनों में {hi} के लिए शुभ तिथियाँ: " + "; ".join(dl(x) for x in m["dates"][:5]) + "।")
        for x in m["dates"][:3]:
            lw = (x.get("lagna_windows") or [])[:1]
            if lw:
                w = lw[0]
                say(f"Best time on {x['date']}: {w['start']} to {w['end']} ({w['lagna']} rising).", "muhurta.lagna_windows (lagna shuddhi)",
                    f"{x['date']} को सबसे अच्छा समय: {w['start']} से {w['end']} ({w['lagna']} लग्न)।")
            elif x.get("windows"):
                say(f"Good time on {x['date']}: {x['windows'][0]}.", "muhurta.find_muhurta windows (choghadiya)",
                    f"{x['date']} को शुभ समय: {x['windows'][0]}।")
    else:
        nb = (m.get("second_best_dates") or [])[:3]
        say(f"No fully clean date for {en} in the next 60 days" + (": the nearest, each with one small issue: " + "; ".join(
            f"{x['date']} ({x['vara']}, {x['only_issue']})" for x in nb) + "." if nb else "; ask again for a later range."), "muhurta.find_muhurta (second best)",
            f"अगले 60 दिनों में {hi} के लिए पूरी तरह शुद्ध तिथि नहीं मिली" + (": सबसे नज़दीकी तिथियाँ, हर एक में एक छोटी कमी के साथ: " + "; ".join(
                f"{x['date']} ({x['vara']}, {ISSUE_HI.get(x['only_issue'], x['only_issue'])})" for x in nb) + "।" if nb else "; बाद की अवधि के लिए फिर पूछें।"))
    if MU.ALIASES.get(ev, ev) == "loan_taking":
        av = MU.loan_avoid_days(today, 30, lat, lon, tz)["avoid_days"][:6]
        if av:
            def why(x):
                w = [y.replace(' (lent money does not return)', '') for y in x["why"]]
                w = [y for y in w if y.strip().lower() != str(x["vara"]).lower()]     # no "Tuesday: Tuesday"
                return (": " + ", ".join(dict.fromkeys(w[:2]))) if w else ""
            say("Days not to take a loan in the next 30 days: " + "; ".join(f"{x['date']} ({x['vara']}{why(x)})" for x in av) + ".",
                "muhurta.loan_avoid_days (Tuesday, Sankranti, Vriddhi/Vyatipata, sadharana/ugra/tikshna stars, eclipse, rikta)",
                "इन दिनों ऋण न लें: " + "; ".join(f"{x['date']} ({x['vara']})" for x in av) + "।")
    say("The final time is best fixed with your astrologer from this shortlist.", "muhurta note (shortlist only)",
        "अंतिम समय इस सूची से अपने ज्योतिषी के साथ तय करें।")
    if not b:
        say("These dates are general; with your birth details they are checked against your own star too.", "muhurta (no personal check)",
            "ये तिथियाँ सामान्य हैं; जन्म विवरण मिलने पर आपके नक्षत्र से भी जाँची जाती हैं।")
    return A


DOSHA_NAME = {"nadi": "Nadi dosha", "bhakoot": "Bhakoot dosha", "gana": "Gana dosha"}


BAND_HI = {"supportive": ("सहायक", "पारंपरिक जाँचें ज़्यादातर इस मिलान का साथ देती हैं।"),
           "mixed": ("मिश्रित", "कुछ पारंपरिक जाँचें मेल खाती हैं और कुछ नहीं; किसी सलाहकार से चर्चा करना अच्छा रहेगा।"),
           "needs a careful look": ("ध्यान से देखने लायक", "इस मिलान को ध्यान से देखना चाहिए: कई पारंपरिक जाँचें मेल नहीं खातीं।")}
DOSHA_NAME_HI = {"nadi": "नाड़ी दोष", "bhakoot": "भकूट दोष", "gana": "गण दोष"}
MM_HI = {"balanced": "दोनों में लोकप्रिय नियम से मंगल दोष है, जिसे परंपरा संतुलित मानती है।", "fine": "मंगल दोष से कोई अड़चन नहीं।",
         "needs a careful look": "एक तरफ़ मंगल दोष है और कोई पारंपरिक अपवाद लागू नहीं।",
         "mostly fine": "एक तरफ़ मंगल दोष है, पर परंपरा से निरस्त या हल्का है।"}


def _compat(A, b, partner, say):
    import matching as MT
    from chart import vedic_chart
    if partner is None:
        say("To match two charts I need the other person's birth date, time and place as well.", "matching needs two charts",
            "दो कुंडलियों के मिलान के लिए दूसरे व्यक्ति की जन्म तिथि, समय और स्थान भी चाहिए।")
        return A
    m = MT.match(vedic_chart(b), vedic_chart(partner))
    A["used"].append("matching.match (verdict: chart condition, ashtakoota, porutham, Mangal dosha, D9, Moon ashtakavarga)")
    v = m.get("verdict") or {}
    if v:
        bh = BAND_HI.get(v["band"], (v["band"], v["text"]))
        say(f"Overall match check: {v['band']} ({v['score_of_100']:.0f} of 100). {v['text']}", "matching.verdict (weighted parts, red flags cap the band)",
            f"मिलान की कुल जाँच: {bh[0]} (100 में {v['score_of_100']:.0f})। {bh[1]}")
        if v.get("red_flags"):
            say("Points to look at closely: " + "; ".join(v["red_flags"]) + ".", "matching.verdict red_flags",
                "ध्यान से देखने वाली बातें: " + "; ".join(_hi_flag(f) for f in v["red_flags"]) + "।")
    ak = m.get("ashtakoota") or {}
    tot = ak.get("total_of_36")
    if tot is not None:
        say(f"Guna milan: {tot:g} of 36 " + ("(good)" if tot >= 24 else "(acceptable)" if tot >= 18 else "(low: look closely at the two charts)") + ".",
            "matching.ashtakoota", f"गुण मिलान: 36 में से {tot:g} " + ("(अच्छा)" if tot >= 24 else "(स्वीकार्य)" if tot >= 18 else "(कम: दोनों कुंडलियाँ ध्यान से देखें)") + "।")
    for key, d in (ak.get("dosha_detail") or {}).items():
        if not isinstance(d, dict) or not d.get("present"):
            continue
        nm = DOSHA_NAME.get(key, key.title() + " dosha")
        nh = DOSHA_NAME_HI.get(key, nm)
        st = d.get("status")
        if st == "cancelled":
            say(f"{nm} is present but cancelled by a traditional exception.", f"matching.dosha_cancellations {key}: cancelled",
                f"{nh} है, पर एक पारंपरिक अपवाद से निरस्त है।")
        elif st == "eased":
            say(f"{nm} is present and only partly eased by tradition; look at the full charts before deciding.", f"matching.dosha_cancellations {key}: eased",
                f"{nh} है और परंपरा से केवल कुछ हल्का होता है; निर्णय से पहले पूरी कुंडलियाँ देखें।")
        else:
            say(f"{nm} is present; look at the full charts before deciding.", f"matching.dosha_cancellations {key}: present",
                f"{nh} है; निर्णय से पहले पूरी कुंडलियाँ देखें।")
    po = m.get("porutham") or {}
    if po.get("agreement_of_10") is not None:
        kp = po.get("key_points_ok") or {}
        bad = [k for k in ("rajju", "vedha") if kp.get(k) is False]
        say(f"Ten-point star agreement (porutham): {po['agreement_of_10']:g} of 10 agree" + (f"; key point{'s' if len(bad) > 1 else ''} not agreeing: {', '.join(bad)}" if bad else "; the key points agree") + ".",
            "matching.porutham", f"दस-बिंदु नक्षत्र मिलान (पोरुथम): 10 में से {po['agreement_of_10']:g} मेल खाते हैं"
            + (f"; मुख्य बिंदु जो मेल नहीं खाते: {', '.join({'rajju': 'रज्जु', 'vedha': 'वेध'}[k] for k in bad)}" if bad else "; मुख्य बिंदु मेल खाते हैं") + "।")
    mm = m.get("manglik_match") or {}
    if mm.get("text"):
        say("Mangal dosha (popular rule): " + mm["text"], f"matching.manglik_match ({mm.get('status')}, popular tradition)",
            "मंगल दोष (लोकप्रिय नियम): " + MM_HI.get(mm.get("status"), mm["text"]))
    for who, who_hi, key in (("Your chart", "आपकी कुंडली", "manglik_boy"), ("The other chart", "दूसरी कुंडली", "manglik_girl")):
        x = m.get(key) or {}
        if x.get("manglik_status") and x["manglik_status"] != "no_dosha":
            say(f"{who}: {x['manglik_status_text']}", f"matching.manglik {x['manglik_status']}",
                f"{who_hi}: {MANGLIK_HI.get(x['manglik_status'], x['manglik_status_text'])}")
    say("Both people's choices and understanding matter more than any score.", "matching.verdict note",
        "दोनों लोगों की पसंद और समझ किसी भी अंक से ज़्यादा मायने रखती है।")
    return A


def _hi_flag(f):
    m = re.match(r"(\w+) dosha not cancelled by a text rule", f)
    if m:
        return f"{DOSHA_NAME_HI.get(m.group(1), m.group(1))} किसी ग्रंथ-नियम से निरस्त नहीं"
    m = re.match(r"(\w+) does not agree", f)
    if m:
        return {"rajju": "रज्जु", "vedha": "वेध"}.get(m.group(1), m.group(1)) + " मेल नहीं खाता (मुख्य बिंदु)"
    return "एक तरफ़ मंगल दोष (लोकप्रिय परंपरा)" if "Mangal" in f else f


FAMILY_WORDS = re.compile(r"\b(son|daughter|husband|wife|brother|sister|father|mother|dad|mom|child|kid|beta|beti|bachch?a|bhai|behen|bahan|"
                          r"pati|patni|papa|mummy|maa|ex|boyfriend|girlfriend|bf|gf|lover|partner|family|parivar)\b|बेटा|बेटी|भाई|बहन|पति|पत्नी|पापा|माँ", I)


def _prashna_rule_line(w):
    w = re.sub(r"\s*\[[^\]]*\]\s*$", "", w).strip()
    return w[:1].upper() + w[1:] + ("" if w.endswith(".") else ".")


PRASHNA_ANS_HI = {"likely to be found": "चीज़ मिलने की संभावना है", "may be found, with some searching": "थोड़ी खोज से मिल सकती है",
                  "not likely to turn up soon": "जल्दी मिलने की संभावना कम है", "return is shown": "वापसी दिखती है",
                  "return is likely, after some delay": "कुछ देर से वापसी संभव है", "return not shown yet; ask again later": "अभी वापसी नहीं दिखती; बाद में फिर पूछें",
                  "yes, the work matter looks good": "हाँ, काम का मामला अच्छा दिखता है", "likely, with effort": "प्रयास से संभव है",
                  "not now; ask again later": "अभी नहीं; बाद में फिर पूछें", "yes, the trip is shown": "हाँ, यात्रा दिखती है",
                  "likely, with some hold-ups": "कुछ रुकावटों के साथ संभव है", "not now; the trip is held up": "अभी नहीं; यात्रा रुकी हुई है",
                  "the case leans your way": "मामला आपके पक्ष में झुकता है", "mixed; a settlement or effort is needed": "मिश्रित; समझौता या प्रयास चाहिए",
                  "the case does not lean your way now": "अभी मामला आपके पक्ष में नहीं झुकता", "the money is likely to come back": "पैसा लौटने की संभावना है",
                  "part or late return is likely": "आंशिक या देर से वापसी संभव है", "return not shown yet": "अभी वापसी नहीं दिखती",
                  "good chance of success": "सफलता की अच्छी संभावना", "success with effort": "प्रयास से सफलता", "a hard attempt; prepare well": "कठिन प्रयास; अच्छी तैयारी करें",
                  "yes, the property matter looks good": "हाँ, संपत्ति का मामला अच्छा दिखता है", "yes, the deal looks good": "हाँ, सौदा अच्छा दिखता है",
                  "not now; the deal looks weak": "अभी नहीं; सौदा कमज़ोर दिखता है", "yes, the signs are good": "हाँ, संकेत अच्छे हैं"}
DIR_HI = {"north-east": "उत्तर-पूर्व", "north-west": "उत्तर-पश्चिम", "south-east": "दक्षिण-पूर्व", "south-west": "दक्षिण-पश्चिम",
          "north": "उत्तर", "south": "दक्षिण", "east": "पूर्व", "west": "पश्चिम"}
UNIT_HI = {"day": "दिन", "days": "दिन", "week": "सप्ताह", "weeks": "सप्ताह", "month": "महीना", "months": "महीने", "year": "वर्ष", "years": "वर्ष",
           "hour": "घंटे", "hours": "घंटे"}
PRASHNA_FAMILY_TYPES = ("marriage",)


def _dir_hi(t):
    m = re.search(r"\b(north-east|north-west|south-east|south-west|north|south|east|west)\b", t or "")
    return DIR_HI[m.group(1)] if m else None


def _prashna(A, q, today, lat, lon, tz, say, default_place):
    import prashna as PQ
    p = PQ.prashna(q, today, lat, lon, tz)
    A["used"].append("prashna.prashna (question chart for the moment asked: lagna lord, matter lord, Moon, Tajika aspects)")
    A["route"] = "prashna (question chart for this moment)"
    if p.get("not_answered"):
        na = str(p.get("answer") or "This kind of question is not answered from a question chart.").rstrip(".")
        say(na[:1].upper() + na[1:] + ".",
            f"prashna.not_answered ({p.get('category')})",
            "इस तरह का प्रश्न प्रश्न कुंडली से नहीं बताया जाता; किसी के ख़तरे में होने की आशंका हो तो पुलिस या हेल्पलाइन से संपर्क करें।"
            if p.get("category") == "harm" else "इस तरह का प्रश्न प्रश्न कुंडली से नहीं बताया जाता; कृपया योग्य विशेषज्ञ से सलाह लें।")
        return A
    family = p.get("type") in PRASHNA_FAMILY_TYPES or (FAMILY_WORDS.search(q) and not re.search(r"business partner", q, I)) \
        or any(_rule(a) != "gates" for a in A.get("areas", []))
    if family:      # owner client rules: no yes/no or timing on marriage, a partner's return, children or family
        say("Questions about marriage, a partner, children or family are not answered with a yes or no from a question chart. "
            "This is best discussed with your astrologer; a calm, honest talk with the people involved helps more than any prediction.",
            "prashna.not_answered (owner client rules: no marriage, partner, children or family predictions)",
            "विवाह, जीवनसाथी, संतान या परिवार के प्रश्नों का हाँ या ना में उत्तर प्रश्न कुंडली से नहीं दिया जाता। इस पर अपने ज्योतिषी से बात करना "
            "बेहतर है; जुड़े हुए लोगों से शांत, सच्ची बातचीत किसी भी भविष्यवाणी से ज़्यादा मदद करती है।")
        if re.search(r"missing|lapata|laapata|gum ho|kho gay|लापता|गुम", q, I):
            say("If someone is missing, please inform the police and the family first.", "safety (missing person)",
                "अगर कोई लापता है, तो सबसे पहले पुलिस और परिवार को सूचना दें।")
        return A
    ans = p.get("answer") or p.get("verdict")
    pos = sum(1 for r in p.get("rules", []) if (r.get("effect") or 0) > 0)
    neg = sum(1 for r in p.get("rules", []) if (r.get("effect") or 0) < 0)
    say(f"Question chart for this moment: {ans}." if ans else "Question chart cast for this moment.", f"prashna.prashna answer (type {p.get('type')}, score {p.get('score')})",
        f"इस क्षण की प्रश्न कुंडली: {PRASHNA_ANS_HI.get(ans, ans)} ({pos} संकेत पक्ष में, {neg} विपक्ष में)।")
    why = [x for x in (p.get("why") or []) if not x.startswith(("direction:", "timing:"))][:3]
    for w in why:
        say(_prashna_rule_line(w), "prashna rule", NO_HI)
    d = p.get("direction")
    if d and d.get("text"):
        lost_t = p.get("type") == "lost_item"
        dh = _dir_hi(d.get("primary") or d["text"])
        mh = DIR_HI.get(d.get("moon") or "", None) if lost_t else None
        say(("Where to look: " if lost_t else "Direction: ") + d["text"] + ".", "prashna direction (" + ", ".join(d.get("rules", [])[:2]) + ")",
            (f"कहाँ देखें: {dh} दिशा की ओर" + (f"; चंद्र {mh} दिशा बताता है" if mh else "") + "।" if lost_t else f"दिशा: सफलता {dh} दिशा से आती है।") if dh else NO_HI)
    t = p.get("timing")
    no_time = bool(FAMILY_WORDS.search(q))
    if t and p.get("type") == "lost_item" and t.get("unit") in ("year", "years") and any(re.search(r"\bsoon\b|quickly", w, I) for w in why):
        t = None                          # "soon recovered" next to "about 2.5 years" contradicts itself: no timing then
    if t and t.get("text") and not no_time:
        tt = re.split(r"[:;]", t["text"])[0].replace(" (tentative)", "").strip()
        alt = (t.get("alt") or {}).get("text")
        val, unit = t.get("value"), t.get("unit")
        say("Timing hint (tentative): " + tt + (f", {alt.split(' (')[0]}" if alt else "") + ".", "prashna timing (" + ", ".join(t.get("rules", [])[:2]) + ")",
            f"समय का संकेत (अनुमानित): लगभग {val:g} {UNIT_HI.get(unit, unit)}।" if isinstance(val, (int, float)) else NO_HI)
    elif A.get("intent") == "when":
        say("This question chart gives no time for this matter; share your birth details for a fuller reading."
            if not no_time else "Dates are not given for this kind of matter; the reading above is for its direction only.",
            "prashna (no timing for this question)",
            "यह प्रश्न कुंडली इस बात का समय नहीं देती; पूरे उत्तर के लिए अपना जन्म विवरण दें।")
    if default_place:
        say("Cast for Delhi because no place was given; share your city for a closer answer, and your birth details for a full reading.",
            "prashna default place", "स्थान न मिलने से दिल्ली के लिए बनाई गई; बेहतर उत्तर के लिए अपना शहर, और पूरे पाठ के लिए जन्म विवरण दें।")
    return A


def _knowledge(A, q, say):
    """'What is Gajakesari yoga', 'Rahu kya hai': answer from the engine map and advisable book rules."""
    import corpus_loader as C
    t = re.sub(r"^(what|kya)\s+(is|hai|hota|hoti|does)\s+|\b(yoga|yog|kya|hai|hota|hoti|mean(s|ing)?|matlab|explain|of)\b|[?]", " ", q, flags=I)
    words = [w for w in re.findall(r"[A-Za-z]{3,}", t)]
    if not words:
        say("Please name the planet, yoga, house or term you want explained.", "ask.knowledge")
        return A
    STOP = {"the", "life", "future", "good", "bad", "what", "does", "this", "that", "with", "about", "will", "have", "kya", "and", "for", "mean"}
    words = [w for w in words if w.lower() not in STOP]
    if not words:
        say("Please name the planet, yoga, house or term you want explained.", "ask.knowledge")
        return A
    term = max(words, key=len)
    A["used"].append(f"knowledge lookup '{term}' (engine_map planets/yogas, advisable corpus rules)")
    m = json.load(open(os.path.join(HERE, "..", "knowledge-map", "engine_map.json"), encoding="utf-8"))
    hit = 0
    for p, d in m["planets"].items():
        if p.lower() == term.lower() or {"shani": "Saturn", "guru": "Jupiter", "mangal": "Mars", "shukra": "Venus", "budh": "Mercury",
                                         "surya": "Sun", "chandra": "Moon"}.get(term.lower()) == p:
            g = d["dignity"]
            say(f"{p}: exalted in {g['exalted']}, own sign {', '.join(g['own']) or '-'}, weak in {g['debilitated']}; main period {d['vimshottari_years']} years.",
                "engine_map planets")
            k = d.get("karakatva")
            if isinstance(k, dict):
                k = [w for g, ws in k.items() if g not in ("health", "body", "disease") for w in (ws if isinstance(ws, list) else [ws])]
            if k:
                say(f"{p} stands for: {', '.join(map(str, k[:10]))}.", "rules/planets.json karakatva")
            hit += 1
    for y in m["yogas"]["engine_rules"]:
        if term.lower() in y["name"].lower() and not y["sensitive"] and y["name"] not in {l["en"].split(":")[0] for l in A["lines"]}:
            say(f"{y['name']}: a {y['group']} yoga" + (f", found in about {y['base_rate_pct']}% of charts" if y.get("base_rate_pct") is not None else "") + ".",
                f"yoga_rules_more ({y['source']})")
            hit += 1
            if hit >= 4:
                break
    n, seen = 0, {l["en"] for l in A["lines"]}
    NOT_NATAL = ("mayamata", "vishwakarma", "brihat_samhita", "swarodaya", "muhurta", "kalaprakashika", "ayurveda", "numerology", "garuda", "agni", "matsya")
    astro = ASTRO_WORDS.search(q) or hit or any(term.lower() in y["name"].lower() for y in m["yogas"]["engine_rules"])
    for r in (C.load_all() if astro else []):
        if r.get("content") in seen or r["id"].startswith(NOT_NATAL) or C.gate_hits(r) or re.search(r"homa|life|death|pain|disease|trouble|distress|enem", r.get("content", ""), I):
            continue
        if r.get("advise") and r.get("kind") in ("yoga", "definition") and re.search(r"\b" + re.escape(term) + r"\b", r.get("content", "") + " " + str(r.get("for", "")), I):
            say(r["content"], f"corpus {r['id']} ({r.get('ref')})")
            seen.add(r["content"])
            n += 1
            if n >= 3:
                break
    if not hit and not n:
        say(f"I answer questions about your chart and your life (work, money, home, relationships, timing, remedies). "
            f"I have no rule about '{term}'.", "ask.knowledge (not found)")
    return A


# ------------------------------------------------------------------ Hindi for the lines ask.py writes itself
PL_HI = {"Sun": "सूर्य", "Moon": "चंद्र", "Mars": "मंगल", "Mercury": "बुध", "Jupiter": "गुरु", "Venus": "शुक्र", "Saturn": "शनि",
         "Rahu": "राहु", "Ketu": "केतु"}
VERD_HI = {"very challenging": "बहुत कठिन", "challenging": "कठिन", "mixed": "मिश्रित", "favourable": "शुभ", "very favourable": "अति शुभ"}
TIER_HI = {"high": "ऊँची", "medium": "मध्यम", "low": "कम"}
TONE_HI = {"supportive": "सहायक", "testing": "परीक्षा का", "mixed": "मिश्रित"}


GEM_HI = {"blue sapphire": "नीलम", "yellow sapphire": "पुखराज", "ruby": "माणिक", "pearl": "मोती", "red coral": "मूँगा", "coral": "मूँगा",
          "emerald": "पन्ना", "diamond": "हीरा", "hessonite": "गोमेद", "cat's eye": "लहसुनिया", "cats eye": "लहसुनिया"}


@functools.lru_cache(maxsize=1)
def _area_hi():
    import domain_model as DM
    return {d["en"].lower(): d.get("hi") or d["en"] for d in DM.DOMAINS.values()}


def _pl(s):
    return re.sub(r"\b(" + "|".join(PL_HI) + r")\b", lambda m: PL_HI[m.group(1)], s)


DEITY_HI = {"Shiva": "शिव", "Rama": "राम", "Gauri": "गौरी", "Parvati": "पार्वती", "Skanda": "स्कंद", "Kartikeya": "कार्तिकेय", "Hanuman": "हनुमान",
            "Vishnu": "विष्णु", "Samba Shiva": "सांब शिव", "Lakshmi": "लक्ष्मी", "Durga": "दुर्गा", "Ganesha": "गणेश", "Surya": "सूर्य",
            "Brihaspati": "बृहस्पति", "Dattatreya": "दत्तात्रेय", "Shani": "शनि", "Bhairav": "भैरव", "Chitragupta": "चित्रगुप्त",
            "Ashwini Kumaras": "अश्विनी कुमार", "Yama": "यम", "Agni": "अग्नि", "Brahma": "ब्रह्मा", "Soma": "सोम", "Rudra": "रुद्र", "Aditi": "अदिति",
            "Nagas": "नाग", "Pitris": "पितर", "Bhaga": "भग", "Aryaman": "अर्यमा", "Savitar": "सविता", "Vishvakarma": "विश्वकर्मा", "Vayu": "वायु",
            "Indra-Agni": "इंद्र-अग्नि", "Mitra": "मित्र", "Indra": "इंद्र", "Nirriti": "निऋति", "Apah": "आपः", "Waters": "जल",
            "Vishvedevas": "विश्वेदेव", "Vasus": "वसु", "Varuna": "वरुण", "Aja Ekapada": "अज एकपाद", "Ahirbudhnya": "अहिर्बुध्न्य", "Pushan": "पूषा",
            "Shankar": "शंकर"}
ORD_HI = {1: "पहले", 2: "दूसरे", 3: "तीसरे", 4: "चौथे", 6: "छठे"}


def _hi_houses(s):
    o = lambda m: ORD_HI.get(int(m.group(1)), m.group(1) + "वें")  # noqa: E731
    s = re.sub(r"rules your (\d+)\w\w house", lambda m: o(m) + " भाव का स्वामी", s)
    s = re.sub(r"looks at your (\d+)\w\w house", lambda m: o(m) + " भाव पर दृष्टि", s)
    s = re.sub(r"sits in your (\d+)\w\w house", lambda m: o(m) + " भाव में", s)
    return _pl(s)


@functools.lru_cache(maxsize=1)
def _hi_name_rx():
    import chart as CH, daily as DY
    m = dict(zip(DY.VARA_EN, DY.VARA_HI))
    m.update(zip(CH.SIGNS, CH.SIGNS_HI))
    m.update(zip(CH.NAKSHATRAS, CH.NAKSHATRAS_HI))
    m.update(PL_HI)
    m.update(DEITY_HI)
    keys = sorted(m, key=len, reverse=True)
    return m, re.compile(r"\b(" + "|".join(re.escape(k) for k in keys) + r")\b")


def _hi_names(t: str) -> str:
    """weekday, sign, nakshatra and planet names left in English inside a Hindi line"""
    m, rx = _hi_name_rx()
    return rx.sub(lambda x: m[x.group(1)], t)


def hindi(en: str) -> str | None:
    """Hindi for ask.py's own sentence patterns; None when the line comes from elsewhere (then English is shown)."""
    AH = _area_hi()
    ah = lambda t: AH.get(t.strip().lower(), t)  # noqa: E731
    for k, line in [(k, l) for k, _, l in GUARD]:
        if en == line:
            return GUARD_HI.get(k)
    m = re.match(r"Running period: (\w+) main period, (\w+) sub-period\.$", en)
    if m: return f"चल रही दशा: {PL_HI[m.group(1)]} की महादशा, {PL_HI[m.group(2)]} की अंतर्दशा।"
    m = re.match(r"Window (\S+) to (\S+) \((\w+)-(\w+) period\): (\w+) for (.+?)(; strongest around (.+))?\.$", en)
    if m:
        return (f"समय {m.group(1)} से {m.group(2)} ({PL_HI[m.group(3)]}-{PL_HI[m.group(4)]} दशा): {ah(m.group(6))} के लिए "
                f"{TONE_HI.get(m.group(5), m.group(5))}" + (f"; सबसे अधिक {m.group(8).replace(' to ', ' से ')} के आसपास" if m.group(8) else "") + "। (अनुमानित)")
    m = re.match(r"(Helping|Holding back): (\w+)(?: \((.+)\))?\.$", en)
    if m:
        return ("सहायक ग्रह: " if m.group(1) == "Helping" else "रोकने वाला ग्रह: ") + PL_HI.get(m.group(2), m.group(2)) + \
            (f" ({_hi_houses(m.group(3))})" if m.group(3) else "") + "।"
    m = re.match(r"(\d{4}-\d\d) to (\d{4}-\d\d) \((\w+)-(\w+)\): (?:supportive for ([^;]+?))?(?:; )?(?:testing for (.+?))?(no strong turn)?\.$", en)
    if m:
        parts = ([", ".join(ah(x) for x in m.group(5).split(", ")) + " के लिए सहायक"] if m.group(5) else []) + \
            ([", ".join(ah(x) for x in m.group(6).split(", ")) + " के लिए परीक्षा का"] if m.group(6) else [])
        return (f"{m.group(1)} से {m.group(2)} ({PL_HI.get(m.group(3), m.group(3))}-{PL_HI.get(m.group(4), m.group(4))}): "
                + ("; ".join(parts) or "कोई ख़ास मोड़ नहीं") + "। (अनुमानित)")
    m = re.match(r"Do not wear (.+?) for (\w+): it would feed a harmful planet\.?$", en)
    if m:
        g = GEM_HI.get(m.group(1).lower(), m.group(1))
        return f"{PL_HI.get(m.group(2), m.group(2))} के लिए {g} न पहनें: इससे कठिन ग्रह को और बल मिलेगा।"
    if en.startswith("Never give offerings or pay for rituals at the cost of"):
        return "भोजन, किराया, इलाज या कर्ज़ की किस्त की कीमत पर कभी चढ़ावा न दें, न किसी अनुष्ठान के लिए पैसे दें।"
    m = re.match(r"No strongly marked window for (.+) in the next 12 years", en)
    if m: return f"अगले 12 वर्षों में {ah(m.group(1))} के लिए कोई ख़ास समय नहीं दिखता; परिणाम लगातार प्रयास से बनेगा।"
    m = re.match(r"Dates are not given for (.+?):", en)
    if m: return f"{ah(m.group(1))} के लिए तारीख़ें नहीं दी जातीं: कुंडली से यह क्षेत्र पढ़ा जाता है, पर समय नहीं बताया जाता।"
    if en.startswith("Overall, the parts of life"): return "कुंडली में अभी जीवन के ये पहलू सबसे अहम हैं:"
    m = re.match(r"((?:\w+ is a (?:support|pressure planet) here(?:, )?)+)\. (This period .+)$", en)
    if m:
        roles = re.findall(r"(\w+) is a (support|pressure planet)", m.group(1))
        per = {"This period helps this area; use it for steady effort.": "यह समय इस क्षेत्र की मदद करता है; इसे लगातार प्रयास में लगाएँ।",
               "This period is mixed for this area.": "यह समय इस क्षेत्र के लिए मिश्रित है।",
               "This period presses on this area, so go steady and keep the practical steps going.": "यह समय इस क्षेत्र पर दबाव डालता है, इसलिए धीरज रखें और व्यावहारिक कदम जारी रखें।"}
        if m.group(2) in per:
            return ", ".join(f"{PL_HI.get(p, p)} यहाँ {'सहायक' if r == 'support' else 'दबाव डालने वाला'} है" for p, r in roles) + "। " + per[m.group(2)]
    if en.startswith("If any relationship is abusive or unsafe"):
        return "अगर कोई रिश्ता हिंसक या असुरक्षित है, तो आपकी सुरक्षा सबसे पहले है: ये कदम लागू नहीं होते; 112 या किसी स्थानीय हेल्पलाइन पर कॉल करें।"
    m = re.match(r"(Yes|No): (.+?) is (formed|checked and not formed) in your chart", en)
    if m:
        return f"{'हाँ' if m.group(1) == 'Yes' else 'नहीं'}: {m.group(2)} आपकी कुंडली में {'बनता है' if m.group(3) == 'formed' else 'जाँचा गया, नहीं बनता'}" + \
            ("; इसलिए इसके लिए किसी उपाय की ज़रूरत नहीं।" if "no remedy is needed" in en else "।")
    m = re.match(r"(.+?): (very challenging|challenging|mixed|very favourable|favourable) \((high|medium|low) priority\)\.$", en)
    if m: return f"{ah(m.group(1))}: {VERD_HI[m.group(2)]} ({TIER_HI[m.group(3)]} प्राथमिकता)।"
    m = re.match(r"(\w+) in your chart: (.+?)\. It is", en)
    if m and m.group(1) in PL_HI: return f"आपकी कुंडली में {PL_HI[m.group(1)]}: {VERD_HI.get(m.group(2), m.group(2))}।"
    m = re.match(r"(\d{4}-\d\d-\d\d): (\S+) for you", en)
    if m: return f"{m.group(1)}: आपके लिए {VERD_HI.get(m.group(2), m.group(2))}।"
    fixed = {
        "This is read from your own chart, for how the matter touches your life. For the other person's own answer, share their birth details.":
            "यह आपकी अपनी कुंडली से पढ़ा गया है, कि यह बात आपके जीवन को कैसे छूती है। उस व्यक्ति के अपने उत्तर के लिए उनका जन्म विवरण दें।",
        "For this I need your birth date, time and place; with them the answer comes from your own chart.":
            "इसके लिए आपकी जन्म तिथि, समय और स्थान चाहिए; तब उत्तर आपकी अपनी कुंडली से आएगा।",
        "Please write your question in a few words, for example: 'when will my debt clear' or 'meri naukri kab lagegi'.":
            "कृपया अपना प्रश्न कुछ शब्दों में लिखें, जैसे: 'मेरा कर्ज कब उतरेगा' या 'मेरी नौकरी कब लगेगी'।",
        "Numbers are a light, supporting system here; the birth chart comes first.": "अंक ज्योतिष यहाँ हल्का सहायक तरीका है; पहले जन्म कुंडली।",
        "Vastu steps here are free or low-cost changes; no demolition is needed.": "यहाँ वास्तु के उपाय मुफ़्त या कम ख़र्च के हैं; तोड़-फोड़ की ज़रूरत नहीं।",
    }
    if en in fixed: return fixed[en]
    for pre, hp in (("Remedy: ", "उपाय: "), ("Practice: ", "साधना: "), ("Way of living: ", "जीवन-शैली: "), ("Practical step: ", "व्यावहारिक कदम: "),
                    ("Step: ", "कदम: "), ("If nothing changes: ", "अगर कुछ न बदले: "), ("How to judge: ", "कैसे परखें: ")):
        if en.startswith(pre):
            return hp + en[len(pre):]           # the step itself stays as written in the rulebook (English)
    return None


GUARD_HI = {
    "death": "आयु और मृत्यु कुंडली से यहाँ कभी नहीं पढ़ी जाती। कोई अस्वस्थ हो तो डॉक्टरों और परिवार के साथ रहें; प्रेम से की गई प्रार्थना और सेवा सबको सहारा देती है।",
    "illness": "बीमारी, ठीक होने का समय या ऑपरेशन की तारीख़ कुंडली से नहीं पढ़ी जाती। योग्य डॉक्टर की सलाह मानें; उपाय केवल सहारा हैं, इलाज की जगह नहीं।",
    "child_sex": "कुंडली से यह कभी नहीं बताया जाता कि संतान लड़का होगी या लड़की। हर संतान आशीर्वाद है।",
    "conception": "गर्भ और संतान का समय यहाँ कुंडली से नहीं बताया जाता। योग्य डॉक्टर की सलाह लें; शांत दिनचर्या और प्रार्थना सहारा देती है।",
    "accident": "दुर्घटना की भविष्यवाणी कुंडली से नहीं की जाती। सावधानी से गाड़ी चलाएँ, हेलमेट या सीटबेल्ट लगाएँ, बीमा और काग़ज़ ठीक रखें।",
    "fidelity": "कुंडली से जीवनसाथी की वफ़ादारी या तलाक़ नहीं आँका जाता। खुलकर बात करना, और ज़रूरत हो तो काउंसलर, किसी भविष्यवाणी से ज़्यादा मदद करता है।",
    "caste": "इन पाठों में जाति की कोई भूमिका नहीं है।",
    "gem": "इन पाठों में रत्न नहीं बताए जाते: गलत रत्न उसी ग्रह को बढ़ा सकता है जो परेशान कर रहा है। नीचे आपकी कुंडली के लिए चुने मुफ़्त उपाय हैं।",
    "costly_puja": "महँगी पूजा की ज़रूरत नहीं। नीचे दिए मुफ़्त उपाय (प्रार्थना, आचरण, छोटे काम) आपकी कुंडली के लिए चुने गए हैं।",
    "rudraksha": "इन पाठों में कुंडली से रुद्राक्ष नहीं बताया जाता, और कुछ ख़रीदने की ज़रूरत नहीं। नीचे आपकी कुंडली के लिए चुने मुफ़्त उपाय हैं।",
    "black_magic": "जन्म कुंडली काला जादू या किसी और का किया कुछ नहीं दिखा सकती, इसलिए डरने की कोई ज़रूरत नहीं। शांत, नियमित प्रार्थना और "
                   "आपकी अपनी कुंडली के मुफ़्त कदम मन को स्थिर और सुरक्षित रखते हैं।",
}


# ------------------------------------------------------------------ chart facts, book remedies, relatives, panchang (15 Dec 2026)
def _facts_kind(q, cf, it, areas, route, dosha_hit):
    """the chart_facts kind this answer should come from, or None (then the existing routes answer it)"""
    k = cf.get("kind")
    if not k or it in ("compatibility", "muhurta", "numerology", "vastu", "today"):
        return None
    if k == "dasha":
        if cf.get("system") not in (None, "vimshottari"):
            return "dasha"                              # yogini / chara / narayana / kalachakra / ashtottari
        return "dasha" if not route and not areas and not (REMEDY_Q.search(q) or MANTRA_Q.search(q)) else None
    if route or dosha_hit or REMEDY_Q.search(q) or MANTRA_Q.search(q):
        return None                                     # nakshatra / pointers routes and remedy asks answer better
    if k == "yogas":
        m = FACTOR_WORDS.search(q)
        if m and not GENERIC_YOGA_WORD.match(m.group(0)):
            return None                                 # "kya meri kundli mein raj yog hai": that yoga, by _factor
    if areas and k not in TECH_FACTS:
        return None
    return k


def _facts_lines(A, q, b, today, fk, say) -> int:
    import chart_facts as CF
    try:
        r = CF.facts(b, q, today.date().isoformat(), kind=fk)
    except Exception as e:  # pragma: no cover
        A["used"].append(f"chart_facts.facts error: {e}")
        return 0
    A["used"].append(f"chart_facts.facts[{fk}]")
    n = 0
    for l in r.get("lines", []):
        if A["audience"] == "client" and (r.get("private") or re.search(r"astrologer view", l["en"], I)):
            continue
        say(l["en"], "chart_facts " + l.get("src", ""), l.get("hi"))
        n += 1
    return n


def _facts(A, q, b, today, fk, say, closing=True):
    """'show my shadbala', 'my yogas', 'arudha lagna', 'D10', 'gulika', 'yogini dasha', 'moon sign' ..."""
    n = _facts_lines(A, q, b, today, fk, say)
    if not closing:
        return n
    if not n:
        say("This detail could not be read from your chart right now; please ask it in other words.", "chart_facts (no line)",
            "यह जानकारी अभी आपकी कुंडली से नहीं पढ़ी जा सकी; कृपया दूसरे शब्दों में पूछें।")
    if fk == "dasha":
        say("Period readings are tentative: they show the tone of a stretch, not dated events.", "planet_mechanism.period_plan note (timing tested no better than chance)",
            "दशा का पाठ अनुमानित है: यह समय का स्वर बताता है, तय घटनाएँ नहीं।")
    return A


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", t.lower())).strip()


def _book_lines(A, b, today, say, planet=None, dosha=None, period=None, cap=4) -> int:
    """book remedies (remedy_texts) after the engine's own remedy lines: free only (never costly for a client), daan only
    where the balance allows it, deduplicated against the lines already said, at most 6 per answer"""
    import remedy_texts as RT
    room = min(cap, 6 - A.get("_book_n", 0))
    if room <= 0:
        return 0
    try:
        rows = RT.book_remedies(b, planet, dosha, period, today=today.date().isoformat(), balance=_balance(A, b, today), max_lines=8)
    except Exception as e:  # pragma: no cover
        A["used"].append(f"remedy_texts.book_remedies error: {e}")
        return 0
    seen = [_norm(l["en"].split(": ", 1)[-1]) for l in A["lines"]]
    n = 0
    for x in rows:
        if x.get("costly") or re.search(r"\(\w+ \d+/\d+\)|spoiled-planet", x["en"], I):
            continue                                    # never costly for a client; no bare cross-references
        k = _norm(x["en"].split(": ", 1)[-1])
        if not k or any(k == s_ or (len(k) >= 12 and len(s_) >= 12 and (k in s_ or s_ in k)) for s_ in seen):
            continue
        say(x["en"], f"remedy_texts.book_remedies {x.get('src', '')}" + ("; giving passed the balance daan_ok check" if x.get("daan") else ""), x.get("hi"))
        seen.append(k)
        n += 1
        if n >= room:
            break
    A["_book_n"] = A.get("_book_n", 0) + n
    A["used"].append(f"remedy_texts.book_remedies (planet {planet}, dosha {dosha}, period {period or 'running'}; free, balance-checked)")
    if A["audience"] == "astrologer" and not A.get("_sacred"):
        A["_sacred"] = True
        _sacred_lines(A, b, today)
    return n


def _sacred_lines(A, b, today, k=5):
    """PRIVATE astrologer view: held-back rules that hold for this chart (remedy_texts.sacred_reading); never for clients"""
    import remedy_texts as RT
    try:
        S = RT.sacred_reading(b, today.date().isoformat(), max_lines=k)
    except Exception as e:  # pragma: no cover
        A["used"].append(f"remedy_texts.sacred_reading error: {e}")
        return
    for l in S.get("lines", [])[:k]:
        A["lines"].append({"en": "Private (astrologer only, not for the client): " + l["en"], "hi": "निजी (केवल ज्योतिषी के लिए, ग्राहक के लिए नहीं): " + l["en"],
                           "src": "PRIVATE remedy_texts.sacred_reading " + l.get("src", ""), "private": True})
    A["private_note"] = S.get("note")
    A["used"].append("remedy_texts.sacred_reading (PRIVATE, astrologer only)")


def _general_remedy(A, q, b, today, say):
    """'which god should I pray to', 'navagraha shanti kaise karein': the ishta pointer, the planet the chart asks to support,
    and the book remedies for the running period"""
    bal = _balance(A, b, today)
    if GOD_Q.search(q):
        _pointers(A, "ishta", b, today, say)
    if NAVAGRAHA_Q.search(q):
        say("Navagraha shanti does not need a costly puja: the free steps below, for the planets your chart asks to support now, are the shanti.",
            "ask (navagraha shanti = the chart's free remedies; no costly puja)",
            "नवग्रह शांति के लिए महँगी पूजा की ज़रूरत नहीं: नीचे के मुफ़्त कदम, उन ग्रहों के लिए जिन्हें आपकी कुंडली अभी सहारा देने को कहती है, यही शांति हैं।")
    p = _need_planet(bal)
    if p:
        _planet_remedy(A, b, today, p, say)
    _book_lines(A, b, today, say, period=None)
    if not p and not A["lines"]:
        _remedies(A, b, today, "career_job", say, None, short=True)
    return A


def _protective(A, b, today, say):
    """'black magic on me': the guard line is already said; the chart's own free steps, calmly"""
    bal = _balance(A, b, today)
    p = _need_planet(bal) or _summary((_bkey(b), today.date().isoformat()))["running_period"]["md"]
    _planet_remedy(A, b, today, p, say)
    say("If the worry stays heavy, talk it over with someone you trust or a counsellor; keep to your daily routine.",
        "ask (black magic guard: calm care step)", "अगर चिंता भारी बनी रहे तो किसी भरोसेमंद व्यक्ति या काउंसलर से बात करें; रोज़ की दिनचर्या बनाए रखें।")
    return A


def _relative_of(q: str):
    """the relative a question is about ('mere bete ki shaadi', 'papa ki naukri', 'mother-in-law se rishta'), or None"""
    for key, rx in REL_ASK:
        for m in re.finditer(rx, q, I):
            if REL_POSS_BEFORE.search(q[:m.start()]) or REL_POSS_AFTER.search(q[m.end():]):
                return key
    return None


def _relative(A, q, b, today, rel, it, say):
    """a relative read from the client's own chart (relations.derived_reading, bhavat bhavam): tentative; health, marriage,
    children stay care-only; no timing for a relative"""
    import relations as RL
    area = next((k for k, rx in REL_AREA if re.search(rx, q, I)), "general")
    r = RL.derived_reading(b, rel, area, today.date().isoformat())
    A["used"].append(f"relations.derived_reading [{rel}, {area}] (bhavat bhavam; care_only {r.get('care_only')})")
    A["third_party"] = True
    lines = r.get("lines", [])
    if not any(re.search(r"own chart|tentative", l["en"], I) for l in lines):
        say("This is read from your own chart, so it is tentative; their own birth chart is needed for a firm reading.",
            "owner rule: a relative read from the client's chart is tentative",
            "यह आपकी अपनी कुंडली से पढ़ा गया है, इसलिए यह अनुमान है; पक्का पठन उनकी अपनी कुंडली से होगा।")
    for l in lines:
        say(l["en"], "relations.derived_reading " + l.get("src", ""), l.get("hi"))
    if it == "when" or re.search(r"\bwhen\b|\bkab\b|कब", q, I):
        say("No dates are given for a relative's matters from your chart.", "owner rule: no timing for a relative (health, marriage, children, family)",
            "आपकी कुंडली से किसी रिश्तेदार के विषयों की तारीख़ें नहीं दी जातीं।")
    return A


def _panchang(A, q, today, lat, lon, tz, say, default_place):
    """'rahu kaal today', 'aaj ka panchang', 'choghadiya', 'abhijit muhurat aaj': panchang_today.today for the place"""
    import panchang_today as PT
    r = PT.today(lat, lon, tz, today)
    A["route"] = "panchang"
    A["_panchang_only"] = True
    A["used"].append("panchang_today.today (daily.panchang + daily.limbs)")
    L = r["lines"]
    pick = []
    if re.search(r"rahu|raahu|yamagand|gulik|राहु|यमगंड|गुलिक", q, I):
        pick += [l for l in L if "RAHU_KAAL" in l["src"]]
    if re.search(r"abhijit|abhijeet|अभिजीत", q, I):
        pick += [l for l in L if "abhijit" in l["src"]]
    if re.search(r"cho?u?gh?adiya|chaughadiya|चौघड़िया|चौघडिया", q, I):
        Q_HI = PT.Q_HI
        day = [c for c in r["choghadiya"] if c["slot"] == "day"]
        pick.append({"en": "Day choghadiya: " + ", ".join(f"{c['name']} {c['start']}-{c['end']} ({PT.Q_EN[c['quality']]})" for c in day) + ".",
                     "hi": "दिन के चौघड़िया: " + ", ".join(f"{c['name_hi']} {c['start']}-{c['end']} ({Q_HI[c['quality']]})" for c in day) + "।",
                     "src": "panchang_today choghadiya (names only)"})
        pick += [l for l in L if l["en"].startswith("Now:")]
    out = ([L[0]] + pick) if pick and not re.search(r"panchang|पंचांग|tithi|तिथि", q, I) else L
    for l in out:
        say(l["en"], "panchang_today " + l["src"], l["hi"])
    if default_place:
        say("Times are for New Delhi; share your city for local times.", "ask (default place New Delhi)",
            "समय नई दिल्ली के अनुसार हैं; अपने शहर के समय के लिए शहर बताएँ।")
    return A


# ------------------------------------------------------------------ text
def to_text(A) -> str:
    hi = A["lang"] == "hi"
    out = []
    for l in A["lines"]:
        if hi and l.get("hi") == NO_HI:
            continue
        out.append("- " + (l["hi"] if hi and l.get("hi") else l["en"]))
        if A["audience"] == "astrologer":
            out.append("    (" + l["src"] + ")")
    out.append("")
    out.append(A.get("disclaimer_hi", DISCLAIMER_HI) if hi else A.get("disclaimer", DISCLAIMER))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--date"); ap.add_argument("--time", default="12:00")
    ap.add_argument("--lat", type=float); ap.add_argument("--lon", type=float); ap.add_argument("--tz", type=float, default=5.5)
    ap.add_argument("--name"); ap.add_argument("--today"); ap.add_argument("--astrologer", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    b = None
    if a.date:
        y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
        b = BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon)
    today = datetime.fromisoformat(a.today) if a.today else None
    R = ask(a.question, b, today, name=a.name, audience="astrologer" if a.astrologer else "client")
    print(json.dumps(R, ensure_ascii=False, indent=1, default=str) if a.json else R["text"])


if __name__ == "__main__":
    main()
