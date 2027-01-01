"""Remedy paths report (HTML, phone-shaped pages) from engine/remedy_path.py. Owner, 18 Dec 2026.

python3 remedy_path_report.py --name "Name" --date YYYY-MM-DD --time HH:MM --lat L --lon L [--tz 5.5] [--today D] --out file.html
A client's details never go into the repo; write the output outside it.
"""
from __future__ import annotations

import argparse
import html
import re
from datetime import date

from chart import BirthData
import remedy_path as RP

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Mukta:wght@400;600;700&family=Rozha+One&display=swap');
@page { size: 108mm 192mm; margin: 7mm 6mm; }
body { font-family: Mukta, sans-serif; color: #2b2118; background: #fbf7ef; font-size: 11pt; line-height: 1.55; margin: 0; }
h1 { font-family: 'Rozha One', serif; color: #7a1f2b; font-size: 21pt; line-height: 1.2; margin: 0 0 4mm; }
h2 { font-family: 'Rozha One', serif; color: #7a1f2b; font-size: 15pt; margin: 0 0 3mm; border-bottom: 1.5px solid #c9962b; padding-bottom: 1mm; }
h3 { color: #7a1f2b; font-size: 12pt; margin: 4mm 0 1.5mm; }
.page { page-break-after: always; }
.card { background: #fff; border: 1px solid #e6d9c2; border-left: 4px solid #c9962b; border-radius: 3mm; padding: 3mm 3.5mm; margin: 0 0 4mm; }
p, li, .when, .head { break-inside: avoid; }
.card.settle { border-left-color: #a8502e; } .card.build { border-left-color: #2f6b3a; }
.tag { display: inline-block; font-size: 8.5pt; font-weight: 700; padding: 0.3mm 2mm; border-radius: 2mm; background: #f1e6cf; color: #5a4310; margin-bottom: 1.5mm; }
.k { font-weight: 700; color: #5b2a1a; }
ol, ul { margin: 1mm 0 1mm 5mm; padding: 0; } li { margin-bottom: 1mm; }
.note { font-size: 9.5pt; color: #5c5246; }
.step { display: grid; grid-template-columns: 6mm 1fr; gap: 1mm; }
.when { background: #f6efe0; border-radius: 2mm; padding: 1.5mm 2.5mm; font-size: 10pt; margin-top: 1.5mm; }
"""


def esc(x):
    return html.escape(str(x))


def card(p):
    mode = "Build it up" if p["mode"] == "build" else "Settle it"
    w = p.get("window")
    when = ""
    if w:
        when = (f"<div class='when'><span class='k'>When:</span> runs {RP._fmt(w['from'])} to {RP._fmt(w['to'])}. "
                f"Start the steps from {RP._fmt(w['start_remedy'])}, on {RP.DAY[p['planet']]}s for the weekly step.</div>")
    else:
        when = f"<div class='when'><span class='k'>When:</span> start now; the weekly step goes on {RP.DAY[p['planet']]}s.</div>"
    steps = "".join(f"<li>{esc(s['text'])}</li>" for s in p["steps"])
    part = f"<p><span class='k'>Your part:</span> {esc(p['your_part'][0].upper() + p['your_part'][1:])}.</p>" if p.get("your_part") else ""
    return f"""<div class='card {p['mode']}'>
<div class='head'><span class='tag'>{esc(p['planet'])} · {mode}</span>
<p><span class='k'>In your chart:</span> {esc(p['chart'])}</p></div>
<p><span class='k'>How it works:</span> {esc(p['mechanism'])} {esc(p['why_mode'][0].upper() + p['why_mode'][1:])}.</p>
{part}
<p class='k'>What to do</p><ol>{steps}</ol>
{when}
<p><span class='k'>What to expect:</span> {esc(p['expect'])}.</p>
<p><span class='k'>Check:</span> {esc(p['check'])} <br><span class='k'>If not:</span> {esc(p['fallback'])}</p>
</div>"""


def week(data):
    """One-glance week: each planet's weekly step on its day (each step once)."""
    by = {}
    for sec in ("foresee", "wealth", "health"):
        for p in data[sec]:
            for s in p["steps"]:
                if s["kind"] == "channel":
                    verb = "settle with" if p["mode"] == "settle" else "build with"
                    who = re.split(r" \(", p["channel"])[0]
                    by.setdefault(RP.DAY[p["planet"]], []).append(f"{p['planet']}: {verb} {who}")
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    rows = "".join(f"<li><span class='k'>{d}:</span> " + "; ".join(esc(x) for x in dict.fromkeys(by[d])) + "</li>" for d in order if d in by)
    return f"<ul>{rows}</ul>"


def render(name, data, on):
    fo = "".join(card(p) for p in data["foresee"]) or "<p>No pressing period in the next three years.</p>"
    we = "".join(card(p) for p in data["wealth"])
    he = "".join(card(p) for p in data["health"])
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>Remedy paths: {esc(name)}</title><style>{CSS}</style></head><body>
<div class='page'>
<h1>Remedy paths<br>{esc(name)}</h1>
<p>Made on {RP._fmt(on)}. Each remedy here follows a path you can check: what you want or what may come, which part of
your chart carries it, how that planet gives its results, and the one place where your effort reaches it best.</p>
<h3>How to read a path</h3>
<ol><li><span class='k'>In your chart:</span> the house and planet that carry the matter, and what is right or wrong with that planet.</li>
<li><span class='k'>How it works:</span> a planet gives its results through the people, places and acts it stands for. Where the planet's own people meet the people of the house it rules, the channel is strongest.</li>
<li><span class='k'>Build or settle:</span> a planet that works for you but is weak is built up; one that is difficult for your lagna is settled by giving through its channel, never by feeding it.</li>
<li><span class='k'>What to do, when, what to expect,</span> a check on day 30, and the next channel if nothing moves.</li></ol>
<h3>Your week at a glance</h3>{week(data)}
<p class='note'>Traditional guidance from your chart, not a guarantee. No gems, costly pujas or loans for remedies. Health is care only: a doctor comes first.</p>
</div>
<div class='page'><h2>Problems seen ahead, and how to meet them</h2>{fo}</div>
<div class='page'><h2>Building wealth</h2>{we}</div>
<div class='page'><h2>Energy and routine (care only)</h2>{he}
<p class='note'>Nothing in this report predicts illness or names a date for health. See a doctor for any concern.</p></div>
</body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True); ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    b = BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon)
    on = a.today or date.today().isoformat()
    import full_check as FC         # owner, 1 Jan 2027: all 22 checks behind every report
    fc = FC.require(FC.for_report(b, on))
    print("private check sheet:", FC.write_sheet(fc, a.out))
    open(a.out, "w").write(render(a.name, RP.build(b, on), on))
    print("wrote", a.out)
