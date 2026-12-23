"""Writes the 27 nakshatra chapters (08.txt to 34.txt) of both editions from src/stars/NN.txt and src/facts.py.
English and Hinglish come from the same line of the same file, so both editions always have the same conditions, points and sources.
Usage: python3 src/gen.py"""
import re,json,os
from facts import *
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H)
SPELL={k:v for k,v in json.load(open(os.path.join(ROOT,"../kit/style-hi.json")))["spelling"].items() if k!=v.lower()}
def clean_hi(s):
    def f(m):
        w=m.group(0);v=SPELL.get(w.lower());return w if not v else v[0].upper()+v[1:] if w[0].isupper() else v
    return re.sub(r"[A-Za-z]+",f,s)
FIRST=8                                       # chapter number of Ashwini
T=lambda hi,e,h:h if hi else e
the=lambda p:"the "+p if p in("Sun","Moon") else p
def load(i):
    d={}
    for l in open(f"{H}/stars/{i+1:02d}.txt",encoding="utf8"):
        l=l.rstrip("\n")
        if l: k,v=l.split(" ",1);d[k]=v if k=="R" else v.split(" || ")
    return d
def person(s):   # an English cell that starts with a small letter continues "The person"
    s=s.strip();return "The person "+s if s[0].islower() else s
NEG=re.compile(r"\b(less|distance|lost?|loses?|losses|limit|strain|unhappy|sad|sorrow|trouble|troubles|struggles?|hard road|tight|lean|poor|anxious|irrita\w+|temper|conceit\w*|stubborn\w*|adverse|quarrels?|envy|low moods|delays?|breaks|restless|harsh|crooked|tempted|jealous\w*|unsteady|apart|betray\w*|let down|debts?|against expectation|opponents|enemies|careful|must|should|needs?|has to|have to|protect the|hurdles|unpopular|late|difficult\w*|worr\w+|fears?|pressure|suffer\w*|lonel\w+|divided|never satisfied|distrust\w*|disturb\w*|confus\w*|expects|spends|hard (start|childhood|early life|youth)|mistakes|show off|shows off|low without|dissatisfied|forgets|differs|turns hard|hurt|harm|hard to|unseen|wastes|without much|misled|postpones|ruthless|shrewd|low confidence|pleasure|below the level|hardness|unsettled|loss|thinks only|crafty|criticised|marry twice|drives hard|drifting|argues|holds back|strong desire|are needed|is needed|changes sides|heat|gambling|leans on|away from|hardship|obstacles?|pretence|alone|tires|wander\w*|self-interest|speculation|revenge)\b",re.I)
POS=re.compile(r"\b(rich|wealth\w*|happy|happiness|success\w*|succeeds?|learned|intelligent|renowned|famous|fame|respected|honou?r\w*|high|brave|generous|kind|good|gains?|prosper\w*|comfort\w*|support\w*|leader\w*|talent\w*|skill\w*|expert|devout|religious|loves|lucky|fortunate|fortune|property|earns|clever|capable|popular|authority|wins?|well|fit|likely|influential|attractive|calm|peaceful|philosoph\w*|truthful|strong|stability|golden|joy|scien\w+|research|doctor|medicine|medical|physician|government|known|sweet\w*|useful|healthy|blessings?|favour\w*|adviser|writer|art|arts|music|teacher|wise|loyal|firm|defeats|free of|for the better|grows|patient|pure heart|praised|master|teaches|progresses|holds power|speaks softly|finishes|dutiful|self-made|dignified|fearless|best|bright|enterprising)\b",re.I)
QUIET=re.compile(r"\b(quiet result|nothing special|ordinary|mixed)\b",re.I)
FIX=json.load(open(H+"/tones.json")) if os.path.exists(H+"/tones.json") else {}
def tone(i,k,s):
    if f"{i+1}.{k}" in FIX: return FIX[f"{i+1}.{k}"]
    if QUIET.search(s): return "~"
    if re.search(r"free of worry|clean and careful|^The person defeats opponents|and defeats opponents",s): return "+"
    n,p=bool(NEG.search(s)),bool(POS.search(s));return "~" if n and p else "-" if n else "+"
