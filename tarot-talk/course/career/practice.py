"""Makes the text of the practice book from practice-src.txt. Usage: python3 practice.py; node ../kit/make.js practice-en; node ../kit/make.js practice-hi
E: English line, H: Hinglish line, no mark: the same line in both books. "%sheet level | chapters | minutes | English title ## Hinglish title"."""
import os
B=os.path.dirname(os.path.abspath(__file__));O={"en":[],"hi":[]}
for ln in open(B+"/practice-src.txt").read().split("\n"):
    if ln[:3]=="E: ":O["en"].append(ln[3:])
    elif ln[:3]=="H: ":O["hi"].append(ln[3:])
    elif ln.startswith("%sheet ") and " ## " in ln:
        a,h=ln.split(" ## ");O["en"].append(a);O["hi"].append(a.rsplit("|",1)[0]+"| "+h)
    else:
        for x in O.values():x.append(ln)
for l,x in O.items():open(f"{B}/practice-{l}/00.txt","w").write("\n".join(x))
