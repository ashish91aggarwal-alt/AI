"""Works out every matching fact for the couples of the match making course.
Reads people.json, charts.json, score.json and couples.json in this folder, writes match.json (printed by facts.js).
The kuta tables follow engine/matching.py; the yoni middle scores follow the grid most apps use (the engine list of friendly animals is shorter).
Usage: python match.py [folder]   (the folder of another set of people, such as practice; needs pyswisseph, like kit/charts.py)"""
import sys,os,json
from datetime import date,timedelta
H=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get("ASTRO_ENGINE",os.path.join(H,"../../astro-engine"))
sys.path[:0]=[os.path.join(ENG,d) for d in("engine","rules")]
from chart import BirthData,vedic_chart,navamsa_sign,SIGNS,SIGN_LORD,NAKSHATRAS,NAK_SPAN
import matching as M
from strength import AV
ANIMAL="Horse Elephant Sheep Serpent Dog Cat Rat Cow Buffalo Tiger Deer Monkey Mongoose Lion".split()
GRID=[[4,2,2,3,2,2,2,1,0,1,3,3,2,1],[2,4,3,3,2,2,2,2,3,1,2,3,2,0],[2,3,4,2,1,2,1,3,3,1,2,0,3,1],[3,3,2,4,2,1,1,1,1,2,2,2,0,2],[2,2,1,2,4,2,1,2,2,1,0,2,1,1],[2,2,2,1,2,4,0,2,2,1,3,3,2,1],[2,2,1,1,1,0,4,2,2,2,2,2,1,2],
 [1,2,3,1,2,2,2,4,3,0,3,2,2,1],[0,3,3,1,2,2,2,3,4,1,2,2,2,1],[1,1,1,2,1,1,2,0,1,4,1,1,2,1],[3,2,2,2,0,3,2,3,2,1,4,2,2,1],[3,3,0,2,2,3,2,2,2,1,2,4,3,2],[2,2,3,0,1,2,1,2,2,2,2,3,4,2],[1,0,1,2,1,1,2,1,1,1,1,2,2,4]]
assert all(GRID[i][j]==GRID[j][i] for i in range(14) for j in range(14))
TARA=["Birth","Wealth","Trouble","Comfort","Obstacle","Success","Harm","Friend","Best friend"]
KU=[("varna",1),("vashya",2),("tara",3),("yoni",4),("maitri",5),("gana",6),("bhakoot",7),("nadi",8)]
ELS=["Fire","Earth","Air","Water"]
def raw(t):
    y,m,d,h,mi,la,lo,pl=t;return vedic_chart(BirthData(y,m,d,h,mi,5.5,la,lo,place=pl))
