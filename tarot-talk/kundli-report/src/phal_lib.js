// ================= phal_lib.js : the explaining layer of the Kundli Phal (owner 9 Dec 2026, batch 1) =================
// Owner: "no phrase the client cannot understand; for every placement say what is good, what is bad, what is neutral,
// give a real example from the client's life, why a remedy, for how long, what changes". Our own words.
// Batch 1 writes the general explainers (roles, strength, looks, house ownership, period words, cash steps) for every
// chart, and deep sign and planet-in-house text for the pilot chart's placements; later batches fill the other
// placements, which meanwhile use the general explainers.

// role x strength, in plain words (replaces "difficult planet, good strength")
const PX_ROLE = {
  helpful: { en: "a friend in your chart: when it is active, its part of life tends to go your way", hi: "आपकी कुंडली में दोस्त ग्रह: जब यह सक्रिय होता है, तो इससे जुड़े काम आपके पक्ष में जाते हैं" },
  difficult: { en: "a teacher in your chart: its part of life comes with tests, and it rewards you only when you handle it with discipline", hi: "आपकी कुंडली में शिक्षक ग्रह: इससे जुड़े काम परीक्षा के साथ आते हैं, और यह तभी फल देता है जब आप इसे अनुशासन से संभालें" },
  neutral: { en: "neither friend nor foe in your chart: it gives what you put in", hi: "आपकी कुंडली में न दोस्त न दुश्मन: जितना आप मेहनत डालते हैं, उतना देता है" } };
const PX_STR = {
  strong: { en: "Its energy is strong, so its results, good or bad, show loudly in your life.", hi: "इसकी ऊर्जा बहुत ज़्यादा है, इसलिए इसके अच्छे या बुरे नतीजे आपकी ज़िंदगी में साफ़ दिखते हैं।" },
  good: { en: "Its energy is good, so you clearly feel its effects.", hi: "इसकी ऊर्जा अच्छी है, इसलिए इसका असर आप साफ़ महसूस करते हैं।" },
  average: { en: "Its energy is medium, so its effects are steady rather than dramatic.", hi: "इसकी ऊर्जा मध्यम है, इसलिए इसका असर धीमा और स्थिर रहता है।" },
  weak: { en: "Its energy is low, so its good results need extra effort from you.", hi: "इसकी ऊर्जा कम है, इसलिए इसके अच्छे नतीजों के लिए आपको ज़्यादा मेहनत करनी पड़ती है।" } };

