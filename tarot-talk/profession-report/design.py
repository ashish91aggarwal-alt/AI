"""Design system + renderer for the profession / life-path report.

  python3 design.py content.json pack.json "Report Name.pdf"

content.json is written by the session from pack.json, following TEMPLATE.md:
  {"title": "...", "subtitle": "...", "person": "...", "footer": "50-Year Life Path · A B", "date": "December 2026",
   "pages": [{"kick": "...", "title": "...", "lead": "...", "blocks": [ ...blocks... ]}]}
Blocks:
  {"type":"cards","cols":2,"items":[{"h":"..","body":"..","stat":"..","color":"red|green|gold|grey|bad|blue","note":".."}]}
  {"type":"card","h":"..","body":"..","color":"..","items":[".."]}       items -> bullet list inside the card
  {"type":"table","head":[".."],"rows":[[".."]],"widths":[120,null],"font":9.4}
  {"type":"list","items":[".."]}   {"type":"check","items":[".."]}   {"type":"note","text":".."}
  {"type":"chart","name":"kundli|life_curve|year_strip|bands","keys":["ops","property"]}
  {"type":"cta","h":"..","body":".."}
Text may use <b>, <i>, <br>. Everything else is escaped. Fonts: Mukta + Rozha One (npm @fontsource).
The render fails if any page overflows, or if the plain-language gate fails.
"""
from __future__ import annotations
import base64, html, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))

C = dict(bg="#FBF6EC", card="#FFFDF8", ink="#2B2320", soft="#6B5E55", line="#E6DCCB", red="#7A1F2B", red2="#9C3142",
         gold="#C8962E", goldtx="#8A6516", green="#2F7D5B", grey="#8A9099", lgrey="#C4C8CD", bad="#B5524B", blue="#3D6FA8")
SERIES = ["#7A1F2B", "#2F7D5B", "#3D6FA8", "#C8962E", "#8A5A9E", "#6B5E55"]
FD = os.environ.get("FONT_DIR", "/tmp/prfonts/node_modules/@fontsource/")


def _fonts() -> str:
    if not os.path.isdir(FD):
        os.makedirs("/tmp/prfonts", exist_ok=True)
        subprocess.run(["npm", "install", "--silent", "--prefix", "/tmp/prfonts", "@fontsource/mukta", "@fontsource/rozha-one"], check=True)
    def f(fam, file, w):
        d = base64.b64encode(open(FD + file, "rb").read()).decode()
        return f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{d}) format('woff2');font-weight:{w};font-display:block}}"
    return "".join([f("Mukta", f"mukta/files/mukta-latin-{w}-normal.woff2", w) for w in (400, 500, 600, 700, 800)]
                   + [f("Mukta", f"mukta/files/mukta-devanagari-{w}-normal.woff2", w) for w in (400, 700)]
                   + [f("Rozha", "rozha-one/files/rozha-one-latin-400-normal.woff2", 400)])


