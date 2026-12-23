"""Extra workings the finance course teaches (Hora, D4, point tables, income pada, Indu lagna, Krishnamurti cusps, all sub-periods, slow-planet sign changes).
Reads people.json, writes more.json next to it. Needs pyswisseph in a venv.   Usage: python more.py <folder>"""
import sys, os, json
from datetime import datetime, timedelta
H=os.path.dirname(os.path.abspath(__file__));E=os.environ.get("ASTRO_ENGINE",os.path.join(H,"../../astro-engine"))
sys.path[:0]=[os.path.join(E,d) for d in("engine","rules")]
from chart import BirthData, vedic_chart, kp_chart, SIGNS, SIGN_LORD, _planet_longitudes
from strength import ashtakavarga, d2, AV
from vargas import d4
import swisseph as swe
sys.path.insert(0,os.path.join(H,"../kit"))
import score as SC
RAYS=dict(Sun=30,Moon=16,Mars=6,Mercury=8,Jupiter=10,Venus=12,Saturn=1)  # Uttara Kalamrita 4.27
SEVEN=list(RAYS)
def pada(h,lord):                    # Brihat Parashara Hora Shastra 29.2-5: sign h, sign of its lord
    n=(lord-h)%12; r=(lord+n)%12
    return (h+9)%12 if r==h else (h+3)%12 if r==(h+6)%12 else r
