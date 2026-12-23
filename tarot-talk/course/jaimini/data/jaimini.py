"""Works out every Jaimini fact printed in the course from charts.json: jaimini.json for the tables, and extra charts (Navamsha,
Karakamsha, Arudha Lagna, Upapada) added to charts.json. Hora and Ghati Lagna need pyswisseph.   Usage: python jaimini.py [folder with charts.json and people.json, normally this one]

Conventions, one for the whole book:
- seven karakas, Sun to Saturn (Jaimini Upadesa Sutras 1.1.19 names this school; K. N. Rao uses it)
- the lord of Scorpio (Mars or Ketu) and Aquarius (Saturn or Rahu): if one of the two sits in the sign, take the other one; otherwise the one
  with more planets beside it, then the one with more degrees
- Chara dasha as K. N. Rao teaches it: direction from house 9, years by the group of three signs, no year added or taken away for exaltation,
  sub-periods start from the next sign and the sign of the main period comes last. BPHS 46.155-167 agrees on direction and years.
The engine's jaimini.py takes the direction from the rising sign itself; BPHS 46.167 and K. N. Rao take it from the ninth sign, so this file does its own count."""
import json,os,sys,re
BASE=os.path.dirname(os.path.abspath(__file__));ENG=os.path.join(BASE,"../../../astro-engine");HERE=next((a for a in sys.argv[1:] if os.path.isdir(a)),BASE)
S="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split();NINE=SEVEN+["Rahu","Ketu"]
KN="Atmakaraka Amatyakaraka Bhratrikaraka Matrikaraka Putrakaraka Gnatikaraka Darakaraka".split()
EX=dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6);CO={7:("Mars","Ketu"),10:("Saturn","Rahu")}
FWD={0,1,2,6,7,8}
def looks(s):
    if s%3==0:return [x for x in (1,4,7,10) if x!=(s+1)%12]
    if s%3==1:return [x for x in (0,3,6,9) if x!=(s-1)%12]
    return [x for x in (2,5,8,11) if x!=s]
def dms(t):
    d,m,s=map(int,re.findall(r"\d+",t));return d*3600+m*60+s
def lord(s,so,deg):
    if s not in CO:return LORD[s],""
    a,b=CO[s]
    if so[a]==s and so[b]==s:return a,"both"
    if so[a]==s:return b,"home"
    if so[b]==s:return a,"home"
    c=lambda p:sum(so[q]==so[p] for q in NINE if q!=p)
    if c(a)!=c(b):return (a if c(a)>c(b) else b),"company"
    return (a if deg[a]>=deg[b] else b),"degrees"
def addy(d,y,m=0):
    Y,M,D=d;M+=m-1;Y+=y+M//12;return (Y,M%12+1,D)
fmt=lambda d:"%04d-%02d-%02d"%d
def ndignity(p,s):return 2 if EX.get(p)==s else 1 if LORD[s]==p else -1 if p in EX and (EX[p]+6)%12==s else 0
def stronger(a,b,so,deg):
    """Jaimini Upadesa Sutras 2.3.6-10: more planets, then an exalted or own-sign planet, then dual over fixed over movable, then the lord's degrees"""
    at=lambda s:[p for p in NINE if so[p]==s]
    k=lambda s:(len(at(s)),max([ndignity(p,s) for p in at(s)]+[0]),s%3,deg[lord(s,so,deg)[0]])
    ka,kb=k(a),k(b);why=next((w for w,x,y in zip(("planets","dignity","kind","degrees"),ka,kb) if x!=y),"same")
    return (a if ka>=kb else b),why
