"""Adds transits and dasha dates for the client cases. Reads people.json, writes gochar.json: today's planets, the next sign changes of the slow planets, and for each person
the houses of today's planets from the rising sign and from the birth Moon, the balance of the first dasha and all antardashas of the running mahadasha. python gochar.py <folder>"""
import sys,os,json
import swisseph as swe
from datetime import date,timedelta
ENG=os.environ.get("ASTRO_ENGINE",os.path.expanduser("~/ai/tarot-talk/astro-engine"))
sys.path[:0]=[os.path.join(ENG,d) for d in("engine","rules")]
from chart import BirthData, vedic_chart, SIGNS
SLOW=["Saturn","Jupiter","Rahu","Ketu"]
d=sys.argv[1];P=json.load(open(d+"/people.json"));T=P.pop("_today")
def sky(x,h=12,m=0):
    c=vedic_chart(BirthData(x.year,x.month,x.day,h,m,5.5,28.6139,77.209,place="Delhi"));return {p["name"]:p for p in c["planets"]}
def aya(b):   # Lahiri ayanamsha at birth
    swe.set_sid_mode(swe.SIDM_LAHIRI);return round(swe.get_ayanamsa_ut(swe.julday(b[0],b[1],b[2],b[3]+b[4]/60-5.5)),4)
t=date.fromisoformat(T);S=sky(t);ch=[];a=sky(t,23,59)   # the sign at the end of the day, so a change belongs to the day on which it happens in India
for i in range(1,1100):
    x=t+timedelta(i);b=sky(x,23,59);ch+=[[p,b[p]["sign"],x.isoformat(),b[p]["retrograde"]] for p in SLOW if a[p]["sign"]!=b[p]["sign"]];a=b
o={"today":T,"sky":{p:[v["sign"],round(v["longitude"]%30,2),bool(v["retrograde"])] for p,v in S.items()},"changes":ch,"people":{}}
for k,b in P.items():
    y,m,dd,H,M,la,lo,pl=b;c=vedic_chart(BirthData(y,m,dd,H,M,5.5,la,lo,place=pl))
    L=int(c["lagna"]["longitude"]//30);Mo=next(p["longitude"] for p in c["planets"] if p["name"]=="Moon")
    f=lambda s,b0:(SIGNS.index(s)-b0)%12+1
    md=c["vimshottari"]["mahadashas"];r=next(q for q in md if str(q["start"])[:10]<=T<str(q["end"])[:10])
    o["people"][k]={"moon":round(Mo,4),"aya":aya(b),"today":{p:[f(v["sign"],L),f(v["sign"],int(Mo//30))] for p,v in S.items()},"next":[[p,s,x,f(s,L),f(s,int(Mo//30))] for p,s,x,_ in ch],
     "mds":[[q["lord"],str(q["start"])[:10],str(q["end"])[:10]] for q in md],"ads":[[q["lord"],str(q["start"])[:10],str(q["end"])[:10]] for q in r["sub"]]}
json.dump(o,open(d+"/gochar.json","w"),indent=0);print(o["sky"]);print(ch)
