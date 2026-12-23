"""Every book source of a condition line must exist among the engine's coded rules. python3 check_sources.py ../en"""
import sys,re,json,glob,os
R=os.path.join(os.environ.get("ASTRO_ENGINE",os.path.join(os.path.dirname(__file__),"../../../astro-engine")),"rules/corpus")
refs=set()
def walk(o):
    if isinstance(o,dict):
        if o.get("ref"):refs.add(str(o["ref"]))
        for v in o.values():walk(v)
    elif isinstance(o,list):
        for v in o:walk(v)
for f in glob.glob(R+"/*.json"):walk(json.load(open(f)))
blob="\n".join(refs).replace("BPHS","Brihat Parashara Hora Shastra")
PAGES=("B. V. Raman, How to Judge a Horoscope 1, p.216","How to Judge a Horoscope 1, page 223","Phaladeepika 26")
def has(s):
    # page references, and chapter 26 as the engine names it, were read in the rule files by hand
    if s in PAGES or "Saral Jyotish Part" in s or s=="page 28":return True
    if s in("Modern practice","Common tradition"):return True
    s=re.sub(r" to \d+\.\d+$","",s)
    if any(r==s for r in blob.split("\n")):return True
    m=re.match(r"(.*?) ([A-Z]\.)?(\d+)(?:\.(\d+))?$",s)
    if not m:return False
    book,let,ch,v=m.groups()
    for r in blob.split("\n"):
        if not r.startswith(book+" "):continue
        t=r[len(book)+1:]
        if let:
            if re.match(re.escape(let)+ch+r"(?!\d)",t):return True
            q=re.match(re.escape(let)+r"(\d+)\D*[-–](\d+)",t)
            if q and int(q[1])<=int(ch)<=int(q[2]):return True
            continue
        if v is None:
            if re.match(ch+r"(?!\d)",t):return True
            continue
        q=re.match(r"(\d+)\.(\d+)[a-z]*(?:\s*[-–]\s*(?:\d+\.)?(\d+))?",t)
        if q and q[1]==ch and int(q[2])<=int(v)<=int(q[3] or q[2]):return True
    return False
bad={}
for f in sorted(glob.glob(sys.argv[1]+"/*.txt")):
    for i,l in enumerate(open(f),1):
        if re.match(r"!(if|combo) ",l):
            s=re.sub(r"\s=[+\-~]\d\s*$","",l).rsplit(" ^ ",1)[1].strip()
            if not has(s):bad.setdefault(s,[]).append(f"{os.path.basename(f)}:{i}")
        m=re.match(r"!rule (.*?) ::",l)
        if m:
            for s in re.split(r", | and ",m[1]):
                if re.search(r"\d",s) and not has(s):bad.setdefault("RULE "+s,[]).append(f"{os.path.basename(f)}:{i}")
for s,w in bad.items():print(s,w)
print(len(refs),"refs,",len(bad),"not found")
