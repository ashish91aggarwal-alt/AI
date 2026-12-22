"""Writes ch/40.txt, the ready reference. Durations, lordships and nakshatra tables are computed. Usage: python3 ref.py"""
Y=dict(Ketu=7,Shukra=20,Surya=6,Chandra=10,Mangal=7,Rahu=18,Guru=16,Shani=19,Budh=17)
O=list(Y);C=dict(Ketu="#7b6248",Shukra="#b0588a",Surya="#c0701a",Chandra="#5a6a8f",Mangal="#a5331b",Rahu="#55486a",Guru="#a07a14",Shani="#22379a",Budh="#2f6b4f")
TH=dict(Ketu="Chhodna, khoj, andar dekhna",Shukra="Rishta, sukh, kala, gaadi",Surya="Izzat, pad, pita",Chandra="Mann, maa, ghar badalna",Mangal="Himmat, zameen, bhai",Rahu="Naya, videsh, uchhaal, bhram",Guru="Gyaan, bachche, salah, dhan",Shani="Mehnat, zimmedari, dheeraj",Budh="Vyapaar, padhai, likhna, baat")
KAAM=dict(Ketu="Roz 5 minute chup baithna",Shukra="Rishte aur bachat, dono ko samay",Surya="Pita aur boss se saaf, izzat wali baat",Chandra="Neend aur maa",Mangal="Kasrat; gusse mein faisla nahi",Rahu="Kaagaz do baar, phone kam",Guru="Kuch naya seekhna aur sikhana",Shani="Ek routine, chhota aur roz ka",Budh="Sab likhkar rakhna")
P={
"Surya":["Naya pad, izzat ka sawaal","Ghar aur mann mein roshni; maa pita","Josh, faisla; gusse par lagaam","Boss se uljhan; kaagaz saaf rakhiye","Badon ka aashirwad, tarakki","Mehnat zyada, tareef kam; pita ka dhyan","Hisaab, exam, sarkari kaagaz","Mann alag; sehat ki jaanch","Rishta, sajavat, chhota safar"],
"Chandra":["Ghar, maa, bhavna","Jaldi gussa; bhai, zameen","Bechaini, neend; phone kam","Bachche, guide, bachat","Akelapan, zimmedari; routine","Naye dost, padhai, chhota vyapaar","Dhyan, purani yaadein","Pyaar, kapde, ghar ki sajavat","Pita, pad, pehchaan"],
"Mangal":["Naya kaam, zameen, tez raftaar","Achanak mod; gaadi dheere","Sahi salah se jeet","Mehnat aur rukawat; sharir ka dhyan","Tark, bahas; likhkar bolna","Katna, chhodna; jaldbaazi nahi","Aakarshan, kharch","Pad, himmat ka inaam","Mann ko thandak, ghar"],
"Rahu":["Naya raasta, bada badlaav","Bhram mein roshni; guide milta hai","Do tarah ka dabaav; dheeraj","Network, online, vyapaar","Uchat mann; ruk kar sochna","Chamak, videsh, rishta; kharch","Izzat ka imtihaan; boss","Mann bhaari; neend pehle","Jaldbaazi; kaagaz jaanchiye"],
"Guru":["Gyaan, bachche, dhan ka beej","Dheere par pakka","Padhai, likhna, salah ka kaam","Aastha, yatra","Shaadi, sukh; mithaai kam","Izzat, sarkari sahara","Mann ki khushi, maa","Zameen, himmat ka kaam","Bade sapne; thag se savdhaan"],
"Shani":["Jad banana; sab dheere","Hisaab, naukri, hunar","Akelapan; purana chhodna","Mehnat ka phal, ghar, gaadi","Pita ya boss se doori; vinamrata","Mann bhaari; neend","Sharir ka dhyan, zameen","Achanak mod; shortcut nahi","Samajh, aashirwad, achha ant"],
"Budh":["Seekhna, vyapaar, dost","Dhyan bhatakna; khoj","Kala se kamai, rishta","Pehchaan, pad","Bhavuk faisle; likhkar sochna","Bahas; zubaan par lagaam","Online, naya idea; kaagaz","Bada guide, padhai poori","Pakka hisaab, dheere tarakki"],
"Ketu":["Ruk kar andar dekhna","Pyaar mein doori aur paas","Khud ki pehchaan; pita","Mann upar neeche","Achanak josh; chot se bachiye","Bhram; akele faisla nahi","Achha guide, shaanti","Mehnat, tyaag","Khoj ko likhna, padhana"],
"Shukra":["Sukh, rishta, gaadi","Pad aur pyaar ka santulan","Ghar, maa, kapde","Josh, zameen, jaldi pyaar","Chamak, videsh; kharch ki list","Shaadi, bachche, salah","Pakka rishta, ghar banana","Vyapaar, likhna, dosti","Mann alag; rishte ko samay"]}
def dur(y):
    m=round(y*12);return ((f"{m//12} saal " if m//12 else "")+(f"{m%12} mahine" if m%12 else "")).strip()
def dasha():
    o=[]
    for m in O[2:]+O[:2]:
        i=O.index(m);sq=O[i:]+O[:i];bar=";".join(f"{a}:{Y[m]*Y[a]/120:.2f}:-:{C[a]}" for a in sq)
        rows="\n".join(f"| {a} | {dur(Y[m]*Y[a]/120)} | {P[m][j]} |" for j,a in enumerate(sq))
        o.append(f"===\n### {m} mahadasha: {Y[m]} saal\n**Mausam:** {TH[m]}. **Is dauraan ek aadat:** {KAAM[m]}.\n%dasha {bar}\n| Antardasha | Kitni lambi | Kya ubharta hai |\n{rows}")
    return "\n".join(o)
LORD="Mangal Shukra Budh Chandra Surya Budh Shukra Mangal Guru Shani Shani Guru".split();R="Mesh Vrishabh Mithun Kark Simha Kanya Tula Vrishchik Dhanu Makar Kumbh Meen".split()
AB=dict(Surya="Su",Chandra="Mo",Mangal="Ma",Budh="Me",Guru="Ju",Shukra="Ve",Shani="Sa")
def matrix(): return "| Lagna | "+" | ".join(map(str,range(1,13)))+" |\n"+"\n".join(f"| {R[l]} | "+" | ".join(AB[LORD[(l+h)%12]] for h in range(12))+" |" for l in range(12))
NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",")
DEV="Ashwini,Mrigashira,Punarvasu,Pushya,Hasta,Swati,Anuradha,Shravana,Revati".split(",");MAN="Bharani,Rohini,Ardra,Purva Phalguni,Purva Ashadha,Purva Bhadrapada,Uttara Phalguni,Uttara Ashadha,Uttara Bhadrapada".split(",")
NADI="Adi Madhya Antya Antya Madhya Adi".split()
def signs(k):
    a,b=int(k*40/3//30),int(((k+1)*40/3-.001)//30);return R[a] if a==b else R[a]+", "+R[b]
def naks(a,b): return "| No. | Nakshatra | Rashi | Swami | Gan | Nadi |\n"+"\n".join(f"| {k+1} | {NAK[k]} | {signs(k)} | {O[k%9]} | {'Dev' if NAK[k] in DEV else 'Manushya' if NAK[k] in MAN else 'Rakshas'} | {NADI[k%6]} |" for k in range(a,b))
t=open("ref_tmpl.txt").read().replace("{{DASHA}}",dasha()).replace("{{MATRIX}}",matrix()).replace("{{NAK1}}",naks(0,14)).replace("{{NAK2}}",naks(14,27))
open("ch/40.txt","w").write(t)
