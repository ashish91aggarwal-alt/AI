import sys, json, math, random, csv, collections
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from public_test import person, rows, M
from chart import _planet_longitudes
import swisseph as swe
KAR={"marriage":"Venus","marriage_end":"Venus","child_birth":"Jupiter","job_start":"Saturn","promotion":"Saturn","career_end":"Saturn","degree":"Mercury"}
def natal(b):
    jd=swe.julday(b.year,b.month,b.day,b.hour+b.minute/60-b.tz_hours)
    T=_planet_longitudes(jd,swe.SIDM_LAHIRI,False); return {p:int(T[p][0]//30) for p in T}
# Nadi progression (Nadi Jyotisha Vol 1): micro progression one sign per period from the natal sign
PROG={"Jupiter (1 sign/yr)":("Jupiter",1.0,+1),"Saturn (1 sign/2.5 yr)":("Saturn",2.5,+1),"Rahu (1 sign/1.5 yr, backward)":("Rahu",1.5,-1)}
def prog_sign(N,planet,step,dirn,age): return (N[planet]+dirn*int(age//step))%12
people=[]
for o in M:
    if o not in rows: continue
    try:
        b,ev,_=person(o)
        if ev: people.append((o,b,ev))
    except Exception: pass
rnd=random.Random(3); sh=[p[1] for p in people]; rnd.shuffle(sh)
def run(kind):
    tot={}
    for i,(o,b,ev) in enumerate(people):
        bb=b if kind=="real" else sh[i]
        N=natal(bb); by=bb.year+(bb.month-1)/12
        for e in ev:
            if e["type"] not in KAR: continue
            k=N[KAR[e["type"]]]; y,m=int(e["date"][:4]),int(e["date"][5:7])
            for name,(pl,st,d) in PROG.items():
                for mode in ("on karaka sign","on karaka or trines"):
                    test=(lambda s: s==k) if mode=="on karaka sign" else (lambda s:(s-k)%12 in (0,4,8))
                    f=lambda yy,mm: test(prog_sign(N,pl,st,d,yy+(mm-1)/12-by))
                    on=f(y,m); ps=[f(yy,mm) for yy in range(y-5,y+6) for mm in range(1,13)]
                    p=sum(ps)/len(ps); key=(e["type"],name+" "+mode); a=tot.get(key,(0,0.0,0.0))
                    tot[key]=(a[0]+on,a[1]+p,a[2]+p*(1-p))
    return tot
R=run("real"); S=run("shuffled")
print("PROGRESSION TEST  (1.00 = chance)")
best=[]
for key in sorted(R):
    o,e,v=R[key]; o2,e2,v2=S[key]
    if e<5: continue
    z=(o-e)/math.sqrt(v); best.append((z,key,o/e,o2/e2))
    print(f"{key[0]:13s} {key[1]:52s} {o/e:6.3f} z={z:5.2f} | control {o2/e2:6.3f}")
print("tests",len(best),"max z",round(max(best)[0],2),max(best)[1])

# ---- Saturn sign -> profession (BNN paper rules) ----
PROF={"Aries":["military-personnel","police-officer","engineer"],"Leo":["politician","executive","physician"],
      "Libra":["lawyer","judge","painter","actor","musician","writer"],"Sagittarius":["teacher","lawyer","scientist"],
      "Aquarius":["scientist","psychologist","teacher"],"Pisces":["catholic-priest","physician","lawyer","judge"],
      "Gemini":["journalist","writer","teacher"],"Capricorn":["engineer"],"Cancer":["physician","nurse"]}
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
allp=[]
for r in csv.DictReader(open("ogdb-time.csv",encoding="utf-8"),delimiter=";"):
    if not r["DATE-UT"]: continue
    d=r["DATE-UT"]; y,mo,da=int(d[:4]),int(d[5:7]),int(d[8:10])
    jd=swe.julday(y,mo,da,12); s=int(_planet_longitudes(jd,swe.SIDM_LAHIRI,False)["Saturn"][0]//30)
    allp.append((y,r["OCCU"],s))
# control for era: expected sign share from people born within +-2 years (Saturn's sign depends on birth year)
byyear=collections.defaultdict(collections.Counter)
for y,o,s in allp: byyear[y][s]+=1
def p_sign(y,s):
    c=collections.Counter()
    for yy in range(y-2,y+3): c.update(byyear[yy])
    n=sum(c.values()); return c[s]/n if n else 0
print("\nSATURN SIGN -> PROFESSION (1.00 = chance, adjusted for birth year)")
O=E=0; V=0
for sign,occs in PROF.items():
    s=SIGNS.index(sign); o=sum(1 for y,oc,ss in allp if oc in occs and ss==s)
    ps=[p_sign(y,s) for y,oc,ss in allp if oc in occs]; e=sum(ps); v=sum(p*(1-p) for p in ps)
    O+=o;E+=e;V+=v
    if e>3: print(f"Saturn in {sign:12s} -> {', '.join(occs)[:50]:50s} {o:5d} vs {e:7.1f}  ratio {o/e:5.2f}  z {(o-e)/math.sqrt(v):5.2f}")
print(f"ALL RULES TOGETHER: {O} vs {E:.1f}  ratio {O/E:.3f}  z {(O-E)/math.sqrt(V):.2f}")
