"""Fills the lines of the Hinglish folders that need no translator: the "%g" lines and the book references. Run after translate.py apply.
python3 hi_fill.py src/en src/hi"""
import subprocess,sys,re,os
D=os.path.dirname(os.path.abspath(__file__));K=D+"/../kit/translate.py";en,hi=sys.argv[1:3]
o=subprocess.run(["python3",K,"todo",en,hi,"0-99"],capture_output=True,text=True).stdout;w=[];left=[]
for l in o.split("\n"):
    m=re.match(r"(\d+\.\d+) (.*)",l)
    if not m:continue
    s=m[2]
    if s.startswith("%g ") and not re.search(r"\|",s):w.append(l)
    elif s.startswith("^ ") and re.fullmatch(r"\^ (?:(?:Shatpanchasika|Prashna Tantra|Prasna Marga|Tajika Neelakanthi|Astrology Reader|Hanuman Prashnavali|Modern practice|modern practice|and|to|house|houses|Chapter|with|from)|[\d.,; ]+|\{p\d+\}| )+",s):w.append(m[1]+" "+re.sub(r"(\d) to (\d)",r"\1 se \2",s).replace(" and "," aur "))
    else:left.append(l)
open("/tmp/fill.txt","w").write("\n".join(w));r=subprocess.run(["python3",K,"apply",en,hi,"/tmp/fill.txt"],capture_output=True,text=True).stdout
print(r);print("\n".join(left))
