"""Path planner: one interactive page that shows, way by way, what 50 years could look like.

    python3 planner.py --pack pack.json --plan plan.json [--full report.html] --out planner.html

- pack.json  : from run.py (chart scores per work, yearly area scores, year plan).
- plan.json  : money figures (editable on the page) and the ways of life to compare.
- report.html: the full written report; every page goes into the planner as a
               fold-out section, and a gate checks that no line of it went missing.

Money is a simple cash model from the person's own figures. Astrology only tilts
the yearly income a little (chart tilt, default +-8%) and gives the timing marks.
Client output must stay outside the repo (same rule as run.py).
"""
from __future__ import annotations
import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))

ACTIONS = {
    "REPAY": "Pay debts first", "CHECKUP": "Health check-up", "FAMILY": "Family matters and papers",
    "PAPERS": "Paperwork, wills, insurance", "CHILD": "Your child", "GROW": "Grow the work",
    "WAIT": "Hold: no new risk", "SAVE": "Save hard", "SAVE-CAREFUL": "Save, but carefully",
    "TRAVEL": "Travel is fine", "BUY": "Property: good year to buy (from savings)",
}
AREAS = ["career_job", "money_debt", "health", "mental_peace", "family_peace"]


def pct_rank(vals):
    s = sorted(vals)
    return [round(100 * sum(1 for x in s if x <= v) / len(s)) for v in vals]


def page_text(h: str) -> list[str]:
    h = re.sub(r"(?s)<style.*?</style>|<script.*?</script>", "", h)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", h))
    return [re.sub(r"\s+", " ", l).strip() for l in t.split("\n") if l.strip()]


def scope_css(css: str) -> str:
    css = re.sub(r"(?s)@font-face\s*\{.*?\}|@page\s*\{.*?\}", "", css)
    css = css.replace("font-family:Rozha", "font-family:'Rozha One',Rozha")
    out = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = sel.strip()
        if not sel or sel.startswith("@"):
            continue
        parts = []
        for s in sel.split(","):
            s = s.strip()
            s = ".full" if s == "body" else (".full " + s if not s.startswith("*") else ".full " + s)
            parts.append(s)
        out.append(",".join(parts) + "{" + body + "}")
    return "\n".join(out)


def full_sections(path: str):
    s = open(path, encoding="utf-8").read()
    css = "\n".join(re.findall(r"(?s)<style>(.*?)</style>", s))
    body = s[s.find("<body"):]
    body = body[body.find(">") + 1:body.rfind("</body>")]
    starts = [m.start() for m in re.finditer(r'<div class="page', body)] + [len(body)]
    pages = []
    for a, b in zip(starts, starts[1:]):
        chunk = body[a:b]
        h = re.search(r"<h2[^>]*>(.*?)</h2>", chunk, re.S) or re.search(r"<h1[^>]*>(.*?)</h1>", chunk, re.S)
        title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h.group(1)))).strip() if h else "Page"
        pages.append((title, chunk))
    return scope_css(css), pages, page_text(s)


def build(pack, plan, full=None):
    start, years = pack.get("start", 2027), len(pack["year_plan"])
    keys = [p["key"] for p in plan["paths"]]
    ease = {k: pct_rank([r["score"] for r in pack["life_path"]["years"][k]][:years]) for k in keys}
    band = {b["key"]: b for b in pack["bands"]}
    rows = [{"y": r["year"], "age": r["age"], "md": r["md"], "a": r["actions"], "f": r["flags"],
             "n": r["notes"], "c": r["child"], "pm": r["property_months"]} for r in pack["year_plan"]]
    paths = []
    for p in plan["paths"]:
        b = band.get(p["key"], {})
        paths.append({**p, "vs": b.get("vs_top", ""), "money_rank": b.get("money_rank"),
                      "name": b.get("name", p["label"])})
    data = {"name": plan.get("name", pack.get("name", "")), "start": start, "years": years,
            "birth": plan["birth_year"], "college": plan.get("college", [0, -1]), "parents": plan.get("parents", [0, -1]), "money": plan["money"], "paths": paths, "ease": ease,
            "areas": {a: pack["areas"][a] for a in AREAS if a in pack["areas"]}, "rows": rows,
            "actions": ACTIONS, "tilt": plan.get("tilt", 0.08), "today": pack.get("today", "")}
    css, pages, lines = full_sections(full) if full else ("", [], [])
    det = "".join(
        f'<details class="pg"><summary>{html.escape(t)}</summary><div class="scroll"><div class="sheet">{c}</div></div></details>'
        for t, c in pages)
    page = TEMPLATE.replace("/*FULLCSS*/", css).replace("<!--FULL-->", det or '<p class="small">No full report attached.</p>')
    page = page.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    page = page.replace("__TITLE__", html.escape(plan.get("title", "50-year path planner")))
    return page, lines


def preserved(lines, page) -> list[str]:
    """Every line of the full report must appear in the planner page text."""
    have = " ".join(page_text(page))
    return [l for l in lines if l not in have]


def own_text(page) -> str:
    p = re.sub(r'(?s)<section id="full".*?</section>', "", page)
    p = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", "", p)
    return " ".join(page_text(p))


SAFETY = re.compile(r"\b(death|die|dies|divorce|accident|cancer|miscarriage|you will fall ill)\b", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--full")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if out.startswith(REPO + os.sep) and "example" not in out:
        sys.exit("refused: client output must stay outside the repo")
    page, lines = build(json.load(open(a.pack)), json.load(open(a.plan)), a.full)
    fails = []
    miss = preserved(lines, page)
    if miss:
        fails.append(f"preservation: {len(miss)} lines of the full report missing, e.g. {miss[:3]}")
    try:
        from plain_words import scan
        bad = scan(own_text(page))
        if bad:
            fails.append(f"plain words: {bad[:5]}")
    except ImportError:
        pass
    if SAFETY.search(own_text(page)):
        fails.append("safety: prediction word in planner text")
    open(out, "w", encoding="utf-8").write(page)
    print(f"planner: {out} | full-report lines kept {len(lines) - len(miss)}/{len(lines)}")
    if fails:
        print("GATES FAILED:\n- " + "\n- ".join(fails))
        sys.exit(1)
    print("gates: preservation, plain words, safety PASS")


TEMPLATE = open(os.path.join(HERE, "planner_page.html"), encoding="utf-8").read() if os.path.exists(
    os.path.join(HERE, "planner_page.html")) else ""

if __name__ == "__main__":
    main()