CSS = f"""
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;font-family:Mukta,sans-serif;color:{C['ink']};background:{C['bg']};font-size:11.5pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:210mm;height:297mm;padding:16mm 16mm 14mm;position:relative;overflow:hidden;page-break-after:always;background:{C['bg']}}}
.page:last-child{{page-break-after:auto}}
h1,h2,h3{{font-family:Rozha,serif;font-weight:400;margin:0}}
h2{{font-size:24pt;color:{C['red']};line-height:1.1}}
.kick{{font-size:9pt;letter-spacing:.18em;text-transform:uppercase;color:{C['goldtx']};font-weight:700;margin-bottom:4px}}
.rule{{height:3px;width:64px;background:{C['gold']};margin:10px 0 12px}}
.lead{{font-size:12.5pt;line-height:1.45;margin:0 0 12px}}
.foot{{position:absolute;bottom:8mm;left:16mm;right:16mm;display:flex;justify-content:space-between;font-size:8pt;color:{C['soft']};border-top:1px solid {C['line']};padding-top:4px}}
table{{width:100%;border-collapse:collapse;font-size:9.6pt;line-height:1.35;margin-top:8px}}
th{{text-align:left;background:{C['red']};color:#fff;font-weight:600;padding:6px 8px;font-size:9pt}}
td{{padding:5px 8px;border-bottom:1px solid {C['line']};vertical-align:top}}
tr:nth-child(even) td{{background:#F6EEDF}}
.cards{{display:grid;gap:10px;margin-top:8px}}.c1{{grid-template-columns:1fr}}.c2{{grid-template-columns:1fr 1fr}}.c3{{grid-template-columns:repeat(3,1fr)}}.c4{{grid-template-columns:repeat(4,1fr)}}
.card{{background:{C['card']};border:1px solid {C['line']};border-radius:10px;padding:11px 13px;margin-top:8px}}
.cards .card{{margin-top:0}}
.card h3{{font-size:14pt;color:{C['red']};margin-bottom:4px;line-height:1.15}}
.card ul{{margin:4px 0 0;padding-left:18px;font-size:10pt}}
.stat{{font-size:8.5pt;text-transform:uppercase;letter-spacing:.12em;color:{C['goldtx']};font-weight:700;margin-bottom:6px}}
.note{{font-size:9.5pt;color:{C['soft']};margin:6px 0 0}}
.check{{padding:0;margin:6px 0}}.check li{{list-style:none;margin:0 0 5px;padding-left:22px;position:relative}}
.check li:before{{content:'';position:absolute;left:0;top:4px;width:12px;height:12px;border:1.6px solid {C['red']};border-radius:3px}}
.cover{{background:{C['red']};color:#fff;padding:0}}.cover .inner{{padding:26mm 18mm;height:100%;position:relative}}
.cover h1{{font-size:46pt;line-height:1.02;color:#fff;margin-top:58mm}}.cover .sub{{font-size:15pt;color:#F3DDB0;margin-top:10px}}
.cover .who{{position:absolute;bottom:30mm;left:18mm;right:18mm;border-top:1px solid rgba(255,255,255,.35);padding-top:12px;display:flex;justify-content:space-between;font-size:11pt}}
.cover .who b{{display:block;font-family:Rozha,serif;font-weight:400;font-size:20pt;color:#fff}}
.brand{{font-size:10pt;letter-spacing:.24em;text-transform:uppercase;color:#F3DDB0;font-weight:700}}
.cta{{background:{C['red']};color:#fff;border-radius:12px;padding:14px 16px;margin-top:12px}}
.cta b{{font-family:Rozha,serif;font-weight:400;font-size:16pt;display:block;color:#F3DDB0}}
.fig{{margin-top:8px;text-align:center}}
"""

ALLOWED = re.compile(r"&lt;(/?)(b|i|br)\s*/?&gt;")


def T(s) -> str:
    """Escape, then let <b> <i> <br> back in."""
    return ALLOWED.sub(lambda m: f"<{m.group(1)}{m.group(2)}>", html.escape(str(s)))


def tr(cells): return "<tr>" + "".join(f"<td>{T(c)}</td>" for c in cells) + "</tr>"


# ---------- charts (pure SVG, from the pack) ----------
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
PL_SHORT = {"Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me", "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa", "Rahu": "Ra", "Ketu": "Ke"}


def kundli(pack, s=300):
    m, asc = s / 2, SIGNS.index(pack["lagna"])
    A = {1: (m, s*.25), 2: (s*.25, s*.1), 3: (s*.1, s*.25), 4: (s*.25, m), 5: (s*.1, s*.75), 6: (s*.25, s*.9),
         7: (m, s*.75), 8: (s*.75, s*.9), 9: (s*.9, s*.75), 10: (s*.75, m), 11: (s*.9, s*.25), 12: (s*.75, s*.1)}
    byh = {}
    for p in pack["planets"]: byh.setdefault(p["house"], []).append(p)
    o = [f'<svg viewBox="0 0 {s} {s}" width="{s}" height="{s}" xmlns="http://www.w3.org/2000/svg">',
         f'<rect x="1" y="1" width="{s-2}" height="{s-2}" fill="{C["card"]}" stroke="{C["red"]}" stroke-width="2"/>',
         f'<path d="M1 1L{s-1} {s-1}M{s-1} 1L1 {s-1}M{m} 1L{s-1} {m}L{m} {s-1}L1 {m}Z" fill="none" stroke="{C["red"]}" stroke-width="1.2"/>']
    for h, (x, y) in A.items():
        o.append(f'<text x="{x}" y="{y-14 if h in (1,4,7,10) else y-10}" text-anchor="middle" font-size="10" fill="{C["goldtx"]}" font-weight="600">{(asc+h-1)%12+1}</text>')
        for i, p in enumerate(byh.get(h, [])):
            dg = p.get("dignity")
            col = C["bad"] if dg == "debilitated" else C["green"] if dg in ("own", "exalted") else C["ink"]
            o.append(f'<text x="{x}" y="{y+4+i*14}" text-anchor="middle" font-size="12.5" font-weight="700" fill="{col}">{PL_SHORT[p["name"]]}{"↓" if dg=="debilitated" else "★" if dg in ("own","exalted") else ""}</text>')
    return "".join(o) + "</svg>"