// what a "look" (drishti) does, per planet, with a plain example
const PX_LOOK = {
  Sun: { push: ["brings ego and the need to be right into that area; e.g. a talk with a partner turns into who is right", "उस क्षेत्र में अहं और खुद को सही साबित करने की ज़िद लाता है; जैसे साथी से बात 'कौन सही' की लड़ाई बन जाती है"], help: ["brings confidence and respect into that area", "उस क्षेत्र में आत्मविश्वास और सम्मान लाता है"] },
  Moon: { push: ["brings mood swings and worry into that area", "उस क्षेत्र में मूड बदलना और चिंता लाता है"], help: ["brings care and comfort into that area; e.g. you handle debts, staff and daily work with patience, and lenders respond better to calm talk", "उस क्षेत्र में अपनापन और सुकून लाता है; जैसे कर्ज़, स्टाफ़ और रोज़ के काम आप धीरज से संभालते हैं, और लेनदार शांत बातचीत पर बेहतर जवाब देते हैं"] },
  Mars: { push: ["brings anger, haste and fights into that area; e.g. a small delay at home or with a client becomes a quarrel", "उस क्षेत्र में गुस्सा, जल्दबाज़ी और झगड़ा लाता है; जैसे घर या ग्राहक के साथ छोटी देरी भी बहस बन जाती है"], help: ["brings energy and courage into that area", "उस क्षेत्र में ऊर्जा और हिम्मत लाता है"] },
  Mercury: { push: ["brings over-thinking and confusing talk into that area", "उस क्षेत्र में ज़्यादा सोचना और उलझी बातें लाता है"], help: ["brings clear thinking and good deals into that area", "उस क्षेत्र में साफ़ सोच और अच्छे सौदे लाता है"] },
  Jupiter: { push: ["brings over-confidence and over-promising into that area; e.g. saying yes to a deal or a guarantee you cannot carry", "उस क्षेत्र में ज़रूरत से ज़्यादा भरोसा और बड़े वादे लाता है; जैसे ऐसा सौदा या गारंटी जिसे आप निभा न सकें"], help: ["brings wisdom, protection and growth into that area", "उस क्षेत्र में समझ, सुरक्षा और बढ़त लाता है"] },
  Venus: { push: ["brings comfort spending and indulgence into that area", "उस क्षेत्र में आराम पर खर्च और भोग लाता है"], help: ["brings harmony and pleasant relations into that area", "उस क्षेत्र में मेल और अच्छे रिश्ते लाता है"] },
  Saturn: { push: ["brings delay and heaviness into that area; results come late", "उस क्षेत्र में देरी और भारीपन लाता है; नतीजे देर से आते हैं"], help: ["brings discipline and lasting results into that area; slow but solid", "उस क्षेत्र में अनुशासन और टिकाऊ नतीजे लाता है; धीमे पर पक्के"] },
  Rahu: { push: ["brings restlessness and the pull of shortcuts into that area; e.g. a deal that looks too good, or a new partner who promises fast money", "उस क्षेत्र में बेचैनी और शॉर्टकट का खिंचाव लाता है; जैसे बहुत अच्छा दिखने वाला सौदा, या जल्दी पैसे का वादा करने वाला नया साथी"], help: ["brings new ideas and unusual openings into that area", "उस क्षेत्र में नए विचार और नए मौके लाता है"] },
  Ketu: { push: ["brings detachment and doubt into that area", "उस क्षेत्र में दूरी और शक लाता है"], help: ["brings calm intuition into that area; you sense what is right without much talk", "उस क्षेत्र में शांत अंतर्ज्ञान लाता है; बिना ज़्यादा बोले आप सही समझ लेते हैं"] } };

// what owning a house means, said plainly (generic for every chart)
const PX_DEP = {
  en: ["", "your own nature and effort", "family money and how you speak", "your own effort, courage and siblings", "home, mother and inner peace", "children, learning and clear thinking", "how you handle debts, rivals and daily work",
    "partners, clients and marriage", "sudden events and shared money", "luck, father and teachers", "your work and reputation", "income and your network", "expenses, travel and rest"],
  hi: ["", "आपके अपने स्वभाव और मेहनत", "पारिवारिक धन और आपकी बोली", "आपकी मेहनत, हिम्मत और भाई-बहनों", "घर, माँ और मन की शांति", "संतान, पढ़ाई और साफ़ सोच", "कर्ज़, विरोधियों और रोज़ के काम को संभालने के तरीके",
    "साझेदारों, ग्राहकों और विवाह", "अचानक घटनाओं और साझे पैसे", "भाग्य, पिता और गुरुओं", "आपके काम और साख", "आय और जान-पहचान", "खर्च, यात्रा और आराम"] };
// what owning houses means, said once per planet: "Mars owns your money and marriage houses and sits in your 1st: so both depend on your own nature and effort"
const PX_OWN = {
  en: (p, owned, at, HN) => p + " owns your " + andList(owned.map(h => ord(h) + " house (" + HN[h] + ")"), " and ") + " and sits in your " + ord(at) + " house. So " + (owned.length > 1 ? "both of " + p + "'s houses depend" : HN[owned[0]] + (/ and /.test(HN[owned[0]]) ? " depend" : " depends")) + " on " + PX_DEP.en[at] + ".",
  hi: (p, owned, at, HN) => p + " आपके " + owned.map(h => HI_ORD[h] + " भाव (" + HN[h] + ")").join(" और ") + " का मालिक है और " + HI_ORD[at] + " भाव में बैठा है। इसलिए " + (owned.length > 1 ? p + " के दोनों भावों का हाल" : HN[owned[0]] + " का हाल") + " " + PX_DEP.hi[at] + " से जुड़ा है।" };

