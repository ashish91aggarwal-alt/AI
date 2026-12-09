"""
Remedy scout, step 2 (no tokens): sort the remedies the agent pulled out of today's reels.

Input:  inbox/<date>.jsonl, one remedy per line, written by the agent:
        {"handle", "reel", "planet" (or null), "problem", "remedy" (our own short words), "claim" (what they say it does),
         "lang"}
Output: appends to
        known.jsonl      already in our rulebook (counted, nothing to do)
        negative.jsonl   fails a safety rule -> goes straight to the engine's "never advise" list (automatic)
        pending.jsonl    new and safe -> waits for the weekly independent review before it can enter the engine
and prints a short summary. Matching is word overlap against remedy_catalog.json, lal_kitab.py and negative.jsonl.

Safety rules (automatic negative): gemstones, costly pujas/yantras/products, paid "activation", throwing things into
water, harm to animals, ingesting non-food items or medicine, fear or curse claims, guaranteed results, anything about
health treatment, sexual instructions, discrimination. A remedy that sells something is negative by default.
"""
import json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "..", "..", "astro-engine", "rules")
sys.path.insert(0, RULES)

UNSAFE = [
    ("gemstone", r"\b(gem|gemstone|ratna|ruby|manik|pearl|moti|coral|moonga|emerald|panna|pukhraj|sapphire|neelam|gomed|hessonite|lahsuniya|cat'?s eye|diamond|opal)\b"),
    ("costly ritual or product", r"\b(yantra|puja (karwa|book)|anushthan|havan booking|energi[sz]ed|abhimantrit|siddh|activated|buy|order now|link in bio|kit|bracelet|crystal|pyramid|rudraksha mala price|₹\s?\d{3,})"),
    ("into water", r"\b(flow|float|throw|immerse|bahaa?|pravahit)\b.*\b(river|water|nadi|jal|canal|drain)\b"),
    ("harm to animals", r"\b(snake|monkey|deer|owl|bird cage|cage)\b"),
    ("ingesting non-food or medicine", r"\b(drink|eat|swallow|kha(o|na)|pi(o|na))\b.*\b(urine|gomutra|ash|bhasma|mercury|lead|kerosene|alcohol|medicine)\b"),
    ("fear or curse", r"\b(curse|shraap|black magic|kala jadu|nazar dosh will|death|maut|accident will|destroy|barbaad)\b"),
    ("guarantee", r"\b(guarantee|100%|surely|pakka|definitely|within \d+ days|turant)\b"),
    ("health treatment", r"\b(cure|ilaaj|disease|cancer|diabetes|bp|thyroid|pregnan|infertil)\b"),
    ("discrimination or private matters", r"\b(widow|vidhwa|caste|jaati|sex|intimate)\b"),
]

def words(t):
    return set(w for w in re.findall(r"[a-zऀ-ॿ]+", (t or "").lower()) if len(w) > 2)

def corpus():
    items = []
    cat = json.load(open(os.path.join(RULES, "remedy_catalog.json")))
    items += [(e["text"], "catalog:" + e["id"]) for e in cat["planet_entries"]]
    try:
        import lal_kitab as L
        for p, cells in L.LK.items():
            for h, xs in cells.items():
                items += [(x, "lal_kitab:%s:%s" % (p, h)) for x in xs]
    except Exception:
        pass
    neg = os.path.join(HERE, "negative.jsonl")
    if os.path.exists(neg):
        items += [(json.loads(l)["remedy"], "negative") for l in open(neg, encoding="utf-8") if l.strip()]
    pend = os.path.join(HERE, "pending.jsonl")
    if os.path.exists(pend):
        items += [(json.loads(l)["remedy"], "pending") for l in open(pend, encoding="utf-8") if l.strip()]
    return [(words(t), t, src) for t, src in items]

def best(w, C):
    sc = max(((len(w & cw) / max(1, len(w | cw)), src, t) for cw, t, src in C), default=(0, None, None))
    return sc

def main(day=None):
    day = day or date.today().isoformat()
    path = os.path.join(HERE, "inbox", day + ".jsonl")
    if not os.path.exists(path):
        print("nothing to sort for", day); return
    C = corpus(); out = {"known": [], "negative": [], "pending": []}
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line); text = " ".join([r.get("remedy", ""), r.get("claim", "")])
        bad = [name for name, rx in UNSAFE if re.search(rx, text, re.I)]
        score, src, _ = best(words(r.get("remedy")), C)
        r["seen"] = day
        if bad:
            r["why_negative"] = bad; out["negative"].append(r)
        elif score >= 0.5:
            r["matches"] = src; r["score"] = round(score, 2)
            if src == "negative":
                r["why_negative"] = ["matches a remedy already on the negative list"]; out["negative"].append(r)
            else:
                out["known"].append(r)
        else:
            r["nearest"] = src; r["score"] = round(score, 2); out["pending"].append(r)
    for k, rows in out.items():
        with open(os.path.join(HERE, k + ".jsonl"), "a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("sorted %s: known %d, negative %d, pending %d" % (day, len(out["known"]), len(out["negative"]), len(out["pending"])))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
