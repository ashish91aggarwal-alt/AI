"""Works out every made-up chart in the course with the astro engine -> charts.json.   python charts.py [name ...] prints a summary"""
import sys, os, json
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../../astro-engine", d) for d in ("engine", "rules")]
from chart import BirthData, vedic_chart, navamsa_sign, SIGNS
import vargas
TODAY = "2026-12-22"
NAK = "Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",")
B = {  # name: (y,m,d,H,M,lat,lon,place)
 "rohan": (1996,12,6,19,10,26.8467,80.9462,"Lucknow"), "meera": (1992,8,14,6,45,26.9124,75.7873,"Jaipur"),
 "kabir": (1988,3,3,13,45,19.076,72.8777,"Mumbai"), "anita": (1975,11,21,4,30,26.4499,80.3319,"Kanpur"),
 "dev": (1993,5,17,22,10,28.6139,77.209,"Delhi"), "tara": (1995,10,9,9,5,18.5204,73.8567,"Pune"),
 "nisha": (1990,2,25,17,50,23.2599,77.4126,"Bhopal"), "imran": (1997,7,8,11,20,17.385,78.4867,"Hyderabad"),
 "suresh": (1980,12,30,8,0,23.0225,72.5714,"Ahmedabad"), "kavita": (1986,6,11,20,40,21.1458,79.0882,"Nagpur"),
 "harish": (1970,9,19,15,10,25.5941,85.1376,"Patna"), "geeta": (1983,4,27,1,35,25.3176,82.9739,"Varanasi"),
 "om": (1978,1,8,23,25,22.7196,75.8577,"Indore"), "riya": (2008,9,4,7,40,30.7333,76.7794,"Chandigarh"),
 "arjun": (1999,12,12,18,5,9.9312,76.2673,"Kochi"),
 "p1": (1991,1,19,10,0,22.5726,88.3639,"Kolkata"), "p2": (1984,7,30,21,15,31.634,74.8723,"Amritsar"),
 "p3": (2001,5,5,5,15,13.0827,80.2707,"Chennai"), "p4": (1973,10,12,14,20,21.1702,72.8311,"Surat"),
 "p5": (1996,3,27,0,40,26.1445,91.7362,"Guwahati"),
}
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
if __name__ == "__main__":
    out = {k: build(v) for k, v in B.items()}
    json.dump(out, open(os.path.join(HERE, "charts.json"), "w"), indent=0)
    for k in (sys.argv[1:] or out):
        c = out[k]; print(f"\n## {k} {c['birth']} | Lagna {c['lagna']['sign']} {c['lagna']['deg']} (±10m {c['lagna_ok']}) | {c['nak']} {c['pada']} | Moon {c['moon']} {c['moon_phase']}")
        print("  " + "; ".join(f"{p['name'][:3]} H{p['house']} {p['sign'][:3]} {p['deg']:.0f}{'R' if p['retrograde'] else ''}{'C' if p['combust'] else ''} {p['dignity'] or ''}" for p in c["planets"]))
        for v in ("D9","D10","D7"):
            if c[v]: print(f"  {v} {c[v]['lagna'][:3]}: " + " ".join(f"{n[:2]}{x[0][:3]}{x[1]}" for n, x in c[v]["planets"].items()), c.get(v+"_ok",""))
        print("  MD", c.get("md"), "AD", c.get("ad"))
