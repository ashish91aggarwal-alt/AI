"""Number questions (KP) for the course, worked out with astro-engine/engine/kp.py. Usage: python kpgen.py   (needs pyswisseph)
Writes main/kp.json (table of the 249 numbers and the worked examples) and practice/kp.json."""
import sys,os,json
from datetime import datetime
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(H,"../../astro-engine",d) for d in("engine","rules")]
import kp
S="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
def dg(x): x=x%30; s=round(x*3600); return "%d°%02d′"%(s//3600,s%3600//60)
st=kp.sub_table();T=[]
for i,x in enumerate(st):
    l=kp.kp_lords(x+0.001); T.append([i+1,S[int((x+0.001)//30)],dg(x),l["sign_lord"],l["star_lord"],l["sub_lord"]])
P={"Delhi":(28.61,77.21),"Mumbai":(19.08,72.88),"Jaipur":(26.91,75.79),"Pune":(18.52,73.86),"Kolkata":(22.57,88.36)}
def case(n,when,place,ev):
    r=kp.horary(n,datetime(*when),*P[place]);k=r["kp"];j=r["judge"](ev);sig=kp.significations(k);rows={p["planet"]:p for p in k["planets"]}
    sub=j["cusp_sub_lord"];star=rows[sub]["star_lord"]
    import swisseph as swe
    jd=swe.julday(*when[:3],when[3]+when[4]/60-5.5)
    ret=lambda p: p not in("Rahu","Ketu","Sun","Moon") and swe.calc_ut(jd,getattr(swe,p.upper()),swe.FLG_SWIEPH|swe.FLG_SPEED|swe.FLG_MOSEPH)[0][3]<0
    return dict(n=n,when=when,place=place,event=ev,cusp=j["cusp"],good=j["good_houses"],bad=j["deny_houses"],sub=sub,star=star,strong=j["sub_lord_signifies"]["strong"],weak=j["sub_lord_signifies"]["weak"],score=j["score"],
      retro=[ret(sub),ret(star)],lagna=T[n-1],cusps=[[c["cusp"],S[int(c["longitude"]//30)],dg(c["longitude"]),c["sign_lord"],c["star_lord"],c["sub_lord"]] for c in k["cusps"]],
      planets=[[p,S[int(rows[p]["longitude"]//30)],dg(rows[p]["longitude"]),rows[p]["house"],rows[p]["star_lord"],rows[p]["sub_lord"],ret(p),sig[p]["strong"],sig[p]["weak"]] for p in kp.PLANETS])
if __name__=="__main__":
    print(len(T),T[0],T[42],list(kp.horary(43,datetime(2026,3,5,11,0),28.61,77.21)["kp"]["planets"][0]))
    import itertools
    want=json.load(open(H+"/kpwant.json")) if os.path.exists(H+"/kpwant.json") else None
    if not want:
        import random;random.seed(5)
        for ev in ["job_career","marriage","property_home","foreign_travel_settle","loan_get","education","business_gain","win_dispute"]:
            for _ in range(9):
                n=random.randint(1,249);w=[2026,random.randint(1,11),random.randint(1,28),random.randint(9,19),random.randint(0,59)];p=random.choice(list(P));c=case(n,w,p,ev);print(ev,n,w,p,c["score"],c["strong"],c["weak"],c["retro"],c["sub"],c["star"])
    else:
        for f in("main","practice"): json.dump(dict(table=T if f=="main" else [],cases={k:case(*v) for k,v in want[f].items()}),open(f"{H}/{f}/kp.json","w"))
