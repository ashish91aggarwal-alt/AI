"""Writes transits.json: the sign of the slow planets, with the dates on which they enter and leave it (Lahiri, Indian time).
clients.js prints the gochar table of a client from it. Needs pyswisseph in a venv.   Usage: python transits.py [first year] [last year]"""
import sys,os,json
from datetime import datetime,timedelta
import swisseph as swe
HERE=os.path.dirname(os.path.abspath(__file__));A,Z=[int(x) for x in(sys.argv[1:3] or (2024,2036))]
SIGN="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
BODY=dict(Jupiter=swe.JUPITER,Saturn=swe.SATURN,Rahu=swe.MEAN_NODE,Mars=swe.MARS)
swe.set_sid_mode(swe.SIDM_LAHIRI)
def sign(p,t): # t is Indian time
    u=t-timedelta(hours=5.5);jd=swe.julday(u.year,u.month,u.day,u.hour+u.minute/60)
    return int(swe.calc_ut(jd,BODY[p],swe.FLG_MOSEPH|swe.FLG_SIDEREAL)[0][0]//30)
def change(p,a,b): # the day on which the sign changes, between two days
    s=sign(p,a)
    while b-a>timedelta(minutes=2):
        m=a+(b-a)/2
        if sign(p,m)==s:a=m
        else:b=m
    return b.date().isoformat()
out={}
for p in BODY:
    t=datetime(A-3,1,1);rows=[[sign(p,t),None,None]]
    while t.year<=Z:
        n=t+timedelta(days=1);s=sign(p,n)
        if s!=rows[-1][0]:
            d=change(p,t,n);rows[-1][2]=d;rows.append([s,d,None])
        t=n
    out[p]=[[SIGN[s],a,b] for s,a,b in rows if a and b and b[:4]>=str(A)]
out["Ketu"]=[[SIGN[(SIGN.index(s)+6)%12],a,b] for s,a,b in out["Rahu"]]
json.dump(out,open(os.path.join(HERE,"transits.json"),"w"),indent=0);print({k:len(v) for k,v in out.items()})
