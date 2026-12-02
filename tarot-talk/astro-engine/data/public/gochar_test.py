import sys, json, math, random, os
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from functools import lru_cache
from multiprocessing import Pool
import swisseph as swe
from public_test import person, rows, M
from chart import BirthData, _planet_longitudes
from screen import Chart, AREA_HOUSE
from strength import ashtakavarga
from daily import VEDHA, NO_VEDHA_PAIRS
from analysis import aspects_of
PL=["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"]
@lru_cache(maxsize=None)
def tr(y,m):
    T=_planet_longitudes(swe.julday(y,m,15,12),swe.SIDM_LAHIRI,False)
    return {p:T[p][0] for p in PL}
NAK=360/27
def vedha_free(planet, house_from_moon, T, moon):
    v=VEDHA.get(planet,{})
    if house_from_moon not in v: return False         # not a good gochar house at all
    blk=(moon+v[house_from_moon]-1)%12
    for p in PL:
        if p==planet or {p,planet} in NO_VEDHA_PAIRS: continue
        if int(T[p]//30)==blk: return False
    return True
GOOD_TARA={2,4,6,8,9}
def rules(c, av, area, y, m):
    h=AREA_HOUSE[area]; hs=(c.asc+h-1)%12; T=tr(y,m); S={p:int(T[p]//30) for p in PL}
    mn=c.moon; hj=(S["Jupiter"]-mn)%12+1; hsat=(S["Saturn"]-mn)%12+1
    natal_nak=int(c.lon["Moon"]//NAK)
    tara=lambda p: ((int(T[p]//NAK)-natal_nak)%27)%9+1
    return {
     "AV: Jupiter in sign with SAV >= 28": av["sav"][S["Jupiter"]]>=28,
     "AV: Saturn in sign with SAV >= 28": av["sav"][S["Saturn"]]>=28,
     "AV: Jupiter own bindus >= 5 in transit sign": av["bav"]["Jupiter"][S["Jupiter"]]>=5,
     "AV: Saturn own bindus >= 4 in transit sign": av["bav"]["Saturn"][S["Saturn"]]>=4,
     "AV: SAV of transit-Jupiter sign is low (<= 24)": av["sav"][S["Jupiter"]]<=24,
     "Vedha: Jupiter in good house from Moon, no vedha": vedha_free("Jupiter",hj,T,mn),
     "Vedha: Saturn in good house from Moon, no vedha": vedha_free("Saturn",hsat,T,mn),
     "Sade Sati (Saturn 12/1/2 from Moon)": hsat in (12,1,2),
     "Dhaiya (Saturn 4/8 from Moon)": hsat in (4,8),
     "Mars transit on event house": S["Mars"]==hs,
     "Mars transit on/aspecting event house": hs in ({S["Mars"]}|aspects_of("Mars",S["Mars"])),
     "Sun transit on event house": S["Sun"]==hs,
     "Tara: Jupiter in good tara from birth star": tara("Jupiter") in GOOD_TARA,
     "Tara: Saturn in good tara from birth star": tara("Saturn") in GOOD_TARA,
    }
def score(args):
    pid,b,events=args; out={}
    rnd=random.Random(pid); fake=BirthData(b.year,b.month,b.day,rnd.randint(0,23),rnd.randint(0,59),b.tz_hours,b.lat,b.lon)
    for tag,bb in (("real",b),("rand",fake)):
        try: c=Chart(bb)
        except Exception: return {}
        so={p:c.sign[p] for p in c.sign}; so["Lagna"]=c.asc; av=ashtakavarga(so)
        for e in events:
            if e["type"] not in AREA_HOUSE: continue
            y,m=int(e["date"][:4]),int(e["date"][5:7]); on=rules(c,av,e["type"],y,m)
            cnt={}; n=0
            for yy in range(y-5,y+6):
                for mm in range(1,13):
                    rr=rules(c,av,e["type"],yy,mm); n+=1
                    for k,v in rr.items(): cnt[k]=cnt.get(k,0)+v
            half="A" if hash(pid)%2==0 else "B"
            for k,v in on.items():
                p=cnt[k]/n
                for key in ((tag,"all",e["type"],k),(tag,half,e["type"],k),(tag,"all","ALL",k),(tag,half,"ALL",k)):
                    a=out.get(key,(0,0.0,0.0)); out[key]=(a[0]+v,a[1]+p,a[2]+p*(1-p))
    return out
if __name__=="__main__":
    os.environ["PYTHONHASHSEED"]="0"
    people=[]
    for o in M:
        if o not in rows: continue
        try:
            b,ev,_=person(o)
            if ev: people.append((o,b,ev))
        except Exception: pass
    tot={}
    with Pool(os.cpu_count()) as pool:
        for r in pool.imap_unordered(score,people,chunksize=8):
            for k,(o,e,v) in r.items():
                a=tot.get(k,(0,0.0,0.0)); tot[k]=(a[0]+o,a[1]+e,a[2]+v)
    res=[]
    for (tag,half,area,rule),(o,e,v) in tot.items():
        if tag!="real" or half!="all" or e<5: continue
        r2=tot.get(("rand","all",area,rule)); A=tot.get(("real","A",area,rule)); B=tot.get(("real","B",area,rule))
        res.append(dict(area=area,rule=rule,ratio=o/e,z=(o-e)/math.sqrt(v),rand=r2[0]/r2[1],A=A[0]/A[1] if A and A[1] else 0,B=B[0]/B[1] if B and B[1] else 0,n=o))
    json.dump(res,open("gochar_results.json","w"),indent=1)
    res.sort(key=lambda r:-r["z"])
    print("tests",len(res))
    for r in res[:12]+[{"area":"...","rule":"","ratio":0,"z":0,"rand":0,"A":0,"B":0}]+res[-5:]:
        print(f"{r['area']:13s} {r['rule']:48s} {r['ratio']:5.3f} z={r['z']:5.2f} rand {r['rand']:5.3f} halves {r['A']:.3f}/{r['B']:.3f}")
    print("\nALL EVENTS POOLED:")
    for r in sorted([r for r in res if r["area"]=="ALL"],key=lambda r:-r["z"]):
        print(f"  {r['rule']:48s} {r['ratio']:5.3f} z={r['z']:5.2f} rand {r['rand']:5.3f}")
