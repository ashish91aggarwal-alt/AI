"""Second language edition, line by line, so nothing is lost. The layout, charts, tables from master.js and book references are copied; people write only the words.
python3 translate.py todo <en folder> <hi folder> 5-7      print the lines that need words, as: chapter.line text
python3 translate.py apply <en folder> <hi folder> words.txt   read lines "5.12 text" (with or without the leading mark such as ## or !tip) and write the chapters
python3 translate.py check <en folder> <hi folder>         missing lines, and numbers that differ between the two editions
Words are kept in <hi folder>/words.json; a line that was translated once is used again everywhere."""
import sys,re,json,os,glob,subprocess
cmd,en,hi=sys.argv[1:4];W=hi+"/words.json";mem=json.load(open(W)) if os.path.exists(W) else {}
IF=re.compile(r"^(!(?:(?:if|combo|together) |rem [\w-]+ \| )(?:\{[^{}]+\} :: )?)(.*?)((?: ~[+~x] \{[^{}]+\})* \^ [^^]*?(?: =[+\-~]\d)?)$") # a condition line: the code, the words, and what is the same in every language (conditions in braces, source, points)
CODES=lambda s:sorted(re.findall(r"\{(?![psac]\d)[^{}]*[@>=+][^{}]*\}",s))
PRE=re.compile(r"^(%(?:kundli|aspect) [^|]*?(?:\|\| ?|$)|!rule .*? :: |%(?:cards \d \|\| |steps |flow |vs |facts )|%list [\w-]+ \|\|? |%sheet \w+ \| [^|]* \| [^|]* \| |!ask (?:[\w ]{1,20} \| )?|!\w+ |@can |@client [\w-]+ \| |%step \w+ \| |%pick |@ch \d+ \| |@level \d+ \| |@volume \d \| |@sec |##+ |>> |\?\? |- |\d+\. |\| )")
BOOK=r"Brihat Parashara Hora Shastra|Brihat Jataka|Brihat Samhita|Saravali|Phaladeepika|Uttara Kalamrita|Hora Ratnam|Jataka Parijata|Jataka Tatva|Bhavartha Ratnakara|Chamatkar Chintamani|Laghu Parashari|Deva Keralam|Prasna Marga|Kalaprakasika|Muhurta Chintamani|Matsya Purana|Jyotishsar|B\. V\. Raman, How to Judge a Horoscope|P\. V\. R\. Narasimha Rao, Lessons 2|A\. K\. Gour, Astrology of Professions|Phalit Rajendra|KP Reader|Saral Jyotish|Sarvartha Chintamani"
def src(s): # a reference with only book names, numbers and "and"
    s2=re.sub(BOOK,"",s);s2=re.sub(r"\b(and|to|Chapter|section [A-Z]|Common tradition|softened summary|p\.)","",s2)
    if re.search(r"[a-z]{2,}",s2):return None
    return re.sub(r"(\d) to (\d)",r"\1 se \2",s).replace(" and "," aur ").replace("softened summary","soft words mein summary").replace("Common tradition","Common tradition")
PL=dict(Sun="Surya",Moon="Chandra",Mars="Mangal",Mercury="Budh",Jupiter="Guru",Venus="Shukra",Saturn="Shani",Rahu="Rahu",Ketu="Ketu") # must match lang.js
SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
CELL={"Good":"Achha","Very good":"Bahut achha","Half":"Half","Yes":"Haan","No":"Nahi","Half, not counted":"Half, count nahi hoga","Weak point":"Weak point","Time":"Time","Birth chart":"Birth chart","Dasha":"Dasha","Transit":"Transit","Planet":"Planet","Sign":"Sign","House":"House","Lord":"Lord","Number":"Number","Step":"Step","Result":"Result","Vote 1":"Vote 1","Vote 2":"Vote 2","Vote 3":"Vote 3","Strong":"Strong","Middle":"Middle","Weak":"Weak","Confidence":"Confidence","Answer":"Answer"}
def cells(l): # a table row made only of names, numbers and the fixed result words
    r=[]
    for c in l.strip()[1:-1].split("|"):
        c=c.strip();k=c.strip("* .");star="**" if c.startswith("**") else ""
        if k in CELL:r.append(star+CELL[k]+star);continue
        t=re.sub(r"\b("+"|".join(PL)+r")\b",lambda m:PL[m[0]],c);t2=re.sub(r"\b("+"|".join([*PL.values(),*SG,"and","to","House","Sign","April","May","June","July","August","September","October","November","December","January","February","March"])+r")\b","",t)
        if re.search(r"[A-Za-z]{2,}",t2) or "[[" in c:return None
        r.append(re.sub(r"(\\w) to (\\w)",r"\\1 se \\2",t).replace(" and "," aur "))
    return "| "+" | ".join(r)+" |"
