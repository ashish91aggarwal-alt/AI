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
# ---- every other remedy table in the engine, harvested generically (registered in SOURCES; tests/test_remedy_bank.py
# fails if a remedy table exists anywhere in rules/ or engine/ that is neither in SOURCES, COVERED nor IGNORED)
PLANETS9 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SOURCES = {   # module.CONST -> category label, who sees it
    "remedies.PLANET_REMEDIES": ("Planet remedy sheet (mantra, japa, daan, fast, conduct, Lal Kitab)", "per field"),
    "remedies.DEITY": ("Deity stotra per planet", "yes"),
    "remedies.BPHS84": ("BPHS 84 samidh and dakshina", "Sakshi copy"),
    "remedies.LAL_KITAB_RULES": ("Lal Kitab rules of practice", "yes"),
    "problems.PROBLEMS": ("Mantra / puja per worry (classical)", "yes"),
    "planet_persona.PERSONA": ("Planet persona (remedy and conduct lines)", "when tied to a fault line"),
    "planet_persona.RETRO": ("Retrograde planet conduct", "Sakshi copy"),
    "links.ROOM_PLANET": ("Vastu (room and its planet)", "Sakshi copy"),
    "links.DIRECTION_DEITY": ("Vastu (direction deity)", "Sakshi copy"),
    "links.KETU_DIRECTION": ("Vastu (Ketu direction)", "Sakshi copy"),
    "links.LK_ANIMAL": ("Lal Kitab animal to feed", "Sakshi copy"),
    "links.COLOUR": ("Planet colour", "Sakshi copy"),
    "festivals.FESTIVALS": ("Festival day (calendar)", "yes (month view)"),
    "festivals.VRAT": ("Vrat / fast day (calendar)", "yes (month view)"),
    "rashi_week.REMEDY": ("Weekly rashi remedy (reels)", "reels"),
    "reels.DAY_PRACTICE": ("Day practice (reels)", "reels"),
    "reels.VRAT_NOTE": ("Vrat note (reels)", "reels"),
    "notes_layer.RIN": ("Lal Kitab rin (family debt) types", "yes"),
    "notes_layer.GEM_WEAR": ("Gem wearing rule (never advised; listed to warn)", "never"),
    "ontology_planets.P": ("Planet ontology (worship and remedy words)", "Sakshi copy"),
    "safety_gate.LINES": ("Safety helpline lines", "always"),
    "fault_funnel.PRESSURE_CONDUCT": ("Pressure-planet conduct (no-fault card)", "yes"),
    "plan_safety.FREE_HELP": ("Free money help first (Financial Literacy Centres)", "always"),
    "plan_safety.NEVER_BORROW": ("Never borrow to keep a step going", "always"),
    "plan_safety.MONEY_CONTROL_LINE": ("Money-control safety line", "always"),
    "plan_safety.BUFFER_STEP": ("Emergency buffer before a transfer", "yes"),
    "remedy_universe.DOSHA": ("Dosha remedies (free; costly versions listed as not advised)", "yes"),
    "remedy_universe.ZONE_REMEDY": ("Vastu 16-zone keep / avoid", "yes"),
    "remedy_universe.OTHER": ("Other systems (KP, Jaimini, Tajika, Nadi, numerology, seva, plants, fasting)", "Sakshi copy"),
    "remedy_universe.SAFETY": ("Remedy safety lines", "always"),
    "vastu16.PLANET_ZONE": ("Vastu 16-zone step per planet", "yes"),
    "vastu16.SHOP_RULES": ("Vastu shop / office layout", "yes"),
    "remedy_systems.STOTRAS": ("Stotra per planet or need", "yes"),
    "remedy_universe.NAVAGRAHA_STOTRA": ("Vyasa Navagraha Stotra verse per planet", "yes"),
    "remedy_universe.NAK_MANTRA": ("Birth-star deity name-mantra", "yes"),
    "remedy_universe.JAIMINI_DEITY": ("Jaimini ishta devata per planet", "Sakshi copy"),
    "remedy_universe.ECLIPSE_PRACTICE": ("Eclipse-day practice (free) and what is left out", "yes"),
    "remedy_universe.EXTRA_PRACTICE": ("Extra free practices (Surya namaskar, Pipal, Sundarkand, Navagraha Kavach)", "yes"),
    "graha_shanti_texts.GENERAL": ("Graha shanti (Garuda Purana 101, Yajnavalkya 1.295)", "Sakshi copy"),
    "graha_shanti_texts.VEDIC_MANTRA_OPENING": ("Vedic graha mantra opening (priest only)", "Sakshi copy"),
    "birth_shanti.FAMILY_DEITY": ("Birth shanti (BPHS 88-90)", "yes"),
    "birth_shanti.FEED": ("Birth shanti (BPHS 88-90)", "yes"),
    "birth_shanti.MRITYUNJAYA": ("Birth shanti (BPHS 88-90)", "yes"),
    "birth_shanti.SHIVA_LAMP": ("Birth shanti (BPHS 88-90)", "yes"),
    "remedy_path.BUILD_ACT": ("Remedy path step (build up a planet through its people)", "yes"),
    "remedy_path.SETTLE_ACT": ("Remedy path step (settle a planet through its people)", "yes"),
}


