"""How common each condition is: 3,000 made-up birth moments in India, 1950 to 2010."""
import sys,os,random
E0=os.environ["ASTRO_ENGINE"];sys.path[:0]=[E0+"/engine",E0+"/rules"]
from chart import BirthData,vedic_chart,navamsa_sign,SIGNS
from collections import Counter
random.seed(7);C=Counter();N=3000
LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
S7="Sun Moon Mars Mercury Jupiter Venus Saturn".split()
HARD=set([1,2,7,8,9,10,11,12,15,16,30,31,32,33,34,35,36,40,41,42,43,44,48,51,52,55,59])
for _ in range(N):
    c=vedic_chart(BirthData(random.randint(1950,2010),random.randint(1,12),random.randint(1,28),random.randint(0,23),random.randint(0,59),5.5,random.uniform(9,32),random.uniform(70,92),place="x"))
    P={p["name"]:p for p in c["planets"]};h={k:p["house"] for k,p in P.items()};L={k:p["longitude"] for k,p in P.items()};s={k:int(v//30) for k,v in L.items()}
    rl=int(c["lagna"]["longitude"]//30);rs=[p for p in S7 if P[p]["retrograde"]]
    for p in rs:C["retro "+p]+=1
    C["retro count %d"%len(rs)]+=1
    for p in S7:
        if "exalted"==P[p]["dignity"]:C["exalted "+p]+=1
        if "debilitated"==P[p]["dignity"]:C["debil "+p]+=1
        if P[p].get("combust"):C["combust "+p]+=1
        for n in("Rahu","Ketu"):
            if s[p]==s[n]:C[f"{n} with {p}"]+=1
    C["any exalted"]+=any(P[p]["dignity"]=="exalted" for p in S7);C["any debil"]+=any(P[p]["dignity"]=="debilitated" for p in S7);C["any planet with node"]+=any(s[p] in(s["Rahu"],s["Ketu"]) for p in S7)
    for a in range(7):
        for b in range(a):
            if s[S7[a]]==s[S7[b]]:C[f"pair {S7[b]}-{S7[a]}"]+=1
    ak=max(S7,key=lambda p:L[p]%30);C["AK "+ak]+=1
    d9={p:navamsa_sign(l) for p,l in L.items()};k=d9[ak];t=[p for p in d9 if d9[p]==(k-1)%12]
    C["12th from KA empty"]+=not t;C["Ketu 12 from KA"]+="Ketu" in t;C["KA Pisces"]+=k==11;C["AK vargottama"]+=k==s[ak];C["AK in 6/8/12"]+=h[ak] in(6,8,12);C["AK with node"]+=s[ak] in(s["Rahu"],s["Ketu"])
    for n in(5,8,9,12):
        lo=LORD[(rl+n-1)%12];C[f"lord {n} in 6/8/12"]+=h[lo] in(6,8,12);C[f"lord {n} in 1/4/7/10/5/9"]+=h[lo] in(1,4,5,7,9,10)
    C["Saturn in 6/8/12"]+=h["Saturn"] in(6,8,12);C["Saturn sees or joins Moon"]+=(s["Moon"]-s["Saturn"])%12 in(0,2,6,9);C["4+ planets one house"]+=max(Counter(h[p] for p in S7).values())>=4
    hh=Counter(((int(L[p]//30)%2 and 61-(int(L[p]%30*2)+1) or int(L[p]%30*2)+1) in HARD) for p in S7);C["D60 hard parts %d"%hh[True]]+=1
    C["Jup-Sat same sign"]+=s["Jupiter"]==s["Saturn"];C["Jup-Sat opposite"]+=(s["Jupiter"]-s["Saturn"])%12==6
    g=(L["Moon"]%120);C["Moon in gandanta 3.33"]+=g<3.3334 or g>120-3.3334
    LK=[any(h[p] in(2,5,9,12) for p in("Venus","Mercury","Rahu")),h["Ketu"]==4,any(h[p]==5 for p in("Venus","Saturn","Rahu","Ketu")),any(h[p] in(2,7) for p in("Sun","Rahu")),any(h[p] in(1,8) for p in("Mercury","Ketu")),h["Moon"] in(3,6)]
    for n,x in zip("father mother self wife relatives daughter".split(),LK):C["LK debt "+n]+=x
    C["LK any"]+=any(LK);C["LK debts count %d"%sum(LK)]+=1
for k in sorted(C):print(k,round(100*C[k]/N,1))
