"""Finds made-up birth details: many random births, worked out with the engine, so that build scripts can choose good examples.
Usage: python src/find_people.py <out folder> <births for each nakshatra> <seed>   (needs pyswisseph, like kit/charts.py)"""
import sys,os,json,random
H=os.path.dirname(os.path.abspath(__file__));K=os.path.join(H,"../../kit");sys.path.insert(0,K)
import charts as C
C.TODAY="2026-12-22"
CITY=[("Delhi",28.61,77.21),("Mumbai",19.08,72.88),("Jaipur",26.91,75.79),("Lucknow",26.85,80.95),("Pune",18.52,73.86),("Chandigarh",30.73,76.78),("Kolkata",22.57,88.36),("Chennai",13.08,80.27),("Bengaluru",12.97,77.59),("Ahmedabad",23.02,72.57),("Bhopal",23.26,77.41),("Patna",25.59,85.14),("Indore",22.72,75.86),("Nagpur",21.15,79.09),("Kochi",9.93,76.27)]
out,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R=random.Random(seed);got={k:0 for k in C.NAK};P={};Q={};c=0
while min(got.values())<n and c<n*200:
    c+=1;ci=R.choice(CITY);t=[R.randint(1962,2006),R.randint(1,12),R.randint(1,28),R.randint(0,23),R.randint(0,59),ci[1],ci[2],ci[0]]
    b=C.vedic_chart(C.BirthData(t[0],t[1],t[2],t[3],t[4],5.5,t[5],t[6],place=t[7]));m=next(p for p in b["planets"] if p["name"]=="Moon")["longitude"];k=C.NAK[int(m//(360/27))];z=m%(10/3)
    if got[k]>=n or not .5<z<2.83: continue
    x=C.build(t)
    if len(set(x["lagna_ok"]))>1: continue
    key=f"p{len(P)+1}";P[key]=t;Q[key]=x;got[k]+=1
os.makedirs(out,exist_ok=True);json.dump(P,open(out+"/people.json","w"));json.dump(Q,open(out+"/charts.json","w"));print(c,"births,",len(P),"kept")
