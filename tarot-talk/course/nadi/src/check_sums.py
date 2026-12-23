"""Works out the answers of the practice book a second time, without lib.js and drills.lib.js, from the finished page file.
Usage: python3 src/check_sums.py out/nadi-practice-book-english.html [practice/charts.json]   (build the book first; for Hinglish give its html file)"""
import re,sys,json,html,os
F=sys.argv[1];R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
C=json.load(open(sys.argv[2] if len(sys.argv)>2 else os.path.join(R,"practice/charts.json")))
S="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
HP=dict(Surya="Sun",Chandra="Moon",Mangal="Mars",Budh="Mercury",Guru="Jupiter",Shukra="Venus",Shani="Saturn")
PL="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split()
LORD=dict(zip(S,"Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()))
T=open(F,encoding="utf8").read()
def clean(x):
    x=html.unescape(re.sub(r"<[^>]+>"," ",x));x=re.sub(r"\s+"," ",x).strip()
    return re.sub(r"\b("+"|".join(HP)+r")\b",lambda m:HP[m[1]],x)
rows=[]
for tb in re.findall(r"<table.*?</table>",T,re.S):
    r=[[clean(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>",tr,re.S)] for tr in re.findall(r"<tr.*?</tr>",tb,re.S)]
    if r:rows.append(r)
n={};bad=[]
def ok(kind,cond,what):
    n[kind]=n.get(kind,0)+1
    if not cond:bad.append((kind,what))
AT=re.compile(r"^(%s)(?: in|,) (%s)(?: mein)?$"%("|".join(PL),"|".join(S)))
def cnt(a,b):
    k=1
    while S[(S.index(a)+k-1)%12]!=b:k+=1
    return k
WORD={"same sign":"same","same direction":"group","next sign":"next","agla sign":"next","opposite":"face","saamne":"face","behind":"behind","peeche":"behind","on the side":"side","side mein":"side","no contact":"","koi contact nahi":""}
def kind(k,x):
    if k==1:return "same"
    if k in(5,9):return "group"
    if k==2:return "next"
    if x in("Rahu","Ketu"):return ""
    return {7:"face",12:"behind",3:"side",11:"side"}.get(k,"")
EL=["East, fire","South, earth","West, air","North, water"]
NINE=["Janma","Sampat","Vipat","Kshema","Pratyak","Sadhaka","Vadha","Maitra","Parama Maitra"];ORD="Ketu Venus Sun Moon Mars Rahu Jupiter Saturn Mercury".split()
for t in rows:
    w=len(t[0])
    for r in t[1:]:
        if len(r)!=w or any(c=="" for c in r):continue
        a=AT.match(r[1]) if w>2 else None;b=AT.match(r[2]) if w>3 else None
        if w==5 and a and b and r[3].isdigit():                                   # contact
            k=cnt(a[2],b[2]);ok("contact",int(r[3])==k and WORD.get(r[4],"?")==kind(k,b[1]),r)
        elif w==4 and a and b:                                                     # exchange
            yes=LORD[a[2]]==b[1] and LORD[b[2]]==a[1];ok("exchange",bool(re.match("Yes|Haan",r[3]))==yes,r)
            if yes:ok("exchange",r[3].index(b[2])<r[3].index(a[2]),r)
            else:ok("exchange",LORD[a[2]] in r[3] and LORD[b[2]] in r[3],r)
        elif w==4 and a and r[2] in S and r[3] in S:ok("retrograde",S.index(r[2])==(S.index(a[2])-1)%12 and r[3]==a[2],r)
        elif w==4 and r[1] in S and r[2] in S and r[3].isdigit():ok("count",cnt(r[1],r[2])==int(r[3]),r)
        elif w==4 and r[1] in S and r[2] in EL:
            i=S.index(r[1]);o=sorted([(i+4)%12,(i+8)%12]);ok("direction",EL[i%4]==r[2] and re.split(" and | aur ",r[3])==[S[x] for x in o],r)
        elif w==5 and r[1] in S and r[2].isdigit() and r[3].isdigit() and r[4] in S:
            y=int(r[2]);k=y
            while k>12:k-=12
            ok("year sign",k==int(r[3]) and S[(S.index(r[1])+k-1)%12]==r[4],r)
        elif w==5 and a and "÷" in r[3] and r[4] in S:
            age=int(r[2]);L=2.5 if a[1]=="Saturn" else 1.5;k=0
            while (k+1)*L<=age:k+=1
            ok("slow round",r[3].endswith(": %d"%k) and S[(S.index(a[2])+(k if a[1]=="Saturn" else -k))%12]==r[4],r)
        elif w==5 and re.match(r"^\w+, \d+ degrees",r[1]) and "× 60" in r[2]:      # nadiamsha
            s,d,m=re.match(r"^(\w+), (\d+) degrees (\d+)",r[1]).groups();mi=int(d)*60+int(m);p=1
            while p*12<=mi:p+=1
            i=S.index(s)%3;no=p if i==0 else 151-p if i==1 else (p+75 if p<=75 else p-75)
            ok("nadiamsha",f"= {mi}." in r[2] and re.search(r"Part (\d+)",r[2])[1]==str(p) and re.findall(r"\d+",r[4])[-1]==str(no),r)
        elif w==5 and r[1] in PL and r[2] in PL and r[4] in NINE:
            k=(ORD.index(r[2])-ORD.index(r[1]))%9;ok("nine names",int(r[3])==k+1 and NINE[k]==r[4],r)
        elif w==5 and r[1].isdigit() and r[3].isdigit() and re.match(r"^\d+ (and|aur) \d+$",r[2]):
            j,s=int(r[1]),int(r[3]);h=lambda a,c:(a+c-2)%12+1;ok("waking houses",[int(x) for x in re.findall(r"\d+",r[2])]==[h(j,6),h(j,10)] and [int(x) for x in re.findall(r"\d+",r[4])]==[s,h(s,2)],r)
        elif w==4 and re.match(r"^[\d+= ]+$",r[1]) and re.match(r"^[\d+= ]+$",r[2]) and re.search("support|pressure|sides|too little|kam signals",r[3],re.I):
            f=lambda x:(sum(map(int,x.split("=")[0].split("+"))),int(x.split("=")[-1]));A,B=f(r[1]),f(r[2]);x,y=A[1],B[1];q=r[3].lower()
            v="low" if x+y<3 else "yes" if x>=2*y else "no" if y>=2*x else "eq" if x==y else "mix"
            g="low" if re.search("little|kam signals",q) else "eq" if re.search("equal|barabar",q) else "mix" if re.search("both|dono",q) else "yes" if q.startswith(("the support","support")) else "no"
            ok("points",A[0]==A[1] and B[0]==B[1] and v==g,r)
# four columns of contacts: every line belongs to one of the practice charts; the chart is found through the lines of the same table
def line(c,p):
    pos={x["name"]:S.index(x["sign"]) for x in c["planets"]};o={"g":[],"n":[],"f":[],"b":[]}
    for x in PL:
        if x==p:continue
        k=(pos[x]-pos[p])%12+1;z=kind(k,x);y={"same":"g","group":"g","next":"n","face":"f","behind":"b"}.get(z)
        if y:o[y].append(x)
    return o
sp=lambda c:sorted(x for x in re.findall("|".join(PL),c))
for t in rows:
    if len(t[0])==5 and re.match("Planet",t[0][0]) and re.search("direction",t[0][1]):
        q=[r for r in t[1:] if len(r)==5 and all(r)]
        if not q:continue
        hit=[k for k,c in C.items() if all([sp(r[1+i])==sorted(line(c,r[0].replace(" (R)",""))["gnfb"[i]]) for i in range(4)]==[True]*4 for r in q)]
        ok("contacts of a chart",bool(hit),q[:2])
print(", ".join(f"{k} {v}" for k,v in sorted(n.items())));print("total",sum(n.values()),"wrong",len(bad))
for x in bad[:30]:print(x)