def rel(a,b): return M._rel(a,b)
def kuta(g,b):
    """g, b: Moon longitudes of the groom and the bride."""
    gn,bn=int(g//NAK_SPAN),int(b//NAK_SPAN);gs,bs=int(g//30),int(b//30);k=M.ashtakoota(g,b)["kootas"]
    k["maitri"]=k.pop("graha_maitri");k["yoni"]=float(GRID[ANIMAL.index(M.YONI[gn])][ANIMAL.index(M.YONI[bn])])
    c1,c2=(gn-bn)%27+1,(bn-gn)%27+1;r=lambda n:(n-1)%9+1
    lg,lb=SIGN_LORD[gs],SIGN_LORD[bs]
    friends=lg==lb or(rel(lg,lb)==1 and rel(lb,lg)==1)
    why=[]
    if k["bhakoot"]==0:
        if lg==lb: why.append("same lord")
        elif friends: why.append("lords are friends")
    nw=[]
    if k["nadi"]==0:
        if gn==bn and gs!=bs: nw.append("same nakshatra, different sign")
        elif gn==bn and M._pada(g)!=M._pada(b): nw.append("same nakshatra, different pada")
        elif gs==bs and gn!=bn: nw.append("same sign, different nakshatra")
    return dict(points={x:k[x] for x,_ in KU},total=sum(k[x] for x,_ in KU),nak=[gn,bn],sign=[gs,bs],pada=[M._pada(g),M._pada(b)],varna=[M.VARNA[gs],M.VARNA[bs]],vashya=[M.vashya_group(g),M.vashya_group(b)],
      tara=[[c1,r(c1)],[c2,r(c2)]],yoni=[M.YONI[gn],M.YONI[bn]],lords=[lg,lb],rel=[rel(lg,lb),rel(lb,lg)],gana=[M.GANA[gn],M.GANA[bn]],dist=[(gs-bs)%12+1,(bs-gs)%12+1],nadi=[M.NADI[gn],M.NADI[bn]],
      bhakoot_cancel=why,nadi_cancel=nw)
def stars(g,b):
    gn,bn=int(g//NAK_SPAN),int(b//NAK_SPAN);n=(gn-bn)%27+1;gs,bs=int(g//30),int(b//30);p=M.porutham(g,b)
    ease=SIGN_LORD[gs]==SIGN_LORD[bs] or(gs-bs)%12==6 or(rel(SIGN_LORD[gs],SIGN_LORD[bs])==1 and rel(SIGN_LORD[bs],SIGN_LORD[gs])==1)
    vedha=p["points"]["vedha"]["status"]=="disagree";raj=[M.RAJJU[gn],M.RAJJU[bn]]
    return dict(count=n,points={k:v["status"] for k,v in p["points"].items()},rajju=raj,rajju_same=raj[0]==raj[1],vedha=vedha,ease=ease)
BAD=(1,2,4,7,8,12);RAMAN={2:(2,5),12:(1,6),4:(0,7),7:(3,9),8:(8,11)}
UNIT={"debilitated":100,"enemy":90,"neutral":80,"friend":70,"own":60,"exalted":50}
def mangal(c,sc):
    P={p["name"]:p for p in c["planets"]};S={n:int(p["longitude"]//30) for n,p in P.items()};L=SIGNS.index(c["lagna"]["sign"]);m=S["Mars"]
    fr={"Lagna":(m-L)%12+1,"Moon":(m-S["Moon"])%12+1,"Venus":(m-S["Venus"])%12+1};hit={k:h for k,h in fr.items() if h in BAD and k!="Venus"};can=[]   # the working count is from the rising sign and the Moon; Venus is shown as an extra
    if m in(0,7): can.append("own")
    if m==9: can.append("exalted")
    if m in(4,10): can.append("leo_aquarius")
    if S["Jupiter"]==m: can.append("with_jupiter")
    elif M._aspects("Jupiter",S["Jupiter"],m): can.append("jupiter_looks")
    if S["Moon"]==m: can.append("with_moon")
    if any(m in RAMAN.get(h,()) for h in hit.values()): can.append("house_sign")
    why=next(p["why"] for p in sc["planets"] if p["p"]=="Mars");base=UNIT[why];h=fr["Lagna"];f={7:1,8:1,4:.75,12:.5,2:.5}.get(h,0)
    return dict(sign=m,frames=fr,hits=hit,cancel=can if hit else [],status="none" if not hit else "eased" if can else "present",units=base*f,why=why)
def moonav(c):
    S={p["name"]:int(p["longitude"]//30) for p in c["planets"]};S["Lagna"]=SIGNS.index(c["lagna"]["sign"]);row=[0]*12;who=[[] for _ in range(12)]
    for q,pl in AV["Moon"].items():
        for n in pl: row[(S[q]+n-1)%12]+=1;who[(S[q]+n-1)%12].append(q)
    assert sum(row)==49;return dict(row=row,who=who)
HARSH=("Mars","Saturn","Rahu","Ketu","Sun")
OWN={"Sun":[4],"Moon":[3],"Mars":[0,7],"Mercury":[2,5],"Jupiter":[8,11],"Venus":[1,6],"Saturn":[9,10]};EX=dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6)
def side(c,sc,jc):
    """Marriage side of one chart: four signals, 1 / half / 0."""
    v={"strong":1,"middle":.5,"weak":0};L=sc["rising"];l7=SIGN_LORD[(L+6)%12];res={p["p"]:p.get("res") for p in sc["planets"]};h7=sc["houses"][6]
    seen=set(h7["sits"])|set(h7["sees"]);soft=[p for p in seen if p in("Jupiter","Venus") or(p=="Moon" and sc["waxing"])];hard=[p for p in seen if p in("Mars","Saturn","Rahu","Ketu")]
    comp=1 if soft and not hard else 0 if hard and not soft else .5
    D=jc["D9"];nl=SIGNS.index(D["lagna"]);nl7=SIGN_LORD[(nl+6)%12];ns,nh=SIGNS.index(D["planets"][nl7][0]),D["planets"][nl7][1]
    good=ns in OWN[nl7] or ns==EX[nl7];deb=ns==(EX[nl7]+6)%12
    d9=1 if good or(nh in(1,2,4,5,7,9,10,11) and not deb) else 0 if deb or nh in(6,8,12) else .5
    sig=dict(lord=v[res[l7]],venus=v[res["Venus"]],house=comp,d9=d9);t=sum(sig.values())
    return dict(l7=l7,l7res=res[l7],l7house=next(p["house"] for p in sc["planets"] if p["p"]==l7),venres=res["Venus"],soft=sorted(soft),hard=sorted(hard),d9lagna=nl,d9l7=nl7,d9sign=ns,d9house=nh,signals=sig,total=t,check=1 if t>=2.5 else .5 if t>=1.5 else 0)
def cross(a,b):
    """a = groom, b = bride (vedic charts)."""
    A={p["name"]:int(p["longitude"]//30) for p in a["planets"]};B={p["name"]:int(p["longitude"]//30) for p in b["planets"]};la,lb=SIGNS.index(a["lagna"]["sign"]),SIGNS.index(b["lagna"]["sign"])
    over={"groom_in_bride":{p:(s-lb)%12+1 for p,s in A.items()},"bride_in_groom":{p:(s-la)%12+1 for p,s in B.items()}}
    soft=[];hard=[]
    for w,o in over.items():
        soft+=[[w,p,o[p]] for p in("Moon","Venus","Jupiter") if o[p] in(1,5,7,9,11)];hard+=[[w,p,o[p]] for p in("Mars","Saturn") if o[p] in(1,7,8)]
    l1,l2=SIGN_LORD[la],SIGN_LORD[lb];r=[rel(l1,l2),rel(l2,l1)];fr=l1==l2 or r==[1,1]
    d=lambda x,y:(y-x)%12+1
    links=[]
    if B["Moon"]==la: links.append("m_g")
    if A["Moon"]==lb: links.append("m_b")
    if d(la,lb)==7: links.append("opp")
    l7=SIGN_LORD[(la+6)%12];l7b=SIGN_LORD[(lb+6)%12]
    def moon_link(X,lx,moon):   # Prasna Marga 20.47-48 and 20.54: the partner's Moon sign against this chart (only the direct hits, not their trines)
        l7_=SIGN_LORD[(lx+6)%12];return [n for n,s in(("l7",X[l7_]),("venus",X["Venus"]),("exalt",EX[l7_]),("lagnalord",X[SIGN_LORD[lx]])) if s==moon]
    pg=[["g",x] for x in moon_link(A,la,B["Moon"])]+[["b",x] for x in moon_link(B,lb,A["Moon"])]   # g: her Moon in his chart
    return dict(over=over,soft=soft,hard=hard,lords=[l1,l2],rel=r,lords_ok=fr,lagna_dist=[d(lb,la),d(la,lb)],links=links,pm=pg,
      l7_in_partner=[over["groom_in_bride"][l7],over["bride_in_groom"][l7b]],l7=[l7,l7b],
      venus_mars=[A["Venus"]==B["Mars"],B["Venus"]==A["Mars"]],venus_rahu=[A["Venus"]==B["Rahu"],B["Venus"]==A["Rahu"]],venus_saturn=[A["Venus"]==B["Saturn"],B["Venus"]==A["Saturn"]],mars12=[d(B["Venus"],A["Mars"])==12,d(A["Venus"],B["Mars"])==12],
      sun=d(B["Sun"],A["Sun"]),moon=d(B["Moon"],A["Moon"]),venus=d(B["Venus"],A["Venus"]),mars=d(B["Mars"],A["Mars"]),jup=d(B["Jupiter"],A["Jupiter"]),el=[[ELS[la%4],ELS[lb%4]],[ELS[A["Moon"]%4],ELS[B["Moon"]%4]]],
      three=[fr,bool(links or pg),len(soft)>len(hard)],check=[0,0,.5,1][fr+bool(links or pg)+(len(soft)>len(hard))])
STARLORD=["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"];LIKE={"Rahu":"Saturn","Ketu":"Mars"}   # old saying: Rahu acts like Saturn and Ketu like Mars
ELEMENT=[0]*5+[1]*6+[2]*5+[3]*6+[4]*5;BIRD=[0]*5+[1]*6+[2]*6+[3]*5+[4]*5   # Prasna Marga 21.47 (Earth Water Fire Air Ether) and 21.37
def family(n): return (n+(n>20))%7   # star families, Prasna Marga 21.35: the list of 28 stars, with Abhijit as number 22, runs in turns of seven
def el_ok(a,b): return 1 if a==b or {a,b}=={2,3} or(0 in(a,b) and 4 not in(a,b)) else 0 if {a,b}=={1,2} else .5   # Prasna Marga 21.47 and 21.49
W40=dict(dina=3,gana=6,mahendra=2,stree_deergha=2,yoni=4,rasi=7,rasyadhipati=5,vasya=2,rajju=8,vedha=1)   # Natarajan, page 5
UNSUITED=[{2,8},{8,14},{13,19},{16,22},{22,1},{23,2}];HAPPY=[{5,11},{10,16},{13,7},{6,12},{20,26},{18,24},{19,25},{1,7}]   # Kalaprakasika 13, star pairs
def more(a,b,ma,mb,x,ten):
    """Extra comparisons of the second edition. a, ma = groom; b, mb = bride."""
    gn,bn=int(ma//NAK_SPAN),int(mb//NAK_SPAN);P=[{p["name"]:p for p in c["planets"]} for c in(a,b)]
    n1,n2=STARLORD[gn%9],STARLORD[bn%9];u,v=LIKE.get(n1,n1),LIKE.get(n2,n2)
    pg,pb=gn*4+M._pada(ma),bn*4+M._pada(mb);lay=lambda d:d not in(2,12,6,8)
    harsh=[[sum((int(p[q]["longitude"]//30)-s)%12+1 in(1,4,7,8,12) for q in HARSH) for s in(SIGNS.index(c["lagna"]["sign"]),int(p["Moon"]["longitude"]//30))] for c,p in zip((a,b),P)]
    who=[[[q for q in HARSH if (int(p[q]["longitude"]//30)-s)%12+1 in(1,4,7,8,12)] for s in(SIGNS.index(c["lagna"]["sign"]),int(p["Moon"]["longitude"]//30))] for c,p in zip((a,b),P)]
    js=[]
    for c,p in zip((a,b),P):
        L=c["lagna"]["longitude"];l=int(L//30);js.append(int((p[SIGN_LORD[l]]["longitude"]+p[SIGN_LORD[(l+6)%12]]["longitude"])%360//30))
    val=dict(agree=1,middling=.5,disagree=0);gm,bm=int(ma//30),int(mb//30)
    return dict(starlords=[n1,n2],like=[u,v],starrel=[rel(u,v),rel(v,u)],star_ok=u==v or(rel(u,v)==1 and rel(v,u)==1),element=[ELEMENT[gn],ELEMENT[bn]],el_ok=el_ok(ELEMENT[gn],ELEMENT[bn]),bird=[BIRD[gn],BIRD[bn]],family=[family(gn),family(bn)],
      pada_count=(pg-pb)%108+1,pair="happy" if {gn,bn} in HAPPY else "unsuited" if {gn,bn} in UNSUITED else None,scale40={k:W40[k]*val[ten[k]] for k in W40},total40=sum(W40[k]*val[ten[k]] for k in W40),
      layers=dict(Moon=[x["moon"],lay(x["moon"])],Sun=[x["sun"],lay(x["sun"])],Venus=[x["venus"],lay(x["venus"])]),mercury12=[x_["Mercury"]["house"]==12 for x_ in P],harsh=harsh,harsh_who=who,jr=js,jr_hit=[js[0]==bm,js[1]==gm])
def years(c,sc,ys=(2027,2028,2029,2030,2031)):
    P={p["p"]:p for p in sc["planets"]};out=[]
    def cond(l):
        q=P[l] if l not in("Rahu","Ketu") else P[P[l]["lord"]];return q["res"]
    for y in ys:
        t=f"{y}-07-01";md=next(m for m in c["vimshottari"]["mahadashas"] if str(m["start"])[:10]<=t<str(m["end"])[:10]);ad=next(s for s in md["sub"] if str(s["start"])[:10]<=t<str(s["end"])[:10])
        r=[cond(md["lord"]),cond(ad["lord"])];out.append(dict(y=y,md=md["lord"],ad=ad["lord"],res=r,hard=r[1]=="weak"))
    return out
GOOD={"Jupiter":(2,5,7,9,11),"Saturn":(3,6,11),"Rahu":(3,6,11),"Ketu":(3,6,11)}   # good places of a transit from the Moon, Phaladeepika 26, as in the basic course
def periods(c,sc,today,until="2030-12-31"):
    """Every sub dasha from today on: main lord, sub lord, dates, place of the sub lord counted from the main lord in the birth chart, houses it rules and sits in, its result."""
    P={p["p"]:p for p in sc["planets"]};out=[]
    for m in c["vimshottari"]["mahadashas"]:
        for s in m["sub"]:
            a,z=str(s["start"])[:10],str(s["end"])[:10]
            if z<=today or a>until: continue
            q=P[s["lord"]];out.append(dict(md=m["lord"],ad=s["lord"],start=a,end=z,place=(q["house"]-P[m["lord"]]["house"])%12+1,owns=q["owns"],house=q["house"],res=q.get("res") or P[q["lord"]]["res"]))
    return out
def first_dasha(c):
    """The dasha at birth: how far the Moon has gone in its star and how many years are left."""
    x=next(p["longitude"] for p in c["planets"] if p["name"]=="Moon");n=int(x//NAK_SPAN);gone=x-n*NAK_SPAN;Y=dict(Ketu=7,Venus=20,Sun=6,Moon=10,Mars=7,Rahu=18,Jupiter=16,Saturn=19,Mercury=17)[STARLORD[n%9]]
    return dict(nak=n,start=n*NAK_SPAN,moon=x,gone=gone,lord=STARLORD[n%9],years=Y,left=Y*(1-gone/NAK_SPAN))
def sky(today,until=2031):
    """The slow planets on the day of the consultation and the days (Indian time) on which they change their sign."""
    at=lambda d,h=23,mi=59:{p["name"]:p for p in raw((d.year,d.month,d.day,h,mi,28.61,77.21,"Delhi"))["planets"]};SL=("Jupiter","Saturn","Rahu","Ketu")
    d=date.fromisoformat(today);P=at(d,12,0);now={k:dict(sign=int(P[k]["longitude"]//30),deg=round(P[k]["longitude"]%30,1),retro=bool(P[k]["retrograde"])) for k in P};mv=[];last={k:now[k]["sign"] for k in SL}
    while d.year<until:
        d+=timedelta(days=1);Q=at(d)
        for k in SL:
            s=int(Q[k]["longitude"]//30)
            if s!=last[k]: mv.append([str(d),k,s]);last[k]=s
    return dict(day=today,now=now,moves=mv)
def unknown(u,PE):
    """A partner without a birth time: the Moon from midnight to midnight, and the points for the first and the last star of that day."""
    y,m,d,la,lo,pl=u["day"];mo=lambda x:next(p["longitude"] for p in raw((y,m,d,x//60,x%60,la,lo,pl))["planets"] if p["name"]=="Moon");b=next(p["longitude"] for p in raw(PE[u["bride"]])["planets"] if p["name"]=="Moon")
    a,z=mo(0),mo(1439);ch=next((x for x in range(1440) if int(mo(x)//NAK_SPAN)!=int(a//NAK_SPAN)),None);P=raw((y,m,d,12,0,la,lo,pl))["planets"]
    return dict(groom=u["groom"],bride=u["bride"],day=u["day"],moon=[a,z],change=ch,early=dict(kuta=kuta(a,b),stars=stars(a,b)),late=dict(kuta=kuta(z,b),stars=stars(z,b)),signs={p["name"]:int(p["longitude"]//30) for p in P})
def couple(g,b,R,J,S):
    a,c=R[g],R[b];ma,mb=[next(p["longitude"] for p in x["planets"] if p["name"]=="Moon") for x in(a,c)]
    k=kuta(ma,mb);st=stars(ma,mb);m1,m2=mangal(a,S[g]),mangal(c,S[b]);s1,s2=side(a,S[g],J[g]),side(c,S[b],J[b]);x=cross(a,c);av1,av2=moonav(a),moonav(c)
    mb1,mb2=av2["row"][k["sign"][0]],av1["row"][k["sign"][1]]
    d1,d2=s1["d9lagna"],s2["d9lagna"];dd=(d1-d2)%12+1;q1,q2=SIGN_LORD[d1],SIGN_LORD[d2];fr=q1==q2 or(rel(q1,q2)==1 and rel(q2,q1)==1)
    d9=1 if dd%2==1 else .5 if dd in(4,10) or fr else 0
    y1,y2=years(a,S[g]),years(c,S[b]);both=sum(p["hard"] and q["hard"] for p,q in zip(y1,y2))
    big=[k["points"]["bhakoot"]==0 and not k["bhakoot_cancel"],k["points"]["nadi"]==0 and not k["nadi_cancel"]]
    pair={"none","eased"}
    mc=1 if (m1["status"]=="present")==(m2["status"]=="present") else 0
    malb=lambda q,sc:any(p["house"] in(1,4,7,8,12) for p in sc["planets"] if p["p"] in("Mars","Saturn"))
    bal=None
    if mc==0:
        o=S[b] if m1["status"]=="present" else S[g];bal=malb(None,o);mc=.5 if bal else 0
    rv=[st["rajju_same"] and not st["ease"],st["vedha"] and not st["ease"]]
    ck=dict(points=1 if k["total"]>=18 else 0,big=1-.5*sum(big),rajju=1-.5*sum(rv),mangal=mc,groom=s1["check"],bride=s2["check"],moons=1 if mb1>=4 and mb2>=4 else .5 if max(mb1,mb2)>=4 else 0,cross=x["check"],d9=d9,time=1 if both==0 else .5 if both<=2 else 0)
    A=ck["points"]+ck["big"]+ck["rajju"];B=sum(ck[z] for z in("mangal","groom","bride","moons","cross","d9"))
    votes=[A>=2,B>=4,ck["time"]>=1];res=["Low","Low","Medium","High"][sum(votes)]
    return dict(groom=g,bride=b,kuta=k,stars=st,mangal=[m1,m2],mangal_balance=bal,side=[s1,s2],moonav=[av1,av2],moon_pts=[mb1,mb2],cross=x,d9=dict(sign=[d1,d2],dist=dd,lords=[q1,q2],friends=fr),more=more(a,c,ma,mb,x,st["points"]),years=[y1,y2],both=both,checks=ck,sums=[A,B],votes=votes,result=res)
if __name__=="__main__":
    H=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else H
    L=lambda f:json.load(open(os.path.join(H,f)));PE,J,S,C=L("people.json"),L("charts.json"),L("score.json"),L("couples.json")
    R={k:raw(v) for k,v in PE.items() if k!="_today"};out={k:couple(v[0],v[1],R,J,S) for k,v in C.items()}
    T=PE.get("_today",date.today().isoformat());W=L("unknown.json") if os.path.exists(os.path.join(H,"unknown.json")) else {}
    json.dump(dict(grid=GRID,animals=ANIMAL,couples=out,sky=sky(T),time={k:periods(R[k],S[k],T) for k in R},birth={k:first_dasha(R[k]) for k in R},unknown={k:unknown(v,PE) for k,v in W.items()}),open(os.path.join(H,"match.json"),"w"));
    for k,v in out.items(): print(k,v["groom"],v["bride"],v["kuta"]["points"],v["kuta"]["total"],v["result"],v["checks"],[m["status"] for m in v["mangal"]])
