"""Chart facts and the strength score card used by chapters 11, 22 and 38. Run it to refresh score.json, which master.js prints.
Usage: python3 score.py"""
import json
from facts import d,S,H,N,LORD,ASP,EX,ORB,dig
FR=dict(Sun={"f":["Moon","Mars","Jupiter"],"e":["Venus","Saturn"]},Moon={"f":["Sun","Mercury"],"e":[]},Mars={"f":["Sun","Moon","Jupiter"],"e":["Mercury"]},
 Mercury={"f":["Sun","Venus"],"e":["Moon"]},Jupiter={"f":["Sun","Moon","Mars"],"e":["Mercury","Venus"]},Venus={"f":["Mercury","Saturn"],"e":["Sun","Moon"]},Saturn={"f":["Mercury","Venus"],"e":["Sun","Moon","Mars"]})
HARSH=("Sun","Mars","Saturn","Rahu","Ketu")
KIND=["","khud","dhan, vaani","himmat, bhai","ghar, maa","buddhi, bachche","mukabla, sehat","jeevansaathi","badlaav","kismat","kaam","kamai","kharch, door"]
def info(n):
    c=d[n];L=S.index(c['lagna']['sign']);P={p['name']:p for p in c['planets']};hs={k:p['house'] for k,p in P.items()};sun=S.index(P['Sun']['sign'])*30+P['Sun']['deg']
    moon=S.index(P['Moon']['sign'])*30+P['Moon']['deg'];wax=(moon-sun)%360<180
    def sees(q,h): return q not in("Rahu","Ketu") and h in[(hs[q]+z-2)%12+1 for z in ASP.get(q,(7,))]
    soft=["Jupiter","Venus"]+(["Moon"] if wax else [])
    return c,L,P,hs,sun,wax,sees,soft
def score(n):
    """The one strength score card of the book (Chapter 11). Returns {grah: (rashi text, rashi, ghar, ast, saath plus, saath minus, kul, nateeja)}."""
    c,L,P,hs,sun,wax,sees,soft=info(n);out={}
    for k,p in P.items():
        if k in("Rahu","Ketu"):continue
        i=S.index(p['sign']);h=hs[k];g=dig(k,i);lo=LORD[i]
        r,rt={"UCHCH":(2,"uchch"),"swa":(2,"apni"),"NEECH":(-2,"neech")}.get(g,(1,"dost") if lo in FR[k]["f"] else (-1,"dushman") if lo in FR[k]["e"] else (0,"beech"))
        hv=1 if h in(3,6,10,11) and k in HARSH else 0 if h==3 else -1 if h in(6,8,12) else 1
        x=abs((i*30+p['deg']-sun+180)%360-180);orb=ORB.get(k,0)
        if p['retrograde']: orb={"Mercury":12,"Venus":8}.get(k,orb)
        a=-1 if k!="Sun" and k in ORB and x<orb else 0
        plus=[N[q] for q in soft if q!=k and(hs[q]==h or sees(q,h))]
        minus=[N[q] for q in("Mars","Saturn","Rahu","Ketu") if q!=k and(hs[q]==h or sees(q,h))]
        t=r+hv+a+(1 if plus else 0)-(1 if minus else 0)
        out[k]=(rt,r,hv,a,plus,minus,t,"Mazboot" if t>=2 or(r==2 and t>=1) else "Kamzor" if t<=-1 else "Beech ka")
    return out
sg=lambda v:f"+{v}" if v>0 else f"−{-v}" if v<0 else "0"
def planets(n,place=True):
    c,L,P,hs,*_=info(n);sc=score(n);rows=["| Grah |"+(" Ghar, rashi |" if place else "")+" Rashi | Ghar | Ast | Saath, nazar | Kul | Nateeja |"]
    for k,p in P.items():
        i=S.index(p['sign']);h=hs[k]
        if k not in sc:
            if place: rows.append(f"| {N[k]} | {h}, {H[p['sign']]} | swami {N[LORD[i]]} | | | | | {N[LORD[i]]} jaisa phal |")
            continue
        rt,r,hv,a,plus,minus,t,res=sc[k];sn='; '.join((['+1 '+', '.join(plus)] if plus else [])+(['−1 '+', '.join(minus)] if minus else [])) or '0'
        rows.append(f"| {N[k]} |"+(f" {h}, {H[p['sign']]} |" if place else "")+f" {sg(r)} {rt} | {sg(hv)}{'' if place else f' (ghar {h})'} | {sg(a)} | {sn} | {sg(t)} | {'**Mazboot**' if res=='Mazboot' else res} |")
    return "\n".join(rows)
def houses(n):
    c,L,P,hs,sun,wax,sees,soft=info(n);rows=["| Ghar | Rashi | Swami kahan | Baithe | Dekhne wale |"]
    for h in range(1,13):
        i=(L+h-1)%12;lo=LORD[i]
        rows.append(f"| {h} ({KIND[h]}) | {H[S[i]]} | {N[lo]}, ghar {hs[lo]} | {', '.join(N[k] for k in P if hs[k]==h) or 'khaali'} | {', '.join(N[k] for k in P if sees(k,h)) or 'koi nahi'} |")
    return "\n".join(rows)

if __name__=="__main__":
    json.dump({n:{"table":planets(n,False),"res":{N[k]:v[7] for k,v in score(n).items()}} for n in d},open("score.json","w"),ensure_ascii=False,indent=0)