JK=lambda i:f"Jyotish Kaumudi 1.{PAGE[i]}"
def code(i,en):
    N=NAK[i];at=lambda p,q:f"{p}@{N}"+(f" pada {q}" if q else "")
    m=re.match(r"(\w+) with (?:the )?(\w+)(?: and (\w+))? in (?:pada (\d)|"+N+")$",en)
    if m: return f"{at(m[1],m[4])} & "+"+".join([m[1],m[2]]+([m[3]] if m[3] else []))
    m=re.match(r"(\w+) in pada (\d) with (?:the aspect of (?:the )?(\w+)|a (benefic) aspect)$",en)
    if m: return f"{at(m[1],m[2])} & {m[3] or m[4]}>{m[1]}"
    m=re.match(r"(\w+) in pada (\d) with the (?:rising sign in "+N+"|same star rising)$",en)
    if m: return f"{at(m[1],m[2])} & Lagna@{N}"
    if en.startswith("Venus with a clean Moon"): return f"Venus@{N} & Venus+Moon & !malefic>Venus"
    m=re.match(r"(\w+) anywhere in "+N+"$",en)
    if m: return at(m[1],0)
    m=re.match(r"(\w+) in pada (\d)(?: of "+N+")?$",en)
    if m: return at(m[1],m[2])
    if "first three padas" in en: return f"Moon@{N} pada 1,2,3"
    return None
