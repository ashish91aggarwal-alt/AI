import json, sys, time, pickle
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from public_test import person, rows, M
import volunteers
from ml import build, evaluate
people=[]
for o in M:
    if o not in rows: continue
    try:
        b,ev,occ=person(o)
        if ev: people.append((o,b,ev))
    except Exception: pass
t=time.time(); D=build(people); print("rows",len(D["y"]),"events",int(D["y"].sum()),"secs",round(time.time()-t),flush=True)
pickle.dump(D,open("ml_data.pkl","wb"))
