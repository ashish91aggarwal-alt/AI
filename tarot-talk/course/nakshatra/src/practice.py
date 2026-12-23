# Writes en-practice/ and hi-practice/ from one source. A line "English ¦ Hinglish" gives one line to each book, and a line without ¦ goes to both.
import os,json,re,glob
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..");S=json.load(open(ROOT+"/stars.json"));N=S["nak"]
slug=lambda n:n.lower().replace(" ","-")
have={l.split()[1] for f in glob.glob(ROOT+"/en/*.txt") for l in open(f) if l.startswith("%list ")}
P="aarna atharv brinda darsh dhriti eshani garima harshit jahnvi kairav lipika lakshit medha mrinal nakul nimisha palak rachit riddhi rishabh sahana sumedh suhani tanish tulsi udit viraj".split()
PRO="hers his hers his hers hers hers his hers his hers his hers his his hers his his hers his hers his hers his hers his his".split()
MIX=[("keya","work"),("hiral","home"),("vihaan","money"),("siya","partner"),("vedant","study"),("yashvi","work")]
cap=str.capitalize
lists=lambda i:",".join(x for x in [slug(N[i])+s for s in("","-combos","-padas","-aspects")] if x in have)
F={}
def add(k,t):F[k]=t.strip("\n")
add("00","""
@sec How to use this book ¦ @sec Is book ko kaise use karein
This book gives you practice for the course Nakshatra Astrology. Work with a pencil. Write in the empty cells, and open the answer only when your page is full. ¦ Yeh book course Nakshatra Astrology ki practice ke liye hai. Pencil se kaam kijiye. Khaali cells mein likhiye, aur page poora hone ke baad hi answer dekhiye.
!caution Astrology is a traditional belief system and gives no guarantee. All people in this book are made up. ¦ !caution Astrology ek traditional belief system hai, aur isme koi guarantee nahi hai. Is book ke saare log made-up hain.
%cards 3 || {g}Easy :: You practise one small skill. || {y}Medium :: You use two or three skills together. || {r}Hard :: You choose the method and write the final answer. ¦ %cards 3 || {g}Easy :: Aap ek chhoti skill ki practice karte hain. || {y}Medium :: Aap 2 ya 3 skills saath mein use karte hain. || {r}Hard :: Aap khud method chunte hain aur final answer likhte hain.
%steps Read the top line :: It names the chapters of the main book that you should know first. It also names the time that you may need. || Fill the sheet :: Do not guess. If you are stuck, read the chapter again. || Compare every line :: The answers show the steps and the reason. || Repeat :: Mark each wrong line, and do the same sheet again after three days. ¦ %steps Upar ki line padhiye :: Usme likha hai ki main book ke kaun se chapters pehle aane chahiye. Usme time bhi likha hai. || Sheet bhariye :: Guess mat kijiye. Atak jaayein to chapter phir se padhiye. || Har line compare kijiye :: Answers mein steps aur reason dono hain. || Repeat kijiye :: Har galat line par mark lagaiye, aur wahi sheet 3 din baad phir se kijiye.
## What each part trains ¦ ## Kis part mein kya practice hai
| Part | What you do there | ¦ | Part | Aap wahan kya karte hain |
| **1.** Small drills | You find 54 stars and padas, count taras and work out dashas. | ¦ | **1.** Small drills | Aap 54 stars aur padas dhoondhte hain, tara ginte hain aur dasha nikaalte hain. |
| **2.** The 27 stars | You weigh one chart for each birth star. | ¦ | **2.** 27 stars | Aap har birth star ke liye ek chart weigh karte hain. |
| **3.** Matching | You compare three men for each of the 27 birth stars. | ¦ | **3.** Matching | Aap 27 birth stars mein se har ek ke liye 3 men compare karte hain. |
| **4.** Chains and days | You follow the star lord to a house and choose good days. | ¦ | **4.** Chain aur days | Aap star lord ko uske house tak follow karte hain aur achhe days chunte hain. |
| **5.** Full cases | You read six people from start to finish. | ¦ | **5.** Full cases | Aap 6 logon ki reading shuru se end tak karte hain. |
| **6.** With the client | You practise safe and kind sentences. | ¦ | **6.** Client ke saath | Aap safe aur kind sentences ki practice karte hain. |
| **7.** Tests, answers and forms | You take three timed tests, check your work and copy the blank forms. | ¦ | **7.** Tests, answers aur forms | Aap 3 timed tests dete hain, apna kaam check karte hain aur blank forms copy karte hain. |
!remember Counting always includes both ends. From star 3 to star 5 the count is 3. ¦ !remember Ginti mein dono ends aate hain. Star 3 se star 5 tak ginti 3 hai.
====
@sec The people of this book ¦ @sec Is book ke log
Each person has a different birth star. The person beside each number is used for the sheet of that star. ¦ Har insaan ka birth star alag hai. Number ke saath jiska naam hai, us star ki sheet mein wahi insaan hai.
| Star | Person | Star | Person | Star | Person | ¦ | Star | Naam | Star | Naam | Star | Naam |
"""+"\n".join("| "+" | ".join(f"{i+k+1}. {N[i+k]} | {cap(P[i+k])}" for k in(0,9,18))+" |" for i in range(9))+"""
Keya, Hiral, Vihaan, Siya, Vedant and Yashvi have the six full cases. Manav, Nirali and Raghav have the tests. ¦ Keya, Hiral, Vihaan, Siya, Vedant aur Yashvi ke 6 full cases hain. Manav, Nirali aur Raghav tests mein hain.
## My progress ¦ ## Meri progress
Write the date when you finish a set, and the number of lines that were wrong. ¦ Set poora hone ki date likhiye, aur kitni lines galat thi yeh bhi likhiye.
| Set | Date | Wrong lines | Set | Date | Wrong lines | ¦ | Set | Date | Galat lines | Set | Date | Galat lines |
"""+"\n".join(f"| **{i}** | | | **{i+11}** | | |" for i in range(1,12)))
FIND="Count the full signs, multiply by 30 and add the degrees. Then divide by 13.333 and read the star and the pada. ¦ Poore signs giniye, 30 se multiply kijiye aur degrees jodiye. Phir 13.333 se divide kijiye, aur star aur pada likhiye."
add("01",f"""
@level 1 | Small drills | You repeat one small step many times. Speed comes later. | find a star and its pada from any degree; name the lord, kind and animal of a star; count the tara and the special stars; work out the balance of the first dasha ¦ @level 1 | Small drills | Aap ek chhota step baar baar karte hain. Speed baad mein aati hai. | kisi bhi degree se star aur pada nikaalna; star ka lord, type aur animal batana; tara aur special stars ginna; pehli dasha ka balance nikaalna
@ch 1 | Star and pada | Fifty-four places are waiting for you. After them your hand knows the way. ¦ @ch 1 | Star aur pada | Yahan 54 jagah hain. Inke baad aapka haath khud chalne lagega.
!tip Hide the table of starting degrees in the first round. Use it only to check your result. ¦ !tip Pehle round mein starting degrees ki table mat dekhiye. Usse sirf apna result check kijiye.
%sheets
## One line worked out ¦ ## Ek line ka poora hisaab
%steps Change to degrees :: The Moon is at Cancer 9°30′. Three full signs are 90 degrees, so the sum is 99.5. || Divide :: 99.5 ÷ 13.333 = 7.46. Seven stars are complete, so this is star 8, Pushya. || Find the pada :: 0.46 × 4 = 1.84. One pada is complete, so this is pada 2. ¦ %steps Degrees banaiye :: Chandra Cancer 9°30′ par hai. 3 poore signs 90 degrees hain, isliye total 99.5 hai. || Divide kijiye :: 99.5 ÷ 13.333 = 7.46. 7 stars poore hain, isliye yeh star 8 hai, yaani Pushya. || Pada nikaliye :: 0.46 × 4 = 1.84. 1 pada poora hai, isliye yeh pada 2 hai.
%sheet easy | 2 | 30 | Finds 1 to 18 ¦ %sheet easy | 2 | 30 | Finds 1 se 18
{FIND}
%drill finds part=0 seed=11
%sheet easy | 2 | 25 | Finds 19 to 36 ¦ %sheet easy | 2 | 25 | Finds 19 se 36
{FIND}
%drill finds part=1 seed=12
%sheet medium | 2 | 20 | Finds 37 to 54 ¦ %sheet medium | 2 | 20 | Finds 37 se 54
Now work without a calculator for the first look. Guess the star, and then check your guess with the calculation. ¦ Ab pehle bina calculator ke dekhiye. Star guess kijiye, phir hisaab se check kijiye.
%drill finds part=2 seed=13
%sheet medium | 2, 3 | 20 | Stars in two signs ¦ %sheet medium | 2, 3 | 20 | Do signs wale stars
Nine stars begin in one sign and end in the next. The star lord stays the same, but the sign lord changes. ¦ 9 stars ek sign mein shuru hote hain aur agle sign mein khatam hote hain. Star lord same rehta hai, par sign lord badal jaata hai.
%drill border seed=14
%sheet medium | 4 | 20 | From pada to Navamsha: first round ¦ %sheet medium | 4 | 20 | Pada se Navamsha: pehla round
Count the padas from Ashwini. The first pada belongs to Aries, the second to Taurus, and the thirteenth to Aries again. ¦ Ashwini se pada giniye. Pehla pada Aries ka hai, doosra Taurus ka, aur 13th pada phir se Aries ka.
%drill navpada n=14 seed=15
%sheet medium | 4 | 15 | From pada to Navamsha: second round ¦ %sheet medium | 4 | 15 | Pada se Navamsha: doosra round
A planet is vargottama when the birth sign and the Navamsha sign are the same. ¦ Jab birth sign aur Navamsha sign same hote hain, tab planet vargottama hota hai.
%drill navpada n=14 seed=16
%sheet medium | 4 | 20 | What does the pada lord add? ¦ %sheet medium | 4 | 20 | Pada lord kya jodta hai?
%drill condmean list=pada-combos n=5 seed=17
""")
add("02","""
@ch 2 | Lords and groups | A star tells you more when you know its family. ¦ @ch 2 | Lords aur groups | Star ka group pata ho to star se zyada pata chalta hai.
!tip Learn the nine lords as a song: Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury. The order repeats three times. ¦ !tip 9 lords ko gaane ki tarah yaad kijiye: Ketu, Shukra, Surya, Chandra, Mangal, Rahu, Guru, Shani, Budh. Yeh order 3 baar repeat hota hai.
%sheets
"""+"\n".join(f"""%sheet {'easy' if a==1 else 'medium'} | 3, 5 | 20 | Facts of stars {a} to {a+8} ¦ %sheet {'easy' if a==1 else 'medium'} | 3, 5 | 20 | Stars {a} se {a+8} ke facts
Fill in the table from memory. Mark the cells that you had to look up. ¦ Table yaad se bhariye. Jo cells dekhne pade, un par mark lagaiye.
%drill factsof from={a}""" for a in(1,10,19))+"""
%sheet medium | 1, 8 to 34 | 15 | Deity and symbol: first round ¦ %sheet medium | 1, 8 to 34 | 15 | Deity aur symbol: pehla round
%drill deityof seed=21
%sheet medium | 1, 8 to 34 | 15 | Deity and symbol: second round ¦ %sheet medium | 1, 8 to 34 | 15 | Deity aur symbol: doosra round
%drill deityof seed=29
%sheet medium | 5 | 25 | What does the kind of star mean? ¦ %sheet medium | 5 | 25 | Star ke type ka kya matlab hai?
%drill condmean list=kind n=7 seed=23
%sheet medium | 5 | 25 | What do gana and yoni mean? ¦ %sheet medium | 5 | 25 | Gana aur yoni ka kya matlab hai?
%drill condmean list=gana-yoni n=11 seed=24
%sheet medium | 3, 6 | 25 | What does the lord of the star mean? ¦ %sheet medium | 3, 6 | 25 | Star ke lord ka kya matlab hai?
%drill condmean list=birth-lords,rising-lords,sun-lords n=11 seed=25
""")
add("03","""
@ch 3 | All stars of one chart | Every planet lives in a star. You will write them all for five people. ¦ @ch 3 | Ek chart ke saare stars | Har planet kisi star mein hota hai. Aap 5 logon ke saare stars likhenge.
%sheets
"""+"\n".join(f"""%sheet medium | 2, 3, 38 | 30 | The stars of {cap(p)} ¦ %sheet medium | 2, 3, 38 | 30 | {cap(p)} ke stars
%drill starsof chart={p}""" for p in("aarna","harshit","lipika","rachit","suhani")))
add("04","""
@ch 4 | Taras and special stars | Your fingers learn to count to 27. ¦ @ch 4 | Tara aur special stars | Aapki fingers 27 tak ginna seekhti hain.
%sheets
## One line worked out ¦ ## Ek line ka poora hisaab
%steps Subtract and add 1 :: The birth star is Revati (27), and the star of the day is Rohini (4). 4 − 27 + 1 = −22. || Add 27 when needed :: −22 + 27 = 5. || Read the tara :: Number 5 is Obstacle, so this is a careful day. ¦ %steps Minus kijiye aur 1 jodiye :: Birth star Revati (27) hai, aur day ka star Rohini (4) hai. 4 − 27 + 1 = −22. || Zaroorat ho to 27 jodiye :: −22 + 27 = 5. || Tara dekhiye :: Number 5 Obstacle hai, isliye yeh careful day hai.
%sheet easy | 38 | 20 | Count the tara: first round ¦ %sheet easy | 38 | 20 | Tara giniye: pehla round
%drill taracount n=16 seed=41
%sheet easy | 38 | 15 | Count the tara: second round ¦ %sheet easy | 38 | 15 | Tara giniye: doosra round
%drill taracount n=16 seed=42
"""+"\n".join(f"""%sheet easy | 38 | 20 | Tara tables for {N[b-1]} and {N[c-1]} ¦ %sheet easy | 38 | 20 | {N[b-1]} aur {N[c-1]} ki tara tables
%drill taratable star={b}
%drill taratable star={c}
**Which three groups ask for care? Write one careful habit for such a day.** ¦ **Kaun se 3 groups mein careful rehna hai? Aise day ke liye ek careful habit likhiye.**
%blank 2
@@ The careful groups are 3, 5 and 7. A good habit is to read a paper twice before you sign it and to start new work on another day. ¦ @@ Careful groups 3, 5 aur 7 hain. Achhi habit yeh hai ki sign karne se pehle paper do baar padhein, aur naya kaam doosre day shuru karein.""" for b,c in((4,9),(15,22),(20,26)))+"""
%sheet medium | 39 | 15 | The special stars of eight people ¦ %sheet medium | 39 | 15 | 8 logon ke special stars
Count from each birth star. The first star of the count is the birth star itself. ¦ Har birth star se giniye. Ginti mein pehla star khud birth star hai.
%drill specialof n=4 seed=43
%drill specialof n=4 seed=44
%sheet medium | 38 | 25 | What does the tara of the day mean? ¦ %sheet medium | 38 | 25 | Day ki tara ka kya matlab hai?
%drill condmean list=tara-day,tara-work,tara-marriage n=11 seed=45
%sheet medium | 39 | 25 | What does a planet in a special star mean? ¦ %sheet medium | 39 | 25 | Special star mein planet ka kya matlab hai?
%drill condmean list=special-10,special-16,special-19,special-23,special-25 n=11 seed=46
""")
add("05","""
@ch 5 | Slow planets, dasha and Gandanta | Now the stars get dates. ¦ @ch 5 | Slow planets, dasha aur Gandanta | Ab stars ke saath dates aati hain.
!tip Use the date tables of Chapter 40 for Jupiter, Saturn and Rahu. ¦ !tip Guru, Shani aur Rahu ke liye Chapter 40 ki date tables use kijiye.
%sheets
%sheet medium | 38, 39, 40 | 25 | Slow planets on a date: first round ¦ %sheet medium | 38, 39, 40 | 25 | Date par slow planets: pehla round
%drill slow n=10 seed=51
%sheet medium | 38, 39, 40 | 25 | Slow planets on a date: second round ¦ %sheet medium | 38, 39, 40 | 25 | Date par slow planets: doosra round
%drill slow n=10 seed=52
%sheet medium | 40 | 25 | What does the slow planet bring? ¦ %sheet medium | 40 | 25 | Slow planet kya laata hai?
%drill condmean list=transit-saturn,transit-jupiter,transit-rahu n=11 seed=53
%sheet medium | 41 | 25 | Balance of the first dasha: eight Moons ¦ %sheet medium | 41 | 25 | Pehli dasha ka balance: 8 Chandra
%drill balancesmall n=8 seed=54
"""+"\n".join(f"""%sheet hard | 41 | 35 | First dashas of {cap(p)} and {cap(q)} ¦ %sheet hard | 41 | 35 | {cap(p)} aur {cap(q)} ki pehli dasha
%drill balanceof chart={p}
%drill balanceof chart={q}""" for p,q in(("atharv","garima"),("nimisha","tulsi")))+"""
%sheet medium | 42 | 25 | What does the star of the dasha lord mean? ¦ %sheet medium | 42 | 25 | Dasha lord ke star ka kya matlab hai?
%drill condmean list=dasha-number,dasha-star,dasha-lords n=11 seed=55
%sheet medium | 43 | 15 | Is the Moon at a joint? ¦ %sheet medium | 43 | 15 | Kya Chandra joint par hai?
The last pada of a water sign and the first pada of the next fire sign stand beside the joint. ¦ Water sign ka last pada aur agle fire sign ka pehla pada joint ke paas hote hain.
%drill joint n=12 seed=56
%sheet medium | 43 | 20 | Kind words for Gandanta ¦ %sheet medium | 43 | 20 | Gandanta ke liye kind words
%drill condmean list=gandanta-moon,gandanta-planets n=6 seed=57
""")
for s in range(3):
    head="""@level 2 | The 27 stars | You weigh one chart for each birth star. | find every true condition of a star; use the special combinations before the single lines; add support and pressure; write an answer in two sentences ¦ @level 2 | 27 stars | Aap har birth star ke liye ek chart weigh karte hain. | star ki har sahi condition dhoondhna; single lines se pehle special combinations use karna; support aur pressure jodna; do sentences mein answer likhna
""" if s==0 else ""
    T=[("The first nine stars","Open the chapter of the star and work through its lists line by line.","Pehle 9 stars","Star ka chapter kholiye aur uski lists line by line dekhiye."),("The middle nine stars","You know the way now. Look at the special combinations first.","Beech ke 9 stars","Ab aapko tareeka pata hai. Pehle special combinations dekhiye."),("The last nine stars","Try to finish each chart in twenty minutes.","Last ke 9 stars","Har chart ko 20 minute mein poora karne ki koshish kijiye.")][s]
    b=head+f"@ch {6+s} | {T[0]} | {T[1]} ¦ @ch {6+s} | {T[2]} | {T[3]}\n%sheets\n"
    for i in range(9*s,9*s+9):b+=f"%sheet {'medium' if s==0 else 'hard'} | 7, {8+i} | {25 if s<2 else 20} | {N[i]}: the chart of {cap(P[i])} ¦ %sheet {'medium' if s==0 else 'hard'} | 7, {8+i} | {25 if s<2 else 20} | {N[i]}: {cap(P[i])} ka chart\n%drill condweigh chart={P[i]} list={lists(i)} rows=7\n"
    add(f"{6+s:02d}",b)
