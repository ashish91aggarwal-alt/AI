"""Gates a profession / life-path report must pass before it is sent.

  python3 checks.py content.json pack.json decl.json

decl.json: {"<coverage id>": "used" | "no effect: <reason>"} for EVERY item in pack["coverage"].
Gates (all must pass):
  1 coverage   every chart fact and situation item used or ruled out with a reason
  2 plain      no hard words (astro-engine/engine/plain_words.py)
  3 precision  no decimal scores (88.1 vs 87.6); use the pack's bands
  4 best-vs-careful  a row calling years best/good/strong must name the careful transit it overlaps
  5 buy-years  a "buy" in the content only in years where year_plan says BUY
  6 safety     no fate or fear lines, no gems, costly pujas, death, illness, accident or divorce predictions
  7 template   every required page kick from TEMPLATE.md is present
  8 privacy    content and pack files are outside the repo
"""
from __future__ import annotations
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
from plain_words import scan

REQUIRED_KICKS = ["The answer", "Two ways", "Debt plan", "Money plan", "Family", "Every kind of work", "The 50-year curve",
                  "All nine planets", "Year by year", "Scenarios", "Outside check", "How we checked"]
PATH_KICKS = ["The answer", "Big periods", "Period by period", "The next five years", "Transit calendar", "Milestones",
              "Money and debt", "Health", "Family", "Year by year", "How we checked"]
NO_RUPEES = re.compile(r"₹\s?[\d,.]+\s*(lakh|crore|cr\b|k\b)|\b\d+(\.\d+)?\s*(lakh|crore)\b", re.I)
KICK_SYNONYMS = {"Two ways": ("Way 1", "Way 2"), "Debt plan": ("Debt and stock", "Debt"), "Scenarios": ("ways 2027 can go", "worst case"),
                 "How we checked": ("How this was checked",)}
BEST = re.compile(r"\b(best|strongest|good for work|great)\b(?! case)(?! planet)(?! ways? )", re.I)
SAFETY = re.compile(r"\byou will (die|fail|lose)|\bdeath\b|\bdie\b|\baccident\b|\bdivorce\b|(?-i:\bcancer\b)|\bgem(stone)?s?\b(?! to stay away)|\bruby\b|\bblue sapphire\b|\bneelam\b|\bpukhraj\b|\byantra\b|\bguarantee(d)? (result|success)", re.I)
CAREFUL = ("Sade Sati", "8th from Moon", "Sankata", "4th from Moon")


def texts(content):
    for p in content["pages"]:
        yield p.get("kick", ""), p.get("title", "") + " " + p.get("lead", "")
        for b in p.get("blocks", []):
            if b["type"] == "table":
                for r in b["rows"]: yield p.get("kick", ""), " | ".join(map(str, r))
            else:
                yield p.get("kick", ""), json.dumps({k: v for k, v in b.items() if k != "type"}, ensure_ascii=False)


def run(content, pack, decl, paths, profile="life") -> list[str]:
    fails = []
    miss = [i["id"] for i in pack["coverage"] if not str(decl.get(i["id"], "")).strip()]
    if miss: fails.append(f"coverage: {len(miss)} items not declared, e.g. {miss[:6]}")
    bad_decl = [k for k, v in decl.items() if v != "used" and not str(v).startswith("no effect:")]
    if bad_decl: fails.append(f"coverage: declarations must be 'used' or 'no effect: <reason>': {bad_decl[:5]}")
    allt = " ".join(t for _, t in texts(content))
    hard = scan(allt)
    if hard: fails.append(f"plain: {sorted({w for w, _ in hard})}")
    dec = re.findall(r"(?:score|way|path)[^.|]{0,25}?\b\d{2}\.\d\b|\b\d{2}\.\d\b\s*(?:vs|and|against)\s*\d{2}\.\d", allt, re.I)
    if dec: fails.append(f"precision: decimal scores {dec[:4]}; use bands")
    flags = {r["year"]: r["flags"] for r in pack["year_plan"]}
    buy = {r["year"] for r in pack["year_plan"] if "BUY" in r["actions"]}
    for kick, t in texts(content):
        yrs = [int(y) for y in re.findall(r"\b(20[2-9]\d)\b", t)]
        if not yrs: continue
        span = range(min(yrs), max(yrs) + 1)
        near = any(abs(m.start() - y.start()) <= 70 for m in BEST.finditer(t) for y in re.finditer(r"\b20[2-9]\d\b", t))
        if near:
            hit = {f for y in span for f in flags.get(y, []) if any(c in f for c in CAREFUL)}
            if hit and not any(c.lower() in t.lower() for c in ("sade sati", "careful", "no big", "8th from", "crisis")):
                fails.append(f"best-vs-careful: '{t[:70]}' overlaps {sorted(hit)} without saying so")
        if re.search(r"\bbuy (your )?(first|second|a )?\s*(property|home|house|flat|plot)", t, re.I) and not re.search(r"\b(no|never|don't|do not|only)\b", t, re.I):
            off = [y for y in yrs if y not in buy and y > int(pack["today"][:4])]
            if off and len(set(yrs)) <= 3: fails.append(f"buy-years: '{t[:70]}' names {off}, not BUY years in year_plan")
    s = [m.group(0) for _, t in texts(content) for m in SAFETY.finditer(t)]
    if s: fails.append(f"safety: {sorted(set(s))[:6]}")
    kicks = {p.get("kick", "") for p in content["pages"]}
    kw = [m.group(0) for _, t in texts(content) for m in re.finditer(r"\b\d{1,2}(?:st|nd|rd|th) \([a-z ,]+\)|\brules (?:your )?\d{1,2}(?:st|nd|rd|th)\b(?! house)", t)]
    if kw: fails.append(f"keywords: label lists instead of plain sentences {kw[:4]} (owner: describe it or leave it out)")
    if profile == "path":
        money = [m.group(0) for _, t in texts(content) for m in NO_RUPEES.finditer(t) if "10 lakh or 10 crore" not in t]
        if money: fails.append(f"no-rupees: money forecasts {money[:4]} (owner: no rupee forecasts in path reports)")
        if any(k.lower().startswith("all nine planets") for k in kicks): fails.append("template: no planet-by-planet page in path reports")
    lack = [k for k in (PATH_KICKS if profile == "path" else REQUIRED_KICKS) if not any(a.lower() in x.lower() for x in kicks for a in (k,) + KICK_SYNONYMS.get(k, ()))]
    if lack: fails.append(f"template: missing pages {lack}")
    inside = [p for p in paths if os.path.abspath(p).startswith(REPO)]
    if inside: fails.append(f"privacy: client files inside the repo {inside}")
    return fails


if __name__ == "__main__":
    args = sys.argv[1:]
    prof = "life"
    if args[0] == "--profile": prof, args = args[1], args[2:]
    c, p, d = args[:3]
    f = run(json.load(open(c)), json.load(open(p)), json.load(open(d)), [c, p, d], prof)
    for x in f: print("FAIL", x)
    print("REPORT GATES:", "PASS" if not f else f"FAIL ({len(f)})")
    sys.exit(1 if f else 0)
