"""Compact reading facts for the course charts: who sits, owns, aspects. Usage: facts.py name ..."""
import json,sys
d=json.load(open('charts.json'))
S="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
H=dict(zip(S,"Mesh Vrishabh Mithun Kark Simha Kanya Tula Vrishchik Dhanu Makar Kumbh Meen".split()))
N=dict(Sun="Surya",Moon="Chandra",Mars="Mangal",Mercury="Budh",Jupiter="Guru",Venus="Shukra",Saturn="Shani",Rahu="Rahu",Ketu="Ketu")
LORD=["Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"]
ASP=dict(Mars=(4,7,8),Jupiter=(5,7,9),Saturn=(3,7,10))
EX=dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6)
ORB=dict(Moon=12,Mars=17,Mercury=14,Jupiter=11,Venus=10,Saturn=15)
def dig(n,i): return "UCHCH" if EX.get(n)==i else "NEECH" if n in EX and EX[n]==(i+6)%12 else "swa" if LORD[i]==n else ""
def facts(n):
    c=d[n];L=S.index(c['lagna']['sign']);P={p['name']:p for p in c['planets']};hs={k:p['house'] for k,p in P.items()}
    sun=S.index(P['Sun']['sign'])*30+P['Sun']['deg'];out=[f"## {n} {c['birth']} lagna {H[S[L]]} {c['lagna']['deg']}"]
    for k,p in P.items():
        i=S.index(p['sign']);own=[h for h in range(1,13) if LORD[(L+h-1)%12]==k];x=abs((i*30+p['deg']-sun+180)%360-180)
        a=[(hs[k]+q-2)%12+1 for q in ASP.get(k,(7,))] if k not in('Rahu','Ketu') else []
        by=[N[q] for q in hs if q not in('Rahu','Ketu') and q!=k and hs[k] in [(hs[q]+z-2)%12+1 for z in ASP.get(q,(7,))]]
        out.append(f"{N[k]:8} H{hs[k]:<2} {H[p['sign']]:9}{p['deg']:5} {dig(k,i):6}{'R ' if p['retrograde'] and k not in('Rahu','Ketu') else ''}{'AST ' if k in ORB and x<ORB[k] else ''}| swami {own} | dekhta {a} | dekhe {by}")
    return "\n".join(out)
if __name__=="__main__":
    for n in sys.argv[1:]: print(facts(n))