// signs, deep text (pilot entries; null = later batch)
const PX_LAGNA = [
  null, null, null, null, null, null,
  { en: { good: ["You win people over; clients, partners and family like dealing with you", "You see both sides, so you are a natural negotiator", "Good taste: you know what looks right and sells"],
          bad: ["You delay hard decisions to avoid upsetting anyone", "You say yes to keep the peace, then carry the cost", "Comfort and appearances pull money out quietly"],
          neutral: ["You do best with a partner; alone you lose energy"],
          example: "Giving a regular buyer extra credit because refusing feels rude, or keeping an old supplier who sends weak stock because you have known him for years.",
          do: "Decide one pending hard matter each week, in writing, and tell the person politely. Fairness includes being fair to yourself." },
    hi: { good: ["आप लोगों का दिल जीत लेते हैं; ग्राहक, साझेदार और परिवार आपसे काम करना पसंद करते हैं", "आप दोनों पक्ष देखते हैं, इसलिए आप स्वाभाविक रूप से अच्छा मोल-भाव करते हैं", "अच्छा स्वाद: आप जानते हैं क्या अच्छा दिखता है और बिकता है"],
          bad: ["किसी को बुरा न लगे, इसलिए आप कठिन फ़ैसले टालते हैं", "शांति के लिए हाँ कह देते हैं, फिर उसका नुकसान खुद उठाते हैं", "आराम और दिखावा चुपचाप पैसा खींचते हैं"],
          neutral: ["साथी के साथ आप सबसे अच्छा काम करते हैं; अकेले ऊर्जा कम हो जाती है"],
          example: "पुराने खरीदार को मना करना बुरा लगता है, इसलिए उसे और उधार दे देना; या सालों पुराने सप्लायर से कमज़ोर माल लेते रहना क्योंकि रिश्ता पुराना है।",
          do: "हर हफ़्ते एक अटका हुआ कठिन फ़ैसला लिखकर लें और सामने वाले को विनम्रता से बता दें। न्याय में खुद के साथ न्याय भी शामिल है।" } },
  null, null, null, null, null ];
const PX_MOON = [ null, null, null, null, null,
  { en: { good: ["Sharp eye for detail: you notice what others miss", "Practical mind: you fix problems instead of complaining", "You serve people well, so customers trust you"],
          bad: ["Over-thinking: one problem runs in your head all night", "You criticise yourself hard after every loss", "Worry makes you check and re-check instead of acting"],
          neutral: ["Your mood follows your to-do list: a done list calms you"],
          example: "After a bad sale day you may replay every customer in your head at night, and next morning feel too tired to push sales.",
          do: "Write the worry down with one next step, and close the notebook. Sleep at a fixed time." },
    hi: { good: ["बारीकी पर नज़र: जो दूसरों से छूटता है, आप पकड़ लेते हैं", "व्यावहारिक दिमाग: शिकायत की जगह समस्या ठीक करते हैं", "आप लोगों की अच्छी सेवा करते हैं, इसलिए ग्राहक भरोसा करते हैं"],
          bad: ["ज़्यादा सोचना: एक समस्या रात भर दिमाग में घूमती है", "हर नुकसान के बाद खुद को बहुत कोसते हैं", "चिंता की वजह से काम करने की जगह बार-बार जाँचते रहते हैं"],
          neutral: ["आपका मूड आपकी काम की सूची से चलता है: सूची पूरी हो तो मन शांत रहता है"],
          example: "खराब बिक्री वाले दिन के बाद रात को हर ग्राहक की बात दिमाग में दोहराते रहना, और सुबह इतना थक जाना कि बिक्री पर ज़ोर न दे पाना।",
          do: "चिंता को एक अगले कदम के साथ लिखें और कॉपी बंद कर दें। तय समय पर सोएँ।" } },
  null, null, null, null, null, null ];
