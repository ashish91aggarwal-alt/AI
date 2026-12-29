"""Works out every career fact the course prints, from people.json, with the astro engine. Writes facts.json (read by en/facts.js and hi/facts.js).
With a folder it does the same for the people of the practice book and adds the counting rules of rules.py.
Needs pyswisseph.   Usage: python facts.py [folder] [--sheet]   (--sheet also prints one compact page per person for the writer)"""
import sys,os,json
from datetime import datetime,timedelta
HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get("ASTRO_ENGINE",os.path.join(HERE,"../../astro-engine"))
sys.path[:0]=[os.path.join(ENG,d) for d in("engine","rules")]
from chart import BirthData,vedic_chart,kp_chart,navamsa_sign,SIGNS,SIGN_LORD
from strength import ashtakavarga
import annual,strength as S,tajika_more as TM,vargas,jaimini as J,kp as KP,transits as T
DIR=next((os.path.abspath(a) for a in sys.argv[1:] if not a.startswith("-")),HERE)
from rules import rules
P=json.load(open(DIR+"/people.json"));P.pop("_today",None);CJ=json.load(open(DIR+"/charts.json"));SC=json.load(open(DIR+"/score.json"))
SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split();RANK=dict(strong=2,middle=1,weak=0)
def person(n,t):
    y,m,d,H,M,la,lo,pl=t;b=BirthData(y,m,d,H,M,5.5,la,lo,place=pl);v=vedic_chart(b);L={p["name"]:p["longitude"] for p in v["planets"]};asc=v["lagna"]["longitude"];s={k:int(x//30) for k,x in L.items()};a=int(asc//30)
    lord=lambda h,base=a:SIGN_LORD[(base+h-1)%12];o=dict(asc=round(asc%30,2),deg={k:round(x%30,2) for k,x in L.items()},sign={k:SIGNS[x] for k,x in s.items()},rising=SIGNS[a])
    o["tenths"]={}
    for ref,base in(("Rising",a),("Moon",s["Moon"]),("Sun",s["Sun"])):
        sg=(base+9)%12;l=SIGN_LORD[sg];nv=navamsa_sign(L[l]);o["tenths"][ref]=dict(sign=SIGNS[sg],lord=l,inside=[k for k in L if s[k]==sg],navSign=SIGNS[nv],part=int(L[l]%30//(10/3))+1,work=SIGN_LORD[nv])
    o["D9"]={k:SIGNS[navamsa_sign(x)] for k,x in L.items()};da=vargas.d10(asc);o["D10asc"]=SIGNS[da];o["D10"]={k:[SIGNS[vargas.d10(x)],(vargas.d10(x)-da)%12+1] for k,x in L.items()};o["D10ok"]=[]
    for dm in(-5,5):
        x=datetime(y,m,d,H,M)+timedelta(minutes=dm);vv=vedic_chart(BirthData(x.year,x.month,x.day,x.hour,x.minute,5.5,la,lo));o["D10ok"].append(SIGNS[vargas.d10(vv["lagna"]["longitude"])]==o["D10asc"])
    ck=J.chara_karakas(L);o["karaka"]={k["karaka"]:k["planet"] for k in ck};am=o["karaka"]["Amatyakaraka"];at=o["karaka"]["Atmakaraka"];kk=navamsa_sign(L[at]);o["karakamsha"]=SIGNS[kk];o["kk1"]=[k for k in L if navamsa_sign(L[k])==kk and k!=at];o["kk10"]=[k for k in L if navamsa_sign(L[k])==(kk+9)%12];o["kk10sign"]=SIGNS[(kk+9)%12];o["amkHouse"]=(s[am]-a)%12+1
    av=ashtakavarga({**{k:SIGNS.index(p["sign"]) if isinstance(p,dict) else p for k,p in s.items()},"Lagna":a});sv=av["sav"];o["sav"]=[sv[(a+i)%12] for i in range(12)];o["bav"]={p:list(next(v for v in av.values() if isinstance(v,dict) and p in v)[p]) for p in ("Jupiter","Saturn")}
    k=kp_chart(b);sig=KP.significations(k);o["kp"]={str(c):dict(sign=k["cusps"][c-1]["sign"],deg=k["cusps"][c-1]["degree"],sub=k["cusps"][c-1]["sub_lord"]) for c in(6,7,10)};o["kpsig"]={p:x for p,x in sig.items()};o["kpstar"]={r["planet"]:r["star_lord"] for r in k["planets"]};o["kphouse"]={r["planet"]:r["house"] for r in k["planets"]}
    o["dasha"]=[[md["lord"],str(md["start"])[:10],str(md["end"])[:10],[[x["lord"],str(x["start"])[:10],str(x["end"])[:10]] for x in md["sub"]]] for md in v["vimshottari"]["mahadashas"]]
    return o
def ingress():
    out={}
    for p in("Jupiter","Saturn","Rahu"):
        r=[];t=datetime(2026,6,1);end=datetime(2034,1,1);f=lambda x:int(T.L(T._jd(x))[p][0]//30);cur=f(t)
        r.append([SIGNS[cur],"2026-06-01"])
        while t<end:
            u=t+timedelta(days=1);c=f(u)
            if c!=cur:r.append([SIGNS[c],t.date().isoformat()]);cur=c   # the change happens during day t
            t=u
        out[p]=r
    return out
def places(v):return dict(rising=v["lagna"]["sign"],asc=round(v["lagna"]["longitude"]%30,2),sign={p["name"]:p["sign"] for p in v["planets"]},deg={p["name"]:round(p["longitude"]%30,2) for p in v["planets"]})
def year(n,yr):
    y,m,d,H,M,la,lo,pl=P[n];b=BirthData(y,m,d,H,M,5.5,la,lo,place=pl);v=annual.varshaphal(b,yr);cand=annual.year_view(b,yr)["year_lord_candidates"];pv=TM.tajika_more(b,yr,way="engine")["balas"]["pancha_vargiya"];L={p["name"]:p["longitude"] for p in v["_chart"]["planets"]};a=int(v["_chart"]["lagna"]["longitude"]//30);pts={}
    for p,x in pv.items():   # exaltation strength is counted from the exact exaltation degree (Tajika Neelakanthi 1.62); the engine counts it from the start of the sign
        u=20*(180-abs((L[p]-S.DEEP_EXALT[p]+180)%360-180))/180;pts[p]=round((x["total"]-x["uchcha"]+u)/4,2)
    ok=[p for p in cand.values() if (int(L[p]//30)-a)%12+1 not in(2,6,8,12)]   # these places do not look at the yearly rising sign
    return dict(places(v["_chart"]),start=v["return_moment_local"],muntha=v["muntha_sign"],munthaHouse=v["muntha_house"],lord=max(ok or cand.values(),key=lambda p:pts[p]),cands=cand,points=pts,engineLord=v["year_lord_shadbala"])
def days(lst):   # nakshatra, tithi and Moon sign at 10:00 in Delhi
    out=[]
    for y,m,d in lst:
        L={p["name"]:p["longitude"] for p in vedic_chart(BirthData(y,m,d,10,0,5.5,28.6139,77.209))["planets"]};a=(L["Moon"]-L["Sun"])%360;out.append(dict(date=f"{y}-{m:02d}-{d:02d}",nak=int(L["Moon"]/(40/3))+1,tithi=int(a//12)+1,sign=int(L["Moon"]//30)+1,edge=round(min(L["Moon"]%(40/3),40/3-L["Moon"]%(40/3),(a%12)/12*13,L["Moon"]%30,30-L["Moon"]%30),2)))
    return out
def sun(y,m,d,la,lo):   # sunrise and sunset, Indian time, minutes after midnight, upper edge of the Sun with refraction
    import swisseph as sw;j=sw.julday(y,m,d,-5.5);return [round((sw.rise_trans(j,sw.SUN,f,(lo,la,0))[1][0]-j)*1440) for f in(sw.CALC_RISE,sw.CALC_SET)]
if __name__=="__main__":
    X=json.load(open(DIR+"/moments.json")) if os.path.exists(DIR+"/moments.json") else {}   # years, question charts, days and sunrise places of this book
    F={"people":{n:person(n,t) for n,t in P.items()},"transit":ingress(),"year":{f"{n}_{y}":year(n,y) for n,y in X.get("years",[])},"moment":{k:places(vedic_chart(BirthData(*t,5.5,28.6139,77.209))) for k,t in X.get("questions",{}).items()}}
    if DIR!=HERE:
        for n,o in F["people"].items():o["rules"]=rules(o,SC[n],F["transit"])
        F["days"]=days(X.get("days",[]));F["sun"]=[dict(place=x[0],date=f"{x[1]}-{x[2]:02d}-{x[3]:02d}",rise=(z:=sun(*x[1:]))[0],set=z[1]) for x in X.get("sun",[])]
    json.dump(F,open(DIR+"/facts.json","w"),indent=0)
    if "--sheet" in sys.argv:
        for n,o in F["people"].items():
            sc={p["p"]:p for p in SC[n]["planets"]}
            print(f"\n== {n} {CJ[n]['birth']} rising {o['rising']} {o['asc']} waxing={SC[n]['waxing']} nak {CJ[n]['nak']}")
            print(" ".join(f"{k}:{sc[k]['house']}{o['sign'][k][:3]}{o['deg'][k]}{'R' if sc[k].get('retro') else ''}"+(f"[{sc[k]['why']},{sc[k]['burnt']},{sc[k]['total']}{sc[k]['res'][0]}]" if 'res' in sc[k] else '') for k in sc))
            print("tenths",{r:(x['sign'],x['lord'],x['inside'],x['navSign'],x['part'],x['work']) for r,x in o['tenths'].items()})
            print("D10",o['D10asc'],o['D10ok'],{k:x[1] for k,x in o['D10'].items()},{k:x[0][:3] for k,x in o['D10'].items()})
            print("AK",o['karaka']['Atmakaraka'],"AmK",o['karaka']['Amatyakaraka'],'h',o['amkHouse'],"KK",o['karakamsha'],o['kk1'],"10fromKK",o['kk10sign'],o['kk10'],"SAV",o['sav'],sum(o['sav']))
            print("KP",{c:(x['sign'],x['deg'],x['sub'],o['kpsig'][x['sub']]) for c,x in o['kp'].items()})
            print("dasha"," ".join(f"{m[0]}:{m[1][:7]}-{m[2][:7]}" for m in o['dasha'] if m[2]>"2020"and m[1]<"2045"),"| AD"," ".join(f"{m[0][:3]}/{x[0]}:{x[1]}" for m in o['dasha'] for x in m[3] if x[2]>"2026-10" and x[1]<"2031"))
        print(json.dumps(F["transit"]))
