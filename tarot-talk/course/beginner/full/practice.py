"""Writes ch/38.txt: the five practice charts. Tables are computed from charts.json, readings are hand written.
Usage: python3 practice.py"""
import json
from facts import d,S,H,N,LORD,ASP,EX,ORB,dig
FR=dict(Sun={"f":["Moon","Mars","Jupiter"],"e":["Venus","Saturn"]},Moon={"f":["Sun","Mercury"],"e":[]},Mars={"f":["Sun","Moon","Jupiter"],"e":["Mercury"]},
 Mercury={"f":["Sun","Venus"],"e":["Moon"]},Jupiter={"f":["Sun","Moon","Mars"],"e":["Mercury","Venus"]},Venus={"f":["Mercury","Saturn"],"e":["Sun","Moon"]},Saturn={"f":["Mercury","Venus"],"e":["Sun","Moon","Mars"]})
HARSH=("Sun","Mars","Saturn","Rahu","Ketu")
KIND=["","khud","dhan, vaani","himmat, bhai","ghar, maa","buddhi, bachche","mukabla, sehat","saathi","badlaav","kismat","kaam","kamai","kharch, door"]
def info(n):
    c=d[n];L=S.index(c['lagna']['sign']);P={p['name']:p for p in c['planets']};hs={k:p['house'] for k,p in P.items()};sun=S.index(P['Sun']['sign'])*30+P['Sun']['deg']
    moon=S.index(P['Moon']['sign'])*30+P['Moon']['deg'];wax=(moon-sun)%360<180
    def sees(q,h): return q not in("Rahu","Ketu") and h in[(hs[q]+z-2)%12+1 for z in ASP.get(q,(7,))]
    soft=["Jupiter","Venus"]+(["Moon"] if wax else [])
    return c,L,P,hs,sun,wax,sees,soft
def planets(n):
    c,L,P,hs,sun,wax,sees,soft=info(n);rows=["| Grah | Ghar, rashi | Rashi | Ghar (+/−) | Ast (−) | Saath, nazar | Nateeja |"]
    for k,p in P.items():
        i=S.index(p['sign']);h=hs[k]
        if k in("Rahu","Ketu"):
            rows.append(f"| {N[k]} | {h}, {H[p['sign']]} | rashi swami {N[LORD[i]]} | {'+' if h in(3,6,10,11) else '0'} | | | {N[LORD[i]]} jaisa phal |");continue
        g=dig(k,i);lo=LORD[i]
        r,rt={"UCHCH":(2,"+ uchch"),"swa":(2,"+ swarashi"),"NEECH":(-2,"− neech")}.get(g,(1,"+ dost") if lo in FR[k]["f"] else (-1,"− dushman") if lo in FR[k]["e"] else (0,"0"))
        hv=1 if h in(3,6,10,11) and k in HARSH else 0 if h==3 else -1 if h in(6,8,12) else 1
        x=abs((i*30+p['deg']-sun+180)%360-180);orb=ORB.get(k,0)
        if p['retrograde']: orb={"Mercury":12,"Venus":8}.get(k,orb)
        a=-1 if k!="Sun" and k in ORB and x<orb else 0
        plus=[N[q] for q in soft if q!=k and(hs[q]==h or sees(q,h))]
        minus=[N[q] for q in("Mars","Saturn","Rahu","Ketu") if q!=k and(hs[q]==h or sees(q,h))]
        s=r+hv+a+(1 if plus else 0)-(1 if minus else 0)
        res="Mazboot" if s>=2 or(r==2 and s>=1) else "Kamzor" if s<=-1 else "Beech ka"
        rows.append(f"| {N[k]} | {h}, {H[p['sign']]} | {rt} | {'+' if hv>0 else '−' if hv<0 else '0'} | {'− haan' if a else ''} | {'+ '+', '.join(plus) if plus else ''}{'; ' if plus and minus else ''}{'− '+', '.join(minus) if minus else ''} | {'**Mazboot**' if res=='Mazboot' else res} |")
    return "\n".join(rows)
def houses(n):
    c,L,P,hs,sun,wax,sees,soft=info(n);rows=["| Ghar | Rashi | Swami kahan | Baithe | Dekhne wale |"]
    for h in range(1,13):
        i=(L+h-1)%12;lo=LORD[i]
        rows.append(f"| {h} ({KIND[h]}) | {H[S[i]]} | {N[lo]}, ghar {hs[lo]} | {', '.join(N[k] for k in P if hs[k]==h) or 'khaali'} | {', '.join(N[k] for k in P if sees(k,h)) or 'koi nahi'} |")
    return "\n".join(rows)
T=json.load(open("practice.json"))
o=[open("practice_intro.txt").read().rstrip()]
for j,t in enumerate(T):
    k=t["key"]
    o.append(f"""@sec Practice {j+1}: {t['name']}
%kundli s=300 chart={k} f=13.5 || {t['facts']}
### {t['name']} ke do sawaal
1. "{t['q1']}"
2. "{t['q2']}"
!samjho **Ishaara:** {t['hint']}
===
### Aapka kaam ka page: {t['name']}
| Grah | Ghar, rashi | Haal | Nateeja |
"""+"\n".join(f"| {g} | | | |" for g in ("Surya","Chandra","Mangal","Budh","Guru","Shukra","Shani","Rahu","Ketu"))+f"""

| | Sawaal 1 | Sawaal 2 |
| Vote 1: janm kundli | | |
| Vote 2: zoom chart | | |
| Vote 3: samay | | |
| Bharosa | | |
**Haan, lekin, isliye:**
%blank 3
====
## Jawab {j+1}: grahon ki report
{planets(k)}
^ Chapter 11 ka taraazu. + sahara, − bojh, 0 beech ka. Uchch, swarashi aur neech sabse bhaari. Chaal aur disha halki hain, isliye yahan alag column nahi
!example **Pehli achhi baat:** {t['good']}
===
### {t['name']}: barah ghar ek nazar mein
{houses(k)}
{t['house']}
===
### {t['name']}: sawaal 1 ka jawab
"{t['q1']}"
| Kadam | Kya mila | |
{t['a1']}
{t['say1']}
===
### {t['name']}: sawaal 2 ka jawab
"{t['q2']}"
| Kadam | Kya mila | |
{t['a2']}
{t['say2']}
===
### {t['name']}: agla ek saal aur teen kaam
{t['year']}
{t['remedy']}
{t['never']}""")
o.append(open("practice_end.txt").read().rstrip())
open("ch/38.txt","w").write("\n".join(o)+"\n")
