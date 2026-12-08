"""Plan snapshot on 40 fixed random charts, to compare two engine versions (did anything good get lost?).
Usage: python3 tests/plan_snapshot.py <repo root> > snap.json   (run once on the old checkout, once on the new)
Then compare: areas, cards, plan items, daily minutes, prayers, and which steps left or joined the plan."""
import sys,random,json,re
root=sys.argv[1]; sys.path[:0]=[root+'/tarot-talk/astro-engine/engine',root+'/tarot-talk/astro-engine/rules']
import problem_reading as PR
from chart import BirthData
from datetime import datetime
rng=random.Random(7); T=datetime(2026,12,7,12); res=[]
P=["money","job, promotion","shaadi","married life","health, stress","business loss","children","sleep, overthinking","property","savings","debt"]
for i in range(40):
    b=BirthData(rng.randint(1955,2005),rng.randint(1,12),rng.randint(1,28),rng.randint(0,23),rng.randint(0,59),5.5,round(rng.uniform(9,31),2),round(rng.uniform(69,91),2))
    pr=rng.choice(P); keys=PR.resolve(pr,"married")
    o=PR.reading(b,keys,T,"female",pr,{"relation":"married","debt":"yes"})
    sw=o["start_with"]
    res.append({"areas":[a["key"] for a in o["areas"]],"cards":[c["planet"] for c in o["faults"]],
      "items":sw["once"]+sw["daily"]+sw["weekly"],"daily":len(sw["daily"]),"later":len(sw.get("later",[])),"mins":sw.get("daily_minutes")})
print(json.dumps(res))
