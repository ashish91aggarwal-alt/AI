# Fills the page numbers of the full book into the quick notes. Run it after every build of the full book.
# usage: python3 quick.py en "1:8 2:12 3:16 ..."   (the list that make.js prints after "chapters start")
import re,sys
lang,starts=sys.argv[1],dict(x.split(":") for x in sys.argv[2].split())
p=f"{lang}-quick/00.src";s=open(p).read()
open(f"{lang}-quick/00.txt","w").write(re.sub(r"\{\{(\d+)\}\}",lambda m:starts[m[1]],s))
