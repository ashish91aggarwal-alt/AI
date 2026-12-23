"""Works out planet strength and house facts for every chart in a book's charts.json, with the one score card of the basic course (Chapter 11).
Writes score.json next to it. master.js turns it into tables, so a table never disagrees with the chart.   Usage: python3 score.py <folder with charts.json>"""
import json,sys,os
S="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
ASP=dict(Mars=(4,7,8),Jupiter=(5,7,9),Saturn=(3,7,10));EX=dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6)
ORB=dict(Moon=12,Mars=17,Mercury=14,Jupiter=11,Venus=10,Saturn=15);NODES=("Rahu","Ketu");HARSH=("Sun","Mars","Saturn")+NODES
FRIEND=dict(Sun="Moon Mars Jupiter",Moon="Sun Mercury",Mars="Sun Moon Jupiter",Mercury="Sun Venus",Jupiter="Sun Moon Mars",Venus="Mercury Saturn",Saturn="Mercury Venus")
ENEMY=dict(Sun="Venus Saturn",Moon="",Mars="Mercury",Mercury="Moon",Jupiter="Mercury Venus",Venus="Sun Moon",Saturn="Sun Moon Mars")
def chart(c):
    L=S.index(c["lagna"]["sign"]);P={p["name"]:p for p in c["planets"]};hs={k:p["house"] for k,p in P.items()};lon=lambda k:S.index(P[k]["sign"])*30+P[k]["deg"]
    wax=(lon("Moon")-lon("Sun"))%360<180;sees=lambda q,h:q not in NODES and h in[(hs[q]+z-2)%12+1 for z in ASP.get(q,(7,))]
    soft=["Jupiter","Venus"]+(["Moon"] if wax else []);out=[]
    for k,p in P.items():
        i=S.index(p["sign"]);h=hs[k];lo=LORD[i];row=dict(p=k,house=h,sign=i,lord=lo,owns=[x for x in range(1,13) if LORD[(L+x-1)%12]==k],retro=bool(p["retrograde"]) and k not in NODES,deg=p["deg"])
        if k not in NODES:
            r,why=(2,"exalted") if EX[k]==i else (-2,"debilitated") if EX[k]==(i+6)%12 else (2,"own") if lo==k else (1,"friend") if lo in FRIEND[k].split() else (-1,"enemy") if lo in ENEMY[k].split() else (0,"neutral")
            hv=1 if h in(3,6,10,11) and k in HARSH else 0 if h==3 else -1 if h in(6,8,12) else 1
            x=abs((lon(k)-lon("Sun")+180)%360-180);orb={"Mercury":12,"Venus":8}.get(k,ORB.get(k,0)) if p["retrograde"] else ORB.get(k,0);a=-1 if k in ORB and x<orb else 0
            plus=[q for q in soft if q!=k and(hs[q]==h or sees(q,h))];minus=[q for q in("Mars","Saturn","Rahu","Ketu") if q!=k and(hs[q]==h or sees(q,h))]
            t=r+hv+a+bool(plus)-bool(minus);row.update(r=r,why=why,hv=hv,burnt=a,plus=plus,minus=minus,total=t,res="strong" if t>=2 or(r==2 and t>=1) else "weak" if t<=-1 else "middle")
        out.append(row)
    return dict(rising=L,waxing=wax,planets=out,houses=[dict(h=h,sign=(L+h-1)%12,lord=LORD[(L+h-1)%12],lordHouse=hs[LORD[(L+h-1)%12]],sits=[k for k in P if hs[k]==h],sees=[k for k in P if sees(k,h)]) for h in range(1,13)])
if __name__=="__main__":
    d=sys.argv[1] if len(sys.argv)>1 else ".";c=json.load(open(os.path.join(d,"charts.json")));json.dump({n:chart(v) for n,v in c.items()},open(os.path.join(d,"score.json"),"w"));print(len(c),"charts scored")
