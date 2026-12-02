"""Plain bilingual (English + Hindi) consultation report from analyse()."""
import sys
from analysis import analyse
from chart import BirthData

KIND_HI = {"behaviour": "आचरण", "mantra": "मंत्र", "daan": "दान",
           "fast": "व्रत", "lalkitab": "लाल किताब", "gemstone": "रत्न"}


def report(b: BirthData, on: str) -> str:
    r = analyse(b, on)
    L = []
    w = L.append
    w(f"CHART REPORT / कुंडली रिपोर्ट   (as on {on})")
    w(f"Lagna / लग्न: {r['lagna']}")
    w("")
    w("1. PLANETS: direction x strength = net effect / ग्रह: स्वभाव x बल = फल")
    for p, d in sorted(r["planets"].items(), key=lambda x: -x[1]["E"]):
        w(f"  {p} ({d['name_hi']}): {d['role']}, F {d['F']:+.2f} x S {d['S']:.2f}"
          f" = {d['E']:+.2f} -> {d['verdict']} / {d['verdict_hi']}"
          f"   [{d['source']}]")
    w("")
    w("2. HOUSES (best to weakest) / भाव")
    for h in sorted(r["houses"], key=lambda x: -x["score"]):
        w(f"  H{h['house']} {h['meaning']} / {h['meaning_hi']}: "
          f"{h['score']:+.2f} {h['verdict']} / {h['verdict_hi']} (SAV {h['sav']})")
    w("")
    w("2b. AXES / अक्ष (house pairs)")
    for a in r["axes"]:
        w(f"  {a['axis']} {a['meaning']} / {a['meaning_hi']}: total {a['total']:+.2f},"
          f" balance {a['balance']:+.2f} (+ = first house stronger)"
          f"{'  * Rahu-Ketu axis' if a['nodes_here'] else ''}"
          f"{'  planets: ' + ', '.join(a['planets_on_axis']) if a['planets_on_axis'] else ''}")
    w("")
    w("2c. STRONGEST PLANET RELATIONSHIPS / ग्रहों के संबंध")
    w("  (bond = how tightly linked; harmony = do they get along)")
    for d in r["planet_pairs"][:8]:
        w(f"  {d['pair'][0]}-{d['pair'][1]}: {d['reading']} / {d['reading_hi']}"
          f" (bond {d['bond']:.2f}, harmony {d['harmony']:+.2f}); "
          + "; ".join(d["links"]))
    R = r["relations"]
    w("")
    w("2d. CHAINS / श्रृंखला")
    for p in ("Moon", "Sun"):
        c = R["dispositor_chains"][p]
        w(f"  {p} sign-lord chain: {' -> '.join(c['path'])} (ends in {', '.join(c['ends_in'])})")
        c = R["star_lord_chains"][p]
        w(f"  {p} star-lord chain: {' -> '.join(c['path'])} (ends in {', '.join(c['ends_in'])})")
    for n in R["notes"]:
        w(f"  {n}")
    for h in r["houses"]:
        if h["chains"]:
            top = h["chains"][0]
            w(f"  H{h['house']} strongest indirect link: {top['path']} ({top['contribution']:+.2f})")
    hy = [x for x in R["hyper"] if x["type"] not in ("yoga",)]
    if hy:
        w("  Multi-planet groups / समूह:")
        for x in hy:
            w(f"   - {x['type']}: {', '.join(x['members'])} (weight {x['weight']:+.2f})")
    w("")
    w("3. YOGAS / योग")
    if not r["yogas"]:
        w("  none found / कोई प्रमुख योग नहीं")
    for y in r["yogas"]:
        state = (f"cancelled: {y['cancelled_because']}" if y["cancelled_because"]
                 else f"weight {y['effective_weight']:+.2f}"
                 + (" (active now / अभी सक्रिय)" if y["active_now"] else ""))
        w(f"  {y['yoga']} / {y['yoga_hi']} - {y['why']}; {state} "
          f"[{y['source']}; {y['source_status']}]")
    w("")
    w("4. DASHA AHEAD / आगामी दशा")
    for d in r["dasha"][:8]:
        hc = "  * health care period / स्वास्थ्य का ध्यान रखें" if d["health_care_flag"] else ""
        w(f"  {d['start']} to {d['end']}: {d['md']}-{d['ad']}  "
          f"{d['score']:+.2f} {d['verdict']} / {d['verdict_hi']}"
          f"  houses {d['houses_activated']}{hc}")
    w("")
    w("5. REMEDIES, in priority order / उपाय (प्राथमिकता क्रम में)")
    for x in r["remedies"]["ranked"][:8]:
        w(f"  {x['rank']}. [{x['kind']} / {KIND_HI[x['kind']]}] {x['planet']}"
          f" ({x['planet_hi']}): {x['remedy']}")
        w(f"     why: {x['why']}  (priority {x['priority']}, {x['source_status']})")
    lk = r["remedies"]["lal_kitab_start_with"]
    if lk:
        w(f"  Lal Kitab - start with only this one / केवल यही एक: {lk['remedy']}")
        for rule in r["remedies"]["lal_kitab_rules"]:
            w(f"     - {rule}")
    if r["remedies"]["blocked"]:
        w("  NOT advised for this chart / इस कुंडली के लिए वर्जित:")
        seen = set()
        for x in r["remedies"]["blocked"]:
            k = (x["planet"], x["kind"])
            if k in seen:
                continue
            seen.add(k)
            w(f"     - {x['planet']} {x['kind']}: {x['reason']}")
    w("")
    for c in r["remedies"]["cautions"]:
        w(f"  ! {c}")
    return "\n".join(L)


if __name__ == "__main__":
    b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090, place="New Delhi")
    print(report(b, sys.argv[1] if len(sys.argv) > 1 else "2026-12-02"))