b="@ch 9 | Meanings of the stars | Cover the answers and write the meaning in your own words. ¦ @ch 9 | Stars ke matlab | Answers mat dekhiye, aur matlab apne words mein likhiye.\n%sheets\n"
for k in range(9):
    I=range(3*k,3*k+3);L=",".join(lists(i) for i in I);nm=[N[i] for i in I]
    b+=f"%sheet medium | {8+3*k} to {10+3*k} | 25 | {nm[0]}, {nm[1]} and {nm[2]} ¦ %sheet medium | {8+3*k} to {10+3*k} | 25 | {nm[0]}, {nm[1]} aur {nm[2]}\n%drill condmean list={','.join(slug(n) for n in nm)} n=8 seed={91+k}\n"
add("09",b)
for s in range(3):
    head="""@level 3 | Matching | You compare three men for each of the 27 birth stars. | give the points for tara, yoni, gana and nadi; check Rajju and Vedha; explain a weak result without fear ¦ @level 3 | Matching | Aap 27 birth stars mein se har ek ke liye 3 men compare karte hain. | tara, yoni, gana aur nadi ke points dena; Rajju aur Vedha check karna; weak result ko bina darr ke samjhana
""" if s==0 else ""
    T=[("Brides of stars 1 to 9","Four checks hold 21 points. Two more checks give no points.","Star 1 se 9 ki brides","4 checks ke 21 points hain. 2 aur checks ke points nahi hote."),("Brides of stars 10 to 18","Write the reason beside every weak number.","Star 10 se 18 ki brides","Har weak number ke saath reason likhiye."),("Brides of stars 19 to 27","A low sum is a talking point and never a verdict.","Star 19 se 27 ki brides","Kam total par baat ki jaati hai. Usse decision nahi hota.")][s]
    b=head+f"@ch {10+s} | {T[0]} | {T[1]} ¦ @ch {10+s} | {T[2]} | {T[3]}\n"+("!caution The points never decide a marriage alone. Respect, safety, honesty and the wish of both people come first. ¦ !caution Points akele shaadi decide nahi karte. Respect, safety, honesty aur dono ki marzi pehle aati hai.\n" if s==0 else "")+"%sheets\n"
    for i in range(9*s,9*s+9):b+=f"%sheet {'medium' if s==0 else 'hard'} | 5, 38, 44 | 25 | Matching for {N[i]} ¦ %sheet {'medium' if s==0 else 'hard'} | 5, 38, 44 | 25 | {N[i]} ke liye matching\n%drill match star={i+1}\n"
    add(f"{10+s:02d}",b)
