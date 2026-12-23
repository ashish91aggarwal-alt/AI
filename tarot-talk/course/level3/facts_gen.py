"""Works out every worked example of the Level 3 course with the astro engine and writes facts.json (tables) for facts.js.
Usage: python facts_gen.py   (needs pyswisseph; people come from ../basic/people.json)
Chara dasha here follows Brihat Parashara Hora Shastra 46.167: the order is taken from the ninth sign. The years follow K. N. Rao: no year is added or taken away for an exalted or debilitated lord."""
import sys,os,json
from datetime import datetime,timedelta
H=os.path.dirname(os.path.abspath(__file__));ENG=os.path.join(H,"../../astro-engine");sys.path[:0]=[ENG+"/engine",ENG+"/rules"]
import swisseph as swe
from chart import BirthData,vedic_chart,navamsa_sign,SIGNS,SIGN_LORD
import jaimini as J,kp,kp_timing as KT,lal_kitab_rules as LK,extra_dashas as ED,vastu_layout as VL,prashna as PR
from links import LK_PAKKA_GHAR
P=json.load(open(H+"/../basic/people.json"));P.pop("_today",None);P.update({k:v for k,v in globals().get("MORE_PEOPLE",{}).items() if k!="_today"});TODAY="2026-12-22"   # MORE_PEOPLE comes from practice_gen.py
NINE="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split()
T={}                                      # name -> rows
def dms(x): x=x%30;d=int(x);m=int((x-d)*60);return f"{d}°{m:02d}'"
def pos(l): return f"{SIGNS[int(l//30)%12]} {dms(l)}"
def nice(d): d=datetime.fromisoformat(str(d)[:10]);return f"{d.day} {d:%B} {d.year}"
def birth(n): y,m,d,h,mi,la,lo,pl=P[n];return BirthData(y,m,d,h,mi,5.5,la,lo,place=pl)
def birth_dt(n): return datetime(*P[n][:5])
def ch(n):
    v=vedic_chart(birth(n));L={p["name"]:p["longitude"] for p in v["planets"]};return v,L,{k:int(x//30) for k,x in L.items()},SIGNS.index(v["lagna"]["sign"])
def hs(s,a): return (s-a)%12+1
def J_(xs): xs=list(xs);return ", ".join(map(str,xs)) if xs else "none"
KAR=["Atma karaka","Amatya karaka","Bhratri karaka","Matri karaka","Putra karaka","Gnati karaka","Dara karaka"]
MEAN=["the self","work and advisers","brothers, sisters and courage","mother and home","children and learning","rivals and obstacles","husband or wife"]
# ---------------------------------------------------------------- Jaimini
def stronger_lord(s,so,L=None):
    """Two lords for Scorpio and Aquarius, Brihat Parashara Hora Shastra 46.158-166: the one away from its own sign, more company, dual over fixed over movable, larger count."""
    if s not in J.CO_LORD: return SIGN_LORD[s]
    A,B=J.CO_LORD[s]
    if so[A]==s and so[B]!=s: return B
    if so[B]==s and so[A]!=s: return A
    key=lambda p:(sum(1 for q in so if q!=p and so[q]==so[p]),so[p]%3,((so[p]-s) if s in J.ODD_FOOTED else (s-so[p]))%12)
    return max((A,B),key=key)
J.sign_lord_jaimini=stronger_lord
def years(s,so,L):
    lord=stronger_lord(s,so);ls=so[lord];fwd=s in J.ODD_FOOTED;c=((ls-s) if fwd else (s-ls))%12;note="";y=c or 12
    if not c: note="own sign, 12 years"
    return lord,ls,fwd,c,y,note
def chara(n):
    v,L,so,a=ch(n);fwd=((a+8)%12) in J.ODD_FOOTED;t=birth_dt(n);R=[];out=[]
    for i in range(12):
        s=(a+(i if fwd else -i))%12;lord,ls,f,c,y,note=years(s,so,L);e=datetime(t.year+y,t.month,t.day)
        R.append([SIGNS[s],lord,SIGNS[ls],"forward" if f else "backward",str(c) if c else "0",str(y),f"{nice(t)[-4:]} to {nice(e)[-4:]}"]);out.append((s,t,e,y,note));t=e
    return fwd,R,out
def karakas(n,eight=False):
    v,L,so,a=ch(n);d={p:(30-L[p]%30 if p=="Rahu" else L[p]%30) for p in (J.SEVEN+(["Rahu"] if eight else []))};return sorted(d.items(),key=lambda x:-x[1])
def karakamsa(n):
    v,L,so,a=ch(n);nav={p:navamsa_sign(L[p]) for p in L};k=nav[karakas(n)[0][0]];return k,nav,navamsa_sign(v["lagna"]["longitude"])
T["sign_aspects"]=[["Sign","It looks at","It does not look at its neighbour"]]+[[SIGNS[s],J_(SIGNS[x] for x in sorted(J.rashi_aspects(s),key=lambda q:(q-s)%12)),("the next sign, "+SIGNS[(s+1)%12]) if s%3==0 else ("the sign before it, "+SIGNS[(s-1)%12]) if s%3==1 else "every dual sign is seen"] for s in range(12)]
for n in P:
    v,L,so,a=ch(n);fwd,R,o=chara(n);k=karakas(n)
    T["al_"+n]=[["House","Its lord","Lord sits in house","Count","Arudha in house"]]+[[str(h),(l_:=J.sign_lord_jaimini((a+h-1)%12,so,L)),str(hs(so[l_],a)),str((so[l_]-(a+h-1))%12+1),str(hs(J.arudha((a+h-1)%12,so,L),a))] for h in range(1,13)]
    T["pos_"+n]=[["Planet","Sign","Degree in the sign","House"]]+[[p,SIGNS[so[p]],dms(L[p]),str(hs(so[p],a))] for p in NINE]
    T["kar_"+n]=[["Rank","Planet","Degree in its sign","Karaka","It stands for"]]+[[str(i+1),p,dms(d),KAR[i],MEAN[i]] for i,(p,d) in enumerate(k)]
    T["chara_"+n]=[["Sign","Its lord","Lord sits in","Count","Signs","Years","Period"]]+R
    km,nav,nl=karakamsa(n);T["km_"+n]=[["Planet","Navamsha sign","House from the karakamsa"]]+[[p,SIGNS[nav[p]],str(hs(nav[p],km))] for p in NINE]
def fact(k,v): F[k]=v
F={}
for n in P:
    v,L,so,a=ch(n);fwd,R,o=chara(n);km,nav,nl=karakamsa(n);k=karakas(n);e8=karakas(n,True)
    al={h:J.arudha((a+h-1)%12,so,L) for h in range(1,13)}
    F[n]={"rising":SIGNS[a],"so":{p:f"{SIGNS[so[p]]} h{hs(so[p],a)}" for p in NINE},"dir":"forward" if fwd else "backward","ninth":SIGNS[(a+8)%12],"kar":[p for p,_ in k],"kar8":[f"{p} {dms(d)}" for p,d in e8],
     "karakamsa":SIGNS[km],"nav_lagna":SIGNS[nl],"nav":{p:f"{SIGNS[nav[p]]} k{hs(nav[p],km)}" for p in NINE},"arudha":{f"A{h}":f"{SIGNS[x]} h{hs(x,a)}" for h,x in al.items()},
     "see_rising":[p for p in NINE if a in J.rashi_aspects(so[p])],"see10":[p for p in NINE if (a+9)%12 in J.rashi_aspects(so[p])],"see7":[p for p in NINE if (a+6)%12 in J.rashi_aspects(so[p])],
     "now":[(SIGNS[s],nice(t),nice(e)) for s,t,e,y,_ in o if t.isoformat()<=TODAY<e.isoformat()],"notes":[(SIGNS[s],x) for s,_,_,_,x in o if x]}
    cnt=lambda q:sum(1 for x in so.values() if x==q);st_=a if cnt(a)>=cnt((a+6)%12) else (a+6)%12;up_=((st_+8)%12) in J.ODD_FOOTED
    stp=list(range(12)) if st_%3==0 else [5*q%12 for q in range(12)] if st_%3==1 else [0,3,6,9,1,4,7,10,2,5,8,11];t=birth_dt(n);rows=[["Order","Sign","Years","Period"]]
    for i,q in enumerate(stp):
        g=(st_+(q if up_ else -q))%12;y=years(g,so,L)[4];e=datetime(t.year+y,t.month,t.day);rows.append([str(i+1),SIGNS[g],str(y),f"{t.year} to {e.year}"]);t=e
    T["nar_"+n]=rows;F[n]["nar_start"]=[SIGNS[st_],"forward" if up_ else "backward"]
# sub-periods of one chara period
v,L,so,a=ch("rohan");_,_,o=chara("rohan")
s,t,e,y,_=[x for x in o if x[1].isoformat()<=TODAY<x[2].isoformat()][0];fw=((s+8)%12) in J.ODD_FOOTED;m=t;rows=[["Order","Sub-period sign","Length","From","To"]]
for i in range(1,13):
    q=(s+(i if fw else -i))%12;e2=m+(e-t)/12;rows.append([str(i),SIGNS[q],f"{y} months",nice(m),nice(e2)]);m=e2
T["chara_sub_rohan"]=rows
# ---------------------------------------------------------------- Krishnamurti
for n in P:
    c=kp.kp_chart(birth(n));sig=kp.significations(c);rw={r["planet"]:r for r in c["planets"]};own={p:[x["cusp"] for x in c["cusps"] if x["sign_lord"]==p] for p in NINE}
    T["cusp_"+n]=[["Cusp","Sign and degree","Sign lord","Star lord","Sub lord"]]+[[str(x["cusp"]),pos(x["longitude"]),x["sign_lord"],x["star_lord"],x["sub_lord"]] for x in c["cusps"]]
    T["kpl_"+n]=[["Planet","Sign and degree","House","Star lord","Sub lord"]]+[[p,pos(rw[p]["longitude"]),str(rw[p]["house"]),rw[p]["star_lord"],rw[p]["sub_lord"]] for p in NINE]
    T["sig_"+n]=[["Planet","Star lord","First grade: star lord sits in","Second grade: planet sits in","Third grade: star lord owns","Fourth grade: planet owns"]]+[[p,rw[p]["star_lord"],str(rw[rw[p]["star_lord"]]["house"]),str(rw[p]["house"]),J_(own[rw[p]["star_lord"]]),J_(own[p])] for p in NINE]
    hr=[["House","First grade: in the star of a planet inside","Second grade: planet inside","Third grade: in the star of the lord","Fourth grade: the lord"]]
    for h in range(1,13):
        ins=[p for p in NINE if rw[p]["house"]==h];lord=c["cusps"][h-1]["sign_lord"]
        hr.append([str(h),J_(p for p in NINE if rw[p]["star_lord"] in ins),J_(ins),J_(p for p in NINE if rw[p]["star_lord"]==lord),lord])
    T["hsig_"+n]=hr;t_={h:[p for p in NINE if rw[p]["house"]==h] for h in range(1,13)}
    F[n]["kp_chart"]="lagna=%d t=%s"%(int(c["cusps"][0]["longitude"]//30)+1,";".join(f"{h}:{','.join(x)}" for h,x in t_.items() if x))
    F[n]["kp_judge"]={e:(lambda j:[j["cusp"],j["cusp_sub_lord"],j["sub_lord_signifies"],j["verdict"],j["timing_planets"]])(kp.judge(c,e)) for e in kp.EVENTS}
    F[n]["ayan"]=c["settings"]["ayanamsa_value"]
st=kp.sub_table()
def lords(l): z=kp.kp_lords(l+0.0001);return z["sign_lord"],z["star_lord"],z["sub_lord"]
for q in range(4):                        # 249 numbers in four tables, three signs each
    rows=[["Number","From","Sign lord","Star lord","Sub lord"]]
    for i,l in enumerate(st):
        if q*90<=l+1e-6<(q+1)*90: a_,b_,c_=lords(l);rows.append([str(i+1),pos(l+1e-6),a_,b_,c_])
    T[f"sub249_{q+1}"]=rows
VY={"Ketu":7,"Venus":20,"Sun":6,"Moon":10,"Mars":7,"Rahu":18,"Jupiter":16,"Saturn":19,"Mercury":17}
def ds(x): x=round(x*3600);return f"{x//3600}° {x%3600//60:02d}' {x%60:02d}\""
T["sublen"]=[["Sub lord","Years in the Vimshottari dasha","Length of its sub"]]+[[p,str(y),ds(y*40/3/120)] for p,y in VY.items()]
acc=0;rows=[["Sub lord","Starts at","Ends at"]]
for p,y in VY.items(): x=y*40/3/120;rows.append([p,ds(acc),ds(acc+x)]);acc+=x
T["ashwini_sub"]=rows
def ruling(name,when,la,lo):
    r=KT.ruling_planets(when,la,lo);R=r["ruling"];lab={"day_lord":"Lord of the weekday","moon_sign_lord":"Lord of the Moon's sign","moon_star_lord":"Lord of the Moon's nakshatra","moon_sub_lord":"Lord of the Moon's sub","lagna_sign_lord":"Lord of the rising sign","lagna_star_lord":"Lord of the rising nakshatra","lagna_sub_lord":"Lord of the rising sub"}
    T[name]=[["Place in the list","Planet"]]+[[lab[k],v] for k,v in R.items()];F[name]=r
ruling("rp1",datetime(2026,12,22,11,0),28.6139,77.2090)
def horary(name,num,when,la,lo,ev):
    """Rising degree = start of the numbered sub; the other cusps follow from it (Placidus); planets stay at the moment of the question."""
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI);u=when-timedelta(hours=5.5);jd=swe.julday(u.year,u.month,u.day,u.hour+u.minute/60);ay=swe.get_ayanamsa_ut(jd);eps=swe.calc_ut(jd,swe.ECL_NUT)[0][0]
    want=(st[num-1]+ay+1e-4)%360;f=lambda r:(swe.houses_armc(r%360,la,eps,b"P")[1][0]-want+180)%360-180
    lo_=min(range(0,3600),key=lambda k:abs(f(k/10)))/10;x,y=lo_-.1,lo_+.1
    for _ in range(50):
        m=(x+y)/2
        if (f(x)<0)==(f(m)<0): x=m
        else: y=m
    cus=[(c-ay)%360 for c in swe.houses_armc(x%360,la,eps,b"P")[0][:12]];b=BirthData(when.year,when.month,when.day,when.hour,when.minute,5.5,la,lo);base={r["planet"]:dict(r) for r in kp.kp_chart(b)["planets"]}
    def house(l): return next(i+1 for i in range(12) if (l-cus[i])%360<(cus[(i+1)%12]-cus[i])%360)
    for p,r in base.items(): r["house"]=house(r["longitude"])
    c={"cusps":[{"cusp":i+1,"longitude":l,**kp.kp_lords(l)} for i,l in enumerate(cus)],"planets":list(base.values())};rw=base;t_={x:[p for p in NINE if rw[p]["house"]==x] for x in range(1,13)}
    T["hcusp_"+name]=[["Cusp","Sign and degree","Sign lord","Star lord","Sub lord"]]+[[str(x["cusp"]),pos(x["longitude"]),x["sign_lord"],x["star_lord"],x["sub_lord"]] for x in c["cusps"]]
    T["hpl_"+name]=[["Planet","Sign and degree","House","Star lord","Sub lord"]]+[[p,pos(rw[p]["longitude"]),str(rw[p]["house"]),rw[p]["star_lord"],rw[p]["sub_lord"]] for p in NINE]
    F["hor_"+name]={"chart":"lagna=%d t=%s"%(int(cus[0]//30)+1,";".join(f"{q}:{','.join(x)}" for q,x in t_.items() if x)),"sig":kp.significations(c),"judge":kp.judge(c,ev)}
Q=datetime(2026,12,22,11,0)
if "scan" in sys.argv:
    for ev in ("loan_get","job_career","property_home"):
        for num in range(1,250,3):
            horary("x",num,Q,28.6139,77.2090,ev);j=F["hor_x"]["judge"];print(ev,num,j["cusp_sub_lord"],j["sub_lord_signifies"],j["score"])
    sys.exit()
for nm,num,ev in (("jobyes",25,"job_career"),("jobno",88,"job_career"),("loan",58,"loan_get")): horary(nm,num,Q,28.6139,77.2090,ev)
# ---------------------------------------------------------------- Nadi
FR={"Sun":["Moon","Mars","Jupiter"],"Moon":["Sun","Mercury"],"Mars":["Sun","Moon","Jupiter"],"Mercury":["Sun","Venus"],"Jupiter":["Sun","Moon","Mars"],"Venus":["Mercury","Saturn"],"Saturn":["Mercury","Venus"]}
for n in P:
    v,L,so,a=ch(n);rows=[["Planet","Sign","Same direction group","Second from it","Twelfth from it","Seventh from it"]]
    for p in NINE:
        g=lambda ks:J_(q for q in NINE if q!=p and (so[q]-so[p])%12 in ks);rows.append([p,SIGNS[so[p]],g((0,4,8)),g((1,)),g((11,)),g((6,))])
    T["nadi_"+n]=rows;F[n]["exch"]=[(p,q) for i,p in enumerate(NINE[:7]) for q in NINE[i+1:7] if SIGN_LORD[so[p]]==q and SIGN_LORD[so[q]]==p]
    F[n]["nadi_deg"]={p:dms(L[p]) for p in NINE};F[n]["empty_after"]=[p for p in NINE if not any((so[q]-so[p])%12==11 for q in NINE)]
# the sign at the end of the Indian day, so the date is the day on which the planet changes sign in India
def tl(p,d): j=swe.julday(d.year,d.month,d.day,18.5);swe.set_sid_mode(swe.SIDM_LAHIRI);return swe.calc_ut(j,p,swe.FLG_MOSEPH|swe.FLG_SIDEREAL)[0][0]
for nm,p in (("Jupiter",swe.JUPITER),("Saturn",swe.SATURN)):
    rows=[["Sign entered","Date"]];d=datetime(2026,1,1);s0=int(tl(p,d)//30)
    while d<datetime(2033,1,1):
        d+=timedelta(days=1);s=int(tl(p,d)//30)
        if s!=s0: rows.append([SIGNS[s],nice(d)]);s0=s
    T["ingress_"+nm]=rows
rows=[["Round","Age when it begins","When it begins for Rohan"]];v,L,so,a=ch("rohan");s=so["Jupiter"];d=birth_dt("rohan");i=1;rows.append(["1","0",nice(d)]);last=d
while i<6:
    d+=timedelta(days=1)
    if (d-last).days>3000 and int(tl(swe.JUPITER,d)//30)==s: i+=1;rows.append([str(i),str(int((d-birth_dt("rohan")).days/365.25)),nice(d)]);last=d
T["jup_rounds_rohan"]=rows
# ---------------------------------------------------------------- Lal Kitab
W={1.0:"full",0.5:"half",0.25:"quarter"}
for n in P:
    v,L,so,a=ch(n);A=LK.analyse_teva(v,birth_dt(n),datetime.fromisoformat(TODAY));tv=A["teva"]
    F[n]["teva"]="lagna=1 t="+";".join(f"{h}:{','.join(x)}" for h,x in tv.items() if x);F[n]["lk"]={k:A[k] for k in ("sleeping_planets","sleeping_houses","nabalig","dharmi","andha","lk_dasha_now","running_year")}
    ho={p:h for h,x in tv.items() for p in x}
    T["lk_"+n]=[["Planet","House","In its fixed house","It looks at","Awake or asleep"]]+[[p,str(ho[p]),"yes" if ho[p] in LK_PAKKA_GHAR.get(p,[]) else "no",J_(f"house {t} ({W[w]})" for t,w in LK.DRISHTI.get(ho[p],[])),"asleep" if p in A["sleeping_planets"] else "awake"] for p in NINE]
    age=(datetime.fromisoformat(TODAY)-birth_dt(n)).days//365;F[n]["age_run"]=age+1
    T["lk1_"+n]=[["Planet","Birth house","Running year divided by the house","Remainder","House for the year"]]+[[p,str(ho[p]),f"{age+1} divided by {ho[p]}",str((age+1)%ho[p]),str((age+1)%ho[p] or ho[p])] for p in NINE]
def cycle(n):
    t=birth_dt(n);R=[["Planet","Years","From","To"]];i=0
    while i<18: p,y=LK.LK_DASHA[i%9];e=datetime(t.year+y,t.month,t.day);R.append([p,str(y),nice(t),nice(e)]);t=e;i+=1
    return R
T["lk35_rohan"]=cycle("rohan")
T["lk_year4"]=[["Birth house"]+[str(i) for i in range(1,13)]]+[[f"Year {y}"]+[str(x) for x in r] for y,r in LK.VARSHPHAL_ROWS.items()]
# ---------------------------------------------------------------- Vastu
def ay(name,l,b,star):
    r=VL.ayadi(l,b,"hasta",star);I=r["items"];T[name]=None;F[name]=r
ay("ayadi_1",20,14,"Chitra");ay("ayadi_2",21,15,"Chitra")
for l in range(16,31):
    for b in range(11,l+1):
        r=VL.ayadi(l,b,"hasta","Chitra")
        if r["good_count"]==r["judged"]: F.setdefault("ayadi_all_good",[]).append((l,b))
T["padas"]=[["Number","East side","South side","West side","North side"]]+[[str(i+1)]+[VL.PADAS[x][i] for x in "ESWN"] for i in range(8)]
# ---------------------------------------------------------------- Prashna
def pr(name,q,when,la,lo):
    r=PR.prashna(q,when,la,lo);b=BirthData(when.year,when.month,when.day,when.hour,when.minute,5.5,la,lo);v=vedic_chart(b);L={p["name"]:p["longitude"] for p in v["planets"]};so={k:int(x//30) for k,x in L.items()};a=SIGNS.index(v["lagna"]["sign"])
    t_={h:[p for p in NINE if hs(so[p],a)==h] for h in range(1,13)}
    T["pr_"+name]=[["Planet","Sign and degree","House"]]+[["Rising sign",pos(v["lagna"]["longitude"]),"1"]]+[[p,pos(L[p])+(" (retrograde)" if next(x for x in v["planets"] if x["name"]==p)["retrograde"] and p not in("Rahu","Ketu") else ""),str(hs(so[p],a))] for p in NINE]
    F["pr_"+name]={"chart":f"lagna={a+1} t="+";".join(f"{h}:{','.join(x)}" for h,x in t_.items() if x),"res":r,"nl":SIGNS[navamsa_sign(v["lagna"]["longitude"])]};return L,v
D=(28.6139,77.2090)
L1,v1=pr("keys","Where are my lost keys?",datetime(2026,12,22,11,0),*D);pr("trip","Will my work trip happen?",datetime(2026,12,24,9,30),*D);pr("job","Will I get the job I interviewed for?",datetime(2026,12,23,16,20),*D);pr("lent","Will I get my money back from my friend?",datetime(2026,12,26,13,10),*D)
# sphutas for the keys question
import classical as CL
try:
    b=BirthData(2026,12,22,11,0,5.5,*D);sp=CL.special_lagnas(b);F["special_keys"]={k:(x if not isinstance(x,dict) else x.get("longitude",x)) for k,x in sp.items()}
    F["gul"]=CL.upagrahas(b,v1);g=F["gul"]["Gulika"]["longitude"];a_=v1["lagna"]["longitude"];mo=L1["Moon"];su=L1["Sun"];ra=L1["Rahu"]
    r_=lambda n,h,x:[n,h,f"{x:.2f}",f"{x%360:.2f}",pos(x)]
    T["sphuta"]=[["Point","How it is made","Sum in degrees","After removing full circles","Place"],r_("Trisphuta","rising degree + Moon + Gulika",a_+mo+g),r_("Chatusphuta","trisphuta + Sun",a_+mo+g+su),r_("Panchasphuta","chatusphuta + Rahu",a_+mo+g+su+ra),r_("Prana sphuta","5 times the rising degree + Gulika",5*a_+g),r_("Deha sphuta","8 times the Moon + Gulika",8*mo+g),r_("Mrityu sphuta","7 times Gulika + Sun",7*g+su)]
    T["sph_in"]=[["Part","Degrees from the start of Aries","Place"]]+[[n,f"{x:.2f}",pos(x)] for n,x in (("Rising degree",a_),("Moon",mo),("Gulika",g),("Sun",su),("Rahu",ra))]
except Exception as e: F["sph_err"]=repr(e)
# ---------------------------------------------------------------- numbers
import numbers_more as NM
from links import mulank,bhagyank
for n in P:
    y,m,d=P[n][:3];g=NM.lo_shu(y,m,d,add_core=False);F[n]["num"]={"date":f"{d}/{m}/{y}","m":mulank(d),"b":bhagyank(y,m,d),"grid":g.get("grid"),"missing":g.get("missing")}
T["num_all"]=[["Person","Birth date","Mulank","Bhagyank","Missing numbers"]]
for n in ("rohan","meera","kabir","tara","riya","arjun"):
    y,m,d=P[n][:3];g=NM.lo_shu(y,m,d);T["lo_"+n]=[["Left","Middle","Right"]]+[[c if c!="-" else "empty" for c in r] for r in g["grid"]];F[n]["num2"]={"grid":g["grid"],"missing":g["missing"],"digits":g["digits_used"],"planes":[p["plane"] for p in g["planes_complete"]],"py27":NM.personal_numbers(m,d,__import__("datetime").date(2027,6,1))["personal_year"]}
    T["num_all"].append([n.capitalize(),nice(datetime(y,m,d)),str(mulank(d)),str(bhagyank(y,m,d)),J_(g["missing"])])
# ---------------------------------------------------------------- birth time correction for Arjun
from chart import NAKSHATRAS
rows=[["Evening","Rising degree","Navamsha","Kunda nakshatra","Star lord","Sub lord"]];y,m,d,_,_,la,lo,pl=P["arjun"]
for q in range(18*60-1,18*60+32,2):
    b=BirthData(y,m,d,q//60,q%60,5.5,la,lo,place=pl);x=vedic_chart(b)["lagna"]["longitude"];swe.set_sid_mode(swe.SIDM_KRISHNAMURTI);kx=[c for c in kp.kp_chart(b)["cusps"]][0];rows.append([f"{q//60-12}:{q%60:02d}",pos(x),SIGNS[navamsa_sign(x)],NAKSHATRAS[int((x*81)%360//(40/3))],kx["star_lord"],kx["sub_lord"]])
T["rect"]=[[c.replace(" ","\u00a0") if i==1 else c for i,c in enumerate(r)] for r in rows]
# ---------------------------------------------------------------- mundane
def tchart(when,la=28.6139,lo=77.2090):
    b=BirthData(when.year,when.month,when.day,when.hour,when.minute,5.5,la,lo);v=vedic_chart(b);L={p["name"]:p["longitude"] for p in v["planets"]};a=SIGNS.index(v["lagna"]["sign"]);so={k:int(x//30) for k,x in L.items()}
    t={h:[p for p in NINE if hs(so[p],a)==h] for h in range(1,13)};return v,L,so,a,"lagna=%d t=%s"%(a+1,";".join(f"{h}:{','.join(x)}" for h,x in t.items() if x))
def cross(f,t0,step=1/24):
    j=t0
    while not (f(j)<0<=f(j+step) and abs(f(j))<30): j+=step
    lo_,hi=j,j+step
    for _ in range(40):
        m_=(lo_+hi)/2
        if f(m_)<0: lo_=m_
        else: hi=m_
    return hi
def sl(p,j): swe.set_sid_mode(swe.SIDM_LAHIRI);return swe.calc_ut(j,p,swe.FLG_MOSEPH|swe.FLG_SIDEREAL)[0][0]
def ist(j): y,m,d,h=swe.revjul(j+5.5/24);return datetime(y,m,d)+timedelta(hours=h)
W_=lambda x:(x+180)%360-180
nm=ist(cross(lambda j:W_(sl(1,j)-sl(0,j)),swe.julday(2027,3,25,0)));mi=ist(cross(lambda j:W_(sl(0,j)),swe.julday(2027,4,10,0)));ar=ist(cross(lambda j:W_(sl(0,j)-200/3),swe.julday(2027,6,15,0)))
for k,w in (("newyear",nm),("mesha",mi),("ardra",ar),("india",datetime(1947,8,15,0,0))):
    v,L,so,a,c=tchart(w if k in("india","newyear") else w+timedelta(minutes=1));F["mun_"+k]={"when":str(w),"day":w.strftime("%A"),"chart":c,"asc":pos(v["lagna"]["longitude"]),"star":{p:NAKSHATRAS[int(L[p]//(40/3))] for p in NINE}}
    T["mun_"+k]=[["Planet","Sign and degree","House"]]+[["Rising sign",pos(v["lagna"]["longitude"]),"1"]]+[[p,pos(L[p]),str(hs(so[p],a))] for p in NINE]
YD=[(p,y*3) for p,y in VY.items()];T["yeardasha"]=[["Planet","Years in the life dasha","Days in a year chart"]]+[[p,str(y),str(y*3)] for p,y in VY.items()]
# ---------------------------------------------------------------- Sarvatobhadra: what each planet pierces
RIM=["Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha".split(),["Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha"],["Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Abhijit","Shravana"],["Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati","Ashwini","Bharani"]]
RING=[RIM,[x.split() for x in ("a v k h d","m t p r t.","n y bh j kh","g s d. ch l")],[["Taurus","Gemini","Cancer"],["Leo","Virgo","Libra"],["Scorpio","Sagittarius","Capricorn"],["Aquarius","Pisces","Aries"]],[["Nanda"],["Bhadra"],["Jaya"],["Rikta"]]]
VOW=[x.split() for x in ("a aa i ii","u uu ri rii","lri lrii e ai","o au am ah")];G={}
for q,R_ in enumerate(RING):
    e=8-q
    for i,x in enumerate(R_[0]): G[(q,q+1+i)]=x
    for i,x in enumerate(R_[1]): G[(q+1+i,e)]=x
    for i,x in enumerate(R_[2]): G[(e,e-1-i)]=x
    for i,x in enumerate(R_[3]): G[(e-1-i,q)]=x
    for i,rc in enumerate([(q,q),(q,e),(e,e),(e,q)]): G[rc]="vowel "+VOW[q][i]
G[(4,4)]="Purna"
def rays(star):
    (r,c)=next(k for k,x in G.items() if x==star and (k[0] in (0,8) or k[1] in (0,8)));inw=(1,0) if r==0 else (-1,0) if r==8 else (0,1) if c==0 else (0,-1);out={}
    for nm_,dv in (("front",inw),("one side",(inw[0]+inw[1],inw[1]+inw[0])),("other side",(inw[0]-inw[1],inw[1]-inw[0]))):
        rr,cc=r+dv[0],c+dv[1];z=[]
        while 0<=rr<9 and 0<=cc<9: z.append(G[(rr,cc)]);rr+=dv[0];cc+=dv[1]
        out[nm_]=z
    return out
v,L,so,a,c=tchart(datetime(2026,12,22,11,0));NK=[x for x in NAKSHATRAS]
def star28(l):
    if 276+40/60<=l<280+54/60: return "Abhijit"
    return NK[int(l//(40/3))]
T["sbc_rays"]=[["Nakshatra of the planet","Straight line","One slanting line","Other slanting line"]]+[[s_,J_(rays(s_)["front"]),J_(rays(s_)["one side"]),J_(rays(s_)["other side"])] for side in RIM for s_ in side]
T["sbc_now"]=[["Planet","Nakshatra","Nakshatra straight across"]]+[[p,star28(L[p]),rays(star28(L[p]))["front"][-1]] for p in NINE]
F["sbc_hit_Chitra"]={k:[p for p in NINE if k in sum(rays(star28(L[p])).values(),[])] for k in ("Chitra","r","Virgo")};F["sbc_now_rays"]={p:[star28(L[p]),rays(star28(L[p]))] for p in NINE}
# ---------------------------------------------------------------- three more questions, nadiamsha, the western chart
pr("exam","Will I pass the exam?",datetime(2026,12,30,7,45),*D);pr("theft","Will my stolen bicycle be found?",datetime(2027,1,5,9,0),*D);pr("flat","Will I be able to buy this flat?",datetime(2027,1,4,15,30),*D)
def nadi_no(l):
    """Deva Keralam III (Venkatesa) 5729-5730: movable signs count forward, fixed signs backward, dual signs from the 76th."""
    i=int((l%30)/0.2)+1;s=int(l//30)%3;return i if s==0 else 151-i if s==1 else (i+74)%150+1
def dms2(x): x=x%30;s=round(x*3600);return f"{s//3600}° {s%3600//60:02d}' {s%60:02d}\""
rows=[["Birth time","Rising degree","Part from the start of the sign","Number of the nadiamsha"]]
y,m,d,h,mi,la,lo,_=P["rohan"]
for k in range(-2,3):
    b=datetime(y,m,d,h,mi)+timedelta(minutes=k);l=vedic_chart(BirthData(b.year,b.month,b.day,b.hour,b.minute,5.5,la,lo))["lagna"]["longitude"]
    rows.append([f"{b.hour%12 or 12}:{b.minute:02d}",f"{SIGNS[int(l//30)]} {dms2(l)}",str(int((l%30)/0.2)+1),str(nadi_no(l))])
T["nadiamsa_rohan"]=rows
u=datetime(y,m,d,h,mi)-timedelta(hours=5.5);jd=swe.julday(u.year,u.month,u.day,u.hour+u.minute/60);W10=[("Sun",swe.SUN),("Moon",swe.MOON),("Mercury",swe.MERCURY),("Venus",swe.VENUS),("Mars",swe.MARS),("Jupiter",swe.JUPITER),("Saturn",swe.SATURN),("Uranus",swe.URANUS),("Neptune",swe.NEPTUNE),("Pluto",swe.PLUTO)]
swe.set_sid_mode(swe.SIDM_LAHIRI);ay_=swe.get_ayanamsa_ut(jd);tr={n:swe.calc_ut(jd,k,swe.FLG_MOSEPH)[0][0] for n,k in W10};asc_,mc_=swe.houses(jd,la,lo,b"P")[1][:2]
W={**tr,"Rising degree":asc_,"Midheaven":mc_}
T["west_rohan"]=[["Point","Place in this course","Place in a western chart"]]+[[n,pos(x-ay_),pos(x)] for n,x in W.items()]
ASPW=((0,8,"conjunction"),(60,4,"sextile"),(90,6,"square"),(120,6,"trine"),(180,8,"opposition"));F["west_asp"]=[]
names=list(tr)
for i,a_ in enumerate(names):
    for b_ in names[i+1:]:
        g=abs((tr[a_]-tr[b_]+180)%360-180)
        for x,o_,nm in ASPW:
            if abs(g-x)<=o_: F["west_asp"].append([a_,b_,nm,round(g,1),round(abs(g-x),1)])
F["west"]={"ayan":ay_,**{n:pos(x) for n,x in W.items()}}
if __name__=="__main__":
    json.dump({"T":{k:v for k,v in T.items() if v},"F":F},open(H+"/facts.json","w"),indent=0,default=str,ensure_ascii=False)
    print(len(T),"tables")
