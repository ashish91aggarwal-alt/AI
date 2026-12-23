"""Finds made-up birth details for the clients of the consultation chapters.  Usage: python src/clients/find.py <out folder> <births for each client>  (needs pyswisseph)"""
import sys,os,json,random
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,"../../../kit"))
import charts as C
C.TODAY="2026-12-22"
CITY=[("Delhi",28.61,77.21),("Mumbai",19.08,72.88),("Jaipur",26.91,75.79),("Lucknow",26.85,80.95),("Pune",18.52,73.86),("Chandigarh",30.73,76.78),("Kolkata",22.57,88.36),("Hyderabad",17.38,78.49),("Ahmedabad",23.02,72.57),("Bhopal",23.26,77.41),("Patna",25.59,85.14),("Indore",22.72,75.86),("Nagpur",21.15,79.09)]
WHO=dict(nishant=(2002,2004),shilpa=(1991,1994),ankita=(1998,2000),pramod=(1978,1982),samarth=(2009,2009),imtiaz=(1995,1997),rekha=(1986,1989),devendra=(1957,1960))
out,n=sys.argv[1],int(sys.argv[2])
for k,(a,b) in WHO.items():
    R=random.Random(k);P={"_today":C.TODAY};Q={}
    while len(Q)<n:
        ci=R.choice(CITY);t=[R.randint(a,b),R.randint(1,12),R.randint(1,28),R.randint(1,22),R.randint(0,59),ci[1],ci[2],ci[0]];x=C.build(t)
        m=next(p for p in x["planets"] if p["name"]=="Moon");l=(C.SIGNS.index(m["sign"])*30+m["deg"])%(10/3)
        if len(set(x["lagna_ok"]))>1 or not .5<l<2.83 or not 3<x["lagna"]["deg"]<27: continue
        i=f"c{len(Q)+1}";P[i]=t;Q[i]=x
    d=f"{out}/{k}";os.makedirs(d,exist_ok=True);json.dump(P,open(d+"/people.json","w"));json.dump(Q,open(d+"/charts.json","w"));print(k,len(Q))
