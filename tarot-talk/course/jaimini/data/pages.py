"""Writes the page numbers of the full course into the quick notes. Run it after every build of the full course.
Usage: node ../kit/make.js en | tee /tmp/en.log; python3 data/pages.py /tmp/en.log en-quick/00.txt"""
import re,sys
p=dict(re.findall(r"(\d+):(\d+)",re.search(r"chapters start (.*)",open(sys.argv[1]).read())[1]))
s=open(sys.argv[2]).read();s,n=re.subn(r"Chapter (\d+)(,? (?:ka |ke )?page) \d+",lambda m:f"Chapter {m[1]}{m[2]} {p[m[1]]}",s);open(sys.argv[2],"w").write(s);print(n,"page numbers")