def _flat(o, path=()):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from _flat(v, path + (k,))
    elif isinstance(o, (list, tuple, set)):
        if isinstance(o, tuple) and all(isinstance(x, str) for x in o) and len(o) <= 4:
            yield path, " — ".join(o)
        elif all(isinstance(x, str) for x in o) and len(o) <= 6 and sum(len(x) for x in o) < 160:
            yield path, ", ".join(o)
        else:
            for i, v in enumerate(o):
                yield from _flat(v, path + (i,))
    elif isinstance(o, (int, float)) and path and str(path[-1]) in ("japa",):
        yield path, str(o)


FIELDS = {   # only these fields of a mixed table are remedies; the rest describe the planet or the worry
    "planet_persona.PERSONA": r"worship|remedies|your_part",
    "ontology_planets.P": r"deity_worship|grain|cloth|deity_bphs|remed|mantra|daan|gem",
    "problems.PROBLEMS": r"domain|practical",
    "birth_shanti.FAMILY_DEITY": r"^text$",
    "birth_shanti.MRITYUNJAYA": r"^text$",
    "birth_shanti.SHIVA_LAMP": r"^text$",
}
import importlib  # noqa: E402
import re as _re  # noqa: E402
have = {r["Remedy"].lower()[:50] for r in rows}
for src, (cat, client) in SOURCES.items():
    mod, const = src.split(".")
    obj = getattr(importlib.import_module(mod), const)
    if src == "notes_layer.RIN":
        obj = {name: f"({hi}) shown by {', '.join(pl)} in houses {', '.join(map(str, hs))}; family remedy: equal small contribution from blood relatives, offered together ({note})"
               for name, hi, pl, hs, note in obj}
    for path, text in _flat(obj):
        if src in FIELDS and not _re.search(FIELDS[src], " / ".join(str(x) for x in path)):
            continue
        if len(text.strip()) < 3 or text.lower()[:50] in have:
            continue
        have.add(text.lower()[:50])
        pl = next((str(x) for x in path if str(x) in PLANETS9), "")
        if not pl:
            pl = next((x for x in PLANETS9 if x in text and cat.startswith(("Vastu", "Lal Kitab rin"))), "")
        field = " / ".join(str(x) for x in path if str(x) not in PLANETS9 and not isinstance(x, int))
        add(cat, (field + ": " if field else "") + text, pl, area=str(path[0]) if src == "problems.PROBLEMS" else "", source=src,
            client=client if client != "per field" else ("never" if "gem" in field else "yes"))
# lines the client copy builds itself (kundli-report/src/client.js), kept here so the bank is the whole list
add("Care support (client copy)", "Support the Moon: water to a Shivling or Om Namah Shivaya on Mondays; time with your mother; keep drinking water clean", "Moon", area="mind and stress", day="Monday", source="kundli-report/src/client.js", cost="free")
add("Care support (client copy)", "Support the Sun: offer water to the rising Sun on Sundays (Aditya Hridayam if you like); keep a fixed wake-up time", "Sun", area="health", day="Sunday", source="kundli-report/src/client.js", cost="free")
add("Care support (client copy)", "Saturn rewards order: list every loan with its rate, keep every minimum payment current, put spare money on the costliest loan first and speak to your lender early; never skip a payment or borrow for a remedy", "Saturn", area="debt", source="kundli-report/src/client.js", cost="free")
add("Lal Kitab rin (family debt)", "Family remedy: equal small contribution from blood relatives, offered together at a place of worship or charity", source="Lal Kitab (via notes_layer)", tier="C+", cost="small")

out = os.path.join(HERE, "remedy_bank.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
cnt = Counter(r["Category"].split(" · ")[0] for r in rows)
print(f"{len(rows)} remedies -> {out}")
for k, v in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f"  {v:4d}  {k}")
