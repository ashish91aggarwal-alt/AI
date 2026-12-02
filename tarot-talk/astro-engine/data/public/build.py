import csv, json, time, sys
T0=time.time()
from wd import q, match_batch
rows=[r for r in csv.DictReader(open("ogdb-time.csv",encoding="utf-8"),delimiter=";") if r["DATE-UT"]]
try: M=json.load(open("match.json"))
except: M={}
done=set(json.load(open("done.json"))) if __import__("os").path.exists("done.json") else set()
for i in range(0,len(rows),100):
    if str(i) in done: continue
    if time.time()-T0>520: print("PAUSE"); sys.exit(0)
    mb=match_batch(rows[i:i+100])
    if mb is None: continue
    M.update(mb); done.add(str(i))
    json.dump(M,open("match.json","w")); json.dump(sorted(done),open("done.json","w"))
    print("match",i,len(M),flush=True); time.sleep(2)
PROPS={"marriage":("P26","P580"),"child_birth":None,"job_start":("P39","P580"),"award":("P166","P585"),"degree":("P69","P582"),"team_start":("P54","P580")}
qids=sorted(set(M.values())); E={}
for i in range(0,len(qids),400):
    vals=" ".join("wd:"+x for x in qids[i:i+400])
    parts=[]
    for k,v in PROPS.items():
        if v is None:
            parts.append(f'{{ ?p wdt:P40 ?c . ?c p:P569/psv:P569 ?tv . BIND("{k}" AS ?k) }}')
        else:
            parts.append(f'{{ ?p p:{v[0]} ?s . ?s pqv:{v[1]} ?tv . BIND("{k}" AS ?k) }}')
    res=q(f'SELECT ?p ?k ?t ?pr WHERE {{ VALUES ?p {{ {vals} }} {" UNION ".join(parts)} ?tv wikibase:timeValue ?t ; wikibase:timePrecision ?pr . }}')
    for b in res:
        if int(b["pr"]["value"])<10: continue
        E.setdefault(b["p"]["value"].rsplit("/",1)[1],[]).append({"type":b["k"]["value"],"date":b["t"]["value"][:10],"precision":int(b["pr"]["value"])})
    json.dump(E,open("events.json","w")); print("events",i,len(E),flush=True); time.sleep(2)
print("DONE")