const PX_NAK = {}; PX_NAK[12] = {   // Hasta
  en: { good: ["Skill with the hands and with practical work", "You can turn small means into a working business", "Quick to learn a trade by doing it"],
        bad: ["Restless hands: you start many small things and finish few", "You may hold on too tightly to stock or money out of fear of loss"],
        example: "Buying many small lots of new designs because each one looks like a sure seller, while the old lots wait in the godown.",
        neutral: ["You trust what you can touch and count more than promises"],
        do: "Finish and sell one lot before buying the next." },
  hi: { good: ["हाथ के काम और व्यावहारिक काम में हुनर", "कम साधनों से भी काम चला देने की काबिलियत", "करके जल्दी सीखते हैं"],
        bad: ["बेचैन हाथ: कई छोटे काम शुरू, पूरे कम", "नुकसान के डर से माल या पैसा ज़रूरत से ज़्यादा पकड़ कर रखना"],
        example: "हर नया डिज़ाइन पक्का बिकेगा लगे, इसलिए कई छोटे लॉट खरीदते रहना, जबकि पुराने लॉट गोदाम में पड़े रहें।",
        neutral: ["वादों से ज़्यादा आप उस पर भरोसा करते हैं जिसे छूकर गिन सकें"],
        do: "अगला लॉट खरीदने से पहले पिछला लॉट पूरा बेचें।" } };

