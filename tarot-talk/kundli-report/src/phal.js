// ================= phal.js : "Kundli Phal", the direct, organised client report in English and Hindi =================
// Owner 9 Dec 2026: "like AstroSage: you are like this, this is happening, do this, don't do that; no repetition;
// one clear disclaimer". One chapter per topic, each fact said once. Remedies live under their planet and once more
// in a one-page summary. Safety lines that stay: no death, illness, accident, divorce or pregnancy prediction; health is
// care only; no gems, costly pujas or yantras advised; never borrow because of a period.
// Data: the same engine as every other part (chart, deep model K, plan decisions, remedy catalogue, numbers).
// Text: our own words. Hindi tables are written in Hindi, not machine translated.

const PH_HOUSE = {
  en: ["", "self", "money and speech", "courage and effort", "home and mother", "children and learning", "debts, rivals and daily work", "marriage and partners",
    "sudden changes", "luck and father", "career", "income and gains", "expenses and foreign lands"],
  hi: ["", "स्वयं", "धन और वाणी", "पराक्रम", "घर और माता", "संतान और विद्या", "कर्ज़, शत्रु और रोज़ का काम", "विवाह और साझेदारी", "अचानक बदलाव", "भाग्य और पिता",
    "करियर", "आय और लाभ", "खर्च और विदेश"] };
const HI_ORD = ["", "पहले", "दूसरे", "तीसरे", "चौथे", "पाँचवें", "छठे", "सातवें", "आठवें", "नौवें", "दसवें", "ग्यारहवें", "बारहवें"];
const HI_ORD_D = ["", "पहला", "दूसरा", "तीसरा", "चौथा", "पाँचवाँ", "छठा", "सातवाँ", "आठवाँ", "नौवाँ", "दसवाँ", "ग्यारहवाँ", "बारहवाँ"];
const HI_MONTH = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"];

const PH_LAGNA_HI = [
  "आप तेज़, साहसी और सीधे इंसान हैं। काम जल्दी शुरू करते हैं और आगे रहकर चलना पसंद करते हैं। पैसा आपकी अपनी मेहनत और पहल से आता है, पर जल्दबाज़ी में जल्दी खर्च भी होता है। अपना काम, सेल्स, प्रॉपर्टी, खेल या तकनीकी काम आपके लिए अच्छे हैं। गुस्से और जल्दबाज़ी में फ़ैसले न लें।",
  "आप धैर्यवान, स्थिर और व्यावहारिक हैं; अच्छी चीज़ों और आराम की कद्र करते हैं। धीरे बनाते हैं और जो बनाते हैं उसे संभालकर रखते हैं। बचत और सामान के व्यापार से पैसा बढ़ता है। फ़ाइनेंस, खाना, फ़ैशन, डिज़ाइन या ज़मीन का काम आपको जमता है। ज़िद और आराम पर ज़्यादा खर्च से बचें।",
  "आपका दिमाग तेज़ है, बातचीत में माहिर हैं और हर चीज़ जानना चाहते हैं। जल्दी सीखते हैं और कई काम एक साथ संभालते हैं। पैसा बातचीत, व्यापार, संपर्क और अंकों या शब्दों के हुनर से आता है। सेल्स, मीडिया, पढ़ाना, लेखन या आईटी आपके लिए अच्छे हैं। मेहनत बिखरने न दें और एक साथ बहुत सौदे न करें।",
  "आप परवाह करने वाले, भावुक और परिवार से जुड़े इंसान हैं। लोगों का मूड जल्दी समझ लेते हैं। सेवा, प्रॉपर्टी, खाने या देखभाल से जुड़े काम से पैसा बढ़ता है। मूड के हिसाब से खर्च न करें और दूसरों की चिंता अपने सिर न लें।",
  "आप आत्मविश्वासी, उदार और स्वाभिमानी हैं; आपमें स्वाभाविक अधिकार है। आप अपने काम के लिए सम्मान चाहते हैं। नेतृत्व, सरकारी संपर्क, मैनेजमेंट या अपने नाम के व्यापार से पैसा आता है। अहं के टकराव और दिखावे के खर्च से बचें।",
  "आप सावधान, बारीकी से सोचने वाले और सेवा-भाव वाले हैं। जो दूसरों से छूट जाता है, वो आप पकड़ लेते हैं। हुनर, हिसाब-किताब, सेवा, व्यापार और योजना से पैसा आता है। ज़्यादा सोचने, चिंता और खुद की ज़्यादा आलोचना से बचें।",
  "आप संतुलित, आकर्षक और न्यायप्रिय हैं; साझेदारी में सबसे अच्छा काम करते हैं। आप मेल-जोल और अच्छी पसंद (सुरुचि) की कद्र करते हैं। साझेदारी, व्यापार, डिज़ाइन, फ़ैशन, कानून या समझदारी से बात करने वाले काम से पैसा आता है। फ़ैसले टालने, आराम पर खर्च और शांति के लिए हर बात पर हाँ कहने से बचें।",
  "आप गहरे, निजी और दृढ़ इंसान हैं। किसी बात की जड़ तक जाते हैं और हार नहीं मानते। रिसर्च, बीमा, मेडिकल, इंजीनियरिंग या दूसरों का पैसा सही संभालने से पैसा आता है। शक, राज़ रखने और मन में बात रखने से बचें।",
  "आप खुले, आशावादी और सिद्धांतों वाले हैं; स्वभाव से शिक्षक। आज़ादी और मतलब वाली ज़िंदगी चाहते हैं। पढ़ाना, सलाह, कानून, यात्रा, धर्म या दूर के व्यापार से पैसा आता है। ज़्यादा वादे करने और भरोसे पर जोखिम लेने से बचें।",
  "आप अनुशासित, व्यावहारिक और महत्वाकांक्षी हैं। मेहनत से धीरे-धीरे पर पक्का ऊपर उठते हैं। संगठन, लंबे काम, सरकार, उत्पादन या ज़मीन से पैसा आता है। अड़ियलपन और हर बोझ अकेले उठाने से बचें।",
  "आप स्वतंत्र, नए विचारों वाले और सबके साथ निष्पक्ष हैं। अलग सोचते हैं और समाज की परवाह करते हैं। नेटवर्क, टेक्नोलॉजी, विज्ञान या बहुत लोगों की सेवा वाले काम से पैसा आता है। दूरी बना लेने और अपने विचारों पर ज़िद से बचें।",
  "आप दयालु, कल्पनाशील और आध्यात्मिक हैं; दिल नरम है। गहराई से महसूस करते हैं और आसानी से मदद करते हैं। सेवा, रचनात्मक काम, पढ़ाने, उपचार या विदेश से पैसा आता है। ज़्यादा भरोसे, उधार देने और कठिन फ़ैसले टालने से बचें।" ];
const PH_LAGNA_EN = [
  "You are quick, brave and direct. You start things fast and like to lead. Money comes through your own drive; it also goes fast when you act in a hurry. Your own venture, sales, property, sport or technical work suit you. Do not decide in anger or haste.",
  "You are steady, patient and practical, with an eye for quality and comfort. You build slowly and keep what you build. Money grows through saving and trade in goods. Finance, food, fashion, design or land suit you. Avoid stubbornness and comfort spending.",
  "You are quick-minded, talkative and curious. You learn fast and juggle many things. Money comes through communication, trade, contacts and skill with numbers or words. Sales, media, teaching, writing or IT suit you. Do not scatter your effort over too many deals.",
  "You are caring, sensitive and close to family. You read people's moods well. Money grows through service, property, food or work that looks after people. Do not spend by mood or carry everyone's worries.",
  "You are confident, generous and proud, with natural authority. You want respect for your own work. Money comes through leadership, government links, management or your own name in business. Avoid ego clashes and spending for show.",
  "You are careful, analytical and service-minded. You notice details others miss. Money comes through skill, accounts, service, trade and planning. Avoid over-thinking, worry and being hard on yourself.",
  "You are balanced, charming and fair, and at your best in partnership. You value harmony and good taste. Money comes through partnerships, trade, design, fashion, law or work that needs tact. Avoid putting off decisions, comfort spending and saying yes only to keep the peace.",
  "You are intense, private and determined. You go deep and do not give up. Money comes through research, insurance, medicine, engineering or handling other people's money well. Avoid suspicion, secrecy and grudges.",
  "You are open, optimistic and principled, a natural teacher. You want freedom and meaning. Money comes through teaching, advice, law, travel, religion or trade over distances. Avoid over-promising and risks taken on faith.",
  "You are disciplined, practical and ambitious. You rise slowly and surely through hard work. Money comes through organisation, long-term work, government, manufacturing or land. Avoid rigidity and carrying every load alone.",
  "You are independent, inventive and fair to all. You think differently and care about society. Money comes through networks, technology, science or work that serves many people. Avoid cutting yourself off and stubborn ideas.",
  "You are kind, imaginative and spiritual, with a soft heart. You feel deeply and help easily. Money comes through service, creative work, teaching, healing or foreign links. Avoid trusting too easily, lending and putting off hard decisions." ];
const PH_MOON_HI = [
  "आपका मन तेज़ और बेचैन है; भावनाएँ जल्दी भड़कती हैं और जल्दी शांत भी हो जाती हैं। काम करने से मन हल्का होता है।",
  "आपका मन शांत और स्थिर है (चंद्रमा यहाँ उच्च का होता है)। आप सुरक्षा और आराम चाहते हैं; भावनाएँ धीरे बदलती हैं।",
  "आपका मन जिज्ञासु और व्यस्त है; बातचीत और बदलाव चाहिए। बातें लिख लेने से बेचैनी कम होती है।",
  "आपका मन भावुक और देखभाल करने वाला है (चंद्रमा अपनी राशि में)। घर और माँ से गहरा जुड़ाव है।",
  "आपका मन स्वाभिमानी और उदार है; आपको सराहना चाहिए। अहं को ठेस सबसे ज़्यादा दुख देती है।",
  "आपका मन विश्लेषण करने वाला और व्यवस्थित है। ज़्यादा सोचने से चिंता होती है; काम में लगे रहने से मन शांत रहता है।",
  "आपका मन संतुलन और मेल चाहता है। झगड़े से आप जल्दी परेशान होते हैं।",
  "आपका मन गहरा है और भावनाएँ तेज़ हैं, जिन्हें आप अंदर रखते हैं (चंद्रमा यहाँ नीच का होता है)। भरोसा धीरे बनता है।",
  "आपका मन आशावादी है; उसे मतलब और आज़ादी चाहिए। आस्था और सीखने से मन अच्छा रहता है।",
  "आपका मन व्यावहारिक और ज़िम्मेदार है; आप भावनाएँ रोककर रखते हैं और जल्दी ज़िम्मेदारी उठाते हैं।",
  "आपका मन स्वतंत्र और विचारशील है; आपको अपनी जगह चाहिए।",
  "आपका मन संवेदनशील और कल्पनाशील है; दूसरों का मूड आप अपने अंदर ले लेते हैं। शांत समय से ताकत लौटती है।" ];
const PH_MOON_EN = [
  "Your mind is quick and restless; feelings flare and pass fast. Action makes you feel better.",
  "Your mind is calm and steady (the Moon is exalted here). You want security and comfort; feelings change slowly.",
  "Your mind is curious and busy; you need talk and variety. Writing things down eases restlessness.",
  "Your mind is caring and emotional (the Moon is in its own sign). You are deeply tied to home and mother.",
  "Your mind is proud and warm; you need to be appreciated. Hurt pride upsets you most.",
  "Your mind is analytical and orderly. Over-thinking brings worry; useful work calms you.",
  "Your mind seeks balance and harmony. Conflict upsets you quickly.",
  "Your mind is deep and your feelings are strong, kept inside (the Moon is debilitated here). Trust builds slowly.",
  "Your mind is optimistic and needs meaning and freedom. Faith and learning lift your mood.",
  "Your mind is practical and dutiful; you hold feelings back and take on responsibility early.",
  "Your mind is independent and thoughtful; you need your own space.",
  "Your mind is sensitive and imaginative; you absorb others' moods. Quiet time restores you." ];
