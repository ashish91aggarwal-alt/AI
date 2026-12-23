"""The counting rules of the course (Chapters 5, 6, 12 to 14, 16 to 19, 24 and 25) as one function, so that every answer in the practice book follows from them.
rules(o, s, transit): o is a person of facts.json, s the same person in score.json."""
SG="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split();LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
SEVEN="Sun Moon Mars Mercury Jupiter Venus Saturn".split();ASP={"Mars":(4,7,8),"Jupiter":(5,7,9),"Saturn":(3,7,10)}
def windows(tr,signs,until):
    def spans(p):
        t=tr[p]
        for i,(s,d) in enumerate(t):
            if any((x-SG.index(s))%12+1 in ASP[p]+(1,) for x in signs):yield d,(t[i+1][1] if i+1<len(t) else "2034")
    ev=sorted((max(a,c),min(b,d)) for a,b in spans("Saturn") for c,d in spans("Jupiter") if max(a,c)<min(b,d) and min(b,d)>"2026-12-22" and max(a,c)<until);m=[]
    for a,b in ev:
        if m and m[-1][1]==a:m[-1][1]=b
        else:m.append([a,b])
    return m
def rules(o,s,tr):
    li=SG.index(o["rising"]);sg={p:SG.index(x) for p,x in o["sign"].items()};h={p:(x-li)%12+1 for p,x in sg.items()};sc={p["p"]:(p["total"],p["res"]) for p in s["planets"] if p.get("res")}
    L=lambda k:LORD[(li+k-1)%12];see=lambda p,k:p in sc and (k-h[p])%12+1 in ASP.get(p,(7,));on=lambda p,k:h[p]==k or see(p,k);T=lambda p:sc[p][0];r={}
    # five starting points of Chapter 5: the highest total leads, and the rising sign leads when totals are equal
    st={"Rising":T(L(1)),"Moon":T("Moon"),"Sun":T("Sun")};first=max(st,key=lambda k:st[k]);r["starts"]=st;r["first"]=first;w={k:o["tenths"][k]["work"] for k in st};r["work"]=w
    ev={p:[] for p in SEVEN}
    for p in SEVEN:
        if w[first]==p:ev[p].append(["first",3])
        for k in st:
            if k!=first and w[k]==p:ev[p].append(["other",1])
        if h[p]==10:ev[p].append(["in10",2])
        if L(10)==p:ev[p].append(["lord10",2])
        if sc[p][1]=="strong":ev[p].append(["strong",2])
        if sc[p][1]=="weak":ev[p].append(["weak",-1])
    r["evidence"]=ev
    # six steps of Chapter 13
    v=[];cmp=lambda a,b,x,y:None if a==b or T(a)==T(b) else (x if T(a)>T(b) else y)
    v.append(cmp(L(6),L(1),"job","own"));v.append(cmp(L(6),L(7),"job","own"));a=[p for p in h if h[p]>=7];b=[p for p in h if h[p]>=10 or h[p]<=3];v.append("own" if max(len(a),len(b))>=5 else "job")
    ind=[[p,k,"in" if h[p]==k else "sees"] for p in("Sun","Moon","Mars","Rahu") for k in(1,10) if on(p,k)];v.append("own" if ind else "job")
    l3=L(3);lk=[]
    for k in(9,10):
        if L(k)==l3:lk.append(["owns",k])
        elif h[l3]==k:lk.append(["in",k])
        elif see(l3,k):lk.append(["sees",k])
        elif h[l3]==h[L(k)]:lk.append(["with",k])
        elif h[L(k)]==3:lk.append(["guest",k])
    v.append("own" if lk else "job");g=[[k,L(k),*sc[L(k)]] for k in(2,5,9,11)];wk=sum(x[3]=="weak" for x in g);sr=sum(x[3]=="strong" for x in g)
    r["six"]=dict(l1=L(1),l6=L(6),l7=L(7),l3=l3,h712=a,h103=b,ind=ind,link3=lk,gate=g,votes=v,gateRes="weak" if wk>=2 else "open" if sr>=2 else "half")
    # seven signs of Chapter 14
    A,B,C=L(1),L(6),L(10);strong=lambda p:sc[p][1]=="strong";pr=[]
    for x,y,k,m in((A,B,1,6),(A,C,1,10),(B,C,6,10)):
        if x==y:pr.append(["one",x,k,m])
        elif h[x]==h[y]:pr.append(["with",x,y])
        elif see(x,h[y]) and see(y,h[x]):pr.append(["look",x,y])
    g6=[p for p in SEVEN if h[p]==6 and strong(p)]
    r["seven"]=[strong(A),strong(B) or bool(g6),strong(C),bool(pr),strong("Sun") or on("Sun",10),on("Jupiter",10),strong("Saturn") or on("Saturn",10)];r["sevenInfo"]=dict(l1=A,l6=B,l10=C,in6=g6,link=pr,sun10=on("Sun",10),jup10=on("Jupiter",10),sat10=on("Saturn",10))
    # work planets of Chapter 24 in the order of the book
    wp=[["lord10",C]]+[["in10",p] for p in h if h[p]==10]+[["sees10",p] for p in SEVEN if see(p,10)]+[["with",p] for p in h if p!=C and h[p]==h[C] and h[p]!=10]+[["moon10",LORD[(sg["Moon"]+9)%12]],["amk",o["karaka"]["Amatyakaraka"]],["live",w[first]]]
    r["wp"]=wp;r["h"]=h;r["win"]=windows(tr,[(li+9)%12,sg[C]],"2028-07-25");r["d10h"]={p:x[1] for p,x in o["D10"].items()};r["d10s"]={p:x[0] for p,x in o["D10"].items()}
    sv=o["sav"];r["sum"]=[sv[1]+sv[5]+sv[9],sv[2]+sv[6]+sv[10]];r["lords"]=[L(k) for k in range(1,13)];r["asp"]={p:[k for k in range(1,13) if see(p,k)] for p in SEVEN}
    return r
if __name__=="__main__":   # compares with the printed examples
    import json,sys
    F=json.load(open("facts.json"));S=json.load(open("score.json"))
    for n in sys.argv[1:] or "meera imran kavita arjun harish riya suresh".split():
        r=rules(F["people"][n],S[n],F["transit"]);print(n,r["starts"],r["work"],{p:sum(x[1] for x in e) for p,e in r["evidence"].items()},r["six"]["votes"],r["six"]["gateRes"],r["seven"],r["win"],r["sum"])