T=json.loads(subprocess.run(["node","-e",'const M=require("'+os.path.dirname(os.path.abspath(__file__))+'/master");const W=require("'+os.path.dirname(os.path.abspath(__file__))+'/lang");console.log(JSON.stringify([...["en","hi"].map(k=>{const m=M(k);return [m.SIGNWORD,m.HOUSE.map(x=>x.slice(0,2))]}),[W.en.body,W.hi.body]]))'],capture_output=True,text=True).stdout)
PW=dict(Sun="Raja: respect, confidence aur father",Moon="Rani: mind, maa aur shaanti",Mars="Commander: himmat, bhai aur strength",Mercury="Prince: dimaag, bolna aur trade",Jupiter="Wise minister: knowledge, bachche aur faith",Venus="Arts minister: love, comfort aur beauty",Saturn="Servant: mehnat, time aur sach",Rahu="Foreign guest: hunger aur nayi cheezein",Ketu="Monk: chhodna aur baareek detail")
BODY=dict(zip(T[2][0],T[2][1]))
FW={**{k:v for k,v in PL.items()},**BODY,"Head":"Sir","Fire":"Fire","Earth":"Earth","Air":"Air","Water":"Water","Movable":"Movable","Fixed":"Fixed","Dual":"Dual","No planet":"Koi planet nahi","Lord":"Lord","Element":"Element","Movement":"Movement","Body":"Body","Exalted here":"Exalted yahan","Debilitated here":"Debilitated yahan","Natural ruler":"Natural ruler","Group":"Group","Angle and trine":"Angle aur trine","No group":"Koi group nahi","Growth":"Growth","Angle":"Angle","Trine":"Trine","Difficult and growth":"Difficult aur growth","Difficult":"Difficult","Angle and growth":"Angle aur growth","right eye":"right eye","left eye":"left eye","Arms":"Arms","right ear":"right ear","left ear":"left ear","Face":"Face"}
REFS=[("Lord, exalted and debilitated:","Lord, exalted aur debilitated:"),("Rising sign and work: drawn from the lord and the element.","Lagna aur kaam: lord aur element se liya gaya."),("Subjects of the house:","House ke subjects:"),(", softened summary. Some lines are drawn from the natural rulers of the planet and the house.",", soft words mein summary. Kuch lines planet aur house ke natural rulers se li gayi hain."),("Moon sign:","Moon sign:"),("Natural ruler:","Natural ruler:"),("Body:","Body:")]
def auto(l):
    m=re.match(r"### House (\d+) in your chart$",l)
    if m:return f"### Aapke chart mein House {m[1]}"
    if l.startswith("%facts "):
        o=[]
        for p in l[7:].split("; "):
            k,_,v=p.partition(": ");v=[FW.get(x) for x in ([v] if v in FW else v.split(", "))]
            if k not in FW or None in v:break
            o.append(FW[k]+": "+", ".join(v))
        else:return "%facts "+"; ".join(o)
    if l.startswith("^ ") and any(a in l for a,_ in REFS):
        t=l[2:]
        for i,(a,b) in enumerate(REFS):t=t.replace(a,f"#{i}#")
        r=src(t)
        if r:
            for i,(a,b) in enumerate(REFS):r=r.replace(f"#{i}#",b)
            return "^ "+r
    m=re.match(r"\^ Drawn from (.*)$",l)
    if m and src(m[1]):return "^ "+src(m[1])+" se liya gaya"
    m=re.match(r"%sign (\d+) \| ",l)
    if m:return m[0]+T[1][0][int(m[1])-1]
    m=re.match(r"%house (\d+) \| ",l)
    if m:return m[0]+" | ".join(T[1][1][int(m[1])-1])
    m=re.match(r"%planet (\w+) \| ",l)
    if m:return m[0]+PL[m[1]]+("" if m[1] in("Rahu","Ketu") else f" ({m[1]})")+" | "+PW[m[1]]
    if l.startswith("%dasha "): # the words inside the coloured bar
        r=re.sub(r"\b("+"|".join(PL)+r")\b",lambda m:PL[m[0]],l)
        for a,b in [(r"\bRising sign\b","Lagna"),(r"\bsame all day\b","din bhar same"),(r"\bcan change\b","badal sakta hai"),(r"\b(\d+) hours\b",r"\1 ghante"),(r":to (\w{3} \d{4})\b",r":\1 tak")]:r=re.sub(a,b,r)
        return r
    l=l.rstrip("\n")
    if not l.strip() or re.match(r"^(===+|%(data|step \w+$|make|dashas|gochar|remedies|remedyset|clientguide|clientlist|list [\w-]+$|reading|listtop|housesum|guide|drill|sheets|answers|marks|tick|blank|toc|glossary|quizfrom|emptychart|sky|horizon|zodiac|body|orbs|halves|phases|scale|naks|dasha)\b.*)$",l):return l
    if l.startswith("^ "):
        r=src(l[2:]);return "^ "+r if r else None
    if l.startswith("| "):
        r=cells(l)
        if r:return r
    if l.startswith("| ") and not re.search(r"[A-Za-z]{2,}",re.sub(r"\b(Su|Mo|Ma|Me|Ju|Ve|Sa|Ra|Ke|R-0\d)\b","",l)):return l
    if l.startswith("%kundli") and "||" not in l and "cap=" not in l:return pre(l+" ||")[0][:-3]
    return None
