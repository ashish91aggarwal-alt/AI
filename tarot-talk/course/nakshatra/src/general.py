"""Copies the general chapters from src/general/NN.txt to en/NN.txt and fills in the parts that come from src/facts.py.
%%GRID%% becomes the 63 lines "planet and lord of its pada"; {*=strong} and {L10#2,11,20} are written out as codes (see macro).
Usage: python3 src/general.py"""
import os,re,glob,json
from facts import *
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H)
SIGNS="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
OWN={"Sun":["Leo"],"Moon":["Cancer"],"Mars":["Aries","Scorpio"],"Mercury":["Gemini","Virgo"],"Jupiter":["Sagittarius","Pisces"],"Venus":["Taurus","Libra"],"Saturn":["Capricorn","Aquarius"]}
the=lambda p:"the "+p if p in("Sun","Moon") else p
cap=lambda s:s[0].upper()+s[1:]
LORDS="Ketu Venus Sun Moon Mars Rahu Jupiter Saturn Mercury".split()
def grid_lines(hi=0):
    o=[]
    for n,p in enumerate(LORDSORT):
        o.append(f"%list pada-grid-{p.lower()} | "+(f"{cap(the(p))} in the padas" if not hi else f"{HI[p]} padas mein"))
        for l in OWN:
            tone,s=grid(p,l,hi)
            o.append("!if {%s} %s :: %s ^ Modern practice =%s1"%(pada_code(p,l),(f"{cap(the(p))} is in a pada of {the(l)}" if not hi else f"{HI[p]} {HI[l]} ke pada mein ho"),s,tone))
    return "\n".join(o)
# end of every chapter: combined results, common mistakes, points to remember. src/ends.txt has them in both languages; the Hinglish goes to hi/words.json
MARK=dict(T="together",M="mistake",P="point")
def ends():
    d={};n=0
    for l in open(H+"/ends.txt",encoding="utf8"):
        l=l.rstrip("\n")
        if l.startswith("@"): n=int(l[1:]);d[n]=[]
        elif l and l[:2]!="%%": e,h=l[2:].split(" || ");d[n].append((l[0],e,h))
    return d
ENDS=ends()
def end_line(k,s): return f"!{MARK[k]} {s}"+(" ^ Modern practice" if k=="T" else "")
# four chapters keep their short table under its own heading, in the others the points to remember take its place
HEADS={5:("The five groups in short","5 groups short mein"),38:("The nine taras in short","9 taras short mein"),39:("The special stars in short","Special stars short mein"),44:("The four checks in short","4 checks short mein")}
HEAD_HI=dict(HEADS.values())
def with_end(n,t):
    if n not in ENDS: return t
    L=t.split("\n");i=next((k for k,l in enumerate(L) if l.startswith("## Quick guide")),None)
    if i is not None:
        j=i+1
        while j<len(L) and L[j].startswith(("|","%listtop")): j+=1
        L[i:j]=["## "+HEADS[n][0]]+L[i+1:j] if n in HEADS else []
    q=next((k for k,l in enumerate(L) if l.startswith("??")),len(L) if L[-1] else len(L)-1)
    L[q:q]=[end_line(k,e) for k,e,h in ENDS[n]]
    return "\n".join(L)
def pada_code(p,l):   # every pada whose Navamsha sign belongs to this lord
    return " or ".join(f"{p}@{NAK[k//4]} pada {k%4+1}" for k in range(108) if SIGNS[k%12] in OWN[l])
LORDSORT="Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split()
def macro(m):
    """{*=strong}, {*@7}: * is the lord of the birth star. {L10#2,11,20}: the planet is in the 2nd, 11th or 20th star from the birth star."""
    # the first part names the planet whose strength may change the points; "rising=movable,fixed,dual" is always true and names no planet
    c=[x.strip() for x in m.group(1).split("&")];o=[]
    if any("#" in x for x in c):
        for j in range(27):
            q=[];mo="Moon@"+NAK[j]
            for x in c:
                if "#" in x: a,n=x.split("#");q.append(a+"@"+",".join(NAK[(j+int(k)-1)%27] for k in n.split(",")))
                else: q.append(x)
            o.append(" & ".join(q[:1]+[mo]+q[1:]))
    else:
        for l in LORDS:
            if any(x in (f"*+{l}",f"{l}>*") for x in c): continue
            o.append(" & ".join(["rising=movable,fixed,dual","Moon@"+",".join(NAK[LORDS.index(l)+k] for k in(0,9,18))]+[x.replace("*",l) for x in c]))
    return "{"+" or ".join(o)+"}"
# A line "English ¦ Hinglish" holds both languages (all of src/clients, single lines of src/general). The Hinglish goes to hi/words.json as a whole line.
# "%%LIST home" brings a list of src/clients/lists.txt. The Hinglish of !if, !combo, !together and !rem holds only the words: code, name and source are added here.
def split_line(l,w):
    e,_,h=l.partition(" ¦ ")
    if h:
        m=re.match(r"(!(?:if|combo|together) )(\{[^}]*\} )?.*?((?: ~[+~x] \{[^{}]+\})* \^ .*)$",e);r=re.match(r"(!rem [\w-]+ \| ).*( \^ .*)$",e)
        w["="+e]=h if h.startswith("!") else r[1]+h+r[2] if r else m[1]+(m[2] or "")+("" if " :: " in h else ":: ")+h+m[3] if m else h
    return e
def clients():
    C=H+"/clients/";L={};k=""
    for l in open(C+"lists.txt",encoding="utf8").read().split("\n"):
        if l.startswith("#"): k=l[1:];L[k]=[]
        elif l: L[k].append(l)
    w={}
    for f in sorted(glob.glob(C+"[0-9][0-9].txt")):
        o=[split_line(x,w) for l in open(f,encoding="utf8").read().rstrip("\n").split("\n") for x in (L[l[7:]] if l.startswith("%%LIST ") else [l])]
        open(os.path.join(ROOT,"en",os.path.basename(f)),"w",encoding="utf8").write("\n".join(o)+"\n")
    return w
if __name__=="__main__":
    BI={}
    for f in sorted(glob.glob(H+"/general/*.txt")):
        t="\n".join(split_line(l,BI) for l in open(f,encoding="utf8").read().split("\n"))
        t=t.replace("%%GRID%%",grid_lines()).replace("list=pada-grid,","list="+",".join("pada-grid-"+p.lower() for p in LORDSORT)+",")
        t=re.sub(r"\{([^{}]*[*#][^{}]*)\}",lambda m:macro(m) if re.match(r"[!*A-Z]",m.group(1)) and re.search(r"(^|[ &>])\*|#\d",m.group(1)) else m.group(0),t)
        open(os.path.join(ROOT,"en",os.path.basename(f)),"w",encoding="utf8").write(with_end(int(os.path.basename(f)[:2]),t))
    w=json.load(open(ROOT+"/hi/words.json",encoding="utf8"));w.update(HEAD_HI);w.update(BI);w.update(clients())
    for rows in ENDS.values():
        for k,e,h in rows: w[e]=h
    json.dump(w,open(ROOT+"/hi/words.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
