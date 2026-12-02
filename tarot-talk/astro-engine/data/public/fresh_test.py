import json, math, random, sys
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from chart import _planet_longitudes
import swisseph as swe
D=json.load(open("fresh_divorce.json"))
def natal(bd):
    y,m,d=map(int,bd.split("-")); T=_planet_longitudes(swe.julday(y,m,d,12),swe.SIDM_LAHIRI,False)
    return {p:int(T[p][0]//30) for p in ("Rahu","Venus")}, y+(m-1)/12+(d-1)/365
def test(pairs, label):
    O=E=V=0; n=0
    for N,by,ends in pairs:
        for t in ends:
            y,m=int(t[:4]),int(t[5:7]); age=y+(m-1)/12-by
            if age<16 or age>90: continue
            f=lambda a: (N["Rahu"]-int(a//1.5))%12==N["Venus"]
            on=f(age); ps=[f(age+k/12) for k in range(-60,61)]; p=sum(ps)/len(ps)
            O+=on;E+=p;V+=p*(1-p);n+=1
    print(f"{label:38s} events {n:6d}  observed {O:5d}  expected {E:7.1f}  ratio {O/E:5.3f}  z {(O-E)/math.sqrt(V):5.2f}")
pairs=[]
for q_,v in D.items():
    try: N,by=natal(v["birth"]); pairs.append((N,by,sorted(set(v["ends"]))))
    except Exception: pass
test(pairs,"FRESH people, real birth dates")
rnd=random.Random(11); Ns=[(p[0],p[1]) for p in pairs]; rnd.shuffle(Ns)
test([(Ns[i][0],pairs[i][1],pairs[i][2]) for i in range(len(pairs))],"FRESH people, someone else's chart")