RS=[(", in which the Moon is the natural ruler of the mind",", jisme Chandra mind ka natural ruler hai"),(", in which Mercury is the natural ruler of judgement",", jisme Budh judgement ka natural ruler hai"),(", from the topics of the houses",", houses ke subjects se"),(", in which house 6 shows loans",", jisme house 6 loans dikhata hai"),(" and "," aur ")]
def tail(l): # source and points of a condition line, which nobody has to translate
    m=IF.match(l)
    if not m:return ""
    marks,s=m[3].split(" ^ ",1);p=re.search(r" =[+\-~]\d$",s);p=p[0] if p else "";s=s[:len(s)-len(p)]
    return f"{marks} ^ {src(s) or s.replace(' and ',' aur ')}{p}"
def pre(l):
    m=IF.match(l)
    if m:return m[1],m[2]
    m=PRE.match(l);p=m[0] if m else ""
    if p.startswith("!rule"):
        r=src(p[6:-4]) or p[6:-4]
        for a,b in RS:r=r.replace(a,b)
        p="!rule "+r+" :: "
    if p.startswith("%kundli"):p=re.sub(r"(\b[t]=\S+|arrows=\S+)",lambda k:re.sub(r"\b("+"|".join(PL)+r")\b",lambda m:PL[m[0]],k[0]),p) # planets are printed as typed
    return p,l[m.end():] if m else l
def chapters(a):
    for f in sorted(glob.glob(en+"/[0-9]*.txt")):
        n=int(os.path.basename(f)[:2])
        if a[0]<=n<=a[-1]:yield n,open(f).read().split("\n")
def out(l):
    if l=="@@":return l
    if l.startswith("@@ "): # a line of an answer: only the part after the mark is translated
        r=out(l[3:]);return None if r is None else "@@ "+r
    if "="+l in mem:return mem["="+l]
    a=auto(l)
    if a is not None:return a
    p,b=pre(l);t=mem.get(b)
    return None if t is None else p+t+tail(l)
if cmd=="todo":
    seen=set()
    for n,L in chapters([int(x) for x in sys.argv[4].split("-")]):
        for i,l in enumerate(L,1):
            b=pre(l[3:] if l.startswith("@@ ") else l)[1]
            if out(l) is None and b not in seen:seen.add(b);print(f"{n}.{i} {b if IF.match(l) else l}")
if cmd=="apply":
    C=dict(chapters([0,99]));bad=0
    for x in open(sys.argv[4]):
        m=re.match(r"(\d+)\.(\d+) (.*)",x.rstrip("\n"))
        if not m:
            if x.strip():print("??",x[:80]);bad=1
            continue
        l=C[int(m[1])][int(m[2])-1];t=m[3]
        if l.startswith("@@ "):l=l[3:];t=t[3:] if t.startswith("@@ ") else t
        p,b=pre(l);q=IF.match(l) or PRE.match(l);raw=(q[1] if IF.match(l) else q[0]) if q else ""
        if t.startswith("%kundli") and "||" in b+p:mem["="+l]=t;continue   # a chart whose own words change too
        for k in (raw,p):
            if k and t.startswith(k):t=t[len(k):];break
        w=(raw.split() or [""])[0]
        if w and w[0] in "!%@#?>-" and t.startswith(w+" "):print("mark differs",m[1],m[2],t[:60])
        if IF.match(l):
            if t.startswith("!"):t=(IF.match(t) or [0,0,t])[2]
            if CODES(b)!=CODES(t) or re.findall(r" ~[+~xn!wd] ",b)!=re.findall(r" ~[+~xn!wd] ",t):print(f"{m[1]}.{m[2]} conditions in braces or marks differ from the English line")
        if l.startswith("%pick ") and re.findall(r"(?:^|\|\| )([\w-]+) ::",b)!=re.findall(r"(?:^|\|\| )([\w-]+) ::",t):print(f"{m[1]}.{m[2]} the names of the remedies differ from the English line")
        for ch in ("||"," :: ","//"):
            if b.count(ch)!=t.count(ch) and not(b.count(ch)==0 and ch=="//"):print(f"{m[1]}.{m[2]} has {t.count(ch)} of {ch!r}, English has {b.count(ch)}")
        if l.startswith("|") and l.count("|")!=(p+t).count("|"):print(f"{m[1]}.{m[2]} columns differ")
        mem[b]=t
    json.dump(mem,open(W,"w"),ensure_ascii=False,indent=0)
if cmd in("apply","check"):
    miss=0
    for n,L in chapters([0,99]):
        o=[out(l) for l in L];k=o.count(None);miss+=k
        if k and k<len(L)*.5:print("chapter",n,"missing",[i+1 for i,x in enumerate(o) if x is None][:20])
        if not k:open(f"{hi}/{n:02d}.txt","w").write("\n".join(o))
        nums=lambda s:sorted(re.findall(r"\d+(?:\.\d+)?",s))
        for i,(a,b) in enumerate(zip(L,o),1):
            if b is not None and nums(a)!=nums(b):print(f"{n}.{i} numbers: {[x for x in nums(a) if x not in nums(b)]} / {[x for x in nums(b) if x not in nums(a)]}")
    print("lines still missing:",miss)
