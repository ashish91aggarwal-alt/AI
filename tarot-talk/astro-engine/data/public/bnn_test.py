import sys, json, math, random
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from public_test import person, rows, M
from screen import transit_signs
from chart import BirthData, _planet_longitudes
import swisseph as swe
# Bhrigu Nandi Nadi: Jupiter (and Saturn) transiting the natal sign of the karaka, or its trines (1/5/9)
KAR={"marriage":"Venus","marriage_end":"Venus","child_birth":"Jupiter","job_start":"Saturn","promotion":"Saturn","career_end":"Saturn","degree":"Mercury"}
def natal(b):
    jd=swe.julday(b.year,b.month,b.day,b.hour+b.minute/60-b.tz_hours)
    T=_planet_longitudes(jd,swe.SIDM_LAHIRI,False); return {p:int(T[p][0]//30) for p in ("Venus","Jupiter","Saturn","Mercury","Moon")}
RULES={
 "Jupiter on karaka sign":            lambda T,k: T["Jupiter"]==k,
 "Jupiter on karaka or its trines":   lambda T,k: (T["Jupiter"]-k)%12 in (0,4,8),
 "Saturn on karaka sign":             lambda T,k: T["Saturn"]==k,
 "Saturn on karaka or its trines":    lambda T,k: (T["Saturn"]-k)%12 in (0,4,8),
 "Rahu on karaka or its trines":      lambda T,k: (T["Rahu"]-k)%12 in (0,4,8),
}
people=[]
for o in M:
    if o not in rows: continue
    try:
        b,ev,_=person(o)
        if ev: people.append((o,b,ev))
    except Exception: pass
rnd=random.Random(7); births=[p[1] for p in people]; shuffled=births[:]; rnd.shuffle(shuffled)
def run(kind):
    tot={}
    for i,(o,b,ev) in enumerate(people):
        bb=b if kind=="real" else shuffled[i]
        if kind!="real" and bb.year>b.year: continue
        N=natal(bb)
        for e in ev:
            area=e["type"]; 
            if area not in KAR: continue
            k=N[KAR[area]]; y,m=int(e["date"][:4]),int(e["date"][5:7])
            for name,f in RULES.items():
                on=f(transit_signs(y,m),k)
                ps=[f(transit_signs(yy,mm),k) for yy in range(y-5,y+6) for mm in range(1,13)]
                p=sum(ps)/len(ps); key=(area,name); a=tot.get(key,(0,0.0,0.0))
                tot[key]=(a[0]+on,a[1]+p,a[2]+p*(1-p))
    return tot
R=run("real"); S=run("shuffled")
print(f"{'event':13s} {'rule':34s} {'real O/E':>8s} {'z':>6s} | {'other-birthday O/E':>18s}")
for key in sorted(R):
    o,e,v=R[key]; o2,e2,v2=S.get(key,(0,1,1))
    if e<5: continue
    print(f"{key[0]:13s} {key[1]:34s} {o/e:8.3f} {(o-e)/math.sqrt(v):6.2f} | {o2/e2:8.3f} {(o2-e2)/math.sqrt(v2):6.2f}")