const PH_NAK_HI = ["जल्दी काम करने और जल्दी मदद करने वाले; उपचार और पहल की ऊर्जा", "दृढ़ इच्छाशक्ति, ज़िम्मेदार, भारी बोझ उठाने वाले", "तेज़ और सीधे; समस्या को काटकर हल करने की ताकत",
  "रचनात्मक और आकर्षक; सुंदरता और आराम पसंद", "कोमल और जिज्ञासु; हमेशा कुछ बेहतर की खोज में", "गहरे बदलाव वाले; साफ़ होने से पहले तूफ़ान आता है", "दयालु और आशावान; गिरकर फिर उठ खड़े होने वाले",
  "पोषण करने वाले और कर्तव्यनिष्ठ; रक्षक और सलाहकार", "गहरे, चतुर और समझाने में माहिर; अंतर्ज्ञान तेज़", "परिवार और जड़ों पर गर्व; परंपरा और अधिकार का भाव", "गर्मजोशी वाले, आनंद पसंद और रचनात्मक",
  "वफ़ादार, उदार; साझेदारी और दोस्ती में भरोसेमंद", "हाथ के हुनर वाले, व्यावहारिक और साधन संपन्न", "कलात्मक; सुंदर चीज़ें बनाना पसंद", "हवा की तरह स्वतंत्र और लचीले; व्यापार और यात्रा में अच्छे",
  "लक्ष्य पर टिके; कदम-दर-कदम मंज़िल पाने वाले", "समर्पित और मित्रवत; सहयोग से सफलता", "रक्षक और बड़े जैसा व्यवहार; मुश्किल में कमान संभालने वाले", "चीज़ों की जड़ तक जाने वाले; पुराना तोड़कर नया बनाने वाले",
  "अजेय जोश और विश्वास वाले; प्रभावशाली", "स्थिर और सिद्धांतवादी; धैर्य से पक्की जीत", "अच्छे श्रोता और सीखने वाले; ज्ञान और संपर्क से लाभ", "लयबद्ध और समृद्ध; समूह में अच्छे",
  "उपचार करने वाले और निजी; जो समस्या दूसरे छोड़ दें उसे हल करने वाले", "गहन और आदर्शवादी; किसी उद्देश्य के लिए मज़बूत इच्छाशक्ति", "शांत, समझदार और गहरे; तूफ़ान में स्थिर", "कोमल और पोषण करने वाले; दूसरों को सुरक्षित पार लगाने वाले" ];
// planet in house, Hindi (the English is PIH in data.js; same meanings, our own words)
const PH_PIH_HI = {
  Sun: ["मज़बूत आत्मविश्वास और नेतृत्व; अपने काम के लिए पहचान चाहते हैं", "परिवार और वाणी पर गर्व; पैसा अधिकार या पिता की ओर से जुड़ा", "मेहनत और बातचीत में साहसी; अपनी पहल से आगे बढ़ते हैं", "घर और जड़ों से लगाव; प्रॉपर्टी और मन की शांति अहम",
    "रचनात्मक और आत्मविश्वासी बुद्धि; संतान, विद्या और सलाह पर गर्व", "लगातार मेहनत से प्रतिस्पर्धा और मुश्किलें जीतते हैं", "साथी से पहचान जुड़ी; मंच बाँटना सीखें", "छिपी बातों, रिसर्च और गहरे बदलाव की ओर झुकाव; ज़िंदगी निजी रखते हैं",
    "सिद्धांत, पिता और गुरु राह दिखाते हैं; सही आचरण से सम्मान बढ़ता है", "यहाँ सबसे ताकतवर; करियर, अधिकार और सार्वजनिक भूमिका उभरती है", "प्रभावशाली लोगों और बड़ों से लाभ; लंबे लक्ष्य पूरे होते हैं", "पर्दे के पीछे काम; विदेश, एकांत और भीतर की साधना बुलाती है"],
  Moon: ["संवेदनशील स्वभाव; मूड चेहरे पर दिखता है; दूसरों की परवाह", "परिवार, खाने और बचत से सुकून; नरम और असरदार वाणी", "बेचैन, जिज्ञासु मन; छोटी यात्राएँ बहुत; भाई-बहनों से नज़दीकी", "यहाँ सबसे ताकतवर; माँ, घर और सुख से गहरा जुड़ाव",
    "भावुक, रचनात्मक मन; संतान, प्रेम और पढ़ाई का शौक", "मन सेवा और दिनचर्या से चलता है; चिंता और आदतों पर ध्यान रखें", "साथी से भावनात्मक सुरक्षा चाहते हैं; लोग पसंद करते हैं", "गहरी, निजी भावनाएँ; तेज़ अंतर्ज्ञान और रहस्यमय बातों में रुचि",
    "आस्था, यात्रा और गुरु मन को आकार देते हैं; माँ जैसी स्त्रियों से भाग्य", "सार्वजनिक जीवन और बदलती भूमिकाएँ; लोगों की सेवा वाला काम", "बहुत दोस्त और इच्छाएँ; लोगों से लाभ", "भीतर की दुनिया गहरी; शांत समय, नींद और एकांत चाहिए; विदेश से जुड़ाव"],
  Mars: ["ऊर्जावान, सीधे और तुरंत काम करने वाले", "तीखी, साफ़ बोली; मेहनत से कमाते हैं; परिवार में शब्द नरम रखें", "साहस और हुनर अपने सबसे अच्छे रूप में; हाथ का काम; भाई-बहनों के प्रति वफ़ादार", "ऊर्जा घर, ज़मीन और गाड़ियों में लगती है; घर में शांति रखें",
    "प्रतिस्पर्धी दिमाग; खेल, रणनीति और साहसी विचार", "विजेता का स्थान; मेहनत से शत्रु, कर्ज़ और रुकावटें जीतते हैं", "जोशीली साझेदारी; ऐसा साथी चुनें जो आपकी रफ़्तार से चले", "संकट और रिसर्च में दम; साझे पैसे और जोखिम में सावधानी",
    "विश्वास के लिए लड़ते हैं; सक्रिय यात्राएँ; ऊर्जावान गुरु", "यहाँ सबसे ताकतवर; महत्वाकांक्षा, कमान और काम से बना करियर", "लाभ की तेज़ चाह; साहसी कदम और साथियों से लक्ष्य पूरे", "ऊर्जा एकांत या दूर की जगहों पर खर्च होती है; खर्च और आराम की योजना बनाएँ"],
  Mercury: ["यहाँ सबसे ताकतवर; तेज़ बुद्धि और स्वाभाविक वक्ता", "शब्दों और अंकों में हुनर; वाणी, व्यापार या हिसाब से कमाई", "लेखक, संदेशवाहक, मार्केटर; करके सीखते हैं", "सोचने वाला घर; घर में पढ़ाई; प्रॉपर्टी के कागज़",
    "तेज़ बुद्धि; सलाह, पढ़ाना, मंत्र और रचनात्मकता", "विश्लेषण से समस्या हल करने वाले; बारीक काम, ऑडिट और सेवा में अच्छे", "साथी दोस्त जैसा जिससे बात हो सके; बातचीत से व्यापार", "रिसर्च वाला दिमाग; डेटा, फ़ाइनेंस और गूढ़ विषयों में रुचि",
    "दर्शन और कानून के विद्यार्थी; गुरु और यात्रा से सीखते हैं", "बातचीत, व्यापार, विश्लेषण या टेक्नोलॉजी से करियर", "नेटवर्क, व्यापार और विचारों से लाभ", "कल्पनाशील, निजी सोच; विदेशी भाषाएँ; बातें लिखकर रखें"],
  Jupiter: ["यहाँ सबसे ताकतवर; समझदार, उदार और रक्षा करने वाला व्यक्तित्व", "परिवार, वाणी और बचत पर आशीर्वाद; मूल्यों से धन", "लेखन, पढ़ाने और भाई-बहनों से मार्गदर्शन; मेहनत में फ़ोकस चाहिए", "घर में शांति और विद्या का सम्मान; उम्र के साथ सुख बढ़ता है",
    "सबसे अच्छे स्थानों में से एक; बुद्धि, संतान, मंत्र और अच्छी सलाह", "सेवा-भाव; दूसरों की समस्या हल करते हैं; ज़रूरत से ज़्यादा ज़िम्मेदारी और ढीले उधार से बचें", "समझदार, साथ देने वाला जीवनसाथी; विवाह और ईमानदार सौदों से बढ़त", "अचानक बदलाव में रक्षा; गहरी पढ़ाई में रुचि",
    "अपना स्वाभाविक घर; आस्था, गुरु, पिता और भाग्य उभरते हैं", "करियर में ईमानदार और सम्मानित; पढ़ाने, सलाह देने वाली भूमिकाएँ", "उदार लाभ; मददगार बड़े और दोस्त; समय के साथ इच्छाएँ पूरी", "स्वभाव से आध्यात्मिक; दान, तीर्थ, विदेश और भीतर का विकास"],
  Venus: ["आकर्षक, कलात्मक और मधुर व्यवहार; मेल-जोल की कद्र", "मीठी वाणी; अच्छा खाना और अच्छी चीज़ें पसंद; परिवार में सुख", "कला, मीडिया और डिज़ाइन में हुनर; भाई-बहनों और दोस्तों से स्नेह", "यहाँ सबसे ताकतवर; सुंदर घर, गाड़ी और सुख-सुविधा",
    "रोमांटिक, रचनात्मक मन; संगीत, सिनेमा और बच्चों से प्रेम", "प्यार सेवा से दिखाते हैं; आदतों और काम की जगह के रिश्तों में संतुलन रखें", "अपना स्वाभाविक स्थान; साझेदारी, विवाह और सुंदरता केंद्र में", "गहरे, निजी रिश्ते; जीवनसाथी से लाभ",
    "कला और अच्छे गुरुओं से भाग्य; यात्रा का शौक", "सुंदरता, कला, लग्ज़री, होटल या लोगों से जुड़े काम में करियर", "कला और सामाजिक दायरे से लाभ; सुख पूरे होते हैं", "निजी सुख, आराम और विदेश यात्रा"],
  Saturn: ["गंभीर, ज़िम्मेदार; देर से खिलने वाले; अनुशासन व्यक्तित्व बनाता है", "पैसे और शब्दों में सावधान; बचत धीरे बनती है; परिवार के प्रति कर्तव्य", "धैर्य और लगन; समय के साथ हुनर पकता है", "घर में ज़िम्मेदारी; पुरानी प्रॉपर्टी; तय दिनचर्या से शांति",
    "व्यवस्थित दिमाग; धीमी पर गहरी पढ़ाई; संतान के मामलों में धैर्य", "मज़बूत स्थान; लगातार मेहनत से शत्रु और समस्याओं को पीछे छोड़ते हैं", "यहाँ सबसे ताकतवर; धैर्य के बाद परिपक्व, लंबी साझेदारी", "सहनशक्ति और गहराई; रिसर्च; धीमा पर टिकाऊ बदलाव",
    "कर्तव्य से बनी आस्था; मेहनत के बाद भाग्य उठता है", "ईंट-ईंट जोड़कर बना करियर; अनुशासन और समय से अधिकार", "इनाम का स्थान; धीमे पर पक्के लाभ; वफ़ादार बड़े दोस्त", "एकांत, सेवा और विदेश; खर्च और नींद की योजना बनाएँ"],
  Rahu: ["अलग, महत्वाकांक्षी और आकर्षक; भीड़ से अलग दिखना चाहते हैं", "धन की बड़ी भूख; परिवार में अलग तरह का मेल; बोली में सच्चाई रखें", "साहसी, जोखिम लेने वाले, मीडिया की समझ रखने वाले; बातचीत और टेक्नोलॉजी में कामयाब", "घर को लेकर बेचैनी; प्रॉपर्टी और सुख में आधुनिक या विदेशी असर",
    "नए विचारों और सट्टे वाला दिमाग; पढ़ाई में अलग राह", "मज़बूत स्थान; शत्रुओं को हराने और उलझी समस्याएँ सुलझाने में चतुर", "अलग तरह की साझेदारी; व्यापारिक सौदों की ओर खिंचाव", "रहस्य, गूढ़ विद्या और अचानक लाभ में रुचि; पैसे के मामले साफ़ रखें",
    "परंपरा पर सवाल; विदेशी गुरु और लंबी यात्राएँ", "दुनियावी महत्वाकांक्षा; टेक्नोलॉजी, राजनीति या बड़ी पहुँच से उठान", "इनाम का स्थान; नेटवर्क और नए क्षेत्रों से लाभ", "विदेश, सपने और छिपे खर्च; अंदर आध्यात्मिक भूख"],
  Ketu: ["अलग-थलग, अंतर्ज्ञानी और निजी; खोजी स्वभाव", "कम बोलने वाले, सादी ज़रूरतें; पारिवारिक धन से कम लगाव", "शांत साहस, अंतर्ज्ञान वाले हुनर; अकेले अच्छा काम करते हैं", "घर के सुख से भीतर की दूरी; शांति भीतर खोजते हैं",
    "अंतर्ज्ञानी मन; मंत्र और विरासत के हुनर; पढ़ाई में अलग राह", "मज़बूत स्थान; चुपचाप शत्रुओं और पुरानी समस्याओं पर जीत", "शांत, कम नाटक वाला रिश्ता चाहते हैं; साथी को ध्यान और जगह दें", "स्वाभाविक रिसर्च और गूढ़ समझ; गहरा अंतर्ज्ञान",
    "कर्मकांड से ज़्यादा भीतर की आस्था; तीर्थयात्री जैसा दिल", "अलग या आध्यात्मिक अंदाज़ वाला काम; तकनीकी या उपचार का हुनर", "इनाम का स्थान; बिना पीछे भागे लाभ; कम पर सच्चे दोस्त", "अपना स्वाभाविक स्थान; ध्यान और छोड़ देना"] };

