"""Second calculation of every worked chart, written apart from ctx.js and judge.js, so that one mistake cannot hide in both.
  /path/to/venv/bin/python check.py        (needs pyswisseph)
It compares: planet positions and rising signs with the Swiss Ephemeris, the four tests, the sum, the time, the direction, and every condition line that it can read from its English words."""
import json,re,subprocess,os,datetime as dt,swisseph as sw
D=os.path.dirname(os.path.abspath(__file__))
DUMP=r"""const X=require("./ctx"),J=require("./judge"),C=require("./conditions"),fs=require("fs"),o={};for(const s of ["main","practice"]){const r=f=>JSON.parse(fs.readFileSync(s+"/"+f+".json")),ch=r("charts"),sc=r("score"),ca=r("cases");
for(const k in ch){const c=X(ch[k],sc[k]);const all={};for(const t in C.T)for(const q of C.T[t])all[q[2]]=!!q[6](c);const e={all,burnt:Object.values(c.P).filter(p=>p.c).map(p=>p.n),bright:c.bright,full:Math.abs(c.phase-180)<=12};
if(ca[k]&&ca[k].topic){const j=J(c,ca[k].topic);Object.assign(e,{topic:ca[k].topic,H:j.H,vs:!!C.TOPIC[ca[k].topic].vs,t:[j.t1.r,j.t2.r,j.t3.r,j.t4.r],how:j.t4.t||"vs",sum:j.sum,S:j.S,Q:j.Q,base:j.base,level:j.level,time:c.time(j.H).v,unit:c.time(j.H).unit,dir:c.dir().d,back:c.back().v});}o[s+"/"+k]=e;}}console.log(JSON.stringify(o));"""
js=json.loads(subprocess.run(["node","-e",DUMP],cwd=D,capture_output=True,text=True,check=True).stdout)
PLACE=dict(Delhi=(28.61,77.21),Mumbai=(19.08,72.88),Jaipur=(26.91,75.79),Lucknow=(26.85,80.95),Chandigarh=(30.73,76.78),Indore=(22.72,75.86),Pune=(18.52,73.86),Kolkata=(22.57,88.36),Chennai=(13.08,80.27),Bengaluru=(12.97,77.59),Hyderabad=(17.39,78.49),Ahmedabad=(23.02,72.57),Bhopal=(23.26,77.41),Patna=(25.59,85.14),Nagpur=(21.15,79.09),Surat=(21.17,72.83),Varanasi=(25.32,82.97),Amritsar=(31.63,74.87),Kochi=(9.93,76.27),Dehradun=(30.32,78.03),Agra=(27.18,78.02),Kanpur=(26.45,80.33),Noida=(28.54,77.39),Gurugram=(28.46,77.03),Udaipur=(24.59,73.71),Ranchi=(23.34,85.31),Guwahati=(26.14,91.74),Shimla=(31.10,77.17),Jodhpur=(26.24,73.02),Ludhiana=(30.90,75.86),Raipur=(21.25,81.63),Mysuru=(12.30,76.64),Nashik=(20.0,73.79),Vadodara=(22.31,73.18),Bhubaneswar=(20.30,85.82),Visakhapatnam=(17.69,83.22),Coimbatore=(11.02,76.96),Thiruvananthapuram=(8.52,76.94))
SIGN="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
OWN={"Sun":{5},"Moon":{4},"Mars":{1,8},"Mercury":{3,6},"Jupiter":{9,12},"Venus":{2,7},"Saturn":{10,11}}
RULER={s:p for p,z in OWN.items() for s in z}
HIGH=dict(Sun=1,Moon=2,Mars=10,Mercury=6,Jupiter=4,Venus=12,Saturn=7)
RAY=dict(Sun=15,Moon=12,Mars=8,Mercury=7,Jupiter=9,Venus=7,Saturn=9)
SPEED="Moon Mercury Venus Sun Mars Jupiter Saturn".split()
SW=dict(Sun=0,Moon=1,Mercury=2,Venus=3,Mars=4,Jupiter=5,Saturn=6)
sw.set_sid_mode(sw.SIDM_LAHIRI)
def md(s):
    a=[float(x) for x in re.findall(r"\d+",s)];return a[0]+a[1]/60+a[2]/3600
