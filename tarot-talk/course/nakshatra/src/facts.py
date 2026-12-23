"""Fixed facts of the 27 nakshatras, in English and in Hinglish. gen.py and facts.js (through stars.json) use them, so two pages can never disagree."""
NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",")
SIGN="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
LORD="Ketu Venus Sun Moon Mars Rahu Jupiter Saturn Mercury".split()
RULER="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
HI={"Sun":"Surya","Moon":"Chandra","Mars":"Mangal","Mercury":"Budh","Jupiter":"Guru","Venus":"Shukra","Saturn":"Shani","Rahu":"Rahu","Ketu":"Ketu"}
PL=list(HI);AB=dict(zip("Su Mo Ma Me Ju Ve Sa Ra Ke".split(),"Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split()))
# number of stars: Brihat Samhita 98.1-2
COUNT=[3,3,6,5,3,1,5,3,6,5,8,2,5,1,1,5,4,3,11,2,8,3,5,100,2,8,32]
# nature: Brihat Samhita 98.6-11 and Muhurta Chintamani 2.2-8
KIND=dict(Fixed=[4,12,21,26],Movable=[7,15,22,23,24],Fierce=[2,10,11,20,25],Mixed=[3,16],Light=[1,8,13],Gentle=[5,14,17,27],Sharp=[6,9,18,19])
kind=lambda i:next(k for k,v in KIND.items() if i+1 in v)
GANA="Deva Manushya Rakshasa Manushya Deva Manushya Deva Deva Rakshasa Rakshasa Manushya Manushya Deva Rakshasa Deva Rakshasa Deva Rakshasa Rakshasa Manushya Manushya Deva Rakshasa Rakshasa Manushya Manushya Deva".split()
YONI="Horse Elephant Sheep Serpent Serpent Dog Cat Sheep Cat Rat Rat Cow Buffalo Tiger Buffalo Tiger Deer Deer Dog Monkey Mongoose Monkey Lion Horse Lion Cow Elephant".split()
NADI=["Adi","Madhya","Antya","Antya","Madhya","Adi"]
UP=[4,6,8,12,21,22,23,24,26];DOWN=[2,3,9,10,11,16,19,20,25]
face=lambda i:"Upward" if i+1 in UP else "Downward" if i+1 in DOWN else "Level"
LETTER=["Chu Che Cho La","Li Lu Le Lo","A I U E","O Va Vi Vu","Ve Vo Ka Ki","Ku Gha Nga Chha","Ke Ko Ha Hi","Hu He Ho Da","Di Du De Do","Ma Mi Mu Me","Mo Ta Ti Tu","Te To Pa Pi","Pu Sha Na Tha","Pe Po Ra Ri","Ru Re Ro Ta","Ti Tu Te To","Na Ni Nu Ne","No Ya Yi Yu","Ye Yo Bha Bhi","Bhu Dha Pha Dha","Bhe Bho Ja Ji","Khi Khu Khe Kho","Ga Gi Gu Ge","Go Sa Si Su","Se So Da Di","Du Tha Jha Na","De Do Cha Chi"]
# the bright star of the group, as usually identified in E. Burgess, Surya Siddhanta, notes on Chapter 8
BRIGHT=["Sheratan","41 Arietis","Alcyone","Aldebaran","Meissa","Betelgeuse","Pollux","Asellus Australis","Epsilon Hydrae","Regulus","Zosma","Denebola","Algorab","Spica","Arcturus","Zubenelgenubi","Dschubba","Antares","Shaula","Kaus Media","Nunki","Altair","Rotanev","Lambda Aquarii","Markab","Algenib","Zeta Piscium"]
DEITY=[("the Ashvins","Ashvins"),("Yama","Yama"),("Agni","Agni"),("Brahma, also called Prajapati","Brahma, yaani Prajapati"),("Soma","Soma"),("Rudra","Rudra"),("Aditi","Aditi"),("Brihaspati","Brihaspati"),("the Sarpas (Nagas)","Sarpa, yaani Naga"),("the Pitris, the ancestors","Pitri, yaani ancestors"),("Bhaga","Bhaga"),("Aryaman","Aryaman"),("Savitar","Savitar"),("Tvashtar","Tvashtar"),("Vayu","Vayu"),("Indra and Agni","Indra aur Agni"),("Mitra","Mitra"),("Indra","Indra"),("Nirriti","Nirriti"),("Apah, the Waters","Apah, yaani Waters"),("the Vishvedevas","Vishvedevas"),("Vishnu","Vishnu"),("the eight Vasus","8 Vasus"),("Varuna","Varuna"),("Aja Ekapada","Aja Ekapada"),("Ahirbudhnya","Ahirbudhnya"),("Pushan","Pushan")]
SYMBOL=[("head of a horse","ghode ka sir"),("womb","womb"),("razor or flame","razor ya flame"),("ox cart","ox cart"),("head of a deer","hiran ka sir"),("drop","drop"),("quiver of arrows","arrows ka quiver"),("udder of a cow","gaay ka udder"),("coiled serpent","coiled snake"),("royal throne","royal throne"),("front legs of a bed","front bed legs"),("back legs of a bed","back bed legs"),("open hand","khula haath"),("jewel or pearl","jewel ya pearl"),("young shoot","chhota plant"),("decorated gateway","sajaya hua gate"),("lotus","lotus"),("earring","earring"),("bunch of roots","roots ka bunch"),("winnowing basket","soop"),("elephant tusk","elephant tusk"),("ear","kaan"),("drum","drum"),("empty circle","khaali circle"),("front of a funeral cot","funeral cot front"),("back of a funeral cot","funeral cot back"),("fish","fish")]
# the power of the star: Bhatta Bhaskara on Taittiriya Brahmana 1.5
POWER=[("to reach quickly","jaldi pahunchna"),("to carry away","le jaana"),("to burn and purify","jalana aur saaf karna"),("to make things grow","cheezein badhana"),("to give fulfilment","poori khushi dena"),("to gain through effort","mehnat se paana"),("to get back what was lost","khoya hua wapas paana"),("to give spiritual energy","spiritual energy dena"),("to hold and to stop","pakadna aur rokna"),("to honour the ancestors","ancestors ko honour dena"),("to create new life","nayi life banana"),("to prosper through union","saath se prosper hona"),("to put the gain in the hand","result haath mein dena"),("to gather merit","achhe kaam jama karna"),("to scatter like the wind","hawa ki tarah failana"),("to achieve many fruits","bahut result paana"),("to worship and to join","prayer aur jodna"),("to rise and to conquer","upar uthna aur jeetna"),("to pull out the root","root se nikaalna"),("to give fresh life","nayi energy dena"),("to win a victory nobody can undo","lasting victory"),("to connect people","logon ko jodna"),("to give fame and plenty","naam aur wealth dena"),("to heal","heal karna"),("to raise the spirit","spirit ko upar uthana"),("to bring the rain","rain laana"),("to nourish and protect","nourish aur protect karna")]
MANTRA=["Om Ashvinikumarabhyam Namah","Om Yamaya Namah","Om Agnaye Namah","Om Brahmane Namah","Om Somaya Namah","Om Rudraya Namah","Om Adityai Namah","Om Brihaspataye Namah","Om Sarpebhyo Namah","Om Pitribhyo Namah","Om Bhagaya Namah","Om Aryamne Namah","Om Savitre Namah","Om Tvashtre Namah","Om Vayave Namah","Om Indragnibhyam Namah","Om Mitraya Namah","Om Indraya Namah","Om Nirritaye Namah","Om Adbhyo Namah","Om Vishvedevebhyo Namah","Om Vishnave Namah","Om Vasubhyo Namah","Om Varunaya Namah","Om Ajaikapade Namah","Om Ahirbudhnyaya Namah","Om Pushne Namah"]
# first page of each nakshatra in Pandit Durgaprasad Shukla, Jyotish Kaumudi part 1
PAGE=[52,66,74,82,90,97,103,109,117,125,132,139,146,153,159,166,172,181,190,198,205,212,218,222,227,232,237]
# planet x lord of the pada (the navamsha sign): one meaning for each pair, used in the chapter on padas and where the star list has a gap. tone, English, Hinglish
PP="Sun Moon Mars Mercury Jupiter Venus Saturn".split()
GRID={
"Sun":["+|The person leads openly, and respect comes through honest work.|Insaan khul kar lead karta hai, aur honest kaam se respect milta hai.",
 "~|The authority is kind and depends on the mood, so decisions need a calm hour.|Authority kind hoti hai aur mood par chalti hai, isliye decision calm time mein lena chahiye.",
 "+|Courage and command join, and work with responsibility suits the person.|Courage aur command saath aate hain, aur responsibility wala kaam suit karta hai.",
 "+|The person leads through knowledge, writing and planning.|Insaan knowledge, writing aur planning se lead karta hai.",
 "+|The person earns respect as a teacher or adviser.|Teacher ya adviser ke roop mein respect milta hai.",
 "-|Pride and comfort disturb each other, and praise must not decide the work.|Pride aur comfort ek doosre ko disturb karte hain, aur tareef se kaam decide nahi hona chahiye.",
 "-|Recognition comes late, and patience with seniors is needed.|Recognition late aati hai, aur seniors ke saath patience chahiye."],
"Moon":["+|The mind is confident and wants a visible place.|Mind confident hota hai aur samne ki jagah chahta hai.",
 "+|The mind is soft, caring and close to the family.|Mind soft, caring aur family ke close hota hai.",
 "~|Feelings are quick and brave, and a pause prevents quarrels.|Feelings quick aur brave hoti hain, aur ek pause jhagda rokta hai.",
 "~|The mind learns fast and thinks too much at night.|Mind fast seekhta hai aur raat ko zyada sochta hai.",
 "+|The mind is hopeful, generous and drawn to good teachers.|Mind hopeful aur generous hota hai, aur achhe teachers ki taraf jaata hai.",
 "+|The mind loves beauty, comfort and pleasant company.|Mind ko beauty, comfort aur achhi company pasand hoti hai.",
 "-|The mind carries duty early, and warm company makes it lighter.|Mind par duty jaldi aati hai, aur warm company use halka karti hai."],
"Mars":["+|Energy becomes leadership, and the person acts in the open.|Energy leadership ban jaati hai, aur insaan khul kar action leta hai.",
 "-|Energy rises and falls with the mood, so anger at home needs care.|Energy mood ke saath upar neeche hoti hai, isliye ghar ke gusse par dhyan chahiye.",
 "+|Courage is steady, and physical or technical work suits the person.|Courage steady hota hai, aur physical ya technical kaam suit karta hai.",
 "~|The person argues well, and words can become too sharp.|Insaan achhi behas karta hai, aur words bahut sharp ho sakte hain.",
 "+|Energy serves a good cause, and the person protects others.|Energy achhe cause ki service karti hai, aur insaan doosron ko protect karta hai.",
 "~|Desire is strong, and loyalty turns it into lasting love.|Desire strong hoti hai, aur loyalty use lambe love mein badalti hai.",
 "+|Effort is disciplined, and hard projects are completed.|Effort disciplined hota hai, aur hard projects poore hote hain."],
"Mercury":["+|The intellect is confident and speaks well before seniors.|Dimaag confident hota hai aur seniors ke saamne achha bolta hai.",
 "~|The intellect is imaginative, and facts have to be checked.|Dimaag imaginative hota hai, aur facts check karne chahiye.",
 "~|The intellect is quick and sharp, and soft words bring better results.|Dimaag quick aur sharp hota hai, aur soft words behtar result laate hain.",
 "+|The intellect is clear, and study, accounts and trade go well.|Dimaag clear hota hai, aur padhai, accounts aur trade achhe chalte hain.",
 "+|The person learns the larger meaning and can teach or advise.|Insaan bada matlab seekhta hai aur teach ya advise kar sakta hai.",
 "+|The person has skill in art, design and pleasant speech.|Art, design aur achhi speech ka skill hota hai.",
 "+|The person thinks slowly and correctly and is good with rules and records.|Insaan slow aur correct sochta hai, aur rules aur records mein achha hota hai."],
"Jupiter":["+|Wisdom receives respect, and guidance in public suits the person.|Wisdom ko respect milta hai, aur public mein guide karna suit karta hai.",
 "+|Kindness and family blessings support growth.|Kindness aur family ki blessing growth ko support karti hai.",
 "+|Belief becomes action, and the person stands up for others.|Belief action banta hai, aur insaan doosron ke liye khada hota hai.",
 "~|The person knows many subjects and has to finish one of them.|Insaan bahut subjects jaanta hai aur ek ko poora karna chahiye.",
 "+|Knowledge, good advice and faith become steady.|Knowledge, achhi advice aur faith steady hote hain.",
 "~|Generosity is large, and spending needs a limit.|Generosity badi hoti hai, aur kharch ko limit chahiye.",
 "~|Growth is slow and practical, and faith is tested by work.|Growth slow aur practical hoti hai, aur faith ka test kaam se hota hai."],
"Venus":["~|Love wants attention, and modest praise keeps it healthy.|Love ko attention chahiye hota hai, aur sahi tareef use healthy rakhti hai.",
 "+|Love is tender, and a beautiful home matters.|Love soft hota hai, aur beautiful ghar important hota hai.",
 "~|Attraction is strong and quick, and patience protects love.|Attraction strong aur quick hota hai, aur patience love ko bachata hai.",
 "~|Love is playful and critical by turns, and kind words help.|Love kabhi playful aur kabhi critical hota hai, aur kind words help karte hain.",
 "+|Love follows values, and comfort is shared with others.|Love values ke saath chalta hai, aur comfort doosron ke saath share hota hai.",
 "+|Taste, comfort and affection are in balance.|Taste, comfort aur affection balance mein hote hain.",
 "+|Love is loyal and grows slowly with time.|Love loyal hota hai aur time ke saath dheere badhta hai."],
"Saturn":["-|Seniors are strict, and respect comes after long service.|Seniors strict hote hain, aur lambi service ke baad respect milta hai.",
 "-|Duty and feelings pull in two directions, and rest is needed.|Duty aur feelings do taraf kheenchte hain, aur rest chahiye.",
 "-|Effort meets resistance, and steady exercise removes anger.|Effort ko resistance milti hai, aur steady exercise gussa nikaalti hai.",
 "+|Patient study and careful records bring success.|Patient padhai aur careful records success laate hain.",
 "+|Hard work is guided by good values, and later life is respected.|Mehnat achhi values se guide hoti hai, aur baad ki life mein respect milta hai.",
 "+|Work with art, finance or public service becomes stable.|Art, finance ya public service ka kaam stable hota hai.",
 "+|Discipline is natural, and the person can carry large duties.|Discipline natural hota hai, aur insaan badi duties utha sakta hai."],
"Rahu":["~|The wish for fame is strong, and honest work must come first.|Naam ki wish strong hoti hai, aur honest kaam pehle aana chahiye.",
 "-|The mind imagines fears, and facts with sleep bring calm.|Mind darr imagine karta hai, aur facts aur neend calm laate hain.",
 "-|Sudden anger or hurry causes mistakes, so big steps need a second opinion.|Achanak gussa ya jaldi galti karati hai, isliye bade step se pehle doosri opinion chahiye.",
 "+|The person is clever with technology, media and languages.|Insaan technology, media aur languages mein clever hota hai.",
 "~|Unusual beliefs attract the person, and a wise teacher keeps the balance.|Alag beliefs attract karte hain, aur wise teacher balance rakhta hai.",
 "~|Luxury and new relationships attract, and limits protect the money.|Luxury aur naye rishte attract karte hain, aur limits paisa bachati hain.",
 "+|Long effort in an unusual field brings a position.|Alag field mein lamba effort position laata hai."],
"Ketu":["-|The person avoids attention, and quiet responsibility rebuilds confidence.|Insaan attention se bachta hai, aur quiet responsibility confidence wapas laati hai.",
 "-|Feelings are hidden, and one trusted listener is needed.|Feelings chhupi rehti hain, aur ek trusted sunne wala chahiye.",
 "~|The person acts suddenly and precisely, and tools need care.|Insaan achanak aur precise action leta hai, aur tools ke saath care chahiye.",
 "~|The person thinks deeply and speaks little, which suits research.|Insaan deep sochta hai aur kam bolta hai, jo research ke liye achha hai.",
 "+|Prayer, study and service bring peace.|Prayer, padhai aur service peace laate hain.",
 "-|Comfort does not satisfy for long, and simple love heals.|Comfort zyada time satisfy nahi karta, aur simple love heal karta hai.",
 "~|The person can live simply and work alone for years.|Insaan simple reh sakta hai aur saalon tak akela kaam kar sakta hai."]}
def grid(p,lord,hi=0): t,e,h=GRID[p][PP.index(lord)].split("|");return t,(h if hi else e)