// per planet: what it signifies, prayer, day, things given in daan, gem, conduct, the side to watch and its good side
const PHX = {
  Sun: { k: ["self, father, authority", "आत्मा, पिता, अधिकार"], pr: ["water to the rising Sun (Surya arghya) or Aditya Hridayam", "उगते सूर्य को जल (अर्घ्य) या आदित्य हृदय स्तोत्र"], d: ["Sunday", "रविवार"],
    dn: ["wheat, jaggery, copper, red or saffron cloth", "गेहूँ, गुड़, ताँबा, लाल या केसरिया कपड़ा"], gem: ["ruby (manik)", "माणिक"], c: ["Respect your father and seniors, and keep your word.", "पिता और बड़ों का सम्मान करें और अपनी बात पर टिके रहें।"],
    sh: ["ego and the need for approval", "अहं और दूसरों की मंज़ूरी की चाह"], g: ["clarity and self-respect", "स्पष्टता और आत्मसम्मान"], v: ["Keep the East side of the home open and bright.", "घर का पूर्व हिस्सा खुला और रोशन रखें।"] },
  Moon: { k: ["mind, mother, peace", "मन, माता, शांति"], pr: ["water on a Shivling, Om Namah Shivaya", "शिवलिंग पर जल, ॐ नमः शिवाय"], d: ["Monday", "सोमवार"],
    dn: ["white things: milk, rice, silver, white cloth", "सफ़ेद चीज़ें: दूध, चावल, चाँदी, सफ़ेद कपड़ा"], gem: ["pearl (moti)", "मोती"], c: ["Keep fixed times for sleep and meals, and spend time with your mother.", "सोने और खाने का समय तय रखें और माँ के साथ समय बिताएँ।"],
    sh: ["moods and worry", "मूड और चिंता"], g: ["calm and care", "शांति और अपनापन"], v: ["Keep the North-West tidy and fix leaking taps.", "उत्तर-पश्चिम साफ़ रखें और टपकते नल ठीक करवाएँ।"] },
  Mars: { k: ["energy, siblings, land", "ऊर्जा, भाई-बहन, ज़मीन"], pr: ["Hanuman Chalisa", "हनुमान चालीसा"], d: ["Tuesday", "मंगलवार"],
    dn: ["red lentils (masoor), jaggery, red cloth", "मसूर दाल, गुड़, लाल कपड़ा"], gem: ["red coral (moonga)", "मूंगा"], c: ["Raise a problem within a day, calmly, and stand by your siblings.", "कोई भी बात एक दिन के अंदर शांति से कहें और भाई-बहनों का साथ दें।"],
    sh: ["anger and haste", "गुस्से और जल्दबाज़ी"], g: ["courage and energy", "साहस और ऊर्जा"], v: ["Keep the South wall solid and the stove clean.", "दक्षिण की दीवार मज़बूत और चूल्हा साफ़ रखें।"] },
  Mercury: { k: ["speech, trade, intellect", "वाणी, व्यापार, बुद्धि"], pr: ["Ganesha prayer", "गणेश जी की पूजा"], d: ["Wednesday", "बुधवार"],
    dn: ["green moong, green cloth", "हरी मूंग, हरा कपड़ा"], gem: ["emerald (panna)", "पन्ना"], c: ["Keep every account in writing and verify every payment request.", "हर हिसाब लिखकर रखें और हर पेमेंट की माँग की जाँच करें।"],
    sh: ["nervousness and a scattered mind", "घबराहट और बिखरे मन"], g: ["sharp thinking and skill with numbers", "तेज़ सोच और हिसाब के हुनर"], v: ["Keep the North free of clutter, with a tidy cash place.", "उत्तर दिशा साफ़ रखें और पैसे रखने की जगह व्यवस्थित रखें।"] },
  Jupiter: { k: ["wisdom, children, teachers", "ज्ञान, संतान, गुरु"], pr: ["Vishnu or Guru prayer", "विष्णु जी या गुरु की पूजा"], d: ["Thursday", "गुरुवार"],
    dn: ["chana dal, turmeric, yellow cloth", "चने की दाल, हल्दी, पीला कपड़ा"], gem: ["yellow sapphire (pukhraj)", "पुखराज"], c: ["Respect teachers and elders, and never guarantee a loan for anyone.", "गुरुजनों और बड़ों का सम्मान करें और किसी के कर्ज़ की गारंटी कभी न लें।"],
    sh: ["over-confidence and excess", "ज़रूरत से ज़्यादा भरोसे और अति"], g: ["wisdom and generosity", "समझ और उदारता"], v: ["Keep the North-East clean and light, with no dustbin there.", "उत्तर-पूर्व साफ़ और हल्का रखें; वहाँ कूड़ेदान न रखें।"] },
  Venus: { k: ["marriage, comforts, art", "विवाह, सुख-सुविधा, कला"], pr: ["Lakshmi prayer (Sri Suktam)", "लक्ष्मी जी की पूजा (श्री सूक्त)"], d: ["Friday", "शुक्रवार"],
    dn: ["curd, ghee, white sweets, white cloth, perfume", "दही, घी, सफ़ेद मिठाई, सफ़ेद कपड़ा, इत्र"], gem: ["diamond or opal", "हीरा या ओपल"], c: ["Appreciate your spouse every day, and keep a fixed budget for comforts.", "रोज़ जीवनसाथी की तारीफ़ करें और आराम पर खर्च की तय सीमा रखें।"],
    sh: ["indulgence and comfort spending", "भोग-विलास और आराम पर फ़िज़ूलखर्च"], g: ["charm and harmony", "आकर्षण और सौहार्द"], v: ["Keep the South-East kitchen clean and the bedroom tidy.", "दक्षिण-पूर्व की रसोई साफ़ और सोने का कमरा व्यवस्थित रखें।"] },
  Saturn: { k: ["work, discipline, patience", "कर्म, अनुशासन, धैर्य"], pr: ["Hanuman Chalisa or Shani stotra", "हनुमान चालीसा या शनि स्तोत्र"], d: ["Saturday", "शनिवार"],
    dn: ["black sesame, mustard oil, black urad, iron, black cloth", "काले तिल, सरसों का तेल, काली उड़द, लोहा, काला कपड़ा"], gem: ["blue sapphire (neelam)", "नीलम"], c: ["Be on time, pay every instalment on a fixed date, and help workers.", "समय के पाबंद रहें, हर किस्त तय तारीख पर दें और कामगारों की मदद करें।"],
    sh: ["delay and fear", "टालने और डर"], g: ["discipline and patience", "अनुशासन और धैर्य"], v: ["Fix leaks and broken things, and keep the West clean.", "टूटी चीज़ें और लीकेज ठीक करवाएँ; पश्चिम दिशा साफ़ रखें।"] },
  Rahu: { k: ["ambition, foreign links, sudden events", "महत्वाकांक्षा, विदेश, अचानक घटनाएँ"], pr: ["Durga prayer", "दुर्गा जी की पूजा"], d: ["Saturday", "शनिवार"],
    dn: ["black or blue cloth, coconut, mustard, a blanket", "काला या नीला कपड़ा, नारियल, सरसों, कंबल"], gem: ["hessonite (gomed)", "गोमेद"], c: ["Take no shortcut you would have to hide, and sleep before midnight.", "ऐसा कोई शॉर्टकट न लें जिसे छिपाना पड़े और आधी रात से पहले सो जाएँ।"],
    sh: ["obsession, shortcuts and confusion", "जुनून, शॉर्टकट और भ्रम"], g: ["ambition and new ideas", "महत्वाकांक्षा और नए विचार"], v: ["Keep the toilet clean and dry, and clear junk from the South-West.", "शौचालय साफ़-सूखा रखें और दक्षिण-पश्चिम से कबाड़ हटाएँ।"] },
  Ketu: { k: ["detachment, intuition, spirituality", "वैराग्य, अंतर्ज्ञान, अध्यात्म"], pr: ["Ganesha prayer", "गणेश जी की पूजा"], d: ["Tuesday", "मंगलवार"],
    dn: ["a multi-coloured blanket, sesame", "रंग-बिरंगा कंबल, तिल"], gem: ["cat's eye (lahsuniya)", "लहसुनिया"], c: ["Keep a few quiet minutes daily and finish what you start.", "रोज़ कुछ मिनट शांत बैठें और जो शुरू करें उसे पूरा करें।"],
    sh: ["withdrawal and doubt", "दूरी बना लेने और शक"], g: ["intuition and calm", "अंतर्ज्ञान और शांति"], v: ["Keep corners and drains clean.", "कोने और नालियाँ साफ़ रखें।"] } };

const PH_UI = {
  en: { glance: "Your kundli at a glance", nature: "Your nature", planets: "Your planets and what they do for you", areas: "Your life, area by area",
    periods: "Your periods: what happens and when", remedies: "Your remedies in one place", lk: "Lal Kitab", dosha: "Doshas and Sade Sati", nums: "Your numbers", read: "Please read",
    lagna: "Lagna (rising sign)", rashi: "Rashi (Moon sign)", nak: "Nakshatra", pada: "pada", dasha: "Running period", helper: "Your strongest planet", care: "Planet that needs care",
    born: "Born", helpful: "helpful", difficult: "difficult", neutral: "neutral", strong: "strong", good: "good", average: "average", weak: "weak", made: "Made on", toc: "In this report",
    do: "Do", dont: "Avoid", noDaan: "Do not donate", donate: "Donate", noGem: "Do not wear", optional: "Optional", ctaHead: "Talk it through with Sakshi", foot: "Made by Tarot Talk's kundli engine." },
  hi: { glance: "आपकी कुंडली एक नज़र में", nature: "आपका स्वभाव", planets: "आपके ग्रह और उनका फल", areas: "जीवन के क्षेत्र", periods: "दशा फल: कब क्या होगा", remedies: "आपके उपाय, एक जगह",
    lk: "लाल किताब", dosha: "दोष और साढ़ेसाती", nums: "अंक ज्योतिष", read: "ज़रूरी बात", lagna: "लग्न", rashi: "राशि", nak: "नक्षत्र", pada: "चरण", dasha: "चल रही दशा",
    helper: "सबसे मज़बूत ग्रह", care: "जिस ग्रह पर ध्यान चाहिए", born: "जन्म", helpful: "मददगार", difficult: "कठिन", neutral: "सामान्य", strong: "मज़बूत", good: "अच्छी", average: "औसत", weak: "कमज़ोर",
    made: "बनाई गई", toc: "इस रिपोर्ट में", do: "करें", dont: "बचें", noDaan: "दान न करें", donate: "दान करें", noGem: "न पहनें", optional: "चाहें तो", ctaHead: "साक्षी से बात करें",
    foot: "टैरो टॉक के कुंडली इंजन से बनी।" } };