// planet in house, deep text (pilot: the placements of the first chart; key "Planet:house")
const PX_PIH = {
  "Mars:1": { en: { good: ["You are brave and direct; you face problems head on", "You work hard with your own hands; you do not wait for others", "You recover fast after a fall"],
      bad: ["Anger comes before thought; words said in anger cost you deals and peace", "Haste: you act before checking the numbers"],
      neutral: ["Your energy is visible on your face and in your body; exercise helps more than rest"],
      why: "Mars owns your money and marriage houses and sits on you, so your temper directly decides how money and relations go. Hanuman Chalisa is the classical way to turn Mars from anger into disciplined courage, and Tuesday is Mars's day.",
      result: "Fewer fights at home and with buyers, calmer bargaining, and decisions taken after checking numbers. Look for this within 43 days." },
    hi: { good: ["आप बहादुर और सीधे हैं; समस्या का सामना करते हैं", "अपने हाथ से मेहनत करते हैं; दूसरों का इंतज़ार नहीं करते", "गिरने के बाद जल्दी उठ खड़े होते हैं"],
      bad: ["गुस्सा सोच से पहले आता है; गुस्से में कहे शब्द सौदे और सुकून दोनों बिगाड़ते हैं", "जल्दबाज़ी: हिसाब देखने से पहले कदम उठा लेना"],
      neutral: ["आपकी ऊर्जा चेहरे और शरीर पर दिखती है; आराम से ज़्यादा व्यायाम मदद करता है"],
      why: "मंगल आपके धन और विवाह भाव का मालिक है और आपके ऊपर (पहले भाव में) बैठा है, इसलिए आपका गुस्सा सीधे तय करता है कि पैसा और रिश्ते कैसे चलेंगे। हनुमान चालीसा मंगल के गुस्से को अनुशासित साहस में बदलने का शास्त्रीय तरीका है, और मंगलवार मंगल का दिन है।",
      result: "घर और खरीदारों से झगड़े कम, शांत मोल-भाव, और हिसाब देखकर लिए गए फ़ैसले। 30 दिन में यह बदलाव देखें।" } },
  "Sun:1": { en: { good: ["Self-respect and the will to stand on your own feet", "People see you as a leader in your circle"], bad: ["The Sun is weak in Libra, so you may wait for approval from others before acting", "Ego hurts easily, especially with seniors"],
      neutral: ["Your income house is run by the Sun, so your income follows your confidence"], why: "The Sun owns your income house and sits weak on you; respecting seniors and keeping your word builds the Sun without giving its things away.",
      result: "Decisions taken without waiting for approval, and calmer dealings with elders." },
    hi: { good: ["आत्मसम्मान और अपने पैरों पर खड़े होने की इच्छा", "अपने दायरे में लोग आपको नेता मानते हैं"], bad: ["तुला में सूर्य कमज़ोर है, इसलिए आप कदम उठाने से पहले दूसरों की मंज़ूरी का इंतज़ार करते हैं", "अहं जल्दी आहत होता है, खासकर बड़ों के साथ"],
      neutral: ["आपकी आय का भाव सूर्य चलाता है, इसलिए आय आपके आत्मविश्वास के साथ चलती है"], why: "सूर्य आपकी आय के भाव का मालिक है और आपके ऊपर कमज़ोर बैठा है; बड़ों का सम्मान और अपनी बात पर टिकना सूर्य को उसकी चीज़ें दान किए बिना मज़बूत करता है।",
      result: "बिना मंज़ूरी का इंतज़ार किए फ़ैसले, और बड़ों से शांत व्यवहार।" } },
  "Rahu:3": { en: { good: ["Bold with words, phone and social media; you can sell", "Not afraid to try new channels"], bad: ["The pull of shortcuts: quick-money ideas, risky deals and loans from anyone who offers", "Restless effort: many starts, little follow-through"],
      neutral: ["Rahu in the 3rd is classically a strong place; its risk is only misuse"], why: "Rahu is running its short period now and looks at your 7th, 9th and 11th houses (partners, luck and income), so shortcuts and risky offers show up there. The Durga prayer is the classical calming practice for Rahu, and Saturday is its day.",
      result: "You catch yourself before saying yes to a risky deal or loan; fewer impulsive moves." },
    hi: { good: ["बात, फ़ोन और सोशल मीडिया में निडर; आप बेच सकते हैं", "नए रास्ते आज़माने से नहीं डरते"], bad: ["शॉर्टकट का खिंचाव: जल्दी पैसे के आइडिया, जोखिम वाले सौदे और जो भी दे उससे कर्ज़", "बेचैन मेहनत: शुरुआत बहुत, पूरा कम"],
      neutral: ["तीसरे भाव का राहु शास्त्र में मज़बूत स्थान है; खतरा सिर्फ़ गलत इस्तेमाल का है"], why: "अभी राहु की प्रत्यंतर दशा चल रही है और इसकी दृष्टि आपके सातवें, नौवें और ग्यारहवें भाव (साझेदार, भाग्य और आय) पर है, इसलिए शॉर्टकट और जोखिम वाले ऑफ़र वहीं से आते हैं। दुर्गा जी की पूजा राहु को शांत करने का शास्त्रीय तरीका है, और शनिवार इसका दिन है।",
      result: "जोखिम वाले सौदे या कर्ज़ को हाँ कहने से पहले आप खुद को रोक लेते हैं; जल्दबाज़ी के कदम कम।" } },
  "Moon:12": { en: { good: ["A rich inner life; you feel what others need", "Good sleep and quiet time recharge you fully"], bad: ["Money leaks on comfort, family needs and things you do not track", "Worry at night; the mind does not switch off"],
      neutral: ["Your career house is run by the Moon, so work goes better when your mind is calm"], why: "The Moon owns your career house and sits in the house of expenses. Its things (white things: milk, rice, silver) are not given away, because that would weaken your career planet further. Calm routines build it instead.",
      result: "Better sleep and fewer untracked expenses." },
    hi: { good: ["गहरी भीतरी दुनिया; आप दूसरों की ज़रूरत महसूस कर लेते हैं", "अच्छी नींद और शांत समय से आप पूरी तरह तरोताज़ा होते हैं"], bad: ["आराम, परिवार की ज़रूरतों और बिना हिसाब की चीज़ों पर पैसा रिसता है", "रात को चिंता; दिमाग बंद नहीं होता"],
      neutral: ["आपके करियर का भाव चंद्र चलाता है, इसलिए मन शांत हो तो काम बेहतर चलता है"], why: "चंद्र आपके करियर भाव का मालिक है और खर्च के भाव में बैठा है। इसकी चीज़ें (सफ़ेद चीज़ें: दूध, चावल, चाँदी) दान नहीं की जातीं, क्योंकि इससे आपका करियर ग्रह और कमज़ोर होगा। शांत दिनचर्या इसे मज़बूत करती है।",
      result: "बेहतर नींद और बिना हिसाब के खर्च कम।" } },
  "Venus:12": { en: { good: ["You enjoy beauty and comfort; you make home pleasant"], bad: ["Venus rules your 1st house (you yourself), and it sits weak in the house of expenses: comfort spending and spending to look fine leak money", "Your own energy goes into others' comfort more than your own growth"],
      neutral: ["Travel and quiet places refresh you"], why: "Venus needs no ritual or daan here; what it needs is control over comfort spending. Appreciating your wife daily and a fixed budget for comforts keep it healthy.", result: "A clear monthly limit on comfort spending and a warmer home." },
    hi: { good: ["आप सुंदरता और आराम का आनंद लेते हैं; घर को अच्छा बनाते हैं"], bad: ["शुक्र आपके पहले भाव (आप खुद) का मालिक है और खर्च के भाव में कमज़ोर बैठा है: आराम और अच्छा दिखने के खर्च से पैसा रिसता है", "आपकी ऊर्जा अपनी बढ़त से ज़्यादा दूसरों के आराम में जाती है"],
      neutral: ["यात्रा और शांत जगहें आपको ताज़ा करती हैं"], why: "यहाँ शुक्र को पूजा या दान की ज़रूरत नहीं; ज़रूरत है आराम के खर्च पर काबू की। रोज़ पत्नी की तारीफ़ और आराम के खर्च की तय सीमा इसे ठीक रखती है।", result: "आराम के खर्च की साफ़ मासिक सीमा और घर में अपनापन।" } },
  "Mercury:2": { en: { good: ["Skill with words and numbers; you can earn through trade and accounts", "Persuasive speech with buyers"], bad: ["Too many deals at once; the mind scatters"], neutral: ["Running its sub-period now: accounts and speech are in focus"],
      why: "Mercury is a helpful planet for you; written accounts and verified payments are its best remedy.", result: "Clear books every week." },
    hi: { good: ["शब्दों और अंकों में हुनर; व्यापार और हिसाब से कमाई", "खरीदारों से असरदार बात"], bad: ["एक साथ बहुत सौदे; दिमाग बिखर जाता है"], neutral: ["अभी इसकी अंतर्दशा चल रही है: हिसाब और बोली पर ध्यान"],
      why: "बुध संतुलन में और मददगार है; लिखा हुआ हिसाब और जाँचे हुए भुगतान इसका सबसे अच्छा उपाय हैं।", result: "हर हफ़्ते साफ़ हिसाब।" } },
  "Jupiter:11": { en: { good: ["Gains through elders, friends and networks", "Generous; people come back to you"], bad: ["Jupiter owns your house of debts: over-confidence, guarantees for others and loose borrowing turn into debt", "Its main period runs till 2036, so this lesson is long"],
      neutral: ["Wishes are fulfilled slowly, through people"], why: "Jupiter is strong but rules your debt house, so we do not strengthen it with gems or daan; respect for teachers and never guaranteeing loans keep its good side.",
      result: "No new guarantees or loose loans; debt stops growing." },
    hi: { good: ["बड़ों, दोस्तों और जान-पहचान से लाभ", "उदार; लोग आपके पास लौटकर आते हैं"], bad: ["गुरु आपके कर्ज़ के भाव का मालिक है: ज़्यादा भरोसा, दूसरों की गारंटी और ढीला उधार कर्ज़ बन जाता है", "इसकी महादशा 2036 तक है, इसलिए यह सबक लंबा है"],
      neutral: ["इच्छाएँ धीरे-धीरे, लोगों के ज़रिए पूरी होती हैं"], why: "गुरु मज़बूत है पर कर्ज़ के भाव का मालिक है, इसलिए हम इसे रत्न या दान से नहीं बढ़ाते; गुरुजनों का सम्मान और किसी की गारंटी न लेना इसका अच्छा पक्ष बनाए रखते हैं।",
      result: "कोई नई गारंटी या ढीला उधार नहीं; कर्ज़ बढ़ना रुकता है।" } },
  "Saturn:4": { en: { good: ["Your strongest planet: discipline, patience and a solid base at home", "Property and stability come with time"], bad: ["Home life can feel heavy with duty"], neutral: ["Saturn rewards routine; it punishes shortcuts"],
      why: "Saturn already works for you; no daan, no gem. Keep its conduct: punctual, honest, fixed dates for every payment.", result: "Steady routines that hold even in hard months." },
    hi: { good: ["आपका सबसे मज़बूत ग्रह: अनुशासन, धैर्य और घर में पक्की नींव", "समय के साथ प्रॉपर्टी और स्थिरता"], bad: ["घर में ज़िम्मेदारियों का भार महसूस हो सकता है"], neutral: ["शनि दिनचर्या को इनाम देता है; शॉर्टकट की सज़ा देता है"],
      why: "शनि पहले से आपके लिए काम कर रहा है; न दान, न रत्न। इसका आचरण रखें: समय के पाबंद, ईमानदार, हर भुगतान की तय तारीख।", result: "ऐसी दिनचर्या जो कठिन महीनों में भी टिकी रहे।" } },
  "Ketu:9": { en: { good: ["Inner faith; you find calm in prayer more than in ritual"], bad: ["You may doubt advice from father or teachers"], neutral: ["Ketu here is a quiet support"], why: "Ketu works for you; nothing to give or wear.", result: "Calm, independent judgement." },
    hi: { good: ["भीतर की आस्था; कर्मकांड से ज़्यादा प्रार्थना में शांति"], bad: ["पिता या गुरुओं की सलाह पर शक कर सकते हैं"], neutral: ["यहाँ केतु चुपचाप सहारा देता है"], why: "केतु आपके लिए काम कर रहा है; न कुछ दान करना, न पहनना।", result: "शांत, स्वतंत्र समझ।" } } };