def deg(m): return f"{m//60}°{m%60:02d}′"      # minutes of arc
RS=[l.split("|") for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"star_remedies.txt"),encoding="utf8").read().strip().split("\n")]   # gift of the old text, gift of today, both again in Hinglish, tree
def chapter(i,hi):
    N=NAK[i];d=load(i);o=[];w=o.append;g=lambda k:d[k][hi];ch=FIRST+i;slug=N.lower().replace(" ","-");L=LORD[i%9];P=HI if hi else {p:p for p in PL}
    pl=lambda p:P[p] if hi else the(p)
    st=i*800;s0=st//1800;s1=(st+799)//1800
    if i==18:                                 # volume 2 begins with nakshatra 19
        w(T(hi,"@volume 2 | Nakshatras 19 to 27, time and full readings | From the chapter on Mula to the final test. Study Volume 1 first.","@volume 2 | Nakshatras 19 se 27, time aur full readings | Mula ke chapter se final test tak. Pehle Volume 1 padhiye."));w(T(hi,"@sec Contents","@sec Contents"));w("%toc")
    if i in LEVEL: w(LEVEL[i][hi])
    w(f"@ch {ch} | {N} | {g('T')}")
    w(f"%star {i+1}")
    t=T(hi,"The story","Story");w("## "+t);w(g("S1"));w(g("S2"))
    w(T(hi,"## The symbol and the nature","## Symbol aur nature"));w(g("Sym"))
    w(person(g("Nat")) if not hi else g("Nat"))
    w("^ "+JK(i))
    it=lambda k:"; ".join((person(x) if not hi else x.strip()) for x in g(k).split(";"))
    w(T(hi,f"%vs The gifts of {N} :: {it('G')} || What needs care :: {it('C')}",f"%vs {N} ke gifts :: {it('G')} || Kahan dhyan chahiye :: {it('C')}"))
    w("===");w(T(hi,"## The four padas","## 4 pada"))
    w(f"%padas {i+1}")
    rows=[]
    for q in range(4):
        a=st+q*200;nav=(i*4+q)%12;sg=a//1800;lo=RULER[nav]
        ex=[p for p,x in dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6).items() if x==nav];de=[p for p,x in dict(Sun=6,Moon=7,Mars=3,Mercury=11,Jupiter=9,Venus=5,Saturn=0).items() if x==nav]
        gain=[lo]+[p for p in ex if p!=lo]
        rows.append(f"| {q+1} | {SIGN[sg]} {deg(a-sg*1800)} "+T(hi,"to","se")+f" {deg(a+200-sg*1800)} | {SIGN[nav]}{' **(vargottama)**' if nav==sg else ''} | {P[lo]} | {LETTER[i].split()[q]} | {', '.join(P[p] for p in gain)} | {', '.join(P[p] for p in de) or T(hi,'None','Koi nahi')} |")
    w(T(hi,"| Pada{7} | From and to{21} | Navamsha{20} | Lord | Letter{9} | Gains here | Needs support |","| Pada{7} | Kahan se kahan tak{21} | Navamsha{20} | Lord | Letter{9} | Yahan strong | Support chahiye |"));o.extend(rows)
    vg=[q+1 for q in range(4) if (i*4+q)%12==(st+q*200)//1800]
    w(T(hi,"A planet in pada "+str(vg[0])+" is [[vargottama|in the same sign in the birth chart and in the Navamsha]], so its meaning becomes firm." if vg else f"No pada of {N} is vargottama. Judge each pada by its lord, because the lord decides which side of the star is active.",
            "Pada "+str(vg[0])+" ka planet [[vargottama|birth chart aur Navamsha mein same sign wala]] hota hai, isliye uska matlab firm hota hai." if vg else f"{N} ka koi pada vargottama nahi hai. Har pada ko uske lord se judge kijiye, kyunki lord decide karta hai ki star ki kaun si side active hai."))
    # ---- condition lists
    w("===");w(T(hi,f"## When {N} is active in a chart",f"## Jab {N} chart mein active ho"))
    w(T(hi,f"%list {slug} | The birth star, the rising degree and the house lords",f"%list {slug} | Birth star, Lagna ka degree aur house lords"))
    mp="Modern practice"
    def line(k,c,mean,src,t,n): w(f"!{k} {c} :: {mean} ^ {src} ={t}{n}")
    line("if",f"{{Lagna@{N}}}",g("cLa"),mp,"+",2)
    for k,h,tt in(("c10",10,"+"),("c7",7,"~"),("c2",2,"~")): line("if",f"{{L{h}@{N}}}",g(k),mp,FIX.get(f"{i+1}.{k}",tt),2)
    line("if",f"{{Moon@{N} & dasha={L}}}"+T(hi,f" The Moon is in {N}, and the dasha of its lord, {the(L)}, is running",f" Chandra {N} mein hai aur uske lord {P[L]} ki dasha chal rahi hai"),g("cDa"),mp,"~",1)
    w(T(hi,"### Special combinations","### Special combinations"));w(f"%list {slug}-combos")
    line("combo",f"{{Moon@{N} & {L}=strong}}",g("cSt"),mp,"+",3);line("combo",f"{{Moon@{N} & {L}=weak}}",g("cWk"),mp,"-",3)
    line("combo",f"{{Moon@{N} & Moon+benefic or Moon@{N} & benefic>Moon}}"+T(hi,f" The Moon is in {N}, and a benefic is with it or looks at it",f" Chandra {N} mein hai, aur ek benefic planet uske saath hai ya use dekhta hai"),g("cBe"),mp,"+",3)
    line("combo",f"{{Moon@{N} & Moon+malefic or Moon@{N} & malefic>Moon}}"+T(hi,f" The Moon is in {N}, and a malefic is with it or looks at it",f" Chandra {N} mein hai, aur ek malefic planet uske saath hai ya use dekhta hai"),g("cMa"),mp,"-",3)
    extra={}
    for k in("X1","X2","X3","X4"):
        if k not in d: continue
        en,me,hc,mh=d[k];c=code(i,en);mean=mh if hi else me;t=tone(i,k,me)
        if c and "&" not in c and re.search(r" pada \d$",c): extra[c]=(mean,t);continue
        kind_="combo" if c and "&" in c else "if"
        if kind_=="if" and c: extra["if:"+c]=(mean,t);continue
        if not c: extra["if:"]=(hc if hi else en,mean,t);continue
        line("combo",f"{{{c}}}",mean,JK(i),t,4)
    # ---- the nine planets in the four padas
    w(T(hi,f"## The nine planets in the padas of {N}",f"## {N} ke padas mein 9 planets"))
    w(f"%list {slug}-padas")
    for k,v in extra.items():
        if k=="if:": w(f"!if {v[0]} :: {v[1]} ^ {JK(i)} ={v[2]}2")
        elif k.startswith("if:"): line("if","{"+k[3:]+"}",v[0],JK(i),v[1],2)
    for a,p in AB.items():
        for q in range(4):
            k=a+str(q+1);c=f"{p}@{N} pada {q+1}"
            if k in d:
                en=person(d[k][0]);mean=(d[k][1] if hi else en);t=tone(i,k,en);src=JK(i);n=1
            else:
                t,mean=grid(p,RULER[(i*4+q)%12],hi);src=mp;n=1
            if c in extra: mean+=" "+extra[c][0];n=2
            line("if","{"+c+"}"+T(hi,f" {'The '+p if p in('Sun','Moon') else p} is in pada {q+1}",f" {P[p]} pada {q+1} mein hai"),mean,src,t,n)
    # ---- aspects
    asp=[k for k in d if "<" in k]
    if asp:
        w("===");w(T(hi,f"## When another planet looks at a planet in {N}",f"## Jab doosra planet {N} ke planet ko dekhe"))
        w(f"%list {slug}-aspects")
        for k in asp:
            a,b=(AB[x] for x in k.split("<"));en=person(d[k][0]);line("combo",f"{{{a}@{N} & {b}>{a}}}"+T(hi,f" {'The '+b if b in('Sun','Moon') else b} looks at {the(a)} in {N}",f" {P[b]} {N} ke {P[a]} ko dekhta hai"),d[k][1] if hi else en,JK(i),tone(i,k,en),2)
    elif "R" in d:
        r=[int(x)-1 for x in d["R"].split(",")];a=T(hi," and "," aur ").join(f"{NAK[x]} {{p{FIRST+x}}}" for x in r)
        w("!tip "+T(hi,f"Jyotish Kaumudi gives planets in {N} nearly the same aspect results as in {a}. Use the aspect lines there, and change them by the nature of {N}.",f"Jyotish Kaumudi mein {N} ke planets par nazar ke result lagbhag wahi hain jo {a} mein hain. Wahan ki nazar wali lines use kijiye, aur unhe {N} ki nature se badaliye."))
    # ---- use in life
    w(T(hi,f"## Using {N} in life",f"## Life mein {N} ka use"))
    w(T(hi,f"%cards 2 || {{b}}Work that fits :: These fields fit the star: {g('W')}. || {{g}}Good use of this day :: When the Moon passes through {N}, these are suitable: {g('D')}.",f"%cards 2 || {{b}}Kaun sa kaam fit hai :: Yeh fields is star ke liye achhe hain: {g('W')}. || {{g}}Is din ka achha use :: Jab Chandra {N} mein ho, tab yeh kaam achhe hain: {g('D')}."))
    w(T(hi,f"## The four remedies of {N}",f"## {N} ki 4 remedies"))
    low=lambda s:s[0].lower()+s[1:]
    dn=DEITY[i][1 if hi else 0].split(", ")[0]
    w(f"!rem prayer-{slug} | "+T(hi,f"{N} is the birth star, the 10th star for work or the 25th star for the mind, or it holds the lord of the house in question :: Say \"{MANTRA[i]}\" 9 times in the morning. ~w This is the prayer of {dn}, and it gives the day one quiet point. ~d Say it for 27 days. ~! Any prayer of your own faith is just as good. ^ Hora Ratnam 2.187",
        f"{N} birth star hai, kaam ka 10th star ya mind ka 25th star hai, ya question ke house ka lord isme baitha hai :: Subah \"{MANTRA[i]}\" 9 baar boliye. ~w Yeh {dn} ki prayer hai, aur yeh din ko ek shaant point deti hai. ~d 27 days tak boliye. ~! Aapke apne faith ki koi bhi prayer utni hi achhi hai. ^ Hora Ratnam 2.187"))
    w(f"!rem gift-{slug} | "+T(hi,f"The lord of the house in question sits in {N} and is weak, or it needs support :: {RS[i][1]} ~w The old text names this gift for {N}: {low(RS[i][0])}. ~d Give it once, on the day when the Moon is in {N}. ^ Mahabharata 13.64",
        f"Question ke house ka lord {N} mein hai aur weak hai, ya use support chahiye :: {RS[i][3]} ~w Purane text mein {N} ka gift yeh hai: {low(RS[i][2])}. ~d Jis din Chandra {N} mein ho, us din ek baar dijiye. ^ Mahabharata 13.64"))
    w(f"!rem service-{slug} | "+T(hi,f"{N} is the birth star, and {the(L)} is weak or the person feels alone :: {g('A')} ~w The service uses the good side of {N} for another person. ^ Modern practice",
        f"{N} birth star hai, aur {P[L]} weak hai ya insaan akela feel karta hai :: {g('A')} ~w Yeh service {N} ki achhi side ko doosre insaan ke liye use karti hai. ^ Modern practice"))
    w(f"!rem tree-{slug} | "+T(hi,f"{N} is the birth star, and nothing in the chart needs repair :: Plant {RS[i][4]}, or water a tree that is already there. ~w It is a thank you to the birth star. ~! Any healthy tree of your region is just as good. ^ Common tradition",
        f"{N} birth star hai, aur chart mein kuch repair nahi karna hai :: Ek {RS[i][5]} ka ped lagaiye, ya jo ped pehle se hai use paani dijiye. ~w Yeh birth star ko thank you hai. ~! Aapke region ka koi bhi healthy ped utna hi achha hai. ^ Common tradition"))
    # ---- quiz: one question from the story, three from the facts
    qa=[g("Q").split(" :: ")]
    q=(i%4);nav=(i*4+q)%12
    qa.append((T(hi,f"Which planet is the lord of {N}, and which dasha runs at birth when the Moon is here?",f"{N} ka lord kaun hai, aur Chandra yahan ho to birth par kaun si dasha chalti hai?"),T(hi,f"The lord is {the(L)}, so the dasha of {the(L)} runs at birth.",f"Lord {P[L]} hai, isliye birth par {P[L]} ki dasha chalti hai.")))
    qa.append((T(hi,f"In which Navamsha sign does pada {q+1} of {N} fall, and who is its lord?",f"{N} ka pada {q+1} kaun se Navamsha sign mein aata hai, aur uska lord kaun hai?"),T(hi,f"It falls in {SIGN[nav]}, and the lord is {the(RULER[nav])}.",f"Yeh {SIGN[nav]} mein aata hai, aur uska lord {P[RULER[nav]]} hai.")))
    for a,b in qa: w(f"?? {a} :: {b}")
    # ---- worked weighing
    pn=PEOPLE.get(N)
    if pn:
        nm=pn[0].capitalize();w(T(hi,f"## One worked weighing: {nm}",f"## Ek poora weighing: {nm}"))
        w(T(hi,f"%kundli s=215 chart={pn[0]} || {nm} is a made-up person with the Moon in pada {pn[1]} of {N}. The birth star is {N}, and the star lord is {the(L)}. // The table holds every line of this chapter that is true for the chart. Each line has its points, and the five steps of {{p7}} give the answer.",
                f"%kundli s=215 chart={pn[0]} || {nm} ek made-up insaan hai, jiska Chandra {N} ke pada {pn[1]} mein hai. Birth star {N} hai, aur star lord {P[L]} hai. // Table mein is chapter ki har woh line hai jo is chart mein sach hai. Har line ke points likhe hain, aur {{p7}} ke 5 steps se answer milta hai."))
        w(f"%reading chart={pn[0]} list={slug},{slug}-combos,{slug}-padas"+(f",{slug}-aspects" if asp else ""))
    w("!example "+T(hi,f"**Words for the client:** \"{g('Y')}\"",f"**Client se yeh kahiye:** \"{g('Y')}\""))
    for x in star_end(i,hi,d,slug): w(x)
    t="\n".join(o)+"\n"
    return re.sub(r"[^\n]+",lambda m:m[0] if m[0].startswith(("%kundli","%reading","%list","@level")) else clean_line(m[0]),t) if hi else t
MIS={}
for l in open(H+"/star_mistakes.txt",encoding="utf8"):
    if l[0].isdigit(): n,r=l.rstrip("\n").split(" ",1);MIS.setdefault(int(n),[]).append(r.split(" || "))
def star_end(i,hi,d,slug):
    """Combined results, common mistakes and points to remember of one star, made from the lines of the star, so they always agree with the lists above them."""
    N=NAK[i];L=LORD[i%9];P=HI[L] if hi else the(L);g=lambda k:d[k][hi];o=[];mp=" ^ Modern practice"
    its=lambda k,n:" ".join((person(x) if not hi else x.strip()) for x in g(k).split(";")[:n])
    tog=lambda e,h:o.append("!together "+(h if hi else e)+mp)
    tog(f"The star lord, {P}, is strong, and a benefic is with the Moon or looks at it :: Support is much bigger, so the gifts are easy to see. {its('G',2)} {g('cSt')}",
        f"Star lord {P} strong hai, aur ek benefic Chandra ke saath hai ya use dekhta hai :: Support bahut bada hai, isliye gifts aasani se dikhte hain. {its('G',2)} {g('cSt')}")
    tog(f"The star lord, {P}, is weak, and a malefic is with the Moon or looks at it :: Pressure is much bigger, so the care side comes first. {its('C',2)} Begin with a small service. {g('A')}",
        f"Star lord {P} weak hai, aur ek malefic Chandra ke saath hai ya use dekhta hai :: Pressure bahut bada hai, isliye care side pehle aati hai. {its('C',2)} Ek chhoti service se shuru kijiye. {g('A')}")
    tog(f"The star lord, {P}, is strong, but a malefic is with the Moon or looks at it :: Both are equal and both are true. {g('cSt')} The hard side appears under pressure. {g('cMa')}",
        f"Star lord {P} strong hai, par ek malefic Chandra ke saath hai ya use dekhta hai :: Dono barabar hain aur dono sach hain. {g('cSt')} Pressure mein mushkil side dikhti hai. {g('cMa')}")
    tog(f"The star lord, {P}, is weak, but a benefic is with the Moon or looks at it :: Both are equal and both are true. {g('cWk')} Help is present at the same time. {g('cBe')}",
        f"Star lord {P} weak hai, par ek benefic Chandra ke saath hai ya use dekhta hai :: Dono barabar hain aur dono sach hain. {g('cWk')} Saath mein help bhi present hai. {g('cBe')}")
    neg=[(q,d[f"Mo{q}"]) for q in range(1,5) if f"Mo{q}" in d and tone(i,f"Mo{q}",person(d[f"Mo{q}"][0]))=="-"]
    if neg:
        q,x=neg[0];m=x[1] if hi else person(x[0])
        tog(f"The Moon is in pada {q}, and the star lord, {P}, is strong :: The pada line has 1 point and the strong lord has 3, so the support stays bigger. {g('cSt')} The pada adds one task. {m}",
            f"Chandra pada {q} mein hai, aur star lord {P} strong hai :: Pada line ka 1 point hai aur strong lord ke 3, isliye support bada rehta hai. {g('cSt')} Pada ek task jodta hai. {m}")
    tog(f"The lord of house 10 is in {N}, but the birth star is {N} too and its lord is weak :: The field suits the person, and the start is slow. {g('c10')} {g('cWk')}",
        f"House 10 ka lord {N} mein hai, par birth star bhi {N} hai aur uska lord weak hai :: Field suit karti hai, aur shuruaat slow hai. {g('c10')} {g('cWk')}")
    tog(f"The dasha of {P} runs, and {P} is weak in the chart :: The theme of the star becomes active, and its results need more time. {g('cDa')} Plan small steps and give no big promise.",
        f"{P} ki dasha chal rahi hai, aur chart mein {P} weak hai :: Star ki theme active hoti hai, aur results ko zyada time chahiye. {g('cDa')} Chhote steps plan kijiye aur bada promise mat kijiye.")
    for m in MIS[i+1]: o.append("!mistake "+m[hi])
    st=i*800;s0=st//1800;s1=(st+799)//1800;nav=[(i*4+q)%12 for q in range(4)];vg=[q+1 for q in range(4) if nav[q]==(st+q*200)//1800]
    pt=lambda e,h:o.append("!point "+(h if hi else e));sg=SIGN[s0]
    where=(f"{N} lies in {sg}" if s0==s1 else f"{N} begins in {sg} and ends in {SIGN[s1]}") if not hi else (f"{N} {sg} mein hai" if s0==s1 else f"{N} {sg} mein shuru hota hai aur {SIGN[s1]} mein khatam")
    pt(f"{where}. Its lord is {P}, so a person who is born here begins life in the dasha of {P}.",f"{where}{'.' if s0==s1 else ' hota hai.'} Iska lord {P} hai, isliye yahan born insaan ki life {P} ki dasha se shuru hoti hai.")
    pt(g("T"),g("T"))
    nl=[SIGN[x] for x in nav]
    pt(f"The four padas fall in the Navamsha signs {', '.join(nl[:3])} and {nl[3]}."+(f" Pada {vg[0]} is vargottama and firm." if vg else " None of them is vargottama."),
       f"4 padas Navamsha ke signs {', '.join(nl[:3])} aur {nl[3]} mein aate hain."+(f" Pada {vg[0]} vargottama hai aur firm hai." if vg else " Inme se koi vargottama nahi hai."))
    pt(f"The strength of {P} decides how easily the gifts of {N} come out.",f"{P} ki strength decide karti hai ki {N} ke gifts kitni aasani se bahar aate hain.")
    pt(f"Good words for the client are these: \"{g('Y')}\"",f"Client ke liye achhe words yeh hain: \"{g('Y')}\"")
    return o
def clean_line(l):  # the codes in braces and the sources stay as they are
    return "".join(x if x.startswith("{") else clean_hi(x) for x in re.split(r"(\{[^}]*\})",l))
LEVEL={0:("@level 2 | Nakshatras 1 to 9 | From the quick start of Ashwini to the deep water of Ashlesha. | tell the story, symbol and nature of each of these nine nakshatras; read all nine planets in their padas; weigh a chart whose Moon is in one of them; suggest safe prayer and service",
          "@level 2 | Nakshatra 1 se 9 | Ashwini ki fast shuruaat se Ashlesha ke deep paani tak. | in 9 nakshatras ki story, symbol aur nature batana; inke padas mein 9 planets padhna; jis chart ka Chandra inme ho use weigh karna; safe prayer aur service batana"),
       9:("@level 3 | Nakshatras 10 to 18 | From the throne of Magha to the responsibility of Jyeshtha. | tell the story, symbol and nature of each of these nine nakshatras; read all nine planets in their padas; weigh a chart whose Moon is in one of them; suggest safe prayer and service",
          "@level 3 | Nakshatra 10 se 18 | Magha ke throne se Jyeshtha ki responsibility tak. | in 9 nakshatras ki story, symbol aur nature batana; inke padas mein 9 planets padhna; jis chart ka Chandra inme ho use weigh karna; safe prayer aur service batana"),
       18:("@level 4 | Nakshatras 19 to 27 | From the roots of Mula to the safe arrival of Revati. | tell the story, symbol and nature of each of these nine nakshatras; read all nine planets in their padas; weigh a chart whose Moon is in one of them; suggest safe prayer and service",
          "@level 4 | Nakshatra 19 se 27 | Mula ki roots se Revati ki safe journey tak. | in 9 nakshatras ki story, symbol aur nature batana; inke padas mein 9 planets padhna; jis chart ka Chandra inme ho use weigh karna; safe prayer aur service batana")}
PEOPLE=json.load(open(H+"/star_people.json")) if os.path.exists(H+"/star_people.json") else {}
if __name__=="__main__":
    n=0;tn={"+":0,"-":0,"~":0}
    for i in range(27):
        for hi,f in((0,"en"),(1,"hi")):
            t=chapter(i,hi);open(f"{ROOT}/{f}/{FIRST+i:02d}.txt","w",encoding="utf8").write(t)
            if not hi:
                for m in re.finditer(r"=([+\-~])\d$",t,re.M): tn[m[1]]+=1;n+=1
    json.dump(dict(nak=NAK,lord=LORD,count=COUNT,kind=[kind(i) for i in range(27)],gana=GANA,yoni=YONI,nadi=[NADI[i%6] for i in range(27)],face=[face(i) for i in range(27)],letter=LETTER,bright=BRIGHT,deity=DEITY,symbol=SYMBOL,power=POWER,mantra=MANTRA,service=[load(i)["A"] for i in range(27)]),open(ROOT+"/stars.json","w"),ensure_ascii=False)
    print(n,"condition lines in each language",tn)
# cards of the quick notes, printed by %qcards
def cards(hi):
    o=[]
    for i in range(27):
        d=load(i);g=lambda k:d[k][hi];c=clean_hi if hi else (lambda s:s)
        li=lambda k,n:" ".join(c(person(x) if not hi else x.strip()) for x in g(k).split(";")[:n])
        o.append({"gift":li("G",1),"care":li("C",1),"good":c(g("cBe")),"hard":c(g("cMa")),"work":c(g("c10")),"mate":c(g("c7")),"money":c(g("c2")),"time":c(g("cDa")),"say":c(g("Y")),"do":c(g("A"))})
    return o
json.dump({"en":cards(0),"hi":cards(1)},open(os.path.join(ROOT,"cards.json"),"w"),ensure_ascii=False,indent=0)