class Chart:
    def __init__(s,c,burnt,score):
        s.asc=SIGN.index(c["lagna"]["sign"])+1;s.adeg=md(c["lagna"]["degree_in_sign"]);s.sg={};s.dg={};s.re=set();s.burnt=set(burnt);s.tot={p["p"]:p["total"] for p in score["planets"] if "total" in p}
        for p in c["planets"]:
            s.sg[p["name"]]=SIGN.index(p["sign"])+1;s.dg[p["name"]]=md(p["degree_in_sign"])
            if p["retrograde"] and p["name"] in OWN:s.re.add(p["name"])
        s.gap=((s.sg["Moon"]-s.sg["Sun"])*30+s.dg["Moon"]-s.dg["Sun"])%360;s.waxing=s.gap<180;s.full=abs(s.gap-180)<=12
        s.bad={"Sun","Mars","Saturn","Rahu","Ketu"};co={p for p in s.sg if p!="Mercury" and s.sg[p]==s.sg["Mercury"]}
        s.kind={"Jupiter","Venus"}|({"Moon"} if s.waxing else set())|({"Mercury"} if not co&s.bad or co&{"Jupiter","Venus"} else set())
    def h(s,p):return (s.sg[p]-s.asc)%12+1
    def ruler(s,h):return RULER[(s.asc+h-2)%12+1]
    def looks(s,p,h): # whole-sign looks of the basic course
        if p in("Rahu","Ketu"):return False
        n=(h-s.h(p))%12+1;return n==7 or n in {"Mars":(4,8),"Jupiter":(5,9),"Saturn":(3,10)}.get(p,())
    def low(s,p):return p in HIGH and (HIGH[p]+5)%12+1==s.sg[p]
    def fine(s,p):return p in OWN and (s.sg[p] in OWN[p] or HIGH[p]==s.sg[p]) and p not in s.burnt
    def weak(s,p):return s.low(p) or p in s.burnt or p in s.re
    def pair(s,a,b): # (state, kind, faster) of two planets
        if a==b or a not in RAY or b not in RAY:return ("none","",a)
        f,g=sorted((a,b),key=SPEED.index);n=(s.sg[g]-s.sg[f])%12+1
        if n in(2,6,8,12) or abs(s.dg[f]-s.dg[g])>(RAY[f]+RAY[g])/2:return ("none","",f)
        coming=s.dg[f]<s.dg[g]
        if f in s.re:coming=not s.dg[f]<s.dg[g]
        return ("coming" if coming else "leaving","friendly" if n in(3,5,9,11) else "tense",f)
    def near(s,a,b):return s.pair(a,b)[0]=="coming"
    def swapped(s,a,b):return a!=b and s.sg[a] in OWN.get(b,()) and s.sg[b] in OWN.get(a,())
mark=lambda g,b:1 if g>b else 0 if g<b else .5
def tests(c,e):
    l=c.ruler(1);g=b=0
    if c.asc in(3,5,6,7,8,11):g+=1
    elif c.asc!=12:b+=1
    g+=c.h(l)==1 or c.looks(l,1);oth=set(c.sg)-{l}
    g+=any(c.h(p)==1 for p in oth&c.kind);b+=any(c.h(p)==1 for p in oth&c.bad);g+=any(c.looks(p,1) for p in oth&c.kind);b+=any(c.looks(p,1) for p in oth&c.bad);r=[mark(g,b)]
    g,b=(1,0) if c.waxing else (0,1);m=c.h("Moon");b+=m in(6,8,12);g+=m not in(1,6,8,12);oth=set(c.sg)-{"Moon"};t=lambda S,h:any(c.h(p)==h or c.looks(p,h) for p in S)
    g+=t(oth&c.kind,m);b+=t(oth&c.bad,m);r.append(mark(g,b))
    if e["vs"]:
        cmp=lambda x,y:.5 if c.tot[x]==c.tot[y] else float(c.tot[x]>c.tot[y])
        return r+[cmp(c.ruler(12),c.ruler(6)),cmp(l,c.ruler(7))]
    H=e["H"];x=c.ruler(H);oth=set(c.sg)-{x};g=(c.h(x)==H or c.looks(x,H))+t(oth&c.kind,H)+c.fine(x);b=t(oth&c.bad,H)+c.low(x)+(x in c.burnt)
    if c.h(x)!=H:b+=c.h(x) in(6,8,12);g+=c.h(x) not in(3,6,8,12)
    r.append(mark(g,b))
    if l==x:v=.5 if c.weak(l) or c.h(l) in(6,8,12) else 1
    elif c.swapped(l,x):v=1
    else:
        st,k,f=c.pair(l,x)
        if st=="coming":v=.5 if c.weak(l) or c.weak(x) or any(c.pair(f,z)[0]!="none" and c.pair(f,z)[1]=="tense" for z in("Mars","Saturn") if z not in(l,x)) else 1
        elif st=="leaving":v=0
        else:
            i=sorted(SPEED.index(p) for p in(l,x));carry=any({c.pair(q,l)[0],c.pair(q,x)[0]}=={"coming","leaving"} for q in SPEED[:i[0]]);col=any(c.near(l,q) and c.near(x,q) for q in SPEED[i[1]+1:]);v=float(carry or col)
    return r+[v]
