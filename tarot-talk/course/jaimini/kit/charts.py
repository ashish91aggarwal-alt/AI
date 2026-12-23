"""Works out made-up birth charts with the astro engine. Reads people.json in a folder, {"name": [year,month,day,hour,minute,lat,lon,"Place"]},
and writes charts.json there. Needs pyswisseph in a venv.   Usage: python charts.py <folder> [name ...]"""
import sys,os,json
from datetime import date
HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get("ASTRO_ENGINE",os.path.join(HERE,"../../astro-engine"))
sys.path[:0]=[os.path.join(ENG,d) for d in("engine","rules")]
from chart import BirthData, vedic_chart, navamsa_sign, SIGNS
import vargas
NAK = "Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",")
def d7(l):   # saptamsha: odd sign counts from itself, even sign from its 7th (BPHS 6)
    s = int(l // 30); return (s + int(l % 30 // (30/7)) + (0 if s % 2 == 0 else 6)) % 12
def houses(c, fn):
    l = fn(c["lagna"]["longitude"])
    return {"lagna": SIGNS[l], "planets": {p["name"]: [SIGNS[fn(p["longitude"])], (fn(p["longitude"]) - l) % 12 + 1] for p in c["planets"]}}
def build(t):
    y,m,d,H,M,la,lo,pl = t
    def ch(dm): 
        x = H*60+M+dm; return vedic_chart(BirthData(y,m,d,x//60,x%60,5.5,la,lo,place=pl)) if 0<=x<1440 else None
    c = ch(0)
    P = {p["name"]: p for p in c["planets"]}
    ph = (P["Moon"]["longitude"] - P["Sun"]["longitude"]) % 360
    o = {"birth": f"{d}/{m}/{y} {H:02d}:{M:02d} {pl}", "lagna": {k: c["lagna"][k] for k in ("sign","degree_in_sign")} | {"deg": round(c["lagna"]["longitude"] % 30, 1)},
         "planets": [{k: p[k] for k in ("name","sign","degree_in_sign","house","dignity","retrograde")} | {"combust": p.get("combust"), "deg": round(p["longitude"] % 30, 1)} for p in c["planets"]],
         "moon": "badhta" if ph < 180 else "ghatta", "moon_phase": round(ph), "nak": NAK[int(P["Moon"]["longitude"]//(360/27))], "pada": int(P["Moon"]["longitude"]%(360/27)//(10/3))+1,
         "D9": houses(c, navamsa_sign), "D10": houses(c, vargas.d10), "D7": houses(c, d7)}
    o["D9_ok"] = [houses(ch(x), navamsa_sign)["lagna"] for x in (-5,5) if ch(x)]; o["D10_ok"] = [houses(ch(x), vargas.d10)["lagna"] for x in (-5,5) if ch(x)]; o["lagna_ok"] = [ch(x)["lagna"]["sign"] for x in (-10,10) if ch(x)]
    for md in c["vimshottari"]["mahadashas"]:
        if str(md["start"])[:10] <= TODAY < str(md["end"])[:10]:
            o["md"] = [md["lord"], str(md["start"])[:10], str(md["end"])[:10]]; o["ad"] = [[s["lord"], str(s["start"])[:10], str(s["end"])[:10]] for s in md["sub"] if str(s["end"])[:10] > TODAY][:4]
    o["mds"] = [[m_["lord"], str(m_["start"])[:10]] for m_ in c["vimshottari"]["mahadashas"]]
    return o
if __name__=="__main__":
    d=sys.argv[1];TODAY=json.load(open(os.path.join(d,"people.json"))).get("_today",date.today().isoformat());B={k:v for k,v in json.load(open(os.path.join(d,"people.json"))).items() if k!="_today"}
    out={k:build(v) for k,v in B.items()};json.dump(out,open(os.path.join(d,"charts.json"),"w"),indent=0);print(len(out),"charts")
