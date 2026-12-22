/* Tarot Talk By Sakshi - Kundli report engine (rulebook 8c2a8b8f28b19608). One engine for the web page and the skill. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory(require('./astronomy.js'));else root.KundliEngine=factory(root.Astronomy);})(typeof self!=='undefined'?self:this,function(A){
"use strict";
const RULEBOOK = {"_meta":{"name":"Tarot Talk remedy rulebook","source_hash":"8c2a8b8f28b19608","sources":["planet_persona.py","remedy_catalog.py","lal_kitab.py","lal_kitab_hi.py","links.py","ontology_domains.py","transit_advice.py","trees.py"],"order":"research first, professional practice next, classical texts, then folk tradition","never":["gemstones","costly puja or yantra","borrowing money for a remedy","fasting for pregnant, ill or minors"]},"planets":{"Sun":{"persona":{"role":"the King (BPHS 3: the Sun and Moon are royalty)","metaphor":"the light switch of your life: what you stand for and how clearly you are seen","images":["a king's signature on a decree","the morning sun that sets everyone's clock","a father's name on the door"],"drive":"to be seen, to lead and to stand for something","gift":"clarity, dignity, integrity","shadow":"ego, rigidity, need for approval","in_charge_of":["self-respect and confidence","your father and people in authority","reputation and government matters","heart, eyes and bones (with a doctor for any concern)","clear decisions"],"element":"fire","sense":"sight (with Mars)","day":"Sunday","time":"sunrise","worship":"Water to the rising sun (without staring at it) or Aditya Hridayam on Sundays","faults":{"debilitated":{"means":"a king seated in someone else's court (Sun in Libra)","effects":["deciding only after others approve","swinging between pleasing seniors and resenting them"],"your_part":"make your own decisions and own their results","remedies":{"morning":"decide one thing before 10 am without asking anyone's approval","speech":"say 'I have decided' instead of 'is it okay if'","people":"respect your father or seniors without waiting for their praise"}},"afflicted":{"means":"a crown under a cloud (Sun with Saturn, Rahu, Ketu or Mars)","effects":["recognition that takes time","friction with a father figure or boss"],"your_part":"earn authority through service, not demands","remedies":{"work":"deliver one visible result each month and keep a record of it","people":"settle one old tension with a senior through a calm talk","body":"10 minutes of early sunlight on waking"}},"hidden_house":{"means":"a king working behind the scenes","effects":["good work that goes unseen","credit taken by others"],"your_part":"make your work visible without boasting","remedies":{"work":"send a short weekly note of what you finished","digital":"keep your CV or profile updated every quarter","people":"thank one helper by name each week"}},"hard_lord":{"means":"the king's power pulled into fights, debts or hidden matters","effects":["ego clashes over small things","dues to the state or seniors left pending"],"your_part":"use authority for fairness, not for winning","remedies":{"speech":"no orders in anger; ask, then decide","money":"pay taxes, fines and government dues on time","time":"one quiet hour on Sunday to review where pride cost you"}},"weak":{"means":"a dim lamp","effects":["low confidence and energy","giving in too easily"],"your_part":"build self-trust with small kept promises","remedies":{"body":"a morning walk in daylight","food":"a proper breakfast, no skipping meals","mind":"write one thing you did well each night"}},"overbright":{"means":"noon glare: too much sun","effects":["rigid views","others feel overruled"],"your_part":"lead by listening","remedies":{"speech":"let others speak first in meetings","people":"name the people who helped you when you present results","clothing":"simple, unshowy dress at work"}}}},"day":"Sunday","colour":"orange, copper","direction":"East","vastu_tip":"Keep the East side open and bright. Let morning light into the home.","lk_pakka_ghar":[1],"lk_relatives":"father, government, authority","free_remedy":"Offer water to the Sun at sunrise. Respect your father and seniors.","daan":"Give wheat, jaggery or a copper item on Sundays, small and affordable","seva":"Help someone with official paperwork or a job application, for free","worship":"Aditya Hridayam or Gayatri at sunrise","lal_kitab":{"1":["Keep a small hand pump or water source working at the family home","Leave a small dark store-room at the left end of the house"],"2":["Give coconut, mustard oil or almonds at a place of worship","Stay out of quarrels over money, property and women; do not take free rice, silver or milk"],"3":["Keep your mother happy and serve others rice or milk","Avoid wrong deeds and misuse of power"],"4":["Give food to the needy","Prefer gold, silver or cloth trade over iron and wood"],"5":["Keep the kitchen in the east of the home"],"6":["Follow family customs and rites","After dinner, cool the kitchen stove with a sprinkle of milk-water","Keep Ganga water at home"],"7":["Cut down on salt","Take something sweet and water before starting work","Offer a small piece of roti to the stove before meals"],"8":["Do not keep white clothes piled up at home; avoid a south-facing house","Take something sweet and water before new work"],"9":["Keep and use the family's old brass vessels; do not sell them","Give silver items now and then; do not accept silver gifts","Avoid both extreme anger and extreme softness"],"10":["Avoid blue and black clothes","Avoid alcohol and meat"],"11":["Avoid meat and alcohol","Keep almonds or radish by your bedside at night and give them at a temple next day"],"12":["Keep an open courtyard or open space at home","Be truthful and forgive opponents"]},"lal_kitab_hi":{"1":["पुश्तैनी घर में एक छोटा हैंडपंप या पानी का स्रोत चालू रखें","घर के बाएँ कोने में एक छोटा अँधेरा स्टोर-रूम रखें"],"2":["पूजा स्थल पर नारियल, सरसों का तेल या बादाम दें","पैसे, ज़मीन और स्त्रियों से जुड़े झगड़ों से दूर रहें; मुफ़्त में चावल, चाँदी या दूध न लें"],"3":["माँ को खुश रखें और दूसरों को चावल या दूध खिलाएँ","गलत काम और ताकत के गलत इस्तेमाल से बचें"],"4":["ज़रूरतमंदों को भोजन दें","लोहे और लकड़ी की जगह सोना, चाँदी या कपड़े का व्यापार बेहतर है"],"5":["रसोई घर के पूर्व हिस्से में रखें"],"6":["परिवार के रीति-रिवाज निभाएँ","रात के खाने के बाद चूल्हे पर थोड़ा दूध-पानी छिड़ककर ठंडा करें","घर में गंगाजल रखें"],"7":["नमक कम खाएँ","काम शुरू करने से पहले कुछ मीठा खाकर पानी पिएँ","खाने से पहले रोटी का एक छोटा टुकड़ा चूल्हे को अर्पित करें"],"8":["घर में सफ़ेद कपड़ों का ढेर न रखें; दक्षिणमुखी घर से बचें","नए काम से पहले कुछ मीठा खाकर पानी पिएँ"],"9":["परिवार के पुराने पीतल के बर्तन रखें और इस्तेमाल करें; इन्हें बेचें नहीं","कभी-कभी चाँदी की चीज़ें दान दें; चाँदी का उपहार न लें","न ज़्यादा गुस्सा करें, न ज़्यादा नरमी"],"10":["नीले और काले कपड़ों से बचें","शराब और मांस से बचें"],"11":["मांस और शराब से बचें","रात को सिरहाने बादाम या मूली रखें और अगले दिन मंदिर में दे दें"],"12":["घर में खुला आँगन या खुली जगह रखें","सच बोलें और विरोधियों को माफ़ करें"]},"lal_kitab_effect":{"1":"charitable, steady earner who trusts own judgement","2":"self-reliant, skilled, helpful to family","3":"independent, good with numbers and study","4":"wise manager; steady income and trade gains","5":"family and children prosper; favour from authorities","6":"good fortune and help from official quarters","7":"success through service or government work; keep ego out of marriage","8":"honest, can win official favour; watch temper and money","9":"lucky and kind; helping others brings return","10":"official benefits and comfort","11":"gains from authority and a growing family","12":"steady income and family harmony when afflictions are absent"}},"Moon":{"persona":{"role":"the Queen (BPHS 3)","metaphor":"the tide of your mind: how you feel, rest and care","images":["a mother's kitchen at night","the tide that rises and falls","a cup of milk before sleep"],"drive":"to feel safe and to care","gift":"empathy, memory, nurture","shadow":"moods, worry, dependence","in_charge_of":["peace of mind and sleep","your mother and home comforts","fluids and rest of the body (with a doctor)","public mood and popularity","habits of care"],"element":"water","sense":"taste (with Venus)","day":"Monday","time":"night","worship":"Om Namah Shivaya or a Shiva prayer on Mondays","faults":{"debilitated":{"means":"the queen in a crowded, cold place (Moon in Scorpio)","effects":["feelings held inside until they burst","trust that breaks easily"],"your_part":"name your feelings early and calmly","remedies":{"mind":"write three lines about how you feel each night","people":"tell one trusted person what is bothering you each week","home":"a calm, lit corner at home where no one argues"}},"combust":{"means":"the moon at new moon: the mind outshone by duty or ego","effects":["feelings ignored for work","tiredness that is not noticed"],"your_part":"make room for rest and feeling","remedies":{"time":"one evening a week with no work at all","food":"warm, simple dinner at a fixed time","people":"call your mother or a motherly person weekly"}},"afflicted":{"means":"a lake stirred by storms (Moon with Saturn, Rahu, Ketu or Mars)","effects":["worry or restlessness","mood swings under pressure"],"your_part":"steady the mind before solving problems","remedies":{"morning":"5 minutes of slow breathing before the phone","digital":"no news or social media for the last hour of the day","body":"regular sleep and wake times"}},"hidden_house":{"means":"a quiet mind that needs its own room","effects":["feeling alone even with people around","sleep or stomach upset under stress"],"your_part":"stay connected and look after rest","remedies":{"people":"one meal a week with family or friends","home":"clean water and a tidy bedroom","time":"screens off half an hour before bed"}},"hard_lord":{"means":"the mind busy with dues, health worries or losses","effects":["worrying about money or health at night","emotional spending"],"your_part":"keep worries on paper, not in the head","remedies":{"money":"no buying when upset; wait 24 hours","mind":"a worry list at 7 pm, then close it","giving":"share water or milk with those who need it"}},"weak":{"means":"a thin crescent","effects":["low mood and tiredness","needing reassurance"],"your_part":"build a gentle routine","remedies":{"food":"milk, rice or curd in meals if they suit you","body":"a short walk at dusk","time":"fixed bedtime"}},"overbright":{"means":"a flood tide","effects":["taking everything personally","over-caring"],"your_part":"care without carrying","remedies":{"people":"say no to one extra demand a week","speech":"pause before replying when hurt","home":"keep a no-guilt rest day"}}}},"day":"Monday","colour":"white, silver","direction":"North-West","vastu_tip":"Keep the North-West tidy. Clean water pots and fix leaking taps.","lk_pakka_ghar":[4],"lk_relatives":"mother and the maternal side","free_remedy":"Respect your mother. Keep drinking water clean. Om Namah Shivaya on Monday.","daan":"Give rice, milk, white cloth or water to those in need on Mondays","seva":"Give time to someone who is unwell or alone","worship":"Shiva puja or Om Namah Shivaya with slow breathing on Mondays","lal_kitab":{"1":["Use silver vessels for water and food rather than glass","Avoid a green-dominant wardrobe and decor"],"2":["Give silver or rice; respect your mother and older women","Avoid building a temple inside the house"],"3":["Serve guests water and milk","Honour young girls (kanya pujan) on Durga festivals"],"4":["Never sell milk for profit or waste it","Keep a pot of water or milk at hand before starting new work","Touch your mother's or elders' feet for blessings"],"5":["Guard your tongue; no abuse, greed or deceit","Do some public service"],"6":["Serve milk to your father; avoid milk at night yourself","Help build or maintain a water source at a hospital"],"7":["Keep your mother happy","Never sell milk or water for profit"],"8":["Avoid gambling and flirting","Perform shraddha for ancestors","Give gram and pulses at a place of worship"],"9":["Keep a small square piece of silver in your cupboard","Give milk to workers"],"10":["Visit a place of worship","Avoid milk at night; avoid alcohol and meat"],"11":["Give milk at a Bhairav temple or to the needy"],"12":["Visit places of worship","Never offer milk or food to wandering sadhus"]},"lal_kitab_hi":{"1":["पानी और खाने के लिए काँच की जगह चाँदी के बर्तन इस्तेमाल करें","ज़्यादा हरे रंग के कपड़ों और सजावट से बचें"],"2":["चाँदी या चावल दान दें; माँ और बड़ी उम्र की स्त्रियों का सम्मान करें","घर के अंदर मंदिर बनवाने से बचें"],"3":["मेहमानों को पानी और दूध दें","दुर्गा पर्व पर कन्या पूजन करें"],"4":["दूध कभी मुनाफ़े के लिए न बेचें, न बर्बाद करें","नया काम शुरू करने से पहले पानी या दूध से भरा बर्तन पास रखें","माँ या बड़ों के पैर छूकर आशीर्वाद लें"],"5":["ज़ुबान पर काबू रखें; गाली, लालच और धोखे से दूर रहें","कुछ समाज सेवा करें"],"6":["पिता को दूध पिलाएँ; खुद रात को दूध न पिएँ","अस्पताल में पानी की व्यवस्था बनवाने या संभालने में मदद करें"],"7":["माँ को खुश रखें","दूध या पानी कभी मुनाफ़े के लिए न बेचें"],"8":["जुए और फ़्लर्ट से बचें","पितरों का श्राद्ध करें","पूजा स्थल पर चना और दालें दें"],"9":["अलमारी में चाँदी का एक छोटा चौकोर टुकड़ा रखें","कामगारों को दूध दें"],"10":["पूजा स्थल पर जाएँ","रात को दूध न पिएँ; शराब और मांस से बचें"],"11":["भैरव मंदिर में या ज़रूरतमंदों को दूध दें"],"12":["पूजा स्थलों पर जाएँ","घूमते साधुओं को कभी दूध या भोजन न दें"]},"lal_kitab_effect":{"1":"soft-hearted, mother's blessings help","2":"good education; Moon-type work (milk, water, travel) helps","3":"long-term gains; education does well","4":"respected, prosperous and generous","5":"honest effort brings official favour; avoid greed and secrecy","6":"learning comes through effort","7":"steady money; keep peace between spouse and mother","8":"studies and inherited property need care; avoid gambling","9":"kind and devout; drawn to pilgrimage","10":"good fortune; simple religious visits help","11":"family matters need attention and simple remedies","12":"restless thoughts; charity and calm routines help"}},"Mars":{"persona":{"role":"the Commander (BPHS 3: army chief)","metaphor":"the engine and the brakes: drive, courage and anger","images":["a soldier's boots by the door","a match: lights a fire or burns a hand","a brother who fights for you"],"drive":"to act, protect and win","gift":"courage, energy, skill with hands","shadow":"anger, haste, conflict","in_charge_of":["energy and courage","brothers and teammates","land and property","blood and muscles (with a doctor)","technical and physical skills"],"element":"fire","sense":"sight","day":"Tuesday","time":"noon","worship":"Hanuman Chalisa on Tuesdays","faults":{"debilitated":{"means":"a soldier without a battlefield (Mars in Cancer)","effects":["anger turned inward or at family","starting things and stopping"],"your_part":"give energy a clear task","remedies":{"body":"hard exercise three times a week","work":"finish one physical or technical task each week","home":"no arguments in the kitchen"}},"combust":{"means":"courage hidden under someone else's authority","effects":["holding back, then exploding","conflict with seniors"],"your_part":"speak up early and calmly","remedies":{"speech":"raise a problem within a day, in a calm tone","body":"sport or running to clear tension","people":"stand by your siblings in small ways"}},"afflicted":{"means":"a fire near dry grass (Mars with Saturn, Rahu or Ketu)","effects":["haste where care is needed","arguments that grow bigger than the issue"],"your_part":"slow down where risk is high","remedies":{"time":"leave 10 minutes early; never drive angry","speech":"count to ten before replying in a fight","body":"safety gear: helmet, seat belt, gloves"}},"hidden_house":{"means":"the army fighting hidden battles","effects":["hidden enemies or office politics","debts or disputes that drag"],"your_part":"fight with paperwork, not tempers","remedies":{"money":"keep every loan and dispute in writing","work":"document decisions and agreements","mind":"count to ten before replying in any dispute"}},"hard_lord":{"means":"the commander assigned to debts and disputes","effects":["quarrels over property or money","rash borrowing"],"your_part":"settle, don't fight","remedies":{"money":"no new loan for the next 90 days unless it lowers total cost","people":"settle property matters in writing with family","giving":"give sweets or red lentils to workers on Tuesdays, small and affordable"}},"weak":{"means":"a tired soldier","effects":["low drive","fear of conflict"],"your_part":"build courage in small steps","remedies":{"body":"strength training twice a week","work":"take one small risk at work each month","mind":"list what you are avoiding and do the smallest one"}},"overbright":{"means":"a fire without a hearth","effects":["impatience and aggression"],"your_part":"channel heat into work","remedies":{"speech":"no shouting at home, ever","body":"daily sweat: sport or brisk walk","time":"make no big decision in anger; wait a day"}},"retrograde":{"means":"a soldier marching back over old ground","effects":["old fights and property matters return","energy that starts and stalls"],"your_part":"finish old battles before new ones","remedies":{"money":"settle one old dispute or due before starting a new venture","body":"steady exercise on a fixed schedule, not bursts","people":"mend one old rift with a brother or teammate"}}}},"day":"Tuesday","colour":"red","direction":"South","vastu_tip":"Keep the South wall solid and the stove clean.","lk_pakka_ghar":[3,8],"lk_relatives":"brothers","free_remedy":"Hanuman Chalisa on Tuesday. Count to ten when angry.","daan":"Give red lentils (masoor) or jaggery on Tuesdays, small and affordable","seva":"Offer physical help: shifting, repairs or coaching a sport","worship":"Hanuman Chalisa on Tuesdays; Rin Mochan Mangal Stotra when in debt","lal_kitab":{"1":["Avoid taking things free when you can pay; keep away from lies and wrong deeds"],"2":["A trade linked to the Moon (cloth, dairy) suits you","Help provide drinking water for the public"],"3":["Be soft-hearted, never arrogant; treat brothers well","Wear a silver ring on the left hand"],"4":["Offer sweetened milk at the roots of a banyan tree","Keep a square piece of silver"],"5":["Keep a clean moral life","Keep a pot of water by your bed at night and pour it on a plant in the morning","Offer shraddha to ancestors and plant a neem tree"],"6":["Worship Ganesha"],"7":["Keep a solid piece of silver at home","Give sweets to daughters, sisters and their families"],"8":["Wear a silver chain","Give sweet tandoori roti to dogs through a shelter","Eat meals in the kitchen"],"9":["Respect your elder brother and his family","Follow family customs; give rice, milk and jaggery at a place of worship"],"10":["Never sell ancestral property or the family's gold","Do not let milk boil over onto the fire"],"11":["Never sell ancestral property","Keep sindoor or honey in an earthen pot at home"],"12":["Start the day with a little honey (not if you are diabetic)","Share sweets with others"]},"lal_kitab_hi":{"1":["जब पैसे दे सकते हैं तब मुफ़्त में चीज़ें न लें; झूठ और गलत काम से दूर रहें"],"2":["चंद्रमा से जुड़ा व्यापार (कपड़ा, डेयरी) आपके लिए अच्छा है","लोगों के लिए पीने के पानी की व्यवस्था में मदद करें"],"3":["दिल नरम रखें, घमंड कभी नहीं; भाइयों से अच्छा व्यवहार करें","बाएँ हाथ में चाँदी की अँगूठी पहनें"],"4":["बरगद की जड़ में मीठा दूध चढ़ाएँ","चाँदी का एक चौकोर टुकड़ा रखें"],"5":["चरित्र साफ़ रखें","रात को सिरहाने पानी का बर्तन रखें और सुबह पौधे में डाल दें","पितरों का श्राद्ध करें और नीम का पेड़ लगाएँ"],"6":["गणेश जी की पूजा करें"],"7":["घर में चाँदी का एक ठोस टुकड़ा रखें","बेटियों, बहनों और उनके परिवार को मिठाई दें"],"8":["चाँदी की चेन पहनें","किसी शेल्टर के ज़रिए कुत्तों को मीठी तंदूरी रोटी खिलाएँ","खाना रसोई में ही खाएँ"],"9":["बड़े भाई और उनके परिवार का सम्मान करें","परिवार के रिवाज निभाएँ; पूजा स्थल पर चावल, दूध और गुड़ दें"],"10":["पुश्तैनी ज़मीन या परिवार का सोना कभी न बेचें","दूध उबलकर आग पर न गिरने दें"],"11":["पुश्तैनी ज़मीन कभी न बेचें","घर में मिट्टी के बर्तन में सिंदूर या शहद रखें"],"12":["दिन की शुरुआत थोड़े शहद से करें (डायबिटीज़ हो तो नहीं)","दूसरों के साथ मिठाई बाँटें"]},"lal_kitab_effect":{"1":"good-natured; prosperity rises from the late twenties","2":"gains through in-laws; keep dealings straight","3":"humility brings reward; siblings and in-laws prosper","4":"temper and jealousy can disturb home peace; keep calm","5":"children bring credit; prosperity grows with age","6":"courageous and fair; gains through trade","7":"ambition succeeds; family grows","8":"keeps commitments whatever the cost; support younger siblings","9":"elders' blessings bring early respect","10":"very good for prosperity and recognition","11":"good for trade; courage and fairness","12":"good overall; sweets and sharing are the traditional aids"}},"Mercury":{"persona":{"role":"the Prince (BPHS 3)","metaphor":"the messenger and the accountant: words, numbers and deals","images":["a notebook and a calculator","a parrot that learns fast","a young trader at the counter"],"drive":"to learn, connect and trade","gift":"wit, speech, numbers, adaptability","shadow":"nervousness, scattered mind, clever lies","in_charge_of":["speech and writing","accounts, trade and contracts","learning and skills","nerves and skin (with a doctor)","sisters, maternal relatives and friends"],"element":"earth","sense":"smell","day":"Wednesday","time":"morning","worship":"Vishnu Sahasranama or a Ganesha prayer on Wednesdays","faults":{"debilitated":{"means":"a poet forced to do accounts (Mercury in Pisces)","effects":["mistakes in numbers and papers","saying yes before reading"],"your_part":"slow down with details","remedies":{"money":"read every paper fully and check twice before signing","work":"keep one checklist for repeated tasks","mind":"learn one practical skill step by step"}},"combust":{"means":"a messenger who speaks the king's words, not his own","effects":["your ideas credited to others","speaking without thinking"],"your_part":"find your own voice","remedies":{"speech":"write your point before a meeting","digital":"post or share your own work under your name","work":"sign and date your drafts"}},"afflicted":{"means":"a messenger on a stormy road (Mercury with Saturn, Mars, Rahu or Ketu)","effects":["nervous over-thinking","misunderstandings and harsh words"],"your_part":"check before you send","remedies":{"digital":"re-read every important message before sending","speech":"no sarcasm in writing","mind":"one task at a time; close extra tabs"}},"hidden_house":{"means":"the accountant locked in the back office","effects":["hidden paperwork trouble","skills not shown"],"your_part":"keep papers in order","remedies":{"money":"one fixed weekly slot for accounts and bills","home":"a single file or folder for all documents","work":"show one skill to your team each quarter"}},"hard_lord":{"means":"the clever mind used on debts and disputes","effects":["over-clever deals","signing in a hurry"],"your_part":"be plainly honest in trade","remedies":{"money":"no deal without a written term sheet","speech":"never promise what is not written","giving":"pay for a child's books or fees, small and affordable"}},"weak":{"means":"a quiet student","effects":["hesitant speech","forgetting details"],"your_part":"train the mind daily","remedies":{"mind":"a daily word, number or language exercise","speech":"practise saying your point in one minute","food":"regular meals with green vegetables"}},"overbright":{"means":"a chatterbox merchant","effects":["talking more than doing","too many plans"],"your_part":"finish before starting","remedies":{"time":"one project at a time to completion","speech":"listen twice as long as you talk","digital":"limit messaging to set times"}},"retrograde":{"means":"a messenger re-reading old letters","effects":["second thoughts in deals","repeated paperwork"],"your_part":"think twice, sign once","remedies":{"work":"re-check figures and contracts before sending","digital":"back up phone and files every month","speech":"confirm important talks in writing afterwards"}}}},"day":"Wednesday","colour":"green","direction":"North","vastu_tip":"Keep the North clutter-free, with plants and a tidy cash place.","lk_pakka_ghar":[6,7],"lk_relatives":"sister, daughter, bua","free_remedy":"Green grass to a cow on Wednesday. Help a child study.","daan":"Give books or stationery to students, or green moong, on Wednesdays","seva":"Teach a skill or help a student for free","worship":"Vishnu Sahasranama or Ganesha puja on Wednesdays","lal_kitab":{"1":["Avoid meat, eggs and alcohol","Prefer steady desk work over running around"],"2":["Avoid meat, eggs and alcohol"],"3":["Feed birds","Avoid a south-facing house"],"4":["Apply a saffron tilak for 43 days","Wear a silver chain for peace of mind"],"5":["Wear a copper coin on a white thread","Serve cows through a gaushala"],"6":["Begin important work in front of your daughter or holding flowers","Avoid a north-facing house"],"7":["Avoid partnership business and speculation"],"8":["Keep rainwater or milk in a container on the roof"],"9":["Avoid green-dominant clothes","Do not accept amulets (tabeez) from wandering sadhus"],"10":["Avoid meat, eggs and alcohol","Give rice and milk at a place of worship"],"11":["Wear a copper coin on a white thread or a silver chain","Do not accept amulets; avoid emerald"],"12":["Wear a stainless-steel ring","Apply a saffron tilak and visit places of worship","Take advice before any new or important work"]},"lal_kitab_hi":{"1":["मांस, अंडा और शराब से बचें","भाग-दौड़ की जगह टिककर बैठने वाला काम बेहतर है"],"2":["मांस, अंडा और शराब से बचें"],"3":["पक्षियों को दाना डालें","दक्षिणमुखी घर से बचें"],"4":["43 दिन केसर का तिलक लगाएँ","मन की शांति के लिए चाँदी की चेन पहनें"],"5":["सफ़ेद धागे में ताँबे का सिक्का पहनें","गौशाला के ज़रिए गायों की सेवा करें"],"6":["ज़रूरी काम बेटी के सामने या हाथ में फूल लेकर शुरू करें","उत्तरमुखी घर से बचें"],"7":["साझेदारी के व्यापार और सट्टे से बचें"],"8":["छत पर किसी बर्तन में बारिश का पानी या दूध रखें"],"9":["ज़्यादा हरे रंग के कपड़ों से बचें","घूमते साधुओं से ताबीज़ न लें"],"10":["मांस, अंडा और शराब से बचें","पूजा स्थल पर चावल और दूध दें"],"11":["सफ़ेद धागे में ताँबे का सिक्का या चाँदी की चेन पहनें","ताबीज़ न लें; पन्ना न पहनें"],"12":["स्टील की अँगूठी पहनें","केसर का तिलक लगाएँ और पूजा स्थलों पर जाएँ","कोई भी नया या बड़ा काम सलाह लेकर करें"]},"lal_kitab_effect":{"1":"diplomatic and persuasive","2":"sharp mind and money sense; avoid self-centredness","3":"sibling and father's money matters need care","4":"good for trade and official favour","5":"happiness, money and wisdom, depending on other planets","6":"self-made success through land, trade or print","7":"helpful to spouse's family; avoid partnership business","8":"a demanding placement; simple remedies ease it","9":"restless mind; guard your reputation","10":"official favour and good livelihood","11":"money and reputation need care; children study well","12":"rest can be disturbed; calm routines help"}},"Jupiter":{"persona":{"role":"the Minister and Guru of the gods (BPHS 3)","metaphor":"the teacher and the banker of blessings: wisdom, children and growth","images":["a teacher's hand on your head","a banyan tree's shade","a family elder's advice"],"drive":"to grow, teach and protect dharma","gift":"wisdom, faith, generosity","shadow":"preaching, over-confidence, excess","in_charge_of":["wisdom and teachers","children and their growth","wealth that grows slowly","liver and fat (with a doctor)","faith, ethics and good counsel"],"element":"ether (space)","sense":"hearing","day":"Thursday","time":"morning","worship":"A guru or Vishnu prayer on Thursdays","faults":{"debilitated":{"means":"a teacher without students (Jupiter in Capricorn)","effects":["good advice ignored, or poor advice followed","faith shaken by hard times"],"your_part":"find a real mentor and learn humbly","remedies":{"people":"meet a mentor or elder once a month and take notes","mind":"read one chapter of a wise book each week","giving":"teach someone something free for one hour a month"}},"combust":{"means":"the guru's light hidden by the king's ego","effects":["knowing but not following your own advice","pride in learning"],"your_part":"practise what you know","remedies":{"time":"each Thursday, act on one piece of advice you already know","speech":"ask more questions than you answer","people":"respect your teachers and elders openly"}},"afflicted":{"means":"a priest in a noisy market (Jupiter with Saturn, Rahu, Ketu or Mars)","effects":["wrong advisers","over-trust or broken trust"],"your_part":"check advice before acting on it","remedies":{"money":"get a second opinion before any big money move","people":"avoid advisers who promise quick gains","mind":"write your values and test choices against them"}},"hidden_house":{"means":"a guru in a cave","effects":["blessings that come late or quietly","wisdom used for others, not you"],"your_part":"turn knowledge into steady practice","remedies":{"morning":"10 minutes of reading or prayer on waking","giving":"support a school or a student's fees, small and affordable","people":"teach one thing you know to someone each week"}},"hard_lord":{"means":"the banker pulled into debts and disputes","effects":["lending or borrowing on trust without paperwork","over-spending on display"],"your_part":"be generous within limits","remedies":{"money":"no guaranteeing loans for others","giving":"fixed monthly giving only from surplus","home":"keep the North-East of the home clean and light"}},"weak":{"means":"a thin book","effects":["low faith and direction","few mentors"],"your_part":"seek guidance and learn","remedies":{"mind":"one course or study circle","people":"spend time with elders","food":"simple sattvic meals; less fried and sweet food"}},"overbright":{"means":"too much ghee: excess","effects":["over-confidence","over-eating or over-spending"],"your_part":"add limits to plenty","remedies":{"food":"no second helpings","money":"a written budget for gifts and functions","speech":"no unasked advice"}},"retrograde":{"means":"a teacher revising old lessons","effects":["faith and plans re-examined","old mentors coming back"],"your_part":"learn again what you think you know","remedies":{"mind":"re-read one book that once helped you","people":"reconnect with an old teacher or elder","giving":"repay an old kindness"}}}},"day":"Thursday","colour":"yellow","direction":"North-East","vastu_tip":"Keep the North-East clean and light. No heavy items or dustbin there.","lk_pakka_ghar":[2,5,9,11],"lk_relatives":"father, grandfather, guru","free_remedy":"Respect teachers and elders. A small yellow daan on Thursday.","daan":"Give chana dal, turmeric or books, or support a child's education, on Thursdays","seva":"Guide someone's studies or career with your time","worship":"Vishnu Sahasranama or Guru stotra on Thursdays","lal_kitab":{"1":["Serve cows through a gaushala","Give Mercury, Venus and Saturn items (green gram, curd, mustard oil) at a place of worship"],"2":["Give in charity regularly","Get potholes in front of your house filled (report them to the municipality)"],"3":["Honour young girls (kanya pujan) with sweets and fruit","Keep away from flatterers"],"4":["Serve your elders","Avoid a temple with idols inside the house"],"5":["Serve priests and teachers","Do not accept donations or gifts"],"6":["Give Jupiter items (yellow cloth, turmeric, gram) at a temple","Give clothes to a priest"],"7":["Worship Shiva","Keep a little gold wrapped in yellow cloth"],"8":["Plant or water a peepal tree","Give ghee, potatoes and camphor at a temple"],"9":["Visit a temple daily","Avoid alcohol"],"10":["Apply a saffron tilak","Give almonds at a place of worship","Avoid an idol temple inside the house"],"11":["Keep a little gold on your body; wear a copper bangle","Water a peepal tree"],"12":["Never give false evidence","Serve sadhus and water a peepal tree","Keep water and fennel by your bedside at night"]},"lal_kitab_hi":{"1":["गौशाला के ज़रिए गायों की सेवा करें","पूजा स्थल पर बुध, शुक्र और शनि की चीज़ें (हरी मूंग, दही, सरसों का तेल) दें"],"2":["नियमित दान करें","घर के सामने के गड्ढे भरवाएँ (नगर निगम को बताएँ)"],"3":["कन्या पूजन में मिठाई और फल दें","चापलूसों से दूर रहें"],"4":["बड़ों की सेवा करें","घर के अंदर मूर्तियों वाला मंदिर बनवाने से बचें"],"5":["पुजारियों और शिक्षकों की सेवा करें","दान या उपहार स्वीकार न करें"],"6":["मंदिर में गुरु की चीज़ें (पीला कपड़ा, हल्दी, चना) दें","पुजारी को कपड़े दें"],"7":["शिव जी की पूजा करें","पीले कपड़े में थोड़ा सोना लपेटकर रखें"],"8":["पीपल का पेड़ लगाएँ या उसे पानी दें","मंदिर में घी, आलू और कपूर दें"],"9":["रोज़ मंदिर जाएँ","शराब से बचें"],"10":["केसर का तिलक लगाएँ","पूजा स्थल पर बादाम दें","घर के अंदर मूर्तियों वाला मंदिर न रखें"],"11":["शरीर पर थोड़ा सोना रखें; ताँबे का कड़ा पहनें","पीपल को पानी दें"],"12":["कभी झूठी गवाही न दें","साधुओं की सेवा करें और पीपल को पानी दें","रात को सिरहाने पानी और सौंफ रखें"]},"lal_kitab_effect":{"1":"wealth and self-made progress; luck through marriage and official help","2":"gains from respect and inheritance; look after Venus matters","3":"learning and steady income; avoid unfriendly company","4":"wealth, property and honour; help in hard times","5":"prosperity grows with children; honest work pays","6":"piety and generosity help; avoid selfishness","7":"luck rises after marriage; faith helps","8":"comforts and help in hard times","9":"fame and money; known for keeping one's word","10":"disciplined, shrewd conduct brings status","11":"keep the family together; avoid debts","12":"good conduct and faith bring comfort and money"}},"Venus":{"persona":{"role":"the Minister and Guru of the asuras (BPHS 3)","metaphor":"the artist and the host: love, beauty, comfort and agreements","images":["a well-set dining table","fragrance in a clean home","a couple's quiet laugh"],"drive":"to enjoy, attract and harmonise","gift":"charm, taste, love, diplomacy","shadow":"indulgence, vanity, pleasing at any cost","in_charge_of":["marriage and partnership","comforts, vehicles and the home's beauty","arts and pleasant speech","reproductive health and kidneys (with a doctor)","money from agreements and luxury trade"],"element":"water","sense":"taste","day":"Friday","time":"evening","worship":"Lakshmi aarti or Sri Suktam on Fridays","faults":{"debilitated":{"means":"an artist forced to be an auditor (Venus in Virgo)","effects":["criticising loved ones instead of enjoying them","perfectionism that kills joy","comfort spending that does not satisfy"],"your_part":"appreciate before you correct","remedies":{"speech":"say one sincere appreciation to your spouse every day before any correction","home":"keep one corner of the home beautiful: flowers, fragrance, order","money":"a fixed monthly amount for joy and gifts, nothing above it"}},"combust":{"means":"love outshone by ego or duty","effects":["partner feels unseen","romance replaced by work"],"your_part":"make love visible","remedies":{"time":"one fixed weekly evening with your spouse, phones away","people":"give your partner credit in front of others","clothing":"dress well for your partner, not only for outsiders"}},"afflicted":{"means":"a rose among thorns (Venus with Saturn, Mars, Rahu or Ketu)","effects":["tension or distance in marriage","costly comforts or wrong company"],"your_part":"protect the relationship with clear rules","remedies":{"people":"discuss money and family matters with your spouse calmly, weekly","money":"no luxury buys on credit","digital":"no flirting or secret chats online"}},"hidden_house":{"means":"the queen's chamber, private and costly (Venus in the 6th, 8th or 12th)","effects":["spending on comforts in secret","late nights that drain energy"],"your_part":"keep comforts honest and moderate","remedies":{"money":"write down every comfort or luxury expense","time":"no shopping or browsing after 10 pm","home":"a tidy, fragrant bedroom"}},"hard_lord":{"means":"the host serving debts and disputes","effects":["money arguments with spouse or partners","agreements that turn sour"],"your_part":"keep agreements fair and written","remedies":{"work":"put every partnership term in writing","money":"separate personal and business money","giving":"give clothes or food to women in need, small and affordable"}},"weak":{"means":"a faded painting","effects":["little joy or affection","self-neglect"],"your_part":"make room for beauty","remedies":{"clothing":"clean, pleasant clothes daily","time":"one hobby hour a week (music, art)","food":"share a sweet with family on Fridays"}},"overbright":{"means":"too much perfume","effects":["indulgence","people-pleasing"],"your_part":"enjoy with limits","remedies":{"food":"sweets only once a week","money":"no shopping when bored","speech":"say no kindly when you mean no"}},"retrograde":{"means":"an artist revisiting old loves and tastes","effects":["old relationships or habits of comfort return","regret over spending"],"your_part":"choose comforts with care","remedies":{"money":"no luxury purchase without a week's wait","people":"close old relationship matters kindly and clearly","clothing":"wear and repair what you already own"}}}},"day":"Friday","colour":"white, pink","direction":"South-East","vastu_tip":"Keep the South-East kitchen clean. Fragrance and a tidy bedroom help.","lk_pakka_ghar":[7],"lk_relatives":"spouse and the women of the house","free_remedy":"Keep the home clean and fragrant. Respect women. Lakshmi aarti on Friday.","daan":"Give white sweets, rice, curd or clothes to women in need on Fridays","seva":"Host or help with a meal or gathering that brings people together","worship":"Lakshmi puja or Sri Suktam on Fridays","lal_kitab":{"1":["Take advice from others before big decisions","Serve cows through a gaushala"],"2":["Give cow ghee at a temple","Stay faithful in marriage"],"3":["Respect your wife; never insult her","Stay faithful in marriage"],"4":["Keep the roof clean","Give kheer or milk to elderly women"],"5":["Serve cows and mother-like women","Stay faithful in marriage"],"6":["Do not leave work unfinished"],"7":["Serve cows through a gaushala","Give jowar at a temple"],"8":["Do not accept daan","Bow your head at places of worship"],"9":["Keep silver and honey in the house foundation or a corner","Wear silver with a touch of red"],"10":["Avoid alcohol and meat"],"11":["Follow the Mercury remedies; give oil on Saturdays"],"12":["Show your spouse love, respect and honour","Serve cows; give in charity"]},"lal_kitab_hi":{"1":["बड़े फ़ैसलों से पहले दूसरों की सलाह लें","गौशाला के ज़रिए गायों की सेवा करें"],"2":["मंदिर में गाय का घी दें","शादी में वफ़ादार रहें"],"3":["पत्नी का सम्मान करें; कभी अपमान न करें","शादी में वफ़ादार रहें"],"4":["छत साफ़ रखें","बुज़ुर्ग स्त्रियों को खीर या दूध दें"],"5":["गायों और माँ जैसी स्त्रियों की सेवा करें","शादी में वफ़ादार रहें"],"6":["कोई काम अधूरा न छोड़ें"],"7":["गौशाला के ज़रिए गायों की सेवा करें","मंदिर में ज्वार दें"],"8":["दान स्वीकार न करें","पूजा स्थलों पर सिर झुकाएँ"],"9":["घर की नींव या किसी कोने में चाँदी और शहद रखें","थोड़े लाल रंग के साथ चाँदी पहनें"],"10":["शराब और मांस से बचें"],"11":["बुध के उपाय करें; शनिवार को तेल दान करें"],"12":["जीवनसाथी को प्यार, सम्मान और इज़्ज़त दें","गायों की सेवा करें; दान करें"]},"lal_kitab_effect":{"1":"attractive and popular; lead the family gently","2":"money grows over time; keep conduct clean","3":"charm and popularity; a supportive spouse","4":"a comfortable life; avoid family quarrels","5":"early ups and downs; good character brings later success","6":"money grows when the partner is cared for; finish what you start","7":"good for marriage and partnership","8":"partnerships bring strain; never stand guarantee for others","9":"money comes through hard work","10":"craft and practical skill; spouse's advice protects","11":"spouse's family, especially brothers-in-law, help","12":"a supportive spouse; spiritual and literary talent"}},"Saturn":{"persona":{"role":"the Servant (BPHS 3)","metaphor":"the judge and the slow builder: time, duty and consequences","images":["an old clock that never stops","a labourer laying bricks","a judge's register"],"drive":"to endure, order and finish","gift":"patience, discipline, justice","shadow":"fear, delay, harshness, gloom","in_charge_of":["work, discipline and long-term results","servants, workers and the poor","delays and endurance","bones, joints and teeth (with a doctor)","old age and old things"],"element":"air","sense":"touch","day":"Saturday","time":"evening","worship":"Hanuman Chalisa or Shani prayer on Saturdays","faults":{"debilitated":{"means":"a judge without a court (Saturn in Aries)","effects":["impatience with slow work","rules broken in a hurry"],"your_part":"build patience on purpose","remedies":{"time":"keep one long task going daily for 30 minutes","work":"finish what you start before taking new work","people":"treat helpers and workers with respect and pay them on time"}},"combust":{"means":"the servant crushed by the king (Saturn near the Sun)","effects":["clashes between duty and authority","a father or boss who is hard to please"],"your_part":"do your duty without bitterness","remedies":{"work":"keep promises to the letter","mind":"drop one grudge each month","giving":"give food or a blanket to a worker on Saturdays, small and affordable"}},"afflicted":{"means":"a heavy load on weak shoulders (Saturn with Mars, Rahu or Ketu)","effects":["fatigue and chronic strain","delays that feel unfair"],"your_part":"pace yourself","remedies":{"body":"stretching and joint care daily","time":"plan in 90-day steps, not in weeks","home":"fix leaks and broken things at home"}},"hidden_house":{"means":"the slow builder in the basement","effects":["old dues and pending matters that drag on","work without recognition"],"your_part":"clear old backlogs one by one","remedies":{"money":"pay one old due each month","home":"clear junk and old unused items","work":"finish one pending task before starting a new one"}},"hard_lord":{"means":"the judge handling your debts and losses","effects":["burdens taken on for others","fear about money"],"your_part":"carry only your own load","remedies":{"money":"a written plan to repay debt, smallest or costliest first","people":"say no to new responsibilities you cannot carry","mind":"write fears down and one step for each"}},"weak":{"means":"a broken clock","effects":["delays and low stamina","giving up early"],"your_part":"small daily discipline","remedies":{"morning":"wake at a fixed time","work":"one hour of focused work before noon","clothing":"simple, clean, dark clothes on Saturdays if you like"}},"overbright":{"means":"winter without spring","effects":["over-work and gloom","harsh rules"],"your_part":"add warmth to discipline","remedies":{"people":"one relaxed social evening a week","speech":"praise as often as you correct","time":"a real weekly day off"}},"retrograde":{"means":"a judge reopening old files","effects":["old duties and debts come due","delays that repeat"],"your_part":"clear the backlog patiently","remedies":{"time":"one hour a week on old pending work","work":"keep a list of old commitments and tick one off each week","home":"repair one old thing in the house each month"}}}},"day":"Saturday","colour":"black, navy","direction":"West","vastu_tip":"Fix leaks and broken things. Keep the West clean and store no junk.","lk_pakka_ghar":[8,10],"lk_relatives":"uncles, workers, helpers","free_remedy":"Help workers and the needy on Saturday. Fix what is broken. Be punctual.","daan":"Give black sesame, mustard oil or a blanket to the poor or workers on Saturdays","seva":"Volunteer at an elder-care home or help a worker in need","worship":"Hanuman Chalisa or Dasharatha Shani Stotra on Saturdays","lal_kitab":{"1":["Avoid alcohol and meat","Offer sweetened milk at the roots of a banyan tree"],"2":["Apply a curd or milk tilak; visit a temple regularly"],"3":["Feed dogs through a shelter","Keep a dark store-room in the house","Avoid alcohol and meat"],"4":["Feed crows; give milk or rice to animals in a gaushala","Avoid alcohol; avoid laying foundations at night; avoid milk at night"],"5":["Share salty snacks with others on your child's birthday","Give almonds at a temple and keep half at home"],"6":["Feed a black dog through a shelter","Do not bring home new leather or iron goods when Saturn troubles you"],"7":["Serve a black cow through a gaushala","Avoid alcohol and adultery"],"8":["Keep a square piece of silver","Sit on a stone or wooden seat while bathing"],"9":["Work with gold or saffron, or silver or cloth, if you trade"],"10":["Visit a temple; avoid meat, alcohol and eggs","Feed the blind or give to a blind school"],"11":["Keep a vessel of water before important work","Avoid alcohol; keep a clean moral life"],"12":["Tie twelve almonds in black cloth in an iron box and keep it in a dark room","Do not start alcohol or meat"]},"lal_kitab_hi":{"1":["शराब और मांस से बचें","बरगद की जड़ में मीठा दूध चढ़ाएँ"],"2":["दही या दूध का तिलक लगाएँ; नियमित मंदिर जाएँ"],"3":["किसी शेल्टर के ज़रिए कुत्तों को खाना दें","घर में एक अँधेरा स्टोर-रूम रखें","शराब और मांस से बचें"],"4":["कौवों को खाना दें; गौशाला में जानवरों को दूध या चावल दें","शराब से बचें; रात में नींव न डलवाएँ; रात को दूध न पिएँ"],"5":["बच्चे के जन्मदिन पर दूसरों के साथ नमकीन बाँटें","मंदिर में बादाम दें और आधे घर में रखें"],"6":["किसी शेल्टर के ज़रिए काले कुत्ते को खाना दें","शनि के कष्ट के समय नया चमड़ा या लोहे का सामान घर न लाएँ"],"7":["गौशाला के ज़रिए काली गाय की सेवा करें","शराब और परस्त्री संबंध से बचें"],"8":["चाँदी का एक चौकोर टुकड़ा रखें","नहाते समय पत्थर या लकड़ी के आसन पर बैठें"],"9":["व्यापार करें तो सोना या केसर, या चाँदी या कपड़े का करें"],"10":["मंदिर जाएँ; मांस, शराब और अंडे से बचें","नेत्रहीनों को खाना दें या ब्लाइंड स्कूल में दान दें"],"11":["ज़रूरी काम से पहले पानी का बर्तन पास रखें","शराब से बचें; चरित्र साफ़ रखें"],"12":["बारह बादाम काले कपड़े में बाँधकर लोहे के डिब्बे में अँधेरे कमरे में रखें","शराब या मांस शुरू न करें"]},"lal_kitab_effect":{"1":"mixed; depends on the 3rd, 7th and 10th houses","2":"wise, kind and well-off; keep in-law ties warm","3":"good intuition; avoid alcohol and meat","4":"devoted to parents; keep the home peaceful","5":"take pride lightly; plan house-building carefully","6":"good when work is steady and marriage is not rushed","7":"very good; work with machinery or iron and a harmonious marriage","8":"family ties, especially brothers, need care","9":"success in travel, trade or engineering; helping others pays","10":"very good: money, official favour and ambition","11":"income through shrewdness; depends on Rahu and Ketu","12":"money and few enemies; keep habits clean"}},"Rahu":{"persona":{"role":"the shadow that hungers (BPHS 3: Rahu and Ketu are the army)","metaphor":"a magnifying glass and a smoke screen: ambition, foreign things and illusion","images":["a city at night full of neon","an eclipse","a smartphone that never sleeps"],"drive":"to have more, try the new and break limits","gift":"ambition, innovation, foreign links","shadow":"obsession, deception, addiction, confusion","in_charge_of":["ambition and big leaps","foreign lands and technology","in-laws and outsiders","addictions and illusions","sudden gains and sudden losses"],"element":"air (shadow)","sense":"none (shadow planet)","day":"Saturday","time":"night","worship":"Durga prayer or Om Raam Rahave Namah (with a teacher for japa)","faults":{"debilitated":{"means":"ambition in the wrong place (Rahu in Scorpio, by common tradition)","effects":["chasing hidden or risky gains","trust issues"],"your_part":"keep everything above board","remedies":{"money":"no secret deals or cash you cannot show","digital":"two-factor login and no sharing of OTPs","mind":"one honest review of your goals each month"}},"afflicted":{"means":"smoke in a closed room (Rahu joined by Mars or Saturn)","effects":["confusion, fear or sudden events","scams and wrong advice"],"your_part":"verify before you trust","remedies":{"money":"verify every payment request by phone","digital":"no screens in the last hour before sleep","home":"keep corners, toilets and drains clean and dry"}},"hidden_house":{"means":"a shadow in the hidden houses","effects":["hidden fears or habits","sudden expenses"],"your_part":"bring hidden habits into the light","remedies":{"body":"cut alcohol and tobacco; if you cannot stop, get medical help","money":"an emergency buffer before any risk","time":"no late nights out"}},"weak":{"means":"a restless shadow","effects":["scattered ambitions"],"your_part":"focus your hunger","remedies":{"work":"one big goal a year, written","digital":"one app-free day each week","mind":"before any new plan, write what you will drop for it"}},"overbright":{"means":"a spotlight that is hard to switch off","effects":["obsession and over-reach"],"your_part":"set limits on wanting","remedies":{"money":"no speculation or gambling","time":"a fixed end to the working day","giving":"join a clean-up of a public place (park, temple, street) once a month"}}}},"day":"Saturday","colour":"grey, smoky","direction":"South-West","vastu_tip":"Keep the toilet clean, dry and its door closed. Clear junk from the South-West.","lk_pakka_ghar":[12],"lk_relatives":"in-laws and maternal grandparents","free_remedy":"Keep the toilet and corners clean. Join a clean-up of a public place once a month. Om Raam Rahave Namah.","daan":"Give a blanket, coconut or black urad to the needy on Saturdays","seva":"Warn and help someone who is being drawn into a scam or bad scheme","worship":"Durga Saptashati (Argala or Kavach) or Bhairava worship on Saturdays","lal_kitab":{"1":["Wear a silver necklace","Do not accept electrical goods or blue/black clothes from in-laws"],"2":["Keep a small solid silver ball in your pocket","Use Jupiter items (gold, yellow cloth, saffron); keep good ties with your mother"],"3":["Do not keep ivory at home"],"4":["Wear silver"],"5":["Keep a small silver elephant at home","Avoid alcohol, meat and adultery"],"6":["Never harm your brothers or sisters","Care for a black dog (your own or through a shelter)"],"7":[],"8":["Keep a square piece of silver","Keep fennel under your pillow at night"],"9":["Apply a saffron tilak daily; wear a little gold","Keep good ties with your in-laws"],"10":["Keep your head covered (a cap)","Feed the blind or give to a blind school"],"11":["Drink water from a silver glass","Do not accept electrical gifts; avoid blue sapphire and ivory"],"12":["Eat meals in the kitchen","Keep fennel and rock sugar under your pillow for sleep"]},"lal_kitab_hi":{"1":["चाँदी की चेन पहनें","ससुराल से बिजली का सामान या नीले/काले कपड़े न लें"],"2":["जेब में चाँदी की एक छोटी ठोस गोली रखें","गुरु की चीज़ें (सोना, पीला कपड़ा, केसर) इस्तेमाल करें; माँ से अच्छे संबंध रखें"],"3":["घर में हाथीदाँत की चीज़ न रखें"],"4":["चाँदी पहनें"],"5":["घर में चाँदी का छोटा हाथी रखें","शराब, मांस और परस्त्री संबंध से बचें"],"6":["भाई-बहनों का कभी नुकसान न करें","काले कुत्ते की देखभाल करें (अपना या शेल्टर के ज़रिए)"],"7":[],"8":["चाँदी का एक चौकोर टुकड़ा रखें","रात को तकिए के नीचे सौंफ रखें"],"9":["रोज़ केसर का तिलक लगाएँ; थोड़ा सोना पहनें","ससुराल से अच्छे संबंध रखें"],"10":["सिर ढककर रखें (टोपी)","नेत्रहीनों को खाना दें या ब्लाइंड स्कूल में दान दें"],"11":["चाँदी के गिलास में पानी पिएँ","बिजली का सामान उपहार में न लें; नीलम और हाथीदाँत से बचें"],"12":["खाना रसोई में ही खाएँ","अच्छी नींद के लिए तकिए के नीचे सौंफ और मिश्री रखें"]},"lal_kitab_effect":{"1":"good for status and official dealings","2":"money and prestige when calm; avoid family strain","3":"progress and money; guard speech and spending by relatives","4":"intelligence and money; look after mother and home","5":"wisdom and income; give time to children and spouse","6":"intelligence and victory over rivals","7":"money, with care in marriage; avoid risky electrical trade","8":"plan for legal and unexpected costs; keep family close","9":"keep faith and family ties strong; avoid disputes","10":"respect when Saturn is well placed","11":"gains with father's support; choose friends with care","12":"restless mind and heavy spending; protect your sleep"}},"Ketu":{"persona":{"role":"the headless seeker (BPHS 3: Rahu and Ketu are the army)","metaphor":"a flag without a pole: detachment, intuition and letting go","images":["a monk's empty bowl","a flag in the wind","a dog that knows the way home"],"drive":"to let go and go inward","gift":"intuition, focus, freedom from greed","shadow":"confusion, withdrawal, sudden cuts","in_charge_of":["detachment and spirituality","past habits and endings","maternal uncles and grandchildren","sudden separations or cuts","deep, narrow skills"],"element":"fire (shadow)","sense":"none (shadow planet)","day":"Tuesday","time":"dawn","worship":"Ganesha prayer (with a teacher for japa)","faults":{"debilitated":{"means":"letting go of the wrong things (Ketu in Taurus, by common tradition)","effects":["dropping comforts or relations too fast","neglecting money"],"your_part":"stay connected while you go inward","remedies":{"money":"keep basic savings and insurance even if money feels unimportant","people":"call family regularly","mind":"ten minutes of meditation daily"}},"afflicted":{"means":"a flag torn in a storm (Ketu joined by Mars or Saturn)","effects":["sudden changes of mind","losing focus at the wrong moment"],"your_part":"slow down and stay present","remedies":{"body":"slow, careful movement in daily tasks; no rushing","mind":"one grounding practice when confused: walk, breathe, name five things you see","giving":"care for dogs through a shelter"}},"hidden_house":{"means":"a seeker in a cave","effects":["withdrawal and loneliness","hidden worries"],"your_part":"keep one door open to people","remedies":{"people":"one regular group activity","home":"a small, calm prayer or quiet corner","mind":"write down one worry and one small step for it"}},"weak":{"means":"a loose thread","effects":["lack of focus"],"your_part":"go deep in one thing","remedies":{"work":"one narrow skill, practised daily","time":"a fixed hour for one interest, same time each day","digital":"turn off notifications for deep work"}},"overbright":{"means":"a monk in a marketplace","effects":["detachment from duties"],"your_part":"balance inner and outer life","remedies":{"work":"keep daily work commitments","people":"share meals with family","money":"review household money weekly"}}}},"day":"Tuesday","colour":"brown, mixed colours","direction":"South-West (shared with Rahu)","vastu_tip":"Clean corners and drains. Keep a small, calm prayer corner.","lk_pakka_ghar":[6],"lk_relatives":"son, nephew, mama","free_remedy":"Feed a stray dog. Ganesh puja. A few minutes of silence daily.","daan":"Give a multi-coloured blanket, or support a local animal shelter","seva":"Quiet service without credit, at a temple, gurudwara or shelter","worship":"Ganesha worship; Om Gan Ganapataye Namah with slow breathing","lal_kitab":{"1":["Apply a saffron tilak","If children are troubled, give a black-and-white blanket at a temple"],"2":["Apply a turmeric or saffron tilak; visit temples and bow your head"],"3":["Apply a saffron tilak; wear a little gold"],"4":["Wear silver","Care for a dog (your own or through a shelter)"],"5":["Give milk and sugar","Follow the Jupiter remedies"],"6":["Wear a gold ring on a finger of the left hand","Care for a dog (your own or through a shelter)"],"7":["Apply a saffron tilak","Avoid false promises, pride and harsh speech"],"8":["Give a black-and-white blanket at a temple","Worship Ganesha"],"9":["Keep a small rectangular piece of gold at home","Respect elders, especially your father-in-law"],"10":["Keep honey in a silver pot at home","Follow the Moon and Jupiter remedies; stay faithful"],"11":["Care for a black dog (your own or through a shelter)"],"12":["Worship Ganesha","Keep fennel and rock sugar under your pillow for sleep"]},"lal_kitab_hi":{"1":["केसर का तिलक लगाएँ","संतान को कष्ट हो तो मंदिर में काला-सफ़ेद कंबल दें"],"2":["हल्दी या केसर का तिलक लगाएँ; मंदिर जाकर सिर झुकाएँ"],"3":["केसर का तिलक लगाएँ; थोड़ा सोना पहनें"],"4":["चाँदी पहनें","कुत्ते की देखभाल करें (अपना या शेल्टर के ज़रिए)"],"5":["दूध और चीनी दान दें","गुरु के उपाय करें"],"6":["बाएँ हाथ की उँगली में सोने की अँगूठी पहनें","कुत्ते की देखभाल करें (अपना या शेल्टर के ज़रिए)"],"7":["केसर का तिलक लगाएँ","झूठे वादे, घमंड और कड़वी बोली से बचें"],"8":["मंदिर में काला-सफ़ेद कंबल दें","गणेश जी की पूजा करें"],"9":["घर में सोने का एक छोटा आयताकार टुकड़ा रखें","बड़ों का, खासकर ससुर जी का सम्मान करें"],"10":["घर में चाँदी के बर्तन में शहद रखें","चंद्र और गुरु के उपाय करें; वफ़ादार रहें"],"11":["काले कुत्ते की देखभाल करें (अपना या शेल्टर के ज़रिए)"],"12":["गणेश जी की पूजा करें","अच्छी नींद के लिए तकिए के नीचे सौंफ और मिश्री रखें"]},"lal_kitab_effect":{"1":"hard-working and well-off; travel and transfers likely","2":"family property and fruitful travel; watch spending","3":"good children and a devout nature","4":"devout, gives sound advice; keep family peace","5":"ease with money when supported","6":"good for children and advice; avoid needless trips and disputes","7":"money and respect even from rivals; avoid false promises","8":"family stability; patience in marriage","9":"obedient and lucky; time abroad; help the maternal family","10":"luck and self-reliance","11":"very good for money","12":"money, status and charity"}}},"areas":{"self_personality":{"title":"Self, confidence, personality","practice":[{"name":"Surya arghya at sunrise","how":"daily, 40 days","tier":"D"}],"practical":"one daily commitment kept without fail; exercise; clear goals"},"health_physical":{"title":"Physical health","practice":[{"name":"Mahamrityunjaya mantra","how":"त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम्। उर्वारुकमिव बन्धनान्मृत्योर्मुक्षीय माऽमृतात्॥ (Rigveda 7.59.12) - 108 daily","tier":"C"},{"name":"Aditya Hridayam","how":"Sunday mornings","tier":"D"}],"practical":"see a qualified doctor first; follow treatment, sleep, food and movement - remedies only support"},"mental_health":{"title":"Mind, stress and emotional balance","practice":[{"name":"Om Namah Shivaya with slow breathing","how":"15 minutes every morning","tier":"D"},{"name":"Chandra mantra on Mondays","how":"108","tier":"D"}],"practical":"sleep routine, daylight, exercise, talk to someone trusted; counsellor if it persists"},"speech_communication":{"title":"Speech and communication","practice":[{"name":"Saraswati vandana","how":"daily before work","tier":"D"},{"name":"Budha mantra","how":"Wednesdays, 108","tier":"D"}],"practical":"say the point first; practise short, factual speaking; listen fully before replying"},"money_income":{"title":"Earning and income","practice":[{"name":"Sri Suktam (Lakshmi)","how":"Fridays","tier":"C"},{"name":"Kubera mantra","how":"ॐ यक्षाय कुबेराय वैश्रवणाय धनधान्याधिपतये - 108 on Thursdays","tier":"D"}],"practical":"build one steady income source; price your work properly; track every inflow"},"savings_retention":{"title":"Saving and keeping money","practice":[{"name":"Sri Suktam / Lakshmi puja","how":"Fridays","tier":"C"},{"name":"Kanakadhara Stotram","how":"Fridays","tier":"D"}],"practical":"pay yourself first: move a fixed share to savings the day income arrives; separate business and personal money"},"debt_loans":{"title":"Debt and loans","practice":[{"name":"Rin Mochan Mangal Stotra","how":"Tuesdays, 11 weeks","tier":"D"},{"name":"Hanuman Chalisa","how":"daily","tier":"D"}],"practical":"list all debts with rates; keep minimum payments current; attack the costliest first; negotiate settlements"},"expenses_losses":{"title":"Expenses and losses","practice":[{"name":"Kanakadhara Stotram","how":"Fridays","tier":"D"},{"name":"Saturday seva to workers","how":"weekly","tier":"D"}],"practical":"monthly cap on discretionary spending; 24-hour rule before any big purchase"},"career_job":{"title":"Job and career","practice":[{"name":"Surya arghya + Aditya Hridayam","how":"daily, 40 days","tier":"D"}],"practical":"update skills and CV, deliver visible results, network, apply on good days"},"business":{"title":"Business and trade","practice":[{"name":"Ganesha + Lakshmi puja at the workplace","how":"Wednesday/Friday morning","tier":"D"}],"practical":"review pricing, costs and customers; fix cash flow before expanding; written partnership terms"},"status_reputation":{"title":"Respect, status, reputation","practice":[{"name":"Surya arghya + Aditya Hridayam","how":"daily","tier":"D"}],"practical":"speak early and briefly with facts; keep every promise; visible consistent work"},"government_authority":{"title":"Dealings with government and authority","practice":[{"name":"Surya arghya","how":"daily","tier":"D"}],"practical":"keep documents complete; follow procedure; respectful persistence"},"love_romance":{"title":"Love and romance","practice":[{"name":"Shukra mantra","how":"Fridays, 108","tier":"D"},{"name":"Radha-Krishna or Gauri-Shankar worship","how":"Fridays/Mondays","tier":"C"}],"practical":"honest communication, shared time, respect boundaries"},"marriage_timing":{"title":"Getting married, delays","practice":[{"name":"Katyayani mantra (for a bride-to-be)","how":"ॐ कात्यायनि महामाये महायोगिन्यधीश्वरि। नन्दगोपसुतं देवि पतिं मे कुरु ते नमः॥ (Bhagavata 10.22.4) - 108 daily for 40 days","tier":"D"},{"name":"For a groom-to-be","how":"पत्नीं मनोरमां देहि मनोवृत्तानुसारिणीम्। तारिणीं दुर्गसंसारसागरस्य कुलोद्भवाम्॥ (Durga Saptashati, Argala) - 108 daily for 40 days","tier":"D"}],"practical":"widen the search, involve family and trusted matchmakers, meet people"},"marital_harmony":{"title":"Married life harmony","practice":[{"name":"Uma-Maheshwar puja (couple together)","how":"on a Monday or Pradosh","tier":"D"}],"practical":"weekly calm talk at a fixed time; couples counselling if conflict repeats"},"children_conception":{"title":"Having children","practice":[{"name":"Santan Gopal mantra","how":"ॐ देवकीसुत गोविन्द वासुदेव जगत्पते। देहि मे तनयं कृष्ण त्वामहं शरणं गतः॥ - 108 daily","tier":"D"}],"practical":"consult a fertility specialist; both partners' health checks"},"children_wellbeing":{"title":"Children's wellbeing and relationship","practice":[{"name":"Guru mantra / Vishnu worship","how":"Thursdays","tier":"D"}],"practical":"time and attention, encouragement, support studies"},"family_harmony":{"title":"Family peace","practice":[{"name":"Family aarti together","how":"Thursdays","tier":"C"}],"practical":"one calm family meeting a week; no money arguments at meals"},"mother":{"title":"Mother and her support","practice":[{"name":"Chandra mantra / Durga worship","how":"Mondays","tier":"D"}],"practical":"regular time, care and health checks for her"},"father":{"title":"Father and his support","practice":[{"name":"Surya arghya","how":"daily","tier":"D"},{"name":"Pitru tarpan on Amavasya (for ancestors)","how":"monthly","tier":"D"}],"practical":"respect, regular contact, help with his work or health"},"siblings":{"title":"Brothers and sisters","practice":[{"name":"Hanuman Chalisa","how":"Tuesdays","tier":"D"}],"practical":"clear money terms with siblings; regular contact"},"friends_networks":{"title":"Friends, networks, gains from people","practice":[{"name":"Ganesha worship","how":"Wednesdays","tier":"C"}],"practical":"give before asking; keep in touch; no lending to friends without terms"},"property_home":{"title":"Property and home","practice":[{"name":"A simple family prayer (Bhumi / Vastu pujan) before purchase or move, only if the family wishes; no costly ritual needed","how":"on a chosen muhurta","tier":"D"}],"practical":"legal title check; budget within means; compare 3 options; no heavy loans"},"vehicles_comforts":{"title":"Vehicles and comforts","practice":[{"name":"Shukra mantra","how":"Fridays","tier":"D"}],"practical":"buy within budget; maintain and insure"},"inheritance_sudden":{"title":"Inheritance and sudden events","practice":[{"name":"Pitru tarpan on Amavasya","how":"monthly","tier":"D"}],"practical":"clear wills and documents; insurance; emergency fund"},"education_school":{"title":"Studies and exams","practice":[{"name":"Saraswati vandana before study","how":"daily","tier":"D"}],"practical":"fixed study timetable, practice tests, sleep"},"higher_education":{"title":"Higher education and research","practice":[{"name":"Dakshinamurthy / Guru stotra","how":"Thursdays","tier":"D"}],"practical":"mentor, structured research plan, applications on time"},"luck_fortune":{"title":"Luck and fortune","practice":[{"name":"Vishnu Sahasranama","how":"Thursdays","tier":"D"}],"practical":"respect teachers and elders; act on opportunities promptly"},"spirituality":{"title":"Spiritual growth and peace","practice":[{"name":"Guru mantra / ishta devata japa","how":"daily","tier":"D"}],"practical":"fixed daily sadhana time, a trusted teacher, seva"},"legal_disputes":{"title":"Court cases and disputes","practice":[{"name":"Hanuman Chalisa","how":"daily; 7 times on Tuesdays and Saturdays","tier":"D"},{"name":"Baglamukhi worship (with a teacher)","how":"as advised","tier":"C"}],"practical":"good lawyer, documents ready, try settlement where sensible"},"enemies_competition":{"title":"Enemies and competition","practice":[{"name":"Hanuman Chalisa","how":"daily","tier":"D"}],"practical":"document everything; avoid open confrontation; build allies"},"accidents_safety":{"title":"Safety and injuries (care only)","practice":[{"name":"Hanuman Chalisa","how":"daily","tier":"D"}],"practical":"safe driving, helmets/seatbelts, rest when tired"},"travel_foreign":{"title":"Foreign travel and settling abroad","practice":[{"name":"Durga Saptashati path (Rahu)","how":"Saturdays","tier":"D"}],"practical":"documents early; language/credential tests; apply in the right window"},"separation_divorce":{"title":"Separation and divorce","practice":[{"name":"Gauri-Shankar prayer for peace of mind","how":"Mondays","tier":"D"}],"practical":"counselling, a lawyer for rights, children's wellbeing first"},"in_laws":{"title":"In-laws","practice":[],"practical":"agree boundaries as a couple first; calm, respectful, brief talks"},"intimacy_wellbeing":{"title":"Closeness and intimacy in the couple","practice":[],"practical":"talk openly, rest, health check if a physical issue, couple counselling if needed"},"elder_care":{"title":"Caring for elderly parents","practice":[],"practical":"share care among siblings in writing; medical papers, insurance and wills in order; respite for the carer"},"grief_loss":{"title":"Grief and loss","practice":[{"name":"Gita chapter 2 reading","how":"daily","tier":"D"}],"practical":"talk to people you trust, grief support, routines, see a doctor if sleep or appetite fail for weeks"},"loneliness":{"title":"Loneliness and isolation","practice":[],"practical":"one regular group activity; call one person a day; volunteer"},"addiction_recovery":{"title":"Addiction and recovery","practice":[],"practical":"doctor or de-addiction centre; support group; remove triggers; a person to call"},"sleep_recovery":{"title":"Sleep and recovery","practice":[],"practical":"fixed wake time, no screens in bed, daylight in the morning"},"fitness_nutrition":{"title":"Fitness and food","practice":[],"practical":"150 minutes of movement a week, strength twice, plain home food"},"burnout_stress":{"title":"Work stress and burnout","practice":[],"practical":"fixed off-hours, one day off, talk to your manager about load, real breaks"},"healthy_ageing":{"title":"Healthy ageing","practice":[],"practical":"yearly check-ups, strength and balance exercise, social ties"},"domestic_safety":{"title":"Safety at home (abuse, threats)","practice":[],"practical":"call 112 in danger; Women Helpline 181; a safe person and a safe place; keep documents ready"},"fraud_cyber":{"title":"Fraud and online safety","practice":[],"practical":"two-factor login, never share OTPs, verify every payment request by phone"},"insurance_protection":{"title":"Insurance and protection","practice":[],"practical":"health and term cover first; an emergency fund of 3-6 months"},"tax_compliance":{"title":"Tax and paperwork","practice":[],"practical":"file on time with a qualified accountant; keep every receipt"},"inheritance_disputes":{"title":"Inheritance and family property disputes","practice":[],"practical":"papers in order, a lawyer, written settlement among heirs"},"home_construction":{"title":"Building or renovating a home","practice":[{"name":"A simple family Bhumi pujan before starting, only if the family wishes; no costly ritual needed","how":"on a chosen muhurta","tier":"D"}],"practical":"approved plan, licensed contractor, written contract, 15% buffer"},"rental_tenancy":{"title":"Renting and tenancy","practice":[],"practical":"registered rent agreement, police verification, receipts for every payment"},"relocation":{"title":"Moving city","practice":[],"practical":"job or school fixed first, one visit before moving, budget for 3 months"},"immigration_settlement":{"title":"Settling abroad (visa, residence)","practice":[],"practical":"official channels only, licensed advisers, documents and language tests early"},"entrepreneurship":{"title":"Starting a venture","practice":[],"practical":"test with real customers before quitting; 12 months' cash; written partner terms"},"leadership":{"title":"Leadership and managing people","practice":[],"practical":"clear goals, weekly one-to-ones, credit given in public, feedback in private"},"sales_negotiation":{"title":"Sales and negotiation","practice":[],"practical":"prepare your walk-away number; listen first; follow up in writing"},"public_image_online":{"title":"Public image, social media, persona","practice":[],"practical":"post one useful thing on a fixed schedule; never argue in public; protect your accounts"},"competitive_exams":{"title":"Competitive exams","practice":[],"practical":"mock tests every week, error log, spaced revision, sleep before the exam"},"creative_expression":{"title":"Creative work (art, writing, music)","practice":[{"name":"Saraswati vandana before practice","how":"daily","tier":"D"}],"practical":"a daily practice block; finish and share small pieces"},"purpose_meaning":{"title":"Purpose and meaning","practice":[],"practical":"write what matters most to you; give one hour a week to it"},"community_belonging":{"title":"Community and belonging","practice":[],"practical":"one group that meets regularly (worship, sport, volunteer)"},"service_giving":{"title":"Service and giving","practice":[],"practical":"a fixed small share of income or time for a cause you check first"},"pets_animals":{"title":"Pets and animal care","practice":[],"practical":"a vet you trust, vaccinations, daily walks"},"productivity_time":{"title":"Time and productivity","practice":[],"practical":"plan tomorrow tonight; one deep-work block a day; phone in another room"},"general":{"title":"Overall wellbeing","practice":[{"name":"Daily prayer of your ishta devata","how":"morning","tier":"D"}],"practical":"sleep, health, savings and relationships basics"}},"lal_kitab_general":["Eat meals in the kitchen, not in bed; clear out long-unused things (Rahu)","Respect elders and teachers; do not upset your father (Jupiter)","Keep a pot of water by your bed at night and pour it on a plant in the morning","Set aside a small share of your meal for animals, through a shelter or gaushala"],"scouted":[{"handle":"jaimadaanofficial","reel":"DgpbE7gxvA6","planet":null,"problem":"money","remedy":"Sit facing west while eating meals; east is advised for long life","claim":"eating direction shapes prosperity, fame or long life","lang":"en","seen":"2026-12-10","nearest":"lal_kitab:Saturn:8","score":0.13,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Free; eating-direction rule is in Dharmashastra (east for long life, west for prosperity).","tradition":"Dharmashastra / Vastu","source_url":"https://www.wisdomlib.org/hinduism/book/manusmriti-with-the-commentary-of-medhatithi/d/doc145642.html"}},{"handle":"gurudev.g.d.vashist","reel":"DguGai1BQvS","planet":"Mars","problem":"family","remedy":"Forgive your brother's mistakes and hug him again after any quarrel","claim":"makes a weak Mars good and strong","lang":"hi","seen":"2026-12-10","nearest":"lal_kitab:Mars:9","score":0.2,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Free good conduct; brothers are Mars's karaka in Jyotish.","tradition":"Jyotish (Mars = siblings) / good conduct","source_url":""}},{"handle":"astro_parduman","reel":"DgubhW5P0_R","planet":"Sun","problem":"general","remedy":"Leo sign people give jaggery (gud) in charity to please the Sun","claim":"brings positivity, happiness and prosperity","lang":"hinglish","seen":"2026-12-10","nearest":"lal_kitab:Jupiter:2","score":0.18,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Cheap; giving jaggery for the Sun is a known Lal Kitab and folk daan.","tradition":"Lal Kitab / folk daan","source_url":""}},{"handle":"siddha_jyotish_guru","reel":"DgSUT06AbRh","planet":null,"problem":"enemies","remedy":"Remember Lord Ram and recite the Sundarkand chaupai beginning 'prabisi nagar keeje sab kaaja'","claim":"turns hostility from close people into friendship","lang":"hi","seen":"2026-12-11","nearest":"catalog:Moon_persona_84cafc","score":0.11,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Free; well-known Ramcharitmanas (Sundarkand) chaupai whose next line itself speaks of foes turning friendly.","tradition":"Ramcharitmanas recitation","source_url":""}},{"handle":"siddha_jyotish_guru","reel":"DgRx_0iFZbl","planet":null,"problem":"home peace","remedy":"In Agahan month, blow the shankh, bathe the deity with its water chanting Om Namo Narayanaya, sprinkle it around home","claim":"brings Vishnu's blessing to the household","lang":"hi","seen":"2026-12-11","nearest":"lal_kitab:Sun:6","score":0.18,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Traditional Vishnu worship in Margashirsha; free only if a shankh is already at home (do not buy one for this).","tradition":"Vaishnava folk practice","source_url":""}},{"handle":"siddha_jyotish_guru","reel":"DgRIwaEjX89","planet":"Saturn","problem":"saturn trouble","remedy":"On Saturday offer two pinches of black sesame on a Shivling, then a slow water stream, chanting Om Namah Shivaya","claim":"Shiva devotees are spared Saturn's troubles","lang":"hi","seen":"2026-12-11","nearest":"catalog:Moon_worship_7e8a6c","score":0.16,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"A pinch of black til and water on a Shivling on Saturday is a common, cheap Shani-Shiva practice.","tradition":"Shaiva folk practice / Shani remedy","source_url":""}},{"handle":"siddha_jyotish_guru","reel":"DgPvbWYEQ9v","planet":null,"problem":"money","remedy":"Every Friday evening light a ghee diya and recite the Shri Sukta line 'taam ma aavaha jaatavedo'","claim":"money stops slipping away and stays","lang":"hi","seen":"2026-12-11","nearest":"catalog:Jupiter_space_73aa7d","score":0.13,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Cheap; ghee diya with a Shri Sukta verse on Friday is standard Lakshmi worship.","tradition":"Rigveda Khila Shri Sukta / folk practice","source_url":""}},{"handle":"thehopetarot","reel":"DguNh2QoSTI","planet":null,"problem":"marriage","remedy":"On Vivah Panchami (14 Dec) worship Shri Ram and Mata Sita together and pray for a good life partner","claim":"brings a loving partner and a happy marriage","lang":"en","seen":"2026-12-12","nearest":"catalog:Jupiter_persona_c6d319","score":0.17,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Free; worship of Ram-Sita on Vivah Panchami is the festival's own tradition (prayer, not a promise).","tradition":"Vaishnava festival practice","source_url":""}},{"handle":"ashajainvaastu","reel":"DghL1MihLpj","planet":null,"problem":"growth","remedy":"If 5 or 8 is missing from the birth date, keep plants and walk barefoot on grass","claim":"balances the earth element and helps life move forward","lang":"hi","seen":"2026-12-13","nearest":"catalog:Jupiter_assets_f2b9cd","score":0.2,"review":{"date":"2026-12-13","verdict":"ACCEPT","why":"Free and healthy; plants and walking on grass are plain good conduct (numerology framing only).","tradition":"Numerology / good conduct","source_url":""}},{"handle":"bestfuture6","reel":"Dg2RfGTSRy7","planet":null,"problem":"business","remedy":"Keep broad-leaf plants in the east direction of the home or office","claim":"grows business contacts and new openings","lang":"hi","seen":"2026-12-14","nearest":"lal_kitab:Sun:5","score":0.4,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Cheap or free; healthy green plants in the east is a common Vastu guideline.","tradition":"Vastu","source_url":"https://www.godrejproperties.com/blog/the-energy-of-plants-vastu-tips-for-indoor-greenery"}},{"handle":"officiallovegautam","reel":"Dgz4_PBToOb","planet":null,"problem":"general","remedy":"Chant the mantra of the deity ruling your lagna lord's nakshatra and live by that star's nature daily","claim":"clears stuck work, life becomes orderly","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"catalog:Venus_speech_b04bc8","score":0.14,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Free; worship of the nakshatra deity is standard Jyotish practice, no fear or guarantee.","tradition":"Jyotish (nakshatra devata)","source_url":"https://en.wikipedia.org/wiki/Uttara_Ashadha"}},{"handle":"officiallovegautam","reel":"DgcM4boTiXo","planet":null,"problem":"general","remedy":"Worship the deities of your Parama Mitra stars (9th, 18th, 27th from birth star)","claim":"very beneficial","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"negative","score":0.23,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Free; Parama Mitra is the 9th tara in Tara Bala, and honouring nakshatra deities is traditional.","tradition":"Jyotish (Tara Bala)","source_url":"https://jagannathhora.com/tara-bala-chandra-bala/"}},{"handle":"officiallovegautam","reel":"DgKnZqwzBX0","planet":null,"problem":"money","remedy":"On Naidhana-tara days avoid lending, borrowing and big purchases; remember your birth-star deity","claim":"avoids loss and obstacles","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"lal_kitab:Venus:10","score":0.12,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Free; Tara Bala marks the 7th (Naidhana) tara as unfit for new money dealings; prudent caution.","tradition":"Jyotish muhurta (Tara Bala)","source_url":"https://jagannathhora.com/tara-bala-chandra-bala/"}},{"handle":"officiallovegautam","reel":"Dd8ZGwSzxXE","planet":null,"problem":"debt","remedy":"Do free volunteer service regularly when 6th-house matters (debt, enemies) trouble you","claim":"wakes Harsha yoga","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"catalog:Ketu_legacy_04c1e6","score":0.14,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Free seva; ties to Harsha (Viparita Raja) yoga and is plain good conduct.","tradition":"Jyotish / seva","source_url":"https://www.onlinejyotish.com/free-astrology/astrology-lessons/lesson_94.php"}},{"handle":"officiallovegautam","reel":"Dd8ZGwSzxXE","planet":null,"problem":"general","remedy":"Keep your goals secret until they are done","claim":"wakes Sarala yoga","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"lal_kitab:Moon:7","score":0.2,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Free; discretion about plans is plain good conduct (also in niti texts).","tradition":"good conduct / niti","source_url":"https://www.onlinejyotish.com/free-astrology/astrology-lessons/lesson_94.php"}},{"handle":"officiallovegautam","reel":"Dd8ZGwSzxXE","planet":null,"problem":"money","remedy":"Give anonymous charity, for example at hospitals","claim":"wakes Vimala yoga, cuts losses","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"lal_kitab:Jupiter:2","score":0.29,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Gupt daan is a long-standing tradition; can be any small amount.","tradition":"Dharmashastra (gupt daan)","source_url":"https://www.onlinejyotish.com/free-astrology/astrology-lessons/lesson_94.php"}},{"handle":"officiallovegautam","reel":"DewqWRYTkxs","planet":null,"problem":"money","remedy":"Ardra star: worship Shiva and chant Shiva Sahasranama","claim":"raises income","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"lal_kitab:Jupiter:7","score":0.29,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Free; Rudra/Shiva is the deity of Ardra, Shiva Sahasranama recitation is traditional.","tradition":"Jyotish (nakshatra devata)","source_url":"https://en.wikipedia.org/wiki/Uttara_Ashadha"}},{"handle":"officiallovegautam","reel":"DewqWRYTkxs","planet":"Jupiter","problem":"money","remedy":"Pushya star: water a peepal tree and honour your teacher","claim":"raises income","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"lal_kitab:Jupiter:12","score":0.36,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Free; Brihaspati rules Pushya, watering peepal and honouring the guru are classic Jupiter remedies.","tradition":"Jyotish / Lal Kitab","source_url":"https://en.wikipedia.org/wiki/Uttara_Ashadha"}},{"handle":"officiallovegautam","reel":"DewqWRYTkxs","planet":null,"problem":"money","remedy":"Magha star: touch elders' feet and give kheer","claim":"raises income","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"lal_kitab:Moon:4","score":0.25,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Under Rs 100; Pitris rule Magha, respecting elders and giving kheer are traditional.","tradition":"Jyotish (nakshatra devata)","source_url":"https://en.wikipedia.org/wiki/Uttara_Ashadha"}},{"handle":"officiallovegautam","reel":"DewqWRYTkxs","planet":null,"problem":"money","remedy":"Uttara Ashadha star: worship Ganesha and donate grain","claim":"raises income","lang":"hinglish","seen":"2026-12-15-lovegautam","nearest":"lal_kitab:Mars:6","score":0.25,"review":{"date":"2026-12-20","verdict":"ACCEPT","why":"Under Rs 100; Ganesha worship and grain daan are common folk nakshatra remedies.","tradition":"Jyotish / folk","source_url":"https://en.wikipedia.org/wiki/Uttara_Ashadha"}}],"never_advise":[{"handle":"astroindia666","reel":"DgxKFFlPEsY","planet":null,"problem":"child studies","remedy":"Avoid buying a black or blue school bag for a child","claim":"these colours may hurt the child's studies","lang":"hi","seen":"2026-12-11","why_negative":["costly ritual or product"]},{"handle":"harekrishnavastutips","reel":"DgxHr08xdiu","planet":null,"problem":"money","remedy":"Wear the gemstone of your birth rashi","claim":"makes you wealthy","lang":"hi","seen":"2026-12-11","why_negative":["gemstone"]},{"handle":"ritumagicdivine","reel":"DgzERteui2F","planet":null,"problem":"money","remedy":"Drink water daily from a branded crystal 'money magnet' bottle sold by a partner shop","claim":"attracts money with every sip","lang":"en","seen":"2026-12-12","why_negative":["costly ritual or product"]},{"handle":"astro_parduman","reel":"Dg60j2LNF9d","planet":null,"problem":"money","remedy":"Keep a bhojpatra Shri Lakshmi yantra in the locker, safe or shop cash counter","claim":"invites Lakshmi's grace and prosperity","lang":"hi","seen":"2026-12-15","why_negative":["costly ritual or product"]},{"handle":"officiallovegautam","reel":"DewqWRYTkxs","planet":null,"problem":"money","remedy":"Ashlesha star: worship Shiva and float a pair of silver snakes in water","claim":"raises income","lang":"hinglish","seen":"2026-12-15-lovegautam","why_negative":["into water"]},{"handle":"magical_powerd","reel":"Dg-Bjy2TByT","planet":null,"problem":"money","remedy":"Keep a small red cloth pouch of rice inside the kitchen grain container","claim":"the home never runs short of food or money","lang":"hi","seen":"2026-12-18","why_negative":["costly ritual or product"]},{"handle":"officiallovegautam","reel":"DY1n_IsT3mb","planet":"Ketu","problem":"Ashwini birth star, obstacles in life","remedy":"Donate medicines or medical help to the poor on Tuesdays","claim":"teacher guarantees it ('yakeen maniye'); the guarantee is not passed on","lang":"hi","seen":"2026-12-21-knowledge","why_negative":["guarantee"]}],"transit":{"care":{"Jupiter":"Over-confidence and over-spending around","Ketu":"Losing interest and giving up early in","Rahu":"Over-ambition, risky bets and confusion around","Saturn":"Shortcuts, delay and heaviness around"},"use":{"Jupiter":"Say yes to learning, advice and growth in","Ketu":"Simplify and clear out what is not needed in","Rahu":"Bold, well-planned steps work in","Saturn":"Steady, patient work pays in"},"leave":{"Jupiter":"Over-promising and loose spending around","Ketu":"Half-finished efforts and neglect of","Rahu":"Restless chasing and comparison around","Saturn":"Pending duties and the heaviness around"}},"trees":{"nakshatra":["Amla (Kuchla, the traditional Ashwini tree, is poisonous, so Amla is suggested instead)","Amla (Indian gooseberry)","Gular (cluster fig)","Jamun","Khair (cutch tree)","Agar (agarwood)","Bamboo","Peepal","Nagkesar","Banyan","Palash (flame of the forest)","Pakar (a fig tree)","Chameli (jasmine) or Neem","Bel","Arjun","Kaith (wood apple)","Bakul (maulsari)","Cane or Semal (regional lists differ)","Sal","Jal-vetas (willow) or Giloy","Kathal (jackfruit)","Bel (Aak, the traditional Shravana plant, has harmful latex, so Bel is suggested instead)","Shami","Kadamb","Mango (regional lists differ)","Neem (regional lists differ)","Mahua"],"planet":{"Sun":"Bel (the traditional Aak has harmful latex, so Bel is suggested instead)","Moon":"Palash","Mars":"Khair","Mercury":"Apamarg (chirchita)","Jupiter":"Peepal","Venus":"Gular (cluster fig)","Saturn":"Shami","Rahu":"Durva grass","Ketu":"Kusha grass"},"safety":"toxic traditional plants (Kuchla, Aak) are replaced by safe trees"}};
const BIRTH_PANCHANG = {"_source":{"text":"Mansagari (Manasagari Paddhati), with the Hindi tika of Vanshidhar; birth results (janma phala) of tithi, vara, nakshatra, yoga and karana","copy":"archive.org item manasagari-paddhati-with-hindi-tika-vanshidhar_202401 (OCR text)","tier":"B","note":"Translated from the OCR text, not yet checked line by line against the printed book. 'gifts' and 'watch' are the verse's own traits in plain words; 'sensitive' items (harm to mother, short life, illness, poison) are kept for the astrologer only and never printed for the client; a verse's 'watch' is shown as a watch-point, never as a verdict."},"yoga":[{"name":"Vishkambha","verse":"विष्कम्भजातो मनुजो रूपवान्भाग्यवान्भवेत्","literal":"Handsome and fortunate, adorned with many ornaments, of great wisdom and skill.","gifts":["good looks","good fortune","great wisdom and skill"],"watch":[],"sensitive":[]},{"name":"Priti","verse":"प्रीतियोगे समुत्पन्नो योषितां वल्लभो भवेत्","literal":"Beloved of women, knows the essence of things, highly enthusiastic, self-interested, always active.","gifts":["liked by others","grasps the heart of a matter","great enthusiasm","always active"],"watch":["looking after own interest first"],"sensitive":[]},{"name":"Ayushman","verse":"आयुष्मान्नामयोगे च जातो मानी धनी कविः","literal":"Proud, wealthy, a poet, long-lived, strong, victorious in battle.","gifts":["wealth","a poet's mind","strength","wins contests"],"watch":["pride"],"sensitive":[]},{"name":"Saubhagya","verse":"सौभाग्ये च समुत्पन्नो राजमन्त्री स जायते","literal":"Becomes a royal counsellor, skilled in all undertakings, beloved of women.","gifts":["trusted adviser to people in power","skilled at every undertaking","liked by others"],"watch":[],"sensitive":[]},{"name":"Shobhana","verse":"शोभने शोभनो बालो बहुपुत्रकलत्रवान्","literal":"Handsome, with many sons and wives, keen for battle, anxious in all undertakings.","gifts":["good looks","a large family","ready to fight for a cause"],"watch":["worry in every undertaking"],"sensitive":[]},{"name":"Atiganda","verse":"अतिगण्डे च यो जातो मातृहन्ता भवेच्च सः","literal":"Said to harm his mother; if born in the ganda-anta portion, to harm his family.","gifts":[],"watch":[],"sensitive":["the verse forecasts harm to mother and family"]},{"name":"Sukarma","verse":"सुकर्मनामयोगे तु सुकर्मा जायते नरः","literal":"Does good deeds, loved by all, gentle, passionate, fond of pleasure, very virtuous.","gifts":["good deeds","loved by all","gentle","very virtuous"],"watch":["fondness for pleasure"],"sensitive":[]},{"name":"Dhriti","verse":"धृतिमान् धृतियोगे च कीर्तिपुष्टिधनान्वितः","literal":"Steady, with fame, nourishment and wealth, fortunate, happy, handsome, learned, virtuous.","gifts":["steadiness","fame and wealth","happiness","learning","virtue"],"watch":[],"sensitive":[]},{"name":"Shula","verse":"शूले शूलव्यथायुक्तो धार्मिकः शास्त्रपारगः","literal":"Afflicted by sharp pains, religious, master of scripture, skilled in knowledge and wealth, performs sacrifices.","gifts":["religious","master of scripture","skilled with knowledge and money"],"watch":[],"sensitive":["the verse names sharp bodily pains"]},{"name":"Ganda","verse":"गण्डे गण्डव्यथायुक्तो बहुकेशो महाशिराः","literal":"Afflicted by swellings, much hair, large head, short body, a great hero, many enjoyments, firm in vows.","gifts":["courage","enjoys life","keeps promises"],"watch":[],"sensitive":["the verse names swellings"]},{"name":"Vriddhi","verse":"वृद्धियोगे सुरूपश्च बहुपुत्रकलत्रवान्","literal":"Good-looking, many sons and wives, wealthy, an enjoyer, strong.","gifts":["good looks","a large family","wealth","strength"],"watch":[],"sensitive":[]},{"name":"Dhruva","verse":"ध्रुवयोगे च दीर्घायुः सर्वेषां प्रियदर्शनः","literal":"Long-lived, pleasing to all, steady in action, very strong, of firm intellect.","gifts":["pleasing to all","steady in action","strength","a firm mind"],"watch":[],"sensitive":[]},{"name":"Vyaghata","verse":"व्याघातयोगजातश्च सर्वज्ञः सर्वपूजितः","literal":"Knows much, honoured everywhere, completes every task, famous in all works.","gifts":["wide knowledge","honoured by people","finishes what is started","known for the work done"],"watch":[],"sensitive":[]},{"name":"Harshana","verse":"हर्षणे जायते लोके महाभाग्यो नृपप्रियः","literal":"Very fortunate, dear to rulers, always cheerful, wealthy, learned in Vedas and sciences.","gifts":["great good fortune","liked by people in power","always cheerful","wealth","learning"],"watch":[],"sensitive":[]},{"name":"Vajra","verse":"वज्रयोगे वज्रमुष्टिः सर्वविद्याकलापारगः","literal":"Strong-fisted, master of all knowledge and arts, rich in grain, knows the truth, very brave.","gifts":["a strong grip on things","many skills","plenty","sees the truth","bravery"],"watch":[],"sensitive":[]},{"name":"Siddhi","verse":"सिद्धियोगे समुत्पन्नः सर्वसिद्धियुतो भवेत्","literal":"Has every accomplishment, a giver and enjoyer, happy, handsome; also subject to grief and illness.","gifts":["succeeds at what is taken up","generous","happy"],"watch":["phases of sadness"],"sensitive":["the verse names illness"]},{"name":"Vyatipata","verse":"व्यतीपाते नरो जातो महाकष्टेन जीवति","literal":"Lives through great hardship; if fortune allows, becomes an excellent person.","gifts":["can become an excellent person"],"watch":["life asks for much effort"],"sensitive":[]},{"name":"Variyan","verse":"वरीयान्नामयोगे च वरिष्ठो जायते नरः","literal":"Excellent among people, skilled in crafts, arts, singing and dance.","gifts":["stands out among people","skilled in crafts and arts","music and dance"],"watch":[],"sensitive":[]},{"name":"Parigha","verse":"परिघे च नरो जातः स्वकुलोन्नतिकारकः","literal":"Raises the family's standing, knows scripture, a poet, eloquent, generous, an enjoyer, speaks pleasantly.","gifts":["raises the family's name","knows scripture","a gift for words","generous","pleasant speech"],"watch":[],"sensitive":[]},{"name":"Shiva","verse":"शिवयोगे नरो जातः सर्वकल्याणभाजनः","literal":"A vessel of all welfare, wise, always of good intellect.","gifts":["good things come to this person","wisdom","a sharp mind"],"watch":[],"sensitive":[]},{"name":"Siddha","verse":"सिद्धयोगे सिद्धिदाता मन्त्रसिद्धिप्रवर्तकः","literal":"Gives success to others, succeeds with mantra, with good companionship and prosperity.","gifts":["helps others succeed","success in prayer and mantra","prosperity"],"watch":[],"sensitive":[]},{"name":"Sadhya","verse":"साध्ये मानसिकी सिद्धिर्यशोऽशेषसुखागमः","literal":"Achieves what the mind sets, famous, very happy, works slowly, well known, a friend to all.","gifts":["gets what the mind is set on","good name","happiness","friend to all"],"watch":["slow pace of work"],"sensitive":[]},{"name":"Shubha","verse":"शुभे शुभशतैर्युक्तो धनवानपि जायते","literal":"Blessed with many good things, wealthy, learned, a giver, respects the learned.","gifts":["many good things in life","wealth","learning","generosity"],"watch":[],"sensitive":[]},{"name":"Shukla","verse":"शुक्ले सर्वकलायुक्तः सर्वार्थज्ञानवान्भवेत्","literal":"Skilled in all arts, understands every aim, a poet, powerful, wealthy, loved by all.","gifts":["many skills","understands what matters","a poet's mind","influence","wealth","loved by all"],"watch":[],"sensitive":[]},{"name":"Brahma","verse":"ब्रह्मयोगे महाविद्वान् वेदशास्त्रपरायणः","literal":"A great scholar, devoted to scripture and to spiritual knowledge, skilled in all tasks.","gifts":["deep learning","spiritual knowledge","skilled at all tasks"],"watch":[],"sensitive":[]},{"name":"Indra","verse":"ऐन्द्रे भूपकुले जातो राजा भवति निश्चयः","literal":"If born in a ruling family, becomes a ruler; happy, an enjoyer, virtuous; the verse also says short-lived.","gifts":["leadership","happiness","virtue"],"watch":[],"sensitive":["the verse says short-lived"]},{"name":"Vaidhriti","verse":"वैधृतौ जायते यस्तु निरुत्साही बुभुक्षितः","literal":"Lacks enthusiasm and is always hungry; pleases people yet becomes disliked.","gifts":["tries to please people"],"watch":["low enthusiasm","feeling unappreciated despite effort"],"sensitive":[]}],"karana":[{"name":"Bava","verse":"बवाख्ये करणे जातो","literal":"Proud, devoted to dharma, does auspicious deeds, steady in work.","gifts":["devoted to dharma","good deeds","steady at work"],"watch":["pride"],"sensitive":[]},{"name":"Balava","verse":"बालवाख्ये नरो जातः","literal":"Goes on pilgrimages and serves the gods; learning, wealth, happiness; respected by rulers.","gifts":["faith and pilgrimage","learning","wealth","respected by people in power"],"watch":[],"sensitive":[]},{"name":"Kaulava","verse":"कौलवाख्ये तु जातस्य","literal":"Gets along with all people and keeps good friends.","gifts":["gets along with everyone","good friendships"],"watch":[],"sensitive":[]},{"name":"Taitila","verse":"तैतिले करणे जातः सौभाग्य","literal":"Fortunate and wealthy, loved by all, has fine possessions.","gifts":["good fortune","wealth","loved by all"],"watch":[],"sensitive":[]},{"name":"Gara","verse":"गराख्ये कृषिकर्मा च गृहकार्य","literal":"Works the land and the household; gets what is wanted through great effort.","gifts":["hard-working","practical, home and land work"],"watch":["results come only through great effort"],"sensitive":[]},{"name":"Vanija","verse":"वाणिज्ये करणे जातो वाणिज्येनैव जीवति","literal":"Lives by trade; gets what is wanted through travel to other places.","gifts":["a trader's mind","gains through travel"],"watch":[],"sensitive":[]},{"name":"Vishti","verse":"अशुभारम्भशीलश्च परदाररतः","literal":"Starts ill-advised ventures; drawn to others' spouses; skilled with poisons.","gifts":[],"watch":["starting things without thinking them through","loyalty in relationships"],"sensitive":["the verse names poison"]},{"name":"Shakuni","verse":"शकुनौ करणे जातः पौष्टिकादि","literal":"Does strengthening rites, skilled with medicines, may earn as a healer.","gifts":["skill with medicines and healing"],"watch":[],"sensitive":[]},{"name":"Chatushpada","verse":"चतुष्पादे करणे जातो देवद्विजरतः","literal":"Devoted to gods and the learned; works with and cares for animals.","gifts":["devotion","care for animals"],"watch":[],"sensitive":[]},{"name":"Naga","verse":"नागे च करणे जातो","literal":"Favours lowly company, does harsh work, has poor luck and restless eyes.","gifts":["can do hard work"],"watch":["the company kept","luck needs effort","restlessness"],"sensitive":[]},{"name":"Kimstughna","verse":"किंस्तुघ्नकरणे जातः शुभकर्मरतः","literal":"Devoted to good deeds; gains contentment, nourishment, good fortune and success.","gifts":["good deeds","contentment","good fortune","success"],"watch":[],"sensitive":[]}],"vara":[{"name":"Sunday","verse":"पित्ताधिकोऽतिचतुरस्तेजस्वी","literal":"Fiery constitution, very clever, bright, fond of a fight, an eager and generous giver.","gifts":["very clever","bright presence","generous giver"],"watch":["quick to fight"],"sensitive":[]},{"name":"Monday","verse":"मतिमान्प्रियवाक् शान्तो","literal":"Intelligent, sweet-spoken, calm, serves people in power, same in joy and sorrow, wealthy.","gifts":["intelligence","sweet speech","calm","steady in joy and sorrow","wealth"],"watch":[],"sensitive":[]},{"name":"Tuesday","verse":"वक्रबुद्धिर्नृपजीवी रणोत्साही","literal":"Sharp (and crooked) mind, lives by service to rulers, eager for battle, mighty, a commander or protector of family.","gifts":["courage","strength","protects the family","leadership"],"watch":["a crooked turn of mind"],"sensitive":[]},{"name":"Wednesday","verse":"लिपिलेखनजीवी स्यात्प्रियवाक्","literal":"Lives by writing, sweet-spoken, learned, good-looking, wealthy.","gifts":["writing and paperwork","sweet speech","learning","wealth"],"watch":[],"sensitive":[]},{"name":"Thursday","verse":"धनविद्यागुणोपेतो विवेकी","literal":"Wealth, learning and virtue; discerning, respected; a teacher or minister.","gifts":["wealth","learning","good judgement","respect","teacher or adviser"],"watch":[],"sensitive":[]},{"name":"Friday","verse":"चलचित्तः सुरद्वेषी धनक्रीडारतः","literal":"Restless mind, loves play and games of money; intelligent, good-looking, eloquent; the verse also says averse to the gods.","gifts":["intelligence","good looks","a gift for words"],"watch":["a restless mind","love of gambling and play"],"sensitive":[]},{"name":"Saturday","verse":"स्थिरवाक् क्रूरः","literal":"Steady in speech but harsh, troubled mind, brave (rest of the verse unreadable in the copy used).","gifts":["steady words","bravery"],"watch":["harsh speech","a troubled mind"],"sensitive":[]}],"tithi_group":[{"name":"Nanda","verse":"नन्दातिथौ नरो जातो महामानी च कोविदः","literal":"Proud, learned, devoted to gods, wise, well liked.","gifts":["learning","devotion","wisdom","well liked"],"watch":["pride"],"sensitive":[],"tithis":[1,6,11]},{"name":"Bhadra","verse":"भद्रातिथौ बन्धुमान्यो","literal":"Honoured by relatives, serves people in power, wealthy, fears the world's ups and downs, seeks the highest.","gifts":["honoured by relatives","wealth","spiritual search"],"watch":[],"sensitive":[],"tithis":[2,7,12]},{"name":"Jaya","verse":"जयातिथौ राजपूज्यः पुत्रपौत्रादि","literal":"Honoured by people in power, children and grandchildren, brave, calm, long-lived, perceptive.","gifts":["respected","family grows","bravery","calm","perceptive"],"watch":[],"sensitive":[],"tithis":[3,8,13]},{"name":"Rikta","verse":"रिक्तातिथौ वितर्कज्ञः प्रमादी","literal":"Thoughtful but careless, criticises elders, lustful, learned in scripture.","gifts":["a thinker","learned"],"watch":["carelessness","criticising elders","desire"],"sensitive":[],"tithis":[4,9,14]},{"name":"Purna","verse":"पूर्णातिथौ धनैः पूर्णो वेदशास्त्र","literal":"Full of wealth, knows the Vedas and their meaning, truthful, pure-minded, wise.","gifts":["wealth","learning","truthful","pure mind","wisdom"],"watch":[],"sensitive":[],"tithis":[5,10,15]}],"tithi":[{"name":"Pratipada","verse":"क्रूरसङ्गो धनैर्हीनः","literal":"Keeps cruel company, short of money, troubles the family, falls into vices.","gifts":[],"watch":["the company kept","money","family friction","bad habits"],"sensitive":[]},{"name":"Dvitiya","verse":"परदाररतो नित्यं सत्यशौचविवर्जितः","literal":"Drawn to others' spouses, lacks truth and purity, steals, lacks affection.","gifts":[],"watch":["loyalty in relationships","truthfulness","honesty with money","warmth"],"sensitive":[]},{"name":"Tritiya","verse":"अचेतनोऽतिविकलो निर्द्रव्यः","literal":"Dull-witted, very unsettled, without money, quarrels with others.","gifts":[],"watch":["focus","money","quarrels"],"sensitive":[]},{"name":"Chaturthi","verse":"महाभोगी च दाता च मित्रस्नेही","literal":"Enjoys much, gives generously, loves friends, clever, with wealth and children.","gifts":["enjoys life","generous","loves friends","clever","wealth and children"],"watch":[],"sensitive":[]},{"name":"Panchami","verse":"व्यवहारी गुणग्राही पितृमात्रोश्च","literal":"Practical, values good qualities, protects parents, generous, cares for the body.","gifts":["practical","values goodness","looks after parents","generous"],"watch":[],"sensitive":[]},{"name":"Shashthi","verse":"नानादेशाभिगामी च सदा कलहकारकः","literal":"Travels to many places, always quarrelling, looks after own belly.","gifts":["travel to many places"],"watch":["quarrels","thinking of self first"],"sensitive":[]},{"name":"Saptami","verse":"अल्पतोषी च तेजस्वी सौभाग्य","literal":"Easily satisfied, bright, fortunate, virtuous, has sons.","gifts":["content with little","bright presence","good fortune","virtue","children"],"watch":[],"sensitive":[]},{"name":"Ashtami","verse":"धार्मिकः सत्यवादी च दाता","literal":"Righteous, truthful, generous, enjoys life, kind, skilled in all work.","gifts":["righteous","truthful","generous","kind","skilled"],"watch":[],"sensitive":[]},{"name":"Navami","verse":"देवताराधकः पुत्री धनस्त्रीसक्तमानसः","literal":"Worships the gods, has sons, mind set on wealth and women, devoted to scripture.","gifts":["devotion","children","learning"],"watch":["attachment to money and desire"],"sensitive":[]},{"name":"Dashami","verse":"दशम्यां धर्माधर्मज्ञो देवसेवी","literal":"Knows right from wrong, serves the gods, performs rites, bright and happy.","gifts":["knows right from wrong","devotion","bright","happy"],"watch":[],"sensitive":[]},{"name":"Ekadashi","verse":"अल्पतोषी नरेन्द्रस्य गेहगामी","literal":"Content with little, close to people in power, good-looking, wealthy, has sons, learned.","gifts":["content with little","close to people in power","wealth","children","learning"],"watch":[],"sensitive":[]},{"name":"Dvadashi","verse":"चपलश्चपलज्ञानः सदा क्षीणवपुः","literal":"Restless, unsteady in knowledge, of slight build, travels the country.","gifts":["travel"],"watch":["restlessness","unsteady focus"],"sensitive":[]},{"name":"Trayodashi","verse":"महासिद्धो महाप्राज्ञः शास्त्राभ्यासी","literal":"Very accomplished and wise, studies scripture, controls the senses, helps others with their work.","gifts":["accomplished","wise","studious","self-control","helps others"],"watch":[],"sensitive":[]},{"name":"Chaturdashi","verse":"धनाढ्यो धर्मशीलश्च शूरः सद्वाक्य","literal":"Rich, righteous, brave, true to word, honoured by people in power, famous.","gifts":["wealth","righteous","brave","keeps word","fame"],"watch":[],"sensitive":[]},{"name":"Purnima","verse":"श्रीमांश्च मतिमांश्चापि महाभोजन","literal":"Prosperous and wise, a big eater, eager; drawn to others' spouses.","gifts":["prosperity","wisdom","eagerness"],"watch":["loyalty in relationships","appetite"],"sensitive":[]},{"name":"Amavasya","verse":"स्थिरारम्भः परद्वेषी","literal":"Slow to start, dislikes others, irritable, unwise, brave, unsteady in counsel, yet knowledgeable.","gifts":["bravery","knowledge"],"watch":["slow starts","grudges against others","irritability","unsteady advice"],"sensitive":[]}],"nakshatra":[{"name":"Ashvini","verse":"सुरूपः सुभगो दक्षः स्थूलकायो","literal":"Handsome, attractive, skilled, large-bodied, very wealthy, loved by people.","gifts":["good looks","skill","wealth","loved by people"],"watch":[],"sensitive":[]},{"name":"Bharani","verse":"अरोगी सत्यवादी च","literal":"Healthy, truthful, strong life force, firm in vows, very happy and wealthy.","gifts":["good health","truthful","keeps promises","happiness","wealth"],"watch":[],"sensitive":[]},{"name":"Krittika","verse":"कृपणः पापकर्मा च क्षुधालुर्नित्य","literal":"Stingy, does wrong deeds, always hungry and troubled, does base work.","gifts":[],"watch":["stinginess","wrong deeds","dissatisfaction"],"sensitive":[]},{"name":"Rohini","verse":"धनी कृतज्ञो मेधावी नृपमान्यः","literal":"Wealthy, grateful, intelligent, honoured by people in power, sweet-spoken, handsome.","gifts":["wealth","gratitude","intelligence","respect","sweet speech"],"watch":[],"sensitive":[]},{"name":"Mrigashira","verse":"चपलश्चतुरो धीरः कूटकर्म","literal":"Restless yet clever and steady, skilled in crooked and in own work, proud, hostile to others.","gifts":["clever","steady","skilled at own work"],"watch":["crooked dealings","pride","hostility"],"sensitive":[]},{"name":"Ardra","verse":"कृतघ्नः कोपयुक्तश्च नरः पापरतः शठः","literal":"Ungrateful, angry, given to wrongdoing, deceitful, short of wealth and grain.","gifts":[],"watch":["gratitude","anger","honesty","money"],"sensitive":[]},{"name":"Punarvasu","verse":"शान्तः सुखी च संभोगी सुभगो जनवल्लभः","literal":"Calm, happy, enjoys life, fortunate, beloved, has children.","gifts":["calm","happy","fortunate","beloved","children"],"watch":[],"sensitive":[]},{"name":"Pushya","verse":"देवधर्मधनैर्युक्तः पुत्रयुक्तो विचक्षणः","literal":"Devoted to gods and dharma, wealthy, has sons, wise, calm, handsome, happy.","gifts":["devotion","wealth","children","wisdom","calm","happy"],"watch":[],"sensitive":[]},{"name":"Ashlesha","verse":"सर्वभक्षी कृतघ्नश्च","literal":"Eats everything, ungrateful, deceitful, wicked, does base acts.","gifts":[],"watch":["self-control with food","gratitude","honesty"],"sensitive":[]},{"name":"Magha","verse":"बहुभृत्यो धनी भोगी पितृभक्तो","literal":"Many helpers, wealthy, enjoys life, devoted to father, very hard-working, serves people in power.","gifts":["many helpers","wealth","devoted to father","very hard-working","leadership"],"watch":[],"sensitive":[]},{"name":"Purva Phalguni","verse":"विद्यागोधनसंयुक्तो गंभीरः","literal":"Learning and wealth, serious, fond of women, happy, honoured by scholars.","gifts":["learning","wealth","serious nature","happy","respected by the learned"],"watch":["desire"],"sensitive":[]},{"name":"Uttara Phalguni","verse":"दान्तः शूरो बहुवक्ता धनुर्वेद","literal":"Self-controlled, brave, eloquent, expert archer, great fighter, popular.","gifts":["self-control","bravery","a gift for words","fighting spirit","popular"],"watch":[],"sensitive":[]},{"name":"Hasta","verse":"असत्यवचनो धृष्टः सुरापो बन्धुवर्जितः","literal":"Speaks untruth, bold to the point of shamelessness, drinks, without relatives, steals, adulterous.","gifts":["boldness"],"watch":["truthfulness","drinking","distance from relatives","honesty with money","loyalty in relationships"],"sensitive":[]},{"name":"Chitra","verse":"पुत्रदारयुतस्तुष्टो धनधान्यसमन्वितः","literal":"Has children and spouse, content, rich in wealth and grain, devoted to gods and the learned.","gifts":["family","contentment","wealth","devotion"],"watch":[],"sensitive":[]},{"name":"Swati","verse":"विदग्धो धार्मिकश्चैव कृपणः प्रियवल्लभः","literal":"Clever, religious, stingy, well liked, of good character, devoted to gods.","gifts":["clever","religious","well liked","good character"],"watch":["stinginess"],"sensitive":[]},{"name":"Vishakha","verse":"अतिलुब्धोऽतिमानी च निष्ठुरः कलहप्रियः","literal":"Very greedy, very proud, harsh, quarrelsome, frequents courtesans.","gifts":[],"watch":["greed","pride","harshness","quarrels","loyalty in relationships"],"sensitive":[]},{"name":"Anuradha","verse":"पुरुषार्थप्रवासी च बन्धुकार्ये सदोद्यमी","literal":"Pursues life's aims, lives away from home, always works for relatives, compassionate.","gifts":["purposeful","works for relatives","compassion"],"watch":["living away from home"],"sensitive":[]},{"name":"Jyeshtha","verse":"बहुमित्रप्रधानश्च कविर्दान्तो विचक्षणः","literal":"Many friends, prominent, a poet, self-controlled, wise, devoted to dharma.","gifts":["many friends","prominence","a poet's mind","self-control","wisdom"],"watch":[],"sensitive":[]},{"name":"Mula","verse":"सुखेन युक्तो धनवाहनाढ्यो हिंस्रो","literal":"Happy, rich in money and vehicles, violent, strong, steady in work, beats enemies, virtuous.","gifts":["happiness","wealth and vehicles","strength","steady at work","beats rivals"],"watch":["violence"],"sensitive":[]},{"name":"Purva Ashadha","verse":"दृष्टमात्रोपकारी च भाग्यवान्","literal":"Helps as soon as asked, fortunate, popular, expert in many things.","gifts":["helpful","fortunate","popular","expertise"],"watch":[],"sensitive":[]},{"name":"Uttara Ashadha","verse":"बहुमित्रो महाकायो जायते विनयी","literal":"Many friends, large build, humble, happy, brave, victorious.","gifts":["many friends","humble","happy","brave","wins"],"watch":[],"sensitive":[]},{"name":"Shravana","verse":"कृतज्ञः सुभगो दाता गुणैः","literal":"Grateful, attractive, generous, virtuous, wealthy, many children.","gifts":["gratitude","generosity","virtue","wealth","children"],"watch":[],"sensitive":[]},{"name":"Dhanishta","verse":"गीतप्रियो बन्धुमान्यो हेमरत्नैरलंकृतः","literal":"Loves music, honoured by relatives, adorned with gold and jewels, leads many people.","gifts":["love of music","honoured by relatives","prosperity","leads people"],"watch":[],"sensitive":[]},{"name":"Shatabhisha","verse":"कृपणो धनपूर्णः स्यात्परदारोपसेवकः","literal":"Stingy yet wealthy, drawn to others' spouses, lustful when abroad.","gifts":["wealth"],"watch":["stinginess","loyalty in relationships"],"sensitive":[]},{"name":"Purva Bhadrapada","verse":"वक्ता सुखी प्रजायुक्तो बहुनिद्रो","literal":"Talkative, happy, has children, sleeps a lot, aimless.","gifts":["a talker","happy","children"],"watch":["too much sleep","lack of aim"],"sensitive":[]},{"name":"Uttara Bhadrapada","verse":"गौरः ससत्त्वो धर्मज्ञः","literal":"Fair, of good character, knows dharma, beats enemies, valiant, bold.","gifts":["good character","knows dharma","beats rivals","valour"],"watch":[],"sensitive":[]},{"name":"Revati","verse":"संपूर्णाङ्गः शुचिर्दक्षः साधुः शूरो","literal":"Well-formed, pure, skilled, good, brave, wise, rich in wealth and grain.","gifts":["pure","skilled","good","brave","wise","wealth"],"watch":[],"sensitive":[]}]};
const BUILD_INFO = {"engine":"2026.12-D","git":"26ec0f19+local"};
// ================= data.js : tables (tradition text, written for this engine) =================
const VERSION = "1.3.0";
// --- every remedy table comes from the rulebook (astro-engine/rules/remedy_rulebook.json); none is written here
const RB = RULEBOOK.planets, byP = k => Object.fromEntries(Object.entries(RB).map(([p, v]) => [p, v[k]]));
const PERSONA = byP("persona"), DIRECTION = byP("direction"), VASTU_TIP = byP("vastu_tip"), LK_PAKKA = byP("lk_pakka_ghar"),
  LK_REL = byP("lk_relatives"), PL_DAY = byP("day"), PL_COLOUR = byP("colour"), FREE_REMEDY = byP("free_remedy");
const T_CARE = RULEBOOK.transit.care, T_USE = RULEBOOK.transit.use, T_LEAVE = RULEBOOK.transit.leave;
const SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"];
const SIGNS_HI = ["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"];
const SIGN_LORD = ["Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"];
const ELEMENT = ["Fire","Earth","Air","Water"];
const PL = ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"];
const PL_HI = {Sun:"सूर्य",Moon:"चंद्र",Mars:"मंगल",Mercury:"बुध",Jupiter:"गुरु",Venus:"शुक्र",Saturn:"शनि",Rahu:"राहु",Ketu:"केतु"};
const ABBR = {Sun:"Su",Moon:"Mo",Mars:"Ma",Mercury:"Me",Jupiter:"Ju",Venus:"Ve",Saturn:"Sa",Rahu:"Ra",Ketu:"Ke"};
const PL_KEY = {Sun:"self, authority, father",Moon:"mind, mother, emotions",Mars:"energy, courage, property",Mercury:"speech, skill, business",
  Jupiter:"wisdom, children, guidance",Venus:"love, comfort, arts",Saturn:"duty, discipline, time",Rahu:"ambition, the new and foreign",Ketu:"detachment, intuition"};
const MALEFIC = new Set(["Sun","Mars","Saturn","Rahu","Ketu"]);
const EXALT = {Sun:0,Moon:1,Mars:9,Mercury:5,Jupiter:3,Venus:11,Saturn:6};
const OWN = {Sun:[4],Moon:[3],Mars:[0,7],Mercury:[2,5],Jupiter:[8,11],Venus:[1,6],Saturn:[9,10]};
const FRIENDS = {Sun:["Moon","Mars","Jupiter"],Moon:["Sun","Mercury"],Mars:["Sun","Moon","Jupiter"],Mercury:["Sun","Venus"],Jupiter:["Sun","Moon","Mars"],Venus:["Mercury","Saturn"],Saturn:["Mercury","Venus"]};
const ENEMIES = {Sun:["Venus","Saturn"],Moon:[],Mars:["Mercury"],Mercury:["Moon"],Jupiter:["Mercury","Venus"],Venus:["Sun","Moon"],Saturn:["Sun","Moon","Mars"]};
const DIG = {Sun:10,Mars:10,Moon:4,Venus:4,Mercury:1,Jupiter:1,Saturn:7};
const YOGAKARAKA = {1:"Saturn",6:"Saturn",3:"Mars",4:"Mars",9:"Venus",10:"Venus"};
const NAK = [["Ashwini","अश्विनी","Ashwini Kumars","swift help, fresh starts"],["Bharani","भरणी","Yama","responsibility, carrying things through"],
 ["Krittika","कृत्तिका","Agni","sharp, purifying, direct"],["Rohini","रोहिणी","Brahma","growth, charm, creativity"],["Mrigashira","मृगशिरा","Soma","searching, curious, gentle"],
 ["Ardra","आर्द्रा","Rudra","storm first, clarity after"],["Punarvasu","पुनर्वसु","Aditi","return, renewal, second chances"],["Pushya","पुष्य","Brihaspati","nourishing, protective, steady"],
 ["Ashlesha","आश्लेषा","Nagas","insight, holding close, strategy"],["Magha","मघा","Pitris (ancestors)","lineage, respect, a sense of throne"],["Purva Phalguni","पूर्व फाल्गुनी","Bhaga","enjoyment, creativity, rest"],
 ["Uttara Phalguni","उत्तर फाल्गुनी","Aryaman","friendship, agreements, helpfulness"],["Hasta","हस्त","Savitar","skill of the hands, craft"],["Chitra","चित्रा","Vishvakarma","design, brilliance, building"],
 ["Swati","स्वाति","Vayu","independence, trade, flexibility"],["Vishakha","विशाखा","Indra and Agni","single-minded goals"],["Anuradha","अनुराधा","Mitra","devotion, friendship, teamwork"],
 ["Jyeshtha","ज्येष्ठा","Indra","seniority, protection, responsibility"],["Mula","मूल","Nirriti","going to the root of things"],["Purva Ashadha","पूर्वाषाढ़ा","Apas (waters)","conviction, flow, persuasion"],
 ["Uttara Ashadha","उत्तराषाढ़ा","Vishvedevas","lasting victory through ethics"],["Shravana","श्रवण","Vishnu","listening, learning, connecting"],["Dhanishta","धनिष्ठा","Vasus","rhythm, wealth, teamwork"],
 ["Shatabhisha","शतभिषा","Varuna","healing, privacy, research"],["Purva Bhadrapada","पूर्व भाद्रपद","Aja Ekapada","intensity, ideals, transformation"],["Uttara Bhadrapada","उत्तर भाद्रपद","Ahir Budhnya","depth, patience, calm"],
 ["Revati","रेवती","Pushan","safe journeys, care, completion"]];
const DASHA_SEQ = ["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"];
const DASHA_YRS = {Ketu:7,Venus:20,Sun:6,Moon:10,Mars:7,Rahu:18,Jupiter:16,Saturn:19,Mercury:17};
const TITHI = ["Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi","Saptami","Ashtami","Navami","Dashami","Ekadashi","Dwadashi","Trayodashi","Chaturdashi"];
const YOGA27 = ["Vishkambha","Priti","Ayushman","Saubhagya","Shobhana","Atiganda","Sukarma","Dhriti","Shula","Ganda","Vriddhi","Dhruva","Vyaghata","Harshana","Vajra","Siddhi","Vyatipata","Variyana","Parigha","Shiva","Siddha","Sadhya","Shubha","Shukla","Brahma","Indra","Vaidhriti"];
const WEEKDAY = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
const VAAR_LORD = ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn"];
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const MONTHS_FULL = ["January","February","March","April","May","June","July","August","September","October","November","December"];

const LAGNA_TXT = ["Direct, energetic and quick to start. You lead by doing.","Steady, patient and comfort-loving. You build slowly and keep what you build.",
 "Curious, talkative and quick-minded. You learn by connecting people and ideas.","Caring, protective and intuitive. Home and the people you love drive your choices.",
 "Warm, proud and generous. You want to do work that carries your name.","Careful, practical and helpful. You notice details that others miss.",
 "Balanced, charming and fair. You do your best work in partnership.","Intense, private and determined. You go deep or not at all.",
 "Optimistic, principled and freedom-loving. You need a purpose to follow.","Disciplined, patient and ambitious. You climb step by step.",
 "Independent, thoughtful and people-minded. You think in systems and causes.","Gentle, imaginative and giving. You feel more than you say."];
const MOON_TXT = ["The mind is quick and restless. You feel better after action.","The mind is calm and steady. Comfort, good food and routine settle you.",
 "The mind is curious and chatty. You process feelings by talking.","The mind is soft and protective. Family moods affect you deeply.",
 "The mind is proud and warm. Appreciation keeps you bright.","The mind analyses everything. Order and being useful calm you.",
 "The mind seeks harmony. You dislike conflict and unfairness.","The mind is deep and guarded. Trust comes slowly and loyalty stays long.",
 "The mind is hopeful and open. Travel and learning lift your mood.","The mind is serious and dutiful. You feel safe when work is in order.",
 "The mind is detached and idea-driven. You need space and a cause.","The mind is dreamy and kind. Music, prayer and water soothe you."];
const SUN_KEY = ["initiative","stability","versatility","care","leadership","precision","diplomacy","intensity","vision","discipline","originality","compassion"];
const HOUSE_KEY = ["self, body, personality","family, savings, speech","courage, siblings, skills, short travel","home, mother, property, peace",
 "learning, children, creativity, romance","daily work, debts, health habits, rivals","marriage, partners, clients","sudden change, joint money, research",
 "luck, father, teachers, long travel","career, status, authority","gains, friends, wishes","expenses, foreign lands, sleep, letting go"];
const PIH = {
Sun:["strong sense of self and leadership; wants to be seen for own work","pride in family and speech; money linked with authority or the father's line","bold in effort and communication; self-made through initiative",
 "attached to home and roots; property and inner peace are key themes","creative, confident mind; pride in children, learning and giving advice","wins over competition and problems through steady service and routine",
 "partner matters to identity; learn to share the stage","drawn to hidden matters, research and deep change; keeps life private","guided by principles, father and teachers; respect grows through right conduct",
 "at its strongest by direction; career, authority and public role stand out","gains through influential circles, seniors and long-term goals","works behind the scenes; foreign lands, retreats and inner work call"],
Moon:["sensitive, responsive nature; mood shows on the face; cares for others","comfort from family, food and savings; soft, persuasive speech","restless, curious mind; many short journeys; close to siblings",
 "at its strongest by direction; deep bond with mother, home and comfort","emotional, creative mind; fond of children, romance and learning","mind works through service and routine; keep worry and daily habits in check",
 "seeks emotional security through the partner; liked by the public","deep, private feelings; strong intuition and interest in the unseen","faith, travel and teachers shape the mind; luck through mother figures",
 "public life and changing roles; work that serves or nurtures people","many friends and wishes; gains come through people","rich inner life; needs quiet time, sleep and retreat; foreign connection"],
Mars:["energetic, direct, quick to act","sharp, frank speech; earns through effort; keep words soft in family","courage and skill at their best; hands-on ability; loyal to siblings",
 "energy goes into home, land and vehicles; keep peace indoors","competitive mind; sport, strategy and bold ideas","a classic winner's seat; beats rivals, debts and obstacles by effort",
 "passionate, driven partnerships; choose a partner who matches your pace","stamina for crisis and research; handle joint money and risk with care","fights for beliefs; active travel; energetic guides",
 "at its strongest by direction; ambition, command and action-led career","strong drive for gains; goals reached through bold moves and allies","energy spent in private or far places; plan expenses and rest"],
Mercury:["at its strongest by direction; quick wit and a natural communicator","skilled with words and numbers; earns through speech, trade or accounts","writer, messenger, marketer; learns by doing",
 "a thinking household; study at home; property papers","sharp intellect; advice, teaching, mantra and playful creativity","analytical problem-solver; good at detail work, audits and service",
 "partner is a friend to talk to; business through dialogue","research mind; digs into data, finance and the occult","student of philosophy and law; learns from teachers and travel",
 "career through communication, commerce, analysis or technology","gains through networks, trade and ideas","imaginative, private thinker; foreign languages; write things down"],
Jupiter:["at its strongest by direction; wise, generous, protective presence","blesses family, speech and savings; values-led wealth","guidance through writing, teaching and siblings; effort needs focus",
 "peace at home and respect for learning; comfort grows with age","one of its best seats; wisdom, children, mantra and good counsel","service-minded; solves problems for others; avoid over-commitment and loose borrowing",
 "a wise, supportive partner; growth through marriage and fair deals","protection in sudden change; interest in deep study","its natural home; faith, teachers, father and fortune are highlighted",
 "ethical and respected in career; teaching, advising, guiding roles","generous gains; helpful elders and friends; wishes fulfilled over time","spiritual by nature; charity, pilgrimage, foreign lands and inner growth"],
Venus:["charming, artistic, pleasant manner; values harmony","sweet speech; love of good food and fine things; family comforts","talent in arts, media and design; affectionate with siblings and friends",
 "at its strongest by direction; lovely home, vehicles and comforts","romantic, creative mind; love of music, cinema and children","love shown through service; keep balance in habits and workplace bonds",
 "its natural seat; partnership, marriage and beauty are central","deep, private bonds; gains through the partner","fortune through arts and refined teachers; loves travel",
 "career in beauty, arts, luxury, hospitality or people-facing work","gains through arts and social circles; pleasures fulfilled","private joys, comforts and foreign travel"],
Saturn:["serious, responsible, a late bloomer; discipline shapes the personality","careful with money and words; savings built slowly; duty to family","patient effort and persistence; skills mature with time",
 "duty at home; older property; peace comes through steady routines","structured mind; slow, deep learning; patience in children's matters","a strong seat; outlasts rivals and problems through steady hard work",
 "at its strongest by direction; mature, lasting partnerships after patience","endurance and depth; research; slow, lasting change","duty-led beliefs; fortune rises after effort",
 "career built brick by brick; authority through discipline and time","a reward seat; slow but lasting gains; loyal older friends","solitude, service and foreign lands; plan expenses and sleep routine"],
Rahu:["unconventional, ambitious, magnetic; wants to stand apart","big appetite for wealth; unusual family mix; stay truthful with words","bold, media-savvy risk-taker; thrives in communication and technology",
 "restless about home; modern or foreign influence in property and comfort","inventive, speculative mind; an unusual path in learning","a strong seat; clever at defeating rivals and solving messy problems",
 "unusual or cross-cultural partnerships; strong pull toward business deals","interest in secrets, the occult and sudden gains; stay clean in money matters","questions tradition; foreign teachers and long travel",
 "worldly ambition; rises through technology, politics or mass reach","a reward seat; large gains through networks and new-age fields","foreign lands, dreams and hidden spending; a spiritual hunger underneath"],
Ketu:["detached, intuitive, private; a seeker's personality","few words, simple needs; detached from family wealth","quiet courage, intuitive skills; works well alone",
 "inner distance from home comforts; seeks peace within","intuitive mind; mantra and inherited skills; an unusual path in studies","a strong seat; quietly overcomes rivals and old problems",
 "seeks a calm, low-drama bond; give the partner attention and space","natural research and occult ability; deep intuition","inner faith over ritual; a pilgrim's heart",
 "work with a detached or spiritual touch; technical or healing skills","a reward seat; gains without chasing; few but true friends","its natural seat; meditation and letting go"]};
const MD_TXT = {Sun:"A period about identity, authority and father figures. Use it to take responsibility and step into visible roles.",
 Moon:"A period about home, mother, emotions and the public. Use it to build emotional security and care for people.",
 Mars:"A period about action, courage, property and siblings. Use it for bold, well-planned effort and keep temper in check.",
 Rahu:"A period about ambition, new worlds, technology and foreign links. Use it to grow fast, and stay honest and grounded.",
 Jupiter:"A period about learning, children, teachers and expansion. Use it to study, teach, advise and build on values.",
 Saturn:"A period about duty, structure and long-term work. Use it to build slowly. Results follow discipline.",
 Mercury:"A period about skills, business, communication and study. Use it to learn, trade, write and network.",
 Ketu:"A period about simplifying, spirituality and letting go. Use it for inner work and finishing old chapters.",
 Venus:"A period about relationships, comfort, arts and wealth. Use it to build partnerships and enjoy with balance."};
const MULANK_PLANET = {1:"Sun",2:"Moon",3:"Jupiter",4:"Rahu",5:"Mercury",6:"Venus",7:"Ketu",8:"Saturn",9:"Mars"};
const MULANK_TXT = {1:"independent, proud, wants to be first",2:"sensitive, imaginative, caring, moody at times",3:"disciplined, ambitious, teacher-like, dislikes taking orders",
 4:"unconventional, hard-working, questions rules, sees sudden ups and downs",5:"quick, adaptable, business-minded, loves change",6:"charming, artistic, loves comfort and people",
 7:"thoughtful, spiritual, a researcher who needs time alone",8:"serious, patient, works hard early and rises late",9:"energetic, brave, protective, quick-tempered"};
const PYEAR_TXT = {1:"new starts and fresh plans",2:"patience and partnerships",3:"expression, learning and social life",4:"hard work and foundations",5:"change, travel and new contacts",
 6:"home, family and responsibility",7:"study, rest and inner work",8:"money, authority and results of past effort",9:"completion and letting go"};
const CHALDEAN = {A:1,I:1,J:1,Q:1,Y:1,B:2,K:2,R:2,C:3,G:3,L:3,S:3,D:4,M:4,T:4,E:5,H:5,N:5,X:5,U:6,V:6,W:6,O:7,Z:7,F:8,P:8};
// --- links layer from the model (rules/links.py): Vastu, Lal Kitab, basics ---
// --- gochar (transit from Moon) table from the model: Phaladeepika good houses + weights ---
const GOOD = {Sun:[3,6,10,11],Moon:[1,3,6,7,10,11],Mars:[3,6,11],Mercury:[2,4,6,8,10,11],Jupiter:[2,5,7,9,11],Venus:[1,2,3,4,5,8,9,11,12],Saturn:[3,6,11],Rahu:[3,6,10,11],Ketu:[3,6,11]};
const GW = {Jupiter:3,Saturn:3,Rahu:2,Ketu:1,Mars:1.5,Venus:1.5,Mercury:1.5,Sun:1,Moon:0.5};
const MONTH_AREAS = [
 ["Work",["Saturn","Sun","Mercury","Rahu","Jupiter"],["Effort gets noticed. A good month to ask, present and finish.","A steady month. Finish pending tasks before starting new ones.","Go slow at work. Double-check papers and avoid ego clashes."]],
 ["Money",["Jupiter","Venus","Mercury","Saturn","Rahu"],["Inflow and savings are supported. Plan, don't splurge.","Income is steady. Keep expenses written down.","Avoid lending, new loans and impulse buys this month."]],
 ["Family",["Moon","Jupiter","Venus","Mars"],["Warmth at home. A good time for family decisions.","Listen more at home. Small matters settle with patience.","Keep words soft at home and give elders time."]],
 ["Love",["Venus","Mars","Moon","Jupiter"],["Closeness grows. Plan time together.","Talk openly and don't assume.","Avoid arguments on old topics. Give space."]],
 ["Learning and children",["Jupiter","Sun","Ketu","Mercury"],["Good focus for study and children's matters.","Keep a fixed study routine.","Be patient with children and exams. Avoid pressure."]],
 ["Decisions",["Jupiter","Mercury","Saturn"],["Thinking is clear. Good for commitments.","Take advice before big decisions.","Delay big commitments if you can. Sleep over them."]],
 ["Travel",["Moon","Rahu","Jupiter","Saturn"],["Travel is supported and useful.","Travel with planning and keep buffer time.","Travel only if needed. Keep documents in order."]]];
const LIFE_AREAS = [
 ["Career and work",10,["Saturn","Sun","Mercury"],"Pick one skill and stay with it for 12 months. Keep seniors informed in writing."],
 ["Money and savings",2,["Jupiter","Venus"],"Keep written accounts. Separate business money and home money."],
 ["Gains and network",11,["Jupiter"],"Stay in touch with five people who are ahead of you. Ask clearly for what you need."],
 ["Marriage and partnerships",7,["Venus"],"Keep one unhurried conversation every week. Discuss money openly."],
 ["Home, mother and property",4,["Moon"],"Sit with your mother or elders regularly. Fix what is broken at home."],
 ["Children and learning",5,["Jupiter"],"Keep a fixed study hour. Teach someone what you learn."],
 ["Luck, father and guidance",9,["Jupiter","Sun"],"Find one mentor and meet regularly."],
 ["Daily routine and wellbeing",6,["Saturn","Mars"],"Keep fixed sleep and meal times. See a doctor for any health concern."],
 ["Foreign links and inner life",12,["Ketu","Rahu"],"Budget for travel in advance. Keep ten quiet minutes daily."]];
const DEPTH_INFO = [null,
 {label:"Name only",gives:"Name number"},
 {label:"Date of birth",gives:"Numbers, planets in signs, Moon sign (if it did not change that day), yearly and monthly themes"},
 {label:"Date and time",gives:"Exact Moon sign and nakshatra, birth panchang, dasha periods, Moon chart"},
 {label:"Date, time and place",gives:"Lagna, full kundli with houses, yogas, life areas from lagna, Lal Kitab and Vastu notes"}];
const SCOPES = {complete:"Full report",month:"One month",year:"One year",transition:"Year change",general:"Basics",overall:"My chart",life:"Life areas",periods:"Major periods",remedy:"Remedy plan",phal:"Kundli Phal"};
const TIER_LABEL = {calc:"Calculated",A:"Classical text",B:"Established practice",C:"Popular belief"};
// --- reading order: what matters to the reader comes first ---
const PLAN = {snapshot:[10,"a"],questions:[15,"q"],nowperiod:[20,"b"],closing:[21,"b"],month:[22,"b"],year:[24,"b"],year2:[25,"b"],life:[30,"c"],remedies:[40,"d"],signature:[50,"e"],janmaphal:[50.5,"e"],identity:[51,"e"],numbers:[52,"e"],basics:[54,"e"],
 chart:[61,"f"],placements:[62,"f"],lords:[62.5,"f"],strength:[63,"f"],yogas:[64,"f"],elements:[65,"f"],panchang:[66,"f"],dasha:[70,"g"],sadesati:[72,"g"],evidence:[88,"h"],astro:[89,"h"],about:[90,"h"]};
// one-line summary under each chapter title (summary first: NN/g long-form formatting guidance)
const CHAPTER_LEAD = {a:"The whole report in one look.",q:"Your questions, what in your chart is behind them, and one plan to act on.",
 b:"The period you are in now and the months ahead.",c:"Each part of life and how your chart supports it.",d:"Small, free steps for the planets that matter most right now.",
 e:"Your nature, numbers and favourable basics.",f:"The chart itself, for those who want the detail.",g:"The big periods of your life from today on.",h:"How this report is made and how to read it."};
const CHAPTERS = {a:["Your snapshot","सार"],q:["Your questions","आपके सवाल"],b:["Where you are now","अभी का समय"],c:["Your life areas","जीवन के क्षेत्र"],d:["What to do","उपाय"],e:["Who you are","आपकी पहचान"],
 f:["Your chart in detail","कुंडली विवरण"],g:["Your life timeline","दशा और साढ़े साती"],h:["About this report","रिपोर्ट के बारे में"]};
// --- areas of life for month and year readings. Wording changes with what the person told us about themselves ---
const AREA_DEF = [
 {id:"love",short:"Love",key:"relation",label:{_:"Love and relationships",single:"Love and finding a partner",committed:"Love and commitment",married:"Marriage"},planets:{_:["Venus","Mars","Moon","Jupiter"]},
  lines:{_:["Closeness grows. Plan time together.","Talk openly and don't assume.","Avoid arguments on old topics. Give space."],
   single:["A good time to meet people and say yes to introductions.","Stay open, but take your time before deciding about someone.","Don't rush into or chase a connection now. Work on yourself first."],
   committed:["Good for honest talks about the future and for meeting families.","Keep small promises. Clear doubts by talking, not guessing.","Avoid ultimatums and comparing. Give the bond breathing space."],
   married:["Warmth with your spouse. Plan something together.","Share the load at home and listen first.","Keep old issues and in-law matters out of arguments. Stay patient."]}},
 {id:"work",short:"Work",key:"work",shortBy:{student:"Study",business:"Biz"},label:{_:"Work and career",student:"Studies",job:"Career and job",business:"Business",homemaker:"Home and your own plans",notworking:"Finding work"},
  planets:{_:["Saturn","Sun","Mercury","Rahu","Jupiter"],student:["Mercury","Jupiter","Sun","Saturn"],business:["Mercury","Saturn","Jupiter","Rahu","Venus"]},
  lines:{_:["Effort gets noticed. A good time to ask, present and finish.","A steady time. Finish pending tasks before starting new ones.","Go slow at work. Double-check papers and avoid ego clashes."],
   student:["Focus is strong. Take on the hard subjects and tests.","Keep a fixed study routine and revise.","Distraction is likely. Cut screen time and study in short, fixed slots."],
   business:["Good for pitching, new clients and launching offers.","Keep operations tight. Follow up on payments.","Avoid big stock, new partners and credit sales for now. Keep accounts written."],
   homemaker:["Your plans for home and for yourself move well.","Take one thing at a time and ask for help.","Don't carry everyone's load. Keep time for your own rest."],
   notworking:["A good window for applications, interviews and asking contacts.","Keep applying and build one skill meanwhile.","Replies may be slow. Keep the routine and don't lose heart."]}},
 {id:"money",short:"Money",label:{_:"Money"},planets:{_:["Jupiter","Venus","Mercury","Saturn","Rahu"]},
  lines:{_:["Inflow and savings are supported. Plan, don't splurge.","Income is steady. Keep expenses written down.","Avoid lending, new loans and impulse buys."]},
  debt:[" A good time to pay extra toward the costliest loan."," Keep every EMI on time."," Don't take a new loan to close an old one. Talk to the lender early if an EMI is tight."]},
 {id:"health",short:"Health",label:{_:"Health and routine"},planets:{_:["Sun","Mars","Saturn","Moon"]},
  lines:{_:["Energy is good. Build one habit now: a daily walk or sleeping on time.","Keep meals and sleep on time.","Energy may dip. Rest more, avoid overwork, and see a doctor for any concern."]}},
 {id:"family",short:"Family",label:{_:"Family and home"},planets:{_:["Moon","Jupiter","Venus","Mars"]},
  lines:{_:["Warmth at home. A good time for family decisions.","Listen more at home. Small matters settle with patience.","Keep words soft at home and give elders time."]},
  kids:[" Children's matters go well."," Give the children steady time."," Be patient with the children. Avoid pressure."]},
 {id:"growth",short:"Self",label:{_:"Personal growth"},planets:{_:["Jupiter","Ketu","Saturn","Mercury"]},
  lines:{_:["Thinking is clear. Good for learning, decisions and new commitments.","Take advice before big decisions. Keep learning one thing.","Delay big commitments if you can. Use the time for prayer, reading and reflection."]}}];
const FOCUS_HOUSE = {love:7,work:10,money:2,health:6,family:4,growth:9};
const PROFILE_WORD = {single:"Single",committed:"In a relationship",married:"Married",student:"Student",job:"Job",business:"Business",homemaker:"Homemaker",notworking:"Looking for work"};
// --- what each technical word means, with its source (owner, 15 Dec 2026: no keyword without its meaning, effect, remedy and expected result)
const TERMS = {
  exalted: { name: "Exalted (uchcha)", means: "the sign where a planet is at its strongest, so its good results come easily", src: "BPHS 3" },
  own: { name: "Own sign (swakshetra)", means: "a planet in a sign it rules is at home: steady and sure of itself", src: "BPHS 3" },
  debilitated: { name: "Debilitated (neecha)", means: "the sign where a planet is at its weakest, like a person working where they do not fit; its results come only with effort", src: "BPHS 3" },
  retrograde: { name: "Retrograde (vakri)", means: "seen from Earth the planet seems to move backwards; the texts give it extra motional strength (cheshta bala), and its matters come back for a second round", src: "BPHS 27" },
  combust: { name: "Combust (asta)", means: "the planet is so close to the Sun that the Sun's glare hides it, so its matters work under another's shadow", src: "BPHS 3, Surya Siddhanta 9" },
  vargottama: { name: "Vargottama", means: "the planet is in the same sign in the birth chart and in the navamsa (the D9 chart of inner strength), which steadies it like its own sign", src: "Saravali 3" },
  pushkara: { name: "Pushkara (lucky degree)", means: "a set of degrees the texts call nourishing; a planet there gets extra support", src: "Jataka Parijata 1" },
  neecha_bhanga: { name: "Neecha bhanga", means: "the fall of a debilitated planet is cancelled by other planets, so early struggle turns into a rise later", src: "Phaladeepika 7" },
  shubha_kartari: { name: "Shubha kartari", means: "good planets sit on both sides of it, like guards, and protect what it gives", src: "BPHS / Jaimini (kartari)" },
  papa_kartari: { name: "Papa kartari (hemmed in)", means: "hard planets sit on both sides of it, like scissors, and squeeze what it gives", src: "BPHS / Jaimini (kartari)" },
  afflicted: { name: "Afflicted (pidit)", means: "a hard planet sits with it or looks at it, so its matters meet friction", src: "BPHS 26" },
  hidden_house: { name: "Hidden house (dusthana)", means: "the 6th, 8th and 12th houses are the hard, hidden houses; a planet there works behind the scenes or through strain", src: "BPHS 34" },
  hard_lord: { name: "Lord of a hard house", means: "the planet rules the 6th, 8th or 12th house, so it carries that house's strain (debts, sudden turns, expenses) into what it touches", src: "BPHS 34" },
  weak: { name: "Weak (low strength)", means: "the planet scores low on the classical strength measures, so it gives less on its own", src: "BPHS 27" },
  overbright: { name: "Too strong (overbright)", means: "the planet is so strong that its traits run to excess", src: "remedy rulebook" },
  pakka_ghar: { name: "Pakka ghar (Lal Kitab)", means: "the house Lal Kitab treats as the planet's permanent home; there it stays settled and dependable", src: "Lal Kitab 1952" },
  sleeping: { name: "Sleeping planet (Lal Kitab)", means: "Lal Kitab calls a planet asleep when its sight falls on an empty house, so it gives little until it is woken", src: "Lal Kitab 1952" }
};
// Tajika year-chart yogas, as the year engine defines them (astro-engine/engine/annual.py, Tajika Neelakanthi)
const TAJ_DEF = { Ithasala: "a faster planet is closing in on a slower one, so the two join up", Ishrafa: "the faster planet has just passed the slower one, so the link is fading", Kuttha: "both planets of the link are strong",
  "Duhphali-kuttha": "the stronger of the two planets carries the link", Nakta: "a faster third planet carries the link between two planets that do not meet on their own", Yamaya: "a slower third planet gathers the link between two planets that do not meet on their own",
  "Dutthottha-davira": "both planets of the matter are weak, but a strong third planet steps in to help", Tambira: "the link forms only after a planet changes sign", Radda: "the link exists but one planet is weak",
  Manau: "Mars or Saturn blocks the link", Durupha: "both planets are weak and do not link", Kamboola: "the Moon joins the link and helps it along", Khallasara: "the Moon links to no planet", "Gairi-kamboola": "the Moon links only after it changes sign" };

// ================= daylife.js : how a transit or a period feels in day-to-day life (owner, 14 Dec 2026) =================
// Owner: "you have explained many transits, positions etc but very little on how a client will experience them in day
// to day life". And (same day): no line that is not inferred from a rule. So every line here is a plain-life reading of
// one classical rule, nothing of our own:
//  - GOCHAR_LIFE: Brihat Samhita ch. 104 (Graha-gochara), results of each planet in each house counted from the natal
//    Moon (Sun vv. 5-7, Mars 11-18, Mercury 19-24, Jupiter 25-31, Venus 32-38, Saturn 39-45; tr. N. Chidambaram Iyer).
//    Rahu and Ketu are not in that chapter; the common dictum "Shanivat Rahu, Kujavat Ketu" (Rahu acts like Saturn,
//    Ketu like Mars) is used, so Rahu reads Saturn's row and Ketu reads Mars's row.
//  - HOUSE_LIFE: BPHS house significations (ch. 11-23): a period lord brings up the matters of the houses it sits in and
//    rules (BPHS dasha-phala), and these are those matters as they show up in an ordinary day.
// Softened by the report's safety rules: no illness, death, accident, separation-for-good or jail forecasts; the text's
// "disease / imprisonment / poison" become what a person notices (tiring days, feeling stuck, friction), never an event.
const GOCHAR_LIFE = {
  Sun: ["Days feel tiring and you run around more than usual; small sums go out fast.",
    "Money slips out in small ways; check promises and bills twice.",
    "What you push for moves; rivals give way and you feel settled.",
    "Home feels less restful; small friction with spouse or family over plans.",
    "Your ideas meet opposition; people argue with your plans more than usual.",
    "Pending problems ease and rivals back off; routine work feels lighter.",
    "More running around for others; you have to give way to partners or clients.",
    "Little support from spouse or partners; you end up handling things alone.",
    "Seniors or elders may oppose you, and for a while you feel less respected.",
    "Work gets noticed; what you aim for at work comes through.",
    "Gains and respect come; a good time for asks and follow-ups.",
    "Shortcuts fail; only clean, proper ways get results now."],
  Mars: ["Short temper and rushed days; small hassles pile up.",
    "Arguments over money or words, and trouble with authority; keep papers and valuables safe.",
    "Energy and courage are high; bold effort brings gains.",
    "People around you feel difficult; friction at home or nearby.",
    "Plans and children's matters bring friction; you feel less bright and sure of yourself.",
    "You win against rivals and handle problems on your own terms.",
    "Quick tempers with spouse or partners; arguments flare fast.",
    "Sudden expenses and loss of face are possible; avoid risky moves.",
    "Things move slowly, money leaks, and elders or seniors are displeased.",
    "Hard work pays well; a good time to push work forward.",
    "Success and recognition for effort; gains come in.",
    "Many expenses and irritations; tempers run high at home."],
  Mercury: ["Bad advice and gossip cost money; check facts before acting, especially on trips.",
    "Mixed: some criticism, but deals and money still move.",
    "Friends help, but careless acts bring trouble with officials or rivals.",
    "Family matters go well and gains come through home or relatives.",
    "Small quarrels at home with spouse or children.",
    "People like your work; you are noticed for skill.",
    "Talks with partners turn into arguments; keep words measured.",
    "Good for deals, paperwork and gains; things feel easy.",
    "Work hits hurdles; papers and plans get stuck.",
    "Rivals fall back and money comes through work.",
    "Good news, helpful friends and gains.",
    "Rivals talk against you; keep your records clean."],
  Jupiter: ["Money goes out, you may shift place or role, and disagreements rise.",
    "Money and family support grow; things feel secure.",
    "Work meets obstacles and you may have to move or change position.",
    "Relatives cause trouble and little feels enjoyable at home.",
    "Good time for children's matters, property and wise choices; things prosper.",
    "A heavy feeling: even good surroundings do not cheer you, and routine weighs.",
    "Comfort, good company of your spouse, good food and vehicles; partnerships feel good.",
    "Tiring travel and worries; things feel heavier than they are.",
    "Influence, luck and success; work gets done well.",
    "Changes at work or in where you live, and money is tighter.",
    "Money and standing come back; gains return.",
    "Expenses and let-downs, especially around travel."],
  Venus: ["Comforts, nice things and pleasant company.",
    "Money and gifts come; family life feels good.",
    "Respect and influence grow; rivals back off.",
    "Friends support you and you feel strong.",
    "A happy time with family and children; money comes.",
    "Embarrassment or trouble through pleasures; keep away from excess.",
    "Relationship matters bring misunderstanding or trouble.",
    "Comforts and luxuries come unexpectedly.",
    "Happiness, good deeds and money.",
    "Quarrels and embarrassment, often at work.",
    "Gains through friends; pleasant things come.",
    "Comforts shrink; spending on pleasure leaves little."],
  Saturn: ["Slow, heavy days: more distance from family, travel or a move, money drains, and you feel overlooked.",
    "Comforts shrink; money from others comes but does not stay.",
    "Hard work finally pays: help, standing and wins over rivals.",
    "Home feels unsettled, friends drift and doubts creep in; little feels comfortable.",
    "Children's matters and money feel stuck, and plans lead to arguments.",
    "Rivals and pending problems clear; comfort comes back.",
    "More time away from spouse and family, and much running around.",
    "Delays, running around, and a feeling of being stuck.",
    "Ill-will from others, and daily duties slip; things feel against you.",
    "Lots of work, but money and credit do not match the effort.",
    "Gains and money come in, though you may turn strict or harsh.",
    "Sad, heavy feelings and expenses; things you counted on fall away."] };
GOCHAR_LIFE.Rahu = GOCHAR_LIFE.Saturn;   // Shanivat Rahu
GOCHAR_LIFE.Ketu = GOCHAR_LIFE.Mars;     // Kujavat Ketu
const HOUSE_LIFE = ["you are busy with yourself: your routine, your looks and how people see you",
  "family talk, savings, food and words: what you say carries weight",
  "many calls, messages, short trips and pushing things yourself; siblings come up",
  "home, mother, vehicles and property papers take your time; peace at home matters more",
  "children, studies, plans and big decisions; you think about the future more",
  "dues, loans, daily work and competitors fill the days",
  "spouse, partners, clients and contracts: much of the day is about other people",
  "sudden turns, other people's money, insurance and paperwork; things change without warning",
  "seniors, father, teachers, faith and long trips; luck and advice come through elders",
  "work and status take most of your time; you are judged by what you get done",
  "income, friends, contacts and wishes; people you know bring openings",
  "expenses, travel, foreign links, sleep and time alone; money and energy go outward"];
const DAYLIFE_SRC = "Day-to-day lines: transits from Brihat Samhita ch. 104 (counted from your Moon sign; Rahu read like Saturn and Ketu like Mars, as the common rule says); periods from the BPHS meanings of the houses the period planet sits in and rules.";
const dayLife = (p, hFromMoon) => (GOCHAR_LIFE[p] || [])[hFromMoon - 1] || "";
const periodLife = houses => houses.filter((v, i, a) => a.indexOf(v) === i).map(h => HOUSE_LIFE[h - 1]).join("; ");
// The same transit can be blocked (vedha) or relieved (vipareeta vedha) by another planet (Phaladeepika 26). Then the
// plain-life line is qualified so it never contradicts the "supportive / go steady" verdict printed beside it.
// Houses where Brihat Samhita 104 gives good results (Rahu read like Saturn, Ketu like Mars). Where this differs from the
// Phaladeepika good-house list the report uses for its verdict (GOOD in data.js), the line says the texts differ.
const BS_GOOD = { Sun: [3, 6, 10, 11], Mars: [3, 6, 10, 11], Mercury: [2, 4, 6, 8, 10, 11], Jupiter: [2, 5, 7, 9, 11], Venus: [1, 2, 3, 4, 5, 8, 9, 11], Saturn: [3, 6, 11] };
BS_GOOD.Rahu = BS_GOOD.Saturn; BS_GOOD.Ketu = BS_GOOD.Mars;
const dayLifeG = (p, h, vedha, relieved) => { const t = dayLife(p, h); if (!t) return "";
  const lc = t.charAt(0).toLowerCase() + t.slice(1);
  if (BS_GOOD[p].includes(h) !== GOOD[p].includes(h)) return "The texts differ here: Brihat Samhita reads it as \"" + lc.replace(/\.$/, "") + "\", while the transit list used for the verdict counts it as " + (GOOD[p].includes(h) ? "supportive" : "a go-steady position") + ".";
  if (vedha) return "Usually: " + lc.replace(/\.$/, "") + ", but now " + vedha + " blocks it, so expect less of this.";
  if (relieved) return "Usually: " + lc.replace(/\.$/, "") + ", but now " + relieved + " eases it, so expect it only lightly.";
  return t; };

// ================= astro.js : chart maths (checked against Swiss Ephemeris, Lahiri) =================
const D2R = Math.PI / 180, R2D = 180 / Math.PI, DAY = 86400000, YEAR_MS = 365.25 * DAY, IST = 5.5 * 3600000;
const norm = x => ((x % 360) + 360) % 360;
const jdOf = ms => ms / DAY + 2440587.5;
function ayanamsa(jd) { const T = (jd - 2451545) / 36525; return 23.8570924 + 1.396888 * T + 0.0003071 * T * T; }
// nutation in longitude (degrees). Sidereal positions are measured from the mean equinox, so it is removed.
function dpsi(jd) { const T = (jd - 2451545) / 36525, Om = (125.04452 - 1934.136261 * T) * D2R, L = (280.4665 + 36000.7698 * T) * D2R, Lm = (218.3165 + 481267.8813 * T) * D2R; return (-17.2 * Math.sin(Om) - 1.32 * Math.sin(2 * L) - 0.23 * Math.sin(2 * Lm) + 0.21 * Math.sin(2 * Om)) / 3600; }
function tropLon(body, ms) { return A.Ecliptic(A.GeoVector(A.Body[body], A.MakeTime(new Date(ms)), true)).elon; }
function meanNode(jd) { const T = (jd - 2451545) / 36525; return norm(125.0445479 - 1934.1362891 * T + 0.0020754 * T * T + T * T * T / 467441 - T * T * T * T / 60616000); }
function sidLon(p, ms) {
  const jd = jdOf(ms);
  if (p === "Rahu") return norm(meanNode(jd) - ayanamsa(jd));
  if (p === "Ketu") return norm(meanNode(jd) + 180 - ayanamsa(jd));
  return norm(tropLon(p, ms) - dpsi(jd) - ayanamsa(jd));
}
function ascendant(ms, lat, lon) {
  const gast = A.SiderealTime(A.MakeTime(new Date(ms)));
  const ramc = norm(gast * 15 + lon) * D2R, T = (jdOf(ms) - 2451545) / 36525, eps = (23.4392911 - 0.0130042 * T) * D2R;
  const asc = Math.atan2(Math.cos(ramc), -(Math.sin(ramc) * Math.cos(eps) + Math.tan(lat * D2R) * Math.sin(eps))) * R2D;
  return norm(norm(asc) - dpsi(jdOf(ms)) - ayanamsa(jdOf(ms)));
}
function tzOffsetMin(tz, ms) {
  if (typeof tz === "number") return tz * 60;
  ms = Math.floor(ms / 1000) * 1000;
  const f = new Intl.DateTimeFormat("en-US", { timeZone: tz, hourCycle: "h23", year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric", second: "numeric" });
  const p = {}; for (const x of f.formatToParts(new Date(ms))) p[x.type] = x.value;
  return (Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour % 24, +p.minute, +p.second) - ms) / 60000;
}
function localToUTC(y, m, d, h, mi, tz) {
  const guess = Date.UTC(y, m - 1, d, h, mi);
  let off = tzOffsetMin(tz, guess); off = tzOffsetMin(tz, guess - off * 60000);
  return guess - off * 60000;
}
const signOf = lon => Math.floor(lon / 30);
const houseFrom = (sign, ref) => ((sign - ref + 12) % 12) + 1;
function nakOf(lon) { const span = 360 / 27, i = Math.floor(lon / span); return { i, pada: Math.floor((lon - i * span) / (span / 4)) + 1, lord: DASHA_SEQ[i % 9] }; }
function d9Sign(lon) { const s = signOf(lon), part = Math.floor((lon - s * 30) / (30 / 9)); return ([0, 9, 6, 3][s % 4] + part) % 12; }
function dignity(p, sign) {
  if (!(p in EXALT)) return "";
  if (EXALT[p] === sign) return "exalted";
  if ((EXALT[p] + 6) % 12 === sign) return "debilitated";
  if (OWN[p].includes(sign)) return "own sign";
  const L = SIGN_LORD[sign];
  if (FRIENDS[p].includes(L)) return "friend's sign";
  if (ENEMIES[p].includes(L)) return "enemy's sign";
  return "neutral sign";
}
function vimshottari(moonLon, birthMs) {
  const span = 360 / 27, idx = Math.floor(moonLon / span), frac = (moonLon - idx * span) / span, li = idx % 9, out = [];
  let start = birthMs - frac * DASHA_YRS[DASHA_SEQ[li]] * YEAR_MS;
  for (let k = 0; k < 10; k++) { const lord = DASHA_SEQ[(li + k) % 9], end = start + DASHA_YRS[lord] * YEAR_MS; out.push({ lord, start, end }); start = end; }
  return out;
}
function subPeriods(p) {
  const i0 = DASHA_SEQ.indexOf(p.lord), len = p.end - p.start, out = []; let s = p.start;
  for (let k = 0; k < 9; k++) { const lord = DASHA_SEQ[(i0 + k) % 9], e = s + len * DASHA_YRS[lord] / 120; out.push({ lord, start: s, end: e }); s = e; }
  return out;
}
const periodAt = (list, ms) => list.find(x => ms >= x.start && ms < x.end) || null;
function transitSigns(ms) { const o = {}; for (const p of PL) o[p] = signOf(sidLon(p, ms)); return o; }
// classical refinements from the deep model when it is available (skill): vedha (obstruction) and Ashtakavarga bindus
let TR = null;
function gocharOne(p, signs, moonSign) {
  const h = houseFrom(signs[p], moonSign); let good = GOOD[p].includes(h), vedha = null;
  if (good && TR && TR.vedha[p] && TR.vedha[p][h]) { const vh = TR.vedha[p][h];
    // a slow planet is obstructed only by slow planets; the fast Moon at one instant is never counted
    for (const o of (SLOW.includes(p) ? SLOW : PL.filter(x => x !== "Moon"))) { if (o === p || TR.no_vedha.some(x => x.includes(o) && x.includes(p)) || !(TR.vedha[o] || o === "Rahu" || o === "Ketu")) continue;
      if (houseFrom(signs[o], moonSign) === vh) { vedha = o; break; } } }
  if (vedha) good = false;
  let relieved = null;                                   // vipareeta vedha: a planet in the paired house relieves a bad position
  if (!good && !vedha && TR && TR.vedha[p]) {
    const pool = SLOW.includes(p) ? SLOW : PL.filter(x => x !== "Moon");
    for (const [gh, vh] of Object.entries(TR.vedha[p])) if (vh === h) for (const o of pool) {
      if (o === p || TR.no_vedha.some(x => x.includes(o) && x.includes(p))) continue;
      if (houseFrom(signs[o], moonSign) === +gh) { relieved = o; break; } }
  }
  if (relieved) good = true;
  const bindus = TR && TR.bav[p] ? TR.bav[p][signs[p]] : null;
  return { p, h, good, vedha, relieved, bindus, v: (good ? 1 : -1) + (bindus === null ? 0 : Math.max(-0.5, Math.min(0.5, (bindus - 4) / 8))) };
}
function gochar(signs, moonSign, planets) {
  let s = 0, w = 0; const rows = [];
  for (const p of planets) { const r = gocharOne(p, signs, moonSign); s += GW[p] * r.v; w += GW[p]; rows.push(r); }
  return { score: s / w, rows };
}
const toneOf = sc => (sc > 0.1 ? "good" : sc < -0.6 ? "care" : "mixed");
const SLOW = ["Jupiter", "Saturn", "Rahu", "Ketu"], FAST = ["Sun", "Mars", "Mercury", "Venus"];
const joinAnd = a => (a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1]);
function bisect(fn, a, b, tol) { const fa = fn(a); while (b - a > tol) { const m = (a + b) / 2; if (fn(m) === fa) a = m; else b = m; } return b; }
const speedSign = (p, ms) => { const d = ((sidLon(p, ms + 3600000) - sidLon(p, ms) + 540) % 360) - 180; return d < 0 ? -1 : 1; };
function skyEvents(startMs, endMs, ingressOf, stationOf) {
  const ev = [];
  let prevS = {}, prevV = {};
  for (const p of ingressOf) prevS[p] = signOf(sidLon(p, startMs));
  for (const p of stationOf) prevV[p] = speedSign(p, startMs);
  for (let t = startMs + DAY; t <= endMs; t += DAY) {
    for (const p of ingressOf) { const s = signOf(sidLon(p, t)); if (s !== prevS[p]) { const at = bisect(x => signOf(sidLon(p, x)), t - DAY, t, 3600000); ev.push({ ms: at, kind: "ingress", p, sign: s, text: (p === "Rahu" ? "Rahu enters " + SIGNS[s] + " and Ketu enters " + SIGNS[(s + 6) % 12] : p + " enters " + SIGNS[s]) }); prevS[p] = s; } }
    for (const p of stationOf) { const v = speedSign(p, t); if (v !== prevV[p]) { const at = bisect(x => speedSign(p, x), t - DAY, t, 3600000); ev.push({ ms: at, kind: "station", p, text: p + (v < 0 ? " turns retrograde" : " turns direct") }); prevV[p] = v; } }
  }
  return ev;
}
function moonPhases(startMs, endMs) {
  const out = [];
  for (const [lon, name] of [[0, "Amavasya (new moon)"], [180, "Purnima (full moon)"]]) {
    let t = startMs;
    for (let i = 0; i < 30; i++) { const r = A.SearchMoonPhase(lon, new Date(t), 40); if (!r) break; const ms = r.date.getTime(); if (ms > endMs) break; out.push({ ms, kind: "phase", text: name }); t = ms + 5 * DAY; }
  }
  return out;
}
function eclipses(startMs, endMs) {
  const out = [];
  try {
    let e = A.SearchLunarEclipse(new Date(startMs));
    while (e.peak.date.getTime() <= endMs) { if (e.kind !== "penumbral") out.push({ ms: e.peak.date.getTime(), kind: "eclipse", text: "Lunar eclipse (" + e.kind + ")" }); e = A.NextLunarEclipse(e.peak); }
    let s = A.SearchGlobalSolarEclipse(new Date(startMs));
    while (s.peak.date.getTime() <= endMs) { out.push({ ms: s.peak.date.getTime(), kind: "eclipse", text: "Solar eclipse (" + s.kind + ")" }); s = A.NextGlobalSolarEclipse(s.peak); }
  } catch (e) { /* eclipse search is optional */ }
  return out;
}
function saturnWindows(moonSign, fromMs, toMs) {
  const STEP = 6 * DAY, raw = { sade: [], dhaiya: [] };
  let cur = { sade: null, dhaiya: null };
  for (let t = fromMs; t <= toMs; t += STEP) {
    const rel = (signOf(sidLon("Saturn", t)) - moonSign + 12) % 12;
    const st = { sade: rel === 11 || rel === 0 || rel === 1, dhaiya: rel === 3 || rel === 7 };
    for (const k of ["sade", "dhaiya"]) {
      if (st[k] && !cur[k]) cur[k] = { start: t, end: t };
      else if (st[k]) cur[k].end = t;
      else if (cur[k]) { raw[k].push(cur[k]); cur[k] = null; }
    }
  }
  for (const k of ["sade", "dhaiya"]) if (cur[k]) raw[k].push(cur[k]);
  const merge = (arr, gap) => { const o = []; for (const w of arr) { if (o.length && w.start - o[o.length - 1].end < gap) o[o.length - 1].end = w.end; else o.push({ start: w.start, end: w.end }); } return o; };
  return { sade: merge(raw.sade, 300 * DAY), dhaiya: merge(raw.dhaiya, 300 * DAY) };
}
// ---- dates shown in IST ----
function fmtDate(ms, short) { const d = new Date(ms + IST); return d.getUTCDate() + " " + MONTHS[d.getUTCMonth()] + (short ? "" : " " + d.getUTCFullYear()); }
function fmtMonth(ms) { const d = new Date(ms + IST); return MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear(); }
const reduce9 = n => { while (n > 9) n = String(n).split("").reduce((a, b) => a + +b, 0); return n; };
function nameNumber(name, sys) {
  let tot = 0; for (const ch of name.toUpperCase()) { if (ch < "A" || ch > "Z") continue; tot += sys === "pythagorean" ? ((ch.charCodeAt(0) - 65) % 9) + 1 : (CHALDEAN[ch] || 0); }
  return tot ? { total: tot, number: reduce9(tot), planet: MULANK_PLANET[reduce9(tot)] } : null;
}

// ---- the chart ----
function depthOf(inp) {
  const hasDate = Array.isArray(inp.date) && inp.date.length === 3, hasTime = Array.isArray(inp.time), hasPlace = !!(inp.place && isFinite(inp.place.lat) && isFinite(inp.place.lon));
  if (!hasDate) return inp.name ? 1 : 0;
  return hasTime && hasPlace ? 4 : hasTime ? 3 : 2;
}
function computeChart(inp) {
  const depth = depthOf(inp); if (depth < 2) return { depth };
  const tz = (inp.place && inp.place.tz != null ? inp.place.tz : inp.tz != null ? inp.tz : "Asia/Kolkata");
  const [y, m, d] = inp.date, [h, mi] = inp.time || [12, 0];
  const birthMs = localToUTC(y, m, d, h, mi, tz);
  const c = { depth, tz, birthMs, date: [y, m, d], time: inp.time || null, planets: {}, warnings: [] };
  for (const p of PL) {
    const lon = sidLon(p, birthMs), sign = signOf(lon), nk = nakOf(lon);
    c.planets[p] = { name: p, lon, sign, deg: lon - sign * 30, nak: nk.i, pada: nk.pada, dignity: dignity(p, sign), d9: d9Sign(lon),
      retro: p === "Rahu" || p === "Ketu" ? true : (p === "Sun" || p === "Moon" ? false : speedSign(p, birthMs) < 0) };
    c.planets[p].vargottama = c.planets[p].d9 === sign;
  }
  const sun = c.planets.Sun.lon;
  for (const p of ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]) { const dd = Math.abs(((c.planets[p].lon - sun + 540) % 360) - 180); c.planets[p].combust = dd < 8; }
  const moon = c.planets.Moon;
  c.moonCertain = true; c.nakCertain = true;
  if (depth === 2) {
    const a = sidLon("Moon", localToUTC(y, m, d, 0, 0, tz)), b = sidLon("Moon", localToUTC(y, m, d, 23, 59, tz));
    c.moonCertain = signOf(a) === signOf(b); c.nakCertain = nakOf(a).i === nakOf(b).i;
    c.moonAlt = [signOf(a), signOf(b)]; c.nakAlt = [nakOf(a).i, nakOf(b).i];
    for (const p of ["Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]) {
      const s1 = signOf(sidLon(p, localToUTC(y, m, d, 0, 0, tz))), s2 = signOf(sidLon(p, localToUTC(y, m, d, 23, 59, tz)));
      if (s1 !== s2) { c.planets[p].edge = true; c.warnings.push(p + " changed sign on this day (" + SIGNS[s1] + " to " + SIGNS[s2] + "). Birth time is needed to be sure."); }
    }
  } else {
    const nfrac = (moon.lon % (360 / 27)); if (nfrac < 0.05 || nfrac > 360 / 27 - 0.05) c.warnings.push("The Moon is at the very edge of a nakshatra. A few minutes' error in birth time can change the birth star and the whole dasha timeline. Confirm the time before relying on the periods section.");
    for (const p of PL) { const dg = c.planets[p].deg; if (dg < 0.2 || dg > 29.8) { c.planets[p].edge = true; c.warnings.push(p + " is at the very edge of " + SIGNS[c.planets[p].sign] + " (" + dg.toFixed(2) + "°). A few minutes' error in birth time can move it to the next sign."); } }
  }
  if (depth === 4) {
    const { lat, lon } = inp.place, al = ascendant(birthMs, lat, lon), s = signOf(al), nk = nakOf(al);
    c.asc = { lon: al, sign: s, deg: al - s * 30, nak: nk.i, pada: nk.pada };
    let before = null, after = null;
    for (let k = 1; k <= 130; k++) { if (after === null && signOf(ascendant(birthMs + k * 60000, lat, lon)) !== s) after = k; if (before === null && signOf(ascendant(birthMs - k * 60000, lat, lon)) !== s) before = k; if (before !== null && after !== null) break; }
    c.asc.marginMin = Math.min(before === null ? 999 : before, after === null ? 999 : after);
    if (c.asc.marginMin <= 10) c.warnings.push("The lagna changes sign within " + c.asc.marginMin + " minutes of your birth time. If the recorded time is rough, house-based sections may shift. Confirm the time from a hospital record if you can.");
    c.ref = "lagna"; c.refSign = s;
  } else if (c.moonCertain) { c.ref = "moon"; c.refSign = moon.sign; } else { c.ref = null; }
  if (c.ref) {
    c.houses = [];
    for (let i = 0; i < 12; i++) c.houses.push({ n: i + 1, sign: (c.refSign + i) % 12, lord: SIGN_LORD[(c.refSign + i) % 12], planets: [] });
    for (const p of PL) { const hh = houseFrom(c.planets[p].sign, c.refSign); c.planets[p].house = hh; c.houses[hh - 1].planets.push(p); }
  }
  // strength (one score used everywhere, so sections cannot contradict each other)
  c.strength = {};
  for (const p of PL) {
    const pl = c.planets[p]; let s = 0; const why = [];
    const dv = { exalted: 2, "own sign": 1.5, "friend's sign": 0.5, "enemy's sign": -0.5, debilitated: -2 }[pl.dignity] || 0;
    if (dv) { s += dv; why.push(pl.dignity); }
    if (depth === 4) {
      const hh = pl.house;
      if ([1, 4, 7, 10].includes(hh)) { s += 1; why.push("in an angle house (kendra)"); }
      else if ([5, 9].includes(hh)) { s += 1; why.push("in a trine house (trikona)"); }
      else if ([6, 8, 12].includes(hh)) { if (MALEFIC.has(p) && hh === 6) { s += 0.5; why.push("firm planet in the 6th: fights well"); } else { s -= 1; why.push("in a difficult house (6/8/12)"); } }
      if (MALEFIC.has(p) && (hh === 3 || hh === 11)) { s += 0.5; why.push("in a growth house: improves with time"); }
      if (DIG[p] === hh) { s += 1; why.push("directional strength"); }
    }
    if (pl.vargottama) { s += 0.5; why.push("same sign in navamsa (vargottama)"); }
    if (pl.combust) { s -= 0.5; why.push("close to the Sun (combust)"); }
    c.strength[p] = { score: s, why };
  }
  const order = PL.filter(p => p !== "Rahu" && p !== "Ketu").sort((a, b) => c.strength[b].score - c.strength[a].score);
  c.support = order[0]; c.care = order[order.length - 1];
  if (depth >= 3) { c.dashas = vimshottari(moon.lon, birthMs); }
  return c;
}

// ---------- chart faults and a report-wide remedy picker (Dec 2026) ----------
// Each planet's remedies come from its persona, keyed by the KIND of fault, so different faults give
// different advice, and the picker never prints the same remedy twice in one report.
const FAULT_SEV = ["debilitated", "combust", "afflicted", "hard_lord", "hidden_house", "retrograde", "weak", "overbright"];
const FAULT_ASPECT = { Saturn: [3, 7, 10], Mars: [4, 7, 8], Rahu: [5, 7, 9], Ketu: [5, 7, 9] };
function chartFaults(c, p, given) {
  // when the Python engine has already read this planet (the question cards), use its exact fault list
  if (given && given[p]) return given[p];
  const pl = c.planets[p], f = [];
  if (!pl) return f;
  const owns = c.ref === "lagna" && c.houses ? c.houses.filter(h => h.lord === p).map(h => h.n) : [];
  const yk = q => { const o = c.houses ? c.houses.filter(h => h.lord === q).map(h => h.n) : []; return o.some(n => [4, 7, 10].includes(n)) && o.some(n => [5, 9].includes(n)); };
  const hard = owns.filter(n => [6, 8, 12].includes(n) && !(n === 8 && (p === "Sun" || p === "Moon")));
  const viparita = hard.length > 0 && [6, 8, 12].includes(pl.house) && !owns.includes(1);
  if (pl.dignity === "debilitated") f.push(["debilitated", p + " is debilitated in " + SIGNS[pl.sign] + (pl.retro ? " (retrograde: tradition reads this as lifting the fall)" : "")]);
  if (pl.combust) f.push(["combust", p + " is close to the Sun (combust)"]);
  const aff = [];
  for (const m in FAULT_ASPECT) { if (m === p || (m + p).match(/RahuKetu|KetuRahu/) || yk(m)) continue;
    const d = (pl.sign - c.planets[m].sign + 12) % 12 + 1;
    if (c.planets[m].sign === pl.sign) aff.push("joined by " + m); else if (!["Rahu", "Ketu"].includes(m) && FAULT_ASPECT[m].includes(d)) aff.push("aspected by " + m); }
  if (aff.length) f.push(["afflicted", p + " is " + aff.join(", ")]);
  if (hard.length && !owns.includes(1) && !owns.some(n => n === 5 || n === 9) && !viparita) f.push(["hard_lord", p + " rules your " + hard.map(ord).join(", ") + " house"]);
  if (pl.house && [6, 8, 12].includes(pl.house) && !viparita) f.push(["hidden_house", p + " sits in your " + ord(pl.house) + " house"]);
  if (pl.retro && !["Sun", "Moon", "Rahu", "Ketu"].includes(p) && pl.dignity !== "debilitated") f.push(["retrograde", p + " is retrograde"]);
  if (!f.length && c.strength && c.strength[p] && c.strength[p].score < 0) f.push(["weak", p + " is weak (" + (c.strength[p].why.join(", ") || "low strength") + ")"]);
  const known = (PERSONA[p] && PERSONA[p].faults) || {};
  return f.filter(x => known[x[0]]).sort((a, b) => FAULT_SEV.indexOf(a[0]) - FAULT_SEV.indexOf(b[0]));
}
const THEME_RX = { screens: /screen|social media|news|phone|app-free|notification/, writing: /in writing|written|writing|term sheet|document/,
  exercise: /exercise|sport|running|\brun\b|walk|strength training|sweat|stretching|yoga/, finish: /finish|half-done|backlog|pending/,
  northeast: /north-east/, sleep: /sleep|bedtime|bedroom/, checkup: /check-up|checkups|check of/, sunlight: /sunlight|daylight/,
  silence: /silence|meditation|breathing/, elders: /elder|senior|father/ };
const themesOf = t => Object.keys(THEME_RX).filter(k => THEME_RX[k].test(t.toLowerCase()));
function makePicker(c, given) {
  const used = new Set(), usedTheme = new Set();
  const norm = t => t.toLowerCase().replace(/\W+/g, " ").trim();
  // only remedies for faults this chart really has: a transit of a planet without faults gets no borrowed advice
  const pool = p => { const P_ = PERSONA[p]; if (!P_) return [];
    return chartFaults(c, p, given).map(x => x[0]).flatMap(t => Object.entries(P_.faults[t].remedies).map(([ax, tx]) => ({ ax, t: tx, fault: t }))); };
  const fresh = t => { const k = norm(t), th = themesOf(t); if (used.has(k) || th.some(x => usedTheme.has(x))) return false; used.add(k); th.forEach(x => usedTheme.add(x)); return true; };
  return {
    used,
    next(p, n = 1) { const out = []; for (const r of pool(p)) { if (out.length >= n) break; if (fresh(r.t)) out.push(r); } return out; },
    text(p, n = 1) { return this.next(p, n).map(r => r.t.charAt(0).toUpperCase() + r.t.slice(1) + ".").join(" "); },
    once(t) { return t && fresh(t) ? t : ""; },
  };
}

// ================= report.js : builds the report (same sections, same order, every time) =================
const ord = n => n + (n % 10 === 1 && n !== 11 ? "st" : n % 10 === 2 && n !== 12 ? "nd" : n % 10 === 3 && n !== 13 ? "rd" : "th");
const sg = i => SIGNS[i] + " (" + SIGNS_HI[i] + ")";
const pn = p => p + " (" + PL_HI[p] + ")";
const strengthWord = s => (s >= 1.5 ? "strong" : s <= -1 ? "in need of support" : "of average strength");
const TONE_WORD = { good: "Supportive", mixed: "Mixed", care: "Go steady" };
const CTA = { name: "Tarot Talk By Sakshi", phone: "70429 07118", url: "https://wa.me/917042907118", line: "Want Sakshi to read this report with you? Personal guidance starts at ₹99 on WhatsApp." };

function normalizeInput(inp) {
  const o = Object.assign({}, inp);
  o.name = (o.name || "").trim();
  if (typeof o.date === "string" && /^\d{4}-\d{1,2}-\d{1,2}$/.test(o.date)) o.date = o.date.split("-").map(Number); else if (!Array.isArray(o.date)) o.date = null;
  if (typeof o.time === "string" && /^\d{1,2}:\d{2}/.test(o.time)) o.time = o.time.split(":").slice(0, 2).map(Number); else if (!Array.isArray(o.time)) o.time = null;
  if (o.place && !(isFinite(o.place.lat) && isFinite(o.place.lon))) o.place = null;
  o.scope = SCOPES[o.scope] ? o.scope : "complete";
  const now = o.today ? (typeof o.today === "number" ? o.today : Date.parse(o.today + "T06:30:00Z")) : Date.now();
  o.now = now; const d = new Date(now + IST);
  o.nowY = d.getUTCFullYear(); o.nowM = d.getUTCMonth() + 1;
  o.year = +o.year || o.nowY; o.month = +o.month || o.nowM;
  // the past is shown only when asked: a past year chosen, the year-change scope, or past: true
  o.past = !!o.past || o.scope === "transition" || o.scope === "year" || o.year < o.nowY;   // a year asked for by name is shown whole
  const pr = o.profile || {}, pick = (v, list) => (list.includes(v) ? v : null);
  o.profile = { relation: pick(pr.relation, ["single", "committed", "married"]), work: pick(pr.work, ["student", "job", "business", "homemaker", "notworking"]), kids: pick(pr.kids, ["yes", "no", "planning"]),
    debt: pr.debt === true || pr.debt === "yes" ? true : pr.debt === false || pr.debt === "no" ? false : null, focus: pick(pr.focus, ["love", "work", "money", "health", "family", "growth"]), preference: pick(pr.preference, ["both", "secular", "devotional"]) };
  return o;
}
function findCity(cities, q) {
  q = (q || "").toLowerCase().trim(); if (!q || !cities) return [];
  const out = [], starts = [], has = [];
  for (const r of cities.c) { const n = r[0].toLowerCase(); if (n === q) out.push(r); else if (n.startsWith(q)) starts.push(r); else if (n.includes(q)) has.push(r); }
  return out.concat(starts, has).slice(0, 8).map(r => ({ name: r[0], country: r[1], lat: r[2], lon: r[3], tz: cities.tz[r[4]] }));
}

function findYogas(c) {
  const y = [], P = c.planets;
  if (P.Sun.sign === P.Mercury.sign && !P.Mercury.edge && !P.Sun.edge) y.push({ h: "Budhaditya yoga", tag: "A", x: "Sun and Mercury share a sign. Tradition links this with intelligence and skill with words." + (P.Mercury.combust ? " Mercury is very close to the Sun here, which tradition says softens the result." : "") });
  if (c.moonCertain) {
    if ([1, 4, 7, 10].includes(houseFrom(P.Jupiter.sign, P.Moon.sign))) y.push({ h: "Gajakesari yoga", tag: "A", x: "Jupiter is in an angle from the Moon. Tradition links this with good sense, respect and helpful people." });
    if (P.Moon.sign === P.Mars.sign) y.push({ h: "Chandra-Mangal yoga", tag: "A", x: "Moon and Mars share a sign. Tradition links this with enterprise and the drive to earn." });
  }
  if (c.depth === 4) {
    const names = { Mars: "Ruchaka", Mercury: "Bhadra", Jupiter: "Hamsa", Venus: "Malavya", Saturn: "Shasha" };
    for (const p in names) { const pl = P[p]; if ([1, 4, 7, 10].includes(pl.house) && (pl.dignity === "exalted" || pl.dignity === "own sign")) y.push({ h: names[p] + " yoga (Pancha Mahapurusha)", tag: "A", x: p + " is in its own or exalted sign in an angle house. Tradition counts this among the five great-person yogas. It brings out the best qualities of " + p + "." }); }
    const yk = YOGAKARAKA[c.asc.sign];
    if (yk) y.push({ h: "Yogakaraka planet: " + yk, tag: "A", x: "For " + SIGNS[c.asc.sign] + " lagna, " + yk + " rules both an angle house and a trine house. Tradition treats it as your most helpful planet, so its periods deserve attention." });
    const mh = P.Mars.house;
    if ([1, 4, 7, 8, 12].includes(mh)) y.push({ h: "Manglik (Kuja dosha)", tag: "B", x: "Mars is in the " + ord(mh) + " house from the lagna, which tradition calls Manglik. It is very common, and several classical rules soften or cancel it" + (P.Mars.dignity === "exalted" || P.Mars.dignity === "own sign" ? " (Mars in its own or exalted sign, as here, is one of them)" : "") + ". It is a point to match in marriage, not something to fear." });
  }
  if (c.depth >= 3) {
    const side = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"].map(p => norm(P[p].lon - P.Rahu.lon) < 180);
    if (side.every(x => x) || side.every(x => !x)) y.push({ h: "Kaal Sarp pattern", tag: "C", x: "All seven planets sit on one side of the Rahu-Ketu line. This is a modern idea that the classical texts do not list. It needs no fear and no costly puja." });
  }
  return y;
}

function buildReport(input) {
  const inp = normalizeInput(input), depth = depthOf(inp), c = computeChart(inp), now = inp.now;
  const S = [], want = k => inp.scope === "complete" || inp.scope === k;
  const sec = (id, scope, title, hi, tier, basis, blocks) => S.push({ id, scope, title, hi, tier, basis, blocks: blocks.filter(Boolean) });
  const lock = (need, what) => ({ t: "note", kind: "lock", x: "Add your " + need + " to unlock: " + what + "." });
  const R = { version: VERSION, meta: { name: inp.name || "", depth, depthLabel: depth ? DEPTH_INFO[depth].label : "", scope: inp.scope, scopeLabel: inp.scope === "transition" ? inp.year + " to " + (inp.year + 1) : inp.scope === "year" ? "Year " + inp.year : inp.scope === "month" ? MONTHS_FULL[inp.month - 1] + " " + inp.year : SCOPES[inp.scope], year: inp.year, month: inp.month,
    born: inp.date ? inp.date[2] + " " + MONTHS[inp.date[1] - 1] + " " + inp.date[0] + (inp.time ? ", " + String(inp.time[0]).padStart(2, "0") + ":" + String(inp.time[1]).padStart(2, "0") : "") + (inp.place && inp.place.name ? ", " + inp.place.name : "") : "",
    generated: fmtDate(now), cta: CTA }, sections: S, warnings: (c.warnings || []) };
  if (!depth) { R.error = "Enter at least a name or a date of birth."; return R; }
  const P = c.planets, basisTxt = ["", "name", "date of birth", "date and time of birth", "date, time and place of birth"][depth];
  // one remedy picker for the whole report: each remedy is printed once, chosen by the planet's own faults
  const Qf = input.problems && input.problems.faults ? input.problems.faults : [];
  // the Python engine's fault list (with neecha bhanga, functional nature, viparita) is used for every planet when given
  const given = {}; const cf = input.problems && input.problems.chart_faults;
  if (cf) for (const p in cf) given[p] = cf[p]; else for (const f of Qf) given[f.planet] = f.types.map((t, i) => [t, f.facts[i]]);
  const K = c.ref === "lagna" && input.pack ? input.pack : null;   // the deep model's chart pack (skill); null on the web page
  // a period's "use it to ..." advice feeds its planet; leave it out when that planet works against this chart (18 Dec 2026)
  const mdTxt = lord => { const t = MD_TXT[lord] || "", pl = K && K.strength && K.strength.planets[lord];
    return pl && pl.E < 0 ? t.replace(/\s*Use it to [^.]*\./, "") : t; };
  if (K) { c.support = K.strength.helper; c.care = K.strength.pressure; }
  TR = K ? K.transit_rules : null;                                  // vedha and bindus only with the deep model
  const kStr = p => K && K.strength.planets[p];
  const sw = p => kStr(p) ? kStr(p).word : strengthWord(c.strength[p].score);   // one strength word everywhere
  const RP = makePicker(c, given);
  // v4 layout (owner, 14 Dec 2026): one home per fact; used with the deep pack for the complete report without questions
  const V4 = !!K && inp.scope === "complete" && !(input.problems && (input.problems.mode === "stop" || (input.problems.areas && input.problems.areas.length))) && input.layout !== "v3";
  let lifeItems = null;
  for (const f of Qf) { for (const r of f.remedies || []) RP.once(r.text); RP.once(f.worship); }
  const carded = new Set(Qf.map(f => f.planet));
  const firstStep = (() => { const sw = input.problems && input.problems.start_with; const t = sw && ((sw.once || [])[0] || (sw.daily || [])[0]);
    if (t) return t; const r = RP.next(c.care)[0]; return r ? r.t.charAt(0).toUpperCase() + r.t.slice(1) + "." : FREE_REMEDY[c.care]; })();
  const seenCare = new Set();
  const mul = inp.date ? reduce9(inp.date[2]) : null, bhag = inp.date ? reduce9(String(inp.date[0]) + inp.date[1] + inp.date[2]) : null;
  const nmC = inp.name ? nameNumber(inp.name, "chaldean") : null, nmP = inp.name ? nameNumber(inp.name, "pythagorean") : null;
  const moonS = depth >= 2 && c.moonCertain ? P.Moon.sign : null;
  const age = ms => Math.floor((ms - c.birthMs) / YEAR_MS);
  const prof = inp.profile, told = [prof.relation && PROFILE_WORD[prof.relation], prof.work && PROFILE_WORD[prof.work], prof.kids === "yes" ? "Has children" : prof.kids === "planning" ? "Planning a child" : null, prof.debt ? "Has loans" : null].filter(Boolean);

  const missing = depth === 4 ? null : depth === 3 ? "Add the place of birth for lagna, houses, yogas and life areas from the lagna." : depth === 2 ? "Add the time of birth for exact Moon sign, nakshatra and dasha periods. Add the place too for the full kundli." : "Add the date of birth for signs, numbers and monthly themes.";
  if (depth === 2 && !c.moonCertain) R.warnings.push("The Moon changed sign on your birth date. Your Moon sign is either " + SIGNS[c.moonAlt[0]] + " or " + SIGNS[c.moonAlt[1]] + ". Parts that need the Moon sign are held back until you add the birth time.");

  // ---------- 1. GENERAL ----------
  if (want("general")) {
    const rows = [];
    if (inp.name) rows.push(["Name", inp.name]);
    if (depth >= 2) {
      rows.push(["Born", R.meta.born]);
      if (depth === 4) rows.push(["Lagna (rising sign)", sg(c.asc.sign) + ", " + c.asc.deg.toFixed(1) + "°"]);
      rows.push(["Moon sign (rashi)", moonS !== null ? sg(moonS) : SIGNS[c.moonAlt[0]] + " or " + SIGNS[c.moonAlt[1]] + " (needs birth time)"]);
      rows.push(["Birth star (nakshatra)", c.nakCertain ? NAK[P.Moon.nak][0] + " (" + NAK[P.Moon.nak][1] + ")" + (depth >= 3 ? ", pada " + P.Moon.pada : "") : NAK[c.nakAlt[0]][0] + " or " + NAK[c.nakAlt[1]][0] + " (needs birth time)"]);
      rows.push(["Sun sign (Vedic)", sg(P.Sun.sign)]);
      rows.push(["Mulank (birth number)", mul + ", ruled by " + MULANK_PLANET[mul]]);
      rows.push(["Bhagyank (destiny number)", bhag + ", ruled by " + MULANK_PLANET[bhag]]);
    }
    if (told.length) rows.push(["You told us", told.join(" · ")]);
    if (nmC) rows.push(["Name number", nmC.number + " (Chaldean)" + (nmP && nmP.number !== nmC.number ? ", " + nmP.number + " (Pythagorean)" : "")]);
    if (K) rows.push(["Birth-time check", K.birth_time.lagna_stable ? "Lagna stays the same within ±" + K.birth_time.minutes + " minutes" + (K.birth_time.unstable_vargas.length ? "; these finer charts change and are not used: " + K.birth_time.unstable_vargas.join(", ") : "") : "Lagna changes within ±" + K.birth_time.minutes + " minutes: please confirm the birth time"]);
    sec("identity", "general", "Birth details", "जन्म परिचय", "calc", basisTxt, [{ t: "kv", rows },
      depth >= 2 ? { t: "note", kind: "info", x: "Vedic astrology uses the sidereal zodiac, so your Vedic Sun sign is often one sign behind the Western one." } : null]);

    if (depth >= 3) {
      const el = norm(P.Moon.lon - P.Sun.lon), ti = Math.floor(el / 12), paksha = ti < 15 ? "Shukla (waxing)" : "Krishna (waning)";
      const tn = ti === 14 ? "Purnima" : ti === 29 ? "Amavasya" : TITHI[ti % 15];
      const yg = YOGA27[Math.floor(norm(P.Sun.lon + P.Moon.lon) / (360 / 27))];
      const kI = Math.floor(el / 6), BP_K = BIRTH_PANCHANG.karana[kI === 0 ? 10 : kI >= 57 ? kI - 50 : (kI - 1) % 7];   // Kimstughna, Shakuni/Chatushpada/Naga, then the 7 movable
      const local = new Date(c.birthMs + tzOffsetMin(c.tz, c.birthMs) * 60000); let wd = local.getUTCDay(), wnote = "";
      if (depth === 4) { try { const mid = localToUTC(inp.date[0], inp.date[1], inp.date[2], 0, 0, c.tz), sr = A.SearchRiseSet(A.Body.Sun, new A.Observer(inp.place.lat, inp.place.lon, 0), +1, new Date(mid), 1); if (sr && c.birthMs < sr.date.getTime()) { wd = (wd + 6) % 7; wnote = " (born before sunrise, so the Vedic day is the previous one)"; } } catch (e) { } }
      const nk = NAK[P.Moon.nak];
      sec("panchang", "general", "Birth panchang", "जन्म पंचांग", "calc", basisTxt, [{ t: "kv", rows: [
        ["Vaar (day)", WEEKDAY[wd] + ", day of " + VAAR_LORD[wd] + wnote], ["Tithi", tn + ", " + paksha + " paksha"], ["Nakshatra", nk[0] + " pada " + P.Moon.pada + ", star lord " + nakOf(P.Moon.lon).lord],
        ["Nakshatra deity", nk[2]], ["Yoga", yg], ["Karana", BP_K.name]] },
        { t: "p", x: "Your birth star " + nk[0] + " carries the theme of " + nk[3] + "." }]);
      // what the granth says about a person born in each limb (Mansagari, owner 14 Dec 2026); 'sensitive' items never printed
      const BPD = BIRTH_PANCHANG, tIdx = ti === 14 ? 14 : ti === 29 ? 15 : ti % 15, grp = BPD.tithi_group[(ti % 15) % 5];
      const bpRows = [["Tithi: " + BPD.tithi[tIdx].name + (V4 ? ", " + paksha.split(" ")[0] + " paksha" : ""), BPD.tithi[tIdx]], ["Tithi group: " + grp.name, grp], ["Weekday: " + WEEKDAY[wd] + (V4 && wnote ? " (born before sunrise, so the Vedic day is the one before)" : ""), BPD.vara[wd]],
        ["Nakshatra: " + nk[0] + (V4 ? " pada " + P.Moon.pada + ", deity " + nk[2] : ""), BPD.nakshatra[P.Moon.nak]], ["Yoga: " + yg, BPD.yoga[Math.floor(norm(P.Sun.lon + P.Moon.lon) / (360 / 27))]], ["Karana: " + BP_K.name, BP_K]];
      const cap = a => a.length ? a.join(", ").replace(/^./, m => m.toUpperCase()) + "." : "-";
      sec("janmaphal", "general", "Born in: what the granth says", "जन्म फल", "B", "Mansagari", [
        { t: "table", head: ["You were born in", "Gifts the text names", "Watch-points the text names"], rows: bpRows.map(([l, e]) => [l, cap(e.gifts), cap(e.watch)]) },
        { t: "note", kind: "info", x: "Source: Mansagari, with Vanshidhar's Hindi commentary (birth results of tithi, weekday, nakshatra, yoga and karana), in plain words. Everyone born in the same hours shares these lines, so they describe tendencies; your lagna, Moon and planets make them personal. A watch-point is a habit to keep an eye on, not a verdict." }]);
    } else if (depth === 2) sec("panchang", "general", "Birth panchang", "जन्म पंचांग", "calc", basisTxt, [lock("time of birth", "tithi, yoga, exact nakshatra pada and the Vedic weekday")]);

    const nb = [];
    if (mul) nb.push({ h: "Mulank " + mul + " · " + pn(MULANK_PLANET[mul]), tag: "C", x: "From the day you were born. People of this number are described as " + MULANK_TXT[mul] + "." });
    if (bhag) nb.push({ h: "Bhagyank " + bhag + " · " + pn(MULANK_PLANET[bhag]), tag: "C", x: "From your full date of birth. It shows the direction life pushes you in: " + MULANK_TXT[bhag] + "." });
    if (nmC) nb.push({ h: "Name number " + nmC.number + " · " + pn(nmC.planet), tag: "C", x: "Chaldean total " + nmC.total + "." + (nmP && nmP.number !== nmC.number ? " The Pythagorean system gives " + nmP.number + " for the same name. The two systems often disagree, so treat name numbers lightly." : "") });
    if (mul && bhag) { const a = MULANK_PLANET[mul], b = MULANK_PLANET[bhag]; const fr = a === b || (FRIENDS[a] || []).includes(b) || (FRIENDS[b] || []).includes(a), en = (ENEMIES[a] || []).includes(b) || (ENEMIES[b] || []).includes(a);
      nb.push({ h: "How your two numbers sit together", tag: "C", x: a === b ? "Both numbers belong to " + a + ", so its nature shows strongly." : fr && !en ? a + " and " + b + " are friendly planets, so your nature and your direction support each other." : en ? a + " and " + b + " are not natural friends. Your nature and your direction pull differently, which builds range once you balance them." : a + " and " + b + " are neutral to each other." }); }
    if (nb.length) sec("numbers", "general", "Your numbers", "अंक ज्योतिष", "C", depth >= 2 ? "date of birth, name" : "name", [{ t: "cards", items: nb }]);
    if (depth >= 2) {
      const fp = depth === 4 ? SIGN_LORD[c.asc.sign] : moonS !== null ? SIGN_LORD[moonS] : MULANK_PLANET[mul];
      sec("basics", "general", "Favourable basics", "शुभ संकेत", "C", depth === 4 ? "lagna lord " + fp : moonS !== null ? "Moon sign lord " + fp : "mulank planet " + fp, [{ t: "kv", rows: [
        ["Your ruling planet", pn(fp)], ["Day", PL_DAY[fp]], ["Colours", PL_COLOUR[fp]], ["Direction", DIRECTION[fp]]] }]);
    }
  }

  // ---------- 2. OVERALL ----------
  if (want("overall") && depth >= 2) {
    const sig = [];
    if (depth === 4) sig.push({ h: "Lagna in " + sg(c.asc.sign), tag: "A", x: LAGNA_TXT[c.asc.sign] + " Your lagna lord is " + SIGN_LORD[c.asc.sign] + ", placed in the " + ord(P[SIGN_LORD[c.asc.sign]].house) + " house." });
    if (moonS !== null) sig.push({ h: "Moon in " + sg(moonS), tag: "A", x: MOON_TXT[moonS] });
    sig.push({ h: "Sun in " + sg(P.Sun.sign), tag: "A", x: "Your core drive works through " + SUN_KEY[P.Sun.sign] + "." });
    if (c.nakCertain) sig.push({ h: "Birth star " + NAK[P.Moon.nak][0], tag: "A", x: "Ruled by " + NAK[P.Moon.nak][2] + ". Its theme is " + NAK[P.Moon.nak][3] + "." });
    sec("signature", "overall", "Your signature", "आपकी पहचान", "A", basisTxt, [{ t: "cards", items: sig }, depth < 4 ? lock(depth === 3 ? "place of birth" : "time and place of birth", "your lagna, the sign that sets all twelve houses") : null]);

    const head = depth >= 3 ? ["Planet", "Sign", "Degree", "Nakshatra"] : ["Planet", "Sign"]; if (c.ref) head.push(c.ref === "lagna" ? "House" : "From Moon"); head.push("Notes");
    const rows = PL.map(p => { const pl = P[p], notes = [];
      if (pl.dignity && pl.dignity !== "neutral sign") notes.push(pl.dignity); if (pl.retro && p !== "Rahu" && p !== "Ketu") notes.push("retrograde"); if (pl.combust) notes.push("combust"); if (pl.vargottama && depth >= 3) notes.push("vargottama"); if (pl.edge) notes.push("on a sign edge");
      const r = [pn(p), p === "Moon" && moonS === null ? SIGNS[c.moonAlt[0]] + " / " + SIGNS[c.moonAlt[1]] : SIGNS[pl.sign]];
      if (depth >= 3) r.push(pl.deg.toFixed(1) + "°", NAK[pl.nak][0] + " " + pl.pada); if (c.ref) r.push(String(pl.house)); r.push(notes.join(", ")); return r; });
    sec("chart", "overall", depth === 4 ? "Your kundli" : "Your planets", "जन्म कुंडली", "calc", basisTxt, [
      c.ref ? { t: "kundli", title: c.ref === "lagna" ? "Lagna chart (North Indian style)" : "Moon chart (Chandra kundli)", houses: c.houses.map(h => ({ sign: h.sign + 1, planets: h.planets.map(p => ABBR[p] + (P[p].retro && p !== "Rahu" && p !== "Ketu" ? "ᴿ" : "")) })) } : null,
      { t: "table", head, rows },
      c.ref === "moon" ? { t: "note", kind: "info", x: "Without the birth place the lagna is unknown, so houses here are counted from your Moon sign. Tradition accepts the Moon chart as a second view of life." } : null]);

    if (depth === 4) sec("placements", "overall", "Planets in your houses", "भाव फल", "A", basisTxt, [{ t: "cards", items: PL.map(p => ({ h: pn(p) + " in the " + ord(P[p].house) + " house", tag: "", x: PIH[p][P[p].house - 1].charAt(0).toUpperCase() + PIH[p][P[p].house - 1].slice(1) + "." })) }]);

    if (K && K.conjunctions.length) S[S.length - 1].blocks.push({ t: "p", x: "**Planets together:** " + K.conjunctions.map(x => x.pair.join(" and ") + ": " + x.gist + " (" + x.verse + ")").join("; ") + "." });
    if (K) sec("lords", "overall", "Where your house lords sit", "भावेश फल", "A", basisTxt, [
      { t: "p", x: "Each house is a part of life, and its **lord** carries that part of life to wherever the lord sits (BPHS 24). Read your career, money and marriage houses first." },
      { t: "list", items: K.house_lords.map(h => "**" + ord(h.house) + " house, " + h.area + "** (" + h.sign + ", lord " + h.lord + " in the " + ord(h.in) + (h.strength_rank <= 3 ? "; one of your three strongest houses" : h.strength_rank >= 10 ? "; one of your three weakest houses" : "") + "): " + h.text) }]);
    const sc = PL.filter(p => p !== "Rahu" && p !== "Ketu");
    if (K) {
      const ks = K.strength.planets, roleT = p => ks[p].role, rs = p => ks[p].why.join("; ");
      sec("strength", "overall", "Planet strength", "ग्रह बल", "B", basisTxt, [
        { t: "p", x: "Two things are measured for each planet: **how strong** it is (six-fold strength, shadbala) and **whether it works for you** (its role for your lagna). The bar shows both together: right is help, left is pressure." },
        { t: "bars", min: -2.5, max: 2.5, items: PL.map(p => ({ label: p, value: ks[p].E, note: ks[p].word + ", " + roleT(p) + (rs(p) ? "; " + rs(p) : "") })) },
        { t: "cards", items: [
          { h: "Your strongest helper: " + pn(K.strength.helper), tag: "", tone: "good", x: "Lean on " + PL_KEY[K.strength.helper] + ". It is " + ks[K.strength.helper].word + " and " + roleT(K.strength.helper) + "." },
          { h: "Your strongest pressure: " + pn(K.strength.pressure), tag: "", tone: "care", x: "Matters of " + PL_KEY[K.strength.pressure] + " can overdo or push you. It is " + ks[K.strength.pressure].word + " but " + roleT(K.strength.pressure) + ". Its steps are on its card in Your questions or in the remedies." },
          { h: "Your weakest planet: " + pn(K.strength.weakest), tag: "", tone: "mixed", x: "Matters of " + PL_KEY[K.strength.weakest] + " need more conscious effort." + (rs(K.strength.weakest) ? " Reasons: " + rs(K.strength.weakest) + "." : "") }] }]);
    } else sec("strength", "overall", "Planet strength", "ग्रह बल", "B", basisTxt, [
      { t: "bars", min: -3, max: 4, items: sc.map(p => ({ label: p, value: c.strength[p].score, note: c.strength[p].why.join("; ") || "no special factor" })) },
      { t: "cards", items: [
        { h: "Your strongest support: " + pn(c.support), tag: "", tone: "good", x: "Lean on " + PL_KEY[c.support] + ". Reasons: " + (c.strength[c.support].why.join("; ") || "no weakening factor") + "." },
        { h: "Needs care: " + pn(c.care), tag: "", tone: "care", x: "Matters of " + PL_KEY[c.care] + " ask for more conscious effort. Reasons: " + (c.strength[c.care].why.join("; ") || "no strengthening factor") + ". See the remedies section." }] },
      { t: "note", kind: "info", x: "Simple view (sign placement only). The consultation report measures six-fold strength and each planet's role for your lagna." },
      depth < 4 ? { t: "note", kind: "info", x: "With the birth place added, house positions are also counted." } : null]);

    if (K) {
      const lv = { strong: "strong", moderate: "moderate", mild: "mild", cancelled: "cancelled", pattern: "general pattern", popular: "popular belief" };
      const items = K.yogas.filter(y => y.level !== "cancelled").map(y => ({ h: y.name.replace(/ \([^)]*\)$/, "") + (y.members.length ? " (" + y.members.join(" + ") + ")" : y.hi && y.hi !== y.name ? " (" + y.hi + ")" : "") + " · " + lv[y.level], tag: "", tone: y.kind === "good" ? (y.level === "mild" ? "mixed" : "good") : y.kind === "hard" ? "care" : "mixed",
        x: cap1(y.meaning || "a classical pattern") + "." + (y.members.length ? " Formed by " + y.members.join(" and ") + "." : "") + (y.level === "cancelled" ? " It does not work in your chart." : y.level === "mild" ? " It is weak here, so expect a small effect." : y.level === "pattern" ? " A pattern of the whole chart, read as a general tendency." : "") }));
      sec("yogas", "overall", "Yogas and patterns", "योग", "A", basisTxt, [{ t: "cards", items },
        { t: "note", kind: "info", x: "Each yoga is weighed by the strength of its planets, so a weak yoga is marked mild. Popular rules (Mangal dosha, Kaal Sarp) are named as popular, not classical." }]);
    } else {
    const yg = findYogas(c);
    sec("yogas", "overall", "Yogas and patterns", "योग", "A", basisTxt, [yg.length ? { t: "cards", items: yg } : { t: "p", x: "None of the checked patterns is present in this chart. That is normal and is not a weakness." },
      { t: "note", kind: "info", x: "Simple view. Checked: Budhaditya, Gajakesari, Chandra-Mangal" + (depth === 4 ? ", the five Mahapurusha yogas, Yogakaraka, Manglik" : "") + (depth >= 3 ? ", Kaal Sarp" : "") + ". The consultation report checks the full classical list with strength." }]);
    }
    const ec = [0, 0, 0, 0]; for (const p of PL) if (!(p === "Moon" && moonS === null)) ec[P[p].sign % 4]++; if (depth === 4) ec[c.asc.sign % 4]++;
    const top = ec.indexOf(Math.max(...ec)), ELT = ["action and confidence", "practical, steady work", "ideas and communication", "feeling and intuition"];
    sec("elements", "overall", "Element balance", "तत्व संतुलन", "calc", basisTxt, [{ t: "bars", min: 0, max: Math.max(...ec), items: ELEMENT.map((e, i) => ({ label: e, value: ec[i], note: ec[i] + (ec[i] === 1 ? " point" : " points") })) },
      { t: "p", x: (ec.filter(v => v === ec[top]).length === 1 ? ELEMENT[top] + " is your strongest element, so you naturally work through " + ELT[top] + "." : joinAnd(ELEMENT.filter((e, i) => ec[i] === ec[top])) + " lead together, so you mix " + ELEMENT.map((e, i) => ec[i] === ec[top] ? ELT[i] : null).filter(Boolean).join(" with ") + ".") + (ec.includes(0) ? " " + ELEMENT[ec.indexOf(0)] + " is missing, so " + ELT[ec.indexOf(0)] + " may need conscious practice." : "") }]);
  }

  // ---------- 3. LIFE AREAS ----------
  if (want("life") && depth >= 2) {
    if (!c.ref) sec("life", "life", "Your life areas", "जीवन के क्षेत्र", "A", basisTxt, [lock("time of birth", "readings for career, money, marriage, home, children and more")]);
    else {
      const items = LIFE_AREAS.map(([label, house, kar, tip]) => {
        const H = c.houses[house - 1], lord = H.lord, lp = P[lord]; let score = c.strength[lord].score; const bits = [];
        bits.push("The " + ord(house) + " house" + (c.ref === "moon" ? " from the Moon" : "") + " is " + SIGNS[H.sign] + ", ruled by " + lord + ". " + lord + " sits in the " + ord(lp.house) + " house (" + HOUSE_KEY[lp.house - 1] + ")" + ({ exalted: ", exalted", debilitated: ", debilitated", "own sign": ", in its own sign", "friend's sign": ", in a friend's sign", "enemy's sign": ", in an enemy's sign" }[lp.dignity] || "") + ".");
        for (const p of H.planets) { const up = [3, 6, 10, 11].includes(house); score += MALEFIC.has(p) ? (up ? 0.5 : -0.5) : 0.5; bits.push(V4 ? p + " sits here (see its card)." : c.ref === "lagna" ? p + " sits here: " + PIH[p][house - 1] + "." : p + " sits here."); }
        const k = kar[0]; score += 0.5 * c.strength[k].score;
        if (!(c.ref === "lagna" && input.lifeTones && input.lifeTones[String(house)])) bits.push(k + ", the natural significator, is " + sw(k) + ".");
        let tone = score >= 1.5 ? "good" : score <= -1 ? "care" : "mixed";
        const deep = c.ref === "lagna" && input.lifeTones ? input.lifeTones[String(house)] : null;   // the deep model's verdict wins
        if (deep) tone = deep.mode === "scored" ? deep.tone : "care";
        const l6 = c.houses[5].lord, extra = house === 7 ? { single: "As you are single, tradition reads this house and Venus for the kind of partner who suits you: someone marked by " + SUN_KEY[H.sign] + ".", committed: "As you are in a relationship, read this for how the bond settles. Patience and clear talk about the future help.", married: "As you are married, read this for harmony with your spouse, not for timing." }[prof.relation]
          : house === 10 ? { student: "As a student, your studies are read from the 5th house (see Children and learning). This house shows the career you are building toward.", business: "For a business owner, the 7th house (clients and partners) and the 11th (gains) matter as much as this one. Read all three together.", job: "For a job, the 6th house (daily work and colleagues) supports this one.", homemaker: "As a homemaker, read this house for your standing and your own plans beyond daily duties.", notworking: "While you look for work, this house shows the kind of role to aim for." }[prof.work]
          : house === 2 && prof.debt ? "You mentioned loans. Tradition reads debt from the 6th house, ruled here by " + l6 + ", which is " + sw(l6) + ". Practical rule: list every loan, pay the costliest first, and never borrow for a remedy."
          : house === 5 ? { yes: "As a parent, read this house for your children's matters and your bond with them.", planning: "As you are planning a child, tradition reads this house and Jupiter. For anything medical, your doctor's advice comes first.", no: "Without children in the picture, read this house for learning, creativity and giving advice." }[prof.kids] : null;
        if (extra) bits.push(extra);
        if (deep && deep.mode !== "scored") bits.push("Health is read for care only, never judged from the chart. See a doctor for anything medical.");
        else if (deep) bits.push("All factors together (" + deep.title.toLowerCase() + "): helped by " + deep.helps + "; watch " + deep.presses + ". How sure: " + deep.confidence + ".");
        else bits.push(tone === "good" ? "One of the stronger areas of your chart." : tone === "care" ? "Asks for patience and steady effort; rewards discipline." : "Balanced: good results with planning and effort.");
        // a tip that feeds the area's planet (e.g. "teach what you learn" for Jupiter) is dropped when that planet works
        // against this chart (Jupiter rules the 3rd and 6th for Libra lagna): more of it is not a remedy (owner, 18 Dec 2026)
        const against = K && K.strength && K.strength.planets[k] ? K.strength.planets[k].E < 0 : c.strength[k].score < 0;
        const tip2 = against && house === 5 ? tip.replace(/\s*Teach someone what you learn\./, "") : tip;
        return { label, tone, line: bits.join(" "), tip: "What helps: " + tip2, house };
      });
      if (prof.focus) items.sort((a, b) => (b.house === FOCUS_HOUSE[prof.focus]) - (a.house === FOCUS_HOUSE[prof.focus]));
      lifeItems = items;
      sec("life", "life", "Your life areas", "जीवन के क्षेत्र", "A", c.ref === "lagna" ? basisTxt : "Moon sign (birth place missing)", [{ t: "tones", items },
        c.ref === "moon" ? lock("place of birth", "the same reading from your lagna, which is the main classical view") : null,
        K ? { t: "cards", items: [
          { h: "Work direction (आजीविका)", tag: "", x: K.work.d9_shaky ? "The classical method for work direction uses the navamsa chart, which changes if your birth time is a few minutes off, so it is left out. Fields of study from your 4th and 5th lords: " + K.work.study + "." : "Classical method (Phaladeepika 5): your 10th lord's navamsa points to work in " + K.work.direction + " (through " + K.work.via + "). Separately, your 4th and 5th lords point to these fields of study: " + K.work.study + ". Use both as directions, not rules." },
          { h: "Children (5th house)", tag: "", x: "Your 5th house is " + K.children.fifth_sign + ", ruled by " + K.children.fifth_lord + ", which sits in your " + ord(K.children.lord_in) + " house. Jupiter, the significator of children, " + (K.children.jupiter === "weak" ? "needs conscious care in your chart" : "is " + K.children.jupiter) + "." + (K.children.putrakaraka ? " Jaimini's child indicator (putrakaraka) is " + K.children.putrakaraka + "." : "") + " " + K.children.care },
          { h: "Marriage and partnership (7th house)", tag: "", x: "Your 7th house is " + K.marriage.seventh_sign + ", ruled by " + K.marriage.seventh_lord + ". " + K.marriage.lord_text + " Venus, the significator of marriage, is " + K.marriage.venus.word + (K.marriage.jupiter ? "; Jupiter, the significator of the husband, is " + K.marriage.jupiter.word : "") + ". " + (K.marriage.planets_in_7th.length ? K.marriage.planets_in_7th.join(" and ") + (K.marriage.planets_in_7th.length > 1 ? " sit" : " sits") + " in the 7th. " : "") + (K.marriage.manglik ? K.marriage.manglik_note : "") }] } : null,
        { t: "note", kind: "info", x: "Life areas show what your birth chart promises over a lifetime. The year and month sections show timing, so an area can be supportive here and go-steady in a particular year. The wellbeing line is about routine only. It is not medical advice." }]);
    }
  }

  // ---------- 4. MAJOR PERIODS ----------
  let md = null, ad = null, ads = null;
  if (depth >= 3) { md = periodAt(c.dashas, now); if (md) { ads = subPeriods(md); ad = periodAt(ads, now); } }
  let sade = null, sadeNow = null, dhaiyaNow = null;
  if (moonS !== null) { sade = saturnWindows(moonS, c.birthMs, c.birthMs + 95 * YEAR_MS); sadeNow = sade.sade.find(x => now >= x.start && now <= x.end); dhaiyaNow = sade.dhaiya.find(x => now >= x.start && now <= x.end); }
  // whole-life dates for the report's Part 2 (calculations are shown from birth, as AstroSage does; the readings look forward)
  R.chart = c; R.nowMs = now; R.inp = inp;   // for the full reading (client.js fullReading)
  R.calcData = { sade: sade ? sade.sade.map(x => [fmtMonth(x.start) + " to " + fmtMonth(x.end), age(x.start) + " to " + age(x.end), x === sadeNow ? "now" : x.end < now ? "past" : ""]) : [],
    dashas: (c.dashas || []).filter(x => age(x.start) < 100).map(x => [x.lord, fmtMonth(Math.max(x.start, c.birthMs)), fmtMonth(x.end), age(Math.max(x.start, c.birthMs)) + " to " + age(x.end), now >= x.start && now < x.end ? "now" : x.end < now ? "past" : ""]) };
  const sadeLine = moonS === null ? null : sadeNow ? "You are in Sade Sati now (" + fmtMonth(sadeNow.start) + " to " + fmtMonth(sadeNow.end) + "). Tradition treats it as a time for discipline and steady work, not for fear." : dhaiyaNow ? "You are in a Saturn dhaiya now (" + fmtMonth(dhaiyaNow.start) + " to " + fmtMonth(dhaiyaNow.end) + "), a shorter two-and-a-half-year Saturn phase that asks for routine and patience." : "You are not in Sade Sati or dhaiya right now.";
  if (want("periods") && depth >= 2) {
    const nb = [];
    if (md) {
      let x = mdTxt(md.lord); RP.once(x);
      if (depth === 4 && !V4) { const ruled = c.houses.filter(h => h.lord === md.lord).map(h => h.n); x += " In your chart " + md.lord + " sits in the " + ord(P[md.lord].house) + " house" + (ruled.length ? " and rules the " + ruled.map(ord).join(" and ") + (ruled.length > 1 ? " houses" : " house") : "") + ", so this period switches on: " + [P[md.lord].house].concat(ruled).filter((v, i, a) => a.indexOf(v) === i).map(h => HOUSE_KEY[h - 1]).join("; ") + "."; }
      const life = l => { const hs = [P[l].house].concat(c.houses.filter(h => h.lord === l).map(h => h.n)); return P[l] && P[l].house ? "Day to day: " + periodLife(hs) + "." : ""; };   // daylife.js, BPHS house meanings
      if (V4) x += " (How " + md.lord + " sits in your chart is on its card in Who you are.)";
      else if (kStr(md.lord)) x += " " + md.lord + " is " + kStr(md.lord).word + " in your chart and " + kStr(md.lord).role + ".";
      else if (md.lord !== "Rahu" && md.lord !== "Ketu") x += " " + md.lord + " is " + sw(md.lord) + " in your chart.";
      if (depth === 4) x += " " + life(md.lord);
      nb.push({ t: "cards", items: [{ h: "You are in " + pn(md.lord) + " mahadasha, " + fmtMonth(md.start) + " to " + fmtMonth(md.end), x },
        ad ? { h: "Sub-period now: " + md.lord + " – " + ad.lord + ", until " + fmtDate(ad.end), x: "The sub-period adds the flavour of " + ad.lord + ": " + PL_KEY[ad.lord] + "." + (depth === 4 ? " " + life(ad.lord) : "") } : null].filter(Boolean) });
      if (V4 && ad) { const pd = periodAt(subPeriods(ad), now); if (pd) nb.push({ t: "p", x: "Shortest period now (pratyantar): " + md.lord + " – " + ad.lord + " – " + pd.lord + ", until " + fmtDate(pd.end) + ". It colours these weeks with " + PL_KEY[pd.lord] + "." }); }
      const nxt = c.dashas[c.dashas.indexOf(md) + 1]; if (nxt && !V4) nb.push({ t: "p", x: "Next mahadasha: " + pn(nxt.lord) + " from " + fmtMonth(nxt.start) + ". " + mdTxt(nxt.lord) });
    } else if (depth === 2) nb.push(lock("time of birth", "the period of life you are in now and your full dasha timeline"));
    if (sadeLine) nb.push({ t: "p", x: sadeLine });
    if (K && md && K.dasha_gists.lord === md.lord && K.dasha_gists.items.length) nb.push({ t: "p", x: (K.dasha_gists.positive ? "What classical texts say this period favours" : "Classical watch-points for this period") + " (Phaladeepika 20, as lord of your " + K.dasha_gists.items.map(x => ord(x.house)).join(" and ") + " house): " + K.dasha_gists.items.map(x => x.gist).join("; ") + "." + (K.dasha_gists.positive ? "" : " These are tendencies to handle with patience, not events that must happen.") });
    if (K && K.yogini) nb.push({ t: "p", x: "A second dasha system, **Yogini dasha**, runs " + K.yogini.lord + "'s period (named " + K.yogini.yogini + ") until " + fmtDate(Date.parse(K.yogini.end)) + ". " + (md && K.yogini.lord === md.lord ? "Both systems point to " + md.lord + ", so its themes are louder now." : "So " + K.yogini.lord + "'s themes (" + PL_KEY[K.yogini.lord] + ") run alongside " + (md ? md.lord + "'s" : "the main period") + " now.") });
    sec("nowperiod", "periods", "The period you are in", "वर्तमान दशा", "A", basisTxt, nb);
    if (depth >= 3) {
      const tl = c.dashas.filter(x => x.end > (inp.past ? c.birthMs : now) && age(x.start) < 100).map(x => ({ lord: x.lord, start: Math.max(x.start, c.birthMs), end: x.end, now: md === x, label: fmtMonth(Math.max(x.start, c.birthMs)) + " to " + fmtMonth(x.end), age: age(Math.max(x.start, c.birthMs)) + " to " + age(x.end) }));
      const bl = [{ t: "dasha", items: tl }];
      if (md) bl.push({ t: "table", head: ["Sub-periods of " + md.lord, "From", "To"], rows: ads.filter(a => inp.past || a.end > now).map(a => [(a === ad ? "Now: " : "") + md.lord + " – " + a.lord, fmtDate(a.start), fmtDate(a.end)]) });
      if (!inp.past) bl.push({ t: "p", x: "Periods that are already over are left out. Ask for the past if you want them." });
      bl.push({ t: "note", kind: "info", x: "Dasha is counted from the Moon's exact position at birth. A birth time that is 4 minutes off moves these dates by about two to three weeks." });
      sec("dasha", "periods", "Mahadasha timeline", "महादशा", "A", basisTxt, bl);
    }
    if (sade) sec("sadesati", "periods", "Sade Sati windows", "साढ़े साती", "B", "Moon sign", [
      { t: "table", head: ["Sade Sati", "Your age"], rows: sade.sade.filter(x => inp.past || x.end > now).map(x => [(x === sadeNow ? "Now: " : "") + fmtMonth(x.start) + " to " + fmtMonth(x.end), age(x.start) + " to " + age(x.end)]) },
      { t: "p", x: "Sade Sati is Saturn's seven-and-a-half-year walk over the signs around your Moon. Tradition treats it as a time of responsibility, slower pace and maturity. Many people build their careers in it." }]);
  }

  // ---------- transit helpers ----------
  const refs = moonS !== null, tsCache = {};
  const midTs = (Y, M) => tsCache[Y + "-" + M] || (tsCache[Y + "-" + M] = transitSigns(localToUTC(Y, M, 15, 12, 0, 5.5)));
  const AREAS = AREA_DEF.map(a => { const v = a.key ? prof[a.key] : null, lines = (a.lines[v] || a.lines._).slice();
    if (a.debt && prof.debt) for (let i = 0; i < 3; i++) lines[i] += a.debt[i];
    if (a.kids && prof.kids === "yes") for (let i = 0; i < 3; i++) lines[i] += a.kids[i];
    return { id: a.id, short: (a.shortBy && a.shortBy[v]) || a.short, label: a.label[v] || a.label._, planets: a.planets[v] || a.planets._, lines }; });
  if (prof.focus) AREAS.sort((a, b) => (b.id === prof.focus) - (a.id === prof.focus));
  const areaScore = (ts, a) => gochar(ts, moonS, a.planets).score, lineOf = (a, t) => a.lines[t === "good" ? 0 : t === "mixed" ? 1 : 2];
  const place = sign => { const h = depth === 4 ? houseFrom(sign, c.asc.sign) : houseFrom(sign, moonS); return { h, key: HOUSE_KEY[h - 1], txt: "your " + ord(h) + " house" + (depth === 4 ? "" : " from the Moon") + " (" + HOUSE_KEY[h - 1] + ")" }; };
  const slowRows = (startMs, endMs) => {
    const ev = skyEvents(startMs, endMs, ["Jupiter", "Saturn", "Rahu"], []), rows = [];
    for (const p of ["Jupiter", "Saturn", "Rahu", "Ketu"]) {
      let t = startMs; const cuts = ev.map(e => e.ms).filter((m, i, a) => a.indexOf(m) === i).sort((a, b) => a - b).concat([endMs]);   // any slow ingress can start or end a vedha
      for (const cut of cuts) { const sg_ = transitSigns((t + cut) / 2), s = sg_[p], g = gocharOne(p, sg_, moonS), h = g.h, good = g.good;
        rows.push({ p, sign: s, from: t, to: cut, h, good, vedha: g.vedha, relieved: g.relieved, bindus: g.bindus, hl: depth === 4 ? houseFrom(s, c.asc.sign) : null }); t = cut; }
    }
    return rows;
  };
  const yearSpan = Y => [localToUTC(Y, 1, 1, 0, 0, 5.5), localToUTC(Y + 1, 1, 1, 0, 0, 5.5)];
  const longest = (rows, p) => rows.filter(r => r.p === p).sort((a, b) => (b.to - b.from) - (a.to - a.from))[0];
  const baseTone = (Y, m0 = 1) => { let s = 0; for (let m = m0; m <= 12; m++) s += gochar(midTs(Y, m), moonS, SLOW).score; return toneOf(s / (13 - m0)); };
  // reports look forward: the current year starts from this month unless the past was asked for (owner, Dec 2026)
  const fromMonth = Y => (Y === inp.nowY && !inp.past ? inp.nowM : 1);

  // ---------- 5. YEAR ----------
  const yearStrained = {};
  function buildYear(Y, id) {
    const m0 = fromMonth(Y), [yA, y1] = yearSpan(Y), y0 = m0 > 1 ? localToUTC(Y, m0, 1, 0, 0, 5.5) : yA, bl = [];
    const title = m0 > 1 ? "The rest of " + Y + " (" + MONTHS[m0 - 1] + " to Dec)" : (Y === inp.nowY ? "This year: " : Y === inp.nowY + 1 ? "Next year: " : "Year ") + Y;
    const py = reduce9(String(inp.date[2]) + inp.date[1] + Y); let strainedP = null;
    if (refs) {
      const rows = slowRows(y0, y1), yt = baseTone(Y, m0), jr = longest(rows, "Jupiter"), sr = longest(rows, "Saturn"), rr = longest(rows, "Rahu"), kr = longest(rows, "Ketu");
      bl.push({ t: "cards", items: [
        { h: "Overall energy of " + Y + ": " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt], tone: yt, x: "The slow planets (Jupiter, Saturn, Rahu, Ketu) set the background of a year. By the classical transit rules from your Moon sign, " + rows.filter(r => r.good).map(r => r.p).filter((v, i, a) => a.indexOf(v) === i).length + " of the four are in a helpful position for at least part of " + Y + ". " + { good: "It is a year to expand and say yes.", mixed: "It is a year of steady progress with a few slow stretches.", care: "It is a year to build patiently, protect what you have and avoid shortcuts." }[yt] },
        V4 ? null : { h: "Jupiter: where growth comes from", tone: jr.good ? "good" : "mixed", x: "Jupiter spends most of the year in " + SIGNS[jr.sign] + ", in " + place(jr.sign).txt + "." + (jr.good ? " Tradition counts this as a helpful Jupiter position. Growth comes easily here." : " Tradition counts this as a quieter Jupiter position, so growth here needs your own push.") },
        V4 ? null : { h: "Saturn: where discipline is asked", tone: sr.good ? "good" : "care", x: "Saturn spends most of the year in " + SIGNS[sr.sign] + ", in " + place(sr.sign).txt + "." + (sr.good ? " Tradition counts this as a rewarding Saturn position. Effort pays." : " Tradition asks for patience, routine and no shortcuts here.") },
        V4 ? null : { h: "Rahu and Ketu: what pulls and what to release", tone: "mixed", x: "Rahu is in " + place(rr.sign).txt + " for most of the year, so ambition and restlessness gather there. Ketu is in " + place(kr.sign).txt + ", where tradition asks you to simplify and hold things lightly." }].filter(Boolean) });
      if (K) {
        const yrs = K.years.filter(v => +v.from.slice(0, 4) === Y || (+v.from.slice(0, 4) === Y - 1));
        for (const v of yrs) bl.push({ t: "cards", items: [{ h: "Your year chart (Tajika varshaphal) from " + fmtDate(Date.parse(v.from + ":00+05:30")), tone: /caution|effort/.test(v.muntha_reading) ? "care" : /growth/.test(v.muntha_reading) ? "good" : "mixed",
          x: "Each birthday starts a new year chart. This one rises in " + v.varsha_lagna + ". The year lord is **" + v.year_lord + "**, so " + PL_KEY[v.year_lord] + " lead the year. The muntha (the year's focus point, which moves one sign a year from your lagna; Tajika Neelakanthi) falls in the " + ord(v.muntha_house) + " house of this year chart (" + v.muntha_area + "). Tradition reads it as " + ({ "effort/caution year": "a year that asks effort and care", "growth year": "a year of growth", "mixed year": "a mixed year" }[v.muntha_reading] || v.muntha_reading) + " in that area." +
          (v.sahams_supported && v.sahams_supported.length ? " Year points (sahams: sensitive points worked out from the year chart, Tajika Neelakanthi) that look supported: " + v.sahams_supported.join(", ") + "." : "") + (v.tajika.length ? " Tajika yogas (links between planets in the year chart, Tajika Neelakanthi): " + v.tajika.map(t => t.yoga + (TAJ_DEF[t.yoga] ? " (" + TAJ_DEF[t.yoga] + ")" : "") + " between " + t.between.join(" and ") + ", for " + t.houses.map(h => HOUSE_KEY[h - 1].split(",")[0]).join(" and ") + ": " + t.meaning).join("; ") + "." : "") }] });
        const T = K.transits, dts = T.double_transit.map(d => ord(d.house) + " house (" + d.area + ")");
        if (dts.length && Y === inp.nowY + (inp.nowM >= 10 ? 1 : 0)) bl.push({ t: "p", x: "**Jupiter and Saturn together** touch your " + dts.join(" and ") + " now. A modern rule (double transit) reads this as bringing that area forward, if the birth chart promises it." + (T.double_transit.some(d => [6, 8, 12].includes(d.house)) ? " For a house of work, change or expenses this simply means giving it attention: routine, paperwork, check-ups and planning." : "") });
        if (T.over_natal.length && Y === inp.nowY + (inp.nowM >= 10 ? 1 : 0)) bl.push({ t: "p", x: "Slow planets passing over your birth planets now: " + T.over_natal.map(x => x.transit + " over your " + x.over).join(", ") + ". Tradition reads this as that birth planet's themes being stirred." });
        bl.push({ t: "note", kind: "info", x: "Transits are read from your Moon sign (Phaladeepika 26), with vedha (obstruction and relief) and your Ashtakavarga points (BPHS 66: from eight reference points each sign gets 0 to 8 points for each planet; 4 or more means the planet passes there with support, 3 or fewer with thin support). By our convention a slow planet is obstructed only by another slow planet, since a fast planet passes in days. " + DAYLIFE_SRC });
        if (T.eclipses.length) bl.push({ t: "p", x: "Eclipses that touch your birth planets: " + T.eclipses.map(e => e.date + " (" + e.kind + ", on " + e.touches_natal.join(", ") + ")").join("; ") + ". If you like, pick a quieter day near these dates for big decisions; this is optional." });
      }
      // area by area, month by month
      const grid = [], sums = AREAS.map(() => 0), tones = AREAS.map(() => []);
      const MS = MONTHS.slice(m0 - 1);
      for (let m = m0; m <= 12; m++) { const ts = midTs(Y, m), cells = [toneOf(gochar(ts, moonS, FAST).score)];
        AREAS.forEach((a, i) => { const sc = areaScore(ts, a); sums[i] += sc; const t = toneOf(sc); tones[i].push(t); cells.push(t); }); grid.push({ label: MONTHS[m - 1], cells }); }
      if (V4) { bl.push({ t: "p", x: "Month by month in " + Y + " (the faster planets set the pace of each month):" }); bl.push({ t: "months", items: grid.map(g => ({ label: g.label, tone: g.cells[0] })) }); }
      if (!V4) bl.push({ t: "p", x: "Area by area in " + (m0 > 1 ? "the rest of " : "") + Y + ":" });
      if (!V4) bl.push({ t: "tones", items: AREAS.map((a, i) => { const t = toneOf(sums[i] / MS.length), gm = MS.filter((_, k) => tones[i][k] === "good"), cm = MS.filter((_, k) => tones[i][k] === "care");
        return { label: a.label, tone: t, line: lineOf(a, t), tip: (gm.length ? "Lighter months: " + gm.join(", ") + ". " : "") + (cm.length ? "Go-steady months: " + cm.join(", ") + "." : gm.length ? "" : "No month stands out. Keep a steady pace all year.") }; }) });
      if (!V4) bl.push({ t: "grid", title: "Month by month, area by area", cols: ["All"].concat(AREAS.map(a => a.short)), rows: grid });
      // transits and what they touch
      const segs0 = rows.slice().sort((a, b) => a.from - b.from || GW[b.p] - GW[a.p]), segs = [];
      for (const r of segs0) { const g = segs.find(x => x.p === r.p && x.sign === r.sign && x.good === r.good); if (g) { const last = g.spans[g.spans.length - 1]; if (last[1] === r.from) last[1] = r.to; else g.spans.push([r.from, r.to]); } else segs.push(Object.assign({}, r, { spans: [[r.from, r.to]] })); }
      bl.push({ t: "p", x: "Transits of " + Y + " and what they touch in your life:" });
      bl.push({ t: "cards", items: segs.map(r => ({ h: r.p + " in " + SIGNS[r.sign] + " · " + r.spans.map(sp => fmtDate(sp[0], 1) + " to " + fmtDate(sp[1] - DAY, 1)).join(", "), tone: r.good ? "good" : "care",
        x: "Touches " + place(r.sign).txt + ".\n" + (dayLife(r.p, r.h) ? "Day to day (counted from your Moon sign, its " + ord(r.h) + " house): " + dayLifeG(r.p, r.h, r.vedha, r.relieved) + "\n" : "") + (r.bindus !== null && r.bindus !== undefined ? "Ashtakavarga gives it " + r.bindus + " of 8 points here" + (r.bindus >= 5 ? " (well supported).\n" : r.bindus <= 3 ? " (thin support).\n" : ".\n") : "") + (r.vedha ? "Normally helpful, but " + r.vedha + " blocks it (vedha).\n" : "") + (r.relieved ? "Normally a hard position, but " + r.relieved + " relieves it (vipareeta vedha).\n" : "") +
          (!r.good && r.bindus >= 5 ? "Mixed: a hard position, softened by strong support. Watch gently for: " + T_CARE[r.p].toLowerCase() + " this area." : r.good && r.bindus !== null && r.bindus !== undefined && r.bindus <= 2 ? "Mixed: a good position with thin support. " + T_USE[r.p] + " this area, step by step." : r.good ? "Supportive. " + T_USE[r.p] + " this area." :
          "Go steady. " + (seenCare.has(r.p) ? "Same watch-points as " + r.p + "'s earlier stretch." : (seenCare.add(r.p), "Watch for: " + T_CARE[r.p].toLowerCase() + " this area.")) +
          (V4 ? "" : (() => { const t = RP.text(r.p); if (t) return " For these months: " + t; const fc = Qf.find(f => f.planet === r.p); return fc ? " For these months: keep the steps on the " + r.p + " card (" + fc.id + ")." : ""; })())) })) });

      const bad = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from)), good = rows.filter(r => r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from));
      const uniq = arr => arr.filter((r, i, a) => a.findIndex(x => x.p === r.p) === i).slice(0, 3);
      // (the transit cards above already carry each watch-point and use; no second list)
      strainedP = bad.length ? bad[0].p : null; if (V4) yearStrained[Y] = strainedP;
    } else bl.push(lock("time of birth", "the year's reading from your Moon sign, area by area and month by month"));
    if (depth >= 3) {
      const segs = []; for (const M of c.dashas) for (const a of subPeriods(M)) if (a.end > Math.max(y0, inp.past ? 0 : now) && a.start < y1) segs.push([M.lord + " – " + a.lord, fmtDate(Math.max(a.start, y0)), fmtDate(Math.min(a.end, y1) - 1)]);
      bl.push({ t: "table", head: ["Dasha running in " + Y, "From", "To"], rows: segs });
      const m0 = periodAt(c.dashas, (y0 + y1) / 2); if (m0 && !V4) bl.push({ t: "p", x: "Main period of the year: **" + pn(m0.lord) + "**. " + (RP.once(mdTxt(m0.lord)) || "") });
    }
    const ev = skyEvents(y0, y1, ["Jupiter", "Saturn", "Rahu"], ["Mercury", "Jupiter", "Saturn"]).concat(eclipses(y0, y1)).sort((a, b) => a.ms - b.ms);
    const evY = ev.filter(e => inp.past || e.ms >= now - DAY);
    if (evY.length) bl.push({ t: "table", head: ["Sky events in " + Y, "Exact moment, date (IST)"], rows: evY.map(e => [e.text, fmtDate(e.ms, 1)]) });
    bl.push({ t: "cards", items: [{ h: "Personal year number " + py, x: "By numerology, " + Y + " is a year of " + PYEAR_TXT[py] + " for you." },
      strainedP && !V4 ? { h: "Main practice for " + Y + ": " + pn(strainedP), x: (RP.text(strainedP) || "") + " " + (RP.once(PERSONA[strainedP].worship) ? PERSONA[strainedP].worship + "." : "Best day: " + PL_DAY[strainedP] + ".") } : null].filter(Boolean) });
    bl.push({ t: "note", kind: "info", x: "Tones come from the classical transit rules counted from your Moon sign, so people with your Moon sign share them. " + (depth === 4 ? "The life area each transit touches is counted from your lagna, which is personal to you. " : "") + "Your dasha is the personal layer. Read them together." });
    sec(id, "year", title, "वार्षिक फल", "A", basisTxt, bl);
  }

  // ---------- 6. MONTH ----------
  function buildMonth(Y, M) {
    const m0 = localToUTC(Y, M, 1, 0, 0, 5.5), m1 = localToUTC(M === 12 ? Y + 1 : Y, M === 12 ? 1 : M + 1, 1, 0, 0, 5.5), mid = localToUTC(Y, M, 15, 12, 0, 5.5), bl = [];
    const ph = moonPhases(m0, m1), ev = skyEvents(m0, m1, ["Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"], ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]).concat(ph, eclipses(m0, m1)).sort((a, b) => a.ms - b.ms);
    const title = (Y === inp.nowY && M === inp.nowM ? "This month: " : "") + MONTHS_FULL[M - 1] + " " + Y; let practice = null;
    if (refs) {
      const ts = midTs(Y, M), all = gochar(ts, moonS, PL.filter(p => p !== "Moon")), base = baseTone(Y), fg = gochar(ts, moonS, FAST), tone = toneOf(fg.score), helping = all.rows.filter(r => r.good).map(r => r.p);
      bl.push({ t: "cards", items: [{ h: MONTHS_FULL[M - 1] + " " + Y + ": a " + { good: "lighter", mixed: "mixed", care: "heavier" }[tone] + " month", tone, x: "The month's movement comes from the faster planets. " + (helping.length ? "In supportive houses from your Moon sign now: " + joinAnd(helping) + "." : "None of the eight planets is in a supportive house right now, so keep the month simple.") + " The year's base tone from the slow planets is " + TONE_WORD[base].toLowerCase() + "." }] });
      bl.push({ t: "tones", items: AREAS.map(a => { const t = toneOf(areaScore(ts, a)); return { label: a.label, tone: t, line: lineOf(a, t) }; }) });
      bl.push({ t: "table", head: ["Planet", "Sign now", "Touches", "Tradition says", "Day to day (from your Moon sign)"], rows: all.rows.filter(r => !V4 || !SLOW.includes(r.p)).map(r => [r.p, SIGNS[ts[r.p]], ord(place(ts[r.p]).h) + ": " + place(ts[r.p]).key, r.good ? "supportive" : "go steady", dayLifeG(r.p, houseFrom(ts[r.p], moonS), r.vedha, r.relieved)]) });
      bl.push({ t: "note", kind: "info", x: V4 ? "Jupiter, Saturn, Rahu and Ketu stay in their signs into " + (Y + 1) + ", so they are read once, in the " + (Y + 1) + " chapter, with the source of the day-to-day lines." : DAYLIFE_SRC });
      const days = [], nd = Math.round((m1 - m0) / DAY);
      for (let d = 1; d <= nd; d++) { const t = m0 + (d - 1) * DAY + 12 * 3600000, h = houseFrom(signOf(sidLon("Moon", t)), moonS); const p = ph.find(x => new Date(x.ms + IST).getUTCDate() === d);
        days.push({ d, kind: h === 8 ? "rest" : GOOD.Moon.includes(h) ? "good" : "", mark: p ? (p.text[0] === "P" ? "P" : "A") : "" }); }
      bl.push({ t: "cal", title: "Your Moon days in " + MONTHS_FULL[M - 1], startDow: new Date(m0 + IST).getUTCDay(), days });
      bl.push({ t: "note", kind: "info", x: "Green days: the Moon is in a supportive house from your Moon sign (chandra bala), good for starts and meetings. Dotted days: the Moon is in your 8th house (chandrashtama), better for routine work. P is Purnima and A is Amavasya." });
      const st = all.rows.filter(r => !r.good).sort((a, b) => GW[b.p] - GW[a.p])[0]; practice = st ? st.p : null;
    } else bl.push(lock("time of birth", "this month's themes and your personal Moon-day calendar"));
    if (depth >= 3 && !V4) { const Md = periodAt(c.dashas, mid); if (Md) { const Ad = periodAt(subPeriods(Md), mid), Pd = Ad ? periodAt(subPeriods(Ad), mid) : null;
      bl.push({ t: "kv", rows: [["Mahadasha", pn(Md.lord)], ["Antardasha", Ad ? pn(Ad.lord) + ", until " + fmtDate(Ad.end) : ""], ["Pratyantar", Pd ? pn(Pd.lord) + ", until " + fmtDate(Pd.end) : ""]] });
      if (Pd) bl.push({ t: "p", x: "This month runs under " + Md.lord + " – " + Ad.lord + " – " + Pd.lord + ". The shortest period, " + Pd.lord + ", colours the weeks with " + PL_KEY[Pd.lord] + "." }); } }
    const evF = ev.filter(e => inp.past || e.ms >= now - DAY);       // from today on
    if (evF.length) bl.push({ t: "table", head: ["Sky events " + (evF.length < ev.length ? "from today" : "this month"), "Exact moment, date (IST)"], rows: evF.map(e => [e.text, fmtDate(e.ms, 1)]) });
    if (practice && !V4) { const XBm = (input.problems && input.problems.balance) || {}, t = RP.text(practice), v = XBm[practice] && XBm[practice].action !== "strengthen" ? "" : RP.once(VASTU_TIP[practice]);   // Batch F
      if (t || v) bl.push({ t: "cards", items: [{ h: "Practice for the month: " + pn(practice), x: (t || "") + (v ? " Home tip: " + v : "") }] }); }
    if (Y === inp.nowY && M === 12 && inp.scope === "complete" && !inp.past) bl.unshift({ t: "callout", x: "December is the last month of " + Y + ", so this month's reading covers the rest of the year. The full reading for " + (Y + 1) + " follows." });
    if (K && K.festivals && K.festivals.length) {
      const pre = Y + "-" + String(M).padStart(2, "0"), fs = K.festivals.filter(f => f.date.startsWith(pre));
      if (fs.length) bl.push({ t: "p", x: "**Festivals and vrat days** (for " + (inp.place && inp.place.name ? inp.place.name.split(",")[0] : "your place") + "): " + fs.map(f => +f.date.slice(8) + " " + MONTHS[M - 1] + " " + (f.festival || f.vrat)).join("; ") + ". These follow the tithi at sunrise (or at the festival's own time of day), so they can differ by a day from the exact new or full moon in the sky table, and from your temple calendar." });
    }
    sec("month", "month", title, "मासिक फल", "A", basisTxt, bl);
  }

  // ---------- 6b. YEAR CHANGE: closing one year, entering the next ----------
  function buildClosing(Y) {
    const bl = [];
    if (!refs) { sec("closing", "transition", "Closing " + Y, "साल की विदाई", "A", basisTxt, [lock("time of birth", "what " + Y + " was about for you and what to leave behind")]); return; }
    const [y0, y1] = yearSpan(Y), rows = slowRows(y0, y1), yt = baseTone(Y), nt = baseTone(Y + 1), jr = longest(rows, "Jupiter"), sr = longest(rows, "Saturn");
    bl.push({ t: "cards", items: [
      { h: "What " + Y + " was about: a " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt] + " year", tone: yt, x: "Jupiter worked on " + place(jr.sign).txt + ". Saturn asked for discipline in " + place(sr.sign).txt + ". If these areas took most of your energy in " + Y + ", that matches the tradition." },
      { h: "How " + (Y + 1) + " compares: " + (nt === yt ? "a similar base tone" : ({ good: 2, mixed: 1, care: 0 }[nt] > { good: 2, mixed: 1, care: 0 }[yt] ? "lighter than " + Y : "asks for more care than " + Y)), tone: nt, x: "The base tone of " + (Y + 1) + " is " + { good: "supportive", mixed: "mixed", care: "demanding" }[nt] + " by the same rules. The full reading for " + (Y + 1) + " follows below." }] });
    const bad = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from)).filter((r, i, a) => a.findIndex(x => x.p === r.p) === i);
    bl.push({ t: "p", x: "Leave behind before you enter " + (Y + 1) + ":" });
    bl.push({ t: "list", items: bad.length ? bad.map(r => T_LEAVE[r.p] + " " + place(r.sign).key + ".") : ["Nothing heavy. " + Y + " was supportive, so carry its good habits forward."] });
    const [n0, n1] = yearSpan(Y + 1), ch = skyEvents(n0, n1, ["Jupiter", "Saturn", "Rahu"], []), endS = transitSigns(y1 - DAY);
    const seen = { Jupiter: endS.Jupiter, Saturn: endS.Saturn, Rahu: endS.Rahu }, items = [];
    for (const e of ch) { const was = place(seen[e.p]), now2 = place(e.sign); items.push(fmtDate(e.ms) + ": " + e.p + " moves from " + SIGNS[seen[e.p]] + " to " + SIGNS[e.sign] + ". Its focus shifts from " + was.key + " to " + now2.key + "." + (e.p === "Rahu" ? " Ketu moves to the opposite sign at the same time." : "")); seen[e.p] = e.sign; }
    bl.push({ t: "p", x: "What changes in " + (Y + 1) + ":" });
    bl.push({ t: "list", items: items.length ? items : ["No slow planet changes sign in " + (Y + 1) + ". The themes of " + Y + " continue."] });
    const care = bad.length ? bad[0].p : c.care;
    bl.push({ t: "cards", items: [{ h: "A closing practice for the last weeks of " + Y, x: "Finish or drop one pending thing. Thank one person who helped you this year. " + RP.text(care) }] });
    sec("closing", "transition", "Closing " + Y, "साल की विदाई", "A", basisTxt, bl);
  }
  if (depth >= 2) {
    if (inp.scope === "transition") { buildClosing(inp.year); buildMonth(inp.year, 12); buildYear(inp.year + 1, "year2"); }
    else {
      if (want("month")) buildMonth(inp.year, inp.month);
      // forward-looking: in December the month section is the rest of the year, so no separate year part
      const restOnlyThisMonth = inp.scope === "complete" && !inp.past && inp.year === inp.nowY && inp.nowM === 12;
      if (want("year") && !restOnlyThisMonth) buildYear(inp.year, "year");
      if (inp.scope === "complete" && inp.year === inp.nowY && inp.nowM >= 10) buildYear(inp.year + 1, "year2");
    }
  }

  // ---------- 7. REMEDIES ----------
  if (depth >= 2) {
    const items = [], seen = new Set();
    const home = [];
    const XB = (input.problems && input.problems.balance) || {};   // Batch B1: no home tip that adds more of a planet in excess
    // Batch F: a home tip adds to a planet, so it is given only to a planet being built up; any other planet's corner is kept clean
    const VT = p => XB[p] && ((XB[p].excess && XB[p].excess.length) || XB[p].action !== "strengthen") ? "Keep this corner clean and uncluttered; add nothing new to it for now." : VASTU_TIP[p];
    [...carded].forEach(p => { if (VASTU_TIP[p]) home.push("**" + pn(p) + "** · home (Vastu, " + DIRECTION[p] + "): " + VT(p) + " Lal Kitab ties " + p + " to " + LK_REL[p] + ", so keep those bonds warm. Day: " + PL_DAY[p] + "."); });
    // the client's choices from the arbiter apply here too: a secular plan gets no worship line
    const pu = input.problems && input.problems.start_with && input.problems.start_with.profile || {};
    const secularPlan = pu.preference === "secular" || inp.profile.preference === "secular";
    const add = (p, why) => { if (seen.has(p) || carded.has(p)) return; seen.add(p);
      const per = PERSONA[p] || {}, fl = chartFaults(c, p, given), steps = RP.text(p, 2), w = XB[p] && !XB[p].prayer_ok ? "" : RP.once(per.worship || ""), v = RP.once(VT(p));
      const fx = fl.length ? "In your chart: " + fl.map(x => x[1]).join("; ") + ". " + per.faults[fl[0][0]].means.charAt(0).toUpperCase() + per.faults[fl[0][0]].means.slice(1) + "; your part: " + per.faults[fl[0][0]].your_part + ". " : "";
      items.push({ h: pn(p) + " · " + why, tag: "B", x: (per.metaphor ? "Think of " + p + " as " + per.metaphor + ". " : "") + fx + (steps ? "Steps: " + steps + " " : "") +
        (w && !secularPlan ? "Worship (optional): " + w + ". " : "") + (v ? "Home (Vastu, " + DIRECTION[p] + "): " + v + " " : "") + "Lal Kitab ties " + p + " to " + LK_REL[p] + ", so keep those bonds warm." }); };
    add(c.care, "needs care in your chart");
    if (md) add(md.lord, "your current mahadasha lord");
    add(MULANK_PLANET[mul], "your mulank planet");
    const bl = [];
    if (carded.size) bl.push({ t: "p", x: "The planets behind your questions (" + [...carded].join(", ") + ") have their daily steps, daan and worship on their cards in Your questions. Here are their home and family remedies:" });
    if (home.length) bl.push({ t: "list", items: home });
    if (items.length) { if (carded.size) bl.push({ t: "p", x: "Other planets that matter now:" }); bl.push({ t: "cards", items }); }
    if (K && K.lal_kitab_rin && K.lal_kitab_rin.length && !secularPlan) bl.push({ t: "p", x: "Lal Kitab family debt (rin): " + K.lal_kitab_rin.map(r => r.rin + ", shown by " + r.planets.join(" and ") + ". Optional folk remedy: " + r.remedy.replace(/^family remedy: /, "").replace(/equal small contribution/, "a small, voluntary, equal contribution")).join(" ") + " Nobody should be pressed to give." });
    if (K && K.trees && !secularPlan) bl.push({ t: "p", x: "**Tree remedy (folk tradition):** your birth-star tree is " + K.trees.birth_star_tree + "." + (carded.size ? " Planet trees for the planets behind your questions: " + [...carded].map(p => p + ": " + K.trees.planet_trees[p]).join("; ") + "." : "") + " Plant or adopt one and water it regularly. " + cap1(K.trees.safety) + "." });
    if (K && K.lal_kitab) { const lk = K.lal_kitab, bits = [];
      if (lk.sleeping_houses.length) bits.push("sleeping houses " + lk.sleeping_houses.map(x => x.house + " (woken by " + x.awaken_with + ")").join(", "));
      if (lk.dasha_now) bits.push("the Lal Kitab cycle is in " + lk.dasha_now.lord + "'s years until " + fmtDate(Date.parse(lk.dasha_now.end)));
      if (lk.effects && carded.size) bits.push("for the planets behind your questions, Lal Kitab reads: " + [...carded].map(p => p + " in your " + ord(P[p].house) + ", " + lk.effects[p]).join("; "));
      if (lk.dharmi) bits.push("a dharmi (religious) teva: Jupiter and Saturn together");
      if (lk.nabalig) bits.push("a nabalig teva: the first 12 years were read year by year");
      if (bits.length) { bl.push({ t: "p", x: "**Lal Kitab notes** (folk tradition):" }); bl.push({ t: "list", items: bits.map(b => cap1(b) + ".").concat(["A sleeping house is woken with its waking planet's simple steps."]) }); } }
    if (depth === 4) { const pk = PL.filter(p => LK_PAKKA[p].includes(P[p].house)); bl.push({ t: "p", x: pk.length ? "Lal Kitab note: " + pk.join(", ") + (pk.length > 1 ? " sit" : " sits") + " in a pakka ghar (a house that belongs to it in Lal Kitab), which Lal Kitab reads as a settled, dependable planet." : "Lal Kitab note: no planet sits in its pakka ghar (permanent house) in your chart. Lal Kitab then relies more on keeping the related family bonds good." }); }
    bl.push({ t: "list", items: ["Every remedy here is free or costs very little. Never borrow money for a remedy.", "No gemstone, costly puja or yantra is suggested from a report. Those need a personal reading, and are never compulsory.", "A remedy is a support for faith and habit. For health, legal or money problems, also see a doctor, lawyer or CA."] });
    sec("remedies", "all", carded.size ? "Home and family remedies" : "Simple remedies", "सरल उपाय", "B", basisTxt, bl);
  }

  // ---------- 7b. your questions: per-problem readings from the Python life-area model ----------
  // The skill CLI computes these (astro-engine/engine/problem_reading.py) and passes them in as input.problems.
  // The web page has no Python, so it shows this part only when the readings are supplied.
  if (input.problems && input.problems.mode === "stop") {
    // safety gate: crisis or danger in the client's words -> only safety steps, no chart reading, no remedies
    const bl = input.problems.must.map(m => ({ t: "note", kind: "safety", x: m }));
    bl.push({ t: "p", x: input.problems.note });
    sec("questions", "life", "Your safety first", "पहले आपकी सुरक्षा", "B", basisTxt, bl);
  } else if (input.problems && input.problems.areas && input.problems.areas.length && (inp.scope === "complete" || inp.scope === "life")) {
    const Q = input.problems, bl = [];
    if (depth < 4) bl.push(lock("time and place of birth", "readings for the questions you asked"));
    else {
      const mustBox = Q.must && Q.must.length ? { t: "note", kind: "safety", x: Q.must.join(" ") } : null;
      // professional structure (NN/g long-form guidance): summary first, numbered sub-sections, callouts, cards
      const scoredT = a => ["good", "mixed", "care"].includes(a.tone);
      const toneOf = a => scoredT(a) ? a.tone : "care";
      const words = { good: "supportive", mixed: "mixed", care: "asks for care" };
      const sc = Q.areas.filter(scoredT), byTone = t => sc.filter(a => a.tone === t).map(a => a.title.toLowerCase());
      const parts = ["good", "mixed", "care"].filter(t => byTone(t).length).map(t => "**" + joinAnd(byTone(t)) + "** " + (byTone(t).length > 1 ? "are " : "is ") + words[t]);
      const f0 = Q.faults && Q.faults[0];
      bl.push({ t: "callout", x: "**In short:** " + (parts.length ? parts.join("; ") + "." : "Your questions are read for care, not judged from the chart.") +
        (f0 ? " Your questions touch **" + f0.planet + "** (" + f0.id + ")" + (Q.faults[1] ? " and **" + Q.faults[1].planet + "** (" + Q.faults[1].id + ")" : "") + " most. " : " ") +
        (Q.start_with && Q.start_with.daily_minutes ? "Your plan takes about **" + Q.start_with.daily_minutes + " minutes a day**." : "") });
      if (mustBox) bl.push(mustBox);
      // 1. at a glance
      bl.push({ t: "h4", n: "1", x: "Your questions at a glance", sub: Q.period ? Q.period.replace(/^Your period now: /, "").replace(/\.$/, "") : "" });
      const effect = t => { const m = (t || "").match(/This period[^.]*\./); return m ? m[0].replace(/^This period /, "Right now this period ") : t; };
      bl.push({ t: "tones", items: Q.areas.map(a => ({ label: a.title, tone: toneOf(a),
        line: scoredT(a) ? (a.sides ? "Helped by " + a.sides[0].what + "; watch " + a.sides[1].what + ". " : "") + effect(a.now) : (a.tone === "safety_only" ? "Safety comes first here; this is not read from the chart." : "Read for care, not judged from the chart; supportive steps are below."), tip: "" })) });
      // 2. the funnel
      if (Q.faults && Q.faults.length) {
        bl.push({ t: "h4", n: "2", x: "What in your chart is behind them", sub: Q.faults.length + " planets" });
        bl.push({ t: "p", x: "One card per planet, always in the same four steps: **who the planet is**, **how it behaves in your chart**, **your strategy**, and **what to do**. Tags show steps that are already in your plan." });
        bl.push({ t: "callout", x: "**How to read the cards.** Your chart has 12 houses, each one an area of life (money, home, work and so on). A planet **sits** in one house and **manages** one or two others, so it shapes all of them. Planets sitting together mix their effects, for good and bad. What a card says a planet can show is a tendency, not a fixed outcome. Tags: **daily**, **weekly**, **once** are in your plan now; **add later** comes once those are easy; **plan 2** only if nothing improves by day 30. Grey tags are extra steps, not in your plan; they show how often to do them if you choose to." });
        for (const f of Q.faults) bl.push({ t: "fault", f });
      }
      // 3. question by question
      bl.push({ t: "h4", n: "3", x: "Question by question", sub: "how sure: high, medium or low" });
      for (const a of Q.areas) {
        const careTxt = (a.care || "").split(/;\s*/).filter(x => !/^never |^no chart reading|^say /i.test(x.trim())).join("; ");
        bl.push({ t: "qcard", a: { title: a.title, tone: toneOf(a), conf: scoredT(a) ? a.confidence : null, faults: a.faults,
          sides: a.sides ? a.sides : null, line: scoredT(a) ? a.now : null,
          why: a.causes.filter(x => !/^(Extra chart check|Pattern|Birth-time check|Obstruction planet)/.test(x)),
          notes: a.causes.filter(x => /^(Extra chart check|Pattern|Birth-time check|Obstruction planet)/.test(x)).map(x => x.replace(/^Extra chart check: /, "")),
          do: a.do_first || [], practice: a.practice || [],
          care: careTxt ? careTxt.charAt(0).toUpperCase() + careTxt.slice(1) + "." : null } });
      }
      // 4. one plan
      if (Q.start_with) {
        const s = Q.start_with;
        bl.push({ t: "h4", n: "4", x: "Your plan", sub: "every step listed once" });
        bl.push({ t: "plan", cols: [
          { h: "Once, this month", items: s.once || [] },
          { h: "Every day", sub: "about " + s.daily_minutes + " minutes", items: s.daily || [] },
          { h: "Every week or month", items: s.weekly || [] },
          { h: "Add later", sub: "once the first steps are easy", items: (s.later || []).map(x => x.text) }] });
        if (K && K.remedy_start) { const st = Q.faults.slice(0, 3).map(f => (K.remedy_start[f.planet] && K.remedy_start[f.planet].date) ? "**" + f.planet + " card:** " + K.remedy_start[f.planet].vara + " " + K.remedy_start[f.planet].date + ", " + K.remedy_start[f.planet].time : null).filter(Boolean);
          if (st.length) bl.push({ t: "callout", x: "**Good days to begin** (the planet's weekday and hour, waxing Moon, a good star for you): " + st.join("; ") + ". Starting on another day is fine; steady practice matters more than the date." }); }
        if (s.dropped && s.dropped.length) bl.push({ t: "note", kind: "info", x: "**Left out for you:** " + s.dropped.slice(0, 6).map(x => x.text + " (" + x.why + ")").join("; ") + "." });
        if (s.stop_rules) bl.push({ t: "callout", x: "**Rules for every practice.** " + s.stop_rules.join(" ") });
        if (s.fallback) {
          const fb = s.fallback;
          bl.push({ t: "h4", n: "5", x: "If things do not improve", sub: "your fallback plan" });
          bl.push({ t: "p", x: fb.how_to_judge });
          bl.push({ t: "ladder", items: fb.stages.map(x => x.later_options && x.later_options.length ? Object.assign({}, x, { do: x.do.concat(["Only at the review after that, if still no change: " + x.later_options.join(" ")]) }) : x) });
          (fb.triggers || []).forEach(n => bl.push({ t: "note", kind: "warn", x: n }));
          // Batch C: fixed dates (sub-period and slow-transit changes) restart the review count; each is a swap, never an addition
          if ((fb.dated || []).length) {
            bl.push({ t: "p", x: "**Dates to re-plan** (a change of phase, not a forecast)" + (fb.now_phase && fb.now_phase.length ? "; running now: " + fb.now_phase.join(", ") : "") + ":" });
            bl.push({ t: "list", items: fb.dated.map(e => "**" + e.date + ":** " + e.what + ". " + e.do.join(" ")) });
          }
          if ((fb.reviews || []).length) bl.push({ t: "p", x: "**Review dates:** " + fb.reviews.join(", ") + " (each fixed date above restarts the 30-day count)." });
          fb.never.forEach(n => bl.push({ t: "note", kind: "safety", x: n }));
        }
      }
      if (Q.life_plan && Q.life_plan.length) {
        bl.push({ t: "h4", n: "6", x: "Your whole life, part by part", sub: Q.life_plan.length + " parts in 8 groups" });
        bl.push({ t: "p", x: "A reference, not a to-do list. Each part of life gets one or two steps that suit your chart. Pick from here only after your plan above feels easy." });
        const layers = [];
        Q.life_plan.forEach(d => { const L = d.layer || "Life"; let g = layers.find(x => x.L === L); if (!g) layers.push(g = { L, items: [] }); g.items.push("**" + d.dim + "** (" + d.hi + "): " + d.items.join("; ")); });
        layers.forEach(g => { bl.push({ t: "p", x: "**" + g.L + "**" }); bl.push({ t: "list", items: g.items }); });
      }
      const avoid = [...new Set(Q.areas.flatMap(a => a.avoid))];
      if (avoid.length) bl.push({ t: "note", kind: "info", x: "**Gems to avoid (never advice; listed only so you can warn against them):** " + avoid.map(a => a.replace(/^Do not wear /, "").replace(/\s*\(.*$/, "").replace(/:.*$/, "")).join(", ") + ". They would strengthen a planet that is pressing on your questions." });
      bl.push({ t: "note", kind: "info", x: Q.note + " No gemstone is suggested in a report." });
    }
    sec("questions", "life", "Your questions", "आपके सवाल", "B", basisTxt, bl);
  }
  // ---------- 8. snapshot (built last, shown first) ----------
  if ((inp.scope === "complete" || inp.scope === "overall") && depth >= 2) {
    const g = [];
    if (depth === 4) g.push({ k: "Lagna", v: sg(c.asc.sign) });
    g.push({ k: "Moon sign", v: moonS !== null ? sg(moonS) : "Needs birth time" });
    if (c.nakCertain) g.push({ k: "Birth star", v: NAK[P.Moon.nak][0] + " (" + NAK[P.Moon.nak][1] + ")" });
    g.push({ k: K ? "Strongest helper" : "Strongest planet", v: pn(c.support), x: PL_KEY[c.support], tone: "good" });
    g.push({ k: K ? "Strongest pressure" : "Needs care", v: pn(c.care), x: PL_KEY[c.care], tone: "care" });
    if (md) g.push({ k: "Period now", v: md.lord + (ad ? " – " + ad.lord : ""), x: ad ? "until " + fmtDate(ad.end) : "" });
    if (refs) {
      const yY = !inp.past && inp.scope === "complete" && inp.year === inp.nowY && inp.nowM >= 10 ? inp.year + 1 : inp.year;
      const mt = toneOf(gochar(midTs(inp.year, inp.month), moonS, FAST).score), yt = baseTone(yY, fromMonth(yY));
      g.push({ k: MONTHS_FULL[inp.month - 1] + " " + inp.year, v: { good: "Lighter month", mixed: "Mixed month", care: "Heavier month" }[mt], tone: mt });
      g.push({ k: (fromMonth(yY) > 1 ? "Rest of " : "Year ") + yY, v: { good: "Supportive", mixed: "Mixed", care: "Demanding" }[yt], tone: yt });
    }
    g.push({ k: "Do this first", v: firstStep, wide: true });
    sec("snapshot", "overall", "Your snapshot", "सार", "calc", basisTxt, [{ t: "glance", items: g },
      { t: "p", x: (depth === 4 ? LAGNA_TXT[c.asc.sign] + " " : "") + (moonS !== null ? MOON_TXT[moonS] : "Your core drive works through " + SUN_KEY[P.Sun.sign] + ".") }]);
  }
  // ---------- 9. about ----------
  if (input.problems && input.problems.research && input.problems.research.length && inp.scope === "complete") {
    const Qr = input.problems.research.filter(x => !/mortality|survival|lifespan/i.test(x.claim));
    sec("evidence", "all", "The research behind your steps", "शोध", "calc", "", [
      { t: "p", x: "Steps tested in research come first in your plan, then professional practice, then classical texts, then tradition. Research supports the practice itself, not its link to a planet." },
      { t: "list", items: Qr.map(x => x.claim + " (" + x.cite + ")") }]);
  }
  if (K && inp.scope === "complete") { const A_ = K.astrologer, ks = K.strength.planets;
    sec("astro", "all", "For your astrologer", "ज्योतिषी के लिए", "calc", basisTxt, [
      { t: "p", x: "Technical details for a consultation. They support the readings above; nothing here is a separate prediction." },
      { t: "kv", rows: [
        ["Shadbala (rupas)", Object.entries(A_.shadbala_rupas).map(([p, v]) => p + " " + v).join(", ")],
        ["Vimshopaka (of 20)", PL.filter(p => ks[p].vimshopaka !== null).map(p => p + " " + ks[p].vimshopaka).join(", ")],
        ["Ishta minus kashta", PL.filter(p => ks[p].ishta_kashta !== null).map(p => p + " " + (ks[p].ishta_kashta > 0 ? "+" : "") + Math.round(ks[p].ishta_kashta)).join(", ")],
        ["Jaimini", "Atmakaraka " + A_.jaimini.atmakaraka + "; karakamsa " + A_.jaimini.karakamsa + "; arudha lagna " + A_.jaimini.AL + "; upapada " + A_.jaimini.UL + (A_.jaimini.chara_dasha_now ? "; chara dasha " + A_.jaimini.chara_dasha_now.sign + " to " + A_.jaimini.chara_dasha_now.end : "")],
        ["Badhaka lord", A_.badhaka],
        ["House strength (bhava bala)", "strongest " + A_.bhava_bala.strongest.map(ord).join(", ") + "; weakest " + A_.bhava_bala.weakest.map(ord).join(", ")],
        ["Deeptadi states", Object.entries(A_.deeptadi).map(([p, v]) => p + " " + v.split(" (")[0]).join(", ")],
        ["Rays (rashmi)", A_.rays.total + " (" + A_.rays.band + ")"],
        ["Abda and masa lords", A_.abda_masa.join(" and ") + (A_.planetary_war.length ? "; planetary war: " + A_.planetary_war.map(w => w.winner + " over " + w.loser).join(", ") : "")],
        Object.keys(A_.conditional_dashas).length ? ["Conditional dashas that apply", Object.entries(A_.conditional_dashas).map(([n, l]) => n + " (" + l + " now)").join(", ")] : null,
        A_.kalachakra_now ? ["Kalachakra dasha", A_.kalachakra_now.sign + " until " + A_.kalachakra_now.end] : null,
        A_.narayana_now ? ["Narayana dasha", A_.narayana_now.sign + " until " + A_.narayana_now.end] : null,
        A_.lk_sleeping_planets.length ? ["Lal Kitab sleeping planets", A_.lk_sleeping_planets.join(", ")] : null,
        K.yogas.some(y => y.level === "cancelled") ? ["Yogas formed but cancelled", K.yogas.filter(y => y.level === "cancelled").map(y => y.name + " (" + y.members.join(" + ") + ")").join("; ")] : null,
        ["Gulika", "house " + A_.gulika],
        A_.karaka_alerts.length ? ["Jaimini karaka notes", A_.karaka_alerts.join("; ")] : null,
        ["Birth panchang yogas", A_.birth_panchang_yogas.join(", ") || "none"],
        ["Special lagnas", Object.entries(A_.special_lagnas).map(([k, v]) => k.replace(/_/g, " ") + " " + v).join(", ")],
        K.ashtottari ? ["Ashtottari dasha", K.ashtottari.lord + " until " + K.ashtottari.end] : null,
        ["SAV, houses 9-12", Object.entries(K.transits.sav_flow.values).map(([h, v]) => h + ": " + v).join(", ")],
        ["Good solar months to start", "Sun in " + K.transits.good_months.best_sun_signs.join(", ")],
        K.care.next_maturity ? ["Next planet to mature (popular)", K.care.next_maturity.planet + " at " + K.care.next_maturity.age] : null].filter(Boolean) }]);
  }
  sec("about", "all", "About this report", "रिपोर्ट के बारे में", "calc", "", [
    { t: "depth", level: depth, labels: ["Name", "Date", "Time", "Place"], gives: DEPTH_INFO[depth].gives, next: missing },
    { t: "list", items: ["Report version " + ((inp.problems && inp.problems.version) || BUILD_INFO).engine + " (" + ((inp.problems && inp.problems.version) || BUILD_INFO).git + "), made " + fmtDate(now) + ".",
    "Planet positions, lagna and dasha dates are calculated. They were checked against the Swiss Ephemeris (Lahiri ayanamsa) on 400 full test charts: every sign, house and nakshatra matched, and dasha dates agreed to within about a day.",
    "Yogas, dasha and transit readings follow the classical texts. Numerology, name numbers, favourable colours and the Kaal Sarp pattern are popular beliefs.",
    "The readings are traditional interpretations for reflection and planning. They are not guaranteed predictions, and not medical, legal or financial advice."] }]);
  // ================= v4 layout (owner, 14 Dec 2026): each fact has one home, nothing repeats in another visual =================
  if (V4) {
    const take = id => { const i = S.findIndex(s => s.id === id); return i < 0 ? null : S.splice(i, 1)[0]; };
    const M = K.mechanism ? K.mechanism.planets : null, ks = K.strength.planets, NODES = ["Rahu", "Ketu"];
    const hk = h => HOUSE_KEY[h - 1].split(",")[0];
    const touchTxt = p => { const pl = P[p], own = c.houses.filter(h => h.lord === p).map(h => h.n).filter(n => n !== pl.house);
      return "sits in your " + ord(pl.house) + " (" + hk(pl.house) + ")" + (own.length ? " and rules your " + joinAnd(own.map(n => ord(n) + " (" + hk(n) + ")")) : ""); };
    const areasOf = p => joinAnd([P[p].house].concat(c.houses.filter(h => h.lord === p && h.n !== P[p].house).map(h => h.n)).map(hk).filter((v, k, x) => x.indexOf(v) === k));
    const old = {}; for (const id of ["snapshot", "identity", "panchang", "janmaphal", "numbers", "basics", "signature", "chart", "placements", "lords", "strength", "yogas", "elements", "life", "nowperiod", "month", "year", "year2", "dasha", "sadesati", "remedies", "astro", "about", "closing"]) old[id] = take(id);
    const NEW = [], put = (id, ch, title, hi, blocks) => NEW.push({ id, scope: "all", title, hi, tier: "A", basis: basisTxt, blocks: blocks.filter(Boolean), ch });
    const blk = (s, t) => s ? s.blocks.filter(b => b.t === t) : [];
    // ---------- v5 deep layer (16 Dec 2026): engine modules of 15-16 Dec via report_pack "v5" (summary windows, birth shanti,
    // KP second check, year-chart months, book remedies, muhurta, astrologer data). One home per fact: a window running now is
    // in Part 2, one opening next year in Part 4, the next one per area in Part 6, the rest in Part 7. Timing only for areas
    // whose client_rule is "gates" (never health, marriage, children, family or mind); every window says tentative.
    const V5 = K.v5 || {}, nY5 = inp.nowY + 1, nowISO = new Date(now).toISOString().slice(0, 10), nYend = nY5 + "-12-31";
    const fmY = s => fmtMonth(Date.parse(String(s).slice(0, 7) + "-15T06:30:00Z"));
    const span5 = (a, b) => { const A = fmY(a), B = fmY(b); return A === B ? A : A.slice(-4) === B.slice(-4) ? A.slice(0, -5) + " to " + B : A + " to " + B; };
    const READW = { good: "supportive", hard: "go steady", mixed: "mixed" }, TRW = { strong: "strong support", usual: "usual support", weakened: "weaker support (obstructed)" }, TONEW = { good: "good", hard: "care", mixed: "mixed" };
    const V5W = (V5.areas || []).filter(a => a.client_rule === "gates").flatMap(a => (a.windows || []).map(w => Object.assign({ a }, w)));
    const winLines = (w, named) => [(named ? w.a.en + ", " : "") + w.md + " – " + w.ad + ", " + span5(w.start, w.end) + ", " + READW[w.reading] + " (tentative).",
      w.transit_rating ? "Slow planets: " + TRW[w.transit_rating] + "." : null,
      w.stretch ? "Strongest stretch: " + w.stretch.lord + ", " + span5(w.stretch.start, w.stretch.end) + "." : null,
      w.agree ? "Timing systems agreeing: " + w.agree.count + " of " + w.agree.of + "." : null].filter(Boolean);
    const winCards = ws => ({ t: "cards", items: ws.map(w => ({ h: w.a.en + (w.a.hi ? " (" + w.a.hi + ")" : ""), tag: "", tone: TONEW[w.reading] || "", x: winLines(w).join("\n") })) });
    const W_NOW = V5W.filter(w => w.start <= nowISO && w.end > nowISO), W_YEAR = V5W.filter(w => w.start > nowISO && w.start <= nYend), W_LATER = V5W.filter(w => w.start > nYend).sort((x, y) => x.start < y.start ? -1 : 1);
    const shown5 = new Set();
    const LOADW = l => l === "lighter" ? "so a lighter stretch" : "so a slower stretch that asks more patience";
    const ssLines = (rows, kind) => (rows || []).flatMap(r => r.phases.map(ph => { const inner = (ph.phase.match(/\(([^)]*)\)/) || [])[1] || ph.phase, head = ph.phase.replace(/\s*\(.*$/, ""); return (kind === "dhaiya" ? "Dhaiya" : "Sade Sati " + head) + " (" + inner + ", " + ph.sign + "), " + span5(ph.from, ph.to) + " – Saturn has " + ph.saturn_bindus + " of 8 points there, " + LOADW(ph.load) + "."; }));
    const ssSplit = rows => [(rows || []).filter(r => r.from <= nYend.slice(0, 7) && r.to >= nowISO.slice(0, 7)), (rows || []).filter(r => r.from > nYend.slice(0, 7))];

    // ---------- W. WHO YOU ARE ----------
    const sigCards = old.signature ? old.signature.blocks.filter(b => b.t === "cards") : [];
    if (sigCards[0]) sigCards[0].items.forEach(it => { if (/^Lagna in/.test(it.h)) it.h += ", " + c.asc.deg.toFixed(1) + "°"; if (/^Birth star/.test(it.h)) { it.h += ", pada " + P.Moon.pada; it.x += " Its star lord is " + nakOf(P.Moon.lon).lord + "."; } if (/^Sun in/.test(it.h)) it.x += " Vedic astrology uses the sidereal zodiac, so your Vedic Sun sign is often one sign behind the Western one."; });
    put("w_nature", "W", "Your nature", "स्वभाव", sigCards.concat(old.elements ? old.elements.blocks : []));
    if (old.janmaphal) { const sh = inp.profile.preference === "secular" ? [] : (V5.shanti || []).filter(x => !x.sensitive && x.free.length);
      put("w_granth", "W", old.janmaphal.title, old.janmaphal.hi, old.janmaphal.blocks.concat(sh.length ? [{ t: "p", x: "**Birth conditions tradition marks for a simple prayer** (जन्म शांति). They are about the hour of birth, shared by everyone born then, and ask only a little prayer or giving." },
        { t: "cards", items: sh.map(x => ({ h: x.condition + " (" + x.condition_hi + ")", tag: "", tone: "", x: x.free.join("\n") })) }] : [])); }
    // what two or more classical books agree on for this chart (engine/classical_match.py, batch 1, 15 Dec 2026)
    if (K.classical && K.classical.client && !K.classical.client.length) put("w_books", "W", "What the classical books agree on", "ग्रंथों की सहमति", [{ t: "p", x: "For your chart no trait is given by two or more classical books strongly enough, after weighing each planet's strength, to print here. Your planet cards below carry the readings." }]);
    if (K.classical && K.classical.client && K.classical.client.length) { const CL = K.classical, TH = { nature: "Nature", mind: "Mind", speech: "Speech", money: "Money", work: "Work", status: "Standing", learning: "Learning", home: "Home", travel: "Travel", spirit: "Faith", friends: "People" };
      put("w_books", "W", "What the classical books agree on", "ग्रंथों की सहमति", [
        { t: "p", x: "These lines come from the classical Jyotish books, matched to where your planets sit. A line is shown only when at least two books say it for your chart, after weighing each planet's strength, and only when it is more marked in your chart than in most charts." },
        { t: "table", head: ["Part of life", "What the books say", "Books agreeing"], rows: CL.client.map(l => [TH[l.theme] || l.theme, (l.tone === "-" ? "Watch-point: " : "") + l.en, String(l.books.length) + " (" + l.refs.join(" · ") + ")"]) },
        { t: "note", kind: "info", x: "Each line is a tendency the texts describe, not a verdict. Health, looks, marriage, children and family lines are not printed here." + (CL.lagna_used ? "" : " Your birth time is not exact enough for the lagna, so only lines that do not need it are used.") + (CL.nav_used === false ? " Your birth time is not exact enough for the navamsa, so navamsa lines are left out." : "") }]); }
    // every coded book rule run on this chart and weighed; the other reading is kept as a fallback (17 Dec 2026)
    if (K.coded && K.coded.client && K.coded.client.length) { const CD = K.coded.client.filter(l => !(l.axis === "faith" && inp.profile.preference === "secular"));
      if (CD.length) put("w_weighed", "W", "Where your chart leans, all books weighed", "सभी ग्रंथों का निचोड़", [
        { t: "p", x: "Every rule the engine has read from the classical books was checked against your chart. Where the books disagree, the reading with more weight (stronger book, more books agreeing, a more exact match) comes first, and the other reading is kept below it. A part of life is shown only where your chart leans clearly away from most charts." },
        { t: "cards", items: CD.map(l => ({ h: l.name, tag: (l.schools_agree || []).length >= 2 ? (l.schools_agree.length + " schools agree") : "", tone: l.tone === "+" ? "good" : "care", x: l.en.join("\n") + (l.fallback_en.length ? "\nIf this does not match your life, the other reading is: " + l.fallback_en.join(" ") : "") })) },
        { t: "note", kind: "info", x: "Each line is a tendency the texts describe, not a verdict. Health, looks, marriage, children and family are not read here." }]); }
    // scout-adopted readings (engine/connected.py, 21 Dec 2026): BPHS 24 house-lord verses, Brihat Samhita star class, nakshatra mukha
    { const LO = (K.connected && K.connected.lore) || null;
      if (LO) { const wb = [], HL = (LO.house_lord_verses || []).filter(x => x.lines.length);
        if (HL.length) wb.push({ t: "p", x: "**Your house lords, in Parashara's words** (BPHS 24). For each house, the planet that rules it and the house it sits in, and what the book says of that placement." },
          { t: "table", head: ["Lord of", "Sits in", "What BPHS 24 says"], rows: HL.map(x => [ord(x.lord_of) + " house (" + pn(x.planet) + ")", ord(x.in_house) + " house", x.lines.map(l => l.text.replace(/\.?$/, ".") + (l.when ? " (" + l.when + ")" : "")).join(" ")]) });
        const SC = LO.star_class_work && LO.star_class_work.classes && LO.star_class_work.classes[0];
        if (SC && SC.work) wb.push({ t: "p", x: "**Your birth star's class.** " + LO.birth_star + " is a " + SC.class + " star. " + SC.source + " says such stars suit " + SC.work + "." });
        if (LO.mukha && LO.mukha.use) wb.push({ t: "p", x: "**Which way your birth star faces.** " + LO.birth_star + " is " + LO.mukha.mukha.toLowerCase() + "-facing (" + LO.mukha.mukha + " mukha), which the muhurta texts keep for " + LO.mukha.use + "." });
        if (wb.length) { wb.push({ t: "note", kind: "info", x: "Book readings for your chart, not verdicts. Parts about spouse, health or length of life are held back." }); put("w_parashara", "W", "More from the books: house lords and birth star", "भावेश और जन्म नक्षत्र, ग्रंथों से", wb); } } }
    const kundliB = old.chart ? old.chart.blocks.find(b => b.t === "kundli") : null, posT = old.chart ? old.chart.blocks.find(b => b.t === "table") : null;
    let R4rows = null, R4focus = [];
    const pcards = PL.map(p => {
      const pl = P[p], m = M && M[p], per = PERSONA[p] || {}, fl = chartFaults(c, p, given), k = ks[p], x = [], notes = [];
      if (pl.dignity && pl.dignity !== "neutral sign") notes.push(pl.dignity); if (pl.retro && !NODES.includes(p)) notes.push("retrograde"); if (pl.combust) notes.push("close to the Sun (combust)"); if (pl.vargottama) notes.push("vargottama: same sign in the navamsa");
      const flag = p === K.strength.helper ? " · your strongest helper" : p === K.strength.pressure ? " · your strongest pressure" : p === K.strength.weakest ? " · your weakest planet" : "";
      if (per.metaphor) x.push("Think of " + p + " as " + per.metaphor + ".");
      x.push("In " + SIGNS[pl.sign] + " " + pl.deg.toFixed(1) + "°, " + NAK[pl.nak][0] + " pada " + pl.pada + (notes.length ? " (" + notes.join(", ") + ")" : "") + ". In your " + ord(pl.house) + " house: " + PIH[p][pl.house - 1] + ".");
      K.house_lords.filter(h => h.lord === p).forEach(h => x.push("As lord of your " + ord(h.house) + " house (" + h.area + "): " + h.text));
      if (m) { x.push("Its sight (drishti) falls on your " + joinAnd(m.casts.map(cc => ord(cc.house) + " house" + (cc.planets.length ? " (" + cc.planets.join(", ") + ")" : ""))) + (NODES.includes(p) ? " (5th and 9th sight for Rahu and Ketu is common practice; texts differ)" : "") + ".");
        if (m.received.length) x.push(p + " itself receives the sight of " + joinAnd(m.received.map(r => r.from)) + "."); }
      K.conjunctions.filter(cj => cj.pair[0] === p).forEach(cj => x.push("Together with " + cj.pair[1] + ": " + cj.gist + " (" + cj.verse + ")."));
      if (k) { const why = (k.why || []).filter(w => !/feels uncomfortable|own sign|exalted|navamsa|too close to the Sun|retrograde/.test(w)); x.push("Strength: " + k.word + "; it " + (/^works/.test(k.role) ? "" : "is ") + k.role + "." + (why.length ? " Also: " + why.join("; ") + "." : "")); }
      if (K.lal_kitab && K.lal_kitab.effects && K.lal_kitab.effects[p]) x.push("Lal Kitab reads " + p + " in the " + ord(pl.house) + " house as: " + K.lal_kitab.effects[p] + ".");
      { const CB = K.coded && K.coded.planets && K.coded.planets[p]; if (CB && CB.lines && CB.lines.length) x.push("All books weighed, " + p + " adds: " + CB.lines.map(l => l.en + (l.fallback_en.length ? " (if not, the other reading: " + l.fallback_en.join(" ") + ")" : "")).join(" ")); }
      return { h: pn(p) + " · " + ord(pl.house) + " house" + flag, tag: "", tone: k ? (k.E >= 0.5 ? "good" : k.E <= -0.5 ? "care" : "mixed") : "", x: x.join("\n") }; });
    put("w_planets", "W", "Your nine planets", "नवग्रह", [kundliB, { t: "p", x: "One card per planet holds everything about it: where it sits, which houses it rules, where its sight falls, its strength and what it asks of you. Later chapters only point back here." }, { t: "cards", items: pcards }]);

    const nb4 = old.numbers ? old.numbers.blocks.slice() : [];
    let L0 = null;
    if (inp.date && mul && bhag && typeof loShu === "function") { L0 = loShu(inp.date[2], inp.date[1], inp.date[0], mul, bhag);
      nb4.push({ t: "p", x: "**Lo Shu grid** (your date of birth plus mulank and bhagyank): present " + [1, 2, 3, 4, 5, 6, 7, 8, 9].filter(n => L0.count[n]).map(n => n + (L0.count[n] > 1 ? " (" + L0.count[n] + " times)" : "")).join(", ") + "; missing " + (L0.missing.join(", ") || "none") + "." + (L0.full.length ? " Complete lines: " + L0.full.map(l => l[1]).join("; ") + "." : "") + (L0.empty.length ? " Empty lines: " + L0.empty.map(l => l[1]).join("; ") + "." : "") });
      if (L0.missing.length) nb4.push({ t: "list", items: L0.missing.map(n => n + " missing: the area of " + LOSHU_AREA[n] + " needs conscious practice.") }); }


    // ---------- N. WHERE YOU ARE NOW ----------
    // what the dasha chapters of the books read for the running period (engine/classical_match.py read_period, batch 3)
    if (old.nowperiod) { const CP = K.classical && K.classical.period, nb5 = old.nowperiod.blocks.slice();
      const CPL = CP && CP.client ? CP.client.filter(l => !(((inp.profile || {}).preference === "secular") && l.theme === "spirit")) : [];
      if (CPL.length && md && CP.md === md.lord) nb5.push({ t: "p", x: "**What the books read for this period (" + pn(CP.md) + (CP.ad && ad && CP.ad === ad.lord ? " main period, " + pn(CP.ad) + " sub-period" : " main period") + ").** These come from the dasha chapters of the classical books, matched to where these planets sit in your chart and weighed by their strength. They describe the period as a whole, not a date." },
        { t: "list", items: CPL.map(l => (l.tone === "-" ? "Watch-point: " : "") + l.en + " (" + l.refs.join(" · ") + ")") });
      if (K.coded && K.coded.periods && K.coded.periods.length) { let prev = new Set(); const shown = new Set((CPL.length && md && CP.md === md.lord) ? CPL.map(l => l.en) : []); const rows = K.coded.periods.map(r => { const ls = r.lines.map(l => l.en).filter(x => !shown.has(x)), fresh = ls.filter(x => !prev.has(x)); prev = new Set(ls);
          const SD = K.story && K.story.dates ? K.story.dates.find(d => d.start === r.start) : null;
          return [pn(r.md) + " / " + pn(r.ad), fmtDate(Date.parse(r.start)) + " to " + fmtDate(Date.parse(r.end)), SD ? SD.en : "", ls.length ? (fresh.length ? fresh.join(" ") : "The same lean as the row above continues.") : "No clear lean; the books are even here."]; });
        nb5.push({ t: "p", x: "**Sub-periods ahead** (आगे की अंतर्दशाएँ). Each one changes on the date shown. The third column says which parts of your chart its planet is tied to; the last column is where all the books lean, read against all 81 period pairs of your chart. Tendencies for preparation, not dated promises." }, { t: "table", head: ["Period", "Dates", "Its planet is tied to", "Where the books lean"], rows: rows }); }
      if (W_NOW.length) nb5.push({ t: "p", x: "**Tentative windows running now** (अभी की संभावित अवधि). The full chart model marks these periods for work, money, home and growth. They are for preparation, never dated predictions." }, winCards(W_NOW));
      { const [ssNow] = ssSplit(V5.sade_sati), [dhNow] = ssSplit(V5.dhaiya), run = ssLines(ssNow.filter(r => r.running_now), "ss").concat(ssLines(dhNow.filter(r => r.running_now), "dhaiya"));
        if (run.length) nb5.push({ t: "list", items: run }); }
      put("n_period", "N", old.nowperiod.title, old.nowperiod.hi, nb5); }
    // the client's own story read against the chart (engine/life_story.py, 17 Dec 2026)
    if (K.story && !K.story.error) { const ST = K.story, sb = [];
      if (ST.past && ST.past.length) sb.push({ t: "p", x: "**What has happened, read from your chart.** The events you shared, each checked against what was running in your chart then and the rules for that kind of work." },
        { t: "cards", items: ST.past.map(e => ({ h: e.event.split("|").map(x => x.trim()).filter(Boolean).join(" · "), tag: e.period ? pn(e.period.split("–")[0]) + " / " + pn(e.period.split("–")[1] || "") : "", tone: e.explained ? "care" : "", x: e.explained ? e.why.map(w => w.charAt(0).toUpperCase() + w.slice(1) + ".").join("\n") : "The chart rules do not explain this one on their own; timing or outside factors may have played the larger part." })) });
      if (ST.jobs && ST.jobs.pick && ST.jobs.pick.length) sb.push({ t: "p", x: "**Roles to look for now.** These are the lines of work your chart rates best, turned into roles" + (ST.jobs.salaried_first ? " as a salaried person, since salaried or retainer work suits this period better than your own risk." : ".") },
        { t: "list", items: ST.jobs.pick.map(j => j.line + (j.roles.length ? ": " + j.roles.join("; ") : "") + ".") });
      if (ST.jobs && ST.jobs.current && ST.jobs.current.length) sb.push({ t: "p", x: "**The work you already do.** " + ST.jobs.current.map(j => j.line + ": your chart rates it " + j.verdict + " (" + j.planets.join(", ") + ")").join("; ") + "." });
      if (ST.who) sb.push({ t: "p", x: "**Who tends to open the door, and how.** Tradition reads the person behind your next break as " + ST.who.who + ", because " + ST.who.why_who + ". It tends to come through " + ST.who.channel + " (" + ST.who.why_channel + ")" + (ST.who.sideways ? ", or sideways through " + ST.who.sideways + " (" + ST.who.why_sideways + ")" : "") + ". So let a few such people know what you are looking for." });
      if (sb.length) { sb.push({ t: "note", kind: "info", x: "Read from the chart's rules as tradition does; guidance, not a guarantee. Dates for each sub-period are in the table above." }); put("n_story", "N", "Your story, read from your chart", "आपकी कहानी, कुंडली से", sb); } }
    if (old.month) { const mb = old.month.blocks.filter(b => b.t !== "callout"); put("n_month", "N", old.month.title.replace(/^This month: /, "This month, "), old.month.hi, mb); }

    // ---------- P. HOW THE YEAR GONE BY WENT ----------
    const PY = inp.nowY, nY = PY + 1; let leaveB = [];
    if (inp.nowM >= 10 && refs) {
      const [y0, y1] = yearSpan(PY), rows = slowRows(y0, y1), yt = baseTone(PY), bl = [];
      bl.push({ t: "callout", x: PY + " as a whole: a " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt] + " year by the classical transit rules from your Moon sign. Use this chapter to check the chart against what you lived." });
      const seg = []; for (const r of rows.slice().sort((a, b) => a.from - b.from)) { const g = seg.find(z => z.p === r.p && z.sign === r.sign); if (g) g.to = Math.max(g.to, r.to); else seg.push(Object.assign({}, r)); }
      const nxtRows = slowRows(y1, yearSpan(nY)[1]);
      bl.push({ t: "list", items: seg.map(r => { const cont = r.to >= y1 - DAY || nxtRows.some(z => z.p === r.p && z.sign === r.sign); return fmtMonth(r.from) + " to " + (cont ? "the end of " + PY : fmtMonth(r.to)) + ": " + r.p + " in " + SIGNS[r.sign] + ", your " + ord(r.hl) + " house (" + hk(r.hl) + "). " +
        (cont ? (r.good ? "A supportive position" : r.bindus >= 5 ? "A hard position, softened by strong support" : "A go-steady position") + " for you. It stays into " + nY + "; its day-to-day effect is described there." : (dayLife(r.p, r.h) ? "Day to day: " + dayLifeG(r.p, r.h, r.vedha, r.relieved) : "")); }) });
      const pds = []; for (const Mx of c.dashas) for (const a of subPeriods(Mx)) if (a.end > y0 && a.start < y1) for (const q of subPeriods(a)) if (q.end > y0 && q.start < y1) pds.push([Mx.lord + " – " + a.lord + " – " + q.lord, fmtDate(Math.max(q.start, y0)), fmtDate(Math.min(q.end, y1) - 1), areasOf(q.lord)]);
      bl.push({ t: "table", head: ["Periods in " + PY, "From", "To", "Areas it switches on"], rows: pds });
      // owner, 15 Dec 2026: 2026 explained area by area
      const HA = { 10: "work", 2: "money", 11: "money", 7: "love", 4: "family", 5: "family", 9: "growth", 6: "health", 12: "growth" };
      const lab = r => r.good ? (r.bindus !== null && r.bindus !== undefined && r.bindus <= 2 ? "mixed" : "supportive") : (r.bindus >= 5 ? "mixed" : "go steady");
      const pAreas = AREAS.map(a => { const hs = Object.keys(HA).filter(h => HA[h] === a.id).map(Number), mts = [];
        for (let m = 1; m <= 12; m++) mts.push(toneOf(areaScore(midTs(PY, m), a)));
        const t = toneOf(mts.reduce((x, y) => x + ({ good: 1, mixed: 0, care: -1 }[y]), 0) / 12 * 2), g = MONTHS.filter((_, k) => mts[k] === "good"), cc = MONTHS.filter((_, k) => mts[k] === "care");
        const tr = seg.filter(r => hs.includes(r.hl)).map(r => r.p + " in " + SIGNS[r.sign] + " (" + (fmtMonth(r.from) === fmtMonth(Math.min(r.to, y1) - DAY) ? "from " + fmtMonth(r.from) : fmtMonth(r.from) + " to " + fmtMonth(Math.min(r.to, y1) - DAY)) + "), your " + ord(r.hl) + " house: " + lab(r));
        const pdA = pds.filter(row => { const q = row[0].split(" – ").pop(); return [P[q].house].concat(c.houses.filter(h => h.lord === q).map(h => h.n)).some(h => hs.includes(h)); }).map(row => row[0].split(" – ").pop() + " (" + row[1].replace(/ \d{4}$/, "") + " to " + row[2].replace(/ \d{4}$/, "") + ")");
        return { label: a.label, tone: t, line: (tr.length ? "**What the slow planets did here:**\n" + tr.join("\n") : "**What the slow planets did here:** none of them stood in this area's houses; the pace came from the faster planets.") + (pdA.length ? "\n**Your short periods that switched it on:** " + joinAnd(pdA) + "." : ""),
          tip: "**What " + PY + " asked of you here:** " + lineOf(a, t) + (g.length ? "\nLighter months: " + g.join(", ") + "." : "") + (cc.length ? "\nHeavier months: " + cc.join(", ") + "." : "") }; });
      bl.push({ t: "p", x: "**" + PY + ", area by area.** For each part of life: what the slow planets did in its houses, which of your short periods switched it on, and what the year asked of you. Check each against what you lived." }, { t: "tones", items: pAreas });
      const bad = rows.filter(r => !r.good).sort((a, b) => GW[b.p] * (b.to - b.from) - GW[a.p] * (a.to - a.from)).filter((r, i, a) => a.findIndex(z => z.p === r.p) === i);
      leaveB = bad.map(r => T_LEAVE[r.p] + " " + place(r.sign).key + ".");
      put("p_past", "P", "How " + PY + " went", PY + " कैसा रहा", bl);
    }

    // ---------- T. NEXT YEAR IN SHORT / Y. NEXT YEAR IN DETAIL ----------
    const yS = old.year2 || old.year;
    if (yS && refs) {
      const Y = +yS.title.match(/\d{4}/)[0], [y0, y1] = yearSpan(Y), rows = slowRows(y0, y1), yt = baseTone(Y), mt = [];
      for (let m = 1; m <= 12; m++) mt.push(toneOf(gochar(midTs(Y, m), moonS, FAST).score));
      const gm = MONTHS.filter((_, i) => mt[i] === "good"), cm = MONTHS.filter((_, i) => mt[i] === "care");
      const sums = AREAS.map(a => { let t = 0; for (let m = 1; m <= 12; m++) t += areaScore(midTs(Y, m), a); return t / 12; });
      const bi = sums.indexOf(Math.max(...sums)), wi = sums.indexOf(Math.min(...sums));
      const ads = []; for (const Mx of c.dashas) for (const a of subPeriods(Mx)) if (a.end > y0 && a.start < y1) ads.push(Mx.lord + " – " + a.lord + (a.start > y0 ? " from " + fmtDate(a.start) : " until " + fmtDate(a.end)));
      const ings = skyEvents(y0, y1, ["Jupiter", "Saturn", "Rahu"], []).map(e => { const g = gocharOne(e.p, transitSigns(e.ms + 5 * DAY), moonS); const lab = g.good ? (g.bindus !== null && g.bindus !== undefined && g.bindus <= 2 ? "mixed" : "helpful") : (g.bindus >= 5 ? "mixed" : "go steady"); return fmtDate(e.ms, 1) + ": " + e.p + " enters " + SIGNS[e.sign] + ", your " + ord(houseFrom(e.sign, c.asc.sign)) + " house (" + hk(houseFrom(e.sign, c.asc.sign)) + "): " + lab + "."; });
      const yrs = K.years.filter(v => +v.from.slice(0, 4) === Y || +v.from.slice(0, 4) === Y - 1).map(v => "From " + fmtDate(Date.parse(v.from + ":00+05:30")) + " your year chart puts the muntha in its " + ord(v.muntha_house) + " house (" + v.muntha_area + "): " + ({ "effort/caution year": "care", "growth year": "growth", "mixed year": "mixed" }[v.muntha_reading] || v.muntha_reading) + ".");
      const py = reduce9(String(inp.date[2]) + inp.date[1] + Y);
      // owner, 15 Dec 2026: the takeaways come after the detail, as a crisp summary
      const atab = AREAS.map((a, i) => { const ms = []; for (let m = 1; m <= 12; m++) ms.push(toneOf(areaScore(midTs(Y, m), a)));
        return [a.label, { good: "Supportive", mixed: "Mixed", care: "Go steady" }[toneOf(sums[i])], MONTHS.filter((_, k) => ms[k] === "good").join(", ") || "-", MONTHS.filter((_, k) => ms[k] === "care").join(", ") || "-"]; });
      const segT = rows.filter((r, i, arr) => arr.findIndex(z => z.p === r.p && z.sign === r.sign) === i);
      const useL = segT.filter(r => r.good).map(r => T_USE[r.p] + " " + hk(r.hl) + " (" + r.p + " in your " + ord(r.hl) + ").");
      const careL = segT.filter(r => !r.good).map(r => T_CARE[r.p] + " " + hk(r.hl) + " (" + r.p + " in your " + ord(r.hl) + ").");
      put("t_short", "T", Y + ": the takeaways", Y + " का सार", [
        { t: "callout", x: "**" + Y + " overall: " + { good: "supportive", mixed: "mixed", care: "demanding" }[yt] + ".**" + (gm.length ? "\nBest months to push: " + gm.join(", ") + "." : "") + (cm.length ? "\nMonths to go steady: " + cm.join(", ") + "." : "") + "\nStrongest area: " + AREAS[bi].label.toLowerCase() + ". Needs most care: " + AREAS[wi].label.toLowerCase() + "." },
        { t: "table", head: ["Area", "Tone", "Lighter months", "Go-steady months"], rows: atab },
        useL.length ? { t: "p", x: "**Do in " + Y + ":**\n" + useL.join("\n") } : null,
        careL.length ? { t: "p", x: "**Avoid in " + Y + ":**\n" + careL.join("\n") } : null,
        { t: "p", x: "**Your periods:** " + ads.join("; then ") + ".\nEvery dated change, with what to do, is in the preparation guide under Remedies." },
        { t: "p", x: "**Numbers:** personal year " + py + " (" + PYEAR_TXT[py] + ")." + (yearStrained[Y] ? "\n**Planet that presses most:** " + yearStrained[Y] + "; its steps are in Remedies." : "") }]);
      // the detail chapter without the numerology card (said in short) 
      const y5 = [], mi = yS.blocks.findIndex(b => b.t === "months");
      if (V5.masa && V5.masa.length && Y === nY5) y5.push({ t: "p", x: "**Your year-chart months in " + Y + "** (मासिक वर्षफल). Each solar month after your birthday gets its own chart; the year's focus point moves through its houses." },
        { t: "table", head: ["Month chart from", "Focus point falls in", "Reading there"], rows: V5.masa.map(m => [fmtDate(Date.parse(m.entry + ":00+05:30"), 1), ord(m.muntha_house) + " house (" + m.area + ")", m.reading === "growth" ? "growth" : "effort and care"]) });
      if (Y === nY5 && W_YEAR.length) y5.push({ t: "p", x: "**Tentative windows that open in " + Y + "** (संभावित अवधि). For work, money, home and growth only; for preparation, never dated predictions." }, winCards(W_YEAR));
      { const [ssY] = ssSplit(V5.sade_sati), [dhY] = ssSplit(V5.dhaiya), L5 = ssLines(ssY.filter(r => !r.running_now), "ss").concat(ssLines(dhY.filter(r => !r.running_now), "dhaiya"));
        if (Y === nY5 && L5.length) y5.push({ t: "p", x: "**Saturn's stretches around your Moon sign that touch " + Y + "** (साढ़ेसाती और ढैय्या). Saturn's own points in each sign (0 to 8) set how the stretch feels." }, { t: "list", items: L5 }); }
      put("y_detail", "Y", Y + " in detail", Y + " वार्षिक फल", (mi >= 0 ? yS.blocks.slice(0, mi + 1).concat(y5, yS.blocks.slice(mi + 1)) : yS.blocks.concat(y5)).filter(b => !(b.t === "cards" && b.items.length === 1 && /^Personal year/.test(b.items[0].h)) && !(b.t === "table" && /^Dasha running/.test(b.head[0]))).map(b => b.t === "table" && /^Sky events/.test(b.head[0]) ? Object.assign({}, b, { head: ["Other sky events in " + Y, b.head[1]], rows: b.rows.filter(r => !/ enters /.test(r[0])) }) : b));

      // ---------- A. AREA BY AREA ----------
      const H2A = { 10: "work", 2: "money", 11: "money", 7: "love", 4: "family", 5: "family", 9: "growth", 6: "health", 12: "growth" };
      const PH = { work: ["career_job", "business_loss"], money: ["money_debt"], love: ["marriage_delay"], family: ["property_home", "children"], health: ["health"], growth: ["foreign_travel", "education", "mental_peace"] };
      const RD = { quiet: "quiet", "strong hard period": "a hard period", "strong good period": "a strong good period", "active, mixed": "active and mixed" };
      const extra = { work: K.work.d9_shaky ? null : "Work direction (Phaladeepika 5): your 10th lord's navamsa points to " + K.work.direction + " (through " + K.work.via + "); your 4th and 5th lords point to studies in " + K.work.study + ".",
        family: "Children: your 5th house is " + K.children.fifth_sign + ", its lord " + K.children.fifth_lord + " sits in your " + ord(K.children.lord_in) + ". Jupiter, the significator of children, is " + K.children.jupiter + "." + (K.children.putrakaraka ? " Jaimini's child indicator is " + K.children.putrakaraka + "." : "") + " " + K.children.care,
        love: "Venus, the significator of marriage, is " + K.marriage.venus.word + ". " + (K.marriage.manglik ? K.marriage.manglik_note : "") };
      const items = AREAS.map((a, i) => {
        const nat = (lifeItems || []).filter(li => H2A[li.house] === a.id), mts = [];
        for (let m = 1; m <= 12; m++) mts.push(toneOf(areaScore(midTs(Y, m), a)));
        const t = toneOf(sums[i]), g = MONTHS.filter((_, k) => mts[k] === "good"), cc = MONTHS.filter((_, k) => mts[k] === "care");
        const ph = (PH[a.id] || []).map(k => K.phases && K.phases[k]).filter(Boolean).map(z => "For " + z.name.replace(/^foreign$/, "foreign links") + " matters, the period now is " + RD[z.now.reading] + (z.next_good ? ", and the next strong window is " + z.next_good.md + " – " + z.next_good.ad + " (" + fmtMonth(Date.parse(z.next_good.start)) + " to " + fmtMonth(Date.parse(z.next_good.end)) + ")" : ", with no strong peak in the coming periods") + ".");
        const natTone = nat.length ? (nat.some(n => n.tone === "care") ? "care" : nat.every(n => n.tone === "good") ? "good" : "mixed") : t;
        const natTxt = nat.map(n => { const H = c.houses[n.house - 1], hl = K.house_lords.find(z => z.house === n.house), dp = input.lifeTones && input.lifeTones[String(n.house)];
          return n.label + " (" + ord(n.house) + " house, " + SIGNS[H.sign] + ", its lord " + H.lord + " in your " + ord(P[H.lord].house) + (hl && hl.strength_rank <= 3 ? "; one of your three strongest houses" : hl && hl.strength_rank >= 10 ? "; one of your three weakest houses" : "") + "): " +
            (dp && dp.mode === "scored" ? "helped by " + dp.helps + "; watch " + dp.presses + " (how sure: " + dp.confidence + ")." : dp ? "read for care only, never judged from the chart." : TONE_WORD[n.tone].toLowerCase() + "."); });
        return { label: a.label, tone: natTone, line: "**Birth chart, for life:**\n" + natTxt.join("\n") + (extra[a.id] ? "\n" + extra[a.id] : ""),
          tip: "**In " + Y + ":** " + TONE_WORD[t].toLowerCase() + ". " + lineOf(a, t) + (g.length ? "\nLighter months: " + g.join(", ") + "." : "") + (cc.length ? "\nGo-steady months: " + cc.join(", ") + "." : "") + (ph.length ? "\n**Dasha view:** " + ph.join(" ") : "") + "\n**What helps:** " + nat.map(n => n.tip.replace(/^What helps: /, "").replace(/\.$/, "")).join("; ") + "." };
      });
      AREAS.forEach((a, i) => { const add = [];
        for (const ar of (V5.areas || []).filter(z => z.area === a.id && z.client_rule === "gates")) { const w = W_LATER.find(z => z.a === ar); if (w) { shown5.add(w); add.push(winLines(w, true)[0] + (w.agree ? " Systems agreeing: " + w.agree.count + " of " + w.agree.of + "." : "")); } }
        if (add.length) items[i].tip += "\n**Next tentative window after " + Y + ":**\n" + add.join("\n");
        const kp = Object.values(V5.kp || {}).filter(k => k.area === a.id && k.windows.length).map(k => { const w = k.windows[0]; return "A second method marks " + k.what + " in " + w.dasha + " – " + w.bhukti + " – " + w.antara[0] + ", " + span5(w.start, w.end) + " (tentative)."; });
        if (kp.length) items[i].tip += "\n**Second check:**\n" + kp.join("\n"); });
      put("a_areas", "A", "Area by area", "जीवन के क्षेत्र", [{ t: "tones", items }, { t: "note", kind: "info", x: "Each card: the label and the first part show what your birth chart promises for life; then " + Y + " month by month; then what your dasha periods say. The planets named here are described on their cards in Who you are. Health is read for care only, never judged from the chart. It is not medical advice." }]);
    }

    // ---------- L. LIFE BEYOND NEXT YEAR ----------
    { const bl = [], endY = localToUTC(nY + 1, 1, 1, 0, 0, 5.5);
      const tl = c.dashas.filter(x => x.end > now && age(x.start) < 100).map(x => ({ lord: x.lord, start: Math.max(x.start, c.birthMs), end: x.end, now: md === x, label: fmtMonth(Math.max(x.start, c.birthMs)) + " to " + fmtMonth(x.end), age: age(Math.max(x.start, c.birthMs)) + " to " + age(x.end) }));
      if (md) bl.push({ t: "table", head: ["Rest of " + md.lord + " mahadasha", "From", "To", "Areas it switches on"], rows: ads.filter(a => a.end > endY).map(a => [md.lord + " – " + a.lord, fmtDate(a.start), fmtDate(a.end), areasOf(a.lord)]) });
      const fut = c.dashas.filter(x => x.start > now && age(x.start) < 100);
      bl.push({ t: "cards", items: fut.map(x => { const hs = [P[x.lord].house].concat(c.houses.filter(h => h.lord === x.lord).map(h => h.n));
        return { h: pn(x.lord) + " mahadasha, " + fmtMonth(x.start) + " to " + fmtMonth(x.end) + " (age " + age(x.start) + " to " + age(x.end) + ")", tone: ks[x.lord] ? (ks[x.lord].E >= 0.5 ? "good" : ks[x.lord].E <= -0.5 ? "care" : "mixed") : "", x: mdTxt(x.lord) + " " + x.lord + " " + touchTxt(x.lord) + (ks[x.lord] ? "; it is " + ks[x.lord].word + " and " + ks[x.lord].role : "") + "." + ([md && md.lord, ad && ad.lord].includes(x.lord) ? " Its day-to-day feel is the one described for " + x.lord + " in Where you are now, at full length." : " Day to day: " + periodLife(hs) + ".") }; }) });
      if (old.sadesati) bl.push(...old.sadesati.blocks);
      { const ssL = ssLines(ssSplit(V5.sade_sati)[1], "ss").concat(ssLines(ssSplit(V5.dhaiya)[1], "dhaiya"));
        if (ssL.length) bl.push({ t: "p", x: "**How each later Saturn stretch feels** (शनि का भार). Saturn's own points in each sign (0 to 8): 5 or more make a stretch lighter, 3 or fewer slower." }, { t: "list", items: ssL }); }
      { const rest = W_LATER.filter(w => !shown5.has(w)).slice(0, 16);
        if (rest.length) bl.push({ t: "p", x: "**More tentative windows after " + nY + "** (आगे की संभावित अवधि). From the full chart model, for work, money, home and growth; the first one for each area is on its card in Area by area." },
          { t: "table", head: ["Area", "Period and reading", "Within it", "Systems agreeing"], rows: rest.map(w => [w.a.en, w.md + " – " + w.ad + ", " + span5(w.start, w.end) + ", " + READW[w.reading], [w.transit_rating ? "slow planets: " + TRW[w.transit_rating] : "", w.stretch ? "strongest stretch " + w.stretch.lord + ", " + span5(w.stretch.start, w.stretch.end) : ""].filter(Boolean).join("; ") || "-", w.agree ? w.agree.count + " of " + w.agree.of : "-"]) }); }
      if (K.lal_kitab && K.lal_kitab.dasha_now) bl.push({ t: "p", x: "Lal Kitab's own cycle is in " + K.lal_kitab.dasha_now.lord + "'s years until " + fmtDate(Date.parse(K.lal_kitab.dasha_now.end)) + "." });
      bl.push({ t: "note", kind: "info", x: "Dasha is counted from the Moon's exact position at birth. A birth time that is 4 minutes off moves these dates by about two to three weeks." });
      put("l_beyond", "L", "Life beyond " + nY, nY + " के बाद", bl); }

    // ---------- R. REMEDIES BY KIND ----------
    { const R2 = makePicker(c, given), XB = (input.problems && input.problems.balance) || {};
      const sw2 = input.problems && input.problems.start_with, pu = sw2 && sw2.profile || {}, secular = pu.preference === "secular" || inp.profile.preference === "secular";
      const ypd = ad ? periodAt(subPeriods(ad), now) : null;
      const why = {}; [[md && md.lord, "your mahadasha lord"], [ad && ad.lord, "your sub-period lord"], [K.strength.pressure, "the planet that presses hardest on your birth chart"], [yearStrained[nY], "the planet whose transit presses most in " + nY], [MULANK_PLANET[mul], "your mulank planet"], [K.strength.weakest, "your weakest planet"], [SIGN_LORD[c.asc.sign], "your lagna lord"]].forEach(([p, w]) => { if (p) (why[p] = why[p] || []).push(w); });
      const orderAll = [md && md.lord, ad && ad.lord, K.strength.pressure, yearStrained[nY], MULANK_PLANET[mul], K.strength.weakest, SIGN_LORD[c.asc.sign]].filter((p, i, a) => p && a.indexOf(p) === i);
      const order = orderAll.filter(p => chartFaults(c, p, given).length);   // fault-based steps only where the chart has a fault
      const CAT = { giving: "daan", mind: "mindset", home: "home" }, rows = { pooja: [], daan: [], behaviour: [], mindset: [], home: [], family: [] };
      const forS = p => p + ": " + areasOf(p);
      const VT = p => XB[p] && ((XB[p].excess && XB[p].excess.length) || XB[p].action !== "strengthen") ? "Keep this corner clean and uncluttered; add nothing new to it for now." : VASTU_TIP[p];
      const vastuP = new Set(); orderAll.forEach(p => { const v = VT(p); if (v) { R2.once(v); vastuP.add(p); rows.home.push(["Vastu, " + DIRECTION[p] + " (" + p + "'s direction): " + v, forS(p)]); } });
      const firstT = firstStep.toLowerCase().replace(/\W+/g, " ").trim();
      for (const p of order) { const per = PERSONA[p];
        for (const [t, fact] of chartFaults(c, p, given)) { const F = per.faults[t]; if (!F) continue;
          for (const [ax, tx] of Object.entries(F.remedies)) { if ((ax === "home" && vastuP.has(p)) || !R2.once(tx)) continue; const first = tx.toLowerCase().replace(/\W+/g, " ").trim() === firstT; rows[CAT[ax] || "behaviour"][first ? "unshift" : "push"]([(first ? "★ " : "") + cap1(tx) + ".", forS(p)]); }
          if (R2.once(F.your_part)) rows.mindset.unshift([cap1(F.your_part) + ".", forS(p)]); } }
      order.concat(orderAll.filter(p => !order.includes(p))).filter(p => !(XB[p] && XB[p].prayer_ok === false)).slice(0, 2).forEach(p => { if (!secular && PERSONA[p].worship && R2.once(PERSONA[p].worship)) rows.pooja.push([PERSONA[p].worship + ".", forS(p)]); });
      orderAll.forEach(p => rows.family.push(["Keep the bond with " + LK_REL[p] + " warm (Lal Kitab ties them to " + p + ").", forS(p)]));
      if (K.lal_kitab_rin && K.lal_kitab_rin.length && !secular) Object.values(K.lal_kitab_rin.reduce((m, r) => { const k = r.remedy; if (m[k]) { m[k].rin += ", " + r.rin; m[k].planets = [...new Set(m[k].planets.concat(r.planets))]; } else m[k] = Object.assign({}, r); return m; }, {})).forEach(r => rows.family.push([cap1(r.remedy.replace(/^family remedy: /, "").replace(/equal small contribution/, "a small, voluntary, equal contribution")) + ". Nobody should be pressed to give.", "Lal Kitab " + r.rin + " (" + r.planets.join(", ") + ")"]));
      if (K.lal_kitab && K.lal_kitab.sleeping_houses.length) K.lal_kitab.sleeping_houses.forEach(z => rows.family.push(["Wake your sleeping " + ord(z.house) + " house (" + hk(z.house) + ") with a step of " + z.awaken_with + ": " + (FREE_REMEDY[z.awaken_with] || "").replace(/\.?$/, ".") , "Lal Kitab: your " + ord(z.house) + " house"]));
      if (K.trees && !secular) rows.family.push(["Plant or adopt a " + K.trees.birth_star_tree + " (your birth-star tree) and water it regularly. " + cap1(K.trees.safety) + ".", "Birth star"]);
      if (L0) L0.missing.forEach(n => { if (LOSHU_HABIT[n] && R2.once(LOSHU_HABIT[n])) rows.behaviour.push([cap1(LOSHU_HABIT[n]) + " (fills the missing " + n + ")", "Lo Shu"]); });
      // v5: free steps from the books for the plan's planets (daan only where the engine's balance allows it); a prayer step only
      // for a planet that already has the plan's prayer, so the plan keeps two prayers; each step once (R2.once)
      if (V5.book_remedies && V5.book_remedies.planets) { const BR = V5.book_remedies, PRAY = /worship|mantra|recite|hymn|stotra|prayer|pray|chant|puja|meditate|\bom\b|offer/i,
        SKIP = /skull|consort|one-meal|\bvow\b|\bobserve\b|choti|in-laws|\bkeep the \w+ rule\b/i, prayP = new Set(rows.pooja.map(r => String(r[1]).split(":")[0]));
        const addB = (p, x) => { const t = cap1(String(x.en).replace(/\s+/g, " ").trim()).replace(/\.?$/, "."); if (t.length > 120 || SKIP.test(t)) return false;
          const k = x.daan ? "daan" : PRAY.test(t) ? "pooja" : "behaviour";
          if (k === "pooja" && (secular || !prayP.has(p) || (XB[p] && XB[p].prayer_ok === false))) return false;
          if (k === "daan" && secular) return false;
          if (!R2.once(t)) return false;
          if (k === "pooja") { const row = rows.pooja.find(r => String(r[1]).split(":")[0] === p); if (!row) return false;   // same planet: an alternative, not a new step (plan stays at two prayers)
            row[0] = String(row[0]).replace(/\.?$/, ".") + " Or: " + t.charAt(0).toLowerCase() + t.slice(1); return true; }
          rows[k].push([t, forS(p)]); return true; };
        orderAll.forEach(p => { let n = 0, np = 0; for (const x of BR.planets[p] || []) { if (n >= 2) break; const isP = !x.daan && PRAY.test(x.en); if (isP && np >= 1) continue; if (addB(p, x)) { n++; if (isP) np++; } } });
        if (md && orderAll.includes(md.lord)) (BR.period || []).slice(0, 1).forEach(x => addB(md.lord, x)); }
      const head = ["What to do", "Planet: the areas it helps"];
      const left = orderAll.filter(p => PERSONA[p].worship && !rows.pooja.some(r => r[0].startsWith(PERSONA[p].worship)));
      if (left.length && !secular) rows.pooja.push(["Other prayers tradition names, left out to keep your plan to two: " + left.map(p => p + ": " + PERSONA[p].worship).join("; ") + ".", "Optional"]);
      const whenOf = p => p === (md && md.lord) ? "the whole mahadasha, to " + fmtMonth(md.end) : p === (ad && ad.lord) ? "this sub-period, to " + fmtDate(ad.end) : p === yearStrained[nY] ? "through " + nY : "always (birth chart)";
      const focus = { t: "table", head: ["Planet", "Why it is in focus", "When it matters most", "Path: the houses it works through"], rows: orderAll.map(p => [pn(p), why[p].join(", ") + (chartFaults(c, p, given).length ? "" : " (nothing to repair, so only " + (rows.pooja.some(r => String(r[1]).startsWith(p + ":")) ? "prayer, " : "") + "Vastu and family steps)"), whenOf(p), cap1(touchTxt(p))]) };
      const plan = [{ t: "callout", x: (Object.values(rows).some(r => r.some(x => /^★/.test(x[0]))) ? "**Start with the step marked ★.**" : "**Start with:** " + firstStep) + "\nThe plan works on the planets below, and only on them. Each was picked for a reason in your chart, and each works through certain houses of your life: that is its path." }, focus,
        { t: "p", x: "**How to use it.** Take the steps of one kind at a time; a step kept daily for 30 days does more than many steps kept once. If nothing eases in 90 days, Sakshi can reorder the plan with you." }];
      put("r_plan", "R", "Your remedy plan: how it is built", "उपाय योजना", plan);
      const kinds = [];
      const sec4 = [["pooja", "Pooja and prayer"], ["daan", "Daan (giving)"], ["behaviour", "Behaviour and daily habits"], ["mindset", "Mindset"], ["home", "Home and Vastu"], ["family", "Family, Lal Kitab and nature"]];
      for (const [k, t] of sec4) if (rows[k].length) { const nk = rows[k].filter(r => r[1] !== "Optional").length; kinds.push({ t: "h4", x: t, sub: nk + (nk === 1 ? " step" : " steps") }); kinds.push({ t: "table", head, rows: rows[k] }); }
      kinds.push({ t: "list", items: ["Every remedy here is free or costs very little. Never borrow money for a remedy.", "No gemstone, costly puja or yantra is suggested from a report. Those need a personal reading, and are never compulsory.", "A remedy is a support for faith and habit. For health, legal or money problems, also see a doctor, lawyer or CA."] });
      put("r_kinds", "R", "Your steps, by kind", "उपाय के प्रकार", kinds);
      R4rows = rows; R4focus = orderAll;

      // owner, 15 Dec 2026: per planet, what we treat, which steps, which path, how they help, what is left out and why
      const KN2 = { pooja: "Pooja", daan: "Daan", behaviour: "Behaviour", mindset: "Mindset", home: "Home and Vastu", family: "Family" };
      const AXW = { body: "through the body", time: "through how you plan your time", home: "through your home", morning: "through your morning", speech: "through how you speak", money: "through money habits", people: "through people", giving: "through giving", mind: "through the mind", work: "through work" };
      const stepsFor = p => { const out = []; for (const k in rows) for (const r of rows[k]) if (String(r[1]).startsWith(p + ":") || String(r[1]).includes("(" + p + ")") || String(r[1]).includes(p + ")")) out.push([k, r[0]]); return out; };
      const wcards = orderAll.map(p => { const per = PERSONA[p], fl = chartFaults(c, p, given), k = ks[p] || {}, st = stepsFor(p), L = [];
        L.push("**Why it is in your plan:** it is " + joinAnd(why[p]) + ".");
        if (fl.length) L.push("**What we treat:** " + fl.map(([t]) => { const F = per.faults[t]; return F && TERMS[t] ? TERMS[t].name.split(" (")[0].toLowerCase() + " (" + F.effects.join("; ") + ")" : null; }).filter(Boolean).join("; ") + ".");
        else L.push("**What we treat:** nothing is broken in " + p + "; it is in the plan as " + joinAnd(why[p]) + ", so it gets only " + joinAnd([...new Set(st.map(x => KN2[x[0]].replace("Home and Vastu", "Vastu").toLowerCase()))]) + " steps.");
        L.push("**The path:** " + p + " " + touchTxt(p) + ", so its steps reach " + areasOf(p) + ".");
        const short6 = t => { const w = t.replace(/^★ /, "").replace(/^Vastu, [^:]+: /, "").replace(/\.$/, "").split(" "); return "\u201c" + w.slice(0, 6).join(" ").replace(/[,;:]$/, "") + (w.length > 6 ? "\u2026" : "") + "\u201d"; };
        if (st.length) L.push("**Steps we chose** (in full under Your steps, by kind):\n" + Object.entries(st.reduce((m, [kk, t]) => ((m[kk] = m[kk] || []).push(short6(t)), m), {})).map(([kk, ts]) => "\u2022 " + KN2[kk] + ": " + ts.join("; ")).join("\n"));
        const helps = fl.map(([t]) => per.faults[t]).filter(F => F && F.remedies).map(F => "\u2022 Against " + F.effects[0] + ": they work " + joinAnd(Object.keys(F.remedies).map(ax => AXW[ax] || ax).filter((v, i, a) => a.indexOf(v) === i)) + "; your own part is to " + F.your_part + ".");
        const kindsP = [...new Set(st.map(x => KN2[x[0]].toLowerCase()))];
        L.push("**How they help:**" + (helps.length ? "\n" + helps.join("\n") : " the " + joinAnd(kindsP.map(x => x.replace("home and vastu", "Vastu"))) + " steps keep " + p + "'s good side (" + per.gift + ") steady while its time runs."));
        L.push("**What to expect:** " + (fl.length ? "less " + per.faults[fl[0][0]].effects[0] + " and more " + per.gift + ", mostly in " + areasOf(p) + "." : "steadier " + areasOf(p) + ".") + "\n**When it counts most:** " + whenOf(p).replace(/^always \(birth chart\)$/, "all life") + ".");
        const weakish = ["debilitated"].includes(P[p].dignity) || /weak|average/.test(k.word || "") || fl.some(([t]) => t === "weak");
        const out = [];
        if (RB[p] && RB[p].daan && !rows.daan.some(r => String(r[1]).startsWith(p + ":"))) out.push("daan of its items (" + RB[p].daan.charAt(0).toLowerCase() + RB[p].daan.slice(1) + "): " + (weakish ? "giving away a weaker planet's own items can weaken it further" : "not needed; the steps above do the same work for free"));
        const hasPrayer = rows.pooja.some(r => String(r[1]).startsWith(p + ":"));
        out.push("its beeja mantra by count: " + (hasPrayer ? "only with a teacher for pronunciation; the simple prayer in your plan is enough" : "not needed now; " + p + " gets no prayer step in this plan"));
        if (RB[p] && RB[p].seva) out.push("seva (" + RB[p].seva.charAt(0).toLowerCase() + RB[p].seva.slice(1) + "): optional, if you have the time; not needed for the plan");
        L.push("**Also left out for " + p + ":**\n" + out.map(o => "\u2022 " + cap1(o) + ".").join("\n"));
        return { h: pn(p) + " · " + why[p][0], tone: fl.length ? "care" : "mixed", x: L.join("\n") }; });
      const rest = PL.filter(p => !orderAll.includes(p));
      put("r_why", "R", "Why each step: planet by planet", "हर ग्रह का उपाय क्यों", [{ t: "p", x: "For each planet in your plan: why it is there, what we treat, the path its steps take, how they help, what to expect, and which common remedies are left out and why." },
        { t: "p", x: "**Left out for every planet, and why:**\n\u2022 Gemstones: a gem strengthens a planet blindly, good and bad sides alike, and costs money; it needs a personal reading.\n\u2022 Fasting on the planet's day: not needed, and never with a medical condition.\n\u2022 Rudraksha, costly puja, shanti or yantra: they cost money and add nothing over steady steps. Never borrow for a remedy." }, { t: "cards", items: wcards },
        rest.length ? { t: "p", x: "**Planets with no steps of their own now:** " + rest.map(p => p + " (" + (chartFaults(c, p, given).length ? "its marks matter only if they show up in your life; see its card" : "steady, so best left as it is") + ")").join("; ") + "." } : null]);

      // remedy paths (engine/remedy_path.py via engine/connected.py, 21 Dec 2026): goal -> chart -> channel -> steps -> check
      { const RPX = K.connected && K.connected.remedy_paths, mY = s => { const [y, m] = String(s).slice(0, 7).split("-"); return ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][Number(m) - 1] + " " + y; };
        const SEEN_W = new Set(NEW.filter(z => z.ch === "W").flatMap(z => z.blocks).flatMap(b => b.t === "cards" ? b.items.flatMap(i => String(i.x).split(/(?<=[.;:!?])\s+/)) : []).map(z => String(z).toLowerCase().replace(/[^a-z ]/g, "").trim()));
        const nrm = t => String(t).toLowerCase().replace(/[^a-z ]/g, "").trim(), RK = NEW.find(z => z.id === "r_kinds"),
          have = new Set(RK ? RK.blocks.filter(b => b.t === "table").flatMap(b => b.rows.map(r => nrm(r[0]))) : []);
        const stepsOf = x => { const st = (x.steps || []).filter(q => !have.has(nrm(cap1(q.text).replace(/\.?$/, "."))) && ![...have].some(h => h.length > 20 && h.includes(nrm(q.text))));
          return st.length ? "**Steps:**\n" + st.map(q => "\u2022 " + cap1(q.text).replace(/\.?$/, ".") + (q.day ? " (" + q.day + ")" : "")).join("\n") : "**Steps:** the steps for " + x.planet + " are already in your plan above."; };
        const card = (x, grp) => ({ h: pn(x.planet) + ": " + grp + (x.goal ? ", " + x.goal : ""), tag: x.mode === "settle" ? "settle" : x.care_only ? "care" : "build", tone: x.mode === "settle" ? "care" : "good",
          x: [(x.chart || x.lead || "").split(/(?<=[.;:!?])\s+/).filter(z => !have.has(nrm(z)) && !SEEN_W.has(nrm(z)) && !/ is joined by | is retrograde| is combust/.test(z)).join(" "), cap1(x.mechanism || ""), x.why_mode ? cap1(x.why_mode).replace(/\.?$/, ".") : null, stepsOf(x),
            x.window && x.window.to ? "**When:** start now; it matters most until " + mY(x.window.to) + "." : null, x.expect ? "**What to expect:** " + cap1(x.expect).replace(/\.?$/, ".") : null,
            x.check ? "**Check:** " + x.check : null, x.fallback || null].filter(Boolean).join("\n") });
        if (RPX && !RPX.error) { const it = [].concat((RPX.foresee || []).map(x => card(x, "what lies ahead")), (RPX.wealth || []).map(x => card(x, "wealth")), (RPX.health || []).map(x => card(x, "energy and routine")));
          if (it.length) put("r_paths", "R", "Remedy paths: where each step works", "उपाय का रास्ता", [{ t: "p", x: "A remedy path starts from a goal, finds the planet in your chart that carries it, and works through the people that planet and its house stand for. Each path says what to do, when, what to expect, and what to try next if nothing moves in 30 days." },
            { t: "cards", items: it }, { t: "note", kind: "info", x: "Traditional guidance, not a guarantee. The energy and routine path is care only: see a doctor for any concern." }]); } }

      // owner, 15 Dec 2026: preparation guide from now to the end of next year
      { const endY = localToUTC(nY + 1, 1, 1, 0, 0, 5.5), ev = [], lineP = p => { const st = [...new Set(stepsFor(p).map(x => KN2[x[0]]))]; return st.length ? " Lean on " + p + "'s steps." : ""; };
        for (const e of skyEvents(now, endY, ["Jupiter", "Saturn", "Rahu"], [])) { const ts2 = transitSigns(e.ms + 5 * DAY), g = gocharOne(e.p, ts2, moonS), hl = houseFrom(e.sign, c.asc.sign);
          ev.push([e.ms, e.p + " into " + SIGNS[e.sign] + ": your " + ord(hl) + " (" + hk(hl) + ")", (g.good ? T_USE[e.p] : "Watch for " + T_CARE[e.p].charAt(0).toLowerCase() + T_CARE[e.p].slice(1)) + " " + hk(hl) + "." + lineP(e.p)]); }
        if (ad) { for (const q of subPeriods(ad)) if (q.start > now && q.start < endY) ev.push([q.start, "Short period of " + q.lord + " begins (inside " + md.lord + " – " + ad.lord + ")", "It switches on " + areasOf(q.lord) + "." + lineP(q.lord)]);
          if (ad.end < endY) { const nx = subPeriods(md).find(a => a.start >= ad.end - DAY); if (nx) ev.push([nx.start, "Sub-period changes to " + md.lord + " – " + nx.lord, "For about " + Math.round((nx.end - nx.start) / YEAR_MS * 12) + " months " + nx.lord + " leads; it " + touchTxt(nx.lord) + "." + lineP(nx.lord)]); } }
        for (const v of K.years) { const ms = Date.parse(v.from + ":00+05:30"); if (ms > now && ms < endY) ev.push([ms, "New year chart begins (your birthday year)", "The year's focus point falls in its " + ord(v.muntha_house) + " house (" + v.muntha_area + "): " + ({ "effort/caution year": "a year of effort and care there", "growth year": "a year of growth there", "mixed year": "a mixed year there" }[v.muntha_reading] || v.muntha_reading) + "."]); }
        ev.sort((x, y) => x[0] - y[0]);
        const mtN = []; for (let m = 1; m <= 12; m++) mtN.push(toneOf(gochar(midTs(nY, m), moonS, FAST).score));
        const prep = [{ t: "p", x: "**Now, to the end of " + PY + ": close the year.**\n" + (leaveB.length ? "Leave behind:\n" + leaveB.map(x => "\u2022 " + x).join("\n") + "\n" : "") + "Start the step marked ★ now, so it is a habit before " + nY + " begins." },
          { t: "table", head: ["Date", "What changes", "What to do"], rows: ev.map(e => [fmtDate(e[0]), e[1], e[2]]) }];
        { const MU = V5.muhurta || {}, dd = x => x.vara.slice(0, 3) + " " + fmtDate(Date.parse(x.date + "T06:30:00Z")) + (x.window ? ", " + x.window.replace(/\s*\(?([A-Za-z]+)( hour)?\)?$/, "").trim() : ""), L8 = [];
          if (MU.property && MU.property.length) L8.push("**Good dates to buy or register property** (शुभ तिथि, next 60 days): " + MU.property.map(dd).join("; ") + ".");
          // owner, 21 Dec 2026 (connect everything): start dates for the other events a birth chart can plan (engine/connected.py muhurta_dates)
          for (const [ev, x] of Object.entries(MU.starts || {})) { if (ev === "property_purchase" && MU.property && MU.property.length) continue;
            if (x.dates && x.dates.length) L8.push("**Good dates to " + x.en + "** (" + x.hi + ", next " + x.days + " days): " + x.dates.map(dd).join("; ") + ".");
            else if (x.second && x.second.length) L8.push("**To " + x.en + "** (" + x.hi + "): no day in the next " + x.days + " days passes every check; the nearest days that miss only one smaller check are " +
              x.second.map(y => dd(y) + " (weak point: " + ({ chandrabala: "the Moon's sign counted from yours", tarabala: "the star counted from yours", weekday: "the weekday", yoga: "the yoga of the day" }[y.only_issue] || y.only_issue) + ")").join(" and ") + "."); }
          if (inp.profile.debt && MU.repay && MU.repay.length) L8.push("**Good dates to repay a loan or pay extra on it** (ऋण चुकाना): " + MU.repay.map(dd).join("; ") + ".");
          if (inp.profile.debt && MU.loan_avoid && MU.loan_avoid.length) { const byM = {}; MU.loan_avoid.forEach(x => { const d = new Date(Date.parse(x.date + "T06:30:00Z")); (byM[MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear()] = byM[MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear()] || []).push(d.getUTCDate()); });
            L8.push("**Days not to take a new loan** (ऋण न लें, next 60 days): " + Object.entries(byM).map(([m, ds]) => m + ": " + ds.join(", ")).join("; ") + ". Tradition bars Tuesdays, Sankranti, Vriddhi and Vyatipata yoga, rikta tithis, eclipse days and a few stars for borrowing."); }
          if (L8.length) prep.push({ t: "list", items: L8 }, { t: "note", kind: "info", x: "Times are local to where you live. These are traditional good and bad days for planning, not guarantees." }); }
        put("r_prep", "R", "Your preparation guide: " + PY + " to " + nY, "तैयारी", prep); }
    }

    // ---------- marks on each planet card: meaning, how it affects you, what we do, what to expect (owner, 15 Dec 2026) ----------
    if (R4rows) { const KIND = { pooja: "Pooja", daan: "Daan", behaviour: "Behaviour", mindset: "Mindset", home: "Home and Vastu", family: "Family" };
      const ptr = (k, t) => { const w = t.replace(/^★ /, "").replace(/\.$/, "").split(" "); return KIND[k] + " step \u201c" + w.slice(0, 6).join(" ").replace(/[,;:]$/, "") + (w.length > 6 ? "\u2026" : "") + "\u201d"; };
      const findStep = tx => { const key = tx.toLowerCase().replace(/\W+/g, " ").trim().slice(0, 30); for (const k in R4rows) for (const r of R4rows[k]) if (r[0].replace(/^★ /, "").toLowerCase().replace(/\W+/g, " ").trim().startsWith(key)) return ptr(k, r[0]); return null; };
      const defined = {}, A_ = K.astrologer || {}, sleepP = A_.lk_sleeping_planets || [], stepsOfP0 = p => Object.values(R4rows).flat().filter(r => String(r[1]).startsWith(p + ":"));
      const tm = (key, p) => { const T = TERMS[key]; if (defined[key]) return { term: T.name, means: "as on " + defined[key] + "'s card." }; defined[key] = p; return { term: T.name, means: cap1(T.means) + " (" + T.src + ")." }; };
      const dates = p => { const d = [md && md.lord === p ? "your mahadasha now, to " + fmtMonth(md.end) : null, ad && ad.lord === p ? "your sub-period now, to " + fmtDate(ad.end) : null].filter(Boolean); return d.length ? " Most of all in " + joinAnd(d) + "." : ""; };
      PL.forEach((p, i) => { const card = pcards[i], pl = P[p], per = PERSONA[p] || {}, k = ks[p] || { why: [] }, why = (k.why || []).join("; "), mk = [];
        const gd = [], good = (key, fact) => gd.push([tm(key, p), fact]);
        if (["exalted"].includes(pl.dignity)) good("exalted", p + " is exalted in " + SIGNS[pl.sign]);
        if (["own", "moolatrikona"].includes(pl.dignity)) good("own", p + " is in its own sign, " + SIGNS[pl.sign]);
        if (pl.vargottama) good("vargottama", p + " is in " + SIGNS[pl.sign] + " in both charts");
        if (/pushkara/i.test(why)) good("pushkara", p + " sits on a pushkara degree");
        if (/good planets on both sides/i.test(why)) good("shubha_kartari", p + " has good planets on both sides");
        if (LK_PAKKA[p] && LK_PAKKA[p].includes(pl.house)) good("pakka_ghar", p + " sits in its pakka ghar, your " + ord(pl.house) + " house");
        for (const [t, fact] of chartFaults(c, p, given)) { const F = per.faults && per.faults[t]; if (!F || !TERMS[t]) continue;
          const steps = Object.values(F.remedies).concat([F.your_part]).map(findStep).filter((v, j, a) => v && a.indexOf(v) === j);
          mk.push(Object.assign(tm(t, p), { affects: cap1(fact) + ". Picture it as " + F.means + ". It can show as " + joinAnd(F.effects) + ".",
            act: steps.length ? "In your Remedies: " + steps.join("; ") + "." : "Only if this shows up in your life (" + p + " is not one of the planets your main plan works on now): " + F.your_part + ".",
            expect: steps.length ? "Kept up, these steps answer this mark: less " + F.effects[0] + ", more " + per.gift + "." + dates(p) : "If you take the step up, tradition reads it as less " + F.effects[0] + " and more " + per.gift + "." }));
          if (t === "debilitated" && /neecha bhanga/i.test(why)) mk.push(Object.assign(tm("neecha_bhanga", p), { affects: p + "'s fall is cancelled in your chart, so the struggle above eases with time and effort.", act: "Nothing extra: the steps for its fall above are enough.", expect: "A slow rise in " + areasOf(p) + " where it first felt weak." })); }
        if (gd.length) mk.unshift({ term: gd.map(g => g[0].term).join(" · "), means: gd.map(g => g[0].term.replace(/ \(.*\)$/, "") + ": " + g[0].means.replace(/^as on/, "as on")).join(" "), affects: cap1(joinAnd(gd.map((g, j) => j ? g[1].replace(p + " ", "") : g[1]))) + ", so " + per.gift + " come more easily through your " + areasOf(p) + ".", act: "This mark needs no repair. Lean on " + p + "'s areas (" + areasOf(p) + ") when you need support.", expect: "Steady support for " + areasOf(p) + "." + dates(p) });
        if (/hemmed in by hard planets/i.test(why)) mk.push(Object.assign(tm("papa_kartari", p), { affects: p + " is squeezed between hard planets, so its areas (" + areasOf(p) + ") feel pressed from two sides.", act: (stepsOfP0(p).length ? "No step of its own; " + p + "'s other steps in Remedies cover it." : "No step of its own; just watch " + areasOf(p) + " when " + p + "'s periods run."), expect: (stepsOfP0(p).length ? "The pressure eases as " + p + "'s other marks are worked on." : "The squeeze stays mild if you keep an eye on those areas.") }));
        if (sleepP.includes(p)) { const fr = (FREE_REMEDY[p] || "").split(".")[0], wk = Object.keys(R4rows).find(k2 => R4rows[k2].some(r => r[0].includes("step of " + p) || (fr && r[0].includes(fr)))), w = wk ? R4rows[wk].find(r => r[0].includes("step of " + p) || (fr && r[0].includes(fr))) : null; mk.push(Object.assign(tm("sleeping", p), { affects: p + " gives little on its own until woken.", act: w ? "In your Remedies: " + ptr(wk, w[0]) + "." : fr && firstStep && firstStep.includes(fr) ? "It is your first step, at the start of Remedies." : "Optional, outside your main plan, Lal Kitab's wake-up step: " + (FREE_REMEDY[p] || "").replace(/\.$/, "") + ".", expect: "Lal Kitab reads a woken planet as starting to give its results." })); }
        if (mk.length) card.marks = mk; }); }

    // ---------- W (built after the remedies, so each points to its steps): yogas and numbers, explained in full (owner, 15 Dec 2026) ----------
    const stepsOfP = p => { const KN = { pooja: "Pooja", daan: "Daan", behaviour: "Behaviour", mindset: "Mindset", home: "Home and Vastu", family: "Family" }, out = [];
      if (R4rows) for (const k in R4rows) if (R4rows[k].some(r => String(r[1]).startsWith(p + ":"))) out.push(KN[k]); return out; };
    const winsOf = (mem, n) => { const out = [], lim = now + 30 * YEAR_MS, fmtW = (a, b) => fmtMonth(Math.max(a, now)) + " to " + fmtMonth(b) + (a <= now ? " (now)" : "");
      for (const Mx of c.dashas) { if (Mx.end <= now || Mx.start > lim) continue;
        if (mem.includes(Mx.lord)) { const pair = subPeriods(Mx).filter(a => a.end > now && a.start < lim && a.lord !== Mx.lord && mem.includes(a.lord));
          out.push({ t: Mx.lord + " mahadasha, " + fmtW(Mx.start, Mx.end) + (pair.length ? ", strongest in its " + pair.map(a => a.lord + " sub-period (" + fmtW(a.start, a.end) + ")").join(" and ") : ""), s: Mx.start }); continue; }
        for (const a of subPeriods(Mx)) if (a.end > now && a.start < lim && mem.includes(a.lord)) out.push({ t: Mx.lord + " – " + a.lord + ", " + fmtW(a.start, a.end), s: a.start }); }
      return out.sort((x, y) => x.s - y.s).slice(0, n || 4).map(w => w.t); };
    const plainWhy = w => String(w).replace(/\[|\]|'/g, "").replace(/\(kendra lord\)/g, "(lord of an angle house)").replace(/\(kona lord\)/g, "(lord of a trine house)").replace(/\bin kendra\b/g, "in an angle house (1st, 4th, 7th or 10th)").replace(/\bkendra\b/g, "angle house (1st, 4th, 7th or 10th)")
      .replace(/\bkona\b/g, "trine house (1st, 5th or 9th)").replace(/by mutual_aspect|by mutual aspect|joined by mutual aspect/g, "looking at each other").replace(/joined by conjunction|by conjunction/g, "sitting together").replace(/own\/exalted/g, "own or exalted")
      .replace(/in house (\d+)/g, (m, h) => "in your " + ord(+h) + " house").replace(/ from Moon/g, " from your Moon").replace(/ from Sun/g, " from your Sun").replace(/_/g, " ");
    const LVL = { strong: "Strong: clear results in its windows.", moderate: "Moderate: visible results in its windows, with your effort.", mild: "Mild: a small push in its windows; do not build plans on it alone.", pattern: "A pattern of the whole chart: a steady background tendency, all life." };
    if (K.yogas) { const ys = K.yogas.filter(y => y.level !== "cancelled" && !/mangal|manglik|neecha bhanga/i.test(y.name));
      const items = ys.map(y => { const mem = (y.members || []).filter(m => PL.includes(m)), hard = y.kind === "hard", pat = y.level === "pattern" || y.level === "popular";
        const where = mem.map(m => m + " in your " + ord(P[m].house) + " house (" + hk(P[m].house) + ")");
        const w = pat ? [] : winsOf(mem), st = [...new Set(mem.flatMap(stepsOfP))];
        return { h: y.name.replace(/ \(.*\)$/, "") + (y.hi && /[^\x00-\x7f]/.test(y.hi) ? " (" + y.hi.replace(/ \(.*\)$/, "") + ")" : "") + " · " + ({ strong: "strong", moderate: "moderate", mild: "mild", pattern: "pattern", popular: "popular" }[y.level] || y.level), tone: hard ? "care" : y.level === "strong" ? "good" : "mixed",
          x: ["**How it forms:** " + cap1(plainWhy(y.why)) + ".", where.length ? "**In your chart:** " + joinAnd(where) + "." : null, "**What it gives you:** " + cap1(y.meaning.replace(/; it shows mostly in the periods of its planets/, "")) + ".",
            "**How strong:** " + (LVL[y.level] || cap1(y.level) + "."), w.length ? "**When it works:** " + w.join("; ") + "." : pat ? null : "**When it works:** in the periods of " + joinAnd(mem) + ", none of which runs in the next 30 years.",
            "**What we do:** " + (hard ? (st.length ? "the steps for " + joinAnd(mem) + " in Remedies (" + st.join(", ") + ") work on it." : "nothing special; watch its areas in its windows.") : "nothing to repair. " + (w.length ? "Use its windows for what it gives: " + y.meaning.split(/[;:]/)[0].trim() + "." : "Lean on it; it is part of how you are made.")),
            "**What to expect:** " + (hard ? "the pressure eases as those steps are kept." : y.level === "strong" ? "clear, lasting results in the windows above." : y.level === "moderate" ? "results you can see in the windows above, in step with your effort." : y.level === "mild" ? "a modest lift in the windows above." : "a steady background help, not an event.")].filter(Boolean).join("\n") }; });
      put("w_yogas", "W", "Yogas and patterns", "योग", [{ t: "p", x: "A yoga is a special combination of planets that the texts read as a gift or a pressure. Each card says how it forms, where it sits in your chart, what it gives, how strong it is, when it works and what we do about it." }, { t: "cards", items }]); }
    if (inp.date && mul && bhag && typeof loShu === "function") { const [Y0, M0, D0] = inp.date, nb = [], pm = n => NUM_PLANET[n], inFocus = p => R4focus.includes(p);
      const chainN = (n, label, means, extra) => { const p = pm(n), st = stepsOfP(p);
        return { h: label + " " + n + " · " + pn(p), tone: "", x: ["**Means:** " + means, "**In you:** " + cap1(NUM_NATURE[n]) + ".", "**How it affects you:** its planet, " + p + ", " + touchTxt(p) + ", so this nature shows most in " + areasOf(p) + ".", extra || null,
          "**What we do:** " + (inFocus(p) && st.length ? p + " is one of your plan's planets; its steps are in Remedies (" + st.join(", ") + "), so the number needs nothing extra." : "nothing to add; read it as your nature, not something to increase."),
          "**What to expect:** " + (inFocus(p) && st.length ? "the same nature, with its rough edges kept in check by those steps." : "no change needed; knowing it helps you use it.")].filter(Boolean).join("\n") }; };
      const rel = numRel(mul, bhag), REL = { same: "Both numbers belong to the same planet, so its nature shows strongly.", friend: "Your two numbers are friendly, so your nature and your direction support each other.", neutral: "Your two numbers are neutral to each other; each works in its own lane.", enemy: "Your two numbers pull in different directions; give your nature room while you follow your direction." };
      const cards = [chainN(mul, "Birth number (mulank)", "the number of the day you were born (" + (D0 > 9 ? D0 + " reduces to " + mul : "the " + ord(D0)) + "). It shows your natural style, the way you act on first impulse."),
        chainN(bhag, "Destiny number (bhagyank)", "the total of your full date of birth (" + D0 + "-" + M0 + "-" + Y0 + " reduces to " + bhag + "). It shows the direction life pushes you in.", "**With your birth number:** " + REL[rel])];
      const RELW = { friend: "friendly", enemy: "opposed", neutral: "neutral", same: "the same" };
      const nmTot = inp.name ? chaldean(inp.name) : 0, nmN = nmTot ? red9(nmTot) : null;
      if (nmN) { const a = numRel(nmN, mul), b = numRel(nmN, bhag), both = a === "enemy" && b === "enemy", fit = ["friend", "same"].includes(a) || ["friend", "same"].includes(b);
        const alt = both ? spellings(inp.name).map(x => [x, chaldean(x)]).filter(([, t]) => !HARD_COMPOUND.has(t) && ["friend", "same"].includes(numRel(red9(t), mul))).slice(0, 2) : [];
        cards.push({ h: "Name number " + nmN + " · " + pn(pm(nmN)), tone: "", x: ["**Means:** the letters of the name \"" + inp.name + "\" add up to " + nmTot + ", which reduces to " + nmN + ". The name you are called by colours how people meet you.",
          COMPOUND[nmTot] ? "**The full total " + nmTot + "** is popularly read as " + COMPOUND[nmTot] + "." : null, "**How it affects you:** numerology reads some number pairs as friendly and some as opposed. With your birth number it is " + RELW[a] + ", with your destiny number " + RELW[b] + (fit ? ", so the name supports you." : both ? ", so it pulls against both." : ", so it is workable."),
          "**What we do:** " + (both ? (alt.length ? "if you like, use a spelling that sounds the same on social media or a visiting card: " + alt.map(([x, t]) + " (" + t + ")").join(" or ") + "." : "no simple same-sounding spelling helps, so keep your name.") : "no change needed.") + " Never change legal documents for numerology.",
          "**What to expect:** " + (both && alt.length ? "an easier first impression over time, if you adopt it." : both ? "the pull shows mostly in first impressions and new dealings, so give new people and deals a little more time." : "nothing to fix here.")].filter(Boolean).join("\n") }); }
      nb.push({ t: "cards", items: cards });
      const L = L0 || loShu(D0, M0, Y0, mul, bhag), loR = R4rows ? R4rows.behaviour.filter(r => r[1] === "Lo Shu") : [];
      nb.push({ t: "p", x: "**Your Lo Shu grid.** The digits of your birth date placed in a 3×3 square, with your birth and destiny numbers added. Each number stands for a quality; a dash means it is missing." },
        { t: "table", head: ["Left", "Centre", "Right"], rows: LOSHU.map(r => r.map(n => L.count[n] ? String(n).repeat(L.count[n]) : "–")) });
      const lo = [];
      const pres = [1, 2, 3, 4, 5, 6, 7, 8, 9].filter(n => L.count[n]);
      if (pres.length) lo.push("**Present, so these come naturally:** " + pres.map(n => n + " (" + LOSHU_AREA[n] + ")" + (L.count[n] >= 3 ? ", which appears " + L.count[n] + " times, so it is very strong; keep it from running to excess" : "")).join("; ") + ".");
      if (L.full.length) lo.push("**Complete lines (a strength):** " + L.full.map(x => x[1]).join("; ") + ".");
      for (const n of L.missing) { const r = loR.find(z => z[0].includes("missing " + n + ")")); lo.push("**" + n + " missing (" + LOSHU_AREA[n] + "):** this quality does not come on its own, so it needs practice. What we do: " + (r ? "the Behaviour step “" + r[0].split(" ").slice(0, 6).join(" ") + "…” in Remedies." : LOSHU_HABIT[n] + ".") + " What to expect: the quality grows with the habit, usually within a few months."); }
      if (L.empty.length) lo.push("**Empty lines** (a full row, column or diagonal of the grid with no number in it): " + L.empty.map(x => x[1]).join("; ") + ". The habits for the missing numbers fill them.");
      { const NV = V5.numbers || {}, has = ns => L.full.concat(L.empty).some(x => x[0].slice().sort().join() === ns.slice().sort().join());
        (NV.planes_complete || []).filter(z => !has(z.numbers) && z.numbers.every(n => L.count[n])).forEach(z => lo.push("**" + z.plane + "** is complete: " + z.meaning + "."));
        const bc = NV.birth_day_compound; if (bc && bc.meaning && D0 >= 10 && !(nmTot === bc.number)) lo.push("**Your birth day " + D0 + " as a compound number** is popularly read as " + bc.meaning.replace(/\.$/, "").replace(/^./, ch => ch.toLowerCase()) + ".");
        const pz = NV.personal; if (pz && pz.personal_year === personalYear(D0, M0, inp.nowY) && pz.personal_month === personalMonth(pz.personal_year, inp.nowM)) lo.push("**This month, " + MONTHS[inp.nowM - 1] + " " + inp.nowY + ",** is personal month " + pz.personal_month + ", a month of " + PNUM_TXT[pz.personal_month] + "."); }
      nb.push({ t: "list", items: lo });
      const PYm = inp.nowY, pyA = personalYear(D0, M0, PYm), pyB = personalYear(D0, M0, PYm + 1), mts = [];
      for (let m = 1; m <= 12; m++) { const n = personalMonth(pyB, m); mts.push(MONTHS[m - 1] + ": " + PNUM_TXT[n]); }
      nb.push({ t: "p", x: "**Your personal years.** Numerology counts the calendar year, January to December." + "\n**" + PYm + ": personal year " + pyA + "**, a year of " + PNUM_TXT[pyA] + "." + "\n**" + (PYm + 1) + ": personal year " + pyB + "**, a year of " + PNUM_TXT[pyB] + ". Where it and the planets differ, the planets' month comes first." },
        { t: "p", x: "**Personal months of " + (PYm + 1) + "** (themes, not events):\n" + mts.join("\n") });
      if (old.basics) { nb.push({ t: "p", x: "**Your favourable basics.** Your ruling planet is your lagna lord; its day, colours and direction are the popular favourable basics. Use them if you like; nothing in your plan depends on them." }); nb.push(...old.basics.blocks.filter(b => b.t === "kv")); }
      nb.push({ t: "p", x: "**Left out:** crystals, feng-shui items and paid number changes. They cost money and add nothing the free habits above do not." });
      put("w_numbers", "W", "Your numbers", "अंक ज्योतिष", nb); }

    // ---------- X. CALCULATIONS ----------
    if (old.identity) put("x_birth", "X", "Birth details", "जन्म परिचय", old.identity.blocks.filter(b => b.t === "kv").map(b => ({ t: "kv", rows: b.rows.filter(r => /^(Birth-time|You told)/.test(r[0])) })));
    if (old.astro) { const SB_MIN = { Sun: 6.5, Moon: 6, Mars: 5, Mercury: 7, Jupiter: 6.5, Venus: 5.5, Saturn: 5 }, sr = (K.astrologer || {}).shadbala_rupas || {};
      const above = Object.keys(SB_MIN).filter(p => sr[p] >= SB_MIN[p]), below = Object.keys(SB_MIN).filter(p => sr[p] !== undefined && sr[p] < SB_MIN[p]);
      const CALC_DEF = { "Shadbala (rupas)": "Six-fold strength from position, direction, time, motion, nature and sight (BPHS 27). Each planet has its own minimum: Sun 6.5, Moon 6, Mars 5, Mercury 7, Jupiter 6.5, Venus 5.5, Saturn 5. In your chart " + (above.length ? joinAnd(above) + " reach their minimum" : "no planet reaches its minimum") + (below.length ? "; " + joinAnd(below) + " fall short, so they give less on their own." : "."),
        "Vimshopaka (of 20)": "Strength out of 20 across the divisional charts (BPHS 7); the higher, the more reliably a planet gives its results.",
        "Ishta minus kashta": "The share of good results (ishta) against hard results (kashta) a planet gives (BPHS 30). A plus figure leans to good results, a minus figure to hard ones.",
        "Jaimini": "The atmakaraka (planet with the highest degree) is the soul's main lesson; the karakamsa is its navamsa sign; the arudha lagna is how the world sees you; the upapada is the point read for marriage; chara dasha is Jaimini's sign-based period (Jaimini Sutras).",
        "Badhaka lord": "The planet of obstruction for your lagna (BPHS); matters it rules can meet blocks, most in its periods.",
        "House strength (bhava bala)": "The strength of each house (BPHS 27); a strong house gives its matters more easily, a weak one needs effort.",
        "Deeptadi states": "The nine moods of a planet from its sign and condition (Phaladeepika 4): Deepta bright, Swastha comfortable, Mudita happy, Shanta calm, Shakta capable, Peedita pressed, Deena low, Vikala crippled, Khala troubled. The mood colours how the planet gives its results.",
        "Rays (rashmi)": "The total rays of the planets (BPHS 'rashmi'); more rays read as more comfort and standing in life.",
        "Abda and masa lords": "The lords of your birth year and birth month, part of a planet's time strength (BPHS 27).",
        "Conditional dashas that apply": "Other period systems that apply only to charts meeting their entry rule (BPHS 46); read alongside the main Vimshottari dasha.",
        "Kalachakra dasha": "A sign-based period system counted from the birth star's quarter (BPHS 46).", "Narayana dasha": "A sign-based period system, read for events (Jaimini Sutras).",
        "Lal Kitab sleeping planets": "Planets whose sight falls on an empty house; tradition says they give little until woken (their wake-up steps are on the planet cards).",
        "Gulika": "A sensitive point ruled by Saturn (BPHS 3); its house is a place of hidden delay.", "Birth panchang yogas": "Special combinations of weekday, tithi and nakshatra on your birth day (Muhurta texts).",
        "Special lagnas": "Extra rising points: the bhava lagna for self, the hora lagna for wealth and the ghati lagna for power (BPHS 5).", "Ashtottari dasha": "A 108-year period system used for some charts (BPHS 46).",
        "SAV, houses 9-12": "The total point score of a house (BPHS 66); 28 or more is strong, under 25 is thin.", "Good solar months to start": "Months when the Sun moves through these signs are better for new starts in your chart (transit rule from your Moon sign).",
        "Next planet to mature (popular)": "The popular age at which a planet is said to give its full results; a popular belief, not a classical rule.", "Yogas formed but cancelled": "Combinations that form but are undone by another rule, so they do not work.", "Jaimini karaka notes": "Notes on Jaimini's significators (Jaimini Sutras)." };
      // v5 astrologer data: reduced ashtakavarga, year-chart extras, Jaimini sign votes, KP reader differences, variants, sensitive birth conditions
      const AX = [], num = o => Object.entries(o || {}).map(([k, v]) => k + " " + v).join(", "), TA = V5.tajika_astro;
      if (V5.av_reduced) { AX.push(["Reduced ashtakavarga (trikona and ekadhipatya shodhana)", "planet totals " + num(V5.av_reduced.reduced_total) + "; reduced SAV, houses 1 to 12: " + V5.av_reduced.reduced_sav.join(", ")]);
        AX.push(["Shodhya pinda", num(V5.av_reduced.shodhya_pinda) + ". Data for transit and longevity work; not read as a forecast"]); }
      if (TA) { AX.push(["Tri-pataki chakra (year chart " + TA.year + ")", "year lagna " + TA.tripataki.year_lagna + "; malefics in vedha " + (TA.tripataki.malefic_vedha.join(", ") || "none") + "; benefics in vedha " + (TA.tripataki.benefic_vedha.join(", ") || "none") + "; tone: " + TA.tripataki.tone]);
        AX.push(["Pancha-vargiya bala (year chart " + TA.year + ", of 20)", num(TA.pancha_vargiya) + "; year lord by this bala " + TA.year_lord_by_bala + (TA.year_lord_engine && TA.year_lord_engine !== TA.year_lord_by_bala ? " (engine's choice " + TA.year_lord_engine + ")" : " (same as the engine's choice)")]);
        AX.push(["Patyayini dasha (year chart " + TA.year + ")", TA.patyayini.map(x => x[0] + " to " + x[2]).join("; ")]); }
      if (V5.jaimini_votes && Object.keys(V5.jaimini_votes).length) AX.push(["Jaimini sign votes now (Chara, Narayana)", Object.entries(V5.jaimini_votes).map(([n, x]) => n.replace(/ \(Jaimini\)/, "") + " " + x.sign + " (" + ord(x.house) + ") to " + x.end + ", sign quality " + x.quality + (x.votes.length ? ", votes " + x.votes.map(v => v[0].replace(/_/g, " ") + " " + (v[1] > 0 ? "+" : "") + v[1]).join(", ") : ", no strong area vote")).join("; ")]);
      if (V5.kp_fallback && V5.kp_fallback.length) AX.push(["KP: where the Readers' house groups differ", V5.kp_fallback.map(x => x.event.replace(/_/g, " ") + ": engine '" + x.engine + "', Readers '" + x.reader + "'").join("; ")]);
      if (V5.variants && V5.variants.length) AX.push(["Text variants that apply to this chart", V5.variants.map(x => x.id.replace(/_/g, " ") + ": engine uses " + x.primary.charAt(0).toLowerCase() + x.primary.slice(1) + "; fallback " + x.fallback.charAt(0).toLowerCase() + x.fallback.slice(1)).join("; ")]);
      const shS = (V5.shanti || []).filter(x => x.sensitive);
      if (shS.length) AX.push(["Birth conditions (shanti), for the astrologer to word gently", shS.map(x => x.condition + (x.free.length ? ": " + x.free.join(" ") : "")).join("; ")]);
      { const LO = (K.connected && K.connected.lore) || null;
        if (LO) { if (LO.upagraha_verses && LO.upagraha_verses.length) AX.push(["Upagrahas in houses (BPHS 25)", LO.upagraha_verses.map(u => u.lines.map(l => l.text).join(" ") + " (" + u.refs.join(", ") + ")").join(" ") + " Weigh with the depositor (BPHS 25.86-87)"]);
          if (LO.chara_karakas_8) AX.push(["Eight chara karakas (BPHS 32, variant)", LO.chara_karakas_8.karakas.map(k => k.karaka + " " + k.planet).join(", ") + (LO.chara_karakas_8.ties.length ? "; ties " + LO.chara_karakas_8.ties.map(t => t.join("=")).join(", ") : "")]);
          if (LO.bk_second_reading) { const BK = LO.bk_second_reading;   // PR 14 second reading, kept beside the engine's own
            AX.push(["Bhava Kutuhalam states (second reading, 11.3-4 and 17.1-2)", Object.keys(BK.shayanadi_bk).map(p => p + " " + BK.shayanadi_bk[p] + (BK.shayanadi_engine[p] ? " (engine: " + BK.shayanadi_engine[p].replace(/ \(.*\)$/, "") + ")" : "") + (BK.garvitadi_bk[p] && BK.garvitadi_bk[p].length ? ", " + BK.garvitadi_bk[p].join("/") : "")).join("; ") + (BK.rules_holding.length ? ". Verses that hold: " + BK.rules_holding.join(", ") : "") + ". Second reading only; the engine's BPHS reading is not replaced"]); }
          { const PA = K.coded && K.coded.paths && K.coded.paths.axes, SN = { parashari: "Parashari", nadi: "Nadi", jaimini: "Jaimini", lal_kitab: "Lal Kitab", nakshatra: "Birth star", modern: "Modern", engine: "Engine" };
            if (PA) AX.push(["Each school read on its own, then weighed (paths 1)", Object.entries(PA).filter(([, x]) => x.combined).map(([ax, x]) => ax + ": " + (x.combined.lean === "0" ? "no clear lean" : x.combined.lean) + " (" + x.combined.score + (x.combined.firm ? ", firm" : "") + "; " +
              Object.entries(x.paths).map(([sc, y]) => SN[sc] + " " + (y.lean || "?")).join(", ") + ")").join("; ") + ". Each school is compared with its own reading of 300 random charts; weights Parashari 1, Nadi and Jaimini 0.8, Lal Kitab and birth star 0.7, modern 0.6, under 5 rules counts less"]); }
          if (LO.navatara) AX.push(["Navatara from the birth star", LO.navatara.rows.map(r => r.tara + (r.good ? " (good)" : "") + ": " + r.nakshatras.join(", ")).join("; ")]);
          if (LO.special_stars) AX.push(["Special stars (Phaladeepika 26)", LO.special_stars.rows.map(r => r.name + " " + r.nakshatra + " (" + r.matter + ")").join("; ")]);
          if (LO.dasha_lord_tara) AX.push(["Dasha lord's tara (modern, tier C)", LO.dasha_lord_tara.md_lord + " main period: " + LO.dasha_lord_tara.tara + (LO.dasha_lord_tara.good ? " (good)" : " (not a good tara)")]);
          if (LO.d9_seventh && Object.keys(LO.d9_seventh.traits).length) AX.push(["D9 7th house planets (single teacher, tier C)", Object.entries(LO.d9_seventh.traits).map(([p, t]) => p + ": " + t).join("; ") + ". Traits only, never a verdict"]);
          if (LO.paya) AX.push(["Janma paya (panchang practice, tier C)", LO.paya.paya + ": " + LO.paya.reading]);
          if (LO.sav_trikona) AX.push(["SAV by trikona (modern, tier C)", Object.entries(LO.sav_trikona.totals).map(([k, v]) => k + " " + v).join(", ") + "; lead " + LO.sav_trikona.lead + (LO.sav_wealth_balance ? "; wealth balance (2+11-12) " + LO.sav_wealth_balance.value : "") + (LO.sav_income_house ? "; highest-SAV house " + LO.sav_income_house.highest_sav_house : "")]); } }
      if (V5.saturn_pinda) AX.push(["Saturn's pindas (Sade Sati load data)", "rashi " + V5.saturn_pinda.rashi_pinda + ", graha " + V5.saturn_pinda.graha_pinda + ", shodhya " + V5.saturn_pinda.shodhya_pinda]);
      put("x_astro", "X", old.astro.title, old.astro.hi, old.astro.blocks.map(b => b.t === "kv" ? Object.assign({}, b, { rows: b.rows.map(r => CALC_DEF[r[0]] ? [r[0], r[1] + ". " + CALC_DEF[r[0]]] : r) }) : b).concat(AX.length ? [{ t: "kv", rows: AX }] : [])); }
    if (old.about) put("x_about", "H", old.about.title, old.about.hi, old.about.blocks);
    const ORDV4 = ["W", "N", "P", "Y", "T", "A", "L", "R", "X", "H"];
    NEW.forEach((s, i) => { s.ord = ORDV4.indexOf(s.ch) * 100 + i; S.push(s); });
    Object.assign(CHAPTER_LEAD, { W: "Everything about you from the chart, in one place.", N: "The period you are in and this month.", P: "The year gone by, to check the chart against your life.", T: "The crux of next year, after the detail.", Y: "Next year, transit by transit and month by month.", A: "Each part of life: the birth promise, next year and the coming periods.", L: "The big periods of your life from next year on.", R: "Each remedy once, sorted by kind, with the planet and houses it works through.", X: "Data only, no readings.", H: "" });
    R.chapters = { W: ["Who you are", "आपकी पहचान"], N: ["Where you are now", "अभी का समय"], P: ["How " + PY + " went", PY + " कैसा रहा"], T: [nY + ": the takeaways", "सार"], Y: [nY + " in detail", "वार्षिक फल"], A: ["Area by area", "जीवन के क्षेत्र"], L: ["Life beyond " + nY, "आगे का जीवन"], R: ["Remedies", "उपाय"], X: ["Calculations", "गणना"], H: ["About this report", "रिपोर्ट के बारे में"] };
    S.sort((a, b) => a.ord - b.ord);
    // print: every chapter opens on a new page (owner, 14 Dec 2026); the first one follows the cover
    S.forEach((s, i) => { if (i > 0) s.newPage = true; });   // owner, 15 Dec 2026: every sub-section (1.1, 1.2...) on a new page too
    const said = new Map(); let secNow = ""; const keyOf = t => t.replace(/\*\*/g, "").toLowerCase().replace(/[^a-z ]/g, "").replace(/\s+/g, " ").trim();
    const once = str => typeof str === "string" && str.includes("\n") ? str.split("\n").map(once1).filter(l => l && l.trim()).join("\n") : once1(str);
    const once1 = str => { if (typeof str !== "string") return str; const out = []; let cut = false;
      for (const sen of str.split(/(?<=[.;:!?]\**)\s+/)) { const k = keyOf(sen); if (k.split(" ").length >= 7) { if (said.has(k) && said.get(k) !== secNow) { cut = true; continue; } if (!said.has(k)) said.set(k, secNow); } out.push(sen); }
      while (cut && out.length && /:$/.test(out[out.length - 1])) out.pop();
      return out.join(" ").replace(/;$/, ".").replace(/;\s+(?=[A-Z])/g, ". "); };
    for (const s of S) for (const b of s.blocks) {
      secNow = s.id; if (b.t === "note") continue;
      if (b.t === "p" || b.t === "callout") b.x = once(b.x);
      else if (b.t === "cards") b.items.forEach(it => { it.x = once(it.x); });
      else if (b.t === "list") b.items = b.items.map(once);
      else if (b.t === "tones") b.items.forEach(it => { it.line = once(it.line); if (it.tip) it.tip = once(it.tip); });
      else if (b.t === "table") b.rows = b.rows.map(r => r.map((cell, i) => i === 0 ? cell : (once(cell) || "As above.")));
    }
    // owner, 15 Dec 2026: no source or method names in the client's file (books, Lal Kitab, Shadbala...); the rule ids stay in the engine
    const SRCW = "BPHS|Phaladeepika|Saravali|Jataka Parijata|Surya Siddhanta|Tajika Neelakanthi|Neelakanthi|Brihat Samhita|Mansagari|Vanshidhar|Jaimini Sutras|Muhurta texts|remedy rulebook|Cheiro|Swiss Ephemeris|Lahiri|Lal Kitab 1952";
    const SRC = new RegExp("\\b(" + SRCW + ")\\b"), SRCP = new RegExp("^\\s*(?:" + SRCW + ")[^:]*:\\s*");
    const unsrc = str => { if (typeof str !== "string") return str; let t = str
      .replace(/not in BPHS/g, "not in the classical texts").replace(/the BPHS meanings/g, "the classical meanings").replace(/\(kartari\)/g, "")
      .replace(/checked against the Swiss Ephemeris \(Lahiri ayanamsa\)/g, "checked against a standard astronomical reference");
      for (let k = 0; k < 2; k++) t = t.replace(/\s*\(([^()]*)\)/g, (m, inner) => { if (!SRC.test(inner)) return m; const parts = inner.split(/;\s*/).map(x => x.replace(SRCP, "")).filter(x => x.trim() && !SRC.test(x) && !/^\s*[\d.,\s-]+$/.test(x)); return parts.length ? " (" + parts.join("; ") + ")" : ""; });
      t = t.replace(/Lal Kitab reads \w+ in the \d+\w\w house as: /g, "Also read as: ").replace(/\(Lal Kitab ties them to (\w+)\)/g, "(tradition ties them to $1)")
        .replace(/Lal Kitab (\w+) rin \(([^)]*)\)/g, "$1 rin ($2)").replace(/\s*\(Lal Kitab practice\)/g, "").replace(/Lal Kitab: your/g, "Your").replace(/ \(Lal Kitab\)/g, "")
        .replace(/Pakka ghar\b(?! \()/g, "Pakka ghar (permanent house)").replace(/Family, Lal Kitab and nature/g, "Family and nature")
        .replace(/Lal Kitab's own cycle is in/g, "A second 35-year life cycle runs in").replace(/Lal Kitab's wake-up step/g, "the traditional wake-up step").replace(/Lal Kitab sleeping planets/g, "Sleeping planets")
        .replace(/Lal Kitab/g, "tradition").replace(/\bTajika varshaphal\b/g, "varshaphal").replace(/Tajika yogas/g, "Year-chart links").replace(/\bTajika\b ?/g, "")
        .replace(/Ashtakavarga gives it (\d) of 8 points here/g, "Its point score here is $1 of 8").replace(/your Ashtakavarga points/g, "your point scores")
        .replace(/Chaldean total (\d+)\. The Pythagorean system gives (\d) for the same name\. The two systems often disagree/g, "Letter total $1. Another letter system gives $2 for the same name. The two often disagree")
        .replace(/A second dasha system, \*\*Yogini dasha\*\*,/g, "A second period system").replace(/A second dasha system, Yogini dasha,/g, "A second period system").replace(/Jaimini's child indicator/g, "A second child indicator")
        .replace(/\bShadbala\b/g, "Strength score").replace(/^tradition/, "Tradition").replace(/([.:]\s+)tradition/g, "$1Tradition");
      return t.split("\n").map(line => line.split(/(?<=[.!?]) +(?=[A-Z*])/).filter(sen => !SRC.test(sen)).join(" ").replace(/ +([.,;:])/g, "$1").replace(/\( *\)/g, "")).filter(l => l.trim()).join("\n"); };
    const CALC_LABEL = { "Shadbala (rupas)": "Planet strength score", "Vimshopaka (of 20)": "Strength across divisional charts (of 20)", "Ishta minus kashta": "Good minus hard results", Jaimini: "Soul planet and image points",
      "Deeptadi states": "Planet moods", "Rays (rashmi)": "Rays", "Abda and masa lords": "Year and month lords", "Conditional dashas that apply": "Other period systems that apply", "Kalachakra dasha": "Sign-based period (birth-star count)",
      "Narayana dasha": "Sign-based period (events)", "Ashtottari dasha": "108-year period system", "SAV, houses 9-12": "Total point scores, houses 9 to 12", "Badhaka lord": "Obstruction planet", "House strength (bhava bala)": "House strength", "Gulika": "Hidden-delay point (gulika)" };
    const walkU = v => typeof v === "string" ? unsrc(v) : Array.isArray(v) ? v.map(walkU) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, ["t", "tone", "kind"].includes(k) ? x : walkU(x)])) : v;
    for (const s of S) { s.title = unsrc(s.title); s.basis = ""; s.blocks = s.blocks.map(b => { const nb = walkU(b); if (nb.t === "kv") nb.rows = nb.rows.map(r => [CALC_LABEL[r[0]] || unsrc(r[0]), r[1]]); return nb; }); }
    for (const s of S) { const out = []; for (const b of s.blocks) { const words = b.t === "table" ? b.rows.reduce((n, r) => n + r.join(" ").split(" ").length, 0) / Math.max(1, b.rows.length) : 0, per = words > 30 ? 4 : words > 14 ? 6 : 10;
      if (b.t === "table" && b.rows.length > per) { const n = Math.ceil(b.rows.length / per), sz = Math.ceil(b.rows.length / n); for (let i = 0; i < b.rows.length; i += sz) out.push(Object.assign({}, b, { rows: b.rows.slice(i, i + sz) })); } else out.push(b); } s.blocks = out; }
    return R;
  }
  for (const s of S) { s.ord = s.id === "remedies" && inp.scope !== "complete" ? 85 : PLAN[s.id][0]; s.ch = PLAN[s.id][1]; }
  if (input.problems && input.problems.mode === "stop") {     // crisis: the rest of the reading waits
    for (let i = S.length - 1; i >= 0; i--) if (!["identity", "questions"].includes(S[i].id)) S.splice(i, 1);
  }
  S.sort((a, b) => a.ord - b.ord); R.chapters = inp.scope === "transition" ? Object.assign({}, CHAPTERS, { b: ["From " + inp.year + " into " + (inp.year + 1), "साल का बदलाव"] }) : CHAPTERS;
  return R;
}

// ================= render.js : one renderer for the web page, the PDF and the skill =================
// Theme rules (from reading research): dark text on a light ground, body 17px with 1.6 line height,
// lines kept near 65 characters, every text colour at 4.5:1 contrast or better, warm kumkum-and-haldi accents.
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
const rich0 = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
const rich = s => /\n/.test(String(s)) ? String(s).split("\n").filter(l => l.trim()).map(l => '<span class="kr-l">' + rich0(l) + "</span>").join("") : rich0(s);   // owner, 15 Dec 2026: each new inference on its own line          // **key words** in bold

// one planet, told as a story in four steps: who it is, how it behaves in this chart, strategy, what to do
const FAULT_NAME = { debilitated: "Uncomfortable sign", combust: "Too close to the Sun", afflicted: "Pressed by another planet",
  hard_lord: "Manages a hard area", hidden_house: "Placed in a hidden area", retrograde: "Moving backward (retrograde)",
  weak: "Low strength", overbright: "Too strong for its own good", pressure: "The main pressure on your questions now" };
const TAG_NAME = { daily: "daily", weekly: "weekly", once: "once", monthly: "monthly", "add-later": "add later", fallback: "plan 2" };
const cap1 = t => t ? t.charAt(0).toUpperCase() + t.slice(1) : t;
const noParen = t => (t || "").replace(/\s*\([^)]*\)/g, "").trim();
const andList = (a, sep = "; ") => a.length < 2 ? (a[0] || "") : a.slice(0, -1).join(sep) + " and " + a[a.length - 1];
const FREQ = t => /\b(daily|every day|each day|on waking|every morning)\b/i.test(t) ? "daily" : /\b(week|weekly|mondays|tuesdays|wednesdays|thursdays|fridays|saturdays|sundays)\b/i.test(t) ? "weekly" : /\bmonth/i.test(t) ? "monthly" : /^(no|never|avoid|do not|don.t)\b/i.test(t) ? "always" : "when you can";
const ordN = n => n + (n === 1 ? "st" : n === 2 ? "nd" : n === 3 ? "rd" : "th");
const PNAME = p => /^(Sun|Moon)$/.test(p) ? "the " + p : p;
function plainFact(x) {
  return x.replace(/^(\w+) is debilitated in (\w+)$/, "$2 is a sign where $1 feels uncomfortable")
    .replace(/is in its sign of fall \((\w+)\), but the fall is cancelled \([^)]*\): tradition reads it as rising after a struggle/, "is in $1, a sign where it feels uncomfortable, but other parts of your chart repair this, so results come after effort")
    .replace(/is very active in your chart but difficult for your lagna, so it can overdo its themes/, "is strong in your chart but not naturally on your side, so it tends to overdo its themes")
    .replace(/is combust \(too close to the Sun\)/, "sits too close to the Sun, so its own voice gets drowned out")
    .replace(/is joined by (\w+)/, "shares its house with $1, so the two mix their effects"); }
function planetStory(f) {
  const P = f.planet, nm = PNAME(P), seen = new Set();
  const tag = noParen(f.metaphor.split(":")[0]);
  const who = [cap1(nm) + " is " + tag + ". It looks after " + (c => c.length < 2 ? c[0] : c.slice(0, -1).join("; ") + "; and " + c[c.length - 1])(f.in_charge_of.map(noParen)) + ".",
    "It wants " + f.drive.replace(/^to /, "to ") + (f.images && f.images[0] ? "; think of " + f.images[0] : "") + "."];
  const best = "At its best: " + f.gift + ".", worst = "When strained: " + f.shadow + ".";
  const key = h => HOUSE_KEY[h - 1];
  let place = "";
  if (f.house) {
    place = cap1(nm) + " sits in " + f.sign + ", in your " + ordN(f.house) + " house, the part of life about " + andList(key(f.house).split(", "), ", ") + ".";
    const own = (f.owns || []).filter(h => h !== f.house);
    if (own.length) place += " It also manages your " + own.map(h => ordN(h) + " house (" + key(h).split(",")[0] + ")").join(" and ") + ".";
    if (f.with && f.with.length) place += " It sits together with " + andList(f.with.map(PNAME), ", ") + ".";
  }
  const rest = f.facts.filter(x => !(place && /sits in your \d+|rules your \d+(st|nd|rd|th) house|is joined by/.test(x))).map(plainFact).map(x => x.replace(/^(Sun|Moon)\b/, "the $1").replace(/ (Sun|Moon) feels/, " the $1 feels"));
  const intro = (f.is_lagna_lord ? cap1(nm) + " is your lagna lord, the planet that stands for you yourself. " : "") + place + " " + rest.map(x => cap1(x) + ".").join(" ");
  const introT = intro.trim();
  const live = f.means.filter(m => !m.cancelled);
  const faults = live.map(m => {
    const eff = m.effects.filter(e => !seen.has(e)); eff.forEach(e => seen.add(e));
    return { name: m.fault === "afflicted" && f.with && f.with.length ? "Pressed by " + andList(f.with.map(PNAME), ", ") + ", sitting next to it" : FAULT_NAME[m.fault] || cap1(m.fault.replace("_", " ")), like: noParen(m.means), notice: eff, rule: m.your_part }; });
  const rules = [...new Set(f.means.map(x => x.your_part))].map(cap1);
  const why = "Following " + (rules.length > 1 ? "these rules" : "this rule") + " turns " + f.shadow.split(",")[0].trim() + " back into " + f.gift.split(",")[0].trim() + ".";
  const first = f.remedies.find(r => r.in_plan === "daily") || f.remedies.find(r => r.in_plan === "weekly") || f.remedies.find(r => r.in_plan) || f.remedies[0];
  const sign = faults.map(x => x.notice[0]).filter(Boolean)[0];
  const fq = first ? (first.in_plan || FREQ(first.text)) : "";
  const inPlan = first && first.in_plan;
  const check = first ? (inPlan ? "" : "This planet's steps are not in your plan yet. If you take them on, ") + (fq === "always" ? (inPlan ? "Did you keep the rule (“" : "check: did you keep the rule (“") : (inPlan ? "Did you do the first step (“" : "check: did you do the first step (“")) + first.text + "”) " + ((first.in_plan || FREQ(first.text)) === "daily" ? "on at least 20 days" : (first.in_plan || FREQ(first.text)) === "weekly" ? "at least 3 weeks out of 4" : (first.in_plan || FREQ(first.text)) === "always" ? "all month" : "as planned") + "?" + (sign ? " Have you noticed any change in this: " + sign + "?" : "") : "";
  const words = t => new Set(t.toLowerCase().match(/[a-z]{4,}/g) || []);
  const near = (a, b) => { const A = words(a), B = words(b); let n = 0; A.forEach(w => B.has(w) && n++); return n >= 3; };
  const doList = f.remedies.map(r => ({ x: cap1(r.text), tag: /doctor/i.test(r.text) ? "x:yearly" : r.in_plan || "x:" + FREQ(r.text) }));
  if (f.worship) doList.push({ x: "Worship: " + f.worship, tag: f.worship_in_plan || "x:" + FREQ(f.worship) });
  if (!f.worship && f.no_worship) doList.push({ x: f.no_worship, tag: "x:always" });
  if (!f.daan && f.no_daan) doList.push({ x: f.no_daan, tag: "x:always" });
  if (f.daan) doList.push({ x: (f.is_lagna_lord ? "Seva (instead of daan, since this is your main planet): " : "Daan: ") + f.daan.replace(/^Give /, "give "), tag: "x:" + FREQ(f.daan) });
  (f.lal_kitab || []).map(t => t.replace(/^[A-Za-z]+ in house \d+: /, "")).filter(t => !f.remedies.some(r => near(r.text, t)))
    .forEach(t => doList.push({ x: "Lal Kitab (folk tradition): " + t.toLowerCase(), tag: "x:" + FREQ(t) }));
  return { nm, tag, who, best, worst, intro: introT, faults, rules, why, check, doList, touches: (f.touches || []).map(t => t.title) };
}
const plain = s => String(s == null ? "" : s).replace(/\*\*(.+?)\*\*/g, "$1");
const REPORT_CSS = `
.kr{--bg:#fffbf3;--card:#ffffff;--sand:#f8efe0;--line:#e6d6bd;--ink:#2a1a14;--mute:#6b5a50;--red:#9b1c2e;--red2:#7a1626;--gold:#c98a1b;--goldtx:#99590a;
 --good:#1b6e45;--goodbg:#e3f3ea;--mid:#7d5700;--midbg:#fbefd0;--care:#a63f17;--carebg:#fbe4d8;
 font-family:"Mukta","Noto Sans Devanagari",system-ui,sans-serif;color:var(--ink);background:var(--bg);font-size:17px;line-height:1.6;max-width:760px;margin:0 auto;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.kr *{box-sizing:border-box}.kr h1,.kr h2,.kr h3,.kr p{margin:0}
.kr-head{padding:30px 22px 26px;background:linear-gradient(150deg,#7a1626 0%,#9b1c2e 62%,#b0362c 100%);color:#fff8ea;border-bottom:4px solid var(--gold)}
.kr-brand{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#f6d488;font-weight:600}
.kr-head h1{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:38px;line-height:1.12;margin:8px 0 8px;text-wrap:balance}
.kr-sub{font-size:17px;color:#fff1dc}.kr-sub2{font-size:14.5px;color:#f3d9c4;margin-top:2px}
.kr-top{padding:16px 20px 0}
.kr-toc{padding:16px 20px 4px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:15px}
.kr-toc b{flex-basis:100%;color:var(--mute);font-weight:600}
.kr-toc a{color:var(--red);text-decoration:none;font-weight:600;border:1px solid var(--line);background:var(--card);border-radius:8px;padding:6px 12px}
.kr-chap{padding:30px 20px 4px}
.kr-eyebrow{font-size:13px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:var(--goldtx);margin-top:6px}
.kr-chhead{break-inside:avoid;break-after:avoid}.kr-chhead>h2,.kr-chap>h2{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:28px;line-height:1.2;color:var(--red);padding-top:16px;border-top:3px solid var(--gold);display:table;text-wrap:balance;break-after:avoid;break-inside:avoid}
.kr-chhead>h2 span,.kr-chap>h2 span{display:block;font-family:"Mukta",sans-serif;font-size:16px;font-weight:600;color:var(--goldtx);margin-top:2px}
.kr-sec{padding:18px 0 2px}
.kr-sec>h3{font-size:21px;font-weight:700;line-height:1.3;margin-bottom:12px}
.kr-sec>h3 span{font-size:15px;font-weight:600;color:var(--goldtx);margin-left:8px}
.kr-b{margin:0 0 16px}.kr-p{max-width:65ch}
.kr-glance{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.kr-tile{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--gold);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:2px;min-width:0}
.kr-tile span{font-size:14px;color:var(--mute);font-weight:600}.kr-tile b{font-size:19px;line-height:1.3;font-weight:700}.kr-tile small{font-size:14.5px;color:var(--mute)}
.kr-tile.good{border-top-color:var(--good)}.kr-tile.care{border-top-color:var(--care)}.kr-tile.mixed{border-top-color:var(--mid)}
.kr-tile.wide{grid-column:1/-1;background:var(--sand);border-top-color:var(--red)}.kr-tile.wide b{font-size:17.5px;font-weight:600}
.kr-kv{display:grid;grid-template-columns:minmax(120px,38%) 1fr;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card)}
.kr-kv>div{padding:9px 14px;border-bottom:1px solid var(--line)}.kr-kv>div:nth-last-child(-n+2){border-bottom:0}.kr-kv .k{color:var(--mute);background:var(--sand);font-weight:600;font-size:15.5px}
.kr-tw{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
.kr table{border-collapse:collapse;width:100%;font-size:15.5px;font-variant-numeric:tabular-nums}
.kr th{font-weight:700;text-align:left;color:var(--red2);background:var(--sand);white-space:nowrap}.kr th,.kr td{padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:top}.kr tr:last-child td{border-bottom:0}
.kr-cards{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.kr-card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:12px;padding:13px 16px;display:flex;flex-direction:column;gap:5px}
.kr-card.good{border-left-color:var(--good)}.kr-card.care{border-left-color:var(--care)}.kr-card.mixed{border-left-color:var(--mid)}
.kr-card h3{font-size:17.5px;font-weight:700;line-height:1.35}.kr-card p{font-size:16.5px}
.kr-note{border-radius:12px;padding:11px 15px;font-size:15.5px;background:var(--sand);border:1px dashed #d5bf9c;color:var(--mute)}
.kr-note b{color:var(--ink);font-weight:700;margin-right:6px}.kr-note.lock{border-color:var(--gold)}.kr-note.lock b{color:var(--goldtx)}.kr-note.warn{border-color:var(--care);background:var(--carebg);color:var(--ink)}.kr-note.warn b{color:var(--care)}.kr-note.safety{border-color:var(--care);background:var(--carebg);color:var(--ink)}.kr-note.safety b{color:var(--care)}
.kr-depth{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:15px}
.kr-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px}
.kr-step{font-size:14px;text-align:center;color:var(--mute);padding-top:9px;border-top:5px solid var(--line)}.kr-step.on{color:var(--ink);font-weight:700;border-top-color:var(--red)}
.kr-depth p{font-size:16px}.kr-depth .next{color:var(--goldtx);font-weight:600;margin-top:6px}
.kr-kundli{display:flex;flex-direction:column;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}.kr-kundli svg{width:100%;max-width:360px;height:auto}
.kr-cap{font-size:14.5px;color:var(--mute);text-align:center}
.kr-bars{display:grid;gap:10px}.kr-bar{display:grid;grid-template-columns:84px 1fr;gap:3px 10px;align-items:center;font-size:16px;font-weight:600}
.kr-track{height:12px;border-radius:6px;background:#efe2cc;position:relative;overflow:visible}.kr-fill{position:absolute;top:0;bottom:0;border-radius:6px;background:var(--gold)}.kr-fill.neg{background:var(--care)}
.kr-bar small{grid-column:2;color:var(--mute);font-size:14.5px;font-weight:400}
.kr-dasha{display:flex;height:38px;border-radius:10px;overflow:hidden;border:1px solid var(--line);margin-bottom:10px}
.kr-dasha div{display:flex;align-items:center;justify-content:center;font-size:13.5px;font-weight:600;color:var(--mute);background:var(--sand);border-right:1px solid #fff;min-width:0;overflow:hidden}
.kr-dasha div.now{background:var(--red);color:#fff}
.kr table.kr-grid{font-size:13px;text-align:center;table-layout:fixed}.kr-grid th,.kr-grid td{padding:7px 1px;text-align:center;overflow:hidden}.kr-grid th{font-size:12px;white-space:nowrap}.kr-grid th:first-child,.kr-grid td:first-child{width:40px}.kr-grid td:first-child{font-weight:700;text-align:left;padding-left:8px}.kr-grid td.good{background:var(--goodbg);color:var(--good);font-weight:700}.kr-grid td.care{background:var(--carebg);color:var(--care);font-weight:700}.kr-grid td.mixed{color:var(--mid)}
.kr-months{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.kr-mon{border-radius:10px;padding:8px 4px;text-align:center;background:var(--card);border:1px solid var(--line);border-bottom-width:5px}
.kr-mon b{display:block;font-weight:700;font-size:15.5px}.kr-mon span{font-size:13px;color:var(--mute)}
.kr-mon.good{border-bottom-color:var(--good);background:var(--goodbg)}.kr-mon.care{border-bottom-color:var(--care);background:var(--carebg)}.kr-mon.mixed{border-bottom-color:#d9b453}
.kr-cal{display:grid;grid-template-columns:repeat(7,1fr);gap:5px;max-width:400px}
.kr-cal i{font-style:normal;text-align:center;font-size:13.5px;color:var(--mute);font-weight:600}
.kr-day{aspect-ratio:1;border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:16px;position:relative;background:var(--sand);color:var(--mute);font-variant-numeric:tabular-nums}
.kr-day.good{background:var(--goodbg);color:var(--good);font-weight:700;border:1.5px solid var(--good)}.kr-day.rest{background:var(--card);border:1.5px dashed var(--care);color:var(--care)}
.kr-day sup{position:absolute;top:0;right:4px;font-size:10.5px;font-weight:700;color:var(--red)}
.kr-tones{display:grid;gap:10px}.kr-tone{display:grid;grid-template-columns:1fr auto;gap:5px 10px;padding:13px 16px;background:var(--card);border:1px solid var(--line);border-radius:12px}
.kr-tone h3{font-size:18px;font-weight:700}.kr-tone p{grid-column:1/-1;font-size:16.5px}.kr-tone p.tip{color:var(--goldtx);font-weight:600;font-size:16px}
.kr-pill{font-size:13.5px;border-radius:999px;padding:2px 12px;align-self:start;white-space:nowrap;font-weight:700}
.kr-pill.good{background:var(--goodbg);color:var(--good)}.kr-pill.care{background:var(--carebg);color:var(--care)}.kr-pill.mixed,.kr-pill.split{background:var(--midbg);color:var(--mid)}.kr-pill.careonly{background:#e9eff5;color:#2f4357}
.kr-list{margin:0;padding-left:22px;display:grid;gap:7px;max-width:65ch}
.kr-foot{padding:26px 20px 32px;display:grid;gap:12px}
.kr-cta{border-radius:14px;padding:18px 20px;background:linear-gradient(150deg,#7a1626,#9b1c2e);color:#fff8ea;border-bottom:4px solid var(--gold)}
.kr-cta a{color:#f6d488;font-weight:700}.kr-cta strong{font-family:"Rozha One","Mukta",serif;font-weight:400;font-size:22px;display:block;margin-bottom:4px}
.kr-small{font-size:14px;color:var(--mute)}
.kr-chhead>.kr-eyebrow{font-size:13px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:var(--goldtx);margin-bottom:2px}
.kr-lead{font-size:18px;line-height:1.5;color:var(--ink);margin:10px 0 6px;max-width:62ch;font-weight:600}
.kr-h4{display:flex;align-items:center;gap:10px;margin:22px 0 10px;font-size:18.5px;font-weight:700;color:var(--red2);break-after:avoid}
.kr-h4 i{font-style:normal;flex:0 0 28px;height:28px;border-radius:50%;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center;font-size:14px}
.kr-h4 small{font-weight:600;font-size:14.5px;color:var(--mute);margin-left:auto}
.kr-ans{border:1px solid #e6dcc8;border-left:6px solid var(--gold);border-radius:12px;padding:14px 18px;margin:14px 0;break-inside:avoid}.kr-ans.good{border-left-color:#2e6b3a}.kr-ans.care{border-left-color:#a4472c}.kr-ans h3{margin:0 0 6px;font-size:20px}.kr-ans h3 span{font-weight:400;font-size:15px;margin-left:8px;color:#5b4a3a}.kr-ans-s{font-size:18px;margin:8px 0}.kr-ans-h{font-weight:700;margin:10px 0 2px}.kr-ans-p{background:#fbf5e8;border-radius:8px;padding:8px 12px;margin:10px 0 0}.kr-ans-c{font-size:16px;color:#4a3b2c;margin:8px 0 0}.kr-why{display:block;font-size:15px;color:#5b4a3a;margin-top:2px}
.kr-callout{border-radius:12px;padding:14px 18px;background:#fff6e2;border-left:6px solid var(--gold);font-size:17px}
.kr-callout b,.kr-callout strong{color:var(--red2)}
.kr-fault{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.kr-fh{display:flex;align-items:center;gap:10px;padding:12px 16px;background:var(--sand);border-bottom:1px solid var(--line)}
.kr-fid{font-weight:700;font-size:13px;background:var(--red);color:#fff;border-radius:6px;padding:2px 8px}
.kr-fh h3{font-size:19px;font-weight:700;line-height:1.25}.kr-fh h3 span{font-weight:600;color:var(--goldtx);font-size:15px;margin-left:6px}
.kr-chips{display:flex;flex-wrap:wrap;gap:6px;margin-left:auto}.kr-chip{font-size:12.5px;font-weight:700;border-radius:999px;padding:2px 10px;background:var(--carebg);color:var(--care)}
.kr-chip.soft{background:var(--goodbg);color:var(--good)}.kr-chip.you{background:var(--red);color:#fff}
.kr-fb{padding:12px 16px;display:grid;gap:8px}
.kr-meta{font-size:15.5px;color:var(--mute);font-style:italic}
.kr-dl{display:grid;grid-template-columns:132px 1fr;gap:6px 14px;font-size:16px}.kr-dl dt{font-weight:700;color:var(--red2)}.kr-dl dd{margin:0}
.kr-pst{margin:12px 0 4px}.kr-pst h5{font-size:16.5px;font-weight:700;color:var(--red);display:flex;align-items:center;gap:8px;margin-bottom:4px}
.kr-pst h5 i{font-style:normal;font-size:12.5px;color:#fff;background:var(--gold);border-radius:50%;width:21px;height:21px;display:inline-flex;align-items:center;justify-content:center}
.kr-pst p{margin:4px 0}.kr-two{display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:15.5px}.kr-two span{border-radius:8px;padding:6px 10px}.kr-two .g{background:var(--goodbg)}.kr-two .s{background:var(--carebg)}
.kr-flt{margin:6px 0;padding-left:18px}.kr-flt li{margin:4px 0}.kr-small{font-size:15px;color:var(--mute)}
.kr-todo{list-style:none;padding:0;margin:4px 0;display:grid;gap:6px}.kr-todo li{display:flex;justify-content:space-between;gap:10px;align-items:flex-start;padding:7px 10px;border-radius:9px;background:#fffdf8;border:1px solid var(--line);font-size:16px}
@media(max-width:560px){.kr-two{grid-template-columns:1fr}}
.kr-rem{list-style:none;margin:4px 0 0;padding:0;display:grid;gap:6px}
.kr-rem li{display:grid;grid-template-columns:86px 1fr auto;gap:8px;align-items:start;padding:7px 10px;border-radius:9px;background:#fffdf8;border:1px solid var(--line);font-size:16px}
.kr-rem li b{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--goldtx);padding-top:2px}
.kr-tag{font-size:12.5px;font-weight:700;border-radius:999px;padding:1px 9px;background:var(--goodbg);color:var(--good);white-space:nowrap}.kr-tag.off{background:var(--sand);color:var(--mute)}
.kr-q{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--mid);border-radius:12px;padding:12px 16px;display:grid;gap:8px;break-inside:avoid}
.kr-q.good{border-left-color:var(--good)}.kr-q.care{border-left-color:var(--care)}
.kr-qh{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.kr-qh h3{font-size:18.5px;font-weight:700;margin-right:auto}
.kr-sides{display:grid;grid-template-columns:1fr 1fr;gap:8px}.kr-side{border-radius:9px;padding:8px 10px;font-size:15px;background:var(--goodbg)}.kr-side.adv{background:var(--carebg)}
.kr-side b{display:block;font-size:12.5px;text-transform:uppercase;letter-spacing:.06em}.kr-side.pos b{color:var(--good)}.kr-side.adv b{color:var(--care)}
.kr-why{margin:0;padding-left:20px;font-size:15.5px;color:var(--mute);display:grid;gap:4px}
.kr-do{margin:0;padding:0;list-style:none;display:grid;gap:5px}.kr-do li{padding-left:24px;position:relative;font-size:16.5px}.kr-do li:before{content:"→";position:absolute;left:2px;color:var(--red);font-weight:700}
.kr-plan{display:grid;gap:10px}
.kr-pcol{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;break-inside:avoid}
.kr-pcol h4{margin:0 0 8px;font-size:16px;text-transform:uppercase;letter-spacing:.08em;color:var(--red2);display:flex;gap:8px;align-items:center}
.kr-pcol h4 small{text-transform:none;letter-spacing:0;color:var(--mute);font-weight:600;margin-left:auto;font-size:14px}
.kr-check{list-style:none;margin:0;padding:0;display:grid;gap:6px}.kr-check li{padding-left:28px;position:relative;font-size:16.5px}
.kr-check li:before{content:"";position:absolute;left:2px;top:4px;width:15px;height:15px;border:2px solid var(--gold);border-radius:4px}
.kr-check li em{font-style:normal;font-size:13.5px;color:var(--goldtx);font-weight:600}
.kr-ladder{list-style:none;margin:0;padding:0 0 0 18px;border-left:3px solid var(--line);display:grid;gap:12px}
.kr-ladder>li{position:relative;padding-left:14px}.kr-ladder>li:before{content:attr(data-n);position:absolute;left:-33px;top:0;width:26px;height:26px;border-radius:50%;background:var(--gold);color:#fff;font-weight:700;font-size:13.5px;display:flex;align-items:center;justify-content:center}
.kr-ladder h5{margin:0 0 4px;font-size:16.5px;font-weight:700}.kr-ladder ul{margin:0;padding-left:18px;display:grid;gap:4px;font-size:16px}
@media(max-width:560px){.kr-dl{grid-template-columns:1fr}.kr-dl dt{margin-top:4px}.kr-sides{grid-template-columns:1fr}.kr-rem li{grid-template-columns:1fr}.kr-chips{margin-left:0}}
@media print{.kr-fault,.kr-q,.kr-pcol{break-inside:auto}.kr-fh,.kr-qh,.kr-meta,.kr-sec>h3,.kr-h4,.kr-pcol h4,.kr-cap{break-after:avoid-page}
 .kr-fh{break-inside:avoid}.kr-fault .kr-fb>*:first-child,.kr-q>*:nth-child(2){break-before:avoid-page}.kr-rem li,.kr-dl dd,.kr-callout,.kr-ladder>li,.kr-sides,.kr-check li,.kr-calw,.kr-todo li,.kr-flt li,.kr-two{break-inside:avoid}.kr-pst h5{break-after:avoid-page}
 .kr-ladder{border-left-color:transparent}.kr-ladder>li{border-left:3px solid var(--line);margin-left:-21px;padding-left:32px}.kr-ladder>li:before{left:-14px}}
.kr-marks{margin-top:10px;border-top:1px dashed var(--line);padding-top:8px}.kr-marks h4{break-after:avoid;page-break-after:avoid;font-size:15px;color:var(--goldtx);font-weight:700;margin:0 0 6px}.kr-mark{margin:0 0 10px;break-inside:avoid}.kr-mark b{display:block;font-size:16px;color:var(--red2)}.kr-mark dl{display:grid;grid-template-columns:118px 1fr;gap:2px 10px;margin:4px 0 0;font-size:15.5px}.kr-mark dt{color:var(--mute);font-weight:600}.kr-mark dd{margin:0}
.kr-l{display:block}.kr-l+.kr-l{margin-top:6px}
.kr-num{font-style:normal;font-size:14px;font-weight:700;color:#fff;background:var(--gold);border-radius:6px;padding:1px 7px;margin-right:9px;vertical-align:2px}
.kr-trad{font-size:15.5px;background:#fbf3e2;border-left:3px solid var(--gold);border-radius:6px;padding:6px 10px}
.kr-astro{font-size:14px;color:var(--mute);background:var(--sand);border-radius:8px;padding:6px 10px}.kr-astro b{color:var(--goldtx)}
.kr-zero{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--mute)}
@media(max-width:480px){.kr-head h1{font-size:31px}.kr-months{grid-template-columns:repeat(4,1fr)}.kr-chap{padding:26px 16px 2px}.kr-head,.kr-foot,.kr-top,.kr-toc{padding-left:16px;padding-right:16px}.kr-chhead>h2{font-size:25px}}
@media print{.kr{max-width:none;zoom:1.44}.kr-chap{padding-bottom:0!important}.kr-sec:last-child{padding-bottom:0}.kr-sec:last-child>*:last-child,.kr-sec:last-child>*:last-child>*:last-child{margin-bottom:0!important}.kr-card.kr-long{break-inside:auto!important;page-break-inside:auto!important}.kr-toc{display:none}.kr-tw table{table-layout:fixed}.kr td,.kr th{overflow-wrap:break-word;hyphens:auto}.kr th{white-space:normal!important}.kr-cards{grid-template-columns:1fr}.kr-glance{grid-template-columns:1fr 1fr}.kr-bars{break-inside:avoid}.kr-card,.kr-tone,.kr-tile,.kr-kundli,.kr-bar,.kr-note,.kr-depth,tr,.kr-months,.kr-cal,.kr-tw,.kr-tw table{break-inside:avoid;page-break-inside:avoid}.kr-chap>h2,.kr-sec>h3{break-after:avoid}}
`;
const HPOS = [[150, 78], [75, 34], [34, 78], [75, 152], [34, 228], [75, 272], [150, 228], [225, 272], [266, 228], [225, 152], [266, 78], [225, 34]];
const NPOS = [[150, 132], [75, 64], [60, 78], [132, 154], [60, 228], [75, 244], [150, 176], [225, 244], [240, 228], [168, 154], [240, 78], [225, 64]];
function kundliSVG(houses, top) {
  // colours are written on each element so the chart survives being drawn into a PDF
  const F = ' font-family="Mukta, sans-serif" text-anchor="middle"';
  let s = '<svg viewBox="0 0 300 300" role="img" aria-label="Kundli chart" xmlns="http://www.w3.org/2000/svg"><rect x="2" y="2" width="296" height="296" fill="#fffdf8" stroke="#c98a1b" stroke-width="2"/><path d="M2 2L298 298M298 2L2 298M150 2L2 150L150 298L298 150Z" fill="none" stroke="#c98a1b" stroke-width="1.5"/>';
  houses.forEach((h, i) => {
    s += "<text" + F + ' fill="#99590a" font-size="11" x="' + NPOS[i][0] + '" y="' + NPOS[i][1] + '">' + h.sign + "</text>";
    const pl = h.planets, side = [2, 4, 8, 10].includes(i), per = side ? 2 : 3, rows = [];
    for (let k = 0; k < pl.length; k += per) rows.push(pl.slice(k, k + per));
    rows.forEach((r, k) => { s += "<text" + F + ' fill="#2a1a14" font-weight="700" font-size="' + (side ? 12 : 13.5) + '" x="' + (side ? (HPOS[i][0] < 150 ? 38 : 262) : HPOS[i][0]) + '" y="' + (HPOS[i][1] + k * 14 - (rows.length - 1) * 7) + '">' + esc(r.join(" ")) + "</text>"; });
  });
  return s + "<text" + F + ' fill="#9b1c2e" font-size="10" font-weight="600" x="150" y="18">' + esc(top || "1st house") + "</text></svg>";
}
function blockHTML(b) {
  switch (b.t) {
    case "p": return '<p class="kr-b kr-p">' + rich(b.x) + "</p>";
    case "answers": return b.items.map(a => '<div class="kr-b kr-ans ' + a.tone + '"><h3>' + esc(a.h) + (a.hi ? "<span>" + esc(a.hi) + "</span>" : "") + '</h3><b class="kr-pill ' + a.tone + '">' + CTONE[a.tone] + '</b>' + (a.short ? '<p class="kr-ans-s">' + rich(a.short) + "</p>" : "") + (a.why ? '<p class="kr-ans-w">' + rich(a.why) + "</p>" : "") +
      (a.diag && a.diag.length ? '<p class="kr-ans-h">What your chart shows</p><ul class="kr-list">' + a.diag.map(x => "<li>" + rich(x) + "</li>").join("") + "</ul>" : "") + (a.side ? '<p class="kr-ans-p"><b>On your side:</b> ' + rich(a.side) + ".</p>" : "") +
      (a.steps && a.steps.length ? '<p class="kr-ans-h">' + (a.rem && a.rem.length ? "Do first" : "What to do") + '</p><ul class="kr-check">' + a.steps.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
      (a.rem && a.rem.length ? '<p class="kr-ans-h">Jyotish remedies for this</p><ul class="kr-check">' + a.rem.map(r => "<li>" + rich(r.x) + '<small class="kr-why">Why: ' + esc(r.why) + "</small></li>").join("") + "</ul>" : "") +
      (a.cond && a.cond.length ? '<p class="kr-ans-h">Live it from your chart</p><ul class="kr-check">' + a.cond.map(r => "<li>" + rich(r.x) + '<small class="kr-why">Why: ' + esc(r.why) + "</small></li>").join("") + "</ul>" : "") +
      (a.safe ? '<p class="kr-ans-c">' + rich(a.safe) + "</p>" : "") + (a.phase ? '<p class="kr-ans-p">' + rich(a.phase) + "</p>" : "") + (a.care ? '<p class="kr-ans-c">' + rich(a.care) + "</p>" : "") + "</div>").join("");
    case "h4": return '<h4 class="kr-h4">' + (b.n ? "<i>" + esc(b.n) + "</i>" : "") + esc(b.x) + (b.sub ? "<small>" + esc(b.sub) + "</small>" : "") + "</h4>";
    case "callout": return '<div class="kr-b kr-callout">' + rich(b.x) + "</div>";
    case "fault": { const f = b.f, S = planetStory(f), tg = t => t ? '<span class="kr-tag' + (/^x:/.test(t) ? " off" : "") + '">' + esc(TAG_NAME[t] || t.replace(/^x:/, "")) + "</span>" : "";
      const step = (n, h, body) => '<div class="kr-pst"><h5><i>' + n + "</i>" + esc(h) + "</h5>" + body + "</div>";
      return '<div class="kr-b kr-fault"><div class="kr-fh"><span class="kr-fid">' + esc(f.id) + "</span><h3>" + esc(f.planet) + "<span>" + esc(f.hi || "") + "</span></h3>" +
        '<div class="kr-chips">' + (f.is_lagna_lord ? '<span class="kr-chip you">your main planet (lagna lord)</span>' : "") + "</div></div>" +
        '<div class="kr-fb"><p class="kr-meta">' + esc(cap1(S.tag)) + "</p>" +
        step(1, "Who " + S.nm + " is", "<p>" + esc(S.who.join(" ")) + '</p><p class="kr-two"><span class="g">' + esc(S.best) + '</span><span class="s">' + esc(S.worst) + "</span></p>") +
        step(2, "How " + S.nm + " behaves in your chart", "<p>" + esc(S.intro) + "</p>" + (S.faults.length ? '<ul class="kr-flt">' +
          S.faults.map(x => "<li><b>" + esc(x.name) + ".</b> Like " + esc(x.like) + "." + (x.notice.length ? " It can show as " + esc(x.notice.join("; ")) + "." : "") + "</li>").join("") + "</ul>" : "") +
          (S.touches.length ? '<p class="kr-small">Shows up in your questions: <b>' + esc(S.touches.join(", ")) + "</b>.</p>" : "")) +
        step(3, "Your strategy", '<p><b>Your rule' + (S.rules.length > 1 ? "s" : "") + ".</b> " + esc(S.rules.join(". ")) + ". " + esc(S.why) + "</p>" + (S.check ? '<p><b>Day-30 check.</b> ' + esc(S.check) + "</p>" : "")) +
        step(4, "What to do", '<ul class="kr-todo">' + S.doList.map(r => "<li><span>" + esc(r.x) + ".</span>" + tg(r.tag) + "</li>").join("") + "</ul>") +
        "</div></div>"; }
    case "qcard": { const a = b.a;
      return '<div class="kr-b kr-q ' + a.tone + '"><div class="kr-qh"><h3>' + esc(a.title) + '</h3><span class="kr-pill ' + a.tone + '">' + TONE_WORD[a.tone] + "</span>" + (a.conf ? '<span class="kr-pill mixed">sure: ' + esc(a.conf) + "</span>" : "") + (a.faults && a.faults.length ? '<span class="kr-pill mixed">' + esc(a.faults.join(" ")) + "</span>" : "") + "</div>" +
        (a.sides ? '<div class="kr-sides"><div class="kr-side pos"><b>Helps · ' + esc(a.sides[0].level) + "</b>" + esc(a.sides[0].what) + "</div><div class=\"kr-side adv\"><b>Presses · " + esc(a.sides[1].level) + "</b>" + esc(a.sides[1].what) + "</div></div>" : "") +
        (a.line ? "<p>" + rich(a.line) + "</p>" : "") +
        (a.why && a.why.length ? '<ul class="kr-why">' + a.why.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
        (a.do && a.do.length ? '<ul class="kr-do">' + a.do.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
        (a.practice && a.practice.length ? '<p class="kr-trad"><b>Traditional practice (optional):</b> ' + esc(a.practice.join("; or ")) + ".</p>" : "") +
        (a.notes && a.notes.length ? '<p class="kr-astro"><b>For your astrologer:</b> ' + esc(a.notes.join(" ")) + "</p>" : "") +
        (a.care ? '<p class="kr-meta">' + esc(a.care) + "</p>" : "") + "</div>"; }
    case "plan": return '<div class="kr-b kr-plan">' + b.cols.filter(c => c.items.length).map(c => '<div class="kr-pcol"><h4>' + esc(c.h) + (c.sub ? "<small>" + esc(c.sub) + "</small>" : "") + '</h4><ul class="kr-check">' + c.items.map(x => "<li>" + esc(x).replace(/\(([A-Z][a-z]+ card)\)$/, "<em>$1</em>") + "</li>").join("") + "</ul></div>").join("") + "</div>";
    case "ladder": return '<ol class="kr-b kr-ladder">' + b.items.map((st, i) => '<li data-n="' + (i + 1) + '"><h5>' + esc(st.when) + "</h5><ul>" + st.do.map(x => "<li>" + esc(x) + "</li>").join("") + "</ul></li>").join("") + "</ol>";
    case "glance": return '<div class="kr-b kr-glance">' + b.items.map(g => '<div class="kr-tile ' + (g.tone || "") + (g.wide ? " wide" : "") + '"><span>' + esc(g.k) + "</span><b>" + esc(g.v) + "</b>" + (g.x ? "<small>" + esc(g.x) + "</small>" : "") + "</div>").join("") + "</div>";
    case "kv": return '<div class="kr-b kr-kv">' + b.rows.map(r => '<div class="k">' + esc(r[0]) + "</div><div>" + rich(r[1]) + "</div>").join("") + "</div>";
    case "table": return '<div class="kr-b kr-tw"><table><thead><tr>' + b.head.map(h => "<th>" + esc(h) + "</th>").join("") + "</tr></thead><tbody>" + b.rows.map(r => "<tr>" + r.map(x => "<td>" + rich(x) + "</td>").join("") + "</tr>").join("") + "</tbody></table></div>";
    case "cards": return '<div class="kr-b kr-cards">' + b.items.map(c => '<div class="kr-card ' + (c.tone || "") + (String(c.x || "").length > 700 || c.marks ? " kr-long" : "") + '"><h3>' + esc(c.h) + "</h3><p>" + rich(c.x) + "</p>" + (c.marks ? '<div class="kr-marks"><h4>Marks in this chart, explained</h4>' + c.marks.map(m => '<div class="kr-mark"><b>' + esc(m.term) + '</b><dl><dt>Means</dt><dd>' + rich(m.means) + '</dd><dt>How it affects you</dt><dd>' + rich(m.affects) + '</dd><dt>What we do</dt><dd>' + rich(m.act) + '</dd><dt>What to expect</dt><dd>' + rich(m.expect) + "</dd></dl></div>").join("") + "</div>" : "") + "</div>").join("") + "</div>";
    case "note": return '<div class="kr-b kr-note ' + b.kind + '"><b>' + esc(b.label || { lock: "Locked", warn: "Please check", info: "Note", safety: "Important" }[b.kind]) + "</b>" + rich(b.x) + "</div>";
    case "list": return '<ul class="kr-b kr-list">' + b.items.map(x => "<li>" + rich(x) + "</li>").join("") + "</ul>";
    case "depth": return '<div class="kr-b kr-depth"><p class="kr-cap" style="text-align:left;margin-bottom:6px">Details you gave (filled = given)</p><div class="kr-steps">' + b.labels.map((l, i) => '<div class="kr-step' + (i < b.level ? " on" : "") + '">' + l + "</div>").join("") + "</div><p><b>Depth " + b.level + " of 4.</b> This report covers: " + esc(b.gives) + ".</p>" + (b.next ? '<p class="next">' + esc(b.next) + "</p>" : "") + "</div>";
    case "kundli": return '<figure class="kr-b kr-kundli" style="margin-left:0;margin-right:0">' + kundliSVG(b.houses, b.top) + '<figcaption class="kr-cap">' + esc(b.title) + esc(b.cap !== undefined ? b.cap : ". Small numbers are signs (1 Aries to 12 Pisces).") + "</figcaption></figure>";
    case "bars": return '<div class="kr-b kr-bars">' + b.items.map(it => { const span = b.max - b.min, z = (0 - b.min) / span * 100, v = (Math.max(b.min, Math.min(b.max, it.value)) - b.min) / span * 100, l = Math.min(z, v), w = Math.max(Math.abs(v - z), 1.5);
      return '<div class="kr-bar"><span>' + esc(it.label) + '</span><div class="kr-track"><div class="kr-fill' + (it.value < 0 ? " neg" : "") + '" style="left:' + l.toFixed(1) + "%;width:" + w.toFixed(1) + '%"></div><i class="kr-zero" style="left:' + z.toFixed(1) + '%"></i></div><small>' + esc(it.note) + "</small></div>"; }).join("") + "</div>";
    case "dasha": { const t0 = b.items[0].start, t1 = b.items[b.items.length - 1].end;
      return '<div class="kr-b"><div class="kr-dasha">' + b.items.map(d => '<div class="' + (d.now ? "now" : "") + '" style="flex:' + ((d.end - d.start) / (t1 - t0) * 100).toFixed(2) + ' 0 0">' + ((d.end - d.start) / (t1 - t0) > 0.045 ? ABBR[d.lord] : "") + "</div>").join("") + '</div><div class="kr-tw"><table><thead><tr><th>Mahadasha</th><th>Period</th><th>Age</th></tr></thead><tbody>' + b.items.map(d => "<tr><td>" + (d.now ? "Now: " : "") + esc(d.lord) + "</td><td>" + esc(d.label) + "</td><td>" + esc(d.age) + "</td></tr>").join("") + "</tbody></table></div></div>"; }
    case "grid": return '<div class="kr-b"><p class="kr-cap" style="margin-bottom:8px;text-align:left">' + esc(b.title) + '</p><div class="kr-tw"><table class="kr-grid"><thead><tr><th></th>' + b.cols.map(x => "<th>" + esc(x) + "</th>").join("") + "</tr></thead><tbody>" + b.rows.map(r => "<tr><td>" + r.label + "</td>" + r.cells.map(t => '<td class="' + t + '">' + { good: "Good", mixed: "Mix", care: "Slow" }[t] + "</td>").join("") + "</tr>").join("") + "</tbody></table></div><p class=\"kr-cap\" style=\"margin-top:6px;text-align:left\">Good: supportive. Mix: mixed. Slow: go steady.</p></div>";
    case "months": return '<div class="kr-b kr-months">' + b.items.map(m => '<div class="kr-mon ' + m.tone + '"><b>' + m.label + "</b><span>" + TONE_WORD[m.tone] + "</span></div>").join("") + "</div>";
    case "cal": return '<div class="kr-b kr-calw"><p class="kr-cap" style="margin-bottom:8px;text-align:left">' + esc(b.title) + '</p><div class="kr-cal">' + ["S", "M", "T", "W", "T", "F", "S"].map(d => "<i>" + d + "</i>").join("") + "<span></span>".repeat(b.startDow) + b.days.map(d => '<div class="kr-day ' + d.kind + '">' + d.d + (d.mark ? "<sup>" + d.mark + "</sup>" : "") + "</div>").join("") + "</div></div>";
    case "tones": return '<div class="kr-b kr-tones">' + b.items.map(t => '<div class="kr-tone"><h3>' + esc(t.label) + '</h3><span class="kr-pill ' + t.tone + '">' + TONE_WORD[t.tone] + "</span><p>" + rich(t.line) + "</p>" + (t.tip ? '<p class="tip">' + rich(t.tip) + "</p>" : "") + "</div>").join("") + "</div>";
  }
  return "";
}
function chapterGroups(R) { const g = []; for (const s of R.sections) { const l = g[g.length - 1]; if (l && l.ch === s.ch) l.items.push(s); else g.push({ ch: s.ch, items: [s] }); } for (const x of g) x.title = x.items.length === 1 ? [x.items[0].title, x.items[0].hi] : R.chapters[x.ch]; return g; }
const CTONE = { good: "Supported", mixed: "Some help, some effort", care: "Needs more effort", careonly: "Care steps", split: "Chart: supportive · You: hard" };
function renderHTML(R) {
  if (R.error) return '<article class="kr"><div class="kr-top"><div class="kr-note warn"><b>Please check</b>' + esc(R.error) + "</div></div></article>";
  const m = R.meta, G = chapterGroups(R);
  let h = '<article class="kr"><div class="kr-head"><div class="kr-brand">' + esc(m.cta.name) + "</div><h1>" + esc(m.name || "Your kundli report") + '</h1><p class="kr-sub">' + esc(m.scopeLabel) + (m.born ? " · " + esc((m.ui && m.ui.born) || "Born") + " " + esc(m.born) : "") + '</p><p class="kr-sub2">' + esc(m.ui && m.ui.made ? m.ui.made + ": " : "Kundli report, made on ") + esc(m.generated) + "</p></div>";
  if (R.warnings.length) h += '<div class="kr-top">' + R.warnings.map(w => blockHTML({ t: "note", kind: "warn", x: w })).join("") + "</div>";
  if (G.length > 3) h += '<nav class="kr-toc"><b>' + esc((m.ui && m.ui.toc) || "In this report") + '</b>' + G.map(g => '<a href="#krc-' + g.ch + '">' + esc(g.title[0]) + "</a>").join("") + "</nav>";
  G.forEach((g, gi) => {
    const lead = (typeof CHAPTER_LEAD !== "undefined" && CHAPTER_LEAD[g.ch]) || "";
    h += '<section class="kr-chap' + (/^Part 3/.test(g.items[0].eyebrow || "") ? " kr-calc" : "") + '" id="krc-' + g.ch + '"' + (g.items[0].newPage ? ' style="break-before:page;page-break-before:always"' : "") + '><header class="kr-chhead"><div class="kr-eyebrow">' + esc(g.items[0].eyebrow || "Part " + (gi + 1)) + "</div><h2>" + esc(g.title[0]) + "<span>" + esc(g.title[1]) + "</span></h2>" + (lead ? '<p class="kr-lead">' + esc(lead) + "</p>" : "") + "</header>";
    g.items.forEach((s, si) => { h += '<div class="kr-sec" id="kr-' + s.id + '"' + (si > 0 && s.newPage ? ' style="break-before:page;page-break-before:always"' : "") + '>' + (g.items.length > 1 ? '<h3><i class="kr-num">' + (gi + 1) + "." + (si + 1) + "</i>" + esc(s.title) + "<span>" + esc(s.hi) + "</span></h3>" : "") + s.blocks.map(blockHTML).join("") + "</div>"; });
    h += "</section>";
  });
  h += '<div class="kr-foot"><div class="kr-cta"><strong>' + esc((m.ui && m.ui.ctaHead) || "Talk it through with Sakshi") + '</strong>' + esc((m.ui && m.ui.cta) || m.cta.line) + ' WhatsApp <a href="' + m.cta.url + '" target="_blank" rel="noopener">' + m.cta.phone + '</a>.</div><p class="kr-small">' + esc((m.ui && m.ui.foot) || "Traditional guidance for reflection, not a prediction.") + ' Report engine v' + R.version + ".</p></div></article>";
  return h;
}
function blockText(b) {
  switch (b.t) {
    case "p": return plain(b.x);
    case "answers": return b.items.map(a => "## " + a.h + " [" + CTONE[a.tone] + "]" + (a.short ? "\n" + plain(a.short) : "") + (a.why ? "\n" + plain(a.why) : "") + (a.diag && a.diag.length ? "\nWhat your chart shows:\n" + a.diag.map(x => "  - " + plain(x)).join("\n") : "") + (a.side ? "\nOn your side: " + plain(a.side) + "." : "") + (a.steps && a.steps.length ? "\n" + (a.rem && a.rem.length ? "Do first:" : "What to do:") + "\n" + a.steps.map(x => "  [ ] " + x).join("\n") : "") + (a.rem && a.rem.length ? "\nJyotish remedies for this:\n" + a.rem.map(r => "  [ ] " + plain(r.x) + "\n      Why: " + r.why).join("\n") : "") + (a.cond && a.cond.length ? "\nLive it from your chart:\n" + a.cond.map(r => "  [ ] " + plain(r.x) + "\n      Why: " + r.why).join("\n") : "") + (a.safe ? "\n(Practical) " + plain(a.safe) : "") + (a.phase ? "\n" + plain(a.phase) : "") + (a.care ? "\n(Care) " + plain(a.care) : "")).join("\n\n");
    case "h4": return "### " + (b.n ? b.n + ". " : "") + b.x + (b.sub ? " (" + b.sub + ")" : "");
    case "callout": return "> " + plain(b.x);
    case "fault": { const f = b.f, S = planetStory(f);
      return "[" + f.id + "] " + f.planet + (f.is_lagna_lord ? " (your lagna lord)" : "") + " · " + S.tag +
        "\n  1. Who " + S.nm + " is: " + S.who.join(" ") + " " + S.best + " " + S.worst +
        "\n  2. In your chart: " + S.intro + S.faults.map(x => "\n   · " + x.name + ". Like " + x.like + "." + (x.notice.length ? " It can show as " + x.notice.join("; ") + "." : "")).join("") +
        (S.touches.length ? "\n   Shows up in: " + S.touches.join(", ") + "." : "") +
        "\n  3. Strategy: " + S.rules.join(". ") + ". " + S.why + (S.check ? " Day-30 check: " + S.check : "") +
        "\n  4. What to do:" + S.doList.map(r => "\n   -> " + r.x + " [" + (TAG_NAME[r.tag] || r.tag.replace(/^x:/, "extra, ")) + "]").join(""); }
    case "qcard": { const a = b.a;
      return "[" + a.title + "] " + TONE_WORD[a.tone] + (a.conf ? " · sure: " + a.conf : "") + (a.faults && a.faults.length ? " · " + a.faults.join(" ") : "") +
        (a.sides ? "\n  Helps (" + a.sides[0].level + "): " + a.sides[0].what + "; presses (" + a.sides[1].level + "): " + a.sides[1].what : "") +
        (a.line ? "\n  " + plain(a.line) : "") + (a.why || []).map(x => "\n  · " + x).join("") + (a.do || []).map(x => "\n  -> " + x).join("") + (a.practice && a.practice.length ? "\n  Traditional practice (optional): " + a.practice.join("; or ") : "") + (a.notes && a.notes.length ? "\n  For your astrologer: " + a.notes.join(" ") : "") + (a.care ? "\n  " + a.care : ""); }
    case "plan": return b.cols.filter(c => c.items.length).map(c => c.h + (c.sub ? " (" + c.sub + ")" : "") + ":\n" + c.items.map(x => "  [ ] " + x).join("\n")).join("\n");
    case "ladder": return b.items.map((st, i) => (i + 1) + ". " + st.when + "\n" + st.do.map(x => "   - " + x).join("\n")).join("\n");
    case "glance": return b.items.map(g => "- " + g.k + ": " + g.v + (g.x ? " (" + g.x + ")" : "")).join("\n");
    case "kv": return b.rows.map(r => "- " + r[0] + ": " + r[1]).join("\n");
    case "table": return b.head.join(" | ") + "\n" + b.rows.map(r => r.join(" | ")).join("\n");
    case "cards": return b.items.map(c => "- " + c.h + "\n  " + c.x + (c.marks ? c.marks.map(m => "\n  * " + m.term + ". Means: " + m.means + " How it affects you: " + m.affects + " What we do: " + m.act + " What to expect: " + m.expect).join("") : "")).join("\n");
    case "note": return "(" + (b.label || { lock: "Locked", warn: "Please check", info: "Note", safety: "Important" }[b.kind]) + ") " + plain(b.x);
    case "list": return b.items.map(x => "- " + plain(x)).join("\n");
    case "depth": return "Depth " + b.level + " of 4. Covers: " + b.gives + "." + (b.next ? "\n" + b.next : "");
    case "kundli": return b.title + ":\n" + b.houses.map((h, i) => (b.hi ? "  भाव " + (i + 1) + " (" + SIGNS_HI[h.sign - 1] + "): " : "  House " + (i + 1) + " (" + SIGNS[h.sign - 1] + "): ") + (h.planets.join(" ") || "-")).join("\n");
    case "bars": return b.items.map(i => "- " + i.label + ": " + (Math.round(i.value * 10) / 10) + " (" + i.note + ")").join("\n");
    case "dasha": return b.items.map(d => (d.now ? "> " : "- ") + d.lord + ": " + d.label + " (age " + d.age + ")").join("\n");
    case "months": return b.items.map(m => m.label + ": " + TONE_WORD[m.tone]).join(", ");
    case "grid": return b.title + "\n" + ["Month"].concat(b.cols).join(" | ") + "\n" + b.rows.map(r => [r.label].concat(r.cells.map(t => ({ good: "Good", mixed: "Mix", care: "Slow" }[t]))).join(" | ")).join("\n");
    case "cal": return b.title + "\n  Bright days: " + b.days.filter(d => d.kind === "good").map(d => d.d).join(", ") + "\n  Rest days: " + (b.days.filter(d => d.kind === "rest").map(d => d.d).join(", ") || "none");
    case "tones": return b.items.map(t => "- " + t.label + " [" + TONE_WORD[t.tone] + "]: " + t.line + (t.tip ? " " + t.tip : "")).join("\n");
  }
  return "";
}
function renderText(R) {
  if (R.error) return R.error;
  const m = R.meta; let o = "KUNDLI REPORT: " + (m.name || "") + "\n" + m.scopeLabel + (m.born ? " · " + ((m.ui && m.ui.born) || "Born") + " " + m.born : "") + " · " + ((m.ui && m.ui.made) || "made on") + " " + m.generated + "\n";
  for (const w of R.warnings) o += "\n(Please check) " + w + "\n";
  for (const g of chapterGroups(R)) {
    o += "\n# " + g.title[0] + (g.title[1] ? " (" + g.title[1] + ")" : "") + "\n";
    for (const s of g.items) o += (g.items.length > 1 ? "\n## " + s.title + (s.hi ? " (" + s.hi + ")" : "") + "\n" : "") + s.blocks.map(blockText).join("\n\n") + "\n";
  }
  return o + "\n" + ((m.ui && m.ui.cta) || m.cta.line) + " WhatsApp " + m.cta.phone + " (" + m.cta.url + ")\n" + ((m.ui && m.ui.foot) || "Traditional guidance for reflection, not a prediction.") + "\n";
}
const FONT_LINK = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Mukta:wght@400;600;700&family=Rozha+One&display=swap" rel="stylesheet">';
// Phone page (client copy): the PDF page is phone-shaped (108 x 192 mm, about 400 CSS px wide), so a phone shows it
// at about 100% zoom with no pinching. Body text 19px, nothing below 15px (phone reading guidance: 16px minimum body).
const PHONE_CSS = "@page{size:108mm 192mm;margin:5mm 4mm}" +
  ".kr p,.kr li,.kr td,.kr dd,.kr-kv div,.kr-ans-s,.kr-callout,.kr-card p,.kr-tone p{font-size:19px!important;line-height:1.55!important}" +
  ".kr-note,.kr-note b,.kr-ans-c{font-size:17px!important;line-height:1.5!important}.kr small,.kr-cap,.kr-why,.kr-tag,.kr-pill,.kr-sub,.kr-sub2,.kr-eyebrow,.kr-brand,.kr-small,.kr-ans h3 span,.kr-tile span,.kr-tile small{font-size:15.5px!important}" +
  ".kr-ans h3,.kr-sec>h3{font-size:21px!important}.kr-chap>header h2,.kr-chhead h2{font-size:27px!important}.kr-head h1{font-size:30px!important}" +
  ".kr-chhead,.kr-sec>h3{break-after:avoid;page-break-after:avoid}.kr-calc .kr-tw{overflow:visible!important}.kr-calc table{table-layout:auto}.kr-calc td,.kr-calc th{font-size:15.5px!important;line-height:1.35!important;padding:5px 4px!important;word-break:normal}" +
  ".kr-ans-h{font-size:18px!important}.kr-chap{padding:18px 10px 2px!important}.kr-head,.kr-foot,.kr-top{padding-left:12px!important;padding-right:12px!important}.kr-ans{padding:12px 12px!important}";
function renderDocument(R, opts) {
  const phone = opts && opts.phone;
  return '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kundli report' + (R.meta && R.meta.name ? " - " + esc(R.meta.name) : "") + "</title>" + FONT_LINK + "<style>html,body{margin:0;background:#fffbf3}" + (phone ? "" : "@page{size:A4;margin:12mm}") + REPORT_CSS + (phone ? PHONE_CSS : "") + "</style></head><body>" + renderHTML(R) + "</body></html>";
}

// ================= guide.js : Sakshi's consultation guide v2 (owner 8 Dec 2026) =================
// Questions, not scripts. Every chart point becomes one open question about the client's real life, worded from the
// facts the client gave (intake tags, or --work/--relation/--kids/--debt), then what to do if they confirm.
// Unknown facts are never assumed. guide_gate.js checks the printed questions against the printed facts on its own.
// Design: reviews/2026-12-consult-guide/DESIGN_v2_questions.md

const G_WORK = { job: "job", business: "business", "self-employed": "business", student: "student", homemaker: "homemaker", notworking: "notworking", retired: "notworking" };

function guideContext(input, askedKeys) {
  const IN = input.intake || null, P = input.profile || {}, T = new Set((IN && IN.tags) || []);
  const tv = p => { for (const t of T) if (t.startsWith(p + ":")) return t.slice(p.length + 1); return null; };
  const from = {};
  let work = G_WORK[tv("work") || P.work || ""] || "unknown";
  if (work === "unknown" && askedKeys.some(k => /business|entrepreneur/.test(k))) { work = "business"; from.work = "their worry"; }
  const business = work === "business" ? "yes" : askedKeys.some(k => /business|entrepreneur/.test(k)) ? "yes" : "unknown";
  if (business === "yes" && work !== "business") from.business = "their worry";
  let relation = ({ married: "married", committed: "committed", single: "single", separated: "separated", widowed: "widowed" })[tv("relation") || P.relation || ""] || "unknown";
  if (relation === "unknown" && askedKeys.includes("in_laws")) { relation = "married"; from.relation = "their worry"; }
  if (relation === "unknown" && askedKeys.some(k => /marital|intimacy/.test(k))) { relation = "committed"; from.relation = "their worry"; }
  let kids = T.has("kids:yes") ? "yes" : T.has("kids:planning") ? "planning" : T.has("kids:no") ? "no" : IN ? ({ None: "no", Planning: "planning", "Trying for a long time": "planning" })[IN.children] || "unknown" : ({ yes: "yes", no: "no", planning: "planning" })[P.kids] || "unknown";
  let loans = T.has("loans:yes") ? "yes" : IN ? "no" : ({ yes: "yes", no: "no" })[P.debt] || "unknown";
  if (loans === "unknown" && askedKeys.some(k => /debt/.test(k))) { loans = "yes"; from.loans = "their worry"; }
  const inlawsHome = T.has("lives_with:in_laws") ? "yes" : IN ? "no" : "unknown";
  const parent = w => T.has(w + ":passed") ? "passed" : T.has(w + ":living") || (IN && IN[w] === "Living") ? "living" : "unknown";
  const siblings = T.has("siblings:none") ? "none" : T.has("siblings:some") || (IN && (IN.siblings || []).length) ? "some" : "unknown";
  const moneyControl = T.has("money_control:no") || (input.problems && input.problems.start_with && input.problems.start_with.money_control_note) ? "no" : IN ? "yes" : "unknown";
  return { work, relation, kids, loans, inlawsHome, mother: parent("mother"), father: parent("father"), siblings,
    partners: T.has("business:partners") ? "yes" : IN ? "no" : "unknown", business, moneyControl, privacy: T.has("lives_with:in_laws") || moneyControl === "no", gender: String(input.gender || P.gender || "").toLowerCase(), from, form: !!IN };
}

// the one line the gate reads: keep this format
function guideFactsLine(c) {
  const f = (k, v) => k + ": " + v + (c.from[k === "relationship" ? "relation" : k] ? " (from " + c.from[k === "relationship" ? "relation" : k] + ")" : "");
  return "Life facts the questions use: " + [f("work", c.work), f("business", c.business), f("relationship", c.relation), f("children", c.kids), f("loans", c.loans),
    "in-laws at home: " + c.inlawsHome, "decides own money: " + c.moneyControl, "mother: " + c.mother, "father: " + c.father, "siblings: " + c.siblings, "business partners: " + c.partners].join("; ") + ".";
}

// words that depend on the life; never a word the facts do not support
function guideWords(c) {
  const W = c.work;
  return {
    income: { job: "salary", business: "business income", homemaker: "household money", student: "pocket money", notworking: "money coming in" }[W] || "income",
    auth: { job: "your boss or seniors", business: "officials or big clients", homemaker: "elders at home", student: "the people who guide you" }[W] || "people in authority",
    atwork: { job: "at work", business: "in the business", homemaker: "in running the home", student: "in your studies" }[W] || "in your daily work",
    bpeople: c.partners === "yes" ? "partners, staff or suppliers" : "staff or suppliers",
    people: { job: "colleagues", business: c.partners === "yes" ? "partners, staff or suppliers" : "staff or suppliers", homemaker: "family members", student: "people your age" }[W] || "people around you",
    spouse: c.relation === "married" ? "your spouse" : c.relation === "committed" ? "your partner" : "the other person",
    inl: c.inlawsHome === "yes" ? "at home" : c.inlawsHome === "no" ? "on visits or calls" : "with the in-laws" };
}
const gFill = (s, w) => s.replace(/\{(\w+)\}/g, (m, k) => w[k] || m);

// planet x area questions (one concrete, open-ended check of a chart point). key = a plan-step pattern for "If yes".
const GQ = {
  money: {
    Sun: ["How much of the {income} goes on keeping up standing: functions, gifts, doing what is expected?", /cap|want/i],
    Moon: ["When you feel low or worried, what happens to your spending?", /24-hour|wait|write down|note every|log/i],
    Mars: ["How quickly are money decisions made: the same day, or after a cooling-off time?", /24-hour|wait/i],
    Mercury: ["How up to date are your bills, accounts and money papers?", /account|write down|log/i],
    Jupiter: ["How much money goes out to others (helping family, lending, social or religious giving) compared to what you can spare?", /lend|cap|giving/i],
    Venus: ["How much of the {income} goes on comfort: clothes, outings, things for the home?", /cap|want|shopping|no-shopping/i],
    Saturn: ["Which old bills, fees or repairs keep eating the {income}?", /clear|buffer|emergency/i],
    Rahu: ["Has money gone into a scheme, app, trading or offer that promised quick returns?", /verify|free|Financial Literacy/i],
    Ketu: ["How closely do you follow where the money goes each month?", /write down|log|account/i] },
  debt: {
    Mars: ["Was any loan taken in a hurry, or taken to pay another loan?", /loan|costliest|lender/i],
    Saturn: ["Which loans are old ones that keep rolling over?", /loan|lender/i],
    Moon: ["How much do the loan payments sit on your mind, day and night?", /loan|counsel/i],
    Jupiter: ["Was any loan taken on trust, without full paperwork?", /loan/i] },
  business: {
    Sun: ["Which licences, tax or government papers are pending?", /tax|licen/i],
    Moon: ["How much does the business swing between good months and empty ones?", /forecast|buffer/i],
    Mars: ["How often do disputes come up with {bpeople}?", /agreement|dispute|settle/i],
    Mercury: ["How late do customers pay, and how up to date are the accounts?", /dues|collect|account/i],
    Jupiter: ["How often do you give goods or credit on trust, without paperwork?", /dues|collect|credit/i],
    Venus: ["How much goes on the look of the place (decor, display) before sales justify it?", /stock/i],
    Saturn: ["Where do long hours go in, while growth stays slow?", /forecast/i],
    Rahu: ["Did you expand or invest fast on a promise of big returns?", /expand|forecast/i],
    Ketu: ["How is your own interest in the business these days?", /a^/i] },
  career: {
    Sun: ["How well is your work seen and credited by {auth}?", /visible|credit/i],
    Moon: ["How settled does your work feel: same role and line, or changing often?", /a^/i],
    Mars: ["How often do clashes come up with {auth} or {people}?", /conflict|settle/i],
    Mercury: ["Which of your skills are not being used {atwork}?", /course/i],
    Jupiter: ["Who guides you {atwork}: is there someone experienced you trust?", /mentor/i],
    Venus: ["How much do you enjoy the work itself, apart from the money?", /a^/i],
    Saturn: ["Where are you working hard but seeing results late?", /a^/i],
    Rahu: ["How restless are you to jump to something bigger, or abroad?", /a^/i],
    Ketu: ["How connected do you feel to the work you do now?", /a^/i] },
  marriage: {
    Sun: ["How are decisions made between you and {spouse}: together, or is there a pull over who decides?", /a^/i],
    Moon: ["How heard do you feel by {spouse}?", /a^/i],
    Mars: ["What happens when a small disagreement with {spouse} starts?", /a^/i],
    Mercury: ["How often do talks with {spouse} turn into misunderstandings?", /a^/i],
    Jupiter: ["How much do elders' views come between the two of you?", /a^/i],
    Venus: ["How much time is there for just the two of you, apart from duties?", /a^/i],
    Saturn: ["Where has duty or distance taken the place of warmth?", /a^/i],
    Rahu: ["What recent change (a move, a new job, outside pressure) has unsettled things between you?", /a^/i],
    Ketu: ["When things get hard, does one of you go quiet or withdraw?", /a^/i] },
  marriage_timing: {
    Sun: ["How much do family standing and status shape the choice?", /a^/i],
    Moon: ["How ready do you feel yourself, apart from the pressure around you?", /a^/i],
    Mars: ["When talks with a family start, what usually breaks them?", /a^/i],
    Mercury: ["Who is actively doing the search now, and how?", /a^/i],
    Jupiter: ["Who guides the search: elders, family or you?", /a^/i],
    Venus: ["When proposals come, what usually stops them?", /a^/i],
    Saturn: ["Which conditions set by the family slow the search?", /a^/i],
    Rahu: ["How open is the search to someone from outside your city or circle?", /a^/i],
    Ketu: ["How sure do you feel that you want marriage now?", /a^/i] },
  family: {
    Sun: ["How are decisions made at home, and who has the last word?", /a^/i],
    Moon: ["How much does tension at home stay on your mind when you are away from it?", /a^/i],
    Mars: ["What do arguments at home usually start over?", /a^/i],
    Mercury: ["How often do talks at home turn into misunderstandings?", /a^/i],
    Jupiter: ["Where do elders' views clash with yours?", /a^/i],
    Venus: ["How much disagreement is there about spending on the home?", /budget|cap/i],
    Saturn: ["How much of the duty at home falls on you?", /a^/i],
    Rahu: ["How much do outside opinions (relatives, neighbours) weigh on the home?", /a^/i],
    Ketu: ["When it gets hard at home, do you pull away?", /a^/i] },
  in_laws: {
    Sun: ["How are decisions made in the house, and who has the last word?", /a^/i],
    Moon: ["How long do comments {inl} stay on your mind?", /a^/i],
    Mars: ["What happens when a small issue comes up {inl}?", /a^/i],
    Mercury: ["How easy is it for you to say what you need {inl}?", /a^/i],
    Jupiter: ["Where do the elders' traditions clash with how you want to live?", /a^/i],
    Venus: ["When your ways or spending are commented on, how does it sit with you?", /a^/i],
    Saturn: ["Which duties do you carry {inl} without thanks?", /a^/i],
    Rahu: ["Where do you feel caught between people at home?", /a^/i],
    Ketu: ["How much do you keep your distance to avoid fights?", /a^/i] } };

// what the client can work on for each planet (short form of planet_persona "your part"), for "If yes"
const G_PART = { Sun: "make their own decisions and own the results", Moon: "name feelings early; worries on paper, not in the head", Mars: "slow down; settle, don't fight",
  Mercury: "check before they speak, send or sign", Jupiter: "generous within limits; nothing lent without paper", Venus: "enjoy with limits",
  Saturn: "pace themselves; clear old backlogs one by one", Rahu: "keep things in the open; check before they trust", Ketu: "stay present and connected" };

// persona effects worded for the life; null = drop (the fact it needs is not known)
function guideFit(text, c) {
  const job = c.work === "job", biz = c.work === "business", home = c.work === "homemaker";
  let t = String(text);
  if (/stomach|illness|disease/i.test(t)) return null;
  if (!job) t = t.replace(/office politics/i, "people working against you behind your back")
    .replace(/\bseniors\b/i, biz ? "officials or big clients" : home ? "elders at home" : "people in authority")
    .replace(/\bboss\b/i, biz ? "an official or big client" : home ? "an elder at home" : "someone in authority");
  if (/marriage|romance|partner feels/i.test(t) && !["married", "committed"].includes(c.relation)) return null;
  t = t.replace(/spouse or partners/i, c.relation === "married" ? (c.partners === "yes" ? "your spouse or partners" : "your spouse") : c.partners === "yes" ? "partners" : "family")
    .replace(/\bpartner feels\b/i, c.relation === "married" ? "spouse feels" : "partner feels");
  if (c.loans !== "yes") { if (/borrow/i.test(t)) return null; t = t.replace(/debts or disputes/i, "disputes").replace(/duties and debts/i, "duties"); }
  if (/\bfather or boss\b/i.test(t)) t = t.replace(/a father or boss/i, "a father figure or someone in authority");
  return t;
}

// past-period themes, by house, worded for the life (never parents, siblings or loans unless the facts allow)
function guideHouse(h, c) {
  return ({ 1: "your confidence and energy", 2: "family money", 3: c.siblings === "some" ? "your own efforts and your brothers or sisters" : "your own efforts", 4: "home life",
    6: c.loans === "yes" ? "loans, disputes or daily work" : "disputes or daily work", 9: "luck and guidance from elders",
    10: c.work === "job" ? "your job and standing" : c.work === "business" ? "the business and your standing" : "work and standing",
    11: "gains and friends", 12: "expenses or time away from home" })[h] || null;
}

// life areas the "not asked" section may raise only when the facts fit
const G_NA_NEEDS = { career_job: c => c.work === "job", business: c => c.work === "business", entrepreneurship: c => c.work === "business", leadership: c => ["job", "business"].includes(c.work),
  sales_negotiation: c => c.work === "business", competitive_exams: c => c.work === "student", public_image_online: c => ["job", "business"].includes(c.work), education_school: c => c.work === "student",
  higher_education: c => c.work === "student", siblings: c => c.siblings === "some", debt_loans: c => c.loans === "yes", in_laws: c => c.relation === "married",
  marriage_timing: c => c.relation === "single", rental_tenancy: () => false };

// which question bank a worry uses
function guideBank(areas, jgroup, c) {
  const keys = areas.map(a => a.key);
  if (jgroup === "debt" || (jgroup === "money" && keys.some(k => /debt/.test(k)) && c.loans === "yes")) return "debt+money";
  if (jgroup === "marriage") return keys.includes("marriage_timing") || c.relation === "single" || c.relation === "unknown" ? "marriage_timing" : "marriage";
  return jgroup;
}
function guideQuestion(bank, planet, c) {
  const W = guideWords(c);
  for (const b of bank === "debt+money" ? ["debt", "money"] : [bank]) { const e = GQ[b] && GQ[b][planet]; if (e) return { q: gFill(e[0], W), key: e[1] }; }
  return null;
}

// ================= numero.js : the numbers chapter of Part 2 (owner 9 Dec 2026) =================
// Design and review: reviews/2026-12-numerology/DESIGN.md. Indian practice: mulank, bhagyank, Chaldean name number with
// its compound (10-52), Lo Shu grid (the Indian way adds mulank and bhagyank), personal year and month, name, phone and
// vehicle checks. Sync rules (S1-S9) are built in: a number whose planet has a remedy in Part 1 is never "good" or "hard",
// the ruling planet of Favourable basics is never "hard", no new prayer, fast, daan or purchase, no second set of days
// or colours, months defer to the jyotish year, phone and vehicle shown by their last 4 digits only.
// Meanings below are our own short words for the popular readings (Cheiro, Book of Numbers 1926; common Lo Shu lore).

const NUM_PLANET = { 1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury", 6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars" };
// friendships: the classical planet table for the seven planets (same as the rest of the report), plus Rahu (4) and
// Ketu (7) rows with Cheiro's links 1-4 and 2-7. Two numbers are friends when either lists the other and neither is hostile.
const NUM_REL = { 1: { f: [2, 3, 4, 9], e: [6, 8] }, 2: { f: [1, 5, 7], e: [] }, 3: { f: [1, 2, 9], e: [5, 6] }, 4: { f: [1, 5, 6, 8], e: [2, 9] },
  5: { f: [1, 6], e: [2] }, 6: { f: [5, 8], e: [1, 2] }, 7: { f: [2, 3, 9], e: [] }, 8: { f: [5, 6, 4], e: [1, 2, 9] }, 9: { f: [1, 2, 3, 7], e: [5] } };
const numRel = (a, b) => { if (a === b) return "same"; const A = NUM_REL[a], B = NUM_REL[b];
  const en = A.e.includes(b) || B.e.includes(a), fr = A.f.includes(b) || B.f.includes(a); return en ? "enemy" : fr ? "friend" : "neutral"; };
const digitSum = s => String(s).replace(/\D/g, "").split("").reduce((a, d) => a + +d, 0);
const red9 = n => { while (n > 9) n = digitSum(n); return n; };

const NUM_NATURE = { 1: "independent and proud; likes to lead and to be first", 2: "sensitive, imaginative and caring; moods rise and fall", 3: "disciplined and ambitious; a natural teacher who dislikes taking orders",
  4: "unconventional and hard-working; questions rules and takes a changeful path that rewards adaptability", 5: "quick, adaptable and business-minded; loves change and contacts", 6: "charming and artistic; loves comfort, beauty and people",
  7: "thoughtful and inward; a researcher who needs time alone", 8: "serious and patient; works hard early and rises with time", 9: "energetic, brave and protective; quick to act and quick to anger" };
// Chaldean compounds (Cheiro's list, in our words, read as tendencies, never as events)
const COMPOUND = { 10: "rise and fall of fortune; your name carries confidence", 11: "a test of faith; keep your word and avoid shortcuts", 12: "giving a lot to others; guard your time", 13: "change and renewal; finish one thing before starting the next",
  14: "movement and dealings; check papers before you sign", 15: "charm and persuasion; use it honestly", 16: "a warning against overconfidence; plan before big moves", 17: "a star of peace; respect grows with time",
  18: "inner conflict; keep away from quarrels", 19: "a bright number; recognition through steady work", 20: "awakening; new purpose after a pause", 21: "a crown; reward after effort", 22: "a dreamer's number; check judgement with someone you trust",
  23: "help from seniors; good for working with people", 24: "help through love and people of standing", 25: "strength through experience", 26: "partnerships need care; take advice with caution", 27: "authority through your own ideas and work",
  28: "promise with contradictions; do not stand guarantee for others", 29: "uncertainty in dealings; trust slowly", 30: "a thinker's number; quiet strength", 31: "a solitary thinker; keep close bonds alive", 32: "communication and many contacts",
  33: "help through love and people of standing", 34: "strength through experience", 35: "partnerships need care; take advice with caution", 36: "authority through your own ideas and work", 37: "good friendships and partnerships", 38: "uncertainty in dealings; trust slowly",
  39: "a thinker's number; quiet strength", 40: "a solitary thinker; keep close bonds alive", 41: "communication and many contacts", 42: "help through love and people of standing", 43: "upheaval and change; steady plans protect you",
  44: "partnerships need care; take advice with caution", 45: "authority through your own ideas and work", 46: "good friendships and partnerships", 47: "uncertainty in dealings; trust slowly", 48: "a thinker's number; quiet strength",
  49: "a solitary thinker; keep close bonds alive", 50: "communication and many contacts", 51: "a fighter's number; advancement through effort", 52: "upheaval and change; steady plans protect you" };
const HARD_COMPOUND = new Set([11, 12, 16, 18, 22, 26, 28, 29, 35, 38, 43, 44, 47, 52]);
const LOSHU = [[4, 9, 2], [3, 5, 7], [8, 1, 6]];
const LOSHU_AREA = { 1: "self-expression and career", 2: "feelings and relationships", 3: "learning and planning", 4: "order and routine", 5: "balance and communication", 6: "home and care",
  7: "reflection and finishing", 8: "keeping promises and long-term effort", 9: "drive and courage" };
const LOSHU_HABIT = { 1: "say one clear thing you want each day, out loud or in writing", 2: "listen fully before you reply; call one close person each week", 3: "learn or read for 15 minutes a day",
  4: "keep a fixed daily routine with the same wake-up time", 5: "write a short to-do list each morning", 6: "keep one corner of your home tidy and do one caring thing for family each day",
  7: "sit quietly for 10 minutes a day and finish what you start", 8: "keep every promise on time; write deadlines in one place", 9: "take a daily walk or do some physical work" };
const LOSHU_LINES = [[[4, 9, 2], "thinking and planning"], [[3, 5, 7], "feelings and willpower"], [[8, 1, 6], "practical work and results"], [[4, 3, 8], "memory and learning"],
  [[9, 5, 1], "determination"], [[2, 7, 6], "action and follow-through"], [[4, 5, 6], "steady success (popularly called Raj Yog)"], [[2, 5, 8], "property and stability (popularly called the silver line)"]];
const PNUM_TXT = { 1: "new starts and fresh plans", 2: "patience, partnerships and cooperation", 3: "learning, expression and social life", 4: "hard work, order and foundations", 5: "change, travel and new contacts",
  6: "home, family and responsibility", 7: "study, rest and inner work", 8: "money matters, authority and results of past effort", 9: "completion and letting go" };

function loShu(day, month, year, mul, bhag) {
  const digits = (String(day) + String(month) + String(year)).replace(/0/g, "").split("").map(Number).concat([mul, bhag]);
  const count = {}; for (let n = 1; n <= 9; n++) count[n] = 0; for (const d of digits) count[d]++;
  return { count, missing: Object.keys(count).map(Number).filter(n => !count[n]), repeated: Object.keys(count).map(Number).filter(n => count[n] >= 3),
    full: LOSHU_LINES.filter(([L]) => L.every(n => count[n])), empty: LOSHU_LINES.filter(([L]) => L.every(n => !count[n])) };
}
const personalYear = (day, month, Y) => red9(digitSum(day) + digitSum(month) + digitSum(Y));
const personalMonth = (py, m) => red9(py + m);
function cleanPhone(s) { let d = String(s || "").replace(/\D/g, ""); if (d.length === 12 && d.startsWith("91")) d = d.slice(2); if (d.length === 11 && d.startsWith("0")) d = d.slice(1); return d.length === 10 ? d : null; }
function cleanPlate(s) { const d = String(s || "").replace(/\D/g, ""); return d.length >= 1 ? d : null; }
function chaldean(name) { let t = 0; for (const ch of String(name).toUpperCase()) if (CHALDEAN[ch]) t += CHALDEAN[ch]; return t; }
// spellings that sound the same: a->aa, e->ee, o->oo, i->ee, u->oo, final -ta/-ti -> -tha/-thi (no letters that change the sound)
function spellings(name) {
  const out = new Set(), w = String(name).trim(); if (!w) return [];
  const parts = w.split(/\s+/), first = parts[0], rest = parts.slice(1).join(" ");
  const join = f => (f.charAt(0).toUpperCase() + f.slice(1).toLowerCase()) + (rest ? " " + rest : "");
  const f = first.toLowerCase();
  for (let i = 1; i < f.length; i++) if (/[aeo]/.test(f[i]) && f[i + 1] !== f[i] && f[i - 1] !== f[i]) out.add(join(f.slice(0, i + 1) + f[i] + f.slice(i + 1)));   // a->aa, e->ee, o->oo
  { const m = f.match(/t([aeiou]+)$/); if (m) out.add(join(f.replace(/t([aeiou]+)$/, "th$1"))); }   // Jyoti -> Jyothi, Preeti -> Preethi (accepted spellings)
  if (/a$/.test(f)) out.add(join(f + "a"));
  out.add(join(f.replace(/i(?!e)/, "ee"))); out.add(join(f.replace(/u/, "oo"))); out.delete(join(f)); out.delete(w);
  return [...out].filter(x => x.split(" ")[0].length <= f.length + 2);
}

// ctx: { inp, R, mul, bhag, planP (planets with a Part 1 remedy), basicsP, careYear, debt, minor, IN, yearRows }
function numbersChapter(ctx) {
  const { inp, mul, bhag, basicsP, debt, minor, IN } = ctx;
  if (!inp.date || !mul || !bhag) return null;
  const [Y0, M0, D0] = inp.date, pm = n => NUM_PLANET[n];
  // one verdict per planet: the jyotish reading decides first (ctx.jy: planet -> {cls: plan|conduct|enough|support|neutral}),
  // numerology friendship only decides for planets jyotish leaves neutral (judges 9 Dec 2026)
  const jy = p => (ctx.jy && ctx.jy(p)) || { cls: ctx.planP && ctx.planP.has(p) ? "plan" : "neutral" };
  const L0 = loShu(D0, M0, Y0, mul, bhag);
  const cls = n => { const j = jy(pm(n)).cls; return j !== "neutral" ? j : L0.count[n] >= 3 ? "enough" : "neutral"; };
  const inPlan = n => ["plan", "conduct", "enough", "leave"].includes(cls(n));
  const CLS_TXT = { plan: "has its remedy in your plan", conduct: "is handled by everyday conduct in your plan", enough: "is already strong enough in you", leave: "is steady and best left as it is" };
  const lookedTxt = n => "its planet, " + pm(n) + ", " + CLS_TXT[cls(n)];
  const bl = [], looked = n => lookedTxt(n) + ", so read this as your nature, not as something to increase";
  // 1. core numbers
  const daily = IN && IN.daily_name && IN.daily_name.trim().toLowerCase() !== String(inp.name || "").trim().toLowerCase() ? IN.daily_name.trim() : null;
  const nm = daily || inp.name || "", nmTot = nm ? chaldean(nm) : 0, nmN = nmTot ? red9(nmTot) : null;
  const fullTot = daily && inp.name ? chaldean(inp.name) : 0;
  const core = [
    "**Birth number (mulank) " + mul + " · " + pm(mul) + ":** by nature " + NUM_NATURE[mul] + "." + (inPlan(mul) ? " " + cap1(looked(mul)) + "." : ""),
    "**Destiny number (bhagyank) " + bhag + " · " + pm(bhag) + ":** the direction life pushes you in: " + NUM_NATURE[bhag] + "." + (inPlan(bhag) && bhag !== mul ? " " + cap1(looked(bhag)) + "." : ""),
    { same: "Both numbers belong to " + pm(mul) + ", so its nature shows strongly.", friend: "Your two numbers are friendly, so your nature and your direction support each other.", neutral: "Your two numbers are neutral to each other; each works in its own lane.", enemy: "Your two numbers pull differently: what you are and where life pushes you differ. That gives range once you balance the two." }[numRel(mul, bhag)]];
  if (fullTot) core.push("**Name number of your full name \"" + inp.name + "\": " + red9(fullTot) + " · " + pm(red9(fullTot)) + "** (Chaldean total " + fullTot + "; this is the number in Part 3). Numerology reads the name you are called by every day, so the line below uses that name.");
  if (nmN) core.push("**Name number " + nmN + " · " + pm(nmN) + "** (Chaldean, from \"" + nm + "\"" + (daily ? ", the name you told us you use every day" : "") + ", total " + nmTot + "): " + (COMPOUND[nmTot] ? "the compound " + nmTot + " is popularly read as " + COMPOUND[nmTot] + ". " : "the single number " + nmTot + ", read as it stands. ") +
    (inPlan(nmN) ? cap1(lookedTxt(nmN)) + "." : cls(nmN) === "support" ? "Its planet, " + pm(nmN) + ", is a support in your chart, so the name helps you." : null));
  bl.push({ t: "p", x: "**Your three main numbers**" }, { t: "list", items: core });
  // 2. Lo Shu grid
  const L = L0;
  bl.push({ t: "p", x: "**Your Lo Shu grid.** The digits of your birth date placed in the 3×3 square; the Indian way also adds your birth and destiny numbers. Zeros are left out. A dash means the number is missing." },
    { t: "table", head: ["Left", "Centre", "Right"], rows: LOSHU.map(r => r.map(n => L.count[n] ? String(n).repeat(L.count[n]) : "–")) });
  const gl = [];
  if (L.full.length) gl.push("**Strong lines:** " + L.full.map(x => x[1]).join("; ") + ".");
  if (L.repeated.length) gl.push("**Repeated numbers:** " + L.repeated.map(n => n + " (" + LOSHU_AREA[n] + ")").join(", ") + ": strong in you; keep them from running to excess.");
  if (L.missing.length) gl.push("**Missing numbers, and one free habit for each** (a habit builds the quality, not the planet, so it never adds to a planet your plan keeps steady): " + L.missing.map(n => n + " (" + LOSHU_AREA[n] + "): " + LOSHU_HABIT[n]).join("; ") + ".");
  if (L.empty.length) gl.push("**Lines to build:** " + L.empty.map(x => x[1]).join("; ") + ". The habits above build them.");
  bl.push({ t: "list", items: gl });
  // 3. every number 1-9 in exactly one group; jyotish verdict first, numerology friendship only for neutral planets
  const well = [], less = [], plain = [], kept = { plan: [], conduct: [], enough: [], leave: [] };
  const numVerdict = n => { const a = numRel(n, mul), b = numRel(n, bhag); return (a === "friend" || a === "same") && b !== "enemy" ? "well" : (a === "enemy" || b === "enemy") ? "less" : "plain"; };
  for (let n = 1; n <= 9; n++) { const k = cls(n); if (kept[k]) { kept[k].push(n); continue; } if (k === "support") { well.push(n); continue; }
    const v = numVerdict(n); (v === "less" && pm(n) === basicsP ? plain : v === "well" ? well : v === "less" ? less : plain).push(n); }
  const grp = [["Numbers that sit well with you", well], ["Numbers that sit less well", less], ["Neutral numbers", plain], ["Numbers whose planet has its remedy in your plan (neither good nor bad here)", kept.plan],
    ["Numbers whose planet is handled by conduct in your plan (neither good nor bad here)", kept.conduct], ["Numbers already strong enough in you (no need to add more)", kept.enough], ["Numbers whose planet is steady and best left as it is (neither good nor bad here)", kept.leave]].filter(g => g[1].length);
  bl.push({ t: "p", x: "**All nine numbers, one place each.** Where your chart has already judged a planet, its number follows that judgement; the others follow your birth and destiny numbers." },
    { t: "list", items: grp.map(([h, a]) => "**" + h + ":** " + a.map(n => n + " (" + pm(n) + ")").join(", ") + ".").concat(["These groups are used below for the name, phone and vehicle checks. Never pick a date by number over the dates in your plan."]) });
  // 4. personal year and months (Jan to Dec), deferring to the jyotish year
  const nowY = inp.nowY || new Date().getFullYear(), nowM = inp.nowM || (new Date().getMonth() + 1);
  const py = personalYear(D0, M0, nowY), py2 = personalYear(D0, M0, nowY + 1);
  const care = ctx.careYears || {};
  const pyLine = (n, Y) => { const push = [1, 5, 8].includes(n);
    return "**" + Y + ": personal year " + n + "**, a year of " + PNUM_TXT[n] + "." + (push && care[Y] ? " " + care[Y] + ", so use it to prepare in small steps, not for big new moves." : "") + (n === 8 && debt ? " With your loans: results go first to repaying, never to new borrowing." : ""); };
  bl.push({ t: "p", x: "**Your personal year** (numerology counts the calendar year, January to December; the year chart in your jyotish reading runs birthday to birthday, so the two can change at different times)." },
    { t: "list", items: [pyLine(py, nowY), pyLine(py2, nowY + 1)] });
  const months = []; for (let k = 0; k < 12; k++) { const m = ((nowM - 1 + k) % 12) + 1, Y = nowY + Math.floor((nowM - 1 + k) / 12), n = personalMonth(personalYear(D0, M0, Y), m);
    const row = (ctx.yearRows || []).find(r => r.Y === Y && r.m === m), hold = row && row.overall === "care";
    const key = Y + "-" + String(m).padStart(2, "0"), dated = (ctx.planDates || []).some(d => String(d).startsWith(key));
    months.push("**" + MONTHS[m - 1] + " " + Y + ":** " + PNUM_TXT[n] + (hold && [1, 5, 8].includes(n) ? "; your jyotish month says go steady, so prepare rather than start" : "") + (n === 8 && debt ? "; any extra money goes to the costliest loan" : "") + (dated ? "; your plan has dated steps this month (Part 1), and they come first" : "") + "."); }
  bl.push({ t: "p", x: "**Your personal months** (themes, not events; where the jyotish month and the number differ, the jyotish month comes first):" }, { t: "list", items: months });
  // 5. name check (adults only; the name used every day; never legal documents)
  const enemyBoth = n => numRel(n, mul) === "enemy" && numRel(n, bhag) === "enemy";
  if (nmN && !minor) {
    const good = n => well.includes(n);
    let x = "**Name check** (\"" + nm + "\", the name you use every day): ";
    if (less.includes(nmN) && enemyBoth(nmN)) { const alt = spellings(nm).map(s => [s, chaldean(s)]).filter(([, t]) => good(red9(t)) && !HARD_COMPOUND.has(t)).slice(0, 2);
      x += "its number pulls against both your main numbers. " + (alt.length ? "If you like, try a spelling that sounds the same for your social media, visiting card or new signatures: " + alt.map(([s, t]) => s + " (" + t + "/" + red9(t) + ")").join(" or ") + "." : "No simple same-sounding spelling fits better, so keep your name as it is.");
    } else x += inPlan(nmN) ? lookedTxt(nmN) + ", so no change is needed." : less.includes(nmN) ? "its number pulls a little against one of your main numbers but not both, so no change is needed." : "it fits you; no change needed.";
    bl.push({ t: "p", x: x + " Do not change legal documents for numerology." });
  }
  // 6. phone and vehicle (last 4 digits only; never "buy a new number")
  const judge = (label, digits) => { const n = red9(digitSum(digits)), tail = digits.slice(-4);
    const v = inPlan(n) ? "neither good nor bad, as " + lookedTxt(n) : well.includes(n) ? "fits you well" : less.includes(n) ? "pulls a little against your main numbers" : "neutral for you";
    return "**" + label + " ending " + tail + ":** " + (label === "Mobile number" ? "all 10 digits (only the last 4 are shown here) add up to " : "all the digits of the plate (only the last 4 are shown here) add up to ") + n + " (" + pm(n) + "): " + v + "." + (less.includes(n) ? " No need to change it." + (well.length ? " If you change it anyway one day, totals of " + well.join(", ") + " suit you." : "") : ""); };
  const ph = cleanPhone(IN && IN.phone), pl = cleanPlate(IN && IN.vehicle), pv = [];
  if (ph) pv.push(judge("Mobile number", ph)); else if (IN && IN.phone) pv.push("**Mobile number:** could not read a 10-digit number, so it is not checked.");
  if (pl) pv.push(judge("Vehicle number", pl) + " Letters on the plate are not counted.");
  if (pv.length) bl.push({ t: "p", x: "**Your phone and vehicle numbers**" }, { t: "list", items: pv });
  bl.push({ t: "list", items: ["**LEFT OUT · Crystals, feng-shui items, paid number changes:** not advised. They cost money and add nothing your free habits do not; in our practice the plan and the habits above are enough."] },
    { t: "note", kind: "info", x: "Numerology is a popular system, separate from classical Jyotish. Where they seem to differ, your jyotish plan in Part 1 comes first." });
  const fact = d => { if (!d) return null; const n = red9(digitSum(d)); return { n, tail: d.slice(-4), v: inPlan(n) ? "plan" : well.includes(n) ? "well" : less.includes(n) ? "less" : "neutral" }; };
  return { bottom: "your numbers describe your nature and the themes of each year; they never change your plan, and they never ask you to spend money.", blocks: bl,
    facts: { mul, bhag, py, py2, nowY, missing: L.missing, phone: fact(ph), vehicle: fact(pl), name: nmN && !minor ? { n: nmN, v: inPlan(nmN) ? "plan" : less.includes(nmN) && enemyBoth(nmN) ? "change" : "fits" } : null } };
}

// ================= fullread.js : Part 2 "Your full reading" (owner 8 Dec 2026: one long report, like AstroSage) =================
// Design: reviews/2026-12-full-report/DESIGN.md (reviewed). Rules built in, not left to style:
//  - one verdict per planet and area, taken from the plan's own decision (balance layer and Part 1 cards): Part 2 never
//    contradicts Part 1;
//  - debt guard: when the client has loans, every money-positive line carries "after the loans are cleared; never a
//    reason to borrow", and no month is just "Good" for money;
//  - no death, disease, accident, divorce, conception or health timing; no gems or costly pujas advised;
//  - a "not a guarantee" footer under every prediction chapter.
// Text tables are plain-language summaries of classical meanings (BPHS ch. 3-4 for signs and lagnas, Phaladeepika 9
// for the Moon, common nakshatra lore after Brihat Samhita / Muhurta Chintamani for star natures). Our own words.

const FR_LAGNA = [
  "Aries rising: quick, brave and direct. You start things fast and like to lead. Money comes through your own drive and initiative; it also goes fast when you act in a hurry. Work that rewards action suits you: your own venture, sales, property, sport or technical work. Watch: impatience and decisions made in anger.",
  "Taurus rising: steady, patient and practical, with an eye for quality and comfort. You build slowly and keep what you build. Money grows through patience, saving and trade in goods. Work in finance, food, fashion, design, land or anything that needs reliability suits you. Watch: stubbornness and comfort spending.",
  "Gemini rising: quick-minded, talkative and curious. You learn fast and juggle many things. Money comes through communication, trade, contacts and skill with numbers or words. Work in sales, media, teaching, writing, IT or brokerage suits you. Watch: scattered effort and too many deals at once.",
  "Cancer rising: caring, protective and sensitive, close to family and home. You read people's moods well. Money grows through steady service, property, food or anything that looks after people. Watch: mood-led spending and taking on others' worries.",
  "Leo rising: confident, generous and proud, with natural authority. You want to be respected for your own work. Money comes through leadership, government links, management or your own name in business. Watch: ego clashes and spending to keep up appearances.",
  "Virgo rising: careful, analytical and service-minded. You notice details others miss. Money comes through skill, accounts, health or service work, trade and planning. Watch: over-thinking, worry and being too critical of yourself.",
  "Libra rising: balanced, charming and fair, at your best in partnership. You value harmony and good taste. Money comes through partnerships, trade, design, fashion, law or anything that needs diplomacy. Watch: indecision, comfort spending and agreeing to keep the peace.",
  "Scorpio rising: intense, private and determined. You go deep and do not give up. Money comes through research, hidden resources, insurance, medicine, engineering or other people's money handled well. Watch: suspicion, secrecy and holding grudges.",
  "Sagittarius rising: open, optimistic and principled, a natural teacher. You like freedom and meaning. Money comes through teaching, advice, law, travel, religion or trade over distances. Watch: over-promising and taking risks on faith.",
  "Capricorn rising: disciplined, practical and ambitious. You rise slowly and steadily through hard work. Money comes through organisation, long-term work, government, manufacturing or land. Watch: rigidity and carrying everything yourself.",
  "Aquarius rising: independent, inventive and fair to all. You think differently and care about groups and causes. Money comes through networks, technology, science or work that serves many people. Watch: detachment and stubborn ideas.",
  "Pisces rising: kind, imaginative and spiritual, with a soft heart. You feel deeply and help easily. Money comes through service, creative work, teaching, healing or foreign links. Watch: being too trusting, lending, and avoiding hard decisions." ];
const FR_MOON = [
  "Moon in Aries: an energetic, impatient mind; feelings flare and pass quickly. You recover fast and like to act on what you feel.",
  "Moon in Taurus (its best sign): a calm, steady mind that values security and comfort. Feelings run deep and change slowly.",
  "Moon in Gemini: a busy, curious mind that needs talk and variety. Restlessness eases when you write things down.",
  "Moon in Cancer (its own sign): a caring, emotional and protective mind, strongly tied to home and mother.",
  "Moon in Leo: a proud, warm and generous mind that needs to be appreciated. Hurt pride is the main source of upset.",
  "Moon in Virgo: an analytical, careful mind that likes order. Worry comes from over-thinking; useful work calms it.",
  "Moon in Libra: a mind that seeks balance, beauty and harmony with others. Conflict unsettles you more than most.",
  "Moon in Scorpio (its weakest sign): an intense, private and deep-feeling mind. Feelings are strong and kept inside; trust is earned slowly.",
  "Moon in Sagittarius: an optimistic, idealistic mind that needs meaning and freedom. Faith and learning lift your mood.",
  "Moon in Capricorn: a practical, reserved and duty-bound mind. You hold feelings back and carry responsibility early.",
  "Moon in Aquarius: an independent, thoughtful mind that cares about people in general and needs its own space.",
  "Moon in Pisces: a sensitive, imaginative and compassionate mind. You absorb others' moods; quiet time restores you." ];
// nakshatra nature (27), our plain summary of the traditional nature and ruling deity's quality
const FR_NAK = [
  "quick to act and quick to help; a healer's and pioneer's energy", "strong-willed, responsible and able to carry heavy loads", "sharp, purifying and direct; strong drive to cut through problems",
  "creative, attractive and growth-minded; loves beauty and comfort", "gentle, curious and searching; always looking for something better", "intense and transforming; storms come before clarity",
  "kind, hopeful and resilient; things return and renew for you", "nourishing and dutiful; a protector and adviser by nature", "deep, clever and persuasive; strong instincts, needs to use them honestly",
  "proud of family and roots; a sense of tradition and authority", "warm, pleasure-loving and creative; enjoys rest and relationships", "loyal, generous and dependable in partnerships and friendship",
  "skilled with the hands, practical and resourceful; craft and dexterity", "artistic and design-minded; likes to build beautiful things", "independent and flexible like the wind; does well in trade and travel",
  "goal-driven and determined; reaches targets step by step", "devoted and friendly; succeeds through cooperation and loyalty", "protective, senior-minded and capable; takes charge in difficulty",
  "goes to the root of things; breaks old patterns to rebuild", "invincible spirit and conviction; persuasive and purposeful", "steady, principled and lasting victory through patience",
  "a good listener and learner; gains through knowledge and connection", "rhythmic, prosperous and musical; does well in groups", "healing and secretive; solves problems others give up on",
  "intense and idealistic; strong willpower for a cause", "calm, wise and deep; good at holding steady in storms", "nourishing and gentle; a guide who helps others safely across" ];
const FR_HOUSE0 = ["", "self, body and nature", "family money, savings and speech", "courage, effort, siblings and skills", "home, mother, property and inner peace",
  "children, learning, intelligence and past merit", "debts, rivals, daily work and routine", "marriage, partners and clients", "sudden events, research, shared money and inner change",
  "luck, father, teachers and dharma", "career, status and public life", "gains, income, friends and wishes", "expenses, foreign lands, sleep and letting go"];
const FR_SIGN_DIG = { exalted: "in its best sign (exalted)", "own sign": "in its own sign", own: "in its own sign", moolatrikona: "in its favourite sign", moolatrikona_sign: "in its favourite sign",
  debilitated: "in its weakest sign", "friend's sign": "in a friendly sign", friend: "in a friendly sign", "enemy's sign": "in an uncomfortable sign", enemy: "in an uncomfortable sign", "neutral sign": "in a neutral sign", neutral: "in a neutral sign" };
// glossary for the few terms Part 2 keeps
const FR_GLOSS = [["Lagna (rising sign)", "the sign rising in the east at birth; it sets all twelve houses"], ["House", "one of twelve life areas counted from the lagna"],
  ["Lord of a house", "the planet that rules the sign in that house"], ["Mahadasha / sub-period", "the long planetary period you are in, and the shorter period inside it"],
  ["Sade Sati", "the 7.5 years when Saturn passes over and around your Moon sign"], ["Yoga", "a classical combination of planets"], ["Retrograde", "a planet that appears to move backwards; tradition reads its results as delayed or reviewed"]];

function fullReading(ctx) {
  const { R, Q, K, prof, cards, groups, week, BAL, hidden, IN, secular } = ctx, c = R.chart || {}, P = c.planets || {};
  const TAGS = new Set((IN && IN.tags) || []);
  if (!c.houses || !c.asc) return [];
  const out = [], debt = prof.debt === "yes" || !!(IN && (IN.tags || []).includes("loans:yes")) || (Q.areas || []).some(a => /debt/.test(a.key));
  const GUARD = "after the loans are cleared; never a reason to borrow or to spend ahead of the money";
  const sec = (id, title, hi, bottom, blocks, pred) => { blocks = blocks.filter(Boolean); if (!blocks.length) return;
    out.push({ id: "fr_" + id, ch: "fr_" + id, title, hi, eyebrow: "Part 2 · Your full reading", blocks: [{ t: "p", x: "**Bottom line:** " + bottom }].concat(blocks, pred ? [{ t: "note", kind: "info", x: PRED_FOOT }] : []) }); };
  const KS = (K.strength && K.strength.planets) || {}, WN = (Q.why_not && Q.why_not.planets) || [];
  const stateOf = p => (WN.find(x => x.planet === p) || {}).state || null;
  const weekP = new Set([...(ctx.planPl || []), ...week.map(r => r.planet)].filter(Boolean));
  for (const cd of cards) for (const r of (cd.rem || [])) { const m = String(r.x || r.text || "").match(/^(?:Support|Calm|Strengthen)(?: the)? (Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b/); if (m) weekP.add(m[1]); }
  const faultP = new Set(groups.flatMap(G => G.j ? G.j.lines.map(l => l.planet) : []));
  // ONE verdict per planet (the plan's own decision first; the strength table only for planets the plan does not touch)
  const verdictOverride = {};
  const verdict = p => { if (verdictOverride[p]) return verdictOverride[p]; const st = stateOf(p);
    if (weekP.has(p)) return "bears on your questions; its remedy is in your plan";
    if (faultP.has(p)) return "presses on your questions (Part 1 shows where); handled by conduct";
    return { calm: "presses on your questions; handled by conduct for now", channel: "shows a little too much in your life; your plan puts it to use", line: "is right at the enough line; kept steady by conduct",
      strengthen: "needs support", strong: "is one of your supports", leave: "is steady; best left as it is", block_cross: "is left as it is (building it would pull other areas down)",
      block_dusthana: "is left as it is (building it would also build a hard house)" }[st] || ({ "works for you": "is one of your supports", "neutral for you": "is neutral for you", "works against you": "needs care in your chart" }[(KS[p] || {}).role] || "is neutral for you"); };
  const strWord = p => P[p] && P[p].dignity === "debilitated" ? ((KS[p] || {}).why || []).some(w => /repaired|neecha/i.test(w)) ? "weak sign, partly repaired" : "weak sign" : ({ strong: "strong", good: "good", average: "average", weak: "low" })[(KS[p] || {}).word] || (KS[p] || {}).word || "average";
  const money = t => t;   // the guard is now one note per chapter (judges: once, not 15 times), added in the last pass and gated
  const asc = c.asc.sign, moon = P.Moon, nk = NAK[moon.nak] || [];
  const FR_HOUSE = FR_HOUSE0.slice(); if (!(prof.kids === "yes" || TAGS.has("kids:yes"))) FR_HOUSE[5] = "learning, creativity, intelligence and past merit"; if (TAGS.has("siblings:none")) FR_HOUSE[3] = "courage, effort and skills";

  // 0. at a glance (the five points a client remembers)
  const helper = ctx.helper && !weekP.has(ctx.helper) && !faultP.has(ctx.helper) ? ctx.helper : null;   // the same helper Part 1 names
  if (helper) verdictOverride[helper] = "is your strongest support";
  const md = R.chart.dashas ? periodAt(R.chart.dashas, R.nowMs) : null, ad = md ? periodAt(subPeriods(md), R.nowMs) : null;

  // 1. who you are
  sec("who", "Who you are", "आप कौन हैं", "your rising sign sets your nature, your Moon sign your mind, your birth star your instincts.", [
    { t: "p", x: "**Your rising sign (lagna): " + SIGNS[asc] + " (" + SIGNS_HI[asc] + ").** " + FR_LAGNA[asc] },
    { t: "p", x: "**Your ruling planet: " + SIGN_LORD_NAME(asc) + ",** in your " + ord(P[SIGN_LORD_NAME(asc)].house) + " house (" + FR_HOUSE[P[SIGN_LORD_NAME(asc)].house] + "). Your own energy goes most naturally into these matters; " + SIGN_LORD_NAME(asc) + " " + verdict(SIGN_LORD_NAME(asc)) + "." },
    { t: "p", x: "**Your Moon sign: " + SIGNS[moon.sign] + " (" + SIGNS_HI[moon.sign] + ").** " + cap1(FR_MOON[moon.sign].replace(/^Moon in [^:]+: /, "")) + " Your Moon sits in your " + ord(moon.house) + " house, so " + FR_HOUSE[moon.house] + " stay close to your heart." },
    { t: "p", x: "**Your birth star (nakshatra): " + nk[0] + " (" + nk[1] + "), pada " + moon.pada + ".** Ruled by " + nk[2] + ". By nature: " + FR_NAK[moon.nak] + "." },
    { t: "p", x: "**Sun in " + SIGNS[P.Sun.sign] + ",** in your " + ord(P.Sun.house) + " house: your will and sense of self show most through " + FR_HOUSE[P.Sun.house] + "." }]);

  // 2. your planets: one line each, one verdict (no bare scores)
  sec("planets", "Your nine planets", "आपके नौ ग्रह", "where each planet sits, how strong it is, and what it means for your questions.", [
    { t: "list", items: PL.map(p => { const pl = P[p], dg = FR_SIGN_DIG[pl.dignity] || "";
      const pih = (PIH[p] && PIH[p][pl.house - 1]) || "";
      return "**" + p + "** in " + SIGNS[pl.sign] + (dg ? ", " + dg : "") + ", your " + ord(pl.house) + " house (" + FR_HOUSE[pl.house] + ")" + (pl.retro && !["Rahu", "Ketu"].includes(p) ? ", retrograde" : "") + ". "
        + (debt && [2, 11].includes(pl.house) && /gain|money|wealth|earn/i.test(pih) ? money(cap1(pih)) : cap1(pih).replace(/\.?$/, ".")) + " " + (KS[p] ? "Strength: " + strWord(p) + "; it " : "It ") + verdict(p) + "."; }) }]);

  // 3. your houses: what each life area does and where its lord takes it
  const HL = (K.house_lords || []).slice().sort((a, b) => a.house - b.house);
  if (HL.length) sec("houses", "Your twelve houses", "बारह भाव", "each life area, its ruling planet, and where that planet takes the area.", [
    { t: "list", items: HL.map(h => { const asked = (Q.areas || []).some(a => FR_HOUSE_KEYS[h.house] && FR_HOUSE_KEYS[h.house].test(a.key));
      let line = "**" + ord(h.house) + " house, " + cap1(FR_HOUSE[h.house]) + "** (" + h.sign + ", ruled by " + h.lord + " in your " + ord(h.in) + "): " + h.text.replace(/life path grow\b/, "life path grows").replace(/\.?$/, ".");
      if (asked) line += " This is one of the areas you asked about: what to do is in Part 1.";
      if (debt && [2, 11].includes(h.house) && h.verdict === "good") line = money(line);
      return line; }) }]);

  // 4. yogas in plain words (money yogas carry the debt guard; popular rules named as popular)
  const YG = (K.yogas || []).filter(y => y.kind !== "pattern" && y.level !== "pattern" && y.level !== "cancelled" && String(y.meaning || "").trim() && !/mangal/i.test(y.name) && (y.members || []).length)
    .map(y => /daridra/i.test(y.name) ? Object.assign({}, y, { name: "Money-planning pattern" }) : y);
  if (YG.length) sec("yogas", "Special combinations (yogas)", "योग", "classical combinations in your chart, and how strongly each one works.", [
    { t: "list", items: YG.map(y => { const lvl = { strong: "works strongly", moderate: "works moderately", mild: "a mild effect", popular: "a popular rule, not in the classical texts" }[y.level] || y.level;
      let t = "**" + y.name.replace(/\s*\(.*\)$/, "") + "** (" + (y.members || []).join(" and ") + "; " + lvl + "): " + cap1(String(y.meaning || "").replace(/\.$/, "")) + ".";
      if (/dhana|money/i.test(y.name + y.meaning)) t = money(t);
      return t; }) }]);

  // 5. life areas: lifetime promise; the asked areas take Part 1's verdict
  const lifeS = R.sections.find(x => x.id === "life"), tones = lifeS && lifeS.blocks.find(b => b.t === "tones");
  if (tones) {
    const cardFor = label => { for (let i = 0; i < groups.length; i++) if (groups[i].areas.some(a => (FR_LIFE_KEYS[label] || /^$/).test(a.key))) return cards[i]; return null; };
    const items = tones.items.map(t => { const cd = cardFor(t.label); let tone = t.tone, line = t.line.replace(/ How sure: \w+\./, "");
      if (cd) { tone = { good: "good", mixed: "mixed", care: "care", split: "care" }[cd.tone] || tone; line += " You asked about this: Part 1 reads it as " + (CTONE[cd.tone] || "").toLowerCase() + " for you now, and gives the steps."; }
      if (debt && /money|gains|income/i.test(t.label)) line = money(line);
      const tip = prof.work === "business" ? String(t.tip || "").replace(/Keep seniors informed in writing\./, "Keep key clients and suppliers informed in writing.") : t.tip;
      return Object.assign({}, t, { tone, line, tip }); });
    sec("life", "Your life, area by area", "जीवन के क्षेत्र", "what your chart promises over a lifetime in each area; what to do now is in Part 1.", [{ t: "tones", items },
      K.work && prof.work !== "business" ? { t: "p", x: "**Work direction:** your chart points to " + K.work.direction + "." } : K.work ? { t: "p", x: "**Business direction:** your chart favours " + K.work.direction + " (for new lines within your present work; not a reason to change or start a business)." } : null,
      K.marriage && prof.relation === "married" ? { t: "p", x: "**Marriage:** " + K.marriage.lord_text + " Read this for harmony, not timing." } : K.marriage && prof.relation === "single" ? { t: "p", x: "**Marriage:** your 7th house is " + K.marriage.seventh_sign + ", ruled by " + K.marriage.seventh_lord + ". " + K.marriage.lord_text } : null,
      K.children && prof.kids === "yes" ? { t: "p", x: "**Children:** your 5th house is " + K.children.fifth_sign + ", ruled by " + K.children.fifth_lord + " in your " + ord(K.children.lord_in) + " house; read it for your bond with your children and their learning." } : null,
      { t: "p", x: "**Health:** read for care only, never judged from the chart; see a doctor for anything medical." }]);
  }

  // 6. your money (lifetime, now, months, periods)
  const mo = fullMoney({ R, Q, K, P, c, debt, GUARD, verdict, money, cards, groups, md, ad });
  if (mo) sec("money", "Your money", "आपका धन", mo.bottom, mo.blocks, true);

  // 7. year ahead (month by month, one verdict per cell, no health column)
  const yr = fullYear({ R, Q, debt, cards, groups });
  if (yr) sec("year", "Your year ahead", "आने वाला वर्ष", yr.bottom, yr.blocks, true);

  // 8. your periods (all sub-periods of the current mahadasha, the next mahadasha, the life timeline)
  if (md) {
    const owns = p => c.houses.filter(h => h.lord === p).map(h => h.n), themes = p => owns(p).concat([P[p].house]).filter((x, i, A) => A.indexOf(x) === i).map(h => FR_HOUSE[h]);
    const per = p => p + " brings forward " + andList(themes(p), ", ") + "; in your chart " + p + " " + verdict(p) + ".";
    const ads = subPeriods(md).filter(x => x.end > R.nowMs);
    sec("periods", "Your periods (dasha)", "आपकी दशा", "the planetary period you are in, every sub-period ahead in it, and what each one brings.", [
      { t: "p", x: "**Now: " + md.lord + " mahadasha, " + fmtMonth(md.start) + " to " + fmtMonth(md.end) + ".** " + MD_TXT[md.lord] + " " + per(md.lord) },
      { t: "p", x: "**Sub-periods ahead in it:**" },
      { t: "list", items: ads.map(a => "**" + md.lord + " – " + a.lord + "** (" + fmtMonth(a.start) + " to " + fmtMonth(a.end) + ")" + (ad && a.lord === ad.lord && a.start === ad.start ? " (now)" : "") + ": " + per(a.lord)) },
      (() => { const i = R.chart.dashas.indexOf(md), nx = R.chart.dashas[i + 1]; return nx ? { t: "p", x: "**Next: " + nx.lord + " mahadasha from " + fmtMonth(nx.start) + ".** " + MD_TXT[nx.lord] + " " + per(nx.lord) } : null; })(),
      K.yogini ? { t: "p", x: "**Second system (Yogini dasha):** " + K.yogini.lord + "'s period runs until " + fmtMonth(Date.parse(K.yogini.end)) + ", adding " + PL_KEY[K.yogini.lord] + " as a background theme." } : null,
      debt ? { t: "p", x: "**With loans:** a stronger period is the time to clear debt faster, not to take new loans." } : null], true);
  }

  // 8b. periods at three levels and each planet's full working (src/mechanism.js; owner 9 Dec 2026)
  const cat = fullCatalogue({ Q, week: [...weekP].map(p => ({ planet: p })), BAL, P, secular, verdict, facts: { partnered: prof.relation === "married" || prof.relation === "committed", fatherPassed: TAGS.has("father:passed"), motherPassed: TAGS.has("mother:passed"), noSiblings: TAGS.has("siblings:none") } });
  out.push(...mechanismChapters({ K, P, R, verdict, weekP, faultP, KS, prof, debt, Q, cat, FR_HOUSE, secular, cards }));

  // 9. doshas, checked one by one (popular rules named as popular; never fear)
  sec("doshas", "Doshas, checked one by one", "दोष जाँच", "the doshas people ask about, a clear yes or no for each, and what to do.", [{ t: "list", items: fullDoshas({ R, P, c, K, secular }) }], true);

  // 10. Lal Kitab
  const LK = K.lal_kitab || {};
  if (LK.effects && !secular) sec("lalkitab", "Lal Kitab reading", "लाल किताब", "how Lal Kitab reads each planet in its house, family debts (rin), and sleeping houses.", [
    { t: "list", items: PL.filter(p => LK.effects[p]).map(p => "**" + p + " in your " + ord(P[p].house) + " house:** " + cap1(LK.effects[p].replace(/money/i, m => m)).replace(/\.?$/, ".") ) },
    (LK.sleeping_houses || []).length ? { t: "p", x: "**Sleeping houses:** " + LK.sleeping_houses.map(s => "your " + ord(s.house) + " house (woken by " + s.awaken_with + ")").join("; ") + ". In Lal Kitab, a sleeping house waits for its planet's matters to be activated through effort." } : null,
    (K.lal_kitab_rin || []).length ? { t: "p", x: "**Family debts (rin):** " + K.lal_kitab_rin.map(r => r.rin.replace(/\s*\(daughter\/sister\)/i, " (the girls of the family)") + " (" + r.planets.join(" and ") + ")").join("; ") + ". The small shared family remedy is in Part 1." } : { t: "p", x: "**Family debts (rin):** none found in your chart." },
    LK.dasha_now ? { t: "p", x: "**Lal Kitab's 35-year cycle:** " + LK.dasha_now.lord + " leads now, until " + fmtMonth(Date.parse(LK.dasha_now.end)) + "." } : null]);

  // 11. numerology: the full numbers chapter (src/numero.js; owner 9 Dec 2026), synced with the plan
  let NUMF = null;
  { const inp = R.inp || {}, dt = inp.date;
    if (dt) { const mul = red9(digitSum(dt[2])), bhag = red9(digitSum(String(dt[0]) + dt[1] + dt[2]));
      const bas0 = R.sections.find(x => x.id === "basics"), basRow = bas0 && (bas0.blocks.find(b => b && b.t === "kv") || { rows: [] }).rows.find(r => /ruling planet/i.test(r[0]));
      const basicsP = basRow ? String(basRow[1]).replace(/[^A-Za-z].*$/, "") : null;
      const yrS = R.sections.find(s => s.blocks.some(b => b.t === "grid")), g = yrS && yrS.blocks.find(b => b.t === "grid"), allI = g ? g.cols.indexOf("All") : -1;
      const yrY = yrS ? +((String(yrS.title).match(/(\d{4})/) || [])[1] || inp.nowY) : inp.nowY;
      const yearRows = g ? g.rows.map(r => ({ Y: yrY, m: MONTHS.indexOf(r.label) + 1, overall: allI >= 0 ? r.cells[allI] : null })) : [];
      // a numerology year is softened only when the jyotish reading itself calls that year demanding and no year chart of it reads as growth
      const careYears = {}, growthY = new Set();
      for (const S0 of R.sections) for (const b of S0.blocks || []) if (b && b.t === "cards") for (const it of b.items) {
        const m = String(it.h || "").match(/^Overall energy of (\d{4}): demanding/); if (m) careYears[+m[1]] = "In your jyotish reading the slow planets make " + m[1] + " a demanding year";
        const v = String(it.h || "").match(/^Your year chart .* from .*?(\d{4})/); if (v && it.tone === "good") growthY.add(+v[1]); }
      if ((R.calcData && R.calcData.sade || []).some(x => x[2] === "now")) careYears[inp.nowY] = "Sade Sati is running in your jyotish reading";
      for (const Y of growthY) if (careYears[Y] && !/Sade Sati/.test(careYears[Y])) delete careYears[Y];
      const jy = p => weekP.has(p) ? { cls: "plan" } : faultP.has(p) || stateOf(p) === "calm" ? { cls: "conduct" } : ["channel", "line"].includes(stateOf(p)) ? { cls: "enough" }
        : p !== helper && ["leave", "block_cross", "block_dusthana"].includes(stateOf(p)) ? { cls: "leave" } : p === helper || stateOf(p) === "strong" || (KS[p] || {}).role === "works for you" ? { cls: "support" } : { cls: "neutral" };
      const age = IN && IN.age ? +IN.age : Math.floor((R.nowMs - c.birthMs) / (365.25 * 864e5));
      const NIN = {}; for (const k of ["daily_name", "phone", "vehicle"]) NIN[k] = (IN && IN[k]) || (ctx.numbersIn && ctx.numbersIn[k]) || null;
      const nc = numbersChapter({ inp, R, mul, bhag, jy, careYears, planDates: ctx.planDates || [], basicsP, debt, minor: age < 18, IN: NIN, yearRows });
      if (nc) { NUMF = nc.facts || null; sec("numbers", "Your numbers (numerology)", "अंक ज्योतिष", nc.bottom, nc.blocks); } } }

  // 12. remedy catalogue (Batch C)
  if (cat) sec("catalogue", "Every remedy, planet by planet", "हर ग्रह के सभी उपाय", "for each planet, every remedy you may hear about, and whether it is for you: DO, OPTIONAL or LEFT OUT, with the reason.", cat.blocks);

  // 13. favourable basics + glossary
  const bas = R.sections.find(x => x.id === "basics");
  sec("basics", "Favourable basics and words used", "शुभ संकेत और शब्द", "your colours, days and directions, and the few astrology words this report uses.", (bas ? bas.blocks.filter(b => b && b.kind !== "lock" && !(b.t === "note" && /gem/i.test(b.x || ""))) : []).concat([
    { t: "p", x: "**Words used:**" }, { t: "list", items: FR_GLOSS.map(g => "**" + g[0] + ":** " + g[1] + ".") }]));

  // Kundli Phal (src/phal.js; owner 9 Dec 2026): the direct, organised report in English and Hindi, from the same decisions
  try { const pctx = { R, K, P, c, KS, verdict, weekP, faultP, prof, debt, cat, helper, NUMF, secular };
    R._phal = { en: phalReport(pctx, "en"), hi: phalReport(pctx, "hi") }; } catch (e) { R._phal = { error: String(e && e.stack || e) }; }
  // the strongest helper and the period now, for the at-a-glance box
  out.unshift({ id: "fr_glance", ch: "fr_glance", title: "Part 2: Your full reading", hi: "भाग 2: आपकी पूरी रीडिंग", eyebrow: "Part 2 · Your full reading", newPage: true, blocks: [
    { t: "note", kind: "info", x: DISCLAIMER },
    { t: "p", x: "**At a glance:**" },
    { t: "list", items: [SIGNS[asc] + " rising, Moon in " + SIGNS[moon.sign] + ", birth star " + nk[0] + ".",
      helper ? "Your strongest support: " + helper + " (" + PL_KEY[helper] + ")." : null,
      md ? "You are in " + md.lord + "'s period until " + fmtMonth(md.end) + (ad ? "; sub-period " + ad.lord + " until " + fmtMonth(ad.end) : "") + "." : null,
      [...weekP].length ? "Your remedies: " + andList([...weekP], ", ") + " (Part 1)." : null,
      debt ? "Money: clear the costliest loan first; every good money month in this part is a month to repay faster, not to borrow." : null].filter(Boolean) },
    { t: "p", x: "**In this part:**" }, { t: "list", items: out.map(x => x.title) }] });
  // relevance: a clause that needs a fact this client does not have is dropped (single, no children, no siblings, parent passed, work)
  const married = prof.relation === "married", partnered = married || prof.relation === "committed", kids = prof.kids === "yes" || TAGS.has("kids:yes");
  const DROP = [[!partnered, /\b(spouse|husband|wife|married life|in-laws|sasural|partner feels)\b|discuss money openly/i], [!kids, /\b(children|child|kids|son|daughter)\b/i],
    [TAGS.has("siblings:none") || prof.siblings === "none", /\b(brothers?|sisters?|siblings?)\b/i], [TAGS.has("mother:passed"), /\b(serve|sit with|time with|your) mother\b/i],
    [TAGS.has("father:passed"), /\b(serve|your) father\b/i], [prof.work !== "business", /separate business money/i], [prof.work !== "job", /keep seniors informed/i],
    [TAGS.has("money_control:no"), /discuss money openly|track every rupee/i]].filter(d => d[0]).map(d => d[1]);
  const fit = t => { if (typeof t !== "string" || !DROP.length || /^\*\*(DO|OPTIONAL|LEFT OUT)\*\* · /.test(t)) return t; const parts = t.split(/(?<=[.;])\s+/); const kept = parts.filter(x => !DROP.some(re => re.test(x) && !/^\*\*\d+(st|nd|rd|th) house/.test(x)));
    const fixed = kept.map((x, i) => /;$/.test(x) && parts.indexOf(kept[i + 1]) !== parts.indexOf(x) + 1 ? x.replace(/;$/, ".") : x);
    return (kept.length ? fixed.join(" ") : t.split(/(?<=[.;:])\s+/)[0]).replace(/;\s*$/, ".").replace(/What helps:\s*$/, "").trim(); };
  // last pass: no fear or over-promise wording anywhere in Part 2 (judge 8 Dec 2026)
  const SOFT = [[/large gains/gi, "gains"], [/pleasures fulfilled/gi, "enjoyment, kept in balance"], [/works against you/gi, "needs care in your chart"], [/hard struggles/gi, "effort and patience"], [/say yes to/gi, "make room for"], [/\bdebilitated\b/gi, "in its weakest sign"], [/\ban enemy's sign/gi, "an uncomfortable sign"], [/enemy's sign/gi, "uncomfortable sign"], [/\. make room for/g, ". Make room for"]];
  if (!kids) SOFT.push([/children and learning/gi, "learning and creativity"], [/through children and learning/gi, "through learning and creativity"]);
  const soft = t => typeof t === "string" ? fit(SOFT.reduce((a, [re, w]) => a.replace(re, w), t)) : t;
  const walk = b => !b ? b : Object.assign({}, b, b.x !== undefined ? { x: soft(b.x) } : {}, b.items ? { items: b.items.map(it => typeof it === "string" ? soft(it) : Object.assign({}, it, it.x ? { x: soft(it.x) } : {}, it.line ? { line: soft(it.line) } : {}, it.tip ? { tip: soft(it.tip) } : {}, it.h ? { h: soft(it.h) } : {})) } : {});
  const MONEY_POS = /\b(gains?|wealth|prosperit\w*|income grows|livelihood|money-making|riches|earns?)\b/i;
  let loanNoteShown = false;                     // owner rule: no repeats; the loan caveat appears once, in the first chapter that reads gains
  return out.map(x => { const blocks = x.blocks.map(walk);
    if (debt && !loanNoteShown && x.id !== "fr_glance" && MONEY_POS.test(JSON.stringify(blocks)) && (loanNoteShown = true)) blocks.splice(1, 0, { t: "note", kind: "warn", x: "With your loans: any gain read in this chapter comes " + GUARD + "." });
    return Object.assign({}, x, { blocks }); });
}
const SIGN_LORD_NAME = s => ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"][s];
const FR_HOUSE_KEYS = { 2: /saving|debt/, 6: /debt|health/, 7: /marit|marriage/, 10: /career|business/, 11: /earning|income|business/, 12: /expense/, 4: /family|property|home/, 5: /child|education/ };
const FR_LIFE_KEYS = { "Money and savings": /saving|debt|expense/, "Gains and network": /earning|income/, "Career and work": /career|business/, "Marriage and partnerships": /marit|marriage/,
  "Home, mother and property": /family|property|home/, "Children and learning": /child|education/, "Daily routine and wellbeing": /health/ };

function fullMoney({ R, Q, K, P, c, debt, GUARD, verdict, money, cards, groups, md, ad }) {
  const lord = h => c.houses[h - 1].lord, HL = K.house_lords || [], hl = h => HL.find(x => x.house === h);
  const sav = K.transits && K.transits.sav, flow = K.transits && K.transits.sav_flow || {};
  const dh = (K.yogas || []).filter(y => /dhana/i.test(y.name));
  const card = cards.find((cd, i) => groups[i].areas.some(a => /saving|debt|earning|expense/.test(a.key)));
  const bl = [
    { t: "p", x: "**Your money nature.** Your savings house (2nd) is " + SIGNS[c.houses[1].sign] + ", ruled by " + lord(2) + ", which sits in your " + ord(P[lord(2)].house) + " house" + (hl(2) ? ": " + hl(2).text.replace(/\.?$/, ".") : ".") + " " + lord(2) + " " + verdict(lord(2)) + "." },
    { t: "p", x: "**Income and gains (11th):** " + SIGNS[c.houses[10].sign] + ", ruled by " + lord(11) + " in your " + ord(P[lord(11)].house) + " house" + (hl(11) ? ": " + hl(11).text.replace(/\.?$/, ".") : ".") },
    { t: "p", x: "**Debt (6th):** " + SIGNS[c.houses[5].sign] + ", ruled by " + lord(6) + " in your " + ord(P[lord(6)].house) + " house. " + lord(6) + " " + verdict(lord(6)) + ". " + (debt ? "Tradition reads loans through this house; steady repayment on fixed dates is how this house is mastered." : "Keep borrowing small and planned.") },
    { t: "p", x: "**Expenses (12th):** " + SIGNS[c.houses[11].sign] + ", ruled by " + lord(12) + "." + (c.houses[11].planets.length ? " " + andList(c.houses[11].planets, ", ") + " sit" + (c.houses[11].planets.length > 1 ? "" : "s") + " here, so money also flows to " + FR_HOUSE0[12] + "." : "") },
    sav ? { t: "p", x: "**Ashtakavarga points:** income house " + sav[c.houses[10].sign] + ", expenses house " + sav[c.houses[11].sign] + ". " + (sav[c.houses[10].sign] > sav[c.houses[11].sign] ? "Income is stronger than outgo in your chart: the leak can be closed." : "Outgo is as strong as income: written limits matter more for you than for most.") } : null,
    dh.length ? { t: "p", x: money("**Money combinations (dhana yoga):** " + dh.map(y => (y.members || []).join(" and ") + " (" + ({ strong: "strong", moderate: "moderate", mild: "mild" }[y.level] || y.level) + ")").join("; ") + ". They give in proportion to their strength and your effort.") } : null,
    card ? { t: "p", x: "**Right now (from Part 1):** " + (CTONE[card.tone] || "").toLowerCase() + ". The plan in Part 1 is the main lever; the months below show when to push harder." } : null];
  // money month by month from the year grid (one verdict, always with its action)
  const yr = R.sections.find(s => s.blocks.some(b => b.t === "grid")), g = yr && yr.blocks.find(b => b.t === "grid");
  if (g) { const ci = g.cols.indexOf("Money");
    if (ci >= 0) bl.push({ t: "p", x: "**Money, month by month" + ((((g.title || "") + " " + (yr.title || "")).match(/\d{4}/) || [])[0] ? " (" + (((g.title || "") + " " + (yr.title || "")).match(/\d{4}/) || [])[0] + ")" : "") + ":**" }, { t: "list", items: g.rows.map(r => { const v = r.cells[ci];
      return "**" + r.label + ":** " + (v === "good" ? (debt ? "stronger month: pay extra on your costliest loan" : "stronger month: save more and collect dues") : v === "care" ? "go-steady month: no new commitments, keep every payment on time" : "mixed month: keep to your written limits"); }) }); }
  if (md && ad) bl.push({ t: "p", x: "**Money in your periods:** " + md.lord + "–" + ad.lord + " until " + fmtMonth(ad.end) + ". " + (lord(2) === ad.lord || lord(11) === ad.lord ? ad.lord + " rules your money houses, so money matters are active now; " + (debt ? "use it to repay." : "use it to save.") : "Money follows your effort and the plan in this phase.") });
  bl.push({ t: "note", kind: "warn", x: "Never borrow, invest or stock up because of any month or period in this report." });
  return { bottom: debt ? "your chart can earn; the leak is in keeping money. Clear loans first; every stronger month below is a month to repay faster." : "how money comes, stays and goes in your chart, and when to push.", blocks: bl };
}

function fullYear({ R, Q, debt, cards, groups }) {
  const yr = R.sections.find(s => s.blocks.some(b => b.t === "grid")); if (!yr) return null;
  const g = yr.blocks.find(b => b.t === "grid"), keep = g.cols.map((cn, i) => [cn, i]).filter(([cn]) => !/health/i.test(cn));
  // plan wins: an asked area that Part 1 reads as hard is never shown as plain "Good"
  const COL_KEYS = { Money: /saving|debt|earning|expense/, Biz: /business|career/, Love: /marit|marriage/, Family: /family|in_laws/ };
  const hardCol = cn => COL_KEYS[cn] && cards.some((cd, i) => ["care", "split"].includes(cd.tone) && groups[i].areas.some(a => COL_KEYS[cn].test(a.key)));
  const word = (cn, v) => v === "good" ? (hardCol(cn) || (debt && cn === "Money") ? "Better*" : "Good") : v === "care" ? "Steady" : "Mixed";
  const head = ["Month"].concat(keep.map(([cn]) => ({ All: "Overall", Love: "Marriage", Biz: "Work/business", Money: "Money", Family: "Family", Self: "Self" })[cn] || cn));
  const soft = t => String(t || "").replace(/Growth comes easily here\.?/g, "Tradition reads this as helpful.").replace(/It is a year to expand and say yes\./, "It is a year to build steadily on your plan.")
    .replace(/\s*Tajika yogas:.*$/, "").replace(/ \(sahams\)/, "").replace(/\(Tajika varshaphal\)/, "(varshphal)").replace(/(\d) of the four/, "$1 of the four slow planets");
  const texts = yr.blocks.filter(b => b.t === "cards" || b.t === "p").filter(b => !/health|energy may dip|doctor/i.test(JSON.stringify(b)))
    .filter(b => !(b.t === "p" && /:\s*$/.test(b.x || ""))).map(b => b.t === "p" ? Object.assign({}, b, { x: soft(b.x) }) : Object.assign({}, b, { items: b.items.map(it => Object.assign({}, it, { x: soft(it.x) })) }));
  return { bottom: "the year by month and area; Good means push, Steady means hold, and Better* means a stronger month for an area your plan treats as hard (use it for the plan's steps).",
    blocks: texts.map(b => b.t === "cards" ? Object.assign({}, b, { items: b.items.filter(it => !/^(Jupiter|Saturn|Rahu|Ketu)\b/.test(it.h || "")) }) : b).filter(b => b.t !== "cards" || b.items.length).slice(0, 6)
      .concat([{ t: "list", items: g.rows.map(r => "**" + r.label + ":** " + keep.map(([cn, i], k) => head[k + 1] + " " + word(cn, r.cells[i])).join(" · ")) },
      { t: "p", x: "*Better: a stronger month for an area your plan treats as hard: use it for the plan's steps" + (debt ? " and to repay faster" : "") + ", never to borrow." },
      { t: "note", kind: "info", x: "Months come from the planets' movement over your Moon sign, so people with the same Moon sign share them; your periods and plan come first." }]) };
}

function fullDoshas({ R, P, c, K, secular }) {
  const L = [], h = p => P[p].house, moonH = p => ((P[p].sign - P.Moon.sign + 12) % 12) + 1, MH = [1, 2, 4, 7, 8, 12];
  const ky = (K.yogas || []).find(y => /mangal/i.test(y.name)), fromL = MH.includes(h("Mars")), fromM = MH.includes(moonH("Mars"));
  const mdPresent = ky ? ky.level !== "cancelled" : (fromL || fromM);
  const why = fromL ? "Mars in your " + ord(h("Mars")) + " house from the lagna" : fromM ? "Mars in the " + ord(moonH("Mars")) + " house counted from your Moon" : "";
  L.push("**Mangal dosha:** " + (mdPresent && !why ? "present by the popular rule." + " It is a popular rule, not in BPHS, and it is not a reason to fear or delay marriage" + (secular ? "." : "; Hanuman Chalisa on Tuesdays is the usual simple remedy.") : mdPresent && why ? "present by the popular rule (" + why + "). It is a popular rule, not in BPHS, and it is not a reason to fear or delay marriage" + (secular ? "." : "; Hanuman Chalisa on Tuesdays is the usual simple remedy.") : ky && ky.level === "cancelled" ? "cancelled in your chart." : "not present."));
  const r = P.Rahu.lon, k = P.Ketu.lon, inArc = (x, a, b) => ((x - a + 360) % 360) < ((b - a + 360) % 360);
  const ks = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"].every(p => inArc(P[p].lon, r, k)) || ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"].every(p => inArc(P[p].lon, k, r));
  L.push("**Kaal Sarp:** " + (ks ? "present by the popular rule (all planets on one side of Rahu and Ketu). It is not in the classical texts; no costly puja is needed. " + (secular ? "" : "A Shiva prayer on Mondays is the simple remedy.") : "not present."));
  const pitra = ["Rahu", "Ketu", "Saturn"].some(m => P[m].sign === P.Sun.sign) || h("Rahu") === 9;
  L.push("**Pitra dosha:** " + (pitra ? "present by the popular rule (the Sun with Rahu, Ketu or Saturn, or Rahu in the 9th)." + (secular ? " Remembering your ancestors with gratitude is the simple practice." : " Honour ancestors simply: water and a lamp on Amavasya.") : "not present by the popular rule."));
  const sn = (R.calcData && R.calcData.sade || []).find(x => x[2] === "now"), nx = (R.calcData && R.calcData.sade || []).find(x => !x[2]);
  L.push("**Sade Sati:** " + (sn ? "running now (" + sn[0] + "). A time for steady work and patience, not fear; Saturn's conduct (punctual, honest, helpful to workers) is the remedy." : "not running now." + (nx ? " Next: " + nx[0] + "." : "")));
  return L;
}

// Batch C: every remedy that exists for each planet, marked DO / OPTIONAL / LEFT OUT with the chart's reason
const FR_RUDRA = { Sun: "1 or 12 mukhi", Moon: "2 mukhi", Mars: "3 mukhi", Mercury: "4 mukhi", Jupiter: "5 mukhi", Venus: "6 mukhi", Saturn: "7 mukhi", Rahu: "8 mukhi", Ketu: "9 mukhi" };
const FR_DEITY = { Sun: "Surya (water to the rising Sun, Aditya Hridayam)", Moon: "Shiva (water on a Shivling, Om Namah Shivaya)", Mars: "Hanuman (Hanuman Chalisa)", Mercury: "Ganesha or Vishnu (Vishnu Sahasranama)",
  Jupiter: "Vishnu or Guru (Guru stotra, Vishnu Sahasranama)", Venus: "Lakshmi (Sri Suktam)", Saturn: "Shani or Hanuman (Shani stotra)", Rahu: "Durga (Durga prayer)", Ketu: "Ganesha (Ganesha prayer)" };
const FR_COLOUR = { Sun: "red, saffron", Moon: "white", Mars: "red", Mercury: "green", Jupiter: "yellow", Venus: "white, pink", Saturn: "dark blue, black", Rahu: "dark blue, grey", Ketu: "grey, multicolour" };
function fullCatalogue({ Q, week, BAL, P, secular, verdict, facts }) {
  const conduct = t => { t = String(t || "").split(" / ")[0].replace(/respect sisters, daughters, aunts/i, "respect the women of the family");
    if (facts && facts.fatherPassed) t = t.replace(/respect and serve father and seniors/i, "respect seniors").replace(/father and /i, "");
    if (facts && facts.motherPassed) t = t.replace(/serve and take blessings of mother/i, "honour your mother's memory");
    if (facts && facts.noSiblings) t = t.replace(/good relations with brothers; /i, "");
    if (facts && !facts.partnered) t = t.replace(/respect spouse and women/i, "respect women");
    return t; };
  const WN = (Q.why_not && Q.why_not.planets) || []; if (!WN.length) return null;
  const weekP = new Set(week.map(r => r.planet)), rows = [];
  for (const x of WN) { const p = x.planet, sh = x.sheet || {}, b = BAL[p] || {}, inPlan = weekP.has(p), why = n => (x.not.find(m => m[0].startsWith(n)) || [])[1];
    const st = x.state, prayOK = inPlan || b.prayer_ok;
    const L = [];
    if (!secular) L.push(["Prayer: " + FR_DEITY[p], inPlan ? "DO" : prayOK ? "OPTIONAL" : "LEFT OUT", inPlan ? "it is in your remedy week (Part 1)" : prayOK ? "allowed for your chart; add it only in place of another step" : (why("prayer to build") || "conduct keeps this planet steady")]);
    if (sh.mantra && !secular) L.push(["Beeja mantra (" + sh.mantra + "), " + (sh.japa || "") + " japa", inPlan ? "OPTIONAL" : prayOK ? "OPTIONAL" : "LEFT OUT", inPlan ? "108 times on its day is enough; the full count is traditional, not needed" : prayOK ? "only with a teacher for pronunciation" : "this planet needs no ritual push"]);
    L.push(["Daan (" + (x.daan_items || sh.daan || "its items") + ")", b.daan_ok ? "OPTIONAL" : "LEFT OUT", b.daan_ok ? "small giving within your means, on its day" : (why("daan of") || "not needed")]);
    L.push(["Fast on " + (sh.day || "its day").split(" / ")[0], "LEFT OUT", "not needed here"]);
    L.push(["Gem (" + (x.gem || "") + ")", "LEFT OUT", x.not[0] ? x.not[0][1] : "no gems in our practice"]);
    L.push(["Rudraksha (" + FR_RUDRA[p] + ")", "LEFT OUT", "costs money; no added benefit over your own steady " + (secular ? "practice" : "prayer")]);
    if (sh.lalkitab && !secular) L.push(["Lal Kitab (general): " + sh.lalkitab.split(" / ")[0], "LEFT OUT", "only the Lal Kitab remedy for this planet's house in your chart is used (Part 1), if any"]);
    L.push(["Conduct: " + conduct(sh.behaviour), st === "calm" || inPlan || st === "channel" ? "DO" : "OPTIONAL", "living a planet's virtue is the steadiest remedy and costs nothing"]);
    L.push(["Colour and day: " + FR_COLOUR[p] + ", " + (sh.day || "").split(" / ")[0], "OPTIONAL", "harmless if you like it; not needed"]);
    L.push(["Costly puja, shanti or yantra", "LEFT OUT", "costs money; never borrow for a remedy"]);
    rows.push({ p, L, label: inPlan ? (secular ? "its step is in your plan" : "its prayer is in your plan") : verdict ? verdict(p) : x.doing }); }
  return { rows, blocks: [{ t: "p", x: "Fasting is never needed in this plan; if you choose to fast, skip it with any medical condition or medicine." + (secular ? "" : " Systems: prayer, mantra, daan, fasting and conduct come from Jyotish; Lal Kitab lines from Lal Kitab; rudraksha and colours are folk tradition.") }].concat(rows.flatMap(r => [{ t: "p", x: "**" + r.p + "** (" + r.label + "):" }, { t: "list", items: r.L.map(l => "**" + l[1] + "** · " + l[0] + ": " + l[2] + ".") }])) };
}

// ================= mechanism.js : "How each period works" and "Each planet: how it works and how we treat it" =================
// Data from the deep model (astro-engine/engine/planet_mechanism.py via report_pack: K.mechanism, K.period_plan).
// Owner 9 Dec 2026: periods first (dasha, sub-period, pratyantar), then what they do to the chart, then each planet's
// full working (sign, house, lordship, conjunctions, drishti cast and received, dashas it rules) with how we treat it
// (DO / OPTIONAL / LEFT OUT, the reason, the expected result, the channel and the system each remedy comes from).
// No new predictions: period readings are the timeline model's; treatments are the catalogue's; wording is fixed here.

const MX_SYSTEM = l => /^Lal Kitab/.test(l) ? "Lal Kitab" : /^(Rudraksha|Colour and day)/.test(l) ? "Folk tradition" : /^Conduct/.test(l) ? "Jyotish, conduct" : "Jyotish";
const MX_PLAIN = { "money/debt": "money", "marriage/partnership": "marriage", "property/home": "property", "career/job": "career", "disputes/court": "disputes", "foreign": "foreign links", "business": "business", "education": "studies" };
const MX_CARE = /health|mind|children/;
const MX_READ = { "strong good period": "more open", "strong hard period": "asks more care", "active, mixed": "active, mixed", "quiet": "quiet" };
const MX_LEVEL = { mahadasha: "Mahadasha", antardasha: "Sub-period (antardasha)", pratyantar: "Pratyantar" };
// areas shown in period readings: health, mind and children stay care-only (no verdict), so they are never read by period
const MX_AREAS = (prof, keys) => ["money_debt", prof.work === "business" ? "business_loss" : "career_job", "property_home", "legal_dispute", "foreign_travel"]
  .concat(prof.relation === "married" || prof.relation === "committed" ? [] : ["marriage_delay"])
  .filter((a, i, A) => A.indexOf(a) === i && (i < 2 || keys.has(a)));
const MX_KEYMAP = { money_debt: /money|debt|saving|earn|income|kharch/, business_loss: /business|trade/, career_job: /job|career|work/, property_home: /property|home|house/, legal_dispute: /court|legal|case/, foreign_travel: /abroad|foreign|visa/, marriage_delay: /marriage|shaadi/ };

const MX_H = ["", "self", "savings", "effort", "home", "children and learning", "debts and daily work", "marriage and partners", "sudden change", "luck", "career", "gains", "expenses"];
function mechanismChapters(ctx) {
  const { K, P, R, verdict, weekP, faultP, KS, prof, debt, Q, cat, FR_HOUSE, secular, cards } = ctx;
  // Part 1's chosen steps per planet (remedies and daily conduct), so each card shows the same plan as Part 1
  const PLANNED = {}; const addP = (p, t) => { if (!p || !t) return; (PLANNED[p] = PLANNED[p] || []); if (!PLANNED[p].includes(t)) PLANNED[p].push(t); };
  const plOf = t => (String(t || "").match(/\b(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b/) || [])[1];
  for (const cd of cards || []) { for (const r of cd.rem || []) addP(plOf(r.x) || plOf(r.why), String(r.x || "").replace(/^(Support|Calm|Strengthen|Steady)( the)? \w+: /, ""));
    for (const r of cd.cond || []) addP(plOf(r.why), r.x); }
  const M = K && K.mechanism, PP = K && K.period_plan;
  if (!M || !PP || !M.planets) return [];
  const H = h => "your " + ord(h) + " house (" + FR_HOUSE[h] + ")", Hs = h => ord(h) + " (" + (h === 5 && !/children/.test(FR_HOUSE[5]) ? "learning" : MX_H[h]) + ")";
  const fmtD = iso => { const d = new Date(iso + "T12:00:00Z"); return d.getUTCDate() + " " + MONTHS[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const asked = new Set(); for (const a of (Q.areas || [])) for (const k in MX_KEYMAP) if (MX_KEYMAP[k].test(a.key + " " + (a.title || "").toLowerCase())) asked.add(k);
  const areas = MX_AREAS(prof, asked);
  const roleWord = p => ({ "works for you": "works for you", "works against you": "works against you", "neutral for you": "is neutral for you" })[(KS[p] || {}).role] || "is mixed for you";
  const touchWord = t => ({ helps: "support", presses: "pressure", light: "a light touch" })[t];
  const book = typeof RULEBOOK !== "undefined" ? RULEBOOK.planets : {};
  const persona = p => (book[p] && book[p].persona) || {};
  const rowsOf = p => ((cat && cat.rows) || []).find(r => r.p === p);
  // how we treat a period lord (BPHS: the lord of an adverse period is propitiated; a helpful lord's period is used, not treated)
  const treatPeriod = p => weekP.has(p) ? (secular ? "its step in your plan leads in this period" : "its prayer in your plan leads in this period; keep it on " + ((book[p] || {}).day || "its day"))
    : "as on its card, " + p + " " + (verdict ? verdict(p) : "is kept steady by conduct") + (persona(p).shadow && (faultP.has(p) || (KS[p] || {}).role === "works against you") ? "; watch for " + persona(p).shadow : "");
  const short = p => { const m = M.planets[p]; return p + " sits in your " + Hs(m.house) + (m.owns.length ? ", rules the " + andList(m.owns.map(Hs), ", ") : "") + " and looks at the " + andList(m.casts.map(c => Hs(c.house)), ", ") + "."; };

  const out = [], sec = (id, title, hi, bottom, blocks) => out.push({ id: "fr_" + id, ch: "fr_" + id, title, hi, eyebrow: "Part 2 · Your full reading",
    blocks: [{ t: "p", x: "**Bottom line:** " + bottom }].concat(blocks.filter(Boolean), [{ t: "note", kind: "info", x: PRED_FOOT }]) });

  // A. the periods, three levels, with what each does to the chart
  const rows = PP.rows || [];
  const tbl = { t: "table", head: ["Level", "Planet", "From", "To"], rows: rows.map(r => [MX_LEVEL[r.level].replace(" (antardasha)", "") + (r.running ? ", now" : ""), r.chain.join(" – "), fmtD(r.start), fmtD(r.end)]) };
  const card = r => { const p = r.lord, rd = areas.map(a => [MX_PLAIN[PP.area_names[a]] || PP.area_names[a], r.areas[a] ? r.areas[a].reading : "quiet"]);
    const care = rd.filter(x => x[1] === "strong hard period").map(x => x[0]), open = rd.filter(x => x[1] === "strong good period").map(x => x[0]), mix = rd.filter(x => x[1] === "active, mixed").map(x => x[0]);
    const what = care.length || open.length || mix.length ? [care.length ? "asks more care for " + andList(care, ", ") : null, open.length ? "more open for " + andList(open, ", ") : null, mix.length ? "active but mixed for " + andList(mix, ", ") : null].filter(Boolean).join("; ") : "is quiet for the areas you asked about";
    const pr = r.level === "pratyantar";
    if (r.level === "mahadasha") return "**" + p + " mahadasha** (" + fmtD(r.start) + " to " + fmtD(r.end) + (r.running ? ", now" : "") + "). " + short(p) + " It sets the long theme; its effect on money and work shows through the sub-periods below. **Treat:** " + treatPeriod(p) + ".";
    return "**" + (pr ? r.lord : r.chain.join(" – ")) + "** (" + fmtD(r.start) + " to " + fmtD(r.end) + (r.running ? ", now" : "") + "). " + (pr ? "" : short(p) + " Its role for you: " + ({ "works for you": "helpful", "works against you": "difficult", "neutral for you": "neutral" }[(KS[p] || {}).role] || "mixed") + ". ") + (pr ? cap1(what.replace(/^is /, "")) : "With the other period planets and the slow planets, this period " + what)
      + (care.length && (KS[p] || {}).role === "works for you" ? " (from the other period planets and the slow planets, not " + p + ")" : "") + ". **Treat:** " + treatPeriod(p) + "."; };
  const lvl = l => rows.filter(r => r.level === l);
  sec("periodplan", "Your periods and what they do", "दशा और उसका असर", "your periods at three levels, what each one switches on in your chart, and how the plan treats its planet.", [
    { t: "p", x: "**Your periods (Vimshottari dasha).** The mahadasha (main period, many years) sets the long theme, the antardasha (sub-period, months to years) the chapter, and the pratyantar (the period inside a sub-period, weeks to months) the near term. Your lagna is your rising sign; a planet's role for it decides whether it helps or needs care." }, tbl,
    { t: "p", x: "**What each period does.** A period's planet brings forward the houses it sits in, rules and looks at. Each reading combines the three period planets with the slow planets (Jupiter, Saturn, Rahu). Health, mind and children are never read by period." },
    { t: "list", items: lvl("mahadasha").concat(lvl("antardasha")).map(card) },
    { t: "p", x: "**Pratyantars (the shorter periods)** inside " + andList(lvl("antardasha").slice(0, 2).map(r => r.lord + "'s sub-period"), " and ") + ". Each planet's full working is in the next chapter." }, { t: "list", items: lvl("pratyantar").map(card) },
    debt && rows.some(r => areas.some(a => r.areas[a] && r.areas[a].reading === "strong hard period" && a === "money_debt")) ? { t: "p", x: "**In every period that asks more care for money:** repay on fixed dates and take no new loans." } : null,
    PP.next_mahadasha ? { t: "p", x: "**Next mahadasha:** " + PP.next_mahadasha.lord + " from " + fmtD(PP.next_mahadasha.start) + ". " + short(PP.next_mahadasha.lord) } : null,
    { t: "note", kind: "info", x: "Two layers of timing exist. This chapter reads your periods (dasha), which are personal. Month tones read from the planets' movement over your Moon sign are shared by everyone with your Moon sign. If a month reads lighter inside a period that asks more care, use that month to repay and tidy up, not to expand." },
    debt ? { t: "note", kind: "warn", x: "Never borrow, invest or stock up because of any period in this report." } : null]);

  // B. each planet: how it works, and how we treat it
  const ORDER = PL.slice().sort((a, b) => (weekP.has(b) - weekP.has(a)) || (faultP.has(b) - faultP.has(a)));
  const blocks = [{ t: "p", x: "**How to read this.** Each planet: how it behaves, what it touches (houses it rules, planets with it, its look or drishti), the periods it runs, how we treat it (with the system each step comes from), what to expect and the channel." },
    { t: "p", x: "**Drishti (a planet's look).** Every planet looks at the 7th sign from itself. Mars also looks at the 4th and 8th, Jupiter at the 5th and 9th, Saturn at the 3rd and 10th (BPHS 26). Rahu and Ketu are given the 5th and 9th by common practice; the texts differ. A planet with a helpful role supports what it looks at; one with a difficult role presses on it." }];
  for (const p of ORDER) { const m = M.planets[p], pe = persona(p), r = rowsOf(p) || { L: [] }, d = m.dashas;
    const dig = P[p] && P[p].dignity ? { exalted: ", exalted", debilitated: ", in its weakest sign", own: ", in its own sign", moolatrikona: ", in its own sign" }[P[p].dignity] || "" : "";
    const why = ((KS[p] || {}).why || []).filter(w => !/pushkara|lucky degree|both sides/i.test(w));
    const behave = cap1(m.sign) + dig + ", your " + Hs(m.house) + (m.retrograde && !["Rahu", "Ketu"].includes(p) ? ", retrograde" : "") + "; " + "strength " + ((KS[p] || {}).word || "average") + (why.length ? " (" + why.join("; ") + ")" : "") + "; role for your rising sign: " + ({ "works for you": "helpful", "works against you": "difficult, so it needs care", "neutral for you": "neutral" }[(KS[p] || {}).role] || "mixed") + "." + ((KS[p] || {}).role === "works for you" && faultP.has(p) ? " Even so, its placement presses on your questions, so its card treats it with care." : "");
    const look = "Looks at your " + andList(m.casts.map(c => Hs(c.house) + (c.planets.length ? " with " + andList(c.planets, ", ") : "")), ", ") + (p === "Rahu" || p === "Ketu" ? " (common practice)" : "") + ": " + touchWord(m.tone) + ".";
    const touch = (m.owns.length ? "Rules your " + andList(m.owns.map(Hs), ", ") + ". " : "Rules no house; acts through its house and companions. ") + (m.joined.length ? "Sits with " + andList(m.joined, ", ") + ". " : "") + look
      + (m.received.length ? " Looked at by " + andList(m.received.map(x => x.from + " (" + touchWord(x.tone) + ")"), ", ") + "." : "") + (m.areas.filter(a => !MX_CARE.test(a.name)).length ? " Most involved in " + andList(m.areas.filter(a => !MX_CARE.test(a.name)).map(a => MX_PLAIN[a.name] || a.name), ", ") + "." : "");
    const runs = [d.mahadasha ? "mahadasha " + fmtD(d.mahadasha.start) + " to " + fmtD(d.mahadasha.end) + (d.mahadasha.running ? " (now)" : "") : null]
      .concat(d.antardashas.map(a => "sub-period " + fmtD(a.start) + " to " + fmtD(a.end) + (a.running ? " (now)" : "")))
      .concat(d.pratyantars.map(a => "pratyantar " + fmtD(a.start) + " to " + fmtD(a.end) + (a.running ? " (now)" : ""))).filter(Boolean);
    const planned = (PLANNED[p] || []).map(t => t.replace(/\.$/, "") + " [" + (/chalisa|prayer|stotra|mantra|namah|hridayam|arghya|worship/i.test(t) ? "Jyotish" : /lal kitab/i.test(t) ? "Lal Kitab" : "Jyotish, conduct") + "]");
    const extra = r.L.filter(l => l[1] === "DO" && !planned.some(x => x.toLowerCase().includes(l[0].replace(/^(Prayer|Conduct): /, "").split(/[ (;]/)[0].toLowerCase()))).map(l => l[0].replace(/^(Prayer|Conduct): /, "") + " [" + MX_SYSTEM(l[0]) + "]");
    const DO = planned;
    const opt = book[p] && book[p].vastu_tip ? book[p].vastu_tip.replace(/\.?$/, "").replace(/\. .*$/, "") + " [Vastu, optional]" : null;
    const nOut = r.L.filter(l => l[1] === "LEFT OUT").length;
    const dos = DO.length, chan = [...new Set(DO.map(t => /\[Jyotish\]/.test(t) ? "prayer" : /Lal Kitab/.test(t) ? "Lal Kitab practice" : "conduct"))];
    const sh = pe.shadow ? pe.shadow.split(",")[0] : "";
    const expect = pe.shadow && pe.gift ? "tradition reads steady practice as turning " + pe.shadow + " into " + pe.gift + (dos ? "; day-30 check: plan steps kept on 20 of 30 days, and less " + sh + "?" : "; nothing in your plan to check for it") : "kept as it is";
    blocks.push({ t: "h4", x: p + " (" + PL_HI[p] + ")", sub: verdict(p) },
      { t: "list", items: ["**Behaves:** " + behave, "**Touches:** " + touch, "**Runs:** " + (runs.length ? andList(runs, "; ") + "." : "no period of its own in the coming years."),
        "**We treat it:** " + verdict(p) + "." + (DO.length ? " In your plan (Part 1): " + DO.join("; ") + "." : "") + (extra.length ? " Other traditional options: " + extra.join("; ") + "." : "") + (opt ? " Optional: " + opt + "." : "") + (pe.shadow ? " Don't: " + pe.shadow + "." : "") + (nOut ? " Left out: " + nOut + " usual remedies, each with its reason in \"Every remedy, planet by planet\"." : ""),
        "**Expect:** " + expect + (/\?$/.test(expect) ? "" : ".") + " **Channel:** " + (chan.length ? andList(chan, ", ") : "none needed") + "."].map(x => secular ? x.replace(/Lal Kitab/g, "folk tradition") : x) }); }
  blocks.push({ t: "note", kind: "info", x: M.note + (secular ? "" : " Systems named: Jyotish (BPHS, Phaladeepika), Lal Kitab and Vastu are traditions; colours and rudraksha are folk beliefs; numerology (in \"Your numbers\") gives habits only, never a planet remedy.") + " None of it replaces a doctor, lawyer or financial adviser." });
  sec("mechanism", "Each planet: how it works and how we treat it", "हर ग्रह: कैसे काम करता है और उपाय", "every planet's place, the houses and planets it rules, sits with and looks at (drishti), the periods it runs, and how the plan treats it.", blocks);
  return out;
}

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

// ================= client.js : the two copies (client copy + Sakshi's consultation copy) =================
// Built Dec 2026 after the mock-client test (3 readers stopped by page 5-11 of a 44-page report) and the
// editor plan + external review in tarot-talk/kundli-report/CLIENT_COPY.md. The full report is kept, word for
// word, as Sakshi's copy; the client copy is a short letter-style reading built from the same engine output.
// Nothing is dropped silently: every item the relevance filter hides is logged in Sakshi's copy.

const TL_AREA = k => /debt|loan|money|saving|income|kharch|wealth|finance|expens|loss/.test(k) ? "money_debt" : /business|startup|trade/.test(k) ? "business_loss"
  : /career|job|work|promotion|izzat|status|burnout/.test(k) ? "career_job" : /marri|love|shaadi|spouse|partner|romance|separation|divorce/.test(k) ? "marriage_delay"
  : /health|body|sleep|neend/.test(k) ? "health" : /child|kids|santan|conception|pregnan/.test(k) ? "children" : /property|home|house|rent/.test(k) ? "property_home"
  : /abroad|foreign|visa|travel/.test(k) ? "foreign_travel" : /educat|study|exam|padhai|upsc/.test(k) ? "education" : /court|legal|dispute/.test(k) ? "legal_dispute"
  : /stress|mind|mental|peace|anxiety|worry|depress|grief/.test(k) ? "mental_peace" : null;
const GRID_COL = k => /debt|loan|money|saving|income|business|wealth/.test(k) ? "Money" : /marri|love|shaadi|spouse|partner|romance/.test(k) ? "Love"
  : /career|job|work|study|educat|exam/.test(k) ? "Work" : /health|sleep|stress|mind|mental|peace/.test(k) ? "Health" : /family|in_laws|child|home|property|parent/.test(k) ? "Family" : null;
const MIND_KEYS = /stress|mind|mental|anxiety|grief|depress|sleep|loneli|burnout|addiction|nasha|safety|abuse/;

// relevance filter: an item shows only when the person's profile or questions make it relevant
function relevanceRules(prof, keys, input_intake_tags) {
  const has = re => keys.some(k => re.test(k));
  const money = has(/money|debt|loan|saving|income|business|wealth|scam/), debt = prof.debt === "yes" || prof.debt === true || has(/debt|loan/);
  const married = prof.relation === "married" || prof.relation === "committed", love = has(/marri|love|spouse|romance|partner|intimacy/);
  const business = prof.work === "business" || has(/business|startup/), kids = prof.kids === "yes" || has(/child/);
  return [
    { re: /gambl|betting|speculat|lottery|satta/i, ok: money, why: "gambling lines only when money was asked" },
    { re: /\b(alcohol|meat|eggs?|liquor|tobacco|non-veg)\b/i, ok: has(/addiction|nasha|health/), why: "food and drink rules only when health or addiction was asked" },
    { re: /flirt|affair|loyal|faithful|other (wo)?men/i, ok: married && love, why: "fidelity lines only for a married or committed person asking about the relationship" },
    { re: /\bEMI\b|\bloans?\b|\bdebts?\b/i, ok: debt, why: "loan lines only when the person has loans" },
    { re: /business|\bstock\b|pricing|customers|profit and loss|cash-flow|cash flow/i, ok: business, why: "business lines only for a business owner" },
    { re: /\bwill\b|nominat|legacy|inheritance/i, ok: has(/property|inherit|legal/), why: "will and legacy lines only when property or inheritance was asked" },
    { re: /daughter|sister|\bbua\b|\baunt/i, ok: false, why: "relatives named by tradition (daughter, sister, aunt) may not exist in this person's life" },
    { re: /school|student|fees|children'?s stud/i, ok: kids, why: "school and fee lines only when the person has children" },
    { re: /\b(raise|salary|appraisal|promotion)\b/i, ok: prof.work === "job" || has(/career|job/), why: "salary lines only for someone in a job" },
    { re: /pre-marriage|once a match/i, ok: has(/marri|shaadi/) && prof.relation !== "single", why: "pre-marriage course only once a match is near" },
    { re: /helmet|seat belt|safety gear/i, ok: has(/accident|travel|vehicle|driv/), why: "road-safety lines only when travel or accidents were asked" },
    { re: /\b(workers|employees|staff|government dues)\b/i, ok: prof.work === "job" || prof.work === "business", why: "workplace lines only for someone who works or runs a business" },
    { re: /locked or separate account|fixed share to|the day income arrives/i, ok: !(input_intake_tags && input_intake_tags.includes("money_control:no")), why: "someone else decides this client's money: no account or transfer step (Sakshi gets a private note)" },
    { re: /job search|job applications?|applications (a|per) week/i, ok: prof.work !== "business", why: "job-search lines not for a business owner" },
    { re: /partner terms|business partners?/i, ok: !(input_intake_tags && !input_intake_tags.includes("business:partners")), why: "partner lines only when the form does not rule out business partners" },
    { re: /pregnan|conceiv|fertility/i, ok: prof.kids === "planning" || has(/child|conception/), why: "pregnancy lines only when planning a child" }];
}

// owner 8 Dec 2026 (full-report design, reviewed): the disclaimer on page 1, in Part 2's opening and under every prediction chapter
const DISCLAIMER = "Traditional astrological reading for guidance. Not a guarantee, and not medical, legal or financial advice. Results depend on your own actions. Remedies are optional.";
const PRED_FOOT = "Traditional reading for guidance; not a guarantee. Results depend on your own actions.";
// Part 2 "Your full reading": the engine's reading chapters, moved from Sakshi's note into the client report (Batch A)
const FULL_READING = ["signature", "placements", "lords", "strength", "yogas", "life", "nowperiod", "dasha", "sadesati", "numbers", "basics"];
const PRED_CHAPTERS = new Set(["nowperiod", "dasha", "sadesati"]);
const CALC_ONLY = new Set(["identity", "panchang", "chart", "elements", "astro"]);   // wholly in the report's Part 2, so not repeated in Sakshi's note

// Part 2 of the client report: every calculation, as data, no verdicts (AstroSage-style calculation block, shown from birth).
// Readings of these numbers live in Part 1 and in Sakshi's note. Built from the deep pack (K.calc) and the full report.
const OPINION_ROWS = /^(Good solar months to start|Next planet to mature)/;          // advice, not calculation: Sakshi's note keeps them
const unOpinion = x => String(x).replace(/\s*\((comfortable|uncomfortable|strong|weak|good|bad)\)/gi, "");
const HOUSE_PART = ["", "self and body", "family money and speech", "courage and siblings", "home and mother", "children and learning", "debts, disputes and daily work",
  "marriage and partners", "sudden changes and joint money", "luck, teachers and faith", "career and status", "gains and friends", "expenses and foreign links"];
const GLOSSARY = [["Lagna", "the sign rising in the east at your birth; it fixes your 12 houses"], ["Rashi", "your Moon sign"], ["Nakshatra", "the Moon's star, one of 27, each in 4 padas"],
  ["House", "one of 12 parts of life"], ["Lord", "the planet that rules the sign on a house"], ["Exalted / debilitated", "a planet in its highest / lowest sign"],
  ["Combust", "within a few degrees of the Sun"], ["Vargottama", "in the same sign in the birth chart and the Navamsa"], ["R", "retrograde (moving backwards as seen from Earth)"],
  ["D-charts", "each sign divided into finer parts: D9 Navamsa, D10 career and so on"], ["Bhava Chalit", "houses measured from the lagna degree instead of whole signs"],
  ["Yoga", "a classical combination of planets"], ["Ashtakavarga", "benefic points per planet (0-8) and per sign (total SAV)"], ["Dasha", "planet periods: Vimshottari (120 years), Yogini (36 years)"],
  ["Shadbala", "six-fold planet strength, in rupas"], ["Sade Sati", "Saturn's 7.5-year pass over the signs around your Moon"], ["KP", "Krishnamurti system: house cusps with star and sub lords"]];

function chartPart(R, glanceRows, timeCheck, K) {
  const get = id => R.sections.find(s => s.id === id), of = (id, t) => (get(id) ? get(id).blocks.filter(b => b && b.t === t) : []);
  const out = [], add = (id, title, hi, blocks) => { blocks = blocks.filter(Boolean); if (blocks.length) out.push({ id, title, hi, ch: id, eyebrow: "Part 3 · Your chart and calculations", blocks }); };
  const C = (K && K.calc) || {}, CD = R.calcData || {};
  const AB = { Aries: "Ari", Taurus: "Tau", Gemini: "Gem", Cancer: "Can", Leo: "Leo", Virgo: "Vir", Libra: "Lib", Scorpio: "Sco", Sagittarius: "Sag", Capricorn: "Cap", Aquarius: "Aqu", Pisces: "Pis" };
  const fd = iso => { const d = new Date(iso + "T12:00:00Z"); return d.getUTCDate() + " " + MONTHS_FULL[d.getUTCMonth()].slice(0, 3) + " " + d.getUTCFullYear(); };
  add("part2", "Part 3: Your chart and calculations", "भाग 3: कुंडली और गणना", [
    { t: "p", x: "These are the calculations your reading is built from, set out the way an astrologer sees them: from your birth onwards, numbers only. You do not need them to follow your remedies; any astrologer can use them for a second opinion." },
    { t: "kv", rows: GLOSSARY }]);
  add("identity", "Birth details", "जन्म परिचय", [of("identity", "kv")[0], C.birth ? { t: "kv", rows: C.birth } : null, timeCheck]);
  if (C.avakahada) add("avak", "Avakahada chakra", "अवकहड़ा चक्र", [{ t: "kv", rows: C.avakahada }]);
  add("panchang", "Birth panchang", "जन्म पंचांग", of("panchang", "kv"));
  add("kundli", "Your kundli", "जन्म कुंडली", [...(get("chart") ? get("chart").blocks.filter(b => b && b.t === "kundli") : []),
    C.planets ? { t: "table", head: ["Planet", "Sign", "Degree", "House", "R"], rows: C.planets.map(x => [x[0] + " (" + PL_HI[x[0]] + ")", x[1], x[2], x[3], x[4]]) } : of("chart", "table")[0],
    C.planets ? { t: "table", head: ["Planet", "Nakshatra", "Pada", "Star lord", "State"], rows: C.planets.map(x => [x[0], x[5], x[6], x[7], x[8]]) } : null]);
  if (C.moon_houses) add("moonchart", "Moon chart (Chandra kundli)", "चंद्र कुंडली", [{ t: "kundli", title: "Moon chart: your Moon sign as the 1st house", houses: C.moon_houses }]);
  if (C.chalit_houses) add("chalit", "Bhava Chalit chart", "भाव चलित", [{ t: "kundli", title: "Bhava Chalit (equal houses from the lagna degree)", houses: C.chalit_houses },
    { t: "p", x: C.chalit_moved && C.chalit_moved.length ? "Planets that change house in the Chalit: " + C.chalit_moved.map(m => m[0] + " (" + m[1] + " to " + m[2] + ")").join(", ") + "." : "No planet changes house in the Chalit chart." }]);
  if (C.d9_houses) add("d9", "Navamsa chart (D9)", "नवांश", [{ t: "kundli", title: "Navamsa (D9), North Indian style", houses: C.d9_houses }]);
  if (C.house_lords) add("lordsT", "House lords", "भावेश", [{ t: "table", head: ["House", "Part of life", "Sign", "Lord", "Lord in"], rows: C.house_lords.map(h => [h[0], HOUSE_PART[h[0]], h[1], h[2], h[3]]) }]);
  if (C.vargas) {
    const pl = Object.keys(C.vargas), un = new Set(C.unstable || []), hd = d => d + (un.has(d) ? "*" : "");
    const tb = ds => ({ t: "table", head: ["Planet"].concat(ds.map(hd)), rows: pl.map(p => [p === "Lagna" ? "Asc" : p.slice(0, 2)].concat(ds.map(d => AB[C.vargas[p][d]] || ""))) });
    add("vargaT", "Divisional charts (Shodashvarga)", "षोडशवर्ग", [tb(["D1", "D2", "D3", "D4"]), tb(["D7", "D9", "D10", "D12"]), tb(["D16", "D20", "D24", "D27"]), tb(["D30", "D40", "D45", "D60"]),
      un.size ? { t: "note", kind: "info", x: "* These charts change if the birth time is a few minutes off." } : null]);
  }
  const yg = of("yogas", "cards").flatMap(b => b.items).map(c => String(c.h).split(" · "));
  const cancelled = (of("astro", "kv").flatMap(b => b.rows).find(r => r && /^Yogas formed but cancelled/.test(r[0])) || [])[1];
  if (yg.length || cancelled) add("yogasT", "Yogas in your chart", "योग", [{ t: "table", head: ["Yoga", "Weight"], rows: yg.map(y => [y[0], (y[1] || "").replace("popular belief", "popular rule")])
    .concat(cancelled ? String(cancelled).split("; ").map(y => [y, "formed but cancelled"]) : []) }]);
  if (C.bav && C.sav) {
    const P7 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"], SG = Object.keys(AB);
    add("avT", "Ashtakavarga", "अष्टकवर्ग", [{ t: "table", head: ["Sign"].concat(P7.map(p => p.slice(0, 2)), ["SAV"]), rows: SG.map((g, i) => [AB[g]].concat(P7.map(p => C.bav[p][i]), [C.sav[i]])) },
      { t: "p", x: "Planet totals: " + P7.map(p => p.slice(0, 2) + " " + C.bav[p].reduce((a, b) => a + b, 0)).join(", ") + ". SAV total " + C.sav.reduce((a, b) => a + b, 0) + " (average 28 per sign)." }]);
  }
  if (C.kp_cusps) add("kpT", "KP cusps, planets and significators", "केपी", [{ t: "table", head: ["Cusp", "Sign", "Degree", "Star lord", "Sub lord"], rows: C.kp_cusps },
    { t: "table", head: ["Planet", "Sign", "Star lord", "Sub lord"], rows: C.kp_planets },
    C.kp_significators ? { t: "table", head: ["House", "L1", "L2", "L3", "L4"], rows: C.kp_significators } : null,
    C.kp_significators ? { t: "note", kind: "info", x: "L1 planets in the star of the occupants, L2 occupants, L3 planets in the star of the owner, L4 owner." } : null]);
  const ast = of("astro", "kv").flatMap(b => b.rows).filter(r => r && !OPINION_ROWS.test(r[0]) && !/^Yogas formed but cancelled/.test(r[0])).map(r => [r[0], unOpinion(r[1])]);
  if (ast.length) add("astroT", "For your astrologer: technical numbers", "ज्योतिषी के लिए", [{ t: "kv", rows: ast }]);
  const el = of("elements", "bars")[0];
  if (el) add("elementsT", "Element balance", "तत्व", [{ t: "table", head: ["Element", "Points"], rows: el.items.map(x => [x.label, x.value]) }]);
  add("dashaT", "Dasha periods (dates)", "दशा", [CD.dashas && CD.dashas.length ? { t: "table", head: ["Vimshottari", "From", "To", "Age"], rows: CD.dashas.map(d => [(d[4] === "now" ? "Now: " : "") + d[0], d[1], d[2], d[3]]) } : of("dasha", "dasha")[0],
    ...of("dasha", "table"),
    C.yogini && C.yogini.length ? { t: "table", head: ["Yogini", "Lord", "From", "To"], rows: C.yogini.map((y, i) => { const nowIso = new Date().toISOString().slice(0, 10); return [(y[2] <= nowIso && nowIso < y[3] ? "Now: " : "") + y[0] + (i === 0 ? " (balance at birth)" : ""), y[1], i === 0 ? "birth" : fd(y[2]), fd(y[3])]; }) } : null, ...of("dasha", "note")]);
  add("sadeT", "Sade Sati dates", "साढ़े साती", [CD.sade && CD.sade.length ? { t: "table", head: ["Sade Sati", "Your age"], rows: CD.sade.map(x => [(x[2] === "now" ? "Now: " : "") + x[0], x[1]]) } : of("sadesati", "table")[0]]);
  const nums = of("numbers", "cards").flatMap(b => b.items).map(c => String(c.h).match(/^([\w ]+?) (\d+) · (.+)$/)).filter(Boolean);
  if (nums.length) add("numbersT", "Your numbers", "अंक", [{ t: "table", head: ["Number", "Value", "Planet"], rows: nums.map(m => [m[1], m[2], m[3]]) }]);
  return out;
}

const REMEDY_KEEP = new Set(["letter", "answers", "plan", "daily", "vastu", "home", "rules", "fr_periodplan", "fr_mechanism", "fr_doshas", "fr_lalkitab", "fr_numbers", "fr_catalogue"]);
function buildClientReport(input) {
  // scope "remedy" (owner 9 Dec 2026): the full engine runs, then only the plan, the periods and each planet's working are kept
  // scope "phal" (owner 9 Dec 2026): the direct Kundli Phal report, English or Hindi (input.lang)
  if (input.scope === "phal") { const X = buildClientReport(Object.assign({}, input, { scope: "complete" })), ph = X.phal;
    const L = input.lang === "hi" ? "hi" : "en";
    if (!ph || ph.error || !ph[L]) return Object.assign({}, X, { client: Object.assign({}, X.client, { error: "Kundli Phal could not be built" + (ph && ph.error ? ": " + ph.error.split("\n")[0] : "") }) });
    const U = PH_UI[L], hm = t => L === "hi" && t ? String(t).replace(/\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b/g, x => HI_MONTH[MONTHS.indexOf(x)]) : t;
    const m = Object.assign({}, X.client.meta, { scope: "phal", copy: "client", lang: L, scopeLabel: L === "hi" ? "कुंडली फल" : "Kundli Phal", born: hm(X.client.meta.born), generated: hm(X.client.meta.generated),
      ui: { born: U.born, made: U.made, toc: U.toc, ctaHead: U.ctaHead, foot: U.foot, cta: L === "hi" ? "साक्षी के साथ यह रिपोर्ट पढ़ना चाहते हैं? व्यक्तिगत मार्गदर्शन ₹99 से, व्हाट्सऐप पर।" : null } });
    return Object.assign({}, X, { client: Object.assign({}, X.client, { meta: m, sections: ph[L], chapters: {}, warnings: L === "hi" && (X.client.warnings || []).length ? ["आपकी कुंडली में कुछ बातें जन्म समय पर बहुत निर्भर हैं; कृपया अपना जन्म समय पक्का कर लें।"] : (X.client.warnings || []) }) }); }
  if (input.scope === "remedy") { const X = buildClientReport(Object.assign({}, input, { scope: "complete" }));
    if (X.client && X.client.meta && X.client.meta.copy === "client") X.client = Object.assign({}, X.client, { meta: Object.assign({}, X.client.meta, { scope: "remedy", scopeLabel: "Your remedy plan" }), sections: X.client.sections.filter(x => REMEDY_KEEP.has(x.id)) });
    { let n = 0; if (X.client.meta.scope === "remedy") X.client.sections = X.client.sections.map(x => /^\d+\. /.test(x.title) ? Object.assign({}, x, { title: (++n) + ". " + x.title.replace(/^\d+\. /, "") }) : x); }
    return X; }
  const R = buildReport(input);                       // the full report, kept whole as Sakshi's copy
  const Q = input.problems;
  if (R.error || !Q || !Q.areas || !Q.areas.length || Q.mode === "stop" || R.meta.depth < 4) {
    return { client: R, sakshi: R, note: !Q ? "no questions given: the client copy is the full report" : Q.mode === "stop" ? "safety stop" : "" };
  }
  const K = input.pack || {}, prof = Object.assign({}, input.profile || {}), keys = Q.areas.map(a => a.key);
  const rules = relevanceRules(prof, keys, input.intake ? input.intake.tags || [] : null), hidden = [];
  const secular = prof.preference === "secular";
  const keep = (t, where) => { for (const r of rules) if (r.re.test(t) && !r.ok) { hidden.push([where, t, r.why]); return false; }
    if (secular && /prayer|chalisa|mantra|stotra|puja|temple|worship|aarti|arghya|rising sun|hridayam|namah|japa|suktam|sahasranama|shivling/i.test(t)) { hidden.push([where, t, "secular preference"]); return false; } return true; };
  const first = (input.name || "").trim().split(/\s+/)[0] || "";
  const words = input.problemsText ? String(input.problemsText).split(/\s*,\s*/).filter(Boolean) : Q.areas.map(a => a.title.toLowerCase());
  const FQ = {}; for (const f of Q.faults || []) FQ[f.id] = f;
  const phases = K.phases || {}, seenPhase = new Set(), shownSteps = new Set();
  const S = [], sec = (id, title, hi, blocks) => S.push({ id, title, hi, ch: id, blocks: blocks.filter(Boolean) });
  const fmtDay = iso => { const d = new Date(iso + "T12:00:00Z"); return d.getUTCDate() + " " + MONTHS_FULL[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const fmtD = iso => { const d = new Date(iso + "T12:00:00Z"); return MONTHS_FULL[d.getUTCMonth()] + " " + d.getUTCFullYear(); };
  const PLAIN = { Sun: "confidence and authority", Moon: "mind and feelings", Mars: "energy and drive", Mercury: "communication and skill", Jupiter: "wisdom and good fortune",
    Venus: "love and comfort", Saturn: "duty and slow results", Rahu: "ambition and restlessness", Ketu: "detachment and letting go" };
  const pName = p => PNAME(p) + " (" + PLAIN[p] + ")";
  let nC = { good: 0, mixed: 0, care: 0 };
  const short = a => {
    const sd = a.sides || [], good = sd[0] && sd[0].what, hard = sd[1] && sd[1].what && (words.some(w => /partner/i.test(w)) ? sd[1].what : sd[1].what.replace(/\s*(and|,)\s*partner trouble/i, "")), t = CTONE[a.tone] ? a.tone : "care", i = CTONE[a.tone] ? nC[t]++ % 3 : 0;
    if (!CTONE[a.tone]) return /mental|stress|mind|sleep/.test(a.key) ? "Stress is common and it can be eased. These small steps help the mind settle." : /health|body/.test(a.key) ? "No health verdict here: a doctor always comes first. These everyday steps support your body." : "This is a tender area, so you get care steps here, not a verdict.";
    if (t === "good") return ["Your chart supports this" + (good ? ", especially " + good : "") + ". Keep it steady with the steps below.",
      "This area has real backing in your chart" + (good ? " for " + good : "") + ". The steps below help you use it.",
      "A supported area" + (good ? ": " + good + " comes more easily to you" : "") + ". Do not neglect it."][i];
    if (good && a.title.toLowerCase().split(/[ ,]+/).some(w => w.length > 3 && good.toLowerCase().includes(w))) { /* keep phrase but avoid 'support for family support' */ }
    if (t === "mixed") return [(good && hard ? "Some help, some effort. Your chart backs " + good + "; the work is on " + hard + "." : "Some help, some effort."),
      (good && hard ? "Both sides show here: " + good + " is supported, while " + hard + " needs attention." : "Both sides show here, so steady habits decide the result."),
      (good && hard ? "Half and half: you have backing for " + good + ", and " + hard + " is where the effort goes." : "Half and half, so the steps below tip the balance.")][i];
    return ["This area asks more effort from you than most. It is not a closed door" + (hard ? "; the work is on " + hard : "") + ".",
      "Expect slower results here, so a clear plan matters more than luck" + (hard ? ". Put your effort on " + hard : "") + ".",
      "Your chart asks for patience and structure here" + (hard ? ", especially around " + hard : "") + ". Small steps add up."][i];
  };
  const careTxt = t => t ? t.split(/;\s*/).filter(x => !/^(never|no predict|no explicit|private|say '|support the person|frame as|speak of)/i.test(x.trim())).map(x => cap1(x.trim())).join(". ").replace(/\.?$/, ".") : null;
  const seenWhy = new Set(), TAILS = ["Patience and a practical plan work best here.", "Here steady routine beats quick fixes.", "Slow, regular effort is what moves this area.", "Small, repeated steps count for more here than big moves.", "A written plan you can follow helps most here."]; let nT = 0;
  const why = a => { const ps = (a.faults || []).map(id => FQ[id] && FQ[id].planet).filter(Boolean).slice(0, 2), k = ps.join("+");
    if (ps.length && seenWhy.has(k)) return "The same planets, " + andList(ps.map(p => PNAME(p)), ", ") + ", are behind this one too, so the same patience helps."; seenWhy.add(k);
    return ps.length ? "In your chart " + andList(ps.map(pName), ", ") + (ps.length > 1 ? " are" : " is") + " most involved here. " + (a.tone === "good" ? (ps.length > 1 ? "They help this area." : "It helps this area.") : (TAILS[nT++] || "")) : ""; };
  const phaseLine = a => { const ta = TL_AREA(a.key), ph = ta && phases[ta]; if (!ph || !ph.now) return null;
    if (seenPhase.has(ta)) return "Phase: same as the card above."; seenPhase.add(ta);
    const d = ph.now.direction, n = ph.next;
    let t = "**Phase now** (till " + fmtD(ph.now.end) + "): tradition reads it as " + (d < -0.3 ? "asking extra effort here" : d > 0.3 ? "supporting this area" : "fairly steady for this area") + ".";
    if (n) { const dd = n.direction - d; t += " The next phase (" + fmtD(n.start) + " to " + fmtD(n.end) + ") is read as " + (dd > 0.25 ? "lighter" : dd < -0.25 ? "asking about the same or more effort, so keep the steps going" : "much the same") + "."; }
    return t; };
  const steps = a => { const out = [];
    for (const t of (a.do_first || []).concat(a.live_by || [], a.helps || [])) { if (out.length >= 2 && (a.helps || []).includes(t)) continue; const x = noParen(t); if (shownSteps.has(x)) continue; if (out.length >= 3) { hidden.push([a.title, x, "past the 3-step cap of the card"]); continue; } if (!keep(t, a.title)) continue; out.push(x); shownSteps.add(x); }
    return out; };

  // groups: one card per chart reading (money and debt read the same houses, so they share a card)
  const GK = g => g === "debt" ? "money" : g;
  const groups = [];
  for (const a of Q.areas) { const jd = a.jyotish, k = jd ? GK(jd.group) : "care:" + a.key; let G = groups.find(x => x.k === k);
    if (!G) groups.push(G = { k, areas: [], j: null }); G.areas.push(a); if (jd && (!G.j || jd.group === "debt")) G.j = jd; }
  const LENS = { LEAK: "Leaking", BURN: "Burning", OBSTRUCT: "Blocked", "NOT BUILDING": "Not building" };
  const shownRem = new Set(), weekRem = [], shownLine = new Set(), shownActive = new Set();
  const toneOfG = G => G.areas.some(a => a.tone === "care") ? "care" : G.areas.some(a => a.mismatch) ? "split" : G.areas.every(a => a.tone === "good") ? "good" : CTONE[G.areas[0].tone] ? "mixed" : "careonly";
  const MAXPR = 2, shownPl = new Set(); let prayN = 0, mmSaid = 0;
  // C5: said once, naming every area where the chart reads supportive but the client says it is hard
  const mmAreas = Q.areas.filter(a => a.mismatch).map(a => a.title.toLowerCase());
  const mmText = mmAreas.length ? "Your chart reads " + andList(mmAreas, ", ") + " as supportive, but you say " + (mmAreas.length > 1 ? "they are" : "it is") + " hard right now; the plan goes by what you live." : null;   // B7: at most 2 prayers in the whole client copy, counted here for every card
  const BAL = Q.balance || {}, prayOk = p => !p || !BAL[p] || BAL[p].prayer_ok;
  // P2: the practical step comes first. The plan's own real-world steps (not tied to a planet card) lead the first card.
  const MC = !!(Q.start_with && Q.start_with.money_control_note) || !!(input.intake && (input.intake.tags || []).includes("money_control:no"));
  const SW = Q.start_with || {}, planSteps = [].concat(SW.weekly || [], SW.once || []).filter(x => !/ card\)$/.test(x) && !/prayer|stotra|chalisa|puja|mantra/i.test(x) && !(MC && /account|transfer|income arrives|salary|fixed share|emergency fund/i.test(x)) && keep(x, "Do first"))
    .sort((a, b) => /emergency|salary|income arrives|budget|cap/i.test(b) - /emergency|salary|income arrives|budget|cap/i.test(a)).map(x => x.replace(/ \((monthly|weekly)\)$/, ""));
  const gCard = G => { const jd = G.j, a0 = G.areas[0], title = G.areas.map(a => a.title).join(" · ");
    for (const a of G.areas) if (jd) for (const t of (a.do_first || []).concat(a.helps || [])) hidden.push([a.title, noParen(t), "practical step: the client copy shows the first one or two under Do first; the rest are in Sakshi's copy"]);
    if (!jd) { const mind = /mental|stress|mind|sleep|grief/.test(a0.key), pl = mind ? "Moon" : "Sun", F = (Q.faults || []).find(f => f.planet === pl), ch = Q.chart_faults && Q.chart_faults[pl];
      const TP = { debilitated: "is in its weakest sign", combust: "sits too close to the Sun", afflicted: "is pressed by a harsh planet", hidden_house: "sits in a hidden house", weak: "has low strength", retrograde: "moves backward" };
      const state = ch && ch.length && TP[ch[0][0]] ? "In your chart the " + pl + " " + TP[ch[0][0]] + ", so it needs this support." : "";
      const sup = mind ? { x: "Support the Moon: water to a Shivling or Om Namah Shivaya on Mondays; time with your mother; keep drinking water clean.", why: "Tradition links the mind to the Moon. " + state }
                       : { x: "Support the Sun: offer water to the rising Sun on Sundays (Aditya Hridayam if you like); keep a fixed wake-up time.", why: "Tradition links the body's vitality to the Sun. " + state };
      const st = steps(a0).filter(x => !/social media/i.test(x)).slice(0, 1);
      const fresh = !shownRem.has(sup.x.split(":")[0]) && prayOk(pl) && prayN < MAXPR;
      if (fresh) { prayN += 1; shownRem.add(sup.x.split(":")[0]); weekRem.push({ text: sup.x, day: mind ? "Monday" : "Sunday", worry: a0.title }); }
      // no prayer allowed here (balance or the 2-prayer cap): the planet still gets its remedy, as steady conduct (review B, round 2)
      const conductSup = mind ? { x: "Steady the Moon: fixed sleep and meal times; a calm talk with someone you trust; time with your mother.", why: "Tradition links the mind to the Moon; a steady routine is its gentlest remedy." }
                              : { x: "Steady the Sun: a fixed wake-up time and a short walk in morning light.", why: "Tradition links the body's vitality to the Sun; a steady morning is its gentlest remedy." };
      const useC = !fresh && !shownRem.has(conductSup.x.split(":")[0]);
      if (useC) shownRem.add(conductSup.x.split(":")[0]);
      return { t: "answer", h: title, hi: a0.hi, tone: "careonly", short: short(a0), rem: fresh ? [sup] : useC ? [conductSup] : [], steps: st, care: careTxt(a0.care) }; }
    const lines = jd.lines.filter(l => { const k = l.short || l.fact; if (shownLine.has(k)) return false; shownLine.add(k); return true; })
      .map(l => "**" + (l.label || LENS[l.lens]) + ":** " + cap1(l.short || l.fact) + "." + (l.active_now && !shownActive.has(l.planet) && shownActive.add(l.planet) ? " " + l.planet + " runs your current period, so tradition reads this line as active now." : ""));
    const side = (jd.side || "").split(/\. You also have |^Your chart has /).filter(Boolean).filter(x => !shownLine.has(x) && shownLine.add(x)).map((x, i, A) => i || !/^a |^Jupiter \(wisdom, children and blessings\) (casting|sitting)/.test(x) ? x : "your chart has " + x).join(". You also have ") || null;
    const rkey = r => r.lk ? "LK" : (r.text.split(/ on |:/)[0].replace(/ with the family/, "")).trim();
    // Batch A1: a planet pressing hardest on these questions (or running the period) without a classical fault line still
    // gets its remedy in the client copy: prayer on its day when it is calmed or built up, never daan; conduct otherwise
    const pc = (Q.faults || []).filter(f => f.kind === "pressure" && (f.touches || []).some(t => G.areas.some(a => a.key === t.area)));
    const runsTxt = f => (f.facts || []).find(x => /runs your current/.test(x));
    const pRem = pc.filter(f => f.worship).map(f => ({ text: f.worship.replace(/\.$/, "") + ".", day: f.day ? f.day + "s" : "", planet: f.planet, answers: null,
      why: f.planet + " presses most here" + (runsTxt(f) ? " and runs your period" : "") + (f.action === "calm" ? "; calmed by prayer only, no daan, so nothing it gives you is given away." : "; a short prayer builds it gently.") }));
    // Batch B: the balance decision per planet. Too much of a planet in the client's own words, a planet at the enough
    // line or a small need: no prayer for it; a restraint line instead. At most 2 prayers in the whole copy (B7).
    const xc = (Q.faults || []).filter(f => BAL[f.planet] && BAL[f.planet].excess && BAL[f.planet].excess.length && (f.touches || []).some(t => G.areas.some(a => a.key === t.area)));
    const xCond = xc.map(f => ({ text: f.remedies[0].text + ((f.remedies.find(r => r.fault === "balance" && r !== f.remedies[0]) || {}).text ? "; " + f.remedies.find(r => r.fault === "balance" && r !== f.remedies[0]).text.replace(/^./, m => m.toLowerCase()) : ""), why: "Your own words show too much " + f.planet + " (" + BAL[f.planet].excess.join(", ") + "), so it gets restraint and a free outlet, not a prayer that would add more." }));
    const pCond = pc.map(f => ({ text: f.remedies[0].text, why: "The steadiest remedy for " + f.planet + "." }));
    const pSeen = new Set();   // one prayer per planet: the balance-led pressure prayer wins over a classical line for the same planet
    const remAll = pRem.concat(jd.remedies).filter(r => !shownRem.has(rkey(r)) && keep(r.text, title) && (prayOk(r.planet) || r.role === "area_practice"))   // Batch F: the worry's own stotra stays
      .filter(r => !r.planet || (!pSeen.has(r.planet) && !shownPl.has(r.planet) && pSeen.add(r.planet))), rem = remAll.slice(0, Math.max(0, MAXPR - prayN));
    prayN += rem.length; rem.forEach(r => r.planet && shownPl.add(r.planet));
    for (const r of jd.remedies.filter(r => !prayOk(r.planet) && r.role !== "area_practice")) hidden.push([title, r.text, "balance: no prayer for " + r.planet + " now"]);
    for (const h of (jd.held_back || [])) hidden.push([title, h.text, h.reason || "balance check"]);   // Batch F: what reconcile removed
    for (const r of remAll.slice(rem.length)) hidden.push([title, r.text, "past the cap of " + MAXPR + " prayers at a time"]); rem.forEach(r => { shownRem.add(rkey(r)); weekRem.push(Object.assign({ worry: ({ money: jd.group === "debt" ? "money and loans" : "money", business: "business", career: "work", marriage: "marriage", family: "family peace", in_laws: "sasural" })[GK(jd.group)] || G.areas[0].title }, r)); });
    const condAll = xCond.concat(pCond, jd.conduct).filter(c => !shownRem.has(c.text) && keep(c.text, title)), cond = condAll.slice(0, 2);
    for (const c of condAll.slice(2)) hidden.push([title, c.text, "past the 2-line cap for living it from the chart"]); cond.forEach(c => shownRem.add(c.text));
    return { t: "answer", h: title, hi: G.areas.map(a => a.hi).join(" · "), tone: toneOfG(G), diag: lines, side, why: G.areas.some(a => a.mismatch) && !mmSaid++ ? mmText : null,
      rem: rem.map(r => ({ x: r.text, why: r.why })), cond: cond.map(c => ({ x: cap1(c.text), why: c.why })),
      steps: (G === groups[0] ? planSteps.slice(0, 1) : []).concat(xc.map(f => (f.remedies.find(r => /write down|track|note every/i.test(r.text)) || {}).text).filter(Boolean),
        G === groups[0] ? planSteps.slice(1) : [], G.areas.map(a => (a.do_first || [])[0]).filter(Boolean)).filter(x => keep(x, title))
          .filter(x => !(/job search|growth plan|job applications/i.test(x) && !G.areas.some(a => /career|job|business|earning/.test(a.key)) && hidden.push([title, x, "a work step filed under a non-work worry (judges 8 Dec 2026)"]))).map(cap1).filter((x, i, A) => A.indexOf(x) === i).slice(0, 2),
      safe: G.areas.some(a => /debt/.test(a.key)) ? "Saturn rewards order: list every loan with its rate, keep every minimum payment current, put spare money on the costliest loan first and speak to your lender early; free credit counselling is there if it feels like too much. Never skip a payment or borrow for a remedy." : null,
      care: G.areas.map(a => careTxt(a.care)).filter(Boolean)[0] || null };
  };
  const cards = groups.map(gCard);   // gCard counts prayers in prayN (B7)
  for (const c of cards) if (c.care && (c.steps || []).some(x => /doctor/i.test(x)) && /doctor/i.test(c.care)) c.care = null;   // said once per card

  // 1. letter: the chart's answer per worry
  const mindAsked = keys.some(k => MIND_KEYS.test(k));
  const md = Q.period ? Q.period.replace(/^Your period now:\s*/, "").replace(/\.$/, "") : "";
  const anyPh = Object.values(phases).find(p => p && p.now), whenLines = [], wSeen = new Set();
  for (const a of Q.areas) { const ta = TL_AREA(a.key), ph = ta && phases[ta]; if (!ph || !ph.now || wSeen.has(ta)) continue; wSeen.add(ta);
    if (/health|marriage|children|mental/.test(ta)) { hidden.push(["where you are now", ph.name + " phase reading", "no timing for health, marriage, children or the mind in the client copy"]); continue; }
    const d = ph.now.direction;
    if (whenLines.length < 3) whenLines.push("**" + cap1((prof.debt === "no" && !keys.includes("debt_loans") ? ph.name.replace(/\/debt$/, "") : ph.name).replace("/", " and ")) + ":** tradition reads the phase till " + fmtD(ph.now.end) + " as " + (d < -0.3 ? "asking more effort" : d > 0.3 ? "supportive" : "fairly steady") + " here."); }
  const WARM = [[/marriage_timing/, "Waiting is hard, and it says nothing about your worth."], [/marital|love/, "Every close relationship goes through tired phases."],
    [/in_laws/, "Sasural tension is one of the most common worries we hear."], [/debt/, "Loans feel heavy, and your chart shows where the pressure comes from."],
    [/business/, "Many businesses go through a loss phase."], [/saving|expens|money/, "When money does not stay, the chart usually shows where it slips away."],
    [/career|job/, "Growth at work has its own houses in the chart."], [/family/, "Family peace has its own houses in the chart."]];
  const helper = K.strength && K.strength.helper;
  const letterLine = (G, c) => { const a0 = G.areas[0], w = (WARM.find(x => G.areas.some(a => x[0].test(a.key))) || [])[1];
    if (!G.j) return "**" + c.h + ":** " + short(a0);
    const l = G.j.lines;
    return "**" + c.h + ":** " + (w ? w + " " : "") + (l.length ? "Your chart shows: " + l.slice(0, 1).map(x => "**" + (x.label || LENS[x.lens]).toLowerCase() + "**, " + (x.short || x.fact)).join("; ") + "." : "No strong fault line shows here.") +
      (c.side ? " On your side: " + (/^(Your|A |The )/.test(c.side) ? c.side.charAt(0).toLowerCase() + c.side.slice(1) : c.side) + "." : ""); };
  const week = [], firstStep = ((cards.find(c => c.steps && c.steps.length && c.rem && c.rem.length) || {}).steps || [])[0];
  for (const r of weekRem) { if (week.length >= 3) break; if (!week.some(x => x.planet === r.planet)) week.push(r); }
  sec("letter", "Your reading", "आपकी रीडिंग", [
    { t: "note", kind: "info", x: DISCLAIMER },
    { t: "p", x: "Dear " + (first || "friend") + "," },
    { t: "p", x: "You asked about **" + andList(words, ", ") + "**. Here is what your chart shows for each, and what is on your side." },
    { t: "list", items: groups.map((G, i) => letterLine(G, cards[i])) },
    (week.length || firstStep) ? { t: "p", x: "**Start this week with " + (firstStep ? "one practical step" + (week.length ? " and " : "") : "") + ["", "one remedy", "two remedies", "three remedies"][week.length] + ":**" } : null,
    (week.length || firstStep) ? { t: "list", items: (firstStep ? ["First: " + firstStep.replace(/\.$/, "")] : []).concat(week.map(r => (r.worry ? "For " + r.worry.toLowerCase() + ": " : "") + r.text.replace(/\.$/, ""))) } : null,
    { t: "p", x: "**Where you are now:** your chart is in its " + md + " phase" + (anyPh ? " until " + fmtD(anyPh.now.end) : "") + "." + (whenLines.length ? " How tradition reads it for your questions:" : "") },
    whenLines.length ? { t: "list", items: whenLines } : null,
    { t: "p", x: "This is a reading for guidance, not a guarantee; your own steps decide the result." },
    { t: "p", x: "Read this as guidance, not a verdict. — Sakshi" },
    // the end note moved to the page-1 disclaimer (owner 8 Dec 2026)
  ]);

  // 2. answer cards
  sec("answers", "What your chart shows, worry by worry", "आपके सवाल", [{ t: "answers", items: cards },
    // "How the remedies work" moved into the "why these remedies" section (owner 8 Dec 2026)
    { t: "note", kind: "info", x: "These readings and remedies follow classical Jyotish and Lal Kitab tradition. Read them as guidance for where to put your effort." }]);

  // 3. remedy week: every remedy shown, by its day, plus the chart conduct for every day
  const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const PRAYERS = ["Om Namah Shivaya", "Aditya Hridayam", "Hanuman Chalisa", "Sri Suktam", "Vishnu Sahasranama", "Durga Chalisa", "Rin Mochan"];
  const byDay = {}; for (const r of weekRem) { const d = DAYS.find(x => (r.day || "").startsWith(x)) || DAYS.find(x => (r.text || "").includes(x)), L = (byDay[d || "Any day"] = byDay[d || "Any day"] || []);
    const pr = PRAYERS.filter(w => r.text.includes(w)); if (pr.length && pr.every(w => L.some(x => x.includes(w)))) continue; L.push(r.text.replace(/\.$/, "")); }
  const lkRows = (byDay["Any day"] || []).filter(x => /^Lal Kitab/.test(x));     // Lal Kitab house remedies: shown with family, ancestors and nature
  if (byDay["Any day"]) { byDay["Any day"] = byDay["Any day"].filter(x => !/^Lal Kitab/.test(x)); if (!byDay["Any day"].length) delete byDay["Any day"]; }
  if (secular) for (const x of lkRows) hidden.push(["remedies", x, "secular mode: Lal Kitab folk remedies are left out of the reading"]);
  const condAll = cards.flatMap(c => (c.cond || []).map(x => x.x));
  const REM = "Part 1 · Your remedies";
  // Remedy chapter order (owner, 6 Dec): 1 prayer and giving by day, 2 living it every day, 3 home and Vastu (fresh page, every planet behind the worries),
  // 4 family, ancestors and nature (Lal Kitab), 5 good days to begin and act, 6 rules and the 43-day check. Each kind appears once.
  sec("plan", "Your remedy week: prayer and giving", "उपाय का सप्ताह", [
    { t: "p", x: "Each planet has its own day: say its prayer then, and give a little of its things where shown." },
    { t: "p", x: "**Before you start:** give each worry a score from 0 to 10 and note it down. Never borrow, or pay big money, for any remedy; small giving within your means is what tradition asks." },
    DAYS.concat(["Any day"]).some(d => byDay[d]) ? { t: "list", items: DAYS.concat(["Any day"]).filter(d => byDay[d]).map(d => "**" + d + ":** " + byDay[d].join("; ")) }
      : { t: "p", x: "**No prayer is needed this month.** The planets behind your questions sit right at the enough line, so building them could tip them over. Your remedies now are the everyday steps below and your first practical step; Sakshi re-checks this at day 43." },
    { t: "p", x: "Stay calm; a prayer can also be said silently." }]);
  if (condAll.length) sec("daily", "Living it every day", "रोज़ का आचरण", [
    { t: "p", x: "Tradition counts living a planet's virtue as the steadiest remedy. From your chart:" },
    { t: "list", items: condAll }]);
  S.filter(x => ["plan", "daily"].includes(x.id)).forEach(x => x.eyebrow = REM);

  // 3b. home, Vastu and family remedies for the same planets (nothing from the full report's remedy chapter is dropped)
  const fp = []; for (const c of groups) for (const l of (c.j ? c.j.lines : [])) if (!fp.includes(l.planet)) fp.push(l.planet);
  const homeAll = fp.filter(p => VASTU_TIP[p]), homeP = homeAll.slice(0, 6);
  for (const p of homeAll.slice(6)) hidden.push(["home (Vastu)", "Vastu for " + p + " (" + DIRECTION[p] + "): " + VASTU_TIP[p], "past the 6-planet cap; the six planets most behind the worries are shown"]);
  const LENSV = { LEAK: "drains", BURN: "burns", OBSTRUCT: "blocks", "NOT BUILDING": "holds back" };
  const lineOfP = p => { for (const c of groups) for (const l of (c.j ? c.j.lines : [])) if (l.planet === p) return { l, w: l.about || c.areas[0].title.toLowerCase() }; return null; };
  const VT = p => BAL[p] && ((BAL[p].excess && BAL[p].excess.length) || BAL[p].action !== "strengthen") ? "keep this corner clean and uncluttered; add nothing new to it for now." : VASTU_TIP[p];   // B1
  const vastu = homeP.map(p => { const x = lineOfP(p); return "**" + DIRECTION[p] + ", for " + p + ":** " + VT(p) +
    " (" + p + " " + (x ? (x.l.verb ? x.l.verb.replace("%", "your " + x.w) : LENSV[x.l.lens] + " your " + x.w) : "is behind your questions") + ".)"; });
  const ruler = K.ruling_planet || ((R.sections.find(x => x.id === "basics") || { blocks: [] }).blocks.flatMap(b => (b && b.rows) || []).map(r => /ruling planet/i.test(r[0]) && String(r[1]).split(" ")[0]).find(Boolean));
  if (ruler && VASTU_TIP[ruler] && !homeP.includes(ruler)) vastu.push("**" + DIRECTION[ruler] + ", for " + ruler + " (your ruling planet):** " + VT(ruler));
  if (vastu.length) sec("vastu", "Your home and Vastu", "घर और वास्तु", [
    { t: "p", x: "Tradition gives each planet a direction of the home. Set right the directions of the planets behind your worries, one corner at a time:" },
    { t: "list", items: vastu }, { t: "note", kind: "info", x: "No breaking walls and no costly changes: cleaning, light, order and repair are the remedy." }]);
  const home = [];
  // relatives named by tradition are shown only when they can exist in this life (daughter, sister, aunt never; spouse only if married)
  const relOf = p => { const all = String(LK_REL[p] || "").split(/,\s*|\s+and\s+/), ok = all.filter(x => x && !/daughter|sister|\bbua\b|aunt/i.test(x) && !(/spouse|wife|husband/i.test(x) && prof.relation !== "married"));
    return ok.length === all.length ? String(LK_REL[p] || "") : ok.length > 1 ? ok.slice(0, -1).join(", ") + " and " + ok[ok.length - 1] : ok.join(""); };
  for (const p of homeP.filter(p => LK_REL[p] && relOf(p) !== LK_REL[p])) hidden.push(["Family ties (Lal Kitab)", p + " is tied to " + LK_REL[p], "relatives named by tradition shown only when they can exist in this person's life"]);
  const rel = homeP.filter(p => relOf(p));
  if (!secular && rel.length) home.push("**Family ties (Lal Kitab):** " + rel.map(p => p + " is tied to " + relOf(p)).join("; ") + ". Keep those bonds warm; a kind word or visit is the remedy.");
  if (!secular && lkRows.length) home.push("**Lal Kitab remedy (43 days):** " + lkRows.map(x => x.replace(/^Lal Kitab, /, "")).join("; ") + ". Do this 43-day remedy alone, without another Lal Kitab house remedy alongside.");
  if (!secular && K.lal_kitab_rin && K.lal_kitab_rin.length) { const byRem = {}; for (const r of K.lal_kitab_rin) { const k = r.remedy.replace(/\s*\(Lal Kitab practice\)/, "").replace(/^family remedy:\s*/i, ""); (byRem[k] = byRem[k] || []).push(r.rin.replace(/\s*\(daughter\/sister\)/i, " (the girls of the family)") + " (" + r.planets.join(" and ") + ")"); }
    home.push("**Family debt (Lal Kitab rin):** " + Object.entries(byRem).map(([k, v]) => v.join(" and ") + ": " + k).join("; ") + ". This is folk tradition, done once, small and shared, only if family members wish to join; never ask anyone for money."); }
  if (!secular && K.trees) home.push("**Tree remedy:** your birth-star tree is " + K.trees.birth_star_tree + (homeP.length ? "; the trees for the planets above are " + homeP.map(p => p + ": " + String(K.trees.planet_trees[p] || "").split(" (")[0]).filter(x => !/: $/.test(x)).join(", ") : "") + ". Plant or adopt one and water it regularly.");
  if (home.length) sec("home", "Family, ancestors and nature", "परिवार, पितर और प्रकृति", [{ t: "list", items: home }]);
  S.filter(x => ["vastu", "home"].includes(x.id)).forEach(x => x.eyebrow = REM);
  { const v = S.find(x => x.id === "vastu"); if (v) v.newPage = true; }

  // 4. planets in two lines (max three) + the support planet
  const pf = (Q.faults || []).slice(0, 3);
  sec("planets", "Your planets in two lines", "आपके ग्रह", [{ t: "list", items: pf.map(f => {
    const m = (f.means || [])[0], part = m && m.your_part;
    return "**" + cap1(PNAME(f.planet)) + "** stands for " + PL_KEY[f.planet] + ". In your chart it " + (f.types.includes("combust") ? "sits right next to the Sun, so its results come quietly and need patience" : f.types.includes("debilitated") ? "is in a sign where it works slowly; results come after effort" : f.types.includes("hidden_house") ? "sits in a hidden part of the chart, so its gifts show late" : "asks a little care") + (part ? ". What it asks of you: " + part + "." : ".");
  }).concat(helper && !pf.some(f => f.planet === helper) ? ["**" + cap1(PNAME(helper)) + "** is your strongest support. It stands for " + PL_KEY[helper] + "; time given to these recharges you when other things feel slow."] : []) }]);

  // 6. months ahead, labelled honestly (shared by everyone with the same Moon sign)
  const gridS = R.sections.find(s => s.blocks.some(b => b.t === "grid")), gridB = gridS && gridS.blocks.find(b => b.t === "grid");
  if (gridB) {
    const cols = [...new Set(keys.map(GRID_COL).filter(c => c && c !== "Health" && c !== "Love"))].slice(0, 2);   // no health or marriage timing in the client copy
    const items = cols.map(cn => { const ci = gridB.cols.indexOf(cn); return ci < 0 ? null : { cn, light: gridB.rows.filter(r => r.cells[ci] === "good").map(r => r.label), slow: gridB.rows.filter(r => r.cells[ci] === "care").map(r => r.label) }; }).filter(Boolean);
    const yr = ((gridS.title + " " + gridS.blocks.filter(b => b.t === "p").map(b => b.x).join(" ")).match(/\b20\d\d\b/) || [R.meta.year])[0];
    const useful = items.filter(i => i.light.length >= 2 && i.light.length <= 8);
    for (const i of items) if (!useful.includes(i)) hidden.push(["months ahead", i.cn + ": " + i.light.length + " lighter months", "left out: too few or too many lighter months to help pacing"]);
    if (useful.length) sec("months", "Months ahead", "आने वाले महीने", [
      { t: "list", items: useful.map(i => "**" + i.cn + ":** " + (i.light.length ? "lighter months in " + yr + ": " + i.light.join(", ") : "no month stands out as lighter") + (i.slow.length ? "; slower months " + i.slow.join(", ") + " (keep plans simple then)" : "") + ".") },
      { t: "note", kind: "info", x: "These months come from the planets' movement over your Moon sign, so everyone with your Moon sign shares them. Use them for pacing only, not for money or health decisions." }]);
  }

  { const bk = R.sections.find(x => x.id === "basics"), kvb = bk && bk.blocks.find(b => b && b.t === "kv"), pls = S.find(x => x.id === "planets");
    if (kvb && pls) pls.blocks.push({ t: "kv", rows: kvb.rows.map(r => { if (!/Colour/.test(r[0]) || !/\b(silver|gold)\b/i.test(r[1])) return r;
      hidden.push(["planets", r[0] + ": " + r[1], "metal names (silver, gold) are kept out of the client's reading; the colour row shows the rest"]);
      return [r[0], r[1].split(/,\s*/).filter(c => !/\b(silver|gold)\b/i.test(c)).join(", ")]; }).filter(r => r[1]) }); }
  // 6b. good days to act: elective timing for the step each worry asks for (Muhurta tradition), never for health, marriage, children or the mind
  const dayStr = d => { const x = new Date(d.date + "T12:00:00Z"); return d.vara.slice(0, 3) + " " + x.getUTCDate() + " " + MONTHS_FULL[x.getUTCMonth()].slice(0, 3) + (d.window ? ", " + d.window.replace(/\s*\(?(Labh|Amrit|Shubh|Char|Mars hour)\)?$/, "").trim() : ""); };
  const tasks = [], seenT = new Set();
  for (const a of Q.areas) { const t = a.task_days; if (t && t.dates.length && !seenT.has(t.task)) { seenT.add(t.task); tasks.push(t); } }
  const taskDates = new Set(tasks.flatMap(t => t.dates.map(d => d.date)));
  const WDAY = { Sun: "Sunday", Moon: "Monday", Mars: "Tuesday", Mercury: "Wednesday", Jupiter: "Thursday", Venus: "Friday", Saturn: "Saturday", Rahu: "Saturday", Ketu: "Tuesday" };
  const remPl = new Set([...week.map(r => r.planet), ...shownPl].filter(Boolean)); for (const cd of cards) for (const r of (cd.rem || [])) { const m = String(r.x || r.text || "").match(/^(?:Support|Calm|Strengthen)(?: the)? (Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b/); if (m) remPl.add(m[1]); }
  const fpR = fp.filter(p => remPl.has(p));
  const noDay = K.remedy_start ? fpR.slice(0, 3).filter(p => K.remedy_start[p] && !K.remedy_start[p].date) : [];
  for (const p of noDay) hidden.push(["good days", p + " remedies", "no " + WDAY[p] + " in the next 60 days passed every check (waxing Moon, good star for the person, no Rikta tithi, bad yoga, Bhadra or eclipse); the client copy says any " + WDAY[p] + " at sunrise"]);
  const startRow = K.remedy_start ? fpR.slice(0, 3).filter(p => K.remedy_start[p] && K.remedy_start[p].date).map(p => p + ": " + dayStr({ date: K.remedy_start[p].date, vara: K.remedy_start[p].vara, window: (K.remedy_start[p].time || "").replace(/\s*\(.*\)$/, "") })) : [];
  if (tasks.length || startRow.length || noDay.length) sec("days", "Good days to begin and to act", "शुभ दिन", [
    { t: "list", items: (startRow.length || noDay.length ? ["**Good days to begin your remedies** (each planet's own day and hour): " + startRow.concat(noDay.map(p => p + ": any " + WDAY[p] + " at sunrise")).join("; ") + "."] : []).concat(tasks.map(t => "**" + t.label + ":** " + t.dates.map(dayStr).join("; ") + ". Why: " + t.rule + "." + (t.avoid ? " " + t.avoid : ""))) },
    { t: "note", kind: "info", x: "Good days help the start; they do not decide the result. Your steady effort does. Never delay a payment that is due to wait for one of these dates." + (Q.live_place ? " Times are for " + Q.live_place + ", where you live." : "") }]);

  // 7. care box (gentle, after the answers)
  if (mindAsked) sec("care", "Looking after yourself", "अपना ध्यान", [{ t: "p", x: "Stress shows up in the body and the mind, and it is common. Talking to someone you trust helps. If it ever feels too heavy, you do not have to carry it alone: Tele-MANAS **14416** is free and open day and night." }]);

  // 8. chart at a glance, 9. birth time (soft), 10. talk to Sakshi
  const idB = R.sections.find(s => s.id === "identity"), kv = idB && idB.blocks.find(b => b.t === "kv"), kd = R.sections.flatMap(s => s.blocks).find(b => b.t === "kundli");
  const rows = kv ? kv.rows.filter(r => /Lagna|Moon sign|Birth star/.test(r[0])) : [];
  if (md) rows.push(["Phase now", md + (anyPh ? ", until " + fmtD(anyPh.now.end) : "")]);
  const timeCheck = (K.birth_time && !K.birth_time.lagna_stable) || rows.some(r => /Lagna/.test(r[0]) && (m => m && (+m[1] < 3 || +m[1] > 27))(String(r[1]).match(/([\d.]+)°/))) ? { t: "p", x: "**One small check:** your rising sign sits close to a boundary, so a few minutes' difference in birth time can change some details. If your hospital record shows a different time, message us and Sakshi will re-check it free." } : null;
  sec("talk", "Talk to Sakshi", "साक्षी से बात करें", [{ t: "p", x: "Message Sakshi if you want to go deeper on timing, if your birth time differs, or if nothing eases by day 30. You can write: \"Hi Sakshi, I am " + (first || "…") + ", I got my report about " + words[0] + ". Can we talk?\"" },
    { t: "note", kind: "info", x: "Feeling very low or unsafe at any time? Tele-MANAS 14416 (free, day and night). Emergency: 112." }]);

  // Why these remedies, and not the usual ones (owner 8 Dec 2026): engine/remedy_why.py + the balance layer + the plan itself
  const WN0 = Q.why_not && !Q.why_not.error ? Q.why_not : null, weekP = new Set(week.map(r => r.planet));
  const OWN_DAY = { Sun: "Sundays", Moon: "Mondays", Mars: "Tuesdays", Mercury: "Wednesdays", Jupiter: "Thursdays", Venus: "Fridays", Saturn: "Saturdays", Rahu: "Saturdays", Ketu: "Tuesdays" };
  // the plan decides: a planet whose prayer is in the remedy week is never told "build it later" or "do not calm it"
  const WN = WN0 ? Object.assign({}, WN0, { planets: WN0.planets.map(x => !weekP.has(x.planet) ? x : Object.assign({}, x, { doing: "its prayer on " + OWN_DAY[x.planet],
    not: x.not.filter(n => !/^prayer to build|^calming rituals/.test(n[0])).map((n, k) => k === 0 ? [n[0], "the prayer in your plan does this gently; a gem cannot be dosed or stopped like a prayer, and could overshoot", "the prayer is gentler"] : n) })) }) : null;
  const LLW = ((Q.guide || {}).personality || {}).lagna_lord, wnTop = WN ? WN.planets.filter(y => y.state === "strong" && !weekP.has(y.planet)).sort((a, b) => (b.S || 0) - (a.S || 0))[0] : null;
  const wnPl = WN ? WN.planets.filter(x => weekP.has(x.planet)).concat(WN.planets.filter(x => !weekP.has(x.planet) && x.planet === LLW), wnTop ? [wnTop] : []).filter((x, i, A) => A.indexOf(x) === i).slice(0, 4) : [];
  const wnName = t => t.replace(/ \([^)]*\)/g, "").replace(/^daan of ([^,]+), ([^,]+),.*$/, "daan of $1 or $2").replace(/^daan of ([^,]+), ([^,]+)$/, "daan of $1 or $2").toLowerCase();
  const wnShort = x => x.not.filter(n => !/^prayer to build|^calming rituals|^Lal Kitab giving/.test(n[0])).map(n => "no " + wnName(n[0]) + " (" + n[2] + ")").join(", ");
  if (WN && wnPl.length) sec("whynot", "Why these remedies, and not the usual ones", "ये उपाय क्यों, और बाक़ी क्यों नहीं", [
    { t: "p", x: "We give each planet only what it needs, so these common remedies are left out:" },
    { t: "list", items: wnPl.map(x => "**" + x.planet + "**, " + x.doing + ": " + wnShort(x) + ".") },
    { t: "p", x: "**For every planet:** no gems, costly pujas, paid jaap, yantras or rudraksha (no added benefit over your steady prayer). Feeding animals, oil to Shani or offerings in flowing water count as daan." }]);
  // the strongest helper is already explained here, so its line in "Your planets" is not repeated
  if (wnTop && wnPl.includes(wnTop)) { const ps = S.find(x => x.id === "planets"), lst = ps && ps.blocks.find(b => b.t === "list"); if (lst) lst.items = lst.items.filter(it => !it.startsWith("**" + cap1(PNAME(wnTop.planet)) + "** is your strongest support")); }
  const FB = (Q.start_with && Q.start_with.fallback) || {};
  const datesC = (FB.dated || []).filter(e => e.plain).map(e => "**" + fmtDay(e.date) + ":** " + e.plain).filter((x, i, A) => A.indexOf(x) === i).slice(0, 5);
  sec("rules", "Rules and your 43-day check", "नियम और 43 दिन", [
    { t: "list", items: ["Never borrow for a remedy."].concat((Q.must || []).filter((x, i, A) => A.indexOf(x) === i).filter(x => !/Tele-MANAS|112|borrow|rituals/i.test(x))) },
    { t: "p", x: "**Day 43 check:** score each worry from 0 to 10 again after 43 days, and message Sakshi with both numbers." },
    // Batch C: the money measure and the dates when the plan is re-checked (a swap, never an addition); not a forecast
    (FB.measure && FB.measure.main !== "a 0-10 rating for each worry" && !(MC && /income|saved|salary/i.test(FB.measure.main))) ? { t: "p", x: "**What to measure:** " + FB.measure.main + "; it is working when " + FB.measure.working + "." } : null,
    MC ? { t: "p", x: "**If you feel unsafe or controlled about money:** free, confidential help: 181 (women's helpline), 112 in an emergency. Sakshi can talk this through privately." } : null,
    (FB.triggers || []).length ? { t: "p", x: "**Stop and get free help first** if any of these happens: " + FB.triggers.map(t => MC ? t.replace(/, a credit-card balance carried over/, "") : t).map(t => t.replace(/^Worse: /, "").replace(/\. Then stop new steps and get free financial counselling first \(.*\)\.$/, " (then see free financial counselling at your bank).").replace(/\. Then stop new steps and get free help first: .*$/, ". Then stop new steps; your district's Financial Literacy Centre (run by the lead bank) counsels on debt free.").replace(/^Too much (\w+) again: if /, "if your ").replace(/drop anything \w+-flavoured from the plan and tighten the limit you set\./, "drop anything that feeds it and tighten your limit.")).join(" Also: ") } : null,
    datesC.length ? { t: "p", x: "**Dates to re-check your plan** (a change of phase, not a prediction):" } : null,
    datesC.length ? { t: "list", items: datesC } : null,
    // Batch D: the plan code (only with consent) for the day-30 check-in, and the report version
    { t: "p", x: (Q.plan_code ? "**Your plan code:** " + Q.plan_code + " (use it on the day-30 check-in form). " : "") + "Report version " + (Q.version || BUILD_INFO).engine + " (" + (Q.version || BUILD_INFO).git + ")." }]);
  S.filter(x => ["days", "whynot", "rules"].includes(x.id)).forEach(x => x.eyebrow = REM);
  { const ORD = ["letter", "answers", "plan", "daily", "vastu", "home", "days", "whynot", "rules", "planets", "months", "care", "talk"];
    S.sort((a, b) => (ORD.indexOf(a.id) + 1 || 99) - (ORD.indexOf(b.id) + 1 || 99)); }
  { let n = 0; for (const x of S) if (x.eyebrow === REM) x.title = (++n) + ". " + x.title; }
  for (const x of S) x.eyebrow = x.eyebrow || "Part 1 · Your reading";
  // PART 2: the full reading (owner 8 Dec 2026: one long report, like AstroSage). Engine chapters, in reading order.
  // PART 2: the full reading (owner 8 Dec 2026: one long report, like AstroSage): src/fullread.js; behind KR_FULL until judged
  if (input.full !== false && !(typeof process !== "undefined" && process.env && process.env.KR_FULL === "0"))
    S.push(...fullReading({ R, Q, K, prof, cards, groups, week, BAL, hidden, IN: input.intake || null, helper, planPl: new Set([...week.map(r => r.planet), ...shownPl].filter(Boolean)), secular, numbersIn: input.numbers || null, planDates: (typeof tasks !== "undefined" ? tasks : []).flatMap(t => (t.dates || []).map(d => d.date)) }));
  // PART 3: the chart and its calculations, data only (AstroSage-style calculation block).
  S.push(...chartPart(R, rows, timeCheck, K));
  for (let i = 0; i < S.length; i++) if (/Daridra/.test(JSON.stringify(S[i]))) S[i] = JSON.parse(JSON.stringify(S[i]).replace(/Daridra tendency/g, "Money-planning pattern"));   // judges: the name frightens; same meaning
  R.warnings = R.warnings.filter(w => !/lagna|boundary|birth time/i.test(w));   // the soft check above replaces the page-1 warning
  const client = { version: R.version, meta: Object.assign({}, R.meta, { scopeLabel: "Your personal reading", copy: "client" }), warnings: R.warnings, sections: S, chapters: {} };

  // Sakshi's consultation guide (owner 6 Dec; design reviewed): the live call first, then the reference
  const GD = Q.guide || {}, GP = GD.personality || {}, HW = HOUSE_PART;
  const say = (x) => "**Say:** " + x, ask = (x) => "**Ask:** " + x, basis = (x) => "**Chart basis:** " + x, avoid = (x) => "**Avoid:** " + x;
  const persona = typeof PERSONA !== "undefined" ? PERSONA : null;
  const giftOf = p => ({ Sun: "clarity, dignity, integrity", Moon: "empathy, memory, nurture", Mars: "courage, energy, skill with hands", Mercury: "wit, speech, numbers, adaptability",
    Jupiter: "wisdom, faith, generosity", Venus: "charm, taste, love, diplomacy", Saturn: "patience, discipline, justice", Rahu: "ambition, innovation, foreign links", Ketu: "intuition, focus, freedom from greed" })[p];
  // v2 (owner 8 Dec 2026): questions, not scripts. Design: reviews/2026-12-consult-guide/DESIGN_v2_questions.md
  const CX = guideContext(input, keys), GW = guideWords(CX), IN = input.intake;
  const QA = [["When will it get better?", "no date; the plan, the 0-10 score and the check-in date are what you track together"],
    ["(again) You must know something.", "our own tests found period dates do not beat chance; a period change is a change of phase, not a promise"],
    ["Will it happen at all?", "nothing in the chart closes the door; show what supports it and what to work on"],
    ["Is this my fault, or karma?", "no; the chart shows pressures, not blame"], ["Will the remedy surely work?", "it supports their own effort, no guarantee; you check and change course"],
    ["That's generic. Prove it.", "test it on the past (section 2), not the future; say so plainly if it misses"],
    ["Should I take a loan, close the business or quit the job?", "their decision, with free help first (district Financial Literacy Centre) or their accountant; never borrow for a remedy"],
    ["Should I split from my partner or my family business?", "their decision, with written numbers and free help first; the chart shows the area, not a verdict or a date"],
    ["Is something wrong with my health? Is my spouse the problem?", "no health or person verdicts; a doctor for health; the chart shows an area, not a guilty person"]];
  const GG = []; const gsec = (id, title, blocks) => GG.push({ id: "g_" + id, ch: "guide", title, hi: "", blocks: blocks.filter(Boolean) });
  gsec("rules", "Read first: safety and how to use this guide", [
    (Q.start_with && Q.start_with.money_control_note) ? { t: "note", kind: "warn", x: "They said someone else decides their money. Ask privately whether they are safe at home before any money step; the plan holds back steps that move money. " + (String(Q.gender || "").toLowerCase().startsWith("m") ? "Share 112 if they are in danger." : "Share 181 (Women Helpline, free, 24x7) and 112 privately, never in a printed report.") } : null,
    { t: "p", x: "Report version " + (Q.version || BUILD_INFO).engine + " (" + (Q.version || BUILD_INFO).git + ")" + (Q.plan_code ? ", plan code " + Q.plan_code : "") + "." },
    { t: "note", kind: "warn", x: "If the client mentions self-harm, abuse or danger at any point: stop the reading. Say: \u201cThank you for telling me. I'm glad you did. Are you safe right now? Are you having thoughts of hurting yourself?\u201d If yes or unsure: give Tele-MANAS 14416 (free, 24x7) or 112, ask who can be with them now, and stay on the line until they have someone. If they say \u201cI didn't mean it\u201d: still share 14416 and 112 gently, and ask: \u201cWho is with you right now? Who can be with you tonight?\u201d Agree one named person they will call or sit with, and check in again the same day (a message within a few hours), not tomorrow. If they are alone and very low, or sleeping only a few hours, stay on the call until that person is reached or call 112 with them. Then offer to finish the reading another day at no cost. After a crisis: no not-asked areas, no fees, no offers. Never answer 'is it my fault?' with karma." },
    { t: "list", items: ["**Abuse at home:** if they describe being hit, threatened, locked in, their money or phone taken, or daily humiliation they cannot escape, ask privately: \u201cAre you safe at home?\u201d Share 181 (women's helpline) and 112, and offer to send the numbers in a private message. **If their phone may be checked** (someone else controls money, or they say so): send nothing; say the numbers aloud once (181, 112, 14416) and agree a neutral check-in word instead of a written message.",
      "**If they want to carry on after a disclosure:** continue gently, but skip not-asked areas and any fees; end with the helpline again.",
      "**They rate how they feel (not a worry score) 8 or more out of 10 for distress, or low mood:** name it kindly, share Tele-MANAS 14416, and agree a check-in message the same day. No \u20b999 offer in this call.",
      "**\u201cI'm not mental\u201d:** \u201cOf course not. Strong people use these lines too; it is like a doctor for the mind.\u201d",
      "**Privacy:** keep what they share private. If there is a risk to life, gently encourage them to tell one person close to them."] },
    { t: "p", x: "**If they sound low but not in danger:** slow down. Ask how they are sleeping and eating, and who they talk to. Mention Tele-MANAS 14416 as a free option, without pressure. Keep remedies light." },
    { t: "p", x: "No lines are written for you to say, except in the safety box above. Every chart point is a question: **Ask** first and listen. **If yes:** do what the point says. **If partly:** follow their version and use the nearest step in their report. **If no or unsure:** drop it, write it in the notes box, never defend the chart; two misses in one worry = check the birth time (section 2). A yes is never proof the chart was right. After a yes, one follow-up makes it concrete: which one, how much, which day. **Chart basis** is for you, never read aloud." },
    { t: "kv", rows: [["Notes: rejected or corrected points", "................................................................"], ["Notes: their own words that matter", "................................................................"]] },
    { t: "kv", rows: [["30-minute plan", "Opener 2 · Look back 3 · Who they are 5 · Now 2 · Their worries 12 · Not asked 2 · Remedies 3 · Close 1"]] }]);
  const FT = { debilitated: "in its weakest sign", combust: "too close to the Sun", afflicted: "pressed by a harsh planet", hidden_house: "in a hidden house (6, 8 or 12)", hard_lord: "rules a hard house", retrograde: "retrograde", weak: "low strength", overbright: "very strong, can overdo" };
  const LENSW = { LEAK: "leaking", BURN: "burning", OBSTRUCT: "blocked", "NOT BUILDING": "not building" };
  GG[0].blocks.splice(1, 0, { t: "p", x: "**" + guideFactsLine(CX) + "** Questions never assume a fact marked unknown." });
  { const af = IN ? (IN.ask_first || []).filter(x => !(Q.start_with && Q.start_with.money_control_note && /someone else decides/.test(x))) : [];
    if (af.length) GG[0].blocks.unshift({ t: "note", kind: "warn", x: "Ask first: " + af.join(" ") }); }
  if (IN && IN.crisis_now) GG[0].blocks.unshift({ t: "note", kind: "warn", x: "On the form, the client ticked that they are going through something very hard right now. Start with how they are, before any reading." });
  // steps the "If yes" may point to: the plan's own steps, never one that clashes with the life or moves money when someone else decides it
  const stepPool = planSteps.slice(0, 2).concat(cards.flatMap(c => c.steps || [])).map(noParen).filter((x, i, A) => x && A.indexOf(x) === i)
    .filter(x => !(CX.work !== "job" && /salary|boss|office|colleague/i.test(x)) && !(CX.work !== "business" && /customer|stock|business/i.test(x)) && !(CX.loans !== "yes" && /\bloan|EMI|lender|debt/i.test(x)) && !(CX.partners !== "yes" && /partner/i.test(x))
      && !(CX.moneyControl === "no" && /transfer|salary day|put .* aside|save \d|savings account/i.test(x)) && keep(x, "guide"));
  const ifYes = (p, key, fb) => { const r = week.find(w => w.planet === p), parts = [];
    if (r) parts.push("their " + (r.day ? r.day.replace(/s\b/g, "") + " " : "") + "remedy is for " + p + "; check it fits (section 7)");
    else if (BAL[p] && (BAL[p].excess || []).length) parts.push("their own words already show too much " + p + ", so the report gives restraint, not a prayer");
    const st = (key && stepPool.find(x => key.test(x))) || (fb && stepPool.includes(fb) ? fb : null); if (st) parts.push("point to the step in their report: " + st.replace(/\.$/, ""));
    parts.push("what they can work on: " + G_PART[p]);
    return cap1(parts.join("; ")) + "."; };
  const CONF = { leaking: "money or effort slipping away here", blocked: "things stuck or delayed here", burning: "friction or pressure here", "not building": "slow results after real effort", strength: "a real example from their life" };
  const chartPoint = (p, label, q, yes, basisTxt) => "**Chart point (" + p + ", " + label + "):** " + ask(q) + " **If yes** (their answer shows " + (CONF[label] || "strain here") + "): " + yes + " " + basis(basisTxt);
  // 1. Opener
  const outcomeOf = G => IN && (IN.worries || []).find(w => w.good_outcome && G.areas.some(a => a.title.toLowerCase().split(/[ ,]+/).some(t => t.length > 3 && String(w.text).toLowerCase().includes(t))));
  const formFacts = IN ? [["Lives in", IN.lives_in], ["Relationship", IN.relationship + (IN.married_since ? " (since " + IN.married_since + ")" : "")], ["Lives with", (IN.lives_with || []).join(", ")],
    ["Children", IN.children + (IN.children_ages ? " (" + IN.children_ages + ")" : "")], ["Parents", "mother " + (IN.mother || "?").toLowerCase() + ", father " + (IN.father || "?").toLowerCase()],
    ["Siblings", (IN.siblings || []).join(", ")], ["Work", IN.work + (IN.business && IN.business.kind ? ": " + IN.business.kind + (IN.business.since ? " since " + IN.business.since : "") + (IN.business.partners ? ", " + IN.business.partners.toLowerCase() : "") + (IN.business.closed ? ", closed " + IN.business.closed : "") : IN.job && IN.job.field ? ": " + IN.job.field : "")],
    ["Money", "income from " + (IN.income_from || []).join(", ").toLowerCase() + "; loans: " + (IN.loans || []).join(", ").toLowerCase() + "; main worry: " + (IN.money_worry || "").toLowerCase()],
    ["Home", IN.home + ((IN.home_plans || []).length && IN.home_plans[0] !== "None" ? "; plans: " + IN.home_plans.join(", ").toLowerCase() : "")],
    ["Open matters", (IN.open_matters || []).join(", ")], ["Health", (IN.health || []).join(", ")], ["Birth time from", IN.birth_time_source],
    ["Life events", (IN.life_events || []).join("; ")], ["Good outcome they want", (IN.worries || []).map(w => w.good_outcome).filter(Boolean).join(" | ")],
    ["Remedy fit", [IN.remedy_style, IN.faith, IN.minutes ? IN.minutes + " min a day" : "", IN.budget].filter(Boolean).join(", ")], ["Anything else", IN.anything_else]].filter(r => r[1] && !/^(None|none)?$/.test(String(r[1]).trim())) : null;
  gsec("opener", "1. Opener (2 min)", [
    formFacts ? { t: "kv", rows: formFacts } : null,
    CX.privacy ? { t: "note", kind: "warn", x: "Before anything personal, ask whether they can talk freely where they are now. If not, keep to the remedies and offer another time." } : null,
    { t: "list", items: [ask("What brought you to me today, in your own words?") + " **Their words when they booked:** " + andList(words, ", ") + ".",
      !IN ? ask("Tell me a little about your life now: your work, who you live with.") + " **Then:** the questions below are worded for " + (CX.work === "unknown" ? "an unknown work life" : CX.work) + "; if they say otherwise, swap the words (boss for a job, customers for a business, elders at home for a homemaker) and never assume parents, children, loans or a spouse they did not mention." : null,
      ask("Where does your birth time come from: a hospital record or family memory?") + (IN && IN.birth_time_source ? " (Form: " + IN.birth_time_source + "; only confirm.)" : ""),
      "**Cover once:** this is traditional guidance, not a fixed fate; they stay in charge of their choices."].filter(Boolean) }]);
  // 2. Look back: open questions about past periods (never "did it feel heavy"), plus their own events from the form
  const SENS_EV = ["separated", "widowed"].includes(CX.relation) ? /separat|divorce|died|death|passed|miscarr|accident|loss|abuse|hospital|court|case|jail|fired|marri|wedding/i : /separat|divorce|died|death|passed|miscarr|accident|loss|abuse|hospital|court|case|jail|fired/i, sensYears = IN ? (IN.life_events || []).filter(e => SENS_EV.test(e)).map(e => +((String(e).match(/\b(19|20)\d\d\b/) || [])[0])).filter(Boolean) : [];
  const pastQ = (GD.past || []).filter(x => !sensYears.some(y => y >= +x.from.slice(0, 4) && y <= +x.to.slice(0, 4))).map(x => { const th = guideHouse(x.houses[0], CX);
    return ask("What was happening in your life between " + x.from.slice(0, 4) + " and " + x.to.slice(0, 4) + "?") + " **Count a hit only if they name it unprompted:** " + (x.kind === "hard" ? "strain" : "a good run") + (th ? " around " + th : "") + ". " + basis(x.md + " major, " + x.ad + " sub-period; " + x.kind + " by the sub-lord's role (house " + x.houses.join(", ") + ")."); });
  gsec("back", "2. A look back: check the birth time (3 min)", [
    pastQ.length ? { t: "list", items: pastQ } : { t: "p", x: "No past periods to check yet." },
    IN && (IN.life_events || []).length ? { t: "p", x: "**Also:** check the life events on their form against the period table in the reference, silently." + ((IN.life_events || []).some(e => SENS_EV.test(e)) ? " **Never ask about:** " + IN.life_events.filter(e => SENS_EV.test(e)).join("; ") + " (a never-raise topic); if a look-back year falls on it, skip that question." : "") } : null,
    { t: "note", kind: "info", x: "These test the birth time; they are not proof that astrology predicts. A miss is only a clear opposite (a good run where the chart reads strain, or the reverse); “nothing special” is neutral, not a miss. If two miss: tell them the birth time may be a little off, which changes the houses, and offer a free re-check (3 life events with dates, rectification within 2 days, corrected report on WhatsApp or, if their phone may be checked, the private way you agreed; a second short call). Until then keep every question below (they ask about life, not houses) but do not explain any house in Chart basis, and keep the remedy week and daily habits. A question that does not fit their life (they have no partner, no boss) is not a miss for the birth time. No ₹99 offer in that call." }]);
  { const bt = Object.entries(BAL).filter(([p, d]) => (d.flags || []).includes("birth_time_check")).map(([p, d]) => p + " (strength " + d.S + ")");
    if (bt.length) GG[GG.length - 1].blocks.push({ t: "note", kind: "warn", x: "Birth-time check for the remedies: " + bt.join(", ") + " sits right at the enough line, so the plan gives it conduct only, no prayer to build it. Confirm the birth time; a few minutes could flip it." }); }
  // 3. Who they are: questions only; persona effects worded for this life, dropped if they need a fact we do not have
  const who = [];
  if (GP.lagna) { who.push(ask("How would the people closest to you describe you, in a few words?") + " **If it matches** " + giftOf(GP.lagna_lord) + ": use it as their strength in the close. " + basis("rising " + GP.lagna + ", ruled by " + GP.lagna_lord + " in the " + ord(GP.lagna_lord_house) + " house (" + HW[GP.lagna_lord_house] + ")" + (GP.lagna_lord_faults.length ? "; " + GP.lagna_lord_faults.map(f => FT[f] || f).join(", ") : "") + "."));
    who.push(ask("When you worry, what is it usually about?") + ([5, 7, 8, 6].includes(GP.moon_house) ? "" : " **If it is " + HW[GP.moon_house] + ":** link it to the worry it touches; the Moon remedy or routine in their report is for this.") + " " + basis("Moon in " + GP.moon_sign + ", house " + GP.moon_house + (GP.moon_faults.length ? "; " + GP.moon_faults.map(f => FT[f] || f).join(", ") : "") + ".")); }
  for (const x of GP.strengths || []) who.push(chartPoint(x.planet, "strength", "Where has your " + x.gift.split(",")[0].trim() + " carried you through" + (CX.work === "homemaker" || CX.work === "unknown" ? "" : ", " + GW.atwork + " or at home") + "?", "use their own example in the close; the plan leans on it.", x.planet + " in the " + ord(x.house) + " house, " + x.sign + ", no fault; looks after " + andList(x.in_charge_of.filter(t => guideFit(t, CX) === t && !(/father/i.test(t) && CX.father !== "living") && !(/mother/i.test(t) && CX.mother !== "living") && !(/marriage|spouse/i.test(t) && CX.relation !== "married")), ", ") + "."));
  const watchL = (GP.watch || []).map(x => [x, (x.effects || []).map(e => guideFit(e, CX)).filter(Boolean)[0]]).filter(x => x[1]);
  if (watchL.length) { who.push(ask("When life gets hard, what do you notice in yourself: how you think, feel or act?") + " Listen, then check their answer against the points below; never read the list out.");
    for (const [x, eff] of watchL) who.push("**Chart point (" + x.planet + ", habit to watch):** **Listen for:** " + eff + ". **If yes** (they name it themselves): " + ifYes(x.planet) + " " + basis(x.fact + " (" + x.means + "); a pattern, not a fault.")); }
  if (who.length) gsec("who", "3. Who they are (5 min)", [{ t: "list", items: who }]);
  // 4. Now
  const sadeNow = (R.calcData && R.calcData.sade || []).find(x => x[2] === "now"), mdLord = (md.match(/^(\w+)/) || [])[1];
  gsec("now", "4. Where they are now (2 min)", [
    { t: "list", items: [ask("How has this past year felt for you, honestly?") + " **If hard:** link it to the worry where " + (mdLord || "the period lord") + " presses; still no date. " + basis(md + (anyPh ? ", until " + fmtD(anyPh.now.end) : "") + "; our own tests found timing does not beat chance."),
      sadeNow ? ask("Where has life asked more patience and duty from you lately?") + " **If yes:** the Saturn conduct in their plan (steady routine, duty without bitterness) is the answer, not fear. " + basis("Sade Sati running (" + sadeNow[0] + ").") : null].filter(Boolean) }]);
  // 5. Worries: an open question, then up to 2 chart points worded for the life, then support, then what they may ask
  const wor = [{ t: "p", x: "**What clients often ask (points to cover in your own words):**" }, { t: "list", items: QA.map(([q, a]) => "**" + q + "** " + cap1(a) + ".") }];
  groups.forEach((G, i) => { const c = cards[i], title = "**" + c.h + "** (their tone: " + (CTONE[c.tone] || "care only") + ")", items = [], oc = outcomeOf(G);
    items.push(ask("When you think about " + c.h.toLowerCase().replace(/ · /g, " and ") + ", what is hardest for you right now?") + (oc ? " **Their good outcome (form):** " + oc.good_outcome + "; aim every step at it." : ""));
    if (G.j) { const bank = guideBank(G.areas, G.j.group, CX), seenP = new Set();
      for (const l of G.j.lines) { if (seenP.has(l.planet) || seenP.size >= 2) continue; const gq = guideQuestion(bank, l.planet, CX); if (!gq) continue; seenP.add(l.planet);
        const fb = ["family", "in_laws", "marriage"].includes(G.j.group) ? G.areas.map(a => noParen((a.do_first || [])[0] || "")).find(x => stepPool.includes(x)) : null;
        items.push(chartPoint(l.planet, LENSW[l.lens] || "pressure", gq.q, ifYes(l.planet, gq.key, fb), (l.label || LENS[l.lens]) + ": " + (l.short || l.fact) + ".")); }
      if (c.side) items.push(ask("What has been working for you here, even a little?") + " **If it matches the chart's support** (" + c.side.replace(/\s*\((?=[^)]*(lord|house|BPHS))[^)]*\)/g, "") + "): build the plan on it and say so in the close.");
    } else { if (c.care) items.push("**Care line (cover it):** " + c.care); items.push(ask("How are you managing day to day? Who is helping you?") + " **No verdict here:** care steps and the doctor or counsellor line only."); }
    items.push("**Avoid:** dates as promises, fear, karma, blaming a person" + (G.j && GK(G.j.group) === "money" ? "; loan, investment or tax advice" : "") + (G.j && G.j.group === "business" ? "; closing or investing advice" : "") + (!G.j ? "; any diagnosis" : "") + ".");
    wor.push({ t: "p", x: title }, { t: "list", items }); });
  GG.push({ id: "g_worries", ch: "guide", title: "5. Their worries, one by one (12 min)", hi: "", blocks: wor });
  // 6. Not asked: only areas whose facts fit this life, max 2
  const na = (GD.not_asked || []).filter(x => !G_NA_NEEDS[x.domain] || G_NA_NEEDS[x.domain](CX)).slice(0, 2).map(x => "**" + x.title + "**" + (x.gentle ? " (gentle check-in only)" : "") + ": " + ask(x.gentle ? "How have your sleep and energy been lately?" : "How are things with " + x.title.toLowerCase() + " at the moment?") + " **If they raise a problem:** note it, offer to look at it next time; no new remedy now (2 at a time). " + basis("life-area model score " + x.score + " (" + x.confidence + " confidence); " + (x.why[0] || "") + "."));
  gsec("notasked", "6. What the chart shows that they did not ask (2 min)", [
    na.length ? { t: "list", items: na } : { t: "p", x: "Nothing unasked passes the bar for raising (score -0.2 or lower with medium or high confidence, and fitting their life). Do not go looking." },
    { t: "note", kind: "info", x: "Never raise these yourself (answer only if they bring them up; the private safety question in Read first is the one exception): separation or divorce, accidents, death, safety at home, addiction, grief, children and fertility, intimacy, legal cases, inheritance, family members' health, mental health." }]);
  // 7. Remedies: what to cover, then fit questions (the form's answers are only confirmed, not asked again)
  const secularC = prof.preference === "secular", fitForm = IN ? [IN.minutes ? IN.minutes + " min a day" : "", IN.remedy_style, IN.faith, IN.budget].filter(Boolean).join(", ") : "";
  gsec("remedies", "7. Remedies walk-through (3 min)", [
    { t: "list", items: ["**Cover:** " + (week.length ? "the " + (week.length === 1 ? "one remedy" : week.length + " remedies") + " to start this week (" + week.map(r => r.text.replace(/\.$/, "")).join("; ") + "), " : "no prayer this week (the plan gives conduct only), ") + "the practical step that comes first, and the 0-10 score now and at day 43. Never borrow or spend big for a remedy.",
      (week.length ? ask("Which day and time can you really keep for " + (week.length > 1 ? "each one" : "it") + "?") : ask("Which day can you keep for the first step?")) + " **If it does not fit:** keep the weekday, any time that day, five minutes is enough; if a whole remedy does not fit, keep the practical step and one remedy only.",
      secularC || !week.length ? null : ask("How would you like to say the prayer: the full text, the deity's name, or silently?") + " **If not the full text:** the name with folded hands, or said silently, counts the same.",
      fitForm ? "**Confirm from the form, do not ask again:** " + fitForm + "." : ask("How many minutes a day can you give, and is a small weekly giving within your means?") + " **If money is tight:** service instead of giving; never borrow."].filter(Boolean) },
    (Q.tried || []).length ? { t: "p", x: "**Remedies they already tried** (weighed for this chart and their first question):" } : null,
    (Q.tried || []).length ? { t: "list", items: Q.tried.map(t => "**" + t.text + "**" + (t.result ? " (they said: " + t.result + ")" : "") + ": " + t.verdict + ".") } : null]);
  // Batch F: other traditions' pointers (Jaimini, KP, eclipses, extra free practices), for Sakshi only, all already balance-checked
  { const TR = Q.traditions || {}, J = TR.jaimini || {}, it = [];
    if (J.ishta_planet) it.push("**Jaimini:** soul planet (Atmakaraka) " + J.atmakaraka + " (" + J.ak_deity + "); chosen deity (ishta) " + J.ishta_deity + " via " + J.ishta_planet + " (" + J.how + ")" + (BAL[J.ishta_planet] && !BAL[J.ishta_planet].prayer_ok ? "; balance: no prayer for " + J.ishta_planet + " now, so mention only" : "") + ".");
    for (const k of TR.kp || []) it.push("**KP (" + k.event.replace(/_/g, " ") + "):** deciding planet " + k.planet + ", deity " + k.deity + (k.prayer_ok ? "" : " (balance: no prayer for this planet now, so mention only)") + "; " + (k.label || "a KP reader's custom") + ".");
    for (const e of TR.eclipses || []) it.push("**" + e.kind[0].toUpperCase() + e.kind.slice(1) + " eclipse " + e.date + ":** " + e.practice.join("; ") + ".");
    if ((TR.extra_practice || []).length && !secularC) it.push("**Extra free practices that fit this chart:** " + TR.extra_practice.join("; ") + ".");
    if (it.length) gsec("traditions", "7b. Other traditions, if they ask (reference)", [{ t: "list", items: it }]); }
  const top = (GP.strengths || [])[0], outs = IN ? (IN.worries || []).map(w => w.good_outcome).filter(Boolean) : [];
  gsec("close", "8. Closing (1 min)", [
    { t: "list", items: ["**Cover:** " + (top ? "their strongest support (" + top.planet + ": " + top.gift + "), in their own words from section 3; " : "") + (outs.length ? "the good outcome they want (" + outs.join(" | ") + ") and the one step aimed at it; " : "") + (CX.moneyControl === "no" ? "the check-in at day 43 by the private way you agreed (WhatsApp 70429 07118 only if they say it is safe)." : "the check-in: their two scores on WhatsApp 70429 07118 at day 43."),
      "**Only if there was no low mood, crisis or score of 8+ in this call:** mention that guidance for questions in between starts at ₹99.",
      "**Avoid:** pressure to buy anything, or fear to make them come back."] }]);
  GG.forEach(x => x.eyebrow = "Consultation guide");

  // Reference: everything Sakshi had before (what the client was told, logs, forecast, the interpretive chapters)
  const sk = Object.assign({}, R, { meta: Object.assign({}, R.meta, { scopeLabel: "Sakshi's consultation guide (private; the client has the report)", copy: "sakshi" }) });
  const tl = Object.entries(phases).map(([k, p]) => [p.name, p.now.md + "-" + p.now.ad + " till " + p.now.end + " (" + p.now.reading + ", " + p.now.direction + ")" + (p.next ? "; next " + p.next.ad + " " + p.next.start + " (" + p.next.reading + ")" : "") + (p.next_good ? "; next strong good " + p.next_good.md + "-" + p.next_good.ad + " " + p.next_good.start : "")]);
  sk.sections = GG.concat([{ id: "for_sakshi", ch: "s0", title: "Reference: what the report told the client", hi: "क्लाइंट को क्या बताया", blocks: [
    { t: "list", items: groups.map((G, i) => letterLine(G, cards[i]) + " [" + CTONE[cards[i].tone] + "]") },
    { t: "p", x: "**Left out of the client copy (relevance filter):**" },
    hidden.length ? { t: "table", head: ["Where", "Item", "Why hidden"], rows: hidden } : { t: "p", x: "Nothing was hidden." },
    Q.areas.some(a => a.task_days_error) ? { t: "p", x: "**Good days to act could not be worked out for:** " + Q.areas.filter(a => a.task_days_error).map(a => a.title + " (" + a.task_days_error + ")").join("; ") } : null,
    tasks.length ? { t: "p", x: "**Good days to act (in the client copy, next 90 days" + (tasks[0].place ? ", times for " + tasks[0].place : "") + "):** " + tasks.map(t => t.label + ": " + t.dates.map(d => d.date + " " + (d.window || "") + " [" + d.why + "]").join("; ")).join(" | ") } : null,
    WN ? { t: "p", x: "**Why not the usual remedies (full reasons, for when the client quotes another astrologer):**" } : null,
    WN ? { t: "table", head: ["Planet", "Strength", "Left out", "Why, for this chart"], rows: WN.planets.filter(x => weekP.has(x.planet) || x.planet === LLW || groups.some(G => G.j && G.j.lines.some(l => l.planet === x.planet))).flatMap(x => x.not.map(n => [x.planet + " — " + x.doing, String(x.S), n[0], n[1]])) } : null,
    WN ? { t: "p", x: "**Other planets:** " + WN.planets.filter(x => !(weekP.has(x.planet) || x.planet === LLW || groups.some(G => G.j && G.j.lines.some(l => l.planet === x.planet)))).map(x => x.planet + " — " + x.doing + "; gem: " + x.not[0][2]).join("; ") + "." } : null,
    WN ? { t: "p", x: "**For every planet:** " + WN.general.map(g => g[0] + ": " + g[1]).join(". ") + "." } : null,
    { t: "p", x: "**Timeline model by area (not shown to the client; timing is a traditional reading only):**" },
    { t: "kv", rows: tl },
    { t: "p", x: "**Likely WhatsApp questions:** when will it ease (see the timeline rows); is my birth time right (see Birth details in the report, Part 3); which 3 things daily (see Your plan); what about " + words.join(", ") + " specifically." },
    { t: "p", x: "**Below:** the readings behind the report, for the consultation. The client's report has the full reading (Part 2) and the chart and calculations (Part 3)." }].filter(Boolean) }].concat(R.sections.map(x => !CALC_ONLY.has(x.id) ? x : Object.assign({}, x, { blocks: x.blocks.filter(b => b && !["kv", "table", "kundli", "bars", "dasha"].includes(b.t))
    .concat(x.id === "astro" ? x.blocks.filter(b => b && b.t === "kv").map(b => ({ t: "kv", rows: b.rows.filter(r => r && OPINION_ROWS.test(r[0])) })).filter(b => b.rows.length) : []) })).filter(x => x.blocks.length)));
  sk.chapters = Object.assign({ guide: ["Consultation guide: the live call", "परामर्श गाइड"], s0: ["Reference (behind the live guide)", "संदर्भ"] }, R.chapters);
  return { client, sakshi: sk, hidden, phal: R._phal || null };
}

return {VERSION,RULEBOOK_HASH:RULEBOOK._meta.source_hash,SCOPES,DEPTH_INFO,depthOf,computeChart,buildReport:typeof buildReport==='function'?buildReport:null,buildClientReport:typeof buildClientReport==='function'?buildClientReport:null,renderHTML:typeof renderHTML==='function'?renderHTML:null,renderText:typeof renderText==='function'?renderText:null,REPORT_CSS,renderDocument,FONT_LINK,findCity:typeof findCity==='function'?findCity:null,
 _t:{sidLon,ascendant,vimshottari,subPeriods,localToUTC,tzOffsetMin,nakOf,saturnWindows,skyEvents,moonPhases,eclipses,nameNumber,reduce9,fmtDate,loShu,personalYear,personalMonth,cleanPhone,cleanPlate,chaldean,numRel,spellings,red9,NUM_REL,numbersChapter}};
});
