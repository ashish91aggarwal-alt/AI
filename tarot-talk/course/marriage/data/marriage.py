"""Works out every marriage fact used in this course for each person in people.json: Navamsha, Upapada, Darakaraka, Mangal check,
7th cusp sub lord, marriage periods and Jupiter windows. Writes marriage.json.  Needs charts.json and score.json.  Usage: python marriage.py [folder with people.json]"""
import sys,os,json
from datetime import datetime,timedelta,date
H=os.path.dirname(os.path.abspath(__file__));E=os.path.join(H,"../../../astro-engine");sys.path[:0]=[E+"/engine",E+"/rules"]
from chart import BirthData,vedic_chart,kp_chart,navamsa_sign,SIGNS
import jaimini as J,matching as MT,swisseph as swe
from strength import ashtakavarga
H=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else H
P=json.load(open(H+"/people.json"));SC=json.load(open(H+"/score.json"))
LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
def d9deg(l):return (l*9)%30
swe.set_sid_mode(swe.SIDM_LAHIRI)
def pos(d,pl):return swe.calc_ut(swe.julday(d.year,d.month,d.day,18.49),pl,swe.FLG_SWIEPH|swe.FLG_SIDEREAL)[0][0]
D0,D1=date(2026,12,22),date(2032,12,31)
def runs(pl):
    out=[];d=D0;s=int(pos(d,pl)//30);st=d
    while d<D1:
        d+=timedelta(1);n=int(pos(d,pl)//30)
        if n!=s:out.append([s,str(st),str(d)]);s,st=n,d
    out.append([s,str(st),str(D1)]);return out
GO={"Jupiter":runs(swe.JUPITER),"Saturn":runs(swe.SATURN),"Rahu":runs(swe.MEAN_NODE)}
# the pratyantar dashas (third level) from the day of the book to the middle of 2028
TODAY="2026-12-22"
def levels(c,moon,utc):
    from chart import vimshottari as V
    return dict(pd=[[M["lord"],a["lord"],p["lord"],p["start"],p["end"]] for M in V(moon,utc,levels=3)["mahadashas"] for a in M["sub"] for p in a["sub"] if p["end"]>TODAY and p["start"]<"2028-07-01"])
out={}
for k,t in P.items():
    if k[0]=="_":continue
    y,m,d,h,mi,la,lo,pl=t;b=BirthData(y,m,d,h,mi,5.5,la,lo,place=pl);c=vedic_chart(b);kp=kp_chart(b)
    lon={p["name"]:p["longitude"] for p in c["planets"]};L=SIGNS.index(c["lagna"]["sign"]);nl=navamsa_sign(c["lagna"]["longitude"])
    so={n:int(x//30) for n,x in lon.items()};nav={n:navamsa_sign(x) for n,x in lon.items()}
    s7=(L+6)%12;l7=LORD[s7];l2=LORD[(L+1)%12];ll=LORD[L];seen=lambda h:SC[k]["houses"][h-1]
    u=J.jaimini(c,datetime(y,m,d,h,mi)-timedelta(hours=5.5),"2026-12-22");ul=SIGNS.index(u["upapada"]["sign"]);l12=LORD[(L+11)%12]
    strong=[l7]+seen(7)["sits"]+seen(7)["sees"];rel={}
    def add(p,w):rel.setdefault(p,[]).append(w)
    add(l7,"7th lord")
    for p in seen(7)["sits"]:add(p,"in 7")
    for p in seen(7)["sees"]:add(p,"sees 7")
    add("Venus","ruler");add("Moon","ruler");add(l2,"2nd lord");add(LORD[so[l7]],"sign lord of 7L");add(LORD[nav[l7]],"D9 sign lord of 7L")
    for p in lon:
        if p!=l7 and so[p]==so[l7]:add(p,"with 7L")
    ads=[]
    for M in c["vimshottari"]["mahadashas"]:
        for a in M["sub"]:
            s,e=str(a["start"])[:10],str(a["end"])[:10]
            age=(date.fromisoformat(s)-date(y,m,d)).days/365.25
            if e>"2026-12-22" and s<"2033-01-01" or 20<age<36:ads.append([M["lord"],a["lord"],s,e,round(age,1),M["lord"] in rel,a["lord"] in rel])
    S1=(lon[ll]+lon[l7])%360;S2=(lon["Moon"]+lon[l7])%360
    cp=kp["cusps"][6];K={p["planet"]:p for p in kp["planets"]}
    import kp as KP;sig=KP.significations(kp)
    mk=MT.manglik(c)
    av=ashtakavarga({**so,"Lagna":L})
    # simple Upapada: one lord for each sign. Count from house 12 to its lord, then the same count again
    s12=(L+11)%12;p12=so[LORD[s12]];n12=(p12-s12)%12;u0=(p12+n12)%12;ulm=u0
    if u0 in(s12,(s12+6)%12):ulm=(u0+9)%12
    asp={"Mars":(4,7,8),"Jupiter":(5,7,9),"Saturn":(3,7,10)}
    def look(sign):
        sit=[p for p in so if so[p]==sign];see=[p for p in so if p not in("Rahu","Ketu") and p not in sit and (sign-so[p])%12+1 in asp.get(p,(7,))]
        soft=["Jupiter","Venus"]+(["Moon"] if SC[k]["waxing"] else []);own=LORD[sign]
        g=[p for p in sit+see if p in soft or p==own];h=[p for p in sit+see if p in("Mars","Saturn","Rahu","Ketu") and p!=own]
        return dict(sign=sign,sit=sit,see=see,good=g,hard=h,v=1 if g and not h else -1 if h and not g else 0)
    PL={p["p"]:p for p in SC[k]["planets"]};val=lambda p:{"strong":1,"middle":0,"weak":-1}[PL[p]["res"]]
    EX=dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6)
    def d9v(p):
        n=nav[p]
        return ("debilitated",-1) if EX[p]==(n+6)%12 else ("exalted",1) if EX[p]==n else ("own",1) if LORD[n]==p else ("vargottama",1) if so[p]==n else ("other",0)
    n7l=LORD[(nl+6)%12];dv=d9v(l7);dv2=d9v(n7l)
    card=dict(h7=look(s7),l7=[l7,val(l7)],ven=val("Venus"),jup=val("Jupiter"),moon=look((so["Moon"]+6)%12),d9=[dv,n7l,dv2,max(dv[1],dv2[1]) if max(dv[1],dv2[1])>0 else min(dv[1],dv2[1])],ul2=look((ulm+1)%12))
    v1=sum(x>0 for x in(card["h7"]["v"],card["l7"][1],card["ven"]))>=2;v2=card["d9"][3]>0
    # windows: running antardasha lord linked with marriage, Jupiter in trine from the 7th lord's sign or Navamsha sign
    tr=lambda s:{s,(s+4)%12,(s+8)%12};JS=tr(so[l7]);JN=tr(nav[l7]);win=[]
    for M,a,s,e,age,ml,al in ads:
        if e<="2026-12-22" or not al:continue
        for g,gs,ge in GO["Jupiter"]:
            x,z=max(s,gs,"2026-12-22"),min(e,ge)
            if x<z and (g in JS or g in JN):win.append([M,a,x,z,ml,g,g in JS,g in JN])
    near=[w for w in win if w[2]<"2028-12-22"];v3=bool(near)
    # Mangal dosha, with the four exceptions taught in the course
    mh={"rising":(so["Mars"]-L)%12+1,"Moon":(so["Mars"]-so["Moon"])%12+1,"Venus":(so["Mars"]-so["Venus"])%12+1};ms=so["Mars"];BAD=(1,2,4,7,8,12)
    HS={1:(0,),12:(8,),4:(7,),7:(1,),8:(10,)};ex=[]
    if ms in(0,7,9):ex.append("own")
    if L in(3,4):ex.append("ruler")
    if so["Jupiter"]==ms or (ms-so["Jupiter"])%12+1 in(5,7,9):ex.append("jupiter")
    if any(ms in HS.get(h,()) for h in mh.values()):ex.append("pair")
    simple=dict(ulm=ulm,uln=n12+1,ul0=u0,ulp=p12,s12=s12,card=card,votes=[v1,v2,v3],win=win,mars=dict(h=mh,sign=ms,has=[f for f,h in mh.items() if h in BAD],ex=ex))
    # images of houses 1 and 7 (Arudha Lagna and A7) with the same simple count as the Upapada, and the points of Venus sign by sign
    def image(st):
        q=so[LORD[st]];z=(2*q-st)%12
        return (z+9)%12 if z in(st,(st+6)%12) else z
    simple["a7s"]=image(s7);simple["al"]=image(L);simple["vpts"]=av["bav"]["Venus"]
    simple["lon"]={n:round(x,4) for n,x in lon.items()}|{"rising":round(c["lagna"]["longitude"],4)}
    simple["dasha"]=levels(c,lon["Moon"],datetime(y,m,d,h,mi)-timedelta(hours=5.5))
    out[k]=simple|dict(lagna=L,s7=s7,l7=l7,l7house=(so[l7]-L)%12+1,l7sign=so[l7],l7nav=nav[l7],navL=nl,nav={n:[x,(x-nl)%12+1,round(d9deg(lon[n]),1)] for n,x in nav.items()},
      nav7=(nl+6)%12,nav7lord=LORD[(nl+6)%12],vargottama=[n for n in lon if so[n]==nav[n]],ul=ul,ulhouse=(ul-L)%12+1,ullord=LORD[ul],l12=l12,l12sign=so[l12],a7=SIGNS.index(u["arudha_padas"]["A7"]["sign"]),
      dk=u["chara_karakas"][6]["planet"],dkdeg=[[x["planet"],round(lon[x["planet"]]%30,6)] for x in u["chara_karakas"]],
      moon7=(so["Moon"]+6)%12,rel=rel,ads=ads,sum1=[ll,l7,round(lon[ll],2),round(lon[l7],2),round(S1,2),SIGNS[int(S1//30)]],sum2=[round(lon["Moon"],2),round(S2,2),SIGNS[int(S2//30)]],
      mang={x:mk[x] for x in("from_lagna","from_moon","from_venus","manglik_status")}|{"cancel":[(z["rule"],z["frame"],z["strength"]) for z in mk["manglik_cancellations"]]},
      kp7=dict(cusp=cp.get("longitude"),sign=cp.get("sign"),lord=cp["sign_lord"],star=cp.get("star_lord"),sub=cp["sub_lord"],sig=sig[cp["sub_lord"]]),sav=av["sav"] if isinstance(av["sav"],list) else av["sav"])
out["_go"]=GO
# Navamsha charts, charts counted from the Moon and Upapada charts are added to charts.json, so that the book can draw them
CH=json.load(open(H+"/charts.json"));CH={k:v for k,v in CH.items() if "_" not in k}
def pack(k,base,pos):return dict(birth=CH[k]["birth"],lagna=dict(sign=SIGNS[base]),planets=[dict(name=n,sign=SIGNS[x],house=(x-base)%12+1) for n,x in pos.items()])
for k,v in list(out.items()):
    if k[0]=="_":continue
    pp={p["name"]:SIGNS.index(p["sign"]) for p in CH[k]["planets"]}
    CH[k+"_d9"]=pack(k,v["navL"],{n:x[0] for n,x in v["nav"].items()});CH[k+"_moon"]=pack(k,pp["Moon"],pp);CH[k+"_ul"]=pack(k,v["ulm"],pp)
json.dump(CH,open(H+"/charts.json","w"),indent=0)
json.dump(out,open(H+"/marriage.json","w"),indent=0,default=str);print(len(out)-1)
