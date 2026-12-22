"""Writes ch/38.txt: the five practice charts. Tables are computed from charts.json, readings are hand written.
Usage: python3 practice.py"""
import json
from score import *
T=json.load(open("practice.json"))
o=[open("practice_intro.txt").read().rstrip()]
for j,t in enumerate(T):
    k=t["key"]
    o.append(f"""@sec Practice {j+1}: {t['name']}
%kundli s=300 chart={k} f=13.5 || {t['facts']}
### {t['name']} ke do sawaal
1. "{t['q1']}"
2. "{t['q2']}"
!samjho **Ishaara:** {t['hint']}
===
### Aapka kaam ka page: {t['name']}
| Grah | Ghar, rashi | Haal | Nateeja |
"""+"\n".join(f"| {g} | | | |" for g in ("Surya","Chandra","Mangal","Budh","Guru","Shukra","Shani","Rahu","Ketu"))+f"""

| | Sawaal 1 | Sawaal 2 |
| Vote 1: janm kundli | | |
| Vote 2: zoom chart | | |
| Vote 3: samay | | |
| Bharosa | | |
**Haan, lekin, isliye:**
%blank 3
====
## Jawab {j+1}: grahon ki report
{planets(k)}
^ Chapter 11 ka score card. Kul 2 ya zyada = Mazboot, 0 ya 1 = Beech ka, −1 ya kam = Kamzor; uchch ya apni rashi mein 1 par bhi Mazboot
!example **Pehli achhi baat:** {t['good']}
===
### {t['name']}: barah ghar ek nazar mein
{houses(k)}
{t['house']}
===
### {t['name']}: sawaal 1 ka jawab
"{t['q1']}"
| Kadam | Kya mila | |
{t['a1']}
{t['say1']}
===
### {t['name']}: sawaal 2 ka jawab
"{t['q2']}"
| Kadam | Kya mila | |
{t['a2']}
{t['say2']}
===
### {t['name']}: agla ek saal aur teen kaam
{t['year']}
{t['remedy']}
{t['never']}""")
o.append(open("practice_end.txt").read().rstrip())
open("ch/38.txt","w").write("\n".join(o)+"\n")
