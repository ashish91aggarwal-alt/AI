"""Plain-language gate for client reports: hard words the owner flagged (2026-12-11) and their plain replacements."""
import re, sys, html
HARD = {"lumpy": "money comes now and then", "lumpier": "money comes now and then", "ceiling": "how big it can grow",
        "retainer": "a fixed monthly fee", "capital-heavy": "needs big money", "consolidate": "make steady", "portfolio": "your properties",
        "lifeline": "main work for life", "stress test": "re-test", "axis": "what we checked", "index": "score", "back-office": "office work",
        "advisory": "paid advice", "leverage": "use", "liquidity": "cash in hand", "synergy": "work together", "scalable": "can grow"}
def scan(text: str) -> list[tuple[str, str]]:
    t = html.unescape(re.sub(r"<[^>]+>", " ", text))
    out = []
    for w, plain in HARD.items():
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", t, re.I):
            out.append((w, t[max(0, m.start() - 40):m.end() + 30].replace("\n", " ")))
    return out
if __name__ == "__main__":
    hits = scan(open(sys.argv[1]).read())
    for w, ctx in hits: print(f"{w}: ...{ctx}...")
    print("PLAIN GATE:", "PASS" if not hits else f"FAIL ({len(hits)})"); sys.exit(1 if hits else 0)
