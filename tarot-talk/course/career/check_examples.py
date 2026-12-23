"""Recomputes the six steps, the seven public service signs and the Saturn and Jupiter windows for every printed example, from facts.json and score.json. Compare with the text of Chapters 13, 14, 24, 25, 27 and 34."""
import json,sys
F=json.load(open("facts.json"));S=json.load(open("score.json"))
SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split();LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
ASP={"Mars":(4,7,8),"Jupiter":(5,7,9),"Saturn":(3,7,10)}
for n in sys.argv[1:] or "meera imran kavita arjun harish riya suresh p1 p2 p3 p4 p5".split():
    o=F["people"][n];li=SG.index(o["rising"]);h={p:(SG.index(s)-li)%12+1 for p,s in o["sign"].items()};sc={p["p"]:(p["total"],p["res"]) for p in S[n]["planets"] if p.get("res")}
    L=lambda k:LORD[(li+k-1)%12];see=lambda p,k:h[p]==k or p in sc and ((k-h[p])%12+1) in ASP.get(p,(7,))
    print(f"\n{n} {o['rising']}: L1 {L(1)}{sc[L(1)]} L6 {L(6)}{sc[L(6)]} L7 {L(7)}{sc[L(7)]} L10 {L(10)}{sc[L(10)]} in {h[L(10)]}")
    print("  step3 h7-12:",[p for p in h if h[p]>=7],"h10-3:",[p for p in h if h[p]>=10 or h[p]<=3],"| step4",[(p,k) for p in("Sun","Moon","Mars","Rahu") for k in(1,10) if see(p,k)],"| step5 lord3",L(3),"in",h[L(3)],"touches",[k for k in(9,10) if see(L(3),k) or L(k)==L(3) or h[L(3)]==h[L(k)]],"| gate",[(k,L(k),sc[L(k)]) for k in(2,5,9,11)])
    print("  on 10:",[p for p in h if see(p,10)],"| Jup sees",[k for k in range(1,13) if see("Jupiter",k)],"Sat sees",[k for k in range(1,13) if see("Saturn",k)])
    T=[(li+9)%12,SG.index(o["sign"][L(10)])];ev=[]
    def spans(p):
        t=F["transit"][p]
        for i,(s,d) in enumerate(t):
            z=SG.index(s)
            if any((x-z)%12+1 in ASP[p]+(1,) for x in T):yield d,(t[i+1][1] if i+1<len(t) else "2034")
    for a,b in spans("Saturn"):
        for c,d in spans("Jupiter"):
            if max(a,c)<min(b,d) and min(b,d)>"2026-12-22" and max(a,c)<"2030":ev.append((max(a,c),min(b,d)))
    m=[]
    for x in sorted(ev):
        if m and m[-1][1]==x[0]:m[-1]=(m[-1][0],x[1])
        else:m.append(x)
    print("  windows",m)
