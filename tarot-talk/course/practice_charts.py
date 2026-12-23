# Prints the three practice charts used in the course. Run from tarot-talk/astro-engine: python3 ../course/practice_charts.py
import sys,json;sys.path[:0]=['engine','rules']
from chart import BirthData, vedic_chart
from analysis import analyse
import yoga_registry as Y
from vargas import all_vargas
from jaimini import chara_karakas
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
charts={"A":BirthData(2000,1,1,12,0,5.5,28.6139,77.2090,place="New Delhi"),
 "B":BirthData(1990,8,15,6,30,5.5,19.0760,72.8777,place="Mumbai"),
 "C":BirthData(1985,3,23,21,10,5.5,26.9124,75.7873,place="Jaipur")}
for k,b in charts.items():
  c=vedic_chart(b); a=analyse(b,"2026-12-15")
  print("=== CHART",k,b.place,b.year,b.month,b.day,b.hour,b.minute)
  L=c['lagna']; print("Lagna",L['sign'],L['degree_in_sign'],L['nakshatra'],"D9",L['navamsa'])
  for p in c['planets']:
    print(f"  {p['name']:8} {p['sign']:12} {p['degree_in_sign']:12} H{p['house']:<3} {p['nakshatra']} p{p['pada']} D9 {p['navamsa']} R={p['retrograde']} C={p.get('combust')} {p.get('dignity','')}")
  for p in a['planets']:
    q=a['planets'][p] if isinstance(a['planets'],dict) else p
  print(" planets(analysis):", json.dumps(a['planets'],default=str)[:1500])
  lons={p['name']:p['longitude'] for p in c['planets']}
  print(" karakas:",[(x['karaka'],x['planet']) for x in chara_karakas(lons)])
  v=all_vargas(dict(lons,Lagna=L['longitude']))
  print(" D10:", {p:SIGNS[s] if isinstance(s,int) else s for p,s in v.get('D10',{}).items()} if 'D10' in v else list(v)[:5])
  r=Y.register(b,"2026-12-15")
  print(" yogas present:",[x['name'] for x in r['present']])
  print(" dasha:", json.dumps(a['dasha'],default=str)[:600])