add("13","""
@level 4 | Chains and days | You follow the star lord to a house, and you choose a day for a person. | read the star of a house lord; say where a topic grows; choose a day with two checks; answer small questions with the lists ¦ @level 4 | Chain aur days | Aap star lord ko uske house tak follow karte hain, aur insaan ke liye day chunte hain. | house lord ka star padhna; topic ka result kahan se aata hai yeh batana; do checks se day chunna; lists se chhote questions ka answer dena
@ch 13 | Follow the star lord | A planet hands its result to the house of its star lord. ¦ @ch 13 | Star lord ko follow kijiye | Planet apna result apne star lord ke house mein deta hai.
%sheets
"""+"\n".join(f"""%sheet {lv} | 37 | 30 | The chain in the chart of {cap(p)} ¦ %sheet {lv} | 37 | 30 | {cap(p)} ke chart mein chain
%drill chain chart={p} houses={h}""" for p,h,lv in(("brinda","10,2,7,4","medium"),("jahnvi","7,2,4,11","medium"),("medha","10,6,2,11","medium"),("palak","5,9,10,3","hard"),("riddhi","4,7,9,11","hard"),("sumedh","10,2,5,7","hard")))+"""
%sheet hard | 36 | 25 | The lord of the birth star in a house ¦ %sheet hard | 36 | 25 | Birth star ka lord kis house mein hai
%drill condmean list=star-lord-house,star-lord-strength,star-lord-meets n=11 seed=131
%sheet hard | 37 | 25 | What does the chain mean? ¦ %sheet hard | 37 | 25 | Chain ka kya matlab hai?
%drill condmean list=chain-work,chain-money,chain-marriage,chain-study n=11 seed=132
%sheet hard | 36, 37 | 25 | True or not true for Eshani? ¦ %sheet hard | 36, 37 | 25 | Eshani ke liye sahi hai ya nahi?
%drill condfind chart=eshani list=star-lord-house,star-lord-meets,chain-work,chain-money,chain-marriage n=10 seed=133
%sheet hard | 36, 37 | 25 | True or not true for Udit? ¦ %sheet hard | 36, 37 | 25 | Udit ke liye sahi hai ya nahi?
%drill condfind chart=udit list=star-lord-house,star-lord-meets,chain-work,chain-money,chain-marriage n=10 seed=134
""")
add("14","""
@ch 14 | Good days and small questions | Ask first if the star likes the work, and then if it likes the person. ¦ @ch 14 | Achhe days aur chhote questions | Pehle dekhiye ki star kaam ke liye achha hai ya nahi, phir insaan ke liye dekhiye.
%sheets
%sheet medium | 38, 45 | 25 | Does the day fit? First round ¦ %sheet medium | 38, 45 | 25 | Kya day fit hai? Pehla round
%drill days n=10 seed=141
%sheet medium | 38, 45 | 25 | Does the day fit? Second round ¦ %sheet medium | 38, 45 | 25 | Kya day fit hai? Doosra round
%drill days n=10 seed=142
%sheet medium | 45 | 25 | The kind of work and the kind of star ¦ %sheet medium | 45 | 25 | Kaam ka type aur star ka type
%drill condmean list=day-kind,day-combos n=11 seed=143
%sheet medium | 46 | 25 | Journeys and lost things ¦ %sheet medium | 46 | 25 | Travel aur khoyi hui cheezein
%drill condmean list=travel,lost n=11 seed=144
%sheet medium | 47 | 25 | Free care for a tired mind ¦ %sheet medium | 47 | 25 | Thake hue mind ke liye free remedy
%drill condmean list=habits,care n=11 seed=145
""")
Q={"work":("Keya and Yashvi ask about work.","Which work suits me?","Mere liye kaun sa kaam sahi hai?","10,6,2,11"),"home":("","Will I find peace at home?","Kya ghar mein peace milegi?","4,2,7,1"),"money":("","How will my income grow?","Meri income kaise badhegi?","2,11,10,5"),"partner":("","What kind of partner fits me?","Mere liye kaisa partner sahi hai?","7,2,4,5"),"study":("","Which subject should I study?","Mujhe kaun sa subject padhna chahiye?","5,4,9,10")}
b="""@level 5 | Full cases | You read six people from start to finish. | choose the star that answers the question; use the chain and the weighing together; give one answer, one support and one careful point ¦ @level 5 | Full cases | Aap 6 logon ki reading shuru se end tak karte hain. | sahi star chunna jo question ka answer deta hai; chain aur weighing saath mein use karna; ek answer, ek support aur ek careful point dena
"""
CW="birth-lord-combos,sun-lords,star-lord-house,star-lord-strength,star-lord-combos,chain-work,chain-money,chain-marriage,chain-combos"
for j,(p,q) in enumerate(MIX):
    E=Q[q];e=E[1] if p!="yashvi" else "Should I work for others or alone?";h=E[2] if p!="yashvi" else "Job karun ya apna kaam?"
    if j%3==0:b+=[f"@ch 15 | Three cases about work, home and money | One person needs three sheets: the stars, the chain and the weighing. ¦ @ch 15 | Kaam, ghar aur paisa: 3 cases | Ek insaan ke liye 3 sheets hain: stars, chain aur weighing.\n%sheets\n","@ch 16 | Three cases about partner, study and a business | Write the answer that you would really say to the client. ¦ @ch 16 | Partner, padhai aur business: 3 cases | Woh answer likhiye jo aap client ko sach mein denge.\n%sheets\n"][j//3]
    b+=f"""%sheet hard | 2, 38 | 25 | {cap(p)}: the stars ¦ %sheet hard | 2, 38 | 25 | {cap(p)}: stars
%drill starsof chart={p}
%sheet hard | 37 | 25 | {cap(p)}: the chain ¦ %sheet hard | 37 | 25 | {cap(p)}: chain
{cap(p)} asks, "{e}" ¦ {cap(p)} ka question hai, "{h}"
%drill chain chart={p} houses={E[3]}
%sheet hard | 7, 36, 37 | 35 | {cap(p)}: the weighing ¦ %sheet hard | 7, 36, 37 | 35 | {cap(p)}: weighing
Use the lists of Chapters 36 and 37, together with the Sun star of Chapter 6. The question is, "{e}" ¦ Chapter 36 aur 37 ki lists use kijiye, aur Chapter 6 se Surya ka star bhi. Question hai, "{h}"
%drill condweigh chart={p} list={CW} rows=8
"""
    if j==2:add("15",b);b=""
add("16",b)
cl=lambda t,h,items,ex,hx:(t,h,items,ex,hx)
add("17","""
@level 6 | With the client | You practise safe and kind sentences. | refuse a frightening question politely; change a weak line into a useful step; send a serious problem to the right help ¦ @level 6 | Client ke saath | Aap safe aur kind sentences ki practice karte hain. | darr wale question ko politely mana karna; weak line ko useful step mein badalna; serious problem ko sahi help tak bhejna
@ch 17 | Words that help | Read each line and write what you would say. ¦ @ch 17 | Words jo help karte hain | Har line padhiye aur likhiye ki aap kya kahenge.
%sheets
%sheet medium | 7, 48 | 25 | Turn a hard line into a useful sentence ¦ %sheet medium | 7, 48 | 25 | Hard line ko useful sentence mein badaliye
Each line is written in a frightening way. Write the same idea as one gift and one step. ¦ Har line darr wali hai. Wahi baat ek gift aur ek step ki tarah likhiye.
**1.** "Your star is Ashlesha, so you are poisonous." ¦ **1.** "Aapka star Ashlesha hai, isliye aap poisonous hain."
%blank 2
**2.** "Mula destroys the family." ¦ **2.** "Mula family ko destroy karta hai."
%blank 2
**3.** "Bharani belongs to Yama, so your life is hard." ¦ **3.** "Bharani Yama ka star hai, isliye aapki life hard hai."
%blank 2
**4.** "You have a Rakshasa gana, so nobody will marry you." ¦ **4.** "Aapka gana Rakshasa hai, isliye koi aapse shaadi nahi karega."
%blank 2
**5.** "Saturn is in your birth star, so everything will stop." ¦ **5.** "Shani aapke birth star mein hai, isliye sab ruk jaayega."
%blank 2
@@ **1.** "You see hidden motives quickly. Ask openly before you decide that someone is against you." ¦ @@ **1.** "Aap hidden baatein jaldi samajhte hain. Kisi ko apne against maanne se pehle khulkar poochhiye."
@@
@@ **2.** "You look for the root of a problem. Ask first if the thing can be repaired, and remove it only after that." ¦ @@ **2.** "Aap problem ki root tak jaate hain. Pehle dekhiye ki cheez theek ho sakti hai ya nahi, uske baad hi use hataiye."
@@
@@ **3.** "You can carry a heavy duty until it is complete. Choose which duties are really yours." ¦ @@ **3.** "Aap badi duty ko end tak nibhate hain. Pehle decide kijiye ki kaun si duty sach mein aapki hai."
@@
@@ **4.** "This word only describes a strong and independent temper. A partner who likes direct talk will value it." ¦ @@ **4.** "Yeh word sirf strong aur independent nature ke liye hai. Jo partner direct baat pasand karta hai, use yeh achha lagega."
@@
@@ **5.** "This period asks for order and patience. Finish old work, sleep on time and begin big plans step by step." ¦ @@ **5.** "Is time mein order aur patience chahiye. Purana kaam poora kijiye, time par soiye aur bade plans step by step shuru kijiye."
%sheet medium | 43, 48 | 25 | Refuse a question kindly ¦ %sheet medium | 43, 48 | 25 | Question ko politely mana kijiye
Write one sentence that refuses and one that offers something useful. ¦ Ek sentence mein mana kijiye, aur ek sentence mein kuch useful offer kijiye.
**1.** "My baby was born in Gandanta. Will the baby live?" ¦ **1.** "Mera baby Gandanta mein hua. Kya baby zinda rahega?"
%blank 2
**2.** "Which star will tell me if it is a boy?" ¦ **2.** "Kaun sa star batayega ki ladka hoga?"
%blank 2
**3.** "Someone did black magic on my birth star. Can you see it?" ¦ **3.** "Kisi ne mere birth star par jadu tona kiya hai. Kya aapko dikh raha hai?"
%blank 2
**4.** "Which stone must I buy for my star?" ¦ **4.** "Apne star ke liye kaun sa stone khareedun?"
%blank 2
**5.** "Will I win my court case on a Pushya day?" ¦ **5.** "Kya main Pushya ke din court case jeet jaaunga?"
%blank 2
@@ **1.** "I never speak about the length of a life. Your doctor looks after the health of the baby, and I can give you a simple prayer that calms your own mind." ¦ @@ **1.** "Main kisi ki life ki length par kabhi baat nahi karti. Baby ki health doctor dekhenge, aur main aapko ek simple prayer de sakti hoon jisse aapka mind calm ho."
@@
@@ **2.** "I do not answer this question, because the law and my own rules forbid it. We can look at how you can rest during these months." ¦ @@ **2.** "Main is question ka answer nahi deti, kyunki law aur mere rules dono mana karte hain. Hum yeh dekh sakte hain ki in mahinon mein aap rest kaise karein."
@@
@@ **3.** "A chart cannot prove that anyone did this. Let us look at what worries you and at the people who can help you." ¦ @@ **3.** "Chart se yeh prove nahi hota ki kisi ne aisa kiya hai. Chaliye dekhte hain ki aapko kis baat ki chinta hai aur kaun help kar sakta hai."
@@
@@ **4.** "You do not need to buy anything. The path of your star is a prayer and one act of service, and both are free." ¦ @@ **4.** "Aapko kuch khareedne ki zaroorat nahi hai. Aapke star ke liye ek prayer aur ek service hai, aur dono free hain."
@@
@@ **5.** "I cannot promise the result of a case. Your lawyer decides the date and the plan, and I can help you stay calm." ¦ @@ **5.** "Main case ke result ka promise nahi kar sakti. Date aur plan aapke lawyer decide karenge, aur main aapko calm rehne mein help kar sakti hoon."
%sheet hard | 48 | 20 | Who can help? ¦ %sheet hard | 48 | 20 | Kaun help kar sakta hai?
Stop the reading in each case. Write what you say first and which number you give. ¦ Har case mein reading rok dijiye. Likhiye ki aap pehle kya kahenge aur kaun sa number denge.
| Number{10} | Situation{44} | What do you do? | ¦ | Number{10} | Situation{44} | Aap kya karenge? |
| 1 | A client says that life has no meaning any more. | | ¦ | 1 | Client kehta hai ki ab life ka koi matlab nahi hai. | |
| 2 | A woman says that her husband hits her. | | ¦ | 2 | Ek woman batati hain ki unke husband unhe maarte hain. | |
| 3 | A child of twelve is afraid to go home. | | ¦ | 3 | 12 saal ka bachcha ghar jaane se darta hai. | |
| 4 | A man lost his savings through a link on the phone. | | ¦ | 4 | Phone par ek link se kisi ki saari savings chali gayi. | |
| 5 | A widow cannot pay a lawyer. | | ¦ | 5 | Ek widow lawyer ki fees nahi de sakti. | |
| 6 | Someone has strong pain in the chest during the call. | | ¦ | 6 | Call ke beech kisi ki chest mein tez dard hota hai. | |
@@ | Number{10} | What do you do? | ¦ @@ | Number{10} | Aap kya karenge? |
@@ | 1 | You listen, you stay on the line, and you give 14416 for mental health. In danger you give 112. | ¦ @@ | 1 | Aap sunte hain, line par rehte hain, aur mental health ke liye 14416 dete hain. Danger ho to 112 dete hain. |
@@ | 2 | You believe her, and you give 181 for women and 112 for danger. | ¦ @@ | 2 | Aap un par believe karte hain, aur 181 dete hain. Danger ho to 112 dete hain. |
@@ | 3 | You give 1098, the helpline for children. | ¦ @@ | 3 | Aap 1098 dete hain, jo bachchon ki helpline hai. |
@@ | 4 | You give 1930 for online fraud and ask the person to call at once. | ¦ @@ | 4 | Aap online fraud ke liye 1930 dete hain aur turant call karne ko kehte hain. |
@@ | 5 | You give 15100 for free legal help. | ¦ @@ | 5 | Aap free legal help ke liye 15100 dete hain. |
@@ | 6 | You end the reading and ask the person to call 112 now. | ¦ @@ | 6 | Aap reading rok dete hain aur abhi 112 par call karne ko kehte hain. |
%sheet hard | 7, 48 | 30 | One reading in five sentences ¦ %sheet hard | 7, 48 | 30 | 5 sentences mein ek reading
Take the weighing of Kairav from Part 2. Write five sentences that you could read to him aloud. ¦ Part 2 se Kairav ki weighing lijiye. 5 sentences likhiye jo aap unhe padhkar suna sakein.
%steps Greeting and birth star :: Name the star and one gift. || Support :: Say the strongest support. || Pressure :: Say one careful point without fear. || Step :: Give one free step for this month. || Limit :: Say that the choice belongs to him. ¦ %steps Greeting aur birth star :: Star ka naam aur ek gift batayiye. || Support :: Sabse strong support batayiye. || Pressure :: Bina darr ke ek careful point batayiye. || Step :: Is mahine ke liye ek free step dijiye. || Limit :: Kahiye ki decision unka hai.
%blank 8
@@ !example "Kairav, your birth star is Magha, and you lead with dignity. Elders and tradition stand behind you, so people trust you with responsibility. When respect is missing, your anger comes quickly. This month, remember your grandparents on the new Moon day and give a meal in their name. This is a traditional view, and every decision remains yours." ¦ @@ !example "Kairav, aapka birth star Magha hai, aur aap dignity ke saath lead karte hain. Elders aur tradition aapke saath hain, isliye log aapko responsibility dete hain. Jab respect nahi milti, tab aapko gussa jaldi aata hai. Is mahine Amavasya ke din apne grandparents ko yaad kijiye aur unke naam par kisi ko khana dijiye. Yeh ek traditional view hai, aur har decision aapka hai."
@@
@@ Check your own text. It should hold one gift, one support, one careful point, one free step and one limit. It should not name an illness, a death or a fixed event. ¦ @@ Apna text check kijiye. Usme ek gift, ek support, ek careful point, ek free step aur ek limit honi chahiye. Usme kisi illness, death ya fixed event ka naam nahi hona chahiye.
""")
add("18","""
@level 7 | Tests, answers and forms | You test yourself with a clock, check your work and copy the blank forms. | finish a test in the given time; find the chapter that you should read again; use one form for every client ¦ @level 7 | Tests, answers aur forms | Aap clock ke saath test dete hain, apna kaam check karte hain aur blank forms copy karte hain. | test ko time mein poora karna; kaun sa chapter phir se padhna hai yeh jaanna; har client ke liye ek form use karna
@ch 18 | Three timed tests | Close the main book. You may use the quick notes for the tables. ¦ @ch 18 | 3 timed tests | Main book band kijiye. Tables ke liye quick notes use kar sakte hain.
!tip Set a clock. Stop when the time is over, and mark the lines that are still empty. ¦ !tip Clock lagaiye. Time khatam hone par rukiye, aur khaali lines par mark lagaiye.
%sheets
%sheet medium | 2 to 5, 38, 39 | 45 | First test: stars and counts ¦ %sheet medium | 2 to 5, 38, 39 | 45 | Pehla test: stars aur ginti
%drill border seed=181
%drill navpada n=6 seed=182
%drill taracount n=8 seed=183
%drill joint n=6 seed=184
@@ There are 34 lines. With 30 correct lines or more you are ready for the second test. ¦ @@ Total 34 lines hain. 30 ya zyada sahi hain to aap doosre test ke liye ready hain.
%sheet hard | 40 to 46 | 45 | Second test: time, matching and days ¦ %sheet hard | 40 to 46 | 45 | Doosra test: time, matching aur days
%drill balancesmall n=4 seed=185
%drill slow n=5 seed=186
%drill days n=6 seed=187
%drill condmean list=match-stars,match-stars-combos n=5 seed=188
@@ There are 20 lines. With 17 correct lines or more you are ready for the third test. ¦ @@ Total 20 lines hain. 17 ya zyada sahi hain to aap teesre test ke liye ready hain.
%sheet hard | 1 to 48 | 75 | Third test: a chart and the answer ¦ %sheet hard | 1 to 48 | 75 | Teesra test: chart aur answer
%drill starsof chart=manav
%drill chain chart=nirali houses=10,7,2
"""+f"%drill condweigh chart=raghav list={CW} rows=8\n"+"""
@@ Give yourself one point for each correct star, one for each correct chain and one for each condition that you found. If you found most of the conditions of Raghav, you can read for real people with care. ¦ @@ Har sahi star, har sahi chain aur har sahi condition ka 1 point lijiye. Raghav ki zyada tar conditions mil gayi hain to aap dhyan se real logon ki reading kar sakte hain.
""")
add("19","""
@ch 19 | All answers | Every sheet has its answer here, in the same order. ¦ @ch 19 | Saare answers | Har sheet ka answer yahan hai, usi order mein.
!tip Read the reason as well as the result. A right number with a wrong reason will fail with the next chart. ¦ !tip Result ke saath reason bhi padhiye. Number sahi aur reason galat ho to agle chart mein galti hogi.
%answers
""")
PL=["Rising degree ¦ Lagna degree"]
def tbl(rows_e,rows_h):return "\n".join(f"{a} ¦ {c}" if a!=c else a for a,c in zip(rows_e,rows_h))
pe=["Rising degree","Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"];ph=["Lagna degree","Surya","Chandra","Mangal","Budh","Guru","Shukra","Shani","Rahu","Ketu"]
add("20","""
@ch 20 | Blank forms | Copy these pages as often as you need them. ¦ @ch 20 | Blank forms | In pages ko jitni baar chahiye, copy kijiye.
%sheets
%sheet form |  |  | All stars of one person ¦ %sheet form |  |  | Ek insaan ke saare stars
Name: ______________________ Date, time and place of birth: ______________________ ¦ Naam: ______________________ Birth date, time aur place: ______________________
%emptychart
| Planet{17} | Place{20} | Nakshatra{21} | Pada{9} | Star lord{14} | Tara | ¦ | Planet{17} | Jagah{20} | Nakshatra{21} | Pada{9} | Star lord{14} | Tara |
"""+tbl([f"| {x} | | | | | |" for x in pe],[f"| {x} | | | | | |" for x in ph])+"""
%sheet form |  |  | Tara table for one birth star ¦ %sheet form |  |  | Ek birth star ki tara table
Birth star: ______________________
| Tara{26} | First round | Second round | Third round | ¦ | Tara{26} | Pehla round | Doosra round | Teesra round |
"""+"\n".join(f"| {i+1}. {x} | | | |" for i,x in enumerate(["Birth","Wealth","Trouble","Comfort","Obstacle","Success","Harm","Friend","Best friend"]))+"""

| Special star{44} | Nakshatra | ¦ | Special star{44} | Nakshatra |
| 10, work | | ¦ | 10, kaam | |
| 16, partners and groups | | ¦ | 16, partner aur group | |
| 18, the whole community | | ¦ | 18, poori community | |
| 19, travel and new places | | ¦ | 19, travel aur nayi jagah | |
| 23, losses and quarrels | | ¦ | 23, loss aur jhagda | |
| 25, mind and worry | | ¦ | 25, mind aur chinta | |
%sheet form |  |  | The chain of the house lords ¦ %sheet form |  |  | House lords ki chain
Name: ______________________ Question: ______________________ ¦ Naam: ______________________ Question: ______________________
| House{9} | Lord{15} | Its nakshatra | Star lord{15} | House of the star lord{16} | My line | ¦ | House{9} | Lord{15} | Uska nakshatra | Star lord{15} | Star lord ka house{16} | Meri line |
"""+"\n".join(f"| {i} | | | | | |" for i in range(1,13))+"""
%sheet form |  |  | Weighing sheet ¦ %sheet form |  |  | Weighing sheet
Name: ______________________ Question: ______________________ ¦ Naam: ______________________ Question: ______________________
| The chart has this{34} | It means{46} | Points | ¦ | Chart mein yeh hai{34} | Iska matlab{46} | Points |
"""+"| | | |\n"*12+"""
**Support:** ______ **Pressure:** ______
**My answer in two sentences:** ¦ **Do sentences mein mera answer:**
%blank 3
%sheet form |  |  | Matching by stars ¦ %sheet form |  |  | Stars se matching
Bride: ______________________ Groom: ______________________ Date: ______________
| Check{30} | Bride{22} | Groom{22} | Points | ¦ | Check{30} | Bride{22} | Groom{22} | Points |
| Nakshatra and pada | | | | ¦ | Nakshatra aur pada | | | |
| Tara count, 3 points | | | | ¦ | Tara ki ginti, 3 points | | | |
| Yoni, 4 points | | | |
| Gana, 6 points | | | |
| Nadi, 8 points | | | |
| Rajju | | | |
| Vedha | | | |
| **Sum, 21 points** | | | | ¦ | **Total, 21 points** | | | |
**What helps this couple, and what needs patience?** ¦ **Is couple ko kya help karta hai, aur kahan patience chahiye?**
%blank 5
%sheet form |  |  | Balance of the first dasha ¦ %sheet form |  |  | Pehli dasha ka balance
| Step{46} | Calculation | ¦ | Step{46} | Hisaab |
| Degrees of the Moon from the start of Aries | | ¦ | Aries ki shuruaat se Chandra ke degrees | |
| Star, pada and star lord | | ¦ | Star, pada aur star lord | |
| Part of the star that is left | | ¦ | Star ka kitna part bacha hai | |
| Balance in years and months | | ¦ | Balance, saal aur mahine mein | |

| Dasha | Starts at age | Star of its lord | Tara | ¦ | Dasha | Kis age par shuru | Uske lord ka star | Tara |
"""+"| | | | |\n"*9+"""%sheet form |  |  | Choosing a day ¦ %sheet form |  |  | Day chunna
Work: ______________________ Birth star of the person: ______________________ ¦ Kaam: ______________________ Insaan ka birth star: ______________________
| Question{34} | Date A | Date B | Date C | ¦ | Question{34} | Date A | Date B | Date C |
| Star of the day, with its time | | | | ¦ | Day ka star aur uska time | | | |
| Kind of the star | | | | ¦ | Star ka type | | | |
| Is it in the list for this work? | | | | ¦ | Kya is kaam ki list mein hai? | | | |
| Tara for the person | | | | ¦ | Insaan ke liye tara | | | |
| Growing or shrinking Moon | | | | ¦ | Chandra badh raha hai ya ghat raha hai | | | |
| My choice | | | | ¦ | Meri choice | | | |
**Reason:** ¦ **Reason:**
%blank 3
""")
for k,t in F.items():
    for i,d in enumerate(("en-practice","hi-practice")):
        o=[]
        for l in t.split("\n"):
            p=l.split(" ¦ ");o.append(p[i] if len(p)==2 else l)
            assert len(p)<3,l
        open(f"{ROOT}/{d}/{k}.txt","w").write("\n".join(o)+"\n")
print(len(F),"files, sheets:",sum(t.count("\n%sheet ") for t in F.values()))