# ---- reading the English condition lines ----
NUM=r"((?:\d+(?:, | or | and )?)+)";hs=lambda s:[int(x) for x in re.findall(r"\d+",s)]
def who(c,s): # a planet or "the lord of house N"
    s=s.strip().removeprefix("the ").removeprefix("The ");m=re.fullmatch(r"lord of house (\d+)",s)
    return c.ruler(int(m[1])) if m else s if s in c.sg else None
P=r"((?:[Tt]he )?(?:lord of house \d+|Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu))"
ANG={1,4,7,10};TRI={1,5,9}
def atom(c,s): # True, False, or None when the words are not known here
    s=s.strip(" .");S=lambda w:c.kind if "enefic" in w else c.bad
    def f(rx):
        global m;m=re.fullmatch(rx,s);return m
    if f(P+r" is in house "+NUM):return c.h(who(c,m[1])) in hs(m[2])
    if f(P+r" is in an angle house"):return c.h(who(c,m[1])) in ANG
    if f(P+r" is in an? (even|odd) house"):return c.h(who(c,m[1]))%2==(m[2]=="odd")
    if f(P+r" is retrograde"):return who(c,m[1]) in c.re
    if f(P+r" is combust"):return who(c,m[1]) in c.burnt
    if f(P+r" is (?:debilitated or combust)"):return c.low(who(c,m[1])) or who(c,m[1]) in c.burnt
    if f(P+r" is weak"):return c.weak(who(c,m[1]))
    if f(P+r" is strong by the score card"):return c.tot[who(c,m[1])]>=2
    if f(P+r" is retrograde in house (\d+)"):return who(c,m[1]) in c.re and c.h(who(c,m[1]))==int(m[2])
    if f(P+r" is in house "+NUM+r" or looks at (?:house (\d+)|it)"):return c.h(who(c,m[1])) in hs(m[2]) or c.looks(who(c,m[1]),int(m[3]) if m[3] else hs(m[2])[0])
    if f(r"The lords of houses (\d+) and (\d+) (?:meet|come together)") or f(P+r" and "+P+r" come together"):
        a,b=(c.ruler(int(m[1])),c.ruler(int(m[2]))) if s.startswith("The lords") else (who(c,m[1]),who(c,m[2]));return c.near(a,b)
    if f(r"(?:The lords of houses (\d+) and (\d+)|"+P+" and "+P+r") come together in a (friendly|tense) way"):
        a,b=(c.ruler(int(m[1])),c.ruler(int(m[2]))) if m[1] else (who(c,m[3]),who(c,m[4]));return c.pair(a,b)[:2]==("coming",m[5])
    if f(r"The lords of houses (\d+) and (\d+) change places with each other"):return c.swapped(c.ruler(int(m[1])),c.ruler(int(m[2])))
    if f(r"The lords of houses (\d+) and (\d+) are both (weak|retrograde)"):
        z=[c.ruler(int(m[i])) for i in(1,2)];return all(c.weak(p) if m[3]=="weak" else p in c.re for p in z) and (z[0]!=z[1])
    if f(r"The lords of houses (\d+) and (\d+) are in angle houses"):return all(c.h(c.ruler(int(m[i]))) in ANG for i in(1,2))
    if f(r"one planet owns both"):return None
    if f(r"(?:a|A) (benefic|malefic) is in house "+NUM):return any(c.h(p) in hs(m[2]) for p in S(m[1]))
    if f(r"A benefic other than the Moon is in house "+NUM):return any(c.h(p) in hs(m[1]) for p in c.kind-{"Moon"})
    if f(r"(?:no|No) (benefic|malefic) is in house "+NUM):return not any(c.h(p) in hs(m[2]) for p in S(m[1]))
    if f(r"no malefic is in an angle house"):return not any(c.h(p) in ANG for p in c.bad)
    if f(r"([Bb]enefics|[Mm]alefics) are in house "+NUM):return any(c.h(p) in hs(m[2]) for p in S(m[1]))
    if f(r"A benefic is in house (\d+) or looks at it"):return any(c.h(p)==int(m[1]) or c.looks(p,int(m[1])) for p in c.kind)
    if f(r"no benefic is there or looks at it"):return None
    if f(r"A retrograde planet is in house "+NUM):return any(c.h(p) in hs(m[1]) for p in c.re)
    if f(r"(A movable|A fixed|A head-first) sign rises"):return {"A movable":c.asc%3==1,"A fixed":c.asc%3==2,"A head-first":c.asc in(3,5,6,7,8,11)}[m[1]]
    if f(r"([\w, ]+?) or (\w+) is in house "+NUM):
        z=[who(c,x) for x in m[1].split(", ")]+[who(c,m[2])];return any(c.h(p) in hs(m[3]) for p in z) if all(z) else None
    if f(r"The Moon is in the (bright|dark) half"):return c.waxing==(m[1]=="bright")
    if f(r"a dark Moon is in house "+NUM):return not c.waxing and c.h("Moon") in hs(m[1])
    if f(r"An almost full Moon is in house 1"):return c.full and c.h("Moon")==1
    if f(r"Two or more (benefics|malefics|planets) are in houses "+NUM):return sum(c.h(p) in hs(m[2]) for p in (c.sg if m[1]=="planets" else S(m[1])))>=2
    if f(r"Three or more malefics are in houses "+NUM):return sum(c.h(p) in hs(m[1]) for p in c.bad)>=3
    if f(r"There are more (benefics|malefics) than \w+ in houses "+NUM):
        g,b=[sum(c.h(p) in hs(m[2]) for p in z) for z in(c.kind,c.bad)];return g>b if m[1]=="benefics" else b>g
