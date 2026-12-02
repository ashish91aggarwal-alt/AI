import swisseph as swe, json, sys, datetime as dt
swe.set_sid_mode(swe.SIDM_LAHIRI)
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
P={"Sun":swe.SUN,"Moon":swe.MOON,"Mercury":swe.MERCURY,"Venus":swe.VENUS,"Mars":swe.MARS,"Jupiter":swe.JUPITER,"Saturn":swe.SATURN,"Rahu":swe.MEAN_NODE}
F=swe.FLG_SIDEREAL|swe.FLG_SPEED
IST=dt.timedelta(hours=5,minutes=30)
def jd(t): u=t-IST; return swe.julday(u.year,u.month,u.day,u.hour+u.minute/60)
def pos(t,p):
    r=swe.calc_ut(jd(t),P[p],F)[0]; return r[0], r[3]
start=dt.datetime.fromisoformat(sys.argv[1]); end=start+dt.timedelta(days=7)
out={"week_start":sys.argv[1],"positions_start":{},"events":[]}
for p in P:
    l,s=pos(start,p); out["positions_start"][p]={"sign":SIGNS[int(l//30)],"deg":round(l%30,1),"retro":s<0}
out["positions_start"]["Ketu"]={"sign":SIGNS[int(((out and pos(start,'Rahu')[0])+180)%360//30)]}
t=start; prev={p:pos(t,p) for p in P}
while t<end:
    t2=t+dt.timedelta(minutes=10)
    for p in P:
        l,s=pos(t2,p); l0,s0=prev[p]
        if int(l//30)!=int(l0//30): out["events"].append({"time_ist":t2.strftime("%a %d %b %H:%M"),"what":f"{p} enters {SIGNS[int(l//30)]}"})
        if (s<0)!=(s0<0) and p not in("Rahu",): out["events"].append({"time_ist":t2.strftime("%a %d %b %H:%M"),"what":f"{p} turns {'retrograde' if s<0 else 'direct'}"})
        prev[p]=(l,s)
    t=t2
# moon phase: new/full
sm=None; t=start
while t<end:
    t2=t+dt.timedelta(minutes=10)
    d=lambda x:(pos(x,'Moon')[0]-pos(x,'Sun')[0])%360
    a,b=d(t),d(t2)
    if a>b: out["events"].append({"time_ist":t2.strftime("%a %d %b %H:%M"),"what":"New Moon (Amavasya)"})
    if a<180<=b: out["events"].append({"time_ist":t2.strftime("%a %d %b %H:%M"),"what":"Full Moon (Purnima)"})
    t=t2
out["events"].sort(key=lambda e: dt.datetime.strptime("2026 "+e["time_ist"],"%Y %a %d %b %H:%M"))
json.dump(out,open(sys.argv[2],"w"),indent=1); print(json.dumps(out,indent=1))
