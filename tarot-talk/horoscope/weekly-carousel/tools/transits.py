"""Sidereal (Lahiri) transits for one week, times in IST.
python3 transits.py <monday>T00:00 <out.json>
Each event has "time_ist" (short text for people and slides, e.g. "Wed 09 Dec 06:30")
and "time_iso" (full date and time with year, used for sorting)."""
import swisseph as swe, json, sys, datetime as dt
swe.set_sid_mode(swe.SIDM_LAHIRI)
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
P={"Sun":swe.SUN,"Moon":swe.MOON,"Mercury":swe.MERCURY,"Venus":swe.VENUS,"Mars":swe.MARS,"Jupiter":swe.JUPITER,"Saturn":swe.SATURN,"Rahu":swe.MEAN_NODE}
F=swe.FLG_SIDEREAL|swe.FLG_SPEED
IST=dt.timedelta(hours=5,minutes=30)
STEP=dt.timedelta(minutes=10)
def jd(t): u=t-IST; return swe.julday(u.year,u.month,u.day,u.hour+u.minute/60)
def pos(t,p):
    r=swe.calc_ut(jd(t),P[p],F)[0]; return r[0], r[3]
start=dt.datetime.fromisoformat(sys.argv[1]); end=start+dt.timedelta(days=7)
out={"week_start":sys.argv[1],"positions_start":{},"events":[]}
def event(t,what): out["events"].append({"time_ist":t.strftime("%a %d %b %H:%M"),"time_iso":t.isoformat(timespec="minutes"),"what":what})
for p in P:
    l,s=pos(start,p); out["positions_start"][p]={"sign":SIGNS[int(l//30)],"deg":round(l%30,1),"retro":s<0}
out["positions_start"]["Ketu"]={"sign":SIGNS[int(((pos(start,"Rahu")[0]+180)%360)//30)]}
t=start; prev={p:pos(t,p) for p in P}
while t<end:
    t2=t+STEP
    for p in P:
        l,s=pos(t2,p); l0,s0=prev[p]
        if int(l//30)!=int(l0//30): event(t2,f"{p} enters {SIGNS[int(l//30)]}")
        if (s<0)!=(s0<0) and p!="Rahu": event(t2,f"{p} turns {'retrograde' if s<0 else 'direct'}")
        prev[p]=(l,s)
    t=t2
# moon phase: new/full
elong=lambda x:(pos(x,"Moon")[0]-pos(x,"Sun")[0])%360
t=start
while t<end:
    t2=t+STEP; a,b=elong(t),elong(t2)
    if a>b: event(t2,"New Moon (Amavasya)")
    if a<180<=b: event(t2,"Full Moon (Purnima)")
    t=t2
out["events"].sort(key=lambda e: e["time_iso"])   # real date and time, so year changes sort correctly
json.dump(out,open(sys.argv[2],"w"),indent=1); print(json.dumps(out,indent=1))