function phalReport(ctx, L) {
  const { R, K, P, c, KS, verdict, weekP, faultP, prof, debt, cat, helper, NUMF, LKX, secular } = ctx;
  const hi = L === "hi", U = PH_UI[L], T = (en, h) => hi ? h : en, I = hi ? 1 : 0;
  const M = (K && K.mechanism && K.mechanism.planets) || {}, PP = K && K.period_plan, HL = (K && K.house_lords) || [];
  const kids = prof.kids === "yes", married = prof.relation === "married" || prof.relation === "committed";
  const HN = PH_HOUSE[L].slice(); if (!kids) HN[5] = T("learning and creativity", "विद्या और बुद्धि");
  const hs = h => hi ? HI_ORD[h] + " भाव (" + HN[h] + ")" : "your " + ord(h) + " house (" + HN[h] + ")";
  const hsList = A => hi ? A.map(h => HI_ORD[h]).join(", ").replace(/, ([^,]*)$/, " और $1") + " भाव" : andList(A.map(h => ord(h)), ", ") + (A.length > 1 ? " houses" : " house");
  const PN = p => hi ? PL_HI[p] : p, SG = s => hi ? SIGNS_HI[s] : SIGNS[s];
  const D = iso => { const d = new Date(typeof iso === "number" ? iso + IST : iso + "T12:00:00Z"); return hi ? d.getUTCDate() + " " + HI_MONTH[d.getUTCMonth()] + " " + d.getUTCFullYear() : d.getUTCDate() + " " + MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const MY = iso => { const d = new Date(typeof iso === "number" ? iso + IST : iso + "T12:00:00Z"); return (hi ? HI_MONTH : MONTHS_FULL)[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const role = p => ({ "works for you": "helpful", "works against you": "difficult", "neutral for you": "neutral" })[(KS[p] || {}).role] || "neutral";
  const swd = p => { const w = (KS[p] || {}).word; return U[w === "low" ? "weak" : w] || U.average; };
  const DIG = { exalted: ["exalted", "उच्च का"], debilitated: ["in its weakest sign", "अपनी सबसे कमज़ोर राशि (नीच) में"], own: ["in its own sign", "अपनी राशि में"], "own sign": ["in its own sign", "अपनी राशि में"], moolatrikona: ["in its own sign", "अपनी राशि में"] };
  const rank = h => (HL.find(x => x.house === h) || {}).strength_rank || 6, lv = h => rank(h) <= 4 ? 2 : rank(h) >= 9 ? 0 : 1;
  const lordOf = h => c.houses[h - 1].lord;
  const S = [], sec = (id, title, blocks, newPage) => S.push({ id: "ph_" + id, ch: "ph_" + id, title, hi: "", eyebrow: T("Part ", "भाग ") + (S.length + 1), newPage: newPage && S.length > 0, blocks: blocks.filter(Boolean) });
  const asc = c.asc.sign, moon = P.Moon, nk = NAK[moon.nak] || [], md = c.dashas ? periodAt(c.dashas, R.nowMs) : null, ad = md ? periodAt(subPeriods(md), R.nowMs) : null;
  const careP = PL.find(p => weekP.has(p)) || PL.find(p => faultP.has(p)) || PL.find(p => role(p) === "difficult");
  const rows = (cat && cat.rows) || [], rowOf = p => (rows.find(r => r.p === p) || { L: [] }).L;
  const tag = (p, re) => (rowOf(p).find(l => re.test(l[0])) || [])[1] || null, why = (p, re) => (rowOf(p).find(l => re.test(l[0])) || [])[2] || "";

  // 1. at a glance
  const AB_HI = { Sun: "सू", Moon: "चं", Mars: "मं", Mercury: "बु", Jupiter: "गु", Venus: "शु", Saturn: "श", Rahu: "रा", Ketu: "के" };
  sec("glance", U.glance, [
    { t: "kundli", hi, top: T("1st house", "पहला भाव"), title: T("Your lagna chart (North Indian style)", "आपकी लग्न कुंडली (उत्तर भारतीय शैली)"), cap: T(". Small numbers are signs (1 Aries to 12 Pisces).", "। छोटे अंक राशियाँ हैं (1 मेष से 12 मीन)।"),
      houses: c.houses.map(h => ({ sign: h.sign + 1, planets: h.planets.map(p => (hi ? AB_HI[p] : ABBR[p]) + (P[p].retro && p !== "Rahu" && p !== "Ketu" ? "(R)" : "")) })) },
    { t: "table", head: [T("Item", "विषय"), T("Your chart", "आपकी कुंडली")], rows: [[U.lagna, SG(asc)], [U.rashi, SG(moon.sign)], [U.nak, (hi ? nk[1] : nk[0]) + ", " + U.pada + " " + moon.pada],
      md ? [U.dasha, hi ? PN(md.lord) + " की महादशा, " + (ad ? PN(ad.lord) + " की अंतर्दशा (" + MY(ad.end) + " तक)" : "") : md.lord + " mahadasha, " + (ad ? ad.lord + " sub-period (until " + MY(ad.end) + ")" : "")] : null,
      helper ? [U.helper, PN(helper) + " (" + PHX[helper].k[I] + ")"] : null, careP ? [U.care, PN(careP) + " (" + PHX[careP].k[I] + ")"] : null].filter(Boolean) },
    md && ad ? { t: "p", x: T("In short: you are in " + md.lord + "'s main period and " + ad.lord + "'s sub-period until " + MY(ad.end) + ". ", "संक्षेप में: आप " + PN(md.lord) + " की महादशा और " + MY(ad.end) + " तक " + PN(ad.lord) + " की अंतर्दशा में हैं। ")
      + (careP ? T("The planet to work on first is " + careP + "; its remedy is in your weekly list.", "सबसे पहले " + PN(careP) + " पर काम करना है; उसका उपाय आपकी साप्ताहिक सूची में है।") : "") } : null], false);

  // 2. nature: each of lagna, Moon sign and birth star with its good side, weak side, a real example and what to do
  const lg = SIGN_LORD_NAME(asc), prof2 = (prof.work === "business" ? "business" : "job") + (debt ? "+debt" : "");
  const deep = (e, label) => { if (!e) return []; const d = e[L]; return [
    { t: "p", x: T("Good side:", "अच्छा पक्ष:") }, { t: "list", items: d.good }, { t: "p", x: T("Weak side:", "कमज़ोर पक्ष:") }, { t: "list", items: d.bad },
    d.neutral ? { t: "p", x: T("Neither good nor bad: ", "न अच्छा न बुरा: ") + d.neutral.join(T("; ", "; ")) + T(".", "।") } : null,
    { t: "p", x: T("How it shows in life: ", "ज़िंदगी में यह ऐसे दिखता है: ") + d.example }, { t: "p", x: T("What to do: ", "क्या करें: ") + d.do }]; };
  sec("nature", U.nature, [
    { t: "p", x: T("Three things describe your nature: the lagna (the sign rising at your birth) shows your body, manner and how you deal with the world; the Moon sign shows your mind and feelings; the birth star (nakshatra) shows your instincts. Each has a good side and a weak side; knowing both lets you use the first and guard the second.",
      "तीन चीज़ें आपका स्वभाव बताती हैं: लग्न (जन्म के समय पूर्व में उगती राशि) आपका शरीर, तौर-तरीका और दुनिया से व्यवहार बताता है; चंद्र राशि आपका मन और भावनाएँ; जन्म नक्षत्र आपकी सहज प्रवृत्ति। हर एक का अच्छा और कमज़ोर पक्ष होता है; दोनों जानकर आप पहले का फ़ायदा उठाते हैं और दूसरे से बचते हैं।") },
    { t: "h4", x: T(SIGNS[asc] + " lagna", SIGNS_HI[asc] + " लग्न") }, { t: "p", x: hi ? PH_LAGNA_HI[asc] : PH_LAGNA_EN[asc] }, ...deep(PX_LAGNA[asc]),
    { t: "p", x: T("The ruler of your 1st house (you yourself), " + lg + ", sits in " + hs(P[lg].house) + ", so your energy goes most into " + HN[P[lg].house] + ".", "आपके पहले भाव (आप खुद) का स्वामी " + PN(lg) + " " + hs(P[lg].house) + " में है, इसलिए आपकी ऊर्जा सबसे ज़्यादा " + HN[P[lg].house] + " में लगती है।") },
    { t: "h4", x: T("Moon in " + SIGNS[moon.sign], "चंद्र " + SIGNS_HI[moon.sign] + " राशि में") }, { t: "p", x: hi ? PH_MOON_HI[moon.sign] : PH_MOON_EN[moon.sign] }, ...deep(PX_MOON[moon.sign]),
    { t: "h4", x: T(nk[0] + " nakshatra", nk[1] + " नक्षत्र") }, { t: "p", x: T("Your birth star gives this nature: " + FR_NAK[moon.nak] + ".", "आपका जन्म नक्षत्र यह स्वभाव देता है: " + PH_NAK_HI[moon.nak] + "।") }, ...deep(PX_NAK[moon.nak]),
    // what two or more classical books agree on (engine/classical_match.py); same lines as the kundli report, in the reader's language
    ...(K && K.classical && K.classical.client && K.classical.client.length ? [{ t: "h4", x: T("What the classical books agree on", "ग्रंथ क्या कहते हैं") },
      { t: "p", x: T("Each line below is said by at least two classical books for where your planets sit, after weighing each planet's strength.", "नीचे की हर बात कम से कम दो शास्त्रीय ग्रंथ आपके ग्रहों की स्थिति के लिए कहते हैं, हर ग्रह की ताकत तौलने के बाद।") },
      { t: "list", items: K.classical.client.filter(l => !(secular && l.theme === "spirit")).map(l => (l.tone === "-" ? T("Watch-point: ", "ध्यान दें: ") : "") + T(l.en, l.hi)) }] : [])].filter(Boolean));

  // 3. planets, each with its own do and don't (said here once; the summary in chapter 6 only lists them)
  const ORDER = PL.slice().sort((a, b) => (weekP.has(b) - weekP.has(a)) || (faultP.has(b) - faultP.has(a)));
  const daanNo = [], daanYes = [], gemNo = [], prayers = [], conduct = [], vastu = [];
  // why a planet's things are not given: only the three reasons that mean "giving would weaken it" make a do-not-donate line
  const daanKey = p => { const w = why(p, /^Daan/); return /rules what you asked/.test(w) && ((M[p] && M[p].owns) || []).length ? "rules" : /already at enough/.test(w) ? "enough" : /works for you/.test(w) ? "works" : null; };
  const daanWhy = (key, ps) => { const many = ps.length > 1;
    if (key === "rules") { const H = [...new Set(ps.flatMap(p => M[p].owns))].sort((a, b) => a - b);
      return T((many ? "these planets rule" : "it rules") + " your " + andList(H.map(h => ord(h)), ", ") + " house" + (H.length > 1 ? "s" : "") + " (" + H.map(h => HN[h]).join("; ") + "); giving their things away weakens " + (H.length > 1 ? "them" : "it"),
        (many ? "ये ग्रह" : "यह") + " आपके " + H.map(h => HI_ORD[h]).join(", ").replace(/, ([^,]*)$/, " और $1") + " भाव (" + H.map(h => HN[h]).join("; ") + ") के स्वामी " + (many ? "हैं" : "है") + "; इनकी चीज़ें दान करने से " + (H.length > 1 ? "ये कमज़ोर होंगे" : "वह कमज़ोर होगा")); }
    if (key === "enough") return T((many ? "these planets do" : "it does") + " not need daan in your chart, and giving their things away would weaken " + (many ? "them" : "it") + " further", (many ? "आपकी कुंडली में इन ग्रहों को दान की ज़रूरत नहीं; इनकी चीज़ें दान करने से ये और कमज़ोर होंगे" : "आपकी कुंडली में इस ग्रह को दान की ज़रूरत नहीं; इसकी चीज़ें दान करने से यह और कमज़ोर होगा"));
    return T((many ? "these planets work" : "it works") + " for you; giving their things away reduces their good results", (many ? "ये ग्रह आपके लिए काम कर रहे हैं; दान करने से इनका अच्छा फल घटेगा" : "यह ग्रह आपके लिए काम कर रहा है; दान करने से इसका अच्छा फल घटेगा")); };
  const pb = [];
  for (const p of ORDER) { const pl = P[p], m = M[p] || { owns: [], casts: [], tone: "light" }, dg = DIG[pl.dignity];
    const r = role(p), on = weekP.has(p), fl = faultP.has(p);
    const owns = (m.owns || []).length ? T(" It rules " + andList(m.owns.map(hs), " and ") + ".", " यह " + m.owns.map(hs).join(" और ") + " का स्वामी है।") : "";
    const look = (m.casts || []).length ? T(" " + p + " looks at your " + hsList(m.casts.map(x => x.house)) + (m.tone === "helps" ? (m.casts.length > 1 ? " and supports them." : " and supports it.") : m.tone === "presses" ? (m.casts.length > 1 ? " and puts pressure on them." : " and puts pressure on it.") : "."),
      " " + PL_HI[p] + " की दृष्टि " + hsList(m.casts.map(x => x.house)) + " पर है" + (m.tone === "helps" ? (m.casts.length > 1 ? " और यह उन्हें सहारा देता है।" : " और यह उसे सहारा देता है।") : m.tone === "presses" ? (m.casts.length > 1 ? " और यह उन पर दबाव डालता है।" : " और यह उस पर दबाव डालता है।") : "।")) : "";
    const dd = m.dashas || {}, next = (dd.antardashas || []).map(x => Object.assign({ lv: T("sub-period", "अंतर्दशा") }, x)).concat((dd.pratyantars || []).map(x => Object.assign({ lv: T("short period", "प्रत्यंतर दशा") }, x))).filter(x => !x.running).sort((a, b) => a.start < b.start ? -1 : 1)[0];
    const runs = dd.mahadasha && dd.mahadasha.running ? T(" You are in its main period now.", " अभी इसकी महादशा चल रही है।") : (dd.antardashas || []).some(x => x.running) ? T(" Its sub-period is running now.", " अभी इसकी अंतर्दशा चल रही है।")
      : (dd.pratyantars || []).some(x => x.running) ? T(" Its short period (pratyantar) is running now.", " अभी इसकी प्रत्यंतर दशा चल रही है।") : "";
    const items = [];
    if (on && tag(p, /^Prayer/) === "DO") { items.push(U.do + ": " + PHX[p].pr[I] + T(" on " + PHX[p].d[0] + "s.", ", हर " + PHX[p].d[1] + "।")); prayers.push([p, PHX[p].pr[I], PHX[p].d[I]]); }
    else if (tag(p, /^Prayer/) === "OPTIONAL") items.push(U.optional + ": " + PHX[p].pr[I] + T(" on " + PHX[p].d[0] + "s.", ", " + PHX[p].d[1] + " को।"));
    if (on || fl || tag(p, /^Conduct/) === "DO") { items.push(U.do + ": " + PHX[p].c[I]); conduct.push([p, PHX[p].c[I]]); } else items.push(U.do + ": " + PHX[p].c[I]);
    if (on || fl || r === "difficult") items.push(hi ? PHX[p].sh[1] + " से बचें।" : "Avoid " + PHX[p].sh[0] + ".");
    if (tag(p, /^Daan/) === "DO") { items.push(U.donate + ": " + PHX[p].dn[I] + T(", small and affordable, on " + PHX[p].d[0] + "s.", ", थोड़ा और अपनी हैसियत में, " + PHX[p].d[1] + " को।")); daanYes.push(p); }
    else if (tag(p, /^Daan/) === "LEFT OUT" && daanKey(p)) { items.push(U.noDaan + ": " + PHX[p].dn[I] + T(".", "।")); daanNo.push([p, daanKey(p)]); }
    const gw = why(p, /^Gem/);
    if (tag(p, /^Gem/) === "LEFT OUT" && /louder|past enough/.test(gw)) { const gr = /louder/.test(gw) ? T("it would add to the pressure", "इससे दबाव और बढ़ेगा") : T("it would push it out of balance", "इससे संतुलन बिगड़ेगा");
      items.push(U.noGem + ": " + PHX[p].gem[I] + T(".", "।")); gemNo.push([p, gr]); }
    if (on || fl) vastu.push([p, PHX[p].v[I]]);
    const head = hi ? PL_HI[p] + ": " + HI_ORD_D[pl.house] + " भाव, " + SIGNS_HI[pl.sign] + " राशि" : p + ": " + ord(pl.house) + " house, " + SIGNS[pl.sign];
    const rep = pl.dignity === "debilitated" && ((KS[p] || {}).why || []).some(w => /repaired|neecha/i.test(w));
    const sub = hi ? U[r] + " ग्रह, शक्ति " + swd(p) + (dg ? ", " + dg[1] + (rep ? " (कमज़ोरी कुछ हद तक दूर)" : "") : "") : U[r] + " planet, " + swd(p) + " strength" + (dg ? ", " + dg[0] + (rep ? ", weakness partly cancelled" : "") : "");
    // the explaining layer: plain role, what owning a house means, what its look does with an example, deep text, life examples
    const dp = PX_PIH[p + ":" + pl.house], dpx = dp && dp[L], life = (PX_LIFE[prof2] || {})[p], swk = (KS[p] || {}).word === "low" ? "weak" : (KS[p] || {}).word || "average";
    const ownH = (m.owns || []).filter(h => h !== pl.house), ownTxt = ownH.length ? [PX_OWN[L](PN(p), ownH, pl.house, HN)] : [];
    const lookTxt = (m.casts || []).length ? T(p + "'s look (drishti) falls on " + andList(m.casts.map(c => hs(c.house)), ", ") + ". Its effect there: it " + PX_LOOK[p][m.tone === "helps" ? "help" : "push"][0] + ".",
      PL_HI[p] + " की दृष्टि " + m.casts.map(c => hs(c.house)).join(", ") + " पर है। वहाँ इसका असर: यह " + PX_LOOK[p][m.tone === "helps" ? "help" : "push"][1] + "।") : "";
    const runTxt = runs ? runs.trim() + " " + T("While it runs, these parts of your life are in focus: " + [...new Set([pl.house].concat(m.owns || []))].map(h => HN[h]).join("; ") + ".", "जब तक यह चल रही है, ज़िंदगी के ये हिस्से सबसे आगे रहेंगे: " + [...new Set([pl.house].concat(m.owns || []))].map(h => HN[h]).join("; ") + "।") : next ? T("Its next " + next.lv + ": " + D(next.start) + " to " + D(next.end) + ". In that time these parts of your life come into focus: " + [...new Set([pl.house].concat(m.owns || []))].map(h => HN[h]).join("; ") + ".", "इसकी अगली " + next.lv + ": " + D(next.start) + " से " + D(next.end) + "। उस समय ज़िंदगी के ये हिस्से सबसे आगे रहेंगे: " + [...new Set([pl.house].concat(m.owns || []))].map(h => HN[h]).join("; ") + "।") : "";
    const runP = (dd.pratyantars || []).concat(dd.antardashas || []).find(x => x.running);
    const howLong = on && runP ? T("How long: at least until " + D(runP.end) + ", while its period runs; then check the change.", "कितने समय: कम से कम " + D(runP.end) + " तक, जब तक इसकी दशा चल रही है; फिर बदलाव देखें।") : on ? T("How long: " + p + "'s remedy for 43 days without a break, then as a weekly habit.", "कितने समय: " + PN(p) + " का उपाय 43 दिन बिना रुके, फिर हर हफ़्ते की आदत।") : T("How long: " + p + "'s conduct is a lifelong habit, not a fixed number of days.", "कितने समय: " + PN(p) + " वाला व्यवहार हमेशा की आदत है, दिनों की गिनती नहीं।");
    pb.push({ t: "h4", x: head, sub: { helpful: T("friend planet", "दोस्त ग्रह"), difficult: T("teacher planet", "शिक्षक ग्रह"), neutral: T("neutral planet", "सामान्य ग्रह") }[r] },
      { t: "p", x: T("What it gives you: " + PIH[p][pl.house - 1] + ". Energy: " + U[swk] + ".", "आपको क्या देता है: " + PH_PIH_HI[p][pl.house - 1] + "। ऊर्जा: " + U[swk] + "।") + (dg ? T(" It is " + dg[0] + (rep ? ", but the weakness is partly cancelled by other planets" : "") + ".", " यह " + dg[1] + " है" + (rep ? ", पर दूसरे ग्रह इस कमज़ोरी को कुछ हद तक दूर करते हैं" : "") + "।") : "") },
      dpx ? { t: "p", x: T("Good side:", "अच्छा पक्ष:") } : null, dpx ? { t: "list", items: dpx.good } : null, dpx ? { t: "p", x: T("Weak side:", "कमज़ोर पक्ष:") } : null, dpx ? { t: "list", items: dpx.bad } : null,
      dpx && dpx.neutral ? { t: "p", x: T("Neither good nor bad: ", "न अच्छा न बुरा: ") + dpx.neutral.join("; ") + T(".", "।") } : null,
      !dpx && (r === "difficult" || on || fl) ? { t: "p", x: T("Weak side: when misused, it brings " + PHX[p].sh[0] + " into " + HN[pl.house] + ".", "कमज़ोर पक्ष: गलत इस्तेमाल हो तो यह " + HN[pl.house] + " में " + PHX[p].sh[1] + " लाता है।") } : null,
      ownTxt.length ? { t: "p", x: ownTxt.join(" ") } : null, lookTxt ? { t: "p", x: lookTxt } : null, runTxt ? { t: "p", x: runTxt } : null,
      life && (on || fl || r === "difficult") ? { t: "p", x: T("In your life right now, watch for:", "अभी आपकी ज़िंदगी में इन बातों से सावधान रहें:") } : null, life && (on || fl || r === "difficult") ? { t: "list", items: life[L] } : null,
      items.length ? { t: "p", x: T("What to do and avoid:", "क्या करें और किससे बचें:") } : null, items.length ? { t: "list", items } : null,
      dpx && items.length ? { t: "p", x: T("Why: ", "क्यों: ") + dpx.why } : null, howLong ? { t: "p", x: howLong } : null, dpx && items.length ? { t: "p", x: T("What should change: ", "क्या बदलेगा: ") + dpx.result } : null); }
  sec("planets", U.planets, [{ t: "p", x: T("How to read this chapter. Your chart has 12 houses; each is one part of life (money, marriage, career and so on). A planet does three things: it acts on the house it sits in, it carries the houses it owns, and it looks at (drishti) a few other houses. A friend planet helps wherever it acts; a teacher planet brings tests there, which turn into results when handled with discipline; a neutral planet gives what you put in. Energy: strong = its results, good or bad, show loudly; good = you clearly feel it; average = steady, not dramatic; weak = its good results need extra effort. Each planet below says what it gives you, its good and weak side, what it owns and looks at with an example, when its period comes, and what to do, why, for how long and what should change.",
    "इस अध्याय को कैसे पढ़ें। आपकी कुंडली में 12 भाव हैं; हर भाव ज़िंदगी का एक हिस्सा है (पैसा, विवाह, करियर आदि)। हर ग्रह तीन काम करता है: जिस भाव में बैठा है उस पर असर, जिन भावों का मालिक है उन्हें अपने साथ ले जाना, और कुछ भावों पर दृष्टि डालना। दोस्त ग्रह जहाँ असर करता है वहाँ मदद करता है; शिक्षक ग्रह वहाँ परीक्षा लाता है, जो अनुशासन से संभालने पर फल बनती है; सामान्य ग्रह उतना देता है जितनी आप मेहनत करते हैं। ऊर्जा: मज़बूत = इसके अच्छे-बुरे नतीजे ज़ोर से दिखते हैं; अच्छी = असर साफ़ महसूस होता है; औसत = असर धीमा और स्थिर; कमज़ोर = अच्छे नतीजों के लिए ज़्यादा मेहनत। नीचे हर ग्रह के लिए: क्या देता है, अच्छा और कमज़ोर पक्ष, किसका मालिक है और कहाँ देखता है (उदाहरण के साथ), उसकी दशा कब है, और क्या करें, क्यों, कितने समय और क्या बदलेगा।") }].concat(pb), true);

  // 4. life areas: what the chart says, when, what to do
  const per = (PP && PP.rows || []).filter(r => r.level !== "mahadasha");
  const when = keys => { const good = [], care = [], seen = []; for (const r of per) { const v = keys.map(k => r.areas[k] && r.areas[k].reading).filter(Boolean);
      const lead = v.includes("strong hard period") ? "c" : v.includes("strong good period") ? "g" : null; if (!lead) continue;
      if (r.level === "pratyantar" && seen.some(x => x[0] === lead && x[1] <= r.start && r.end <= x[2])) continue; if (r.level === "antardasha") seen.push([lead, r.start, r.end]);
      const lab = D(r.start) + T(" to ", " से ") + D(r.end) + (hi ? " तक" : "");
      if (v.includes("strong hard period")) care.push(lab); else if (v.includes("strong good period")) good.push(lab); }
    return (good.length ? T("Better times: " + good.slice(0, 3).join("; ") + ". ", "बेहतर समय: " + good.slice(0, 3).join("; ") + "। ") : "") + (care.length ? T("Careful times: " + care.slice(0, 3).join("; ") + ".", "सावधानी का समय: " + care.slice(0, 3).join("; ") + "।") : ""); };
  const lvlWord = (h, a, b, cc) => [cc, b, a][lv(h)];
  const ab = [];
  // money
  ab.push({ t: "p", x: T("Dates for each area are in chapter 5.", "हर क्षेत्र की तारीखें अध्याय 5 में हैं।") }, { t: "h4", x: T("Money", "पैसा") }, { t: "p", x: T(lvlWord(11, "Your earning power is strong.", "Your earning power is average; it grows with steady effort.", "Earning needs more effort in your chart.") + " "
      + lvlWord(2, "Savings hold well.", "Savings build slowly.", "Keeping money is your weak point: it comes in but does not stay.") + " "
      + (c.houses[11].planets.length || lv(12) === 2 ? "Expenses run high (" + andList(c.houses[11].planets.length ? c.houses[11].planets : [lordOf(12)], ", ") + " in your house of expenses), so written limits matter more for you than for most." : ""),
    lvlWord(11, "आपकी कमाने की ताकत मज़बूत है।", "आपकी कमाई की ताकत औसत है; लगातार मेहनत से बढ़ती है।", "आपकी कुंडली में कमाई के लिए ज़्यादा मेहनत लगती है।") + " "
      + lvlWord(2, "बचत अच्छी टिकती है।", "बचत धीरे बनती है।", "पैसा टिकना आपकी कमज़ोर कड़ी है: पैसा आता है पर रुकता नहीं।") + " "
      + (c.houses[11].planets.length || lv(12) === 2 ? "खर्च ज़्यादा रहता है (खर्च के भाव में " + (c.houses[11].planets.length ? c.houses[11].planets : [lordOf(12)]).map(PN).join(", ") + "), इसलिए आपके लिए लिखी हुई सीमा बाकी लोगों से ज़्यादा ज़रूरी है।" : "")) },
    debt ? { t: "p", x: T("When the cash itself is short, \"pay on time\" is not a plan. These are the practical steps that create room (general information, not financial or legal advice):", "जब नकद ही कम हो, तो \"समय पर भुगतान करें\" कोई योजना नहीं है। ये व्यावहारिक कदम गुंजाइश बनाते हैं (सामान्य जानकारी, वित्तीय या कानूनी सलाह नहीं):") } : null,
    { t: "list", items: debt ? PX_CASH[L].filter(x => prof.work === "business" || !/stock|स्टॉक|माल|returns|रिटर्न/.test(x)).filter(x => married || !/wife|पत्नी/.test(x))
      : [T("Move a fixed share of income to a separate savings account the day it comes in.", "जिस दिन पैसा आए, उसी दिन तय हिस्सा अलग बचत खाते में डालें।")] });
  // work
  const biz = prof.work === "business", wk = biz ? 7 : 6;
  ab.push({ t: "h4", x: biz ? T("Business", "व्यापार") : T("Career", "करियर") }, { t: "p", x: T(lvlWord(10, "Your career house is strong: you can build a name.", "Your career house is average: results come through steady effort, not luck.", "Your career house needs more effort: growth comes slowly and through discipline.")
      + " " + T("The ruler of your career house (10th), " + lordOf(10) + ", sits in " + hs(P[lordOf(10)].house) + ".", "") + (biz ? " " + lvlWord(7, "Partners and clients support you.", "Deals with partners and clients need clear written terms.", "Partners and clients are a weak point: put every term in writing.") : ""),
    lvlWord(10, "आपका करियर भाव मज़बूत है: आप नाम बना सकते हैं।", "आपका करियर भाव औसत है: नतीजे किस्मत से नहीं, लगातार मेहनत से आते हैं।", "आपके करियर भाव को ज़्यादा मेहनत चाहिए: बढ़त धीरे और अनुशासन से आती है।")
      + " करियर भाव का स्वामी " + PN(lordOf(10)) + " " + hs(P[lordOf(10)].house) + " में है।" + (biz ? " " + lvlWord(7, "साझेदार और ग्राहक आपका साथ देते हैं।", "साझेदारों और ग्राहकों से सौदे साफ़ लिखित शर्तों पर करें।", "साझेदार और ग्राहक कमज़ोर कड़ी हैं: हर शर्त लिखित में रखें।") : "")) },
    { t: "list", items: biz ? [T("Keep business and home money in separate accounts, and check profit and loss every month.", "व्यापार और घर का पैसा अलग खातों में रखें और हर महीने नफ़ा-नुकसान देखें।"),
      T("Fix pricing and cash flow before buying new stock or expanding.", "नया माल खरीदने या फैलाने से पहले कीमत और नकदी का प्रवाह ठीक करें।")] : [T("Deliver one visible result each month and keep a record of it.", "हर महीने एक दिखने वाला नतीजा दें और उसका रिकॉर्ड रखें।")] });
  // which work fits (career_fit.py: five checks per planet, same rules for every line of work)
  const CF = K && K.career_fit && K.career_fit.work;
  if (CF && CF.length) {
    const nm = w => hi ? w.hi : w.en, pls = w => Object.keys(w.planets).map(PN).join(", ");
    const whyNo = w => w.never ? T("never advised in our reports", "हमारी रिपोर्ट में कभी सलाह नहीं दी जाती")
      : w.fail_main === "debilitated" ? T("its main planet " + w.main + " is in its weakest sign in your chart, so this work is avoided in every form, with stock, on commission or as a job", "इसका मुख्य ग्रह " + PN(w.main) + " आपकी कुंडली में अपनी सबसे कमज़ोर राशि में है, इसलिए यह काम किसी भी रूप में न करें: स्टॉक से, कमीशन पर या नौकरी में")
      : w.fail_main === "against" ? T("its main planet " + w.main + " works against you in this chart, so this work is avoided in every form", "इसका मुख्य ग्रह " + PN(w.main) + " आपकी कुंडली में आपके खिलाफ़ काम करता है, इसलिए यह काम किसी भी रूप में न करें")
      : w.failed && w.failed.length ? T("its planet " + w.failed[0] + " is weak for work in your chart, so this work is avoided in every form", "इसका ग्रह " + PN(w.failed[0]) + " आपकी कुंडली में काम के लिए कमज़ोर है, इसलिए यह काम किसी भी रूप में न करें")
      : w.leak && w.leak.length ? T("it needs stock, and its planet" + (w.leak.length > 1 ? "s " : " ") + andList(w.leak, " and ") + (w.leak.length > 1 ? " sit in" : " sits in") + " your house of expenses, so stock gets stuck", "इसमें माल रखना पड़ता है, और इसका ग्रह " + w.leak.map(PN).join(" और ") + " आपके खर्च के भाव में " + (w.leak.length > 1 ? "हैं" : "है") + ", इसलिए माल अटकता है")
      : T("its planets give weak results for work in your chart", "आपकी कुंडली में इसके ग्रह काम के लिए कमज़ोर फल देते हैं");
    const good = CF.filter(w => w.verdict === "good"), ok = CF.filter(w => w.verdict === "okay"), later = CF.filter(w => w.verdict === "not now"), no = CF.filter(w => w.verdict === "avoid" || w.verdict === "never");
    ab.push({ t: "h4", x: T("Which work suits you", "कौन सा काम आपके लिए सही है") },
      { t: "p", x: T("Every line of work below was checked the same way. Each of its planets is judged on the houses it rules, the house it sits in, its sign, its strength, the career chart (D10), KP, and the classical livelihood planet. If any important planet of a line of work fails, that work is avoided in every form. Work that needs stock is judged more strictly.", "नीचे हर काम एक ही तरीके से जाँचा गया। उसके हर ग्रह को परखा गया: वह किन भावों का मालिक है, किस भाव में बैठा है, उसकी राशि, उसकी ताकत, करियर की कुंडली (D10), KP, और शास्त्र का आजीविका ग्रह। अगर किसी काम का कोई ज़रूरी ग्रह फेल है, तो वह काम किसी भी रूप में नहीं करना है। जिस काम में माल रखना पड़ता है, उसे और सख़्ती से जाँचा गया।") },
      good.length ? { t: "p", x: T("Best fit:", "सबसे सही:") } : null, good.length ? { t: "list", items: good.map(w => nm(w) + T("; planets: ", "; ग्रह: ") + pls(w)) } : null,
      ok.length ? { t: "p", x: T("Workable, with effort:", "मेहनत से चल सकते हैं:") } : null, ok.length ? { t: "list", items: ok.map(w => nm(w) + T("; planets: ", "; ग्रह: ") + pls(w) + (w.weak_support && w.weak_support.length ? T("; " + andList(w.weak_support, " and ") + " is weak here, so keep that part small", "; इसमें " + w.weak_support.map(PN).join(" और ") + " कमज़ोर है, इसलिए वह हिस्सा छोटा रखें") : "") + (w.borderline ? T("; borderline", "; सीमा पर") : "")) } : null,
      later.length ? { t: "p", x: T("Not now (they need large capital while debts are being cleared):", "अभी नहीं (इनमें बड़ी पूँजी लगती है, जबकि कर्ज़ चुक रहे हैं):") } : null, later.length ? { t: "list", items: later.map(nm) } : null,
      no.length ? { t: "p", x: T("Avoid:", "इनसे बचें:") } : null, no.length ? { t: "list", items: no.map(w => nm(w) + ": " + whyNo(w)) } : null);
    // how to work: from career_fit.structure (evidence per mode), not from the running dasha (audit 2026-12-19:
    // timing has not beaten chance on public data, so a dasha is never turned into job-or-business advice)
    const ST = K.career_fit.structure || {}, MN = { employment: T("a job or retainer", "नौकरी या रिटेनर"), own_practice: T("your own practice (fees, no stock)", "अपनी प्रैक्टिस (फ़ीस, बिना स्टॉक)"),
      partnership: T("work with partners", "साझेदारी में काम"), capital_business: T("a business with your own capital or stock", "अपनी पूँजी या स्टॉक वाला व्यापार") };
    const firstEv = m => ((ST.evidence || {})[m] || []).find(i => i.sign > 0);
    const lead = (ST.order || []).filter(m => (ST.net || {})[m] > 0 && firstEv(m));
    const MD = ((K.career_fit.mode || {}).notes || []).filter(n => n.code === "no_partner");
    if (ST.order) {
      ab.push({ t: "p", x: T("Job or your own work (read separately from the kind of work; real money gates decide any move):", "नौकरी या अपना काम (काम के प्रकार से अलग देखा गया; कोई भी बदलाव पैसे की असली शर्तें पूरी होने पर ही):") });
      ab.push({ t: "list", items: lead.length ? lead.map(m => MN[m] + T(": " + firstEv(m).text, ": कुंडली में इसके पक्ष में प्रमाण है")) : [T("The chart shows no clear preference between a job, your own practice, partners or your own capital.", "कुंडली नौकरी, अपनी प्रैक्टिस, साझेदारी या अपनी पूँजी में से किसी की साफ़ बढ़त नहीं दिखाती।")] });
    }
    if (MD.length) ab.push({ t: "list", items: MD.map(n => T("The ruler of your 7th house (partners), " + n.planet + ", is held back (" + andList(n.with, " and ") + "). If you take partners, put every term in writing.", "आपके सातवें भाव (साझेदार) का मालिक " + PN(n.planet) + " दबा हुआ है। साझेदारी करें तो हर शर्त लिखित में रखें।")) });
  }
  // marriage
  ab.push({ t: "h4", x: T("Marriage", "विवाह") }, { t: "p", x: T(lvlWord(7, "Your marriage house is strong: the partner is a support.", "Your marriage house is average: the bond grows with care and time.", "Your marriage house needs care: patience and clear talk keep it strong.")
      + " " + "The ruler of your marriage house (7th), " + lordOf(7) + ", sits in " + hs(P[lordOf(7)].house) + ".",
    lvlWord(7, "आपका विवाह भाव मज़बूत है: जीवनसाथी सहारा है।", "आपका विवाह भाव औसत है: रिश्ता ध्यान और समय से मज़बूत होता है।", "आपके विवाह भाव को ध्यान चाहिए: धैर्य और साफ़ बात रिश्ते को मज़बूत रखते हैं।") + " विवाह भाव का स्वामी " + PN(lordOf(7)) + " " + hs(P[lordOf(7)].house) + " में है।") },
    { t: "list", items: [married ? T("Discuss money openly with your spouse, and never use family savings without agreeing first.", "पैसे की बात जीवनसाथी से खुलकर करें और घर की बचत बिना सहमति के कभी इस्तेमाल न करें।") : T("Let family and friends help you meet people; decide without hurry.", "परिवार और दोस्तों की मदद से लोगों से मिलें; जल्दबाज़ी में फ़ैसला न करें।")] });
  // home and property
  ab.push({ t: "h4", x: T("Home and property", "घर और प्रॉपर्टी") }, { t: "p", x: T(lvlWord(4, "Your house of home is strong: property and peace at home come in time.", "Your house of home is average: property comes through saving, not loans.", "Your house of home needs care: buy property only from savings."),
    lvlWord(4, "आपका घर का भाव मज़बूत है: समय के साथ प्रॉपर्टी और घर में शांति आती है।", "आपका घर का भाव औसत है: प्रॉपर्टी कर्ज़ से नहीं, बचत से आती है।", "आपके घर के भाव को ध्यान चाहिए: प्रॉपर्टी सिर्फ़ बचत से खरीदें।")) });
  // children or learning
  ab.push({ t: "h4", x: kids ? T("Children", "संतान") : T("Learning", "विद्या") }, { t: "p", x: T(lvlWord(5, "Your 5th house is strong: " + (kids ? "children bring joy and pride." : "you learn well and think clearly."), "Your 5th house is average: " + (kids ? "children do well with your time and attention." : "learning pays off with regular study."), "Your 5th house needs care: " + (kids ? "give children steady time and patience." : "learn in small, regular steps.")),
    lvlWord(5, "आपका पाँचवाँ भाव मज़बूत है: " + (kids ? "संतान से खुशी और गर्व मिलता है।" : "आप अच्छा सीखते हैं और साफ़ सोचते हैं।"), "आपका पाँचवाँ भाव औसत है: " + (kids ? "आपके समय और ध्यान से बच्चे अच्छा करते हैं।" : "नियमित पढ़ाई से फ़ायदा होता है।"), "आपके पाँचवें भाव को ध्यान चाहिए: " + (kids ? "बच्चों को नियमित समय और धैर्य दें।" : "छोटे, नियमित कदमों में सीखें।"))) });
  // health: care only
  ab.push({ t: "h4", x: T("Health", "सेहत") }, { t: "p", x: T("Astrology does not predict illness, and this report does not. Keep a fixed routine for sleep, meals and exercise, and see a doctor for any health concern.",
    "ज्योतिष से बीमारी की भविष्यवाणी नहीं होती, और यह रिपोर्ट भी नहीं करती। सोने, खाने और व्यायाम का तय समय रखें और सेहत की किसी भी चिंता के लिए डॉक्टर से मिलें।") });
  sec("areas", U.areas, ab, true);

  // 5. periods
  const pr = [];
  if (md) pr.push({ t: "p", x: T("You are in " + md.lord + "'s main period (mahadasha) from " + MY(md.start) + " to " + MY(md.end) + (ad ? ", and in " + ad.lord + "'s sub-period (antardasha) until " + MY(ad.end) : "") + ". The main period sets the long theme; the sub-period and the short period inside it (pratyantar) decide what happens now.",
    "आप " + MY(md.start) + " से " + MY(md.end) + " तक " + PN(md.lord) + " की महादशा में हैं" + (ad ? " और " + MY(ad.end) + " तक " + PN(ad.lord) + " की अंतर्दशा में" : "") + "। महादशा लंबी दिशा तय करती है; अंतर्दशा और उसके अंदर की प्रत्यंतर दशा तय करती है कि अभी क्या होगा।") });
  const KEYS = [["money_debt", ["money", "पैसे"]], [biz ? "business_loss" : "career_job", biz ? ["business", "व्यापार"] : ["career", "करियर"]], ["property_home", ["property", "प्रॉपर्टी"]]].concat(married ? [] : [["marriage_delay", ["marriage", "विवाह"]]]);
  const says = r => { const by = { "strong hard period": [], "strong good period": [], "active, mixed": [] };
      for (const [k, nm] of KEYS) { const v = r.areas[k] && r.areas[k].reading; if (by[v]) by[v].push(nm[I]); }
      const j = A => hi ? A.join(" और ") : A.join(", "), out = [];
      if (by["strong hard period"].length) out.push(T("Pressure on " + j(by["strong hard period"]), j(by["strong hard period"]) + " में दबाव"));
      if (by["strong good period"].length) out.push(T("Better for " + j(by["strong good period"]), j(by["strong good period"]) + " में बेहतर"));
      if (by["active, mixed"].length) out.push(T("Ups and downs in " + j(by["active, mixed"]), j(by["active, mixed"]) + " में उतार-चढ़ाव"));
      return out.length ? out.join("; ") : T("Quiet", "शांत"); };
  const prow = r => [r.level === "antardasha" ? T("Sub-period", "अंतर्दशा") : T("Short period", "प्रत्यंतर"), r.level === "antardasha" ? PN(r.lord) : PN(r.chain[1]) + " / " + PN(r.lord), D(r.start) + T(" to ", " से ") + D(r.end) + (r.running ? T(" (now)", " (अभी)") : ""), says(r)];
  pr.push({ t: "table", head: [T("Level", "स्तर"), T("Planet", "ग्रह"), T("Dates", "तारीख"), T("What will happen", "क्या होगा")], rows: per.map(prow) },
    { t: "p", x: T("What the words in the table mean:", "टेबल के शब्दों का मतलब:") },
    { t: "list", items: [["care", "strong hard period"], ["good", "strong good period"], ["mixed", "active, mixed"], ["quiet", null]].filter(([, rd]) => rd ? per.some(r => KEYS.some(([k]) => r.areas[k] && r.areas[k].reading === rd)) : per.some(r => !KEYS.some(([k]) => r.areas[k] && ["strong hard period", "strong good period", "active, mixed"].includes(r.areas[k].reading)))).map(([k]) => PX_PERIOD_WORD[k][L]) },
    { t: "p", x: T("Each result comes from all the running period planets together with the slow planets (Jupiter, Saturn, Rahu), so a friend planet's period can still show pressure.", "हर नतीजा चल रही सभी दशाओं और धीमे ग्रहों (गुरु, शनि, राहु) को मिलाकर निकलता है, इसलिए दोस्त ग्रह की दशा में भी दबाव दिख सकता है।") },
    { t: "p", x: T("Each sub-period, before and during:", "हर अंतर्दशा, शुरू होने से पहले और उसके दौरान:") },
    { t: "list", items: per.filter(r => r.level === "antardasha").map(r => { const v = KEYS.map(([k]) => r.areas[k] && r.areas[k].reading), hard = v.includes("strong hard period"), good = v.includes("strong good period"), m = M[r.lord] || { owns: [] };
      const owns = m.owns.length ? T(" It rules your " + andList(m.owns.map(h => ord(h) + " house (" + HN[h] + ")"), " and ") + ", so " + (m.owns.length > 1 ? "these matters come first." : "this matter comes first."), " यह आपके " + m.owns.map(h => HI_ORD[h] + " भाव (" + HN[h] + ")").join(" और ") + " का स्वामी है, इसलिए " + (m.owns.length > 1 ? "इन्हीं से जुड़ी बातें सबसे आगे रहेंगी।" : "इसी से जुड़ी बातें सबसे आगे रहेंगी।")) : "";
      const bs = T("Before " + r.lord + "'s sub-period starts on " + D(r.start) + ": ", PN(r.lord) + " की अंतर्दशा " + D(r.start) + " को शुरू होने से पहले: ");
      const before = bs + (hard ? (prof.work === "business" ? T("build a cash buffer and clear the costliest loan and dead stock.", "नकद अलग रखें, सबसे महँगा कर्ज़ और डेड स्टॉक निकालें।") : T("keep three months of expenses aside and avoid new EMIs.", "तीन महीने का खर्च अलग रखें और नई किस्तें न लें।"))
        : good ? (prof.work === "business" ? T("have stock and orders ready to use it.", "माल और ऑर्डर तैयार रखें ताकि इसका फ़ायदा उठा सकें।") : T("update your CV and skills to use it.", "इसका फ़ायदा उठाने के लिए अपना बायोडाटा और हुनर तैयार रखें।")) : T("fix accounts, pricing and routines.", "हिसाब, कीमत और दिनचर्या ठीक करें।"));
      return PN(r.lord) + T(" sub-period, ", " की अंतर्दशा, ") + D(r.start) + T(" to ", " से ") + D(r.end) + (r.running ? T(" (running now). ", " (अभी चल रही है)। ") : (hi ? "। " : ". ")) + (owns ? owns.trim() + " " : "") + says(r) + T(". ", "। ") + (r.running ? T("What to do now: ", "अभी क्या करें: ") + before.slice(bs.length) : before) + " " + T("During it: ", "इसके दौरान: ") + PHX[r.lord].c[I]; }) });
  { const CP = K && K.classical && K.classical.period;   // the books' dasha chapters for the running period (classical_match.read_period)
    if (CP && CP.client && CP.client.length && md && CP.md === md.lord) pr.push({ t: "p", x: T("What the books read for this " + md.lord + " period" + (CP.ad && ad && CP.ad === ad.lord ? " (" + CP.ad + " sub-period)" : "") + ", as a whole and not as a date:", "शास्त्र इस " + PN(md.lord) + " दशा" + (CP.ad && ad && CP.ad === ad.lord ? " (" + PN(CP.ad) + " अंतर्दशा)" : "") + " के बारे में यह कहते हैं; यह पूरे दौर की बात है, किसी तारीख की नहीं:") },
      { t: "list", items: CP.client.filter(l => !(secular && l.theme === "spirit")).map(l => (l.tone === "-" ? T("Watch-point: ", "ध्यान दें: ") : "") + T(l.en, l.hi)) }); }
  if (debt) pr.push({ t: "p", x: T("Never borrow, invest or stock up because a period looks good. Use good periods to repay.", "अच्छा समय देखकर कभी उधार, निवेश या ज़्यादा माल न लें। अच्छे समय का इस्तेमाल कर्ज़ चुकाने में करें।") });
  // the next main periods
  if (c.dashas) { const nx = c.dashas.filter(x => x.start > R.nowMs).slice(0, 3);
    if (nx.length) pr.push({ t: "p", x: T("Your next main periods:", "आपकी अगली महादशाएँ:") }, { t: "list", items: nx.map(x => { const r = role(x.lord), m = M[x.lord] || { owns: [] };
      return T(x.lord + " mahadasha, " + MY(x.start) + " to " + MY(x.end) + ": a " + U[r] + " planet for you" + (m.owns.length ? " that rules your " + andList(m.owns.map(h => ord(h)), " and ") + " house" + (m.owns.length > 1 ? "s" : "") + " (" + m.owns.map(h => HN[h]).join("; ") + ")" : "") + ". " + (r === "helpful" ? "A period of steady rise through " + PHX[x.lord].g[0] + "." : r === "difficult" ? "A period that asks for " + PHX[x.lord].g[0] + "; avoid " + PHX[x.lord].sh[0] + "." : "A period of mixed results; " + PHX[x.lord].g[0] + " helps."),
        PN(x.lord) + " की महादशा, " + MY(x.start) + " से " + MY(x.end) + ": आपके लिए " + U[r] + " ग्रह" + (m.owns.length ? ", जो आपके " + m.owns.map(h => HI_ORD[h]).join(" और ") + " भाव (" + m.owns.map(h => HN[h]).join("; ") + ") का स्वामी है" : "") + "। " + (r === "helpful" ? PHX[x.lord].g[1] + " से लगातार उठान का समय।" : r === "difficult" ? PHX[x.lord].g[1] + " माँगने वाला समय; " + PHX[x.lord].sh[1] + " से बचें।" : "मिले-जुले नतीजों का समय; " + PHX[x.lord].g[1] + " मदद करती है।")); }) }); }
  sec("periods", U.periods, pr, true);

  // 6. remedies in one place
  const days = {}; for (const [p, x, d] of prayers) (days[d] = days[d] || []).push(/\)$/.test(x) ? x.replace(/\)$/, ", " + PN(p) + ")") : x + " (" + PN(p) + ")");   // no stacked brackets
  sec("remedies", U.remedies, [
    { t: "h4", x: T("Every week", "हर हफ़्ते") }, { t: "p", x: T("Start this week and keep each one for at least 43 days, then check the change (see the end of this chapter).", "इसी हफ़्ते शुरू करें और हर उपाय कम से कम 43 दिन करें, फिर बदलाव देखें (इस अध्याय के आखिर में देखें)।") }, { t: "list", items: Object.keys(days).length ? Object.entries(days).map(([d, a]) => d + ": " + a.join(", ")) : [T("Nothing weekly is needed for your chart.", "आपकी कुंडली के लिए हर हफ़्ते कुछ खास करने की ज़रूरत नहीं।")] },
    conduct.length ? { t: "p", x: T("Every day: the do and avoid lines under " + andList(conduct.map(x => x[0]), ", ") + " in chapter 3.", "हर दिन: अध्याय 3 में " + conduct.map(x => PN(x[0])).join(", ").replace(/, ([^,]*)$/, " और $1") + " के नीचे लिखी बातें करें और जिनसे बचना है उनसे बचें।") } : null,
    { t: "p", x: daanYes.length ? T("Donate: ", "दान करें: ") + daanYes.map(p => PHX[p].dn[I] + " (" + PN(p) + ", " + PHX[p].d[I] + ")").join("; ") + T(".", "।") : T("Donation: none is needed for your chart.", "दान: आपकी कुंडली के लिए किसी दान की ज़रूरत नहीं।") },
    daanNo.length ? { t: "h4", x: T("Why some things are not to be donated", "कुछ चीज़ें दान क्यों न करें") } : null, daanNo.length ? { t: "list", items: [...new Set(daanNo.map(x => x[1]))].map(k => { const ps = daanNo.filter(x => x[1] === k).map(x => x[0]);
      return (hi ? ps.map(PN).join(", ").replace(/, ([^,]*)$/, " और $1") : andList(ps, ", ")) + ": " + daanWhy(k, ps) + T(".", "।"); }) } : null,
    gemNo.length ? { t: "p", x: T("Gemstones: no gemstone is needed for your chart. The ones marked \"do not wear\" in chapter 3 would add to a planet's pressure or push it out of balance.", "रत्न: आपकी कुंडली के लिए किसी रत्न की ज़रूरत नहीं। अध्याय 3 में जिन रत्नों को \"न पहनें\" लिखा है, वे किसी ग्रह का दबाव बढ़ाएँगे या उसका संतुलन बिगाड़ेंगे।") } : null,
    vastu.length ? { t: "h4", x: T("Home (Vastu)", "घर (वास्तु)") } : null, vastu.length ? { t: "list", items: vastu.map(([p, x]) => x) } : null,
    { t: "h4", x: T("How to check it is working", "कैसे जानें कि असर हो रहा है") }, { t: "p", x: T("Write down each worry with a score from 0 to 10 today. Do each step for 43 days without a break, then score again. If you did the steps and nothing changed, talk to Sakshi and, for money matters, a professional adviser. " + (secular ? "No paid remedy, yantra or gemstone is ever needed." : "No costly puja, yantra or gemstone is ever needed."),
      "आज हर चिंता को 0 से 10 के बीच नंबर देकर लिखें। 30 दिन बाद फिर देखें। अगर आपने उपाय किए और कुछ नहीं बदला, तो साक्षी से और पैसे के मामलों में किसी पेशेवर सलाहकार से बात करें। " + (secular ? "किसी पैसे वाले उपाय, यंत्र या रत्न की कभी ज़रूरत नहीं।" : "किसी महँगी पूजा, यंत्र या रत्न की कभी ज़रूरत नहीं।")) }], true);

  // 7. Lal Kitab
  if (!secular && RULEBOOK && RULEBOOK.planets) { const lk = [];
    for (const p of PL) { const en = (RULEBOOK.planets[p].lal_kitab || {})[String(P[p].house)] || [], hh = (RULEBOOK.planets[p].lal_kitab_hi || {})[String(P[p].house)] || [];
      if (!en.length) continue; const dont = i => /^(Do not|Don't|Never|Avoid)/.test(en[i]);
      const blockedWords = daanNo.flatMap(([q]) => PHX[q].dn[0].replace(/^white things: /, "").split(/,\s*|\s+or\s+/)).map(w => w.replace(/^(a|black|red|green|white|yellow) /, "").trim()).filter(w => w.length > 2);
      const keep = i => { const t = en[i]; if (dont(i)) return !/milk at night/i.test(t); if (/\bgold\b/i.test(t)) return false;
        if (/^(Give|Feed|Offer|Serve|Donate)|charity/i.test(t) && (!daanYes.length || blockedWords.some(w => t.toLowerCase().includes(w.toLowerCase())))) return false; return true; };
      const dos = en.map((_, i) => i).filter(i => !dont(i) && keep(i)), donts = en.map((_, i) => i).filter(i => dont(i) && keep(i)), tx = i => hi ? (hh[i] || en[i]) : en[i];
      if (!dos.length && !donts.length) continue;
      lk.push(T(p + " in your " + ord(P[p].house) + " house: ", PL_HI[p] + ", " + HI_ORD[P[p].house] + " भाव में: ") + dos.concat(donts).map(i => tx(i).replace(/[.।]?$/, T(".", "।"))).join(" ")); }
    const LKd = (K && K.lal_kitab) || {};
    sec("lk", U.lk, [{ t: "p", x: T("Lal Kitab's own rules for where your planets sit, for those who follow it. Rules that clash with your do-not-donate list, or cost money, are left out.",
      "लाल किताब मानने वालों के लिए, आपके ग्रहों की स्थिति पर इसके नियम। जो नियम आपकी \"दान न करें\" सूची से टकराते हैं या जिनमें पैसा लगता है, वे छोड़ दिए गए हैं।") },
      { t: "list", items: lk }, LKd.dasha_now ? { t: "p", x: T("Lal Kitab divides life into a 35-year cycle in which each planet leads a few years. " + LKd.dasha_now.lord + " leads yours until " + MY(Date.parse(LKd.dasha_now.end)) + ", so its remedies above matter most till then.", "लाल किताब ज़िंदगी को 35 साल के चक्र में बाँटती है, जिसमें हर ग्रह कुछ साल आगे रहता है। आपके चक्र में " + MY(Date.parse(LKd.dasha_now.end)) + " तक " + PN(LKd.dasha_now.lord) + " आगे है, इसलिए तब तक उसके ऊपर लिखे उपाय सबसे ज़रूरी हैं।") } : null]); }

  // 8. doshas
  const MH = [1, 2, 4, 7, 8, 12], ky = (K.yogas || []).find(y => /mangal/i.test(y.name)), fromL = MH.includes(P.Mars.house), mdP = ky ? ky.level !== "cancelled" : fromL;
  const rl = P.Rahu.lon, kl = P.Ketu.lon, inArc = (x, a, b) => ((x - a + 360) % 360) < ((b - a + 360) % 360), SEV = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"];
  const ks = SEV.every(p => inArc(P[p].lon, rl, kl)) || SEV.every(p => inArc(P[p].lon, kl, rl)), pitra = ["Rahu", "Ketu", "Saturn"].some(m => P[m].sign === P.Sun.sign) || P.Rahu.house === 9;
  const hiM = t => hi ? String(t).replace(/\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b/g, m => HI_MONTH[MONTHS.indexOf(m)]).replace(/ to /g, " से ") : t;
  const sn0 = (R.calcData && R.calcData.sade || []).find(x => x[2] === "now"), nx0 = (R.calcData && R.calcData.sade || []).find(x => !x[2]);
  const sn = sn0 && [hiM(sn0[0])], nx = nx0 && [hiM(nx0[0])];
  sec("dosha", U.dosha, [{ t: "p", x: T("A dosha is a chart pattern that tradition links to a specific difficulty. Sade Sati is the roughly seven and a half years when Saturn passes over and around your Moon sign; tradition reads it as a time of hard work and slow results, not of disaster.", "दोष कुंडली का एक ऐसा योग है जिसे परंपरा किसी खास परेशानी से जोड़ती है। साढ़ेसाती वह लगभग साढ़े सात साल का समय है जब शनि आपकी चंद्र राशि के आसपास से गुज़रता है; परंपरा इसे मेहनत और धीमे नतीजों का समय मानती है, किसी आपदा का नहीं।") }, { t: "table", head: [T("Dosha", "दोष"), T("In your chart", "आपकी कुंडली में"), T("What to do", "क्या करें")], rows: [
    [T("Mangal dosha", "मंगल दोष"), mdP ? T("Yes, by a popular rule that is not in the classical texts", "हाँ, एक प्रचलित नियम से, जो शास्त्रीय ग्रंथों में नहीं है") : T("No", "नहीं"), mdP ? (secular ? T("Nothing special; it is not in the classical texts.", "कुछ खास नहीं; यह शास्त्रीय ग्रंथों में नहीं है।") : (weekP.has("Mars") ? T("Covered by your Tuesday remedy. Not a reason to fear or delay marriage.", "आपका मंगलवार का उपाय इसे भी संभालता है। इससे डरने या शादी टालने की ज़रूरत नहीं।") : T("Hanuman Chalisa on Tuesdays. Not a reason to fear or delay marriage.", "मंगलवार को हनुमान चालीसा। इससे डरने या शादी टालने की ज़रूरत नहीं।"))) : "-"],
    [T("Kaal Sarp", "काल सर्प"), ks ? T("Yes, by a popular rule that is not in the classical texts", "हाँ, एक प्रचलित नियम से, जो शास्त्रीय ग्रंथों में नहीं है") : T("No", "नहीं"), ks ? T("No costly puja needed; a Shiva prayer on Mondays is enough.", "कोई महँगी पूजा नहीं; सोमवार को शिव जी की पूजा काफ़ी है।") : "-"],
    [T("Pitra dosha", "पितृ दोष"), pitra ? T("Yes, by a popular rule that is not in the classical texts", "हाँ, एक प्रचलित नियम से, जो शास्त्रीय ग्रंथों में नहीं है") : T("No", "नहीं"), pitra ? T("Water and a lamp for your ancestors on Amavasya.", "अमावस्या को पितरों के लिए जल और दीपक।") : "-"],
    [T("Sade Sati", "साढ़ेसाती"), sn ? T("Running now (" + sn[0] + ")", "अभी चल रही है (" + sn[0] + ")") : T("Not running", "नहीं चल रही") + (nx ? T(". Next: " + nx[0], "। अगली: " + nx[0]) : ""), sn ? T("Be punctual, honest and helpful to workers.", "समय के पाबंद, ईमानदार रहें और कामगारों की मदद करें।") : "-"]] }]);

  // 9. numbers
  if (NUMF) { const NV = { well: ["fits you well", "आपके लिए अच्छा है"], less: ["pulls a little against your numbers; no need to change it", "आपके अंकों से थोड़ा उल्टा है; बदलने की ज़रूरत नहीं"], neutral: ["neutral for you", "आपके लिए सामान्य है"], plan: ["neutral; its planet is handled in your plan", "सामान्य; इसका ग्रह आपके उपायों में शामिल है"] };
    const it = [T("Birth number (mulank) " + NUMF.mul + " (" + NUM_PLANET[NUMF.mul] + ") and destiny number (bhagyank) " + NUMF.bhag + " (" + NUM_PLANET[NUMF.bhag] + ").", "मूलांक " + NUMF.mul + " (" + PN(NUM_PLANET[NUMF.mul]) + ") और भाग्यांक " + NUMF.bhag + " (" + PN(NUM_PLANET[NUMF.bhag]) + ")।"),
      T(NUMF.nowY + " is your personal year " + NUMF.py + ", and " + (NUMF.nowY + 1) + " is personal year " + NUMF.py2 + ". (Numerology gives each calendar year a number from your birth date and the year; it sets the year's theme.)", NUMF.nowY + " आपका व्यक्तिगत वर्ष " + NUMF.py + " है और " + (NUMF.nowY + 1) + " व्यक्तिगत वर्ष " + NUMF.py2 + "। (अंक ज्योतिष आपकी जन्म तारीख और साल से हर साल को एक अंक देता है; वह साल का विषय बताता है।)")];
    if (NUMF.phone) it.push(T("Mobile number (ending " + NUMF.phone.tail + ") adds up to " + NUMF.phone.n + ": " + NV[NUMF.phone.v][0] + ".", "मोबाइल नंबर (आखिरी चार अंक " + NUMF.phone.tail + ") का योग " + NUMF.phone.n + ": " + NV[NUMF.phone.v][1] + "।"));
    if (NUMF.vehicle) it.push(T("Vehicle number (ending " + NUMF.vehicle.tail + ") adds up to " + NUMF.vehicle.n + ": " + NV[NUMF.vehicle.v][0] + ".", "गाड़ी नंबर (आखिरी चार अंक " + NUMF.vehicle.tail + ") का योग " + NUMF.vehicle.n + ": " + NV[NUMF.vehicle.v][1] + "।"));
    if (NUMF.name) it.push(NUMF.name.v === "change" ? T("Your name number pulls against both your main numbers; a same-sounding spelling for social media is optional. Never change legal documents.", "आपके नाम का अंक दोनों मुख्य अंकों से उल्टा है; सोशल मीडिया के लिए मिलती-जुलती स्पेलिंग चाहें तो रखें। कानूनी कागज़ कभी न बदलें।") : T("Your name number " + NUMF.name.n + " is fine; no change needed.", "आपके नाम का अंक " + NUMF.name.n + " ठीक है; बदलाव की ज़रूरत नहीं।"));
    sec("nums", U.nums, [{ t: "list", items: it }, { t: "p", x: T("Do not buy crystals or pay for number changes.", "क्रिस्टल न खरीदें और नंबर बदलवाने के पैसे न दें।") }]); }

  // 10. please read (the one disclaimer)
  sec("read", U.read, [{ t: "list", items: [secular ? T("This report is calculated from your birth details by classical rules, with numerology marked separately. A wrong birth time changes the lagna and the periods.", "यह रिपोर्ट आपके जन्म विवरण से शास्त्रीय नियमों के अनुसार बनी है; अंक ज्योतिष अलग से। जन्म समय गलत हो तो लग्न और दशाएँ बदल जाती हैं।")
    : T("This report is calculated from your birth details by classical rules (Parashari jyotish, with Lal Kitab and numerology marked separately). A wrong birth time changes the lagna and the periods.", "यह रिपोर्ट आपके जन्म विवरण से शास्त्रीय नियमों (पाराशरी ज्योतिष; लाल किताब और अंक ज्योतिष अलग से) के अनुसार बनी है। जन्म समय गलत हो तो लग्न और दशाएँ बदल जाती हैं।"),
    T("It describes tendencies and timing as astrology reads them. It is not a guarantee, and our own tests found that astrological timing does not beat chance.", "यह ज्योतिष के अनुसार स्वभाव और समय बताती है। यह गारंटी नहीं है, और हमारे अपने परीक्षण में ज्योतिषीय समय संयोग से बेहतर नहीं निकला।"),
    T("It never predicts death, illness, accidents or divorce. For health, money and legal matters, see a professional.", "यह कभी मृत्यु, बीमारी, दुर्घटना या तलाक की भविष्यवाणी नहीं करती। सेहत, पैसे और कानूनी मामलों के लिए किसी पेशेवर से मिलें।"),
    T("Every remedy here is free or costs very little. Never borrow money for a remedy.", "यहाँ हर उपाय मुफ़्त है या बहुत कम खर्च का। किसी उपाय के लिए कभी उधार न लें।")] }]);
  return S;
}
