"""The three votes of a question chart, exactly as Chapter 26 teaches them."""
HEAD={2,4,5,6,7,10};ORB3=dict(Sun=15,Moon=12,Mars=8,Mercury=7,Jupiter=9,Venus=7,Saturn=9);FAST="Moon Mercury Venus Sun Mars Jupiter Saturn".split();SEE=dict(Mars=(4,7,8),Jupiter=(5,7,9),Saturn=(3,7,10));NICE={3,5,9,11};HARD={1,7,4,10}
LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
def sees_house(p,h,ho): return h in [(ho[p]+z-2)%12+1 for z in SEE.get(p,(7,))] and p not in("Rahu","Ketu")
def meet(p,q,L):
    """how two planets stand: kind (None, coming, passed, far), count, gap, orb"""
    if FAST.index(p)>FAST.index(q): p,q=q,p
    c=(int(L[q]//30)-int(L[p]//30))%12+1;orb=(ORB3[p]+ORB3[q])/2;g=L[q]%30-L[p]%30
    if c in(2,6,8,12): k="unseen"
    elif abs(g)>=orb: k="far"
    else: k="coming" if g>=0 else "passed"
    return dict(fast=p,slow=q,count=c,gap=round(abs(g),2),orb=orb,kind=k)
def votes(a,L,house,wax):
    so={p:int(x//30) for p,x in L.items()};ho={p:(s-a)%12+1 for p,s in so.items()};ben=["Jupiter","Venus","Mercury"]+(["Moon"] if wax else [])
    b1=[p for p in ben if ho[p]==1 or sees_house(p,1,ho)];v1=bool(b1) or a in HEAD
    hl=LORD[(a+house-1)%12];l1=LORD[a];b2=[p for p in dict.fromkeys(ben+[hl]) if ho[p]==house or sees_house(p,house,ho)];mal=[p for p in("Sun","Mars","Saturn","Rahu","Ketu") if ho[p]==house and p!=hl];v2=bool(b2) and len(mal)<2
    v3=False;how="none";third=None
    if l1==hl: m=None;how="same";v3=True
    else:
        m=meet(l1,hl,L);v3=m["kind"]=="coming";how="ithasala" if v3 else m["kind"]
        if not v3:
            for t in FAST:
                if t in(l1,hl): continue
                x,y=meet(t,l1,L),meet(t,hl,L)
                if FAST.index(t)<min(FAST.index(l1),FAST.index(hl)) and {x["kind"],y["kind"]}=={"coming","passed"}: v3=True;how="nakta";third=t;break
        elif "Moon" not in(l1,hl) and "coming" in(meet("Moon",l1,L)["kind"],meet("Moon",hl,L)["kind"]): how="kamboola";third="Moon"
    n=sum((v1,v2,v3));return dict(v1=v1,v2=v2,v3=v3,b1=b1,b2=b2,mal=mal,l1=l1,hl=hl,how=how,third=third,meet=m,res=["Low","Low","Medium","High"][n],ho=ho)
