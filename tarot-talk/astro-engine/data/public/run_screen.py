import json, sys, time
sys.path.insert(0,'/home/claude/astro/engine'); sys.path.insert(0,'/home/claude/astro/rules')
from public_test import person, rows, M
from screen import run_screen
people=[]
for o in M:
    if o not in rows: continue
    try:
        b,ev,occ=person(o)
        if len(ev)>=1: people.append((b,ev))
    except Exception: pass
print("people",len(people),"events",sum(len(e) for _,e in people),flush=True)
t=time.time(); R=run_screen(people); print("secs",round(time.time()-t))
json.dump(R,open("screen_results.json","w"),indent=1)
