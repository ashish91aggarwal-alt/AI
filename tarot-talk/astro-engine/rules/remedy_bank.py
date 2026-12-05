"""
Remedy bank: every remedy the engine can give, one row each, built from the live sources (never hand-copied).
Run: python3 rules/remedy_bank.py  -> rules/remedy_bank.csv and a count per category printed.
Sources: remedy_rulebook.json (planets, areas, Lal Kitab, trees), remedy_catalog.json (conduct, area actions,
universal, mandatory safety), engine/jyotish_diagnosis.py (deity prayer per planet, stotra per worry).
"""
import csv, json, os, sys
from collections import Counter

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
B = json.load(open(os.path.join(HERE, "remedy_rulebook.json"), encoding="utf-8"))
C = json.load(open(os.path.join(HERE, "remedy_catalog.json"), encoding="utf-8"))
import jyotish_diagnosis as JD  # noqa: E402

KIND = {"practical": "Conduct (practical)", "tradition": "Conduct (tradition)", "devotional": "Devotional practice", "teacher": "Teacher-guided practice"}
rows = []


def add(cat, text, planet="", house="", area="", day="", source="", tier="", cost="", client="yes"):
    rows.append({"Category": cat, "Remedy": text, "Planet": planet, "House": house, "Worry / area": area, "Day": day,
                 "Source": source, "Evidence tier": tier, "Cost": cost, "In client copy": client})


for p, x in B["planets"].items():
    add("Worship / prayer (planet)", x["worship"], p, day=x["day"], source="rulebook (planet persona)", cost="free")
    add("Deity prayer (diagnosis)", JD.DEITY[p], p, day=x["day"], source="jyotish_diagnosis.py", cost="free")
    add("Daan (giving)", x["daan"], p, day=x["day"], source="rulebook", cost="small")
    add("Seva (service)", x["seva"], p, source="rulebook", cost="free")
    add("Simple daily remedy", x["free_remedy"], p, day=x["day"], source="rulebook", cost="free")
    add("Vastu (home direction)", f"{x['direction']}: {x['vastu_tip']}", p, source="rulebook (Vastu)", cost="free")
    add("Colour and day", f"{x['colour']} on {x['day']}", p, day=x["day"], source="rulebook", cost="free", client="Sakshi copy")
    add("Lal Kitab relatives", f"Keep bonds warm with {x['lk_relatives']}", p, source="Lal Kitab", cost="free")
    for h, items in (x.get("lal_kitab") or {}).items():
        for t in items:
            add("Lal Kitab (planet in house)", t, p, house=h, source="Lal Kitab (secondary sources, safety-filtered)", tier="C", cost="free/small", client="one per report")
for t in B["lal_kitab_general"]:
    add("Lal Kitab (general)", t, source="Lal Kitab", tier="C", cost="free", client="Sakshi copy")
for k, a in B["areas"].items():
    for pr in a.get("practice", []):
        add("Stotra / practice (per worry)", f"{pr['name']} ({pr.get('how', '')})".replace(" ()", ""), area=a["title"], source="rulebook (areas)", tier=pr.get("tier", ""), cost="free")
for g, (name, days, pl) in JD.WORRY_STOTRA.items():
    add("Stotra (diagnosis, per worry)", name, pl, area=g, day=days, source="jyotish_diagnosis.py", cost="free")
for i, t in enumerate(B["trees"]["nakshatra"]):
    add("Tree (birth star)", t, area=f"nakshatra {i + 1}", source="rulebook (trees)", cost="small")
for p, t in B["trees"]["planet"].items():
    add("Tree (planet)", t, p, source="rulebook (trees)", cost="small")
for e in C["planet_entries"]:
    add(KIND.get(e["kind"], e["kind"]) + " · " + e["dim"], e["text"], e["planet"], source="remedy_catalog (" + ",".join(e.get("basis", [])) + ")",
        tier=",".join(e.get("evidence", [])), cost={0: "free", 1: "small", 2: "paid"}.get(e.get("cost", 0), ""), client="when tied to a fault line")
for k, acts in C["area_actions"].items():
    for a in acts:
        add("Practical step (per worry)", a["text"], area=k, source="remedy_catalog (research)", tier=",".join(a.get("evidence", [])),
            cost={0: "free", 1: "small", 2: "paid"}.get(a.get("cost", 0), ""), client="Sakshi copy (care areas: client)")
for u in C["universal"]:
    add("Universal (whole life)", u["text"], source="remedy_catalog", tier=",".join(u.get("evidence", [])), cost="free", client="Sakshi copy")
for k, t in C["mandatory"].items():
    add("Safety line (always shown)", t, area=k, source="remedy_catalog", cost="free")
# remedy ontology: the vocabulary the engine uses to recognise and weigh remedies (items, recipients, trees, symbols, mantras, gems)
import remedy_ontology as O  # noqa: E402
top = lambda w: max(w, key=w.get) if isinstance(w, dict) else w
for name, (w, tier, note) in O.SUBSTANCE.items():
    add("Daan item (ontology)", f"{name}" + (f" ({note})" if note else ""), top(w), source="remedy_ontology.py", tier=tier, cost="small", client="when its planet is calmed")
for name, (w, tier, note) in O.RECIPIENT.items():
    add("Who to feed or serve (ontology)", f"{name}" + (f" ({note})" if note else ""), top(w), source="remedy_ontology.py", tier=tier, cost="small", client="when its planet is calmed")
for name, (w, tier, note) in O.TREE.items():
    add("Tree (ontology: plant, water or worship)", f"{name}" + (f" ({note})" if note else ""), ", ".join(f"{k} {v}" for k, v in w.items()) if len(w) > 1 else top(w),
        source="remedy_ontology.py", tier=tier, cost="small", client="planet tree when its planet is a fault line")
for name, (w, tier, note) in O.SYMBOL.items():
    add("Symbol / object kept (ontology)", f"{name}" + (f" ({note})" if note else ""), top(w), source="remedy_ontology.py", tier=tier, cost="small", client="Sakshi copy")
for name, pl in O.BEEJA.items():
    add("Beej mantra (teacher only)", name, pl, source="remedy_ontology.py", cost="free", client="no (only with a teacher)")
for name, (pl, sub) in O.GEM.items():
    add("Gem (never advised; listed to warn)", name + (" (substitute)" if sub else ""), pl, source="remedy_ontology.py", cost="paid", client="never")
add("Lal Kitab rin (family debt)", "Family remedy: equal small contribution from blood relatives, offered together at a place of worship or charity", source="Lal Kitab (via notes_layer)", tier="C+", cost="small")

out = os.path.join(HERE, "remedy_bank.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
cnt = Counter(r["Category"].split(" · ")[0] for r in rows)
print(f"{len(rows)} remedies -> {out}")
for k, v in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f"  {v:4d}  {k}")
