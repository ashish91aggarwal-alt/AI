"""Shortens the lists of the quick notes until every section stands on one page (the sky section gets two). python3 fit.py en   (hi takes the same numbers)"""
import re,subprocess,sys,glob,collections
L=sys.argv[1];F=f"{L}-quick/00.txt"
for turn in range(9):
    subprocess.run(["node","make.js",f"../children/{L}-quick"],cwd="../kit",capture_output=True)
    pdf=max(glob.glob("out/*Quick*.pdf"),key=lambda p:__import__("os").path.getmtime(p))
    t=subprocess.run(["pdftotext","-layout",pdf,"-"],capture_output=True,text=True).stdout.split("\f")
    foot=[re.sub(r"\s+\d+\s*$","",p.rstrip().split("\n")[-1]).split("Sakshi")[-1].strip() for p in t if p.strip()][1:]
    c=collections.Counter(foot);s=open(F).read();S=s.split("====\n");bad=0
    for i,x in enumerate(S):
        ti=re.search(r"^@sec (.*)",x,re.M)[1]
        if c[ti]>(2 if "%data" in x else 1):
            ns=[(int(m[1]),m.start(1),m.end(1)) for m in re.finditer(r"n=(\d+)",x)]
            n,a,b=max(ns);S[i]=x[:a]+str(n-1)+x[b:];bad+=1;print(turn,ti,c[ti],n-1)
    if not bad:break
    open(F,"w").write("====\n".join(S))
print(len(foot)+1,c)
