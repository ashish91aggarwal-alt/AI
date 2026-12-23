"""Writes the quick guide (en-quick/ and hi-quick/) from the chapters of the course, so it always has the same conditions, points and words.
Every topic: working tables, then %guide, which prints conditions, special combinations, combined results, common mistakes and points to remember.
The 36 pada lines of a star are printed as one table of nine planets and four padas, copied from the chapter.
Usage: python3 src/guide.py   (after general.py, translate.py and gen.py)"""
import re,os,json
from facts import *
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H)
COL={"+":("up","+"),"-":("dn","−"),"~":("mx","±")}
badge=lambda t:f'<b class="pt {COL[t[0]][0]}">{COL[t[0]][1]}{t[1]}</b>'
def pada_grid(f,n,N,hi):
    t=open(f"{ROOT}/{f}/{n:02d}.txt",encoding="utf8").read();slug=N.lower().replace(" ","-")
    rows=re.search(rf"^%list {slug}-padas.*\n((?:!if .*\n)+)",t,re.M)[1].splitlines();cell={};more=[]
    for l in rows:
        m=re.match(r"!if (?:\{([^}]*)\} ?)?(.*?) ?:: (.*) \^ [^^]* =(.\d)$",l);k=re.match(rf"(\w+)@{N} pada (\d)$",m[1] or "")
        txt=badge(m[4])+" "+m[3]
        if k: cell[k[1],int(k[2])]=txt
        else: more.append((m[1],m[2],m[3],m[4]))
    assert len(cell)==36,(N,len(cell))
    o=["### "+(f"Conditions: {N} ke padas mein 9 planets" if hi else f"Conditions: the nine planets in the padas of {N}"),"| Planet{11} | Pada 1{22} | Pada 2{22} | Pada 3{22} | Pada 4{23} |"]
    for p in PL: o.append(f"| {HI[p] if hi else p} | "+" | ".join(cell[p,q] for q in(1,2,3,4))+" |")
    return o,more
SAY={"Jupiter@Ashwini":("Jupiter is in Ashwini.","Guru Ashwini mein hai."),"Moon@Bharani pada 1,2,3":("The Moon is in pada 1, 2 or 3 of Bharani.","Chandra Bharani ke pada 1, 2 ya 3 mein hai.")}
def build(hi):
    f="hi" if hi else "en";title={}
    for n in range(1,59): title[n]=re.search(r"^@ch \d+ \| ([^|]+) \|",open(f"{ROOT}/{f}/{n:02d}.txt",encoding="utf8").read(),re.M)[1].strip()
    P=dict(re.findall(r"^#(\w+)\n(.*?)(?=^#\w|\Z)",open(f"{H}/quick/{f}.txt",encoding="utf8").read(),re.M|re.S))
    out=[P["front"].rstrip(),"====","@sec Contents","%toc"]
    for n in range(1,49):
        out+=["====",f"@sec {n}. {title[n]}"]
        if 8<=n<=34:
            N=NAK[n-8];t=open(f"{ROOT}/{f}/{n:02d}.txt",encoding="utf8").read();g,more=pada_grid(f,n,N,hi)
            out+=[f"%star {n-7}",re.search(r"^%vs .*$",t,re.M)[0]]
            if more: g+=["","| "+("Agar yeh ho{34} | To iska matlab | Points{11}" if hi else "If this is present{34} | It means | Points{11}")+" |"]+[f"| {SAY[c][hi] if c in SAY else s+'.'} | {m} | {badge(p)} |" for c,s,m,p in more]
            out+=g+[f"%guide ch={n} skip={N.lower().replace(' ','-')}-padas"]
        else:
            if f"t{n}" in P: out.append(P[f"t{n}"].rstrip())
            out.append(f"%guide ch={n}")
    out+=["====","@sec "+("49 se 53. 5 poori readings" if hi else "49 to 53. The five full readings"),"%guide ch=49,50,51,52,53"]
    out+=["====",f"@sec 54. {title[54]}","%guide ch=54","====","@sec "+("Is course ki remedies" if hi else "The remedies of this course"),"%remedyset"]
    out+=["====",f"@sec 55. {title[55]}","%guide ch=55","====","@sec "+("Is course ke clients" if hi else "Clients of the course"),"%clientguide"]
    out+=["====","@sec "+("56 se 58. Clients se kya seekha" if hi else "56 to 58. What the clients teach"),"%guide ch=56,57,58","====",P["cards"].rstrip()]
    open(f"{ROOT}/{f}-quick/00.txt","w",encoding="utf8").write("\n".join(out)+"\n")
if __name__=="__main__":
    for hi in(0,1): build(hi)