def work(c):
    P={p["name"]:p for p in c["planets"]};L=S.index(c["lagna"]["sign"]);so={k:S.index(P[k]["sign"]) for k in P};deg={k:dms(P[k]["degree_in_sign"]) for k in P}
    nav={k:S.index(c["D9"]["planets"][k][0]) for k in P};o={"rising":L,"so":so,"nav":nav,"navRising":S.index(c["D9"]["lagna"]),"dms":{k:P[k]["degree_in_sign"] for k in P}}
    order=sorted(SEVEN,key=lambda k:-deg[k]);o["karaka"]=[[KN[i],k] for i,k in enumerate(order)]
    rk=sorted(SEVEN+["Rahu"],key=lambda k:-(deg[k] if k!="Rahu" else 108000-deg[k]));r=108000-deg["Rahu"];o["eight"]=rk;o["rahu8"]="%d°%02d'%02d\""%(r//3600,r%3600//60,r%60)
    ak=order[0];kl=nav[ak];o["kl"]=kl
    o["fromKL"]={k:(nav[k]-kl)%12+1 for k in P};o["fromKLbirth"]={k:(so[k]-kl)%12+1 for k in P}
    ar=[]
    for h in range(1,13):
        s=(L+h-1)%12;g,why=lord(s,so,deg);n=(so[g]-s)%12+1;r=(so[g]+n-1)%12;x=r;ex=""
        if r==s:x=(s+9)%12;ex="same"
        elif r==(s+6)%12:x=(s+3)%12;ex="seventh"
        ar.append(dict(h=h,sign=s,lord=g,why=why,at=so[g],n=n,first=r,ex=ex,res=x,house=(x-L)%12+1))
    o["arudha"]=ar
    # Chara dasha
    f=(L+8)%12 in FWD;o["fwd"]=f;m=re.match(r"(\d+)/(\d+)/(\d+)",c["birth"]);t=(int(m[3]),int(m[2]),int(m[1]));birth=t;o["birthDate"]=fmt(t);rows=[]
    def years(s):
        g,why=lord(s,so,deg);n=(so[g]-s)%12 if s in FWD else (s-so[g])%12;return g,why,n or 12
    for cyc in (1,2):
        for i in range(12):
            s=(L+(i if f else -i))%12;g,why,y=years(s);e=addy(t,y);rows.append(dict(cycle=cyc,sign=s,house=(s-L)%12+1,lord=g,why=why,at=so[g],fwd=s in FWD,years=y,start=fmt(t),end=fmt(e)));t=e
    o["chara"]=rows
    for r in rows:
        s=r["sign"];d=(s+8)%12 in FWD;t=tuple(map(int,r["start"].split("-")));r["subFwd"]=d;r["sub"]=[]
        for i in range(1,13):
            z=(s+(i if d else -i))%12;e=addy(t,0,r["years"]);r["sub"].append([z,fmt(t),fmt(e)]);t=e
    # periods from the stronger of the rising sign and house 7, Jaimini Upadesa Sutras 2.4.7-10 (called Narayana dasha in modern books)
    st,why=stronger(L,(L+6)%12,so,deg);k=[range(12),[5*i%12 for i in range(12)],[0,3,6,9,4,7,10,1,8,11,2,5]][st%3];d=1 if st in FWD else -1;t=birth;rows=[]
    if st%3==2 and d<0:k=[0,3,6,9,4,7,10,1,8,11,2,5]
    for i in k:
        s=(st+d*i)%12;y=years(s)[2];e=addy(t,y);rows.append([s,y,fmt(t),fmt(e)]);t=e
    o["narayana"]=dict(start=st,why=why,fwd=d>0,rows=rows)
    fix=lambda s:7+s%3
    # Brahma planet, 2.1.51-57, for Sthira dasha: strongest of the lords of 6, 8, 12 from the stronger of rising sign and house 7, in an odd sign, on the near half
    c6=[lord((st+x)%12,so,deg)[0] for x in (5,7,11)];o["brahmaCandidates"]=c6
    return o
if __name__=="__main__":
    C={k:v for k,v in json.load(open(HERE+"/charts.json")).items() if "_" not in k};J={k:work(c) for k,c in C.items()}
    try:
        sys.path[:0]=[os.path.join(ENG,d) for d in("engine","rules")]
        from chart import BirthData
        from classical import special_lagnas
        from strength import _sun_events
        Q=json.load(open(HERE+"/people.json"))
        for k in J:
            y,m,d,H,M,la,lo,pl=Q[k];b=BirthData(y,m,d,H,M,5.5,la,lo,place=pl);x=special_lagnas(b);r=_sun_events(b)[0];h=((r+5.5/24+.5)%1)*24
            J[k]["special"]={"sunrise":"%02d:%02d"%(int(h),int(h%1*60)),**{n:x[n+"_lagna"]["longitude"] for n in("bhava","hora","ghati")}}
    except ImportError as e:print("no special lagnas:",e)
    for k,c in list(C.items()):
        j=J[k]
        def alt(n,first,pos,label):C[k+"_"+n]={"label":label,"lagna":{"sign":S[first]},"planets":[{"name":p,"house":(pos[p]-first)%12+1,"sign":S[pos[p]]} for p in NINE]}
        alt("nav",j["navRising"],j["nav"],"rising");alt("kl",j["kl"],j["nav"],"kl");alt("al",j["arudha"][0]["res"],j["so"],"al");alt("ul",j["arudha"][11]["res"],j["so"],"ul");alt("klb",j["kl"],j["so"],"kl")
    json.dump(C,open(HERE+"/charts.json","w"),indent=0);json.dump(J,open(HERE+"/jaimini.json","w"))
    if "-v" in sys.argv:
        for k,j in J.items():
            print(f"\n{k} {C[k]['birth']} rising {S[j['rising']]} nav {S[j['navRising']]} ok9{C[k]['D9_ok']} KL {S[j['kl']]} | "+", ".join(f"{a[:4]}={p} {j['dms'][p]}" for a,p in j["karaka"]))
            print("  D1:"," ".join(f"{p[:2]}{(j['so'][p]-j['rising'])%12+1}{S[j['so'][p]][:3]}" for p in NINE),"| D9 from KL:"," ".join(f"{p[:2]}{h}" for p,h in j["fromKL"].items()))
            print("  arudhas:"," ".join(f"{a['h']}:{S[a['res']][:3]}{a['house']}{'*' if a['ex'] else ''}{'!' if a['why'] else ''}" for a in j["arudha"]))
            print("  chara",'fwd' if j['fwd'] else 'back'," ".join(f"{S[r['sign']][:3]}{r['years']}({r['start'][:4]})" for r in j["chara"][:14]),"| nar",S[j['narayana']['start']],j['narayana']['why'],"| 8:",j["eight"][0],j["eight"][-1],j.get("special"))