def life_curve(pack, keys, w=640, h=230):
    Y = pack["life_path"]["years"]; keys = keys or [b["key"] for b in pack["bands"][:4]]
    yrs = [r["year"] for r in Y[keys[0]]]; x0, x1 = yrs[0], yrs[-1]
    X = lambda y: 40 + (y - x0) / (x1 - x0) * (w - 60); Yp = lambda v: h - 30 - v / 100 * (h - 50)
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for v in (25, 50, 75):
        o.append(f'<line x1="40" x2="{w-20}" y1="{Yp(v)}" y2="{Yp(v)}" stroke="{C["line"]}"/><text x="34" y="{Yp(v)+3}" font-size="9" text-anchor="end" fill="{C["soft"]}">{v}</text>')
    for y in range(x0 - x0 % 10 + 10, x1 + 1, 10):
        o.append(f'<text x="{X(y)}" y="{h-12}" font-size="9" text-anchor="middle" fill="{C["soft"]}">{y}</text>')
    for i, k in enumerate(keys):
        pts = " ".join(f"{X(r['year']):.1f},{Yp(r['score']):.1f}" for r in Y[k])
        o.append(f'<polyline points="{pts}" fill="none" stroke="{SERIES[i%6]}" stroke-width="2.2"/>')
        o.append(f'<text x="{50+i*150}" y="14" font-size="10" font-weight="700" fill="{SERIES[i%6]}">— {html.escape(pack["life_path"]["life"][k]["name"][:26])}</text>')
    return "".join(o) + "</svg>"


TAGC = {"REPAY": C["bad"], "REPAY+": C["bad"], "SAVE": C["green"], "SAVE-CAREFUL": C["gold"], "BUY": C["red"], "WAIT": C["grey"],
        "GROW": C["blue"], "CHILD": "#8A5A9E", "CHECKUP": C["soft"], "FAMILY": "#8A5A9E", "PAPERS": C["goldtx"], "TRAVEL": C["blue"]}


