"""What the books say about a condition, so that the meaning in a condition list comes from a book and not from imagination.
python3 conditions.py "L7@6"            every rule about this condition (the same codes as in conds.js, see README "Condition lists")
python3 conditions.py "Mars@7" "L7@7"   rules that need all of these together: use them to find special combinations
python3 conditions.py --words "kitchen.*south-east" --field vastu     search in the words of the rules, for Vastu, tarot, prashna, muhurta, Lal Kitab and others
Options: -n 40 (how many), --field natal,period,transit,prashna,muhurta,vastu,lal_kitab,nakshatra,annual,omen,remedy,method, --book Phaladeepika, --single (only rules with no further condition)
Each line shows: the reference, [how many conditions the rule needs, score, books that agree], and the rule in our own words. The score helps to put rules in order; the points in the course follow the ladder in the README.
SOFTEN means that the rule is harsh (death, illness, blame). Say it in a safe and kind way with its real topic, or leave it out."""
import sys,os,re,json,glob,argparse
ENGINE=os.environ.get("ASTRO_ENGINE") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../astro-engine")
sys.path.insert(0,os.path.join(ENGINE,"engine"))
import coded_eval as ce,coded_weigh as cw
HOUSES={"angle":[1,4,7,10],"trine":[1,5,9],"difficult":[6,8,12],"growth":[3,6,10,11]};GROUP={"angle":"kendra","trine":"trikona","difficult":"dusthana"}
SIGNS="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
PLANETS="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split()
def wanted(code):
    """One code of conds.js as the engine writes it: a list of atoms of which one must be present."""
    code=code.strip().lstrip("!");L=lambda x:int(x[1:]) if re.fullmatch(r"L\d+",x) else None
    if m:=re.fullmatch(r"(D\d+):(\w+)@(\w+)",code):return [{"in_varga":[m[1],m[2],m[3]]},*([{"in_navamsa":[m[2],m[3]]}] if m[1]=="D9" else [])]
    if m:=re.fullmatch(r"D9:(\w+)=(\w+)",code):return [{"navamsa_dignity":[m[1],m[2]]}]
    if m:=re.fullmatch(r"rising=([\w,]+)",code):return [{"lagna":s} for s in m[1].split(",")]+[{"lagna_kind":s} for s in m[1].split(",")]
    if m:=re.fullmatch(r"dasha=(\w+)",code):return [{"dasha_lord_of":L(m[1])}] if L(m[1]) else [{"dasha":m[1]}]
    if m:=re.fullmatch(r"(\w+)<>(\w+)",code):return [{"lords_exchange":sorted([L(m[1]) or 0,L(m[2]) or 0])}]
    if m:=re.fullmatch(r"(\w+)>(\w+)",code):
        a,b=m[1],m[2]
        if b.isdigit():return [{"aspects_house":[a,int(b)]}] if a in PLANETS else [{"house_aspected_by_"+a:int(b)}]
        return [{"lord_aspected_by":[L(b),a]}] if L(b) else [{"aspected_by":[b,a]}]
    if m:=re.fullmatch(r"(\w+)@(Moon|Sun)(\d+)",code):return [{"from_moon" if m[2]=="Moon" else "from_sun":[m[1],int(m[3])]}]
    if m:=re.fullmatch(r"(\w+)@([\w, ]+)",code):
        a,b=m[1],m[2];hs=HOUSES.get(b) or ([int(x) for x in b.split(",")] if b[0].isdigit() else None)
        if hs:
            if L(a):r=[{"lord_in":[L(a),h]} for h in hs]+([{"lord_"+GROUP[b]:L(a)}] if b in GROUP else [])
            elif a in("benefic","malefic"):r=[{a+"_in":h} for h in hs]
            else:r=[{"in_house":[a,h]} for h in hs]+([{GROUP[b]:a}] if b in GROUP else [])
            return r
        return [{"in_sign" if x in SIGNS else "in_nakshatra":[a,x]} for x in b.split(",")]
    if m:=re.fullmatch(r"(\w+)\+(\w+)",code):
        a,b=m[1],m[2]
        if L(a) and L(b):return [{"lords_together":sorted([L(a),L(b)])}]
        if L(a) or L(b):return [{"lord_with":[L(a) or L(b),b if L(a) else a]}]
        return [{"with":[a,b]},{"with":[b,a]}]
    if m:=re.fullmatch(r"(\w+)=(\w+)",code):
        a,b=m[1],m[2]
        if b=="empty":return [{"house_occupants_count":[int(a),0]}]
        if b in("strong","weak"):return [{"lord_"+b:L(a)}] if L(a) else [{b:a}]
        if b in("combust","retrograde","vargottama"):return [{b:a}]
        return [{"lord_dignity":[L(a),b]}] if L(a) else [{"dignity":[a,b]}]
    sys.exit(f"The code {code!r} is not understood. See README, \"Condition lists\".")
def atoms(c,neg=False):
    if isinstance(c,list):
        for x in c:yield from atoms(x,neg)
    elif isinstance(c,dict):
        for k,v in c.items():
            if k in("all","any"):yield from atoms(v,neg)
            elif k=="not":yield from atoms(v,True)
            elif not neg:yield json.dumps({k:sorted(v) if k in("lords_together","lords_exchange") else v})
def main():
    ap=argparse.ArgumentParser(usage=__doc__);ap.add_argument("codes",nargs="*");ap.add_argument("--words");ap.add_argument("--field");ap.add_argument("--book");ap.add_argument("-n",type=int,default=40);ap.add_argument("--single",action="store_true");o=ap.parse_args()
    if not o.codes and not o.words:sys.exit(__doc__)
    want=[{json.dumps(a) for a in wanted(c)} for c in o.codes];text={}
    for f in glob.glob(os.path.join(ENGINE,"rules/corpus/*.json")):
        d=json.load(open(f))
        for r in d["rules"] if isinstance(d,dict) else d:text[r["id"]]=r
    rows={}
    for i,e in ce.coded().items():
        if o.field and e["domain"] not in o.field.split(","):continue
        r=text.get(cw.base_id(i)) or {};ref,say=r.get("ref",i),str(r.get("content") or "")
        if o.book and o.book.lower() not in ref.lower():continue
        if o.words and not re.search(o.words,say,re.I):continue
        have=set(atoms(e.get("cond") or []))
        if not all(w&have for w in want):continue
        extra=max(0,len(have)-len(want));T=e.get("traits") or [{}]
        if o.single and extra:continue
        s=max(cw.score(i,e,t.get("key"),t.get("tone")) for t in T);ag=max(len(cw.agreement().get((e["domain"],cw.canon(e["cond"]),t.get("key"),t.get("tone")),{1})) if e.get("cond") else 1 for t in T)
        k=(ref,say);old=rows.get(k);soft=e.get("advisable") is False
        rows[k]=(min(extra,old[0]) if old else extra,max(s,old[1]) if old else s,max(ag,old[2]) if old else ag,soft or bool(old and old[3]))
    out=sorted(rows.items(),key=lambda x:(x[1][0],-x[1][1]))
    for (ref,say),(extra,s,ag,soft) in out[:o.n]:print(f"{ref} [{'single' if not extra else f'with {extra} more'}, score {s}, {ag} book{'s' if ag>1 else ''}]{' SOFTEN' if soft else ''} {say}")
    print(f"{min(o.n,len(out))} of {len(out)} rules")
main()
