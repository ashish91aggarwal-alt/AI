import json, sys
from wd import q
used=set(json.load(open("match.json")).values())
res=q('''SELECT ?p ?b ?t WHERE {
  ?p wdt:P31 wd:Q5 ; p:P569/psv:P569 ?bv . ?bv wikibase:timeValue ?b ; wikibase:timePrecision 11 .
  ?p p:P26 ?s . ?s pqv:P582 ?tv . ?tv wikibase:timeValue ?t ; wikibase:timePrecision ?pr . FILTER(?pr >= 10)
  FILTER(?b >= "1850-01-01T00:00:00Z"^^xsd:dateTime && ?b < "2000-01-01T00:00:00Z"^^xsd:dateTime) }''')
if res is None: print("query failed"); sys.exit()
out={}
for r in res:
    qid=r["p"]["value"].rsplit("/",1)[1]
    if qid in used: continue
    out.setdefault(qid,{"birth":r["b"]["value"][:10],"ends":[]})["ends"].append(r["t"]["value"][:10])
json.dump(out,open("fresh_divorce.json","w")); print("fresh people",len(out),"events",sum(len(v["ends"]) for v in out.values()))