// behaviour examples for the client's life (by planet, for business owners with loans; more profiles in later batches)
const PX_LIFE = {
  "business+debt": {
    Rahu: { en: ["Taking a loan from a private lender or a loan app to pay this month's EMI", "Buying a big lot on credit because a festival sale 'will surely clear it'", "Promising a supplier a payment date you already know you cannot meet"],
            hi: ["इस महीने की किस्त भरने के लिए किसी प्राइवेट साहूकार या लोन ऐप से कर्ज़ लेना", "'त्योहार में तो बिक ही जाएगा' सोचकर उधार पर बड़ा लॉट उठा लेना", "सप्लायर को ऐसी तारीख का वादा करना जो आप जानते हैं कि पूरी नहीं होगी"] },
    Mars: { en: ["Arguing with a buyer over a return in front of others and losing the account", "Taking a big decision the same day you got angry"], hi: ["सबके सामने खरीदार से रिटर्न पर बहस करके ग्राहक खो देना", "जिस दिन गुस्सा आया, उसी दिन बड़ा फ़ैसला ले लेना"] },
    Jupiter: { en: ["Standing guarantee for a relative's or friend's loan", "Promising a buyer 60 days' credit to win an order you cannot afford"], hi: ["किसी रिश्तेदार या दोस्त के कर्ज़ की गारंटी लेना", "ऑर्डर पाने के लिए खरीदार को 60 दिन का उधार देना, जो आप झेल नहीं सकते"] },
    Venus: { en: ["Spending on looking successful (new phone, outings) while EMIs are pending"], hi: ["किस्तें बाकी होते हुए कामयाब दिखने पर खर्च (नया फ़ोन, घूमना)"] },
    Sun: { en: ["Waiting for a senior or family member to approve before cutting a loss-making line"], hi: ["घाटे वाला माल बंद करने से पहले किसी बड़े या घरवाले की मंज़ूरी का इंतज़ार करना"] } } };

