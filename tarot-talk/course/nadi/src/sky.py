"""Real movement of Jupiter, Saturn and Rahu through the signs (Lahiri), 2025 to 2036, for the gochar tables.   python src/sky.py"""
import swisseph as swe, json, os, datetime as dt
swe.set_sid_mode(swe.SIDM_LAHIRI)
S="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
out={}
def sign(p,j): return int(swe.calc_ut(j,p,swe.FLG_SIDEREAL|swe.FLG_SPEED)[0][0]//30)
for name,p in (("Jupiter",swe.JUPITER),("Saturn",swe.SATURN),("Rahu",swe.MEAN_NODE)):
    a=swe.julday(2024,1,1);end=swe.julday(2037,1,1);r=[];s=sign(p,a);start=a;j=a
    while j<end:
        j+=.25;n=sign(p,j)
        if n!=s:
            lo,hi=j-.25,j
            for _ in range(20):
                m=(lo+hi)/2
                if sign(p,m)==s: lo=m
                else: hi=m
            r.append([S[s],start,hi]);start=hi;s=n
    d=lambda x:(dt.datetime(*swe.revjul(x)[:3])+dt.timedelta(hours=swe.revjul(x)[3]+5.5)).strftime("%Y-%m-%d")
    out[name]=[[x,d(u),d(v)] for x,u,v in r]
json.dump(out,open(os.path.join(os.path.dirname(__file__),"../sky.json"),"w"),indent=0)
for k,v in out.items(): print(k,v)
