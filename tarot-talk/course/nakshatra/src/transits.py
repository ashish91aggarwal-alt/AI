"""Dates on which Jupiter, Saturn, Rahu and Ketu enter a nakshatra, 2027 to 2029, Lahiri, Indian time. Writes transits.json.   Usage: python src/transits.py"""
import swisseph as swe,json,os
from datetime import datetime,timedelta
N="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",")
swe.set_sid_mode(swe.SIDM_LAHIRI);S=360/27
def lon(p,j): return swe.calc_ut(j,p,swe.FLG_SIDEREAL|swe.FLG_MOSEPH)[0][0]
out={}
for nm,p in (("Jupiter",swe.JUPITER),("Saturn",swe.SATURN),("Rahu",swe.MEAN_NODE)):
    j=swe.julday(2027,1,1,-5.5);e=swe.julday(2030,1,1);cur=int(lon(p,j)//S);r=[["1 January 2027",cur]]
    while j<e:
        k=int(lon(p,j+1)//S)
        if k!=cur:
            a,b=j,j+1
            for _ in range(20):
                m=(a+b)/2
                if int(lon(p,m)//S)==cur: a=m
                else: b=m
            y,mo,d,h=swe.revjul(b+5.5/24);r.append([f"{d} {'January February March April May June July August September October November December'.split()[mo-1]} {y}",k]);cur=k
        j+=1
    out[nm]=r
# the same path cut at every change of sign too, from the day of the consultations: [day, star, sign]
MON="January February March April May June July August September October November December".split();seg={}
for nm,p in (("Jupiter",swe.JUPITER),("Saturn",swe.SATURN),("Rahu",swe.MEAN_NODE)):
    f=lambda j:(int(lon(p,j)//S),int(lon(p,j)//30));j=swe.julday(2026,12,22,-5.5);cur=f(j);r=[["22 December 2026",*cur]]
    while j<swe.julday(2028,7,1):
        if f(j+1)!=cur:
            a,b=j,j+1
            for _ in range(20):
                m=(a+b)/2
                if f(m)==cur: a=m
                else: b=m
            y,mo,d,h=swe.revjul(b+5.5/24);cur=f(b);r.append([f"{d} {MON[mo-1]} {y}",*cur]);j=b-1+1e-6 if f(j+1)!=cur else j
        j+=1
    seg[nm]=r
json.dump(seg,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../transit_signs.json"),"w"));print(seg)
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../transits.json"),"w"));print({k:len(v) for k,v in out.items()},out["Saturn"])