// money without money: practical steps when the cash is short (owner: "paying on time is not a solution if there is no money")
const PX_CASH = {
  en: ["Make one list: every loan, the amount, the interest rate, the EMI and the date. Most people in debt have never seen the full picture on one page.",
    "Sort loans by interest rate. Credit cards, private lenders and loan apps cost the most; stop these first, even if it means talking to the cheaper lenders.",
    "Talk to your bank before you miss an EMI, not after. RBI rules ask banks to follow restructuring and settlement frameworks for small-business loans before they go to court; ask in writing for a restructure (longer tenure, smaller EMI) or a one-time settlement.",
    "Turn dead stock into cash this month: a clearance sale for regular buyers, bundles (3 suits at a fixed price), and the stock-lot buyers of Delhi and Surat who buy surplus in bulk at a deep discount. Cash today beats stock that loses value every season.",
    "Cut returns at the source: a size chart and a 20-second video of each piece before dispatch, and stop selling on channels where returns eat the margin.",
    "Buy only against confirmed orders until the old stock is cleared; no new lot on credit.",
    "Money taken from your wife's savings: write it down with a small monthly repayment, even Rs 1,000. It protects trust at home.",
    "Free help: the Financial Literacy Centre of your district's lead bank gives free debt counselling. Never pay an agent who promises to 'settle all loans'."],
  hi: ["एक सूची बनाएँ: हर कर्ज़, रकम, ब्याज दर, किस्त और तारीख। कर्ज़ में फँसे ज़्यादातर लोगों ने पूरी तस्वीर एक पन्ने पर कभी नहीं देखी।",
    "कर्ज़ों को ब्याज दर से छाँटें। क्रेडिट कार्ड, प्राइवेट साहूकार और लोन ऐप सबसे महँगे हैं; इन्हें पहले बंद करें, भले सस्ते कर्ज़ वालों से बात करनी पड़े।",
    "किस्त छूटने से पहले बैंक से बात करें, बाद में नहीं। RBI के नियम बैंकों से कहते हैं कि छोटे व्यापार के कर्ज़ में कोर्ट जाने से पहले रीस्ट्रक्चरिंग और सेटलमेंट का रास्ता देखें; लिखित में रीस्ट्रक्चर (लंबी अवधि, छोटी किस्त) या एकमुश्त समझौता (OTS) माँगें।",
    "इसी महीने डेड स्टॉक को नकद में बदलें: पुराने खरीदारों के लिए क्लियरेंस सेल, बंडल (3 सूट एक तय दाम पर), और दिल्ली-सूरत के स्टॉक-लॉट खरीदार जो बचा माल थोक में भारी छूट पर लेते हैं। आज का नकद उस माल से बेहतर है जिसकी कीमत हर सीज़न गिरती है।",
    "रिटर्न जड़ से कम करें: साइज़ चार्ट, और भेजने से पहले हर पीस का 20 सेकंड का वीडियो; जिस प्लेटफ़ॉर्म पर रिटर्न मुनाफ़ा खा जाते हैं वहाँ बेचना बंद करें।",
    "पुराना माल निकलने तक सिर्फ़ पक्के ऑर्डर पर माल खरीदें; उधार पर नया लॉट नहीं।",
    "पत्नी की बचत से लिया पैसा: लिखकर रखें और हर महीने थोड़ा लौटाएँ, चाहे ₹1,000 ही। इससे घर में भरोसा बना रहता है।",
    "मुफ़्त मदद: आपके ज़िले के लीड बैंक का वित्तीय साक्षरता केंद्र (FLC) मुफ़्त कर्ज़ सलाह देता है। 'सारे कर्ज़ सेटल करा देंगे' कहने वाले एजेंट को कभी पैसे न दें।"] };

