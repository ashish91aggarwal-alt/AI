"""Works out the made-up example chart with the astro engine and writes example.json for build.js.
Run: python example.py   (needs pyswisseph)"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../astro-engine", d) for d in ("engine", "rules")]
from datetime import date, timedelta
import swisseph as swe
from chart import BirthData, vedic_chart, navamsa_sign, SIGNS
from vargas import d10

def birth(minute):
    return BirthData(1996, 12, 6, 19, minute, 5.5, 26.8467, 80.9462, place="Lucknow")

def houses(chart, fn):
    lagna = fn(chart["lagna"]["longitude"])
    return {"lagna": SIGNS[lagna], "planets": {
        p["name"]: {"sign": SIGNS[fn(p["longitude"])], "house": (fn(p["longitude"]) - lagna) % 12 + 1}
        for p in chart["planets"]}}

c = vedic_chart(birth(10))
jup = next(m for m in c["vimshottari"]["mahadashas"] if m["lord"] == "Jupiter")
swe.set_sid_mode(swe.SIDM_LAHIRI)
def sign_on(d, body):
    jd = swe.julday(d.year, d.month, d.day, 0) - 5.5 / 24
    return SIGNS[int(swe.calc_ut(jd, body, swe.FLG_SIDEREAL)[0][0] // 30)]
def changes(body, start, days):
    out, prev = [], sign_on(start, body)
    for i in range(1, days):
        d = start + timedelta(i); s = sign_on(d, body)
        if s != prev: out.append([d.isoformat(), prev, s])   # new sign by 00:00 IST of this date
        prev = s
    return out
out = {
    "lagna": {k: c["lagna"][k] for k in ("sign", "degree_in_sign")},
    "planets": [{k: p[k] for k in ("name", "sign", "degree_in_sign", "house", "navamsa", "dignity", "retrograde")} | {"combust": p.get("combust")} for p in c["planets"]],
    "D9": houses(c, navamsa_sign), "D10": houses(c, d10),
    "D10_five_minutes_earlier": houses(vedic_chart(birth(5)), d10),
    "D10_five_minutes_later": houses(vedic_chart(birth(15)), d10),
    "jupiter_mahadasha": [jup["start"], jup["end"]],
    "antardashas": [[s["lord"], s["start"], s["end"]] for s in jup["sub"]],
    "jupiter_sign_changes": changes(swe.JUPITER, date(2026, 5, 1), 700),
    "saturn_sign_changes": changes(swe.SATURN, date(2025, 1, 1), 1300),
}
json.dump(out, open(os.path.join(HERE, "example.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in out if k not in ("planets",)}, indent=None))
