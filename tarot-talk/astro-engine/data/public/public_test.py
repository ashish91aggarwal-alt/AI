import csv, json, random, sys, os, statistics, time
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from multiprocessing import Pool
from datetime import datetime
from chart import BirthData
from validate import test_events, EVENT_MAP
from volunteers import geocode
MAP={"marriage_end":"marriage_end","career_end":"career_end","job_start":"job_start","team_start":"job_start","award":"promotion","child_birth":"child_birth","marriage":"marriage","degree":"degree"}
rows={r["OGID"]:r for r in csv.DictReader(open("ogdb-time.csv",encoding="utf-8"),delimiter=";") if r["DATE-UT"]}
M=json.load(open("match.json")); E=json.load(open("events.json"))
try:
    _H=json.load(open("hard_events.json")); _H.pop("_done",None)
    for k,v in _H.items(): E.setdefault(k,[]).extend(v)
except Exception: pass
def person(ogid):
    r=rows[ogid]; ev=E.get(M[ogid],[])
    ut=datetime.fromisoformat(r["DATE-UT"].replace(" ","T")[:16])
    lat,lon=float(r["LAT"]),float(r["LG"])
    g=geocode(r["PLACE"].title(), "India" if r["CY"]=="IN" else r["CY"])
    if g and abs(g[0]-lat)<1.5 and abs(g[1]-lon)>1.5 and abs(g[1]+lon)<1.0: lon=-lon   # sign-flipped longitude
    seen=set(); out=[]
    for e in sorted(ev,key=lambda e:e["date"]):
        y=int(e["date"][:4])
        if y<ut.year+16 or y>2025: continue
        k=(MAP[e["type"]],e["date"][:7])
        if k in seen: continue
        seen.add(k); out.append({"type":k[0],"date":e["date"][:7]+"-15"})
    return BirthData(ut.year,ut.month,ut.day,ut.hour,ut.minute,0.0,lat,lon), out[:12], r["OCCU"]
def run(ogid):
    try:
        b,ev,occ=person(ogid)
        if len(ev)<3: return None
        rnd=random.Random(ogid); h,m=rnd.randint(0,23),rnd.randint(0,59)
        fake=BirthData(b.year,b.month,b.day,h,m,0.0,b.lat,b.lon)
        real=test_events(b,ev); f=test_events(fake,ev)
        return {"id":ogid,"occ":occ,"n":len(ev),"real":real["mean_timing_percentile"],"rand":f["mean_timing_percentile"],
                "dir_real":real["direction_hit_rate"],"dir_rand":f["direction_hit_rate"],"events":real["events"]}
    except Exception as e:
        return {"id":ogid,"err":str(e)[:100]}
if __name__=="__main__":
    ids=[o for o in M if o in rows]
    out_f="public_results.jsonl"; done={json.loads(l)["id"] for l in open(out_f)} if os.path.exists(out_f) else set()
    todo=[o for o in ids if o not in done]; T=time.time()
    with Pool(os.cpu_count()) as p, open(out_f,"a") as f:
        for r in p.imap_unordered(run,todo,chunksize=4):
            if r: f.write(json.dumps(r)+"\n")
            else: f.write(json.dumps({"id":"skip"})+"\n") if False else None
            if time.time()-T>540: break
    print("ok")