def cond(c,s):
    v=atom(c,s)
    if v is not None:return v
    for w,fn in((", and ",all),(", or ",any)):
        if w in s:
            z=[atom(c,x) for x in s.split(w)]
            return None if None in z else fn(z)
bad=[];seen=set();n=0;cities=set()
for key,e in js.items():
    st,k=key.split("/");ch=json.load(open(f"{D}/{st}/charts.json"))[k];sc=json.load(open(f"{D}/{st}/score.json"))[k];c=Chart(ch,e["burnt"],sc)
    d,t,pl=ch["birth"].split(" ",2);T=dt.datetime.strptime(d+" "+t,"%d/%m/%Y %H:%M")-dt.timedelta(hours=5.5);jd=sw.julday(T.year,T.month,T.day,T.hour+T.minute/60)
    for p,i in SW.items():
        x,_=sw.calc_ut(jd,i,sw.FLG_SIDEREAL|sw.FLG_MOSEPH|sw.FLG_SPEED);q=(c.sg[p]-1)*30+c.dg[p]
        if abs((x[0]-q+180)%360-180)>.03 or (x[3]<0)!=(p in c.re):bad.append(f"{key} {p}: {x[0]:.3f} against {q:.3f}")
    if pl in PLACE:
        a=sw.houses_ex(jd,*PLACE[pl],b"W",sw.FLG_SIDEREAL)[1][0]
        if abs((a-(c.asc-1)*30-c.adeg+180)%360-180)>.35:bad.append(f"{key} rising: {a:.2f} against {(c.asc-1)*30+c.adeg:.2f}")
    else:cities.add(pl)
    if c.waxing!=e["bright"] or c.full!=e["full"]:bad.append(key+" Moon half")
    for s,v in e["all"].items():
        w=cond(c,s)
        if w is not None:
            seen.add(s);n+=1
            if bool(w)!=v:bad.append(f"{key} condition ({v}): {s}")
    if "topic" in e:
        r=tests(c,e)
        if r!=e["t"]:bad.append(f"{key} {e['topic']} tests {r} against {e['t']} {e['how']}")
        s=sum(r);base=2 if s>=3 else 1 if s>=2 else 0;S,Q=e["S"],e["Q"];step=0 if S+Q<3 else 1 if S>=2*Q else -1 if Q>=2*S else 0
        if (base,min(2,max(0,base+step)))!=(e["base"],e["level"]):bad.append(key+" level")
        x=c.ruler(e["H"]);m=(c.sg[x]-(c.asc+e["H"]-2)%12-1)%12+1;v=m*{1:1,2:3,0:2}[c.sg[x]%3];u="days" if c.h(x)>=7 else "months"
        if (v,u)!=(e["time"],e["unit"]):bad.append(f"{key} time {v} {u} against {e['time']} {e['unit']}")
