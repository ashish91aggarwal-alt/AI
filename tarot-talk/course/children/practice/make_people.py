"""Finds birth details for the made-up people of the practice book: one parent for each rising sign, their children, three couples and three people for the tests.
The rising degree is never close to the edge of a sign or of a part of D7, so a small difference in an app does not change the chart."""
import os,sys,json,random
H=os.path.dirname(os.path.abspath(__file__));E=os.environ.get("ASTRO_ENGINE",os.path.join(H,"../../../astro-engine"));sys.path[:0]=[E+"/engine"]
from chart import BirthData,vedic_chart
R=random.Random(2027)
C=[("Jaipur",26.9124,75.7873),("Bhopal",23.2599,77.4126),("Chennai",13.0827,80.2707),("Kolkata",22.5726,88.3639),("Surat",21.1702,72.8311),("Amritsar",31.634,74.8723),("Guwahati",26.1445,91.7362),("Nashik",19.9975,73.7898),("Kochi",9.9312,76.2673),("Dehradun",30.3165,78.0322),("Mumbai",19.076,72.8777),("Bengaluru",12.9716,77.5946)]
def ok(d,edge):return min(d%30,30-d%30)>1.5 and min((d%30)%edge,edge-(d%30)%edge)>.7
def find(y0,y1,rise=None,city=None):
    while True:
        c=city or R.choice(C);t=[R.randint(y0,y1),R.randint(1,12),R.randint(1,28),R.randint(0,23),R.randint(0,59),c[1],c[2],c[0]]
        v=vedic_chart(BirthData(*t[:5],5.5,*t[5:7],place=t[7]));L=v["lagna"]["longitude"];m=next(p["longitude"] for p in v["planets"] if p["name"]=="Moon")
        if rise is not None and int(L//30)!=rise:continue
        if ok(L,30/7) and ok(m,30/7) and .5<m%(40/3)<12.8:return t,c
P={"_today":"2026-12-22"}
pairs=["smita vihaan","girish myra","naina reyansh","prakash anika","shabana zaid","dinesh ritika","lakshmi parth","peter ethan","rukmini nitya","kamal arnav","bela pihu","santosh veer"]
for i,p in enumerate(pairs):
    a,b=p.split();P[a],c=find(1976,1992,i);P[b],_=find(2010,2021,None,c)
for a,b in (("kritika","alok"),("nargis","javed"),("mansi","gaurav"),("monika","rajat")):
    P[a],c=find(1988,1998);P[b],_=find(1985,1996,None,c)
P["sudha"],c=find(1962,1970);P["abhay"],_=find(1994,1999,None,c);P["bimla"],c=find(1980,1986);P["tushar"],_=find(2011,2014,None,c)
json.dump(P,open(H+"/people.json","w"),indent=0,ensure_ascii=False);print(len(P)-1)
# The third couple was chosen from a larger search, because the book needs one couple with a single vote.
P["mansi"]=[1991,2,14,1,43,13.0827,80.2707,"Chennai"];P["gaurav"]=[1996,9,8,0,45,26.9124,75.7873,"Jaipur"]
json.dump(P,open(H+"/people.json","w"),indent=0,ensure_ascii=False)
