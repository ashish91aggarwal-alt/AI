"""Writes data/pages.<lang>.json: the page of every chapter and of every card in the main book. Usage: python3 pages.py en   (after "sh build.sh en")"""
import json, os, re, subprocess, sys
lang = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
name = json.load(open(f"{here}/{lang}/book.json"))["file"]
names = json.loads(subprocess.check_output(["node", "-e", 'const n=require("./names"),T=require("./cards");console.log(JSON.stringify(Object.fromEntries(T.ALL.map(c=>[c,n(c)]))))'], cwd=here))
pages = subprocess.check_output(["pdftotext", "-layout", f"{here}/out/{name}.pdf", "-"], text=True).split("\f")
chapters, cards, now = {}, {}, 0
for number, text in enumerate(pages, 1):
    foot = re.findall(r"Chapter (\d+): .* (\d+)\s*$", text.rstrip())
    now = int(foot[0][0]) if foot else 0
    if now:
        chapters.setdefault(now, number)
    lines = {re.sub(r"\s{5,}\d$", "", line).strip().lower() for line in text.split("\n")}
    if 7 <= now <= 18:
        for code, title in names.items():
            if code not in cards and title.lower() in lines:
                cards[code] = number
missing = [c for c in names if c not in cards]
if missing or len(chapters) != 38:
    sys.exit(f"not found: {missing}, chapters {len(chapters)}")
json.dump({"ch": chapters, "card": cards}, open(f"{here}/data/pages.{lang}.json", "w"))
print("pages written:", len(chapters), "chapters,", len(cards), "cards")
