"""Builds the ready reference chapter (45.txt) of an edition from ref.txt. A line "@@ file header start" copies the table
with that first line (or its first N letters) from the chapter file, so a number is written in one place only.
Usage: python ref_gen.py en"""
import sys,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),sys.argv[1]);out=[]
for l in open(D+"/ref.txt").read().split("\n"):
    if not l.startswith("@@ "): out.append(l);continue
    _,f,h=l.split(" ",2);L=open(f"{D}/{f}.txt").read().split("\n");i=next(i for i,x in enumerate(L) if x.startswith(h))
    while i<len(L) and L[i].startswith("|"): out.append(L[i]);i+=1
open(D+"/45.txt","w").write("\n".join(out));print(len(out),"lines")