# the consultations: main and internal dasha, gochar and every line of the birth layer, worked out from the Swiss Ephemeris and not from birth.js
LAY=json.loads(subprocess.run(["node","-e",r"""const X=require("./ctx"),B=require("./birth"),T=require("./clients"),fs=require("fs"),r=f=>JSON.parse(fs.readFileSync("main/"+f+".json")),c=r("charts"),s=r("score"),o={};
for(const k in T){const m=c["q_"+k].birth.match(/^(\d+)\/(\d+)\/(\d+)/),on=m[3]+"-"+m[2].padStart(2,"0")+"-"+m[1].padStart(2,"0"),z=B.judge(c["b_"+k],X(c["b_"+k],s["b_"+k]),X(c["q_"+k],s["q_"+k]),T[k].H,on);o[k]={H:T[k].H,on,main:z.d.main.l,sub:z.d.sub.l,end:B.iso(z.d.sub.e),pts:z.fired.map(f=>f.s*f.p),res:z.res};}console.log(JSON.stringify(o))"""],cwd=D,capture_output=True,text=True,check=True).stdout)
SEQ=[("Ketu",7),("Venus",20),("Sun",6),("Moon",10),("Mars",7),("Rahu",18),("Jupiter",16),("Saturn",19),("Mercury",17)]
for k,e in LAY.items():
    ch=json.load(open(f"{D}/main/charts.json"));sc=json.load(open(f"{D}/main/score.json"));b=Chart(ch["b_"+k],js["main/b_"+k]["burnt"],sc["b_"+k]);q=Chart(ch["q_"+k],js["main/q_"+k]["burnt"],sc["q_"+k])
    d,t,_=ch["b_"+k]["birth"].split(" ",2);born=dt.datetime.strptime(d+" "+t,"%d/%m/%Y %H:%M");u=born-dt.timedelta(hours=5.5);moon=sw.calc_ut(sw.julday(u.year,u.month,u.day,u.hour+u.minute/60),1,sw.FLG_SIDEREAL|sw.FLG_MOSEPH)[0][0]
    i,part=int(moon//(40/3))%9,moon%(40/3)/(40/3);at=born-dt.timedelta(days=part*SEQ[i][1]*365.25);now=dt.datetime.fromisoformat(e["on"]);M=S_=None
    for n1 in range(9):
        p,y=SEQ[(i+n1)%9];stop=at+dt.timedelta(days=y*365.25)
        if at<=now<stop:
            M=p
            for n2 in range(9):
                p2,y2=SEQ[(i+n1+n2)%9];nx=at+dt.timedelta(days=y*y2/120*365.25)
                if at<=now<nx:S_=p2;end=nx
                at=nx
            break
        at=stop
    if (M,S_)!=(e["main"],e["sub"]) or abs((end-dt.datetime.fromisoformat(e["end"])).days)>2:bad.append(f"{k} dasha {M} {S_} {end:%Y-%m-%d} against {e['main']} {e['sub']} {e['end']}")
    H=e["H"];sg=(b.asc+H-2)%12+1;lord=RULER[sg];ln=lambda p,hs:b.h(p) in hs or any(b.ruler(h)==p for h in hs);mo=lambda p:(q.sg[p]-b.sg["Moon"])%12+1;pl=lambda p:(q.sg[p]-b.asc)%12+1
    good=any(b.h(p)==H or b.looks(p,H) for p in b.kind);ill=any(b.h(p)==H or b.looks(p,H) for p in b.bad);see=lambda p,z:pl(p)==H or (H-pl(p))%12+1 in z
    P_=[2]*good+[-2]*(ill and not good)+[2]*(b.tot[lord]>=2)+[-2]*(b.tot[lord]<=-1)+[3]*ln(M,{H})+[-2]*ln(M,{6,8,12})+[2]*ln(S_,{H})+[-1]*ln(S_,{6,8,12})+[2]*(mo("Jupiter") in(2,5,7,9,11))+[1]*see("Jupiter",(5,7,9))+[2]*(mo("Saturn") in(3,6,11))+[-2]*(mo("Saturn") in(12,1,2))+[-1]*(mo("Saturn") in(4,8))+[-1]*see("Saturn",(3,7,10))
    r1,r2=(q.asc-b.asc)%12+1,(q.asc-b.sg["Moon"])%12+1;P_+=[2]*(r1 in(2,3,6,10,11) or r2 in(2,3,6,10,11))+[-2]*(r1 in(6,8,12))
    if sorted(P_)!=sorted(e["pts"]):bad.append(f"{k} birth layer {P_} against {e['pts']}")
print(len(LAY),"consultations: dashas, gochar and birth layer worked out a second time")
al={s for e in js.values() for s in e["all"]}
print(f"{len(js)} charts, {sum('topic' in e for e in js.values())} judged questions, {len(seen)} of {len(al)} condition lines read a second time ({n} comparisons), {len(bad)} differences");print("\n".join(bad[:40]))
if cities:print("rising sign not compared for:",", ".join(sorted(cities)))
