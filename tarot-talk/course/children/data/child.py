"""Works out every fact about children used in this course for each person in people.json: the children card, Saptamsha, Putrakaraka,
Beeja and Kshetra points, Jupiter's dots, the fifth cusp of KP, linked periods and favourable windows. Writes child.json and adds
the Saptamsha, Moon and "child seen from house 5" charts to charts.json.  Needs charts.json and score.json.
Usage: python child.py [folder]      python child.py count   (how common the difficult lines are, 2,000 random births)"""
import sys,os,json,random
from datetime import datetime,timedelta,date
H=os.path.dirname(os.path.abspath(__file__));E=os.environ.get("ASTRO_ENGINE",os.path.join(H,"../../../astro-engine"));K_=os.environ.get("COURSE_KIT",os.path.join(H,"../../kit"));sys.path[:0]=[E+"/engine",E+"/rules",K_]
from chart import BirthData,vedic_chart,kp_chart,navamsa_sign,SIGNS
import jaimini as J,swisseph as swe,kp as KP
from strength import ashtakavarga,d7
from notes_layer import bija_kshetra
from score import chart as score_chart,LORD,EX,FRIEND,ENEMY
NOW="2026-12-22";END="2032-12-31";ASP={"Mars":(4,7,8),"Jupiter":(5,7,9),"Saturn":(3,7,10)};HARD=("Mars","Saturn","Rahu","Ketu")
swe.set_sid_mode(swe.SIDM_LAHIRI)
def pos(d,pl,ut=6.5):return swe.calc_ut(swe.julday(d.year,d.month,d.day,ut),pl,swe.FLG_SWIEPH|swe.FLG_SIDEREAL)[0][0]
def runs(pl):
    out=[];d=date(2026,12,22);s=int(pos(d,pl)//30);st=d
    while d<date(2032,12,31):
        d+=timedelta(1);n=int(pos(d,pl,18.49)//30)   # the end of the day in India, so a change of sign gets its own date
        if n!=s:out.append([s,str(st),str(d)]);s,st=n,d
    return out+[[s,str(st),END]]
def touch(pl,frm,to):return (to-frm)%12+1 in (1,)+ASP[pl]
def eyes(p,so,sign):return p not in("Rahu","Ketu") and so[p]!=sign and (sign-so[p])%12+1 in ASP.get(p,(7,))
def look(sign,so,wax,aspects=True):
    """A house: +1 when only helpers touch it, -1 when only hard planets touch it, 0 when both or nobody does. The owner always counts as a helper."""
    sit=[p for p in so if so[p]==sign];see=[p for p in so if eyes(p,so,sign)] if aspects else []
    soft=["Jupiter","Venus"]+(["Moon"] if wax else [])
    g=[p for p in sit+see if p in soft or p==LORD[sign]];h=[p for p in sit+see if p in HARD and p!=LORD[sign]]
    return dict(sign=sign,sit=sit,see=see,good=g,hard=h,v=1 if g and not h else -1 if h and not g else 0)
def lord7(p,z,base):
    """A lord in the Saptamsha: sign mark plus house mark, never above +1 or below -1."""
    s=z[p];h=(s-base)%12+1;w="exalted" if EX[p]==s else "debilitated" if EX[p]==(s+6)%12 else "own" if LORD[s]==p else "other"
    a={"exalted":1,"own":1,"debilitated":-1,"other":0}[w];b=-1 if h in(6,8,12) else 1 if h in(1,4,5,7,9,10,11) else 0
    return dict(p=p,sign=s,house=h,state=w,v=max(-1,min(1,a+b)))
def marks(c,sc):
    lon={p["name"]:p["longitude"] for p in c["planets"]};L=int(c["lagna"]["longitude"]//30);so={n:int(x//30) for n,x in lon.items()};z={n:d7(x) for n,x in lon.items()};b=d7(c["lagna"]["longitude"])
    PL={p["p"]:p for p in sc["planets"]};val=lambda p:{"strong":1,"middle":0,"weak":-1}[PL[p]["res"]];s5=(L+4)%12;l5=LORD[s5];w=sc["waxing"]
    h5=look(s5,so,w);m5=look((so["Moon"]+4)%12,so,w);j5=look((so["Jupiter"]+4)%12,so,w);r=look(b,z,w,False);f=look((b+4)%12,z,w,False);rl=lord7(LORD[b],z,b);fl=lord7(LORD[(b+4)%12],z,b)
    v1=3*val(l5)+2*h5["v"]+2*val("Jupiter")+m5["v"];v2=r["v"]+2*rl["v"]+f["v"]+2*fl["v"]
    return dict(lagna=L,s5=s5,l5=l5,l5house=PL[l5]["house"],l5sign=so[l5],h5=h5,l5v=val(l5),jup=val("Jupiter"),m5=m5,j5=j5,z=z,zL=b,zr=r,zf=f,zrl=rl,zfl=fl,t1=v1,t2=v2,v1=v1>=2,v2=v2>=2),lon,so
def links(m,so,sc):
    rel={}
    def add(p,w):rel.setdefault(p,[]).append(w)
    add(m["l5"],"lord5")
    for p in m["h5"]["sit"]:add(p,"in5")
    for p in m["h5"]["see"]:add(p,"sees5")
    add("Jupiter","ruler");add(LORD[m["zL"]],"d7lord");add(LORD[(m["zL"]+4)%12],"d7lord5")
    for p in m["zf"]["sit"]:add(p,"d7in5")
    for p in so:
        if p!=m["l5"] and so[p]==so[m["l5"]]:add(p,"with5")
    return rel
def full(t):
    y,m,d,h,mi,la,lo,pl=t;b=BirthData(y,m,d,h,mi,5.5,la,lo,place=pl);return b,vedic_chart(b)
def slim(c):return dict(lagna=dict(sign=c["lagna"]["sign"]),planets=[dict(name=p["name"],sign=p["sign"],house=p["house"],deg=round(p["longitude"]%30,1),retrograde=p["retrograde"]) for p in c["planets"]])
def main(folder):
    P=json.load(open(folder+"/people.json"));SC=json.load(open(folder+"/score.json"));GO={"Jupiter":runs(swe.JUPITER),"Saturn":runs(swe.SATURN)};out={}
    for k,t in P.items():
        if k[0]=="_":continue
        b,c=full(t);born=date(*t[:3]);m,lon,so=marks(c,SC[k]);L=m["lagna"];rel=links(m,so,SC[k]);kp=kp_chart(b)
        ads=[]
        for M in c["vimshottari"]["mahadashas"]:
            for a in M["sub"]:
                s,e=str(a["start"])[:10],str(a["end"])[:10]
                ads.append([M["lord"],a["lord"],s,e,round((date.fromisoformat(s)-born).days/365.25,1),M["lord"] in rel,a["lord"] in rel])
        win=[]
        for M,a,s,e,age,ml,al in ads:
            if e<=NOW or s>=END or not al:continue
            for g,gs,ge in GO["Jupiter"]:
                x,q=max(s,gs,NOW),min(e,ge);w=[n for n,sg in(("h5",m["s5"]),("l5",m["l5sign"])) if touch("Jupiter",g,sg)]
                if x<q and w:
                    sat=[r[0] for r in GO["Saturn"] if r[1]<q and r[2]>x and any(touch("Saturn",r[0],sg) for sg in(m["s5"],m["l5sign"]))]
                    win.append([M,a,x,q,ml,g,w,bool(sat)])
        near=[w for w in win if w[2]<"2028-12-22"]
        u=J.jaimini(c,datetime(*t[:5])-timedelta(hours=5.5),NOW);ck=u["chara_karakas"];av=ashtakavarga({**so,"Lagna":L});jb=av["bav"]["Jupiter"];cp=kp["cusps"][4];sig=KP.significations(kp);bk=bija_kshetra(lon)
        S1=(lon["Sun"]+lon["Venus"]+lon["Jupiter"])%360;S2=(lon["Moon"]+lon["Mars"]+lon["Jupiter"])%360
        pk=next(x["planet"] for x in ck if x.get("karaka","").startswith("Putra")) if ck[0].get("karaka") else ck[4]["planet"]
        out[k]=m|dict(lon={n:round(x,4) for n,x in lon.items()}|{"rising":round(c["lagna"]["longitude"],4)},rel=rel,ads=ads,win=win,v3=bool(near),
          pk=pk,ck=[[x["planet"],round(lon[x["planet"]]%30,4)] for x in ck],jb=jb,jb5=jb[m["s5"]],jbj=jb[(so["Jupiter"]+4)%12],sav=av["sav"],sav5=av["sav"][m["s5"]],
          beeja=dict(lon=round(S1,2),sign=int(S1//30),nav=navamsa_sign(S1),ok=bk["bija_sphuta"]["favourable"]),kshetra=dict(lon=round(S2,2),sign=int(S2//30),nav=navamsa_sign(S2),ok=bk["kshetra_sphuta"]["favourable"]),
          kp5=dict(lon=cp.get("longitude"),sign=cp.get("sign"),star=cp.get("star_lord"),sub=cp["sub_lord"],sig=sig[cp["sub_lord"]]),
          d7edge=[SIGNS[d7((lambda q:q["lagna"]["longitude"])(vedic_chart(BirthData(*t[:3],(t[3]*60+t[4]+x)//60%24,(t[3]*60+t[4]+x)%60,5.5,t[5],t[6]))))] for x in(-10,-5,5,10)])
    out["_go"]=GO;out["_sky"]={n:round(pos(date(2026,12,22),p),2) for n,p in dict(Sun=swe.SUN,Moon=swe.MOON,Mars=swe.MARS,Mercury=swe.MERCURY,Jupiter=swe.JUPITER,Venus=swe.VENUS,Saturn=swe.SATURN,Rahu=swe.MEAN_NODE).items()};out["_sky"]["Ketu"]=round((out["_sky"]["Rahu"]+180)%360,2)   # the sky at noon in India on the reading date
    CH={k:v for k,v in json.load(open(folder+"/charts.json")).items() if "_" not in k}
    def pack(k,base,z):return dict(birth=CH[k]["birth"],lagna=dict(sign=SIGNS[base]),planets=[dict(name=n,sign=SIGNS[x],house=(x-base)%12+1) for n,x in z.items()])
    for k,v in out.items():
        if k[0]=="_":continue
        pp={p["name"]:SIGNS.index(p["sign"]) for p in CH[k]["planets"]}
        CH[k+"_d7"]=pack(k,v["zL"],v["z"]);CH[k+"_moon"]=pack(k,pp["Moon"],pp);CH[k+"_child"]=pack(k,v["s5"],pp);CH[k+"_child2"]=pack(k,(v["lagna"]+6)%12,pp)
    json.dump(CH,open(folder+"/charts.json","w"),indent=0);json.dump(out,open(folder+"/child.json","w"),indent=0,default=str);print(len(out)-1,"people")
def count(n=2000):
    """Random births of 1950 to 2010 in India, so that a student sees how common each line is."""
    R=random.Random(7);N={}
    for i in range(n):
        c=vedic_chart(BirthData(R.randint(1950,2010),R.randint(1,12),R.randint(1,28),R.randint(0,23),R.randint(0,59),5.5,R.uniform(9,32),R.uniform(70,92)));sc=score_chart(slim(c));m,lon,so=marks(c,sc);pl={p["p"]:p for p in sc["planets"]};h=m["h5"]
        T=dict(h5_hard_touch=bool(h["hard"]),h5_hard_sit=any(p in HARD for p in h["sit"]),h5_hard_only=h["v"]<0,h5_empty=not h["sit"],l5_6812=m["l5house"] in(6,8,12),l5_weak=m["l5v"]<0,jup_weak=m["jup"]<0,few=m["s5"] in(1,4,5,7),
          node5="Rahu" in h["sit"] or "Ketu" in h["sit"],sat5="Saturn" in h["sit"]+h["see"],mars5="Mars" in h["sit"]+h["see"],jup5="Jupiter" in h["sit"],vote1=m["v1"],vote2=m["v2"],both=m["v1"] and m["v2"],none=not m["v1"] and not m["v2"],neg=m["t1"]<=-2,
          l5_strong=m["l5v"]>0,beeja=bija_kshetra(lon)["bija_sphuta"]["favourable"],kshetra=bija_kshetra(lon)["kshetra_sphuta"]["favourable"],
          dual5=m["s5"]%3==2)
        T["any_hard"]=T["h5_hard_touch"] or T["l5_6812"] or T["l5_weak"] or T["jup_weak"] or T["few"]
        for k,v in T.items():N[k]=N.get(k,0)+v
    N={k:round(100*v/n) for k,v in N.items()};json.dump(dict(n=n,percent=N),open(H+"/count.json","w"),indent=0);print(N)
if __name__=="__main__":
    a=sys.argv[1] if len(sys.argv)>1 else H
    count() if a=="count" else main(os.path.abspath(a))