// what each period word means (the table had single words; now each is explained)
const PX_PERIOD_WORD = {
  care: { en: "Pressure: incoming money slows, buyers bargain harder, returns and delays rise, while fixed costs stay. It is the time to cut costs, clear stock and protect cash, not to expand.", hi: "दबाव: आने वाला पैसा धीमा, खरीदार ज़्यादा मोल-भाव करेंगे, रिटर्न और देरी बढ़ेगी, जबकि खर्च वही रहेंगे। यह खर्च घटाने, माल निकालने और नकद बचाने का समय है, फैलाने का नहीं।" },
  good: { en: "Better: orders and payments move more easily. Use it to recover dues and repay the costliest loan.", hi: "बेहतर: ऑर्डर और भुगतान आसानी से चलेंगे। इसका इस्तेमाल बकाया वसूलने और सबसे महँगा कर्ज़ चुकाने में करें।" },
  mixed: { en: "Ups and downs: good weeks and bad weeks alternate. Keep a cash buffer for the bad weeks.", hi: "उतार-चढ़ाव: अच्छे और बुरे हफ़्ते बारी-बारी आएँगे। बुरे हफ़्तों के लिए नकद अलग रखें।" },
  quiet: { en: "Quiet: no strong push either way in money or business. Things run as they are; a good time to fix systems, accounts and stock, so the next good period finds you ready.", hi: "शांत: पैसे या व्यापार में किसी तरफ़ कोई ज़ोरदार धक्का नहीं। काम जैसे चल रहा है वैसे चलेगा; सिस्टम, हिसाब और माल ठीक करने का अच्छा समय, ताकि अगला अच्छा समय आपको तैयार पाए।" } };
