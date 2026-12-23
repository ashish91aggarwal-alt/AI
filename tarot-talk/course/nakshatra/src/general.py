"""Copies the general chapters from src/general/NN.txt to en/NN.txt and fills in the parts that come from src/facts.py.
%%GRID%% becomes the 63 lines "planet and lord of its pada"; {*=strong} and {L10#2,11,20} are written out as codes (see macro).
Usage: python3 src/general.py"""
import os,re,glob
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
if __name__=="__main__":
    for f in sorted(glob.glob(H+"/general/*.txt")):
        t=open(f,encoding="utf8").read()
        t=t.replace("%%GRID%%",grid_lines()).replace("list=pada-grid,","list="+",".join("pada-grid-"+p.lower() for p in LORDSORT)+",")
        t=re.sub(r"\{([^{}]*[*#][^{}]*)\}",lambda m:macro(m) if re.match(r"[!*A-Z]",m.group(1)) and re.search(r"(^|[ &>])\*|#\d",m.group(1)) else m.group(0),t)
        open(os.path.join(ROOT,"en",os.path.basename(f)),"w",encoding="utf8").write(t)
