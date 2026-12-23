"""Where the slow planets stand on the day of the consultations, and when they change sign next. Writes now.json.
Needs pyswisseph in a venv.   Usage: python now.py"""
import json,os
from datetime import datetime,timedelta
import swisseph as swe
HERE=os.path.dirname(os.path.abspath(__file__));TODAY=json.load(open(HERE+"/people.json"))["_today"]
SIGNS="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
swe.set_sid_mode(swe.SIDM_LAHIRI)
def sign(b,t):
    x=swe.calc_ut(swe.julday(t.year,t.month,t.day,t.hour+t.minute/60-5.5),b,swe.FLG_SIDEREAL|swe.FLG_MOSEPH|swe.FLG_SPEED)[0];return int(x[0]//30),x[3]<0
out={"date":TODAY,"planets":{}}
for n,b in (("Saturn",swe.SATURN),("Jupiter",swe.JUPITER),("Rahu",swe.MEAN_NODE)):
    t=datetime.fromisoformat(TODAY)+timedelta(hours=23,minutes=59);s,r=sign(b,t);nx=[];q=s;u=t
    while len(nx)<3 and (u-t).days<1400:
        u+=timedelta(days=1);z=sign(b,u)[0]
        if z!=q:nx.append([u.date().isoformat(),SIGNS[z]]);q=z
    out["planets"][n]={"sign":SIGNS[s],"retrograde":r,"next":nx}
json.dump(out,open(HERE+"/now.json","w"),indent=1);print(json.dumps(out))
