import json, math, random, sys
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from chart import _planet_longitudes
from gochar_test import tr
import swisseph as swe
D=json.load(open("fresh_divorce.json"))
def moon_sign(bd):
    y,m,d=map(int,bd.split("-")); return int(_planet_longitudes(swe.julday(y,m,d,12),swe.SIDM_LAHIRI,False)["Moon"][0]//30)
def run(pairs,label):
    O=E=V=0;n=0
    for ms,ends in pairs:
        for t in ends:
            y,m=int(t[:4]),int(t[5:7])
            if y<1860 or y>2025: continue
            f=lambda yy,mm: (int(tr(yy,mm)["Saturn"]//30)-ms)%12+1 in (4,8)
            on=f(y,m); ps=[f(yy,mm) for yy in range(y-5,y+6) for mm in range(1,13)]; p=sum(ps)/len(ps)
            O+=on;E+=p;V+=p*(1-p);n+=1
    print(f"{label:40s} events {n} observed {O} expected {E:.1f} ratio {O/E:.3f} z {(O-E)/math.sqrt(V):.2f}")
pairs=[]
for v in D.values():
    try: pairs.append((moon_sign(v["birth"]),sorted(set(v["ends"]))))
    except Exception: pass
run(pairs,"FRESH people, real Moon sign")
rnd=random.Random(5); ms=[p[0] for p in pairs]; rnd.shuffle(ms)
run([(ms[i],pairs[i][1]) for i in range(len(pairs))],"FRESH people, someone else's Moon")
