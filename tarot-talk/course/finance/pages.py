"""Keeps the page on which every chapter starts, so that the quick notes can point to the full book.
Use: node kit/make.js finance/en | python3 finance/pages.py finance/en"""
import json, re, sys
t = sys.stdin.read(); print(t, end="")
m = re.search(r"chapters start (.*)", t)
json.dump({a: int(b) for a, b in re.findall(r"(\d+):(\d+)", m.group(1))}, open(sys.argv[1] + "/pages.json", "w"))