def year_strip(pack, w=640):
    rows = pack["year_plan"]; n = len(rows); cw = (w - 20) / n
    o = [f'<svg viewBox="0 0 {w} 94" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for i, r in enumerate(rows):
        main = r["actions"][0] if r["actions"] else "WAIT"
        careful = any(("Sade" in f or "8th" in f or "Sankata" in f) for f in r["flags"])
        o.append(f'<rect x="{10+i*cw:.1f}" y="10" width="{cw-1:.1f}" height="30" fill="{TAGC.get(main, C["grey"])}" opacity="{0.55 if careful else 1}"/>')
        if r["year"] % 5 == 0: o.append(f'<text x="{10+i*cw:.1f}" y="55" font-size="9" fill="{C["soft"]}">{r["year"]}</text>')
    seen = []
    for r in rows:
        if r["actions"] and r["actions"][0] not in seen: seen.append(r["actions"][0])
    for i, t in enumerate(seen[:8]):
        o.append(f'<rect x="{10+i*78}" y="62" width="10" height="10" fill="{TAGC.get(t, C["grey"])}"/><text x="{24+i*78}" y="71" font-size="9" fill="{C["ink"]}">{t.title()}</text>')
    o.append(f'<text x="10" y="88" font-size="9" fill="{C["soft"]}">Paler = a careful transit runs that year (Sade Sati, Saturn 8th from Moon, Yogini crisis).</text>')
    return "".join(o) + "</svg>"


def bands_chart(pack, w=640):
    B = [x for x in pack["bands"] if x["verdict"] == "good" and x.get("held_pct") == 100]; o = [f'<svg viewBox="0 0 {w} {len(B)*26+10}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for i, b in enumerate(B):
        y = 8 + i * 26; ww = (w - 330) * b.get("held_pct", 0) / 100
        o.append(f'<text x="0" y="{y+13}" font-size="10.5" fill="{C["ink"]}">{html.escape(b["name"][:34])}</text>'
                 f'<rect x="230" y="{y}" width="{w-330}" height="16" fill="{C["line"]}" rx="3"/><rect x="230" y="{y}" width="{ww:.1f}" height="16" fill="{SERIES[i%6]}" rx="3"/>'
                 f'<text x="{w-92}" y="{y+13}" font-size="10" fill="{C["soft"]}">{html.escape(b["stability"])} · {b.get("held_pct", 0)}%{html.escape(" · read on " + b["read_on"]) if b.get("scope") in ("partial", "thin") else ""}</text>')
    return "".join(o) + "</svg>"


CHARTS = {"kundli": lambda p, b: kundli(p), "life_curve": lambda p, b: life_curve(p, b.get("keys")),
          "year_strip": lambda p, b: year_strip(p), "bands": lambda p, b: bands_chart(p)}


def block(b, pack):
    t = b["type"]; col = C.get(b.get("color", ""), b.get("color") or C["line"])
    if t == "cards":
        items = "".join(f'<div class="card" style="border-top:6px solid {C.get(i.get("color",""), C["red"])}">' + (f'<div class="stat">{T(i["stat"])}</div>' if i.get("stat") else "")
                        + f'<h3>{T(i["h"])}</h3>{T(i.get("body",""))}' + (f'<p class="note">{T(i["note"])}</p>' if i.get("note") else "") + "</div>" for i in b["items"])
        return f'<div class="cards c{b.get("cols",2)}">{items}</div>'
    if t == "card":
        ul = ("<ul>" + "".join(f"<li>{T(x)}</li>" for x in b["items"]) + "</ul>") if b.get("items") else ""
        return f'<div class="card" style="border-left:6px solid {col}"><h3>{T(b.get("h",""))}</h3>{T(b.get("body",""))}{ul}</div>'
    if t == "table":
        ws = b.get("widths") or []
        head = "".join(f'<th{f" style=\"width:{ws[i]}px\"" if i < len(ws) and ws[i] else ""}>{T(h)}</th>' for i, h in enumerate(b["head"]))
        return f'<table style="font-size:{b.get("font",9.6)}pt"><tr>{head}</tr>' + "".join(tr(r) for r in b["rows"]) + "</table>"
    if t in ("list", "check"):
        return f'<ul class="{"check" if t=="check" else ""}" style="font-size:10.5pt">' + "".join(f"<li>{T(x)}</li>" for x in b["items"]) + "</ul>"
    if t == "note": return f'<p class="note">{T(b["text"])}</p>'
    if t == "chart": return f'<div class="fig">{CHARTS[b["name"]](pack, b)}</div>'
    if t == "cta": return f'<div class="cta"><b>{T(b["h"])}</b>{T(b["body"])}</div>'
    raise ValueError("unknown block " + t)


def render(content: dict, pack: dict) -> str:
    foot = lambda n: f'<div class="foot"><span>{T(content["footer"])}</span><span>Tarot Talk By Sakshi</span><span>{n}</span></div>'
    out = [f'<div class="page cover"><div class="inner"><div class="brand">Tarot Talk By Sakshi</div><h1>{T(content["title"])}</h1>'
           f'<div class="sub">{T(content.get("subtitle",""))}</div><div class="who"><div><b>{T(content["person"])}</b>{T(content.get("details",""))}</div>'
           f'<div style="text-align:right">{T(content.get("date",""))}</div></div></div></div>']
    for i, p in enumerate(content["pages"], start=2):
        body = "".join(block(b, pack) for b in p.get("blocks", []))
        out.append(f'<div class="page"><div class="kick">{T(p.get("kick",""))}</div><h2>{T(p["title"])}</h2><div class="rule"></div>'
                   + (f'<p class="lead">{T(p["lead"])}</p>' if p.get("lead") else "") + body + foot(i) + "</div>")
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{_fonts()}{CSS}</style></head><body>{''.join(out)}</body></html>"


def all_text(content: dict) -> str:
    return re.sub(r"<[^>]+>", " ", json.dumps(content, ensure_ascii=False))


def to_pdf(html_doc: str, pdf: str) -> list:
    """Prints with Chromium; returns overflowing page numbers (empty = pass)."""
    import asyncio
    from playwright.async_api import async_playwright
    tmp = pdf + ".html"; open(tmp, "w").write(html_doc)
    async def go():
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None); pg = await b.new_page()
            await pg.goto("file://" + os.path.abspath(tmp)); await pg.wait_for_timeout(600)
            ov = await pg.evaluate("[...document.querySelectorAll('.page')].map((e,i)=>[i+1,e.scrollHeight-e.clientHeight]).filter(x=>x[1]>2).map(x=>x[0])")
            await pg.pdf(path=pdf, format="A4", print_background=True); await b.close(); return ov
    return asyncio.run(go())


if __name__ == "__main__":
    content, pack, pdf = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3]
    from plain_words import scan
    hard = scan(all_text(content))
    if hard: print("PLAIN GATE: FAIL", hard); sys.exit(1)
    ov = to_pdf(render(content, pack), pdf)
    if ov: print("OVERFLOW on pages", ov, "- cut words or split the page"); sys.exit(1)
    print("PDF:", pdf)
