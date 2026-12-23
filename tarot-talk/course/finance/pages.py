"""Writes topics.json: the page of every topic in the quick notes, for the contents table at the start of them.
Use: node kit/make.js finance/en-quick; python3 finance/pages.py finance/en-quick; node kit/make.js finance/en-quick
The pages of the full book need no program, because the build of the main book writes its pages.json."""
import glob, json, re, subprocess, sys
d = sys.argv[1].rstrip("/"); b = json.load(open(d + "/book.json")); base = d + "/" + b["out"] + "/" + b["file"]
pdf = max(glob.glob(base + "*.pdf"), key=lambda f: __import__("os").path.getmtime(f))
pages = {}
for n, t in enumerate(subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout.split("\f"), 1):
    for c in re.findall(r"^\s*(?:Full lesson|Poora lesson): Chapter (\d+)", t, re.M):
        pages.setdefault(c, n)
    if re.search(r"complete set of remedies|remedies ka poora set", " ".join(t.split())): pages.setdefault("set", n)
json.dump(pages, open(d + "/topics.json", "w")); print(len(pages), "topics")
