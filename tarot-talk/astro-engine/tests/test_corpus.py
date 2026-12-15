"""Corpus rules: schema, unique ids, and the never-advise gate (rules/corpus_loader.py)."""
import os, sys, json
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "rules"))
import corpus_loader as C
fails = []
rs = C.load_all()
ids = [r["id"] for r in rs]
if len(ids) != len(set(ids)): fails.append("duplicate ids")
for r in rs:
    for k in ("id", "ref", "tier", "kind", "content", "advise", "engine"):
        if k not in r: fails.append(f"{r.get('id')}: missing {k}")
    if not r.get("advise") and not r.get("why") and r.get("kind") == "remedy":
        fails.append(f"{r['id']}: advise false without a reason")
for r in C.advisable():
    if C.gate_hits(r): fails.append(f"{r['id']}: advisable but gate hit")
# every rule is either advisable or kept for sacred reading, never lost
if len(C.advisable()) + len(C.sacred_reading()) != len(C.load_all()): fails.append("advisable + sacred_reading != all rules")
if any(not r["held_back"] for r in C.sacred_reading()): fails.append("sacred_reading rule without a held_back reason")
# a planted unsafe rule must be caught
probe = {"content": "Donate a cow and wear a ruby; this surely cures disease", "advise": True}
if set(C.gate_hits(probe)) < {"costly", "gem", "guarantee", "health treatment"}: fails.append("gate misses probe")
print("FAIL\n" + "\n".join(fails[:30]) if fails else "corpus: %s" % C.stats())
sys.exit(1 if fails else 0)
