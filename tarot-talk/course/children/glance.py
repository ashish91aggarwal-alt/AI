"""Combined results, common mistakes and points to remember: glance/LANG.txt holds the text (#chapter, then c, m and r lines).
python3 glance.py en   writes them at the end of chapters 1 to 40 of en/ as !together, !mistake and !point lines (hi works in the same way)"""
import re,sys,glob
L=sys.argv[1];H={"en":"This chapter in short","hi":"Yeh chapter short mein"}[L];G={}
for l in open(f"glance/{L}.txt"):
    l=l.rstrip("\n")
    if l.startswith("#"):cur=G[int(l[1:])]=[]
    elif l:
        k,x=l[0],l[2:]
        cur.append({"c":0,"m":1,"r":2}[k]) or cur.append("!point "+x if k=="r" else ("!together " if k=="c" else "!mistake ")+x.replace(" | "," :: ")+(" ^ Modern practice" if k=="c" and " ^ " not in x else ""))
for f in sorted(glob.glob(f"{L}/[0-4]*.txt")):
    out=[]
    for p in re.split(r"(?m)^(?=@(?:ch|level|sec) )",open(f).read()):
        m=re.match(r"@ch (\d+) ",p)
        if m and int(m[1]) in G:
            p=re.sub(r"\n+(===\n)?## "+re.escape(H)+r"\n[\s\S]*$","\n",p).rstrip("\n")+f"\n\n===\n## {H}\n"+"\n".join(x for x in G[int(m[1])] if isinstance(x,str))+"\n"
        out.append(p)
    open(f,"w").write("".join(out))
