import csv, json, time, urllib.parse, urllib.request, unicodedata, re, sys
EP="https://qlever.dev/api/wikidata"
PFX="""PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX pqv: <http://www.wikidata.org/prop/qualifier/value/>
PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
"""
UA={"User-Agent":"life-events-research/0.1 (research; contact via owner)","Accept":"application/sparql-results+json"}
def q(s):
    req=urllib.request.Request(EP+"?"+urllib.parse.urlencode({"query":PFX+s}),headers=UA)
    for k in range(4):
        try: return json.load(urllib.request.urlopen(req,timeout=180))["results"]["bindings"]
        except Exception as e:
            print("retry",e,file=sys.stderr); time.sleep(15*(k+1))
    return None
def norm(s): return re.sub(r"[^a-z]","","".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c)))
def match_batch(rows):
    dates=sorted({r["DATE"][:10] for r in rows})
    vals=" ".join(f'"{d}T00:00:00Z"^^xsd:dateTime' for d in dates)
    res=q(f'''SELECT ?p ?d ?l WHERE {{ VALUES ?d {{ {vals} }} ?p wdt:P569 ?d . ?p wdt:P31 wd:Q5 . ?p rdfs:label ?l . FILTER(LANG(?l) = "en" || LANG(?l) = "fr") }}''')
    if res is None: return None
    by={}
    for b in res: by.setdefault(b["d"]["value"][:10],[]).append((b["p"]["value"].rsplit("/",1)[1],norm(b["l"]["value"])))
    out={}
    for r in rows:
        fn=norm(r["FNAME"]); gn=norm(r["GNAME"].split()[0]) if r["GNAME"].strip() else ""
        c={qid for qid,l in by.get(r["DATE"][:10],[]) if fn and fn in l and (not gn or gn[:3] in l)}
        if len(c)==1: out[r["OGID"]]=c.pop()
    return out
if __name__=="__main__":
    rows=list(csv.DictReader(open("ogdb-time.csv",encoding="utf-8"),delimiter=";"))
    rows=[r for r in rows if r["DATE-UT"]]
    t=time.time(); m=match_batch(rows[:150]); print(len(m),"matched of 150 in",round(time.time()-t),"s"); print(list(m.items())[:5])