def one(t):
    b=BirthData(*t[:5],5.5,t[5],t[6],place=t[7]); c=vedic_chart(b); P={p["name"]:p["longitude"] for p in c["planets"]}; la=c["lagna"]["longitude"]
    s={k:int(v//30) for k,v in P.items()}; L=int(la//30); lord=lambda i:SIGN_LORD[i%12]
    av=ashtakavarga({**{k:s[k] for k in SEVEN},"Lagna":L}); a9,m9=lord(L+8),lord(s["Moon"]+8); tot=RAYS[a9]+RAYS[m9]; r=tot%12 or 12
    k=kp_chart(b); pads={h:pada((L+h-1)%12,s[lord(L+h-1)]) for h in range(1,13)}
    return dict(hora={p:("Sun" if d2(P[p])==4 else "Moon") for p in SEVEN},hora_lagna="Sun" if d2(la)==4 else "Moon",
      d4=dict(lagna=d4(la),planets={p:d4(v) for p,v in P.items()}),deg={p:round(v%30,2) for p,v in P.items()},ladeg=round(la%30,2),sign=s,rising=L,
      sav=av["sav"],bav=av["bav"],pada=pads,indu=dict(a=a9,m=m9,ra=RAYS[a9],rm=RAYS[m9],total=tot,rem=r,sign=(s["Moon"]+r-1)%12),
      kp=dict(cusps=[[x["cusp"],x["sign"],x["sign_lord"],x["star_lord"],x["sub_lord"]] for x in k["cusps"]],planets=[[x["planet"],x["house"],x["star_lord"],x["sub_lord"]] for x in k["planets"]],
              owns={p:[x["cusp"] for x in k["cusps"] if x["sign_lord"]==p] for p in SEVEN}),
      dasha=[[m["lord"],a["lord"],str(a["start"])[:10],str(a["end"])[:10]] for m in c["vimshottari"]["mahadashas"] for a in m["sub"]])
# ---- the three votes, worked out exactly as Chapter 1 teaches them, so that no worked answer depends on memory
READ="2026-12-22"; SKY=dict(Jupiter="Leo",Saturn="Pisces",Rahu="Capricorn")          # the sky on the reading date (checked in ingress)
def grade(p,sign):                    # sign of a planet in any chart -> exalted, own, friend, neutral, enemy, debilitated
    lo=SC.LORD[sign]
    return "exalted" if SC.EX[p]==sign else "debilitated" if SC.EX[p]==(sign+6)%12 else "own" if lo==p else "friend" if lo in SC.FRIEND[p].split() else "enemy" if lo in SC.ENEMY[p].split() else "neutral"
def good_lord(r): return r["res"]=="strong" or (r["res"]=="middle" and r["house"] in (1,2,4,5,7,9,10,11))
def votes(sc,ch,h,kar="Jupiter"):
    P={p["p"]:p for p in sc["planets"]}; H=sc["houses"][h-1]; lo=H["lord"]; soft=["Jupiter","Venus"]+(["Moon"] if sc["waxing"] else []); harsh=["Mars","Saturn","Rahu","Ketu"]
    near=[p for p in dict.fromkeys(H["sits"]+H["sees"])]
    helps=[p for p in near if p==lo or p in soft or (h==11 and p in H["sits"])]; hurts=[p for p in near if p in harsh and p not in helps]
    house="yes" if len(helps)>len(hurts) else "no" if len(hurts)>len(helps) else "half"
    ex=[p for p in P if p in SC.EX and not set(P[p]["owns"]+P[P[p]["lord"]]["owns"])&{3,6,8,12} and P[p]["lord"]!=p and P[P[p]["lord"]]["lord"]==p]      # planets in a Maha exchange (Phaladeepika 6.32)
    if set(P[lo]["owns"])&{2,11} and P[lo]["lord"]!=lo and P[P[lo]["lord"]]["lord"]==lo and set(P[P[lo]["lord"]]["owns"])&{2,11}: ex=ex or [lo,P[lo]["lord"]]
    l="yes" if good_lord(P[lo]) or lo in ex else "no"; k="yes" if good_lord(P[kar]) or kar in ex else "no"
    d9=SIGNS.index(ch["D9"]["planets"][lo][0]); g9="vargottama" if d9==P[lo]["sign"] else grade(lo,d9); v2=g9 in("exalted","own","friend","vargottama")
    md=ch["md"][0]; ad=next(a[0] for a in ch["ad"] if a[1]<=READ<a[2]); link=lambda q:[w for w,t in(("rules",h in P[q]["owns"]),("sits",P[q]["house"]==h),("sees",q in H["sees"]),("natural",q==kar)) if t]
    moon=P["Moon"]["sign"]; j=(SIGNS.index(SKY["Jupiter"])-moon)%12+1; st=(SIGNS.index(SKY["Saturn"])-moon)%12+1; tr=j in(2,5,7,9,11) or st in(3,6,11); dl=bool(link(md) or link(ad))
    v1=[house,l,k].count("yes")>=2; v3=dl and tr
    return dict(h=h,lord=lo,kar=kar,helps=helps,hurts=hurts,house=house,ex=ex,lordok=l,karok=k,v1=v1,d9=d9,g9=g9,v2=v2,md=md,ad=ad,mdl=link(md),adl=link(ad),j=j,st=st,tr=tr,v3=v3,n=v1+v2+v3)
def ingress(y0,y1):                    # the date in India: the sky at the end of each day (18:30 universal time is midnight in India)
    out=[];d=datetime(y0,1,1);last={}
    while d<datetime(y1,1,1):
        lo=_planet_longitudes(swe.julday(d.year,d.month,d.day,18.5),swe.SIDM_LAHIRI,False)
        for p in("Jupiter","Saturn","Rahu"):
            g=int(lo[p][0]//30)
            if last.get(p)!=g: out.append([p,SIGNS[g],d.date().isoformat() if p in last else "start"]);last[p]=g
        d+=timedelta(days=1)
    return out
if __name__=="__main__":
    f=sys.argv[1];B={k:v for k,v in json.load(open(f+"/people.json")).items() if k!="_today"}
    C=json.load(open(f+"/charts.json"));Q=json.load(open(f+"/score.json"));out={k:one(v) for k,v in B.items()}
    for k in out: out[k]["votes"]={f"{h}{'' if q=='Jupiter' else q}":votes(Q[k],C[k],h,q) for h in range(1,13) for q in("Jupiter","Mars","Venus","Mercury","Saturn")}
    json.dump({**out,"_av":AV,"_ingress":ingress(2026,2034)},open(f+"/more.json","w"),default=str);print(len(B),"people")
