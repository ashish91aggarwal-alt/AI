"""Festival, Ekadashi, Shraddha and calendar questions of 2028 for the practice book, and the 20 days that are calculated by hand.
Writes ../data/practice.json (days and births, through gen.py) and ../data/extra.json."""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.join(HERE, ".."); sys.path.insert(0, UP); sys.argv = ["x"]
import gen as G
from datetime import datetime, timedelta
swe, D, TZ, FN = G.swe, G.D, G.TZ, G.FN
BY_HAND = [("2028-01-19", "Delhi"), ("2028-02-05", "Chennai"), ("2028-02-23", "Ahmedabad"), ("2028-03-09", "Nagpur"), ("2028-03-27", "Jaipur"), ("2028-04-03", "Pune"), ("2028-04-19", "Indore"), ("2028-05-12", "Varanasi"), ("2028-05-23", "Chennai"), ("2028-06-14", "Ahmedabad"),
           ("2028-06-28", "Nagpur"), ("2028-07-13", "Mumbai"), ("2028-07-28", "Pune"), ("2028-08-22", "Indore"), ("2028-08-31", "Varanasi"), ("2028-09-23", "Kolkata"), ("2028-10-05", "Ahmedabad"), ("2028-10-26", "Nagpur"), ("2028-11-11", "Mumbai"), ("2028-12-06", "Lucknow")]
HOURS = {"h1": ("2028-01-10", "Kolkata"), "h2": ("2028-02-16", "Mumbai"), "h3": ("2028-03-24", "Delhi"), "h4": ("2028-04-22", "Chennai"), "h5": ("2028-05-28", "Jaipur"), "h6": ("2028-06-20", "Lucknow"), "h7": ("2028-08-10", "Hyderabad"), "h8": ("2028-09-13", "Bhopal"),
         "h9": ("2028-10-21", "Patna"), "h10": ("2028-11-20", "Pune"), "h11": ("2028-12-15", "Chandigarh"), "h12": ("2028-12-26", "Indore"), "t1": ("2028-03-02", "Mumbai"), "t2": ("2028-06-05", "Delhi"), "t3": ("2028-11-24", "Lucknow")}
def edge(j, n, first):     # the moment at which tithi n begins (first) or ends, near j
    f = FN["tithi"]; x = j
    if first:
        while f(x - .02) == n: x -= .02
        lo, hi = x - .02, x
    else:
        while f(x + .02) == n: x += .02
        lo, hi = x, x + .02
    for _ in range(22):
        m = (lo + hi) / 2
        if (f(m) == n) == first: hi = m
        else: lo = m
    return hi
def st(j): return (G.loc(j) + timedelta(seconds=30)).strftime("%Y-%m-%d %H:%M")
def rise(d, la, lo):
    j = swe.julday(d.year, d.month, d.day, -TZ); r = D._sun_rs(j, la, lo, swe.CALC_RISE); return r, D._sun_rs(r, la, lo, swe.CALC_SET), D._sun_rs(r + .6, la, lo, swe.CALC_RISE)
def window(k, d, la, lo):
    r, s, n = rise(d, la, lo); e = s - r; g = n - s
    return {"u": (r, r), "m": (r + e * 2 / 5, r + e * 3 / 5), "a": (r + e * 3 / 5, r + e * 4 / 5), "p": (s, s + g / 5), "n": (s + g * 7 / 15, s + g * 8 / 15)}[k]
FEST = [("Vasant Panchami", 5, "m", "2028-01-31"), ("Maha Shivaratri", 29, "n", "2028-02-23"), ("Ram Navami", 9, "m", "2028-04-03"), ("Akshaya Tritiya", 3, "u", "2028-04-27"), ("Buddha Purnima", 15, "u", "2028-05-08"), ("Guru Purnima", 15, "u", "2028-07-06"),
        ("Janmashtami", 23, "n", "2028-08-13"), ("Ganesh Chaturthi", 4, "m", "2028-08-23"), ("Dussehra", 10, "a", "2028-09-27"), ("Dhanteras", 28, "p", "2028-10-15"), ("Diwali", 30, "p", "2028-10-17"), ("Bhai Dooj", 2, "a", "2028-10-19")]
EKA = "2028-01-08 2028-03-21 2028-05-05 2028-06-18 2028-07-02 2028-08-01 2028-08-16 2028-09-29 2028-11-27 2028-12-12".split()
def main():
    la, lo = G.PL["Delhi"]; f = FN["tithi"]; out = {"fest": [], "eka": [], "shraddha": [], "row": []}
    for name, t, k, iso in FEST:
        d = datetime.fromisoformat(iso); w = window(k, d, la, lo); x = next(a for a in (w[0], (w[0] + w[1]) / 2, w[1], w[0] + .1, w[0] - .1) if f(a) == t); b, e = edge(x, t, True), edge(x, t, False); first = G.loc(b).replace(hour=0, minute=0, second=0)
        W = []
        for i in (0, 1):
            q = window(k, first.replace(tzinfo=None) + timedelta(days=i), la, lo); W.append([(first + timedelta(days=i)).date().isoformat(), st(q[0]), st(q[1]), b < q[1] + 1e-9 and e > q[0]])
        out["fest"].append({"name": name, "t": t, "k": k, "from": st(b), "to": st(e), "w": W, "date": iso})
    for iso in EKA:
        r, s, n = rise(datetime.fromisoformat(iso), la, lo); t = 11 if f(r) in (10, 11, 12) else 26; x = r if f(r) == t else r + .3 if f(r + .3) == t else r - .2
        b, e = edge(x, t, True), edge(x, t, False); e2 = edge(e + .01, t + 1, False); q = e + (e2 - e) / 4; d0 = datetime.fromisoformat(iso) if b < r else datetime.fromisoformat(iso) + timedelta(days=1)
        ok = b < r - 96 / 1440; r2 = rise(datetime.fromisoformat(iso) + timedelta(days=1), la, lo)[0]
        out["eka"].append({"date": iso, "t": t, "from": st(b), "to": st(e), "dw": st(e2), "quarter": st(q), "rise": st(r), "early": st(r - 96 / 1440), "rise2": st(r2), "ok": ok})
    tab = {}
    for i in range(16):      # the fortnight of 2028 in Delhi: the tithi that covers the afternoon part
        d = datetime(2028, 9, 3) + timedelta(days=i); a, b = window("a", d, la, lo); tab[d.date().isoformat()] = [f(a), f((a + b) / 2), f(b)]
    out["fort"] = tab
    for y, m, d, H, M in ((1994, 1, 11, 9, 0), (2003, 6, 27, 16, 30), (1988, 11, 2, 7, 15), (2011, 8, 6, 21, 0), (1999, 3, 13, 12, 0), (2015, 12, 23, 5, 30), (2007, 5, 9, 18, 45), (1991, 2, 13, 10, 10)):
        j = D._jd(datetime(y, m, d, H, M), TZ); s, mo = G.sm(j); out["shraddha"].append([f"{y}-{m:02d}-{d:02d}", f"{H:02d}:{M:02d}", round((mo - s) % 360, 2), f(j)])
    for a, n in (("2028-02-05", 11), ("2028-03-19", 9), ("2028-05-03", 9), ("2028-07-05", 9), ("2028-08-18", 9), ("2028-10-25", 9), ("2028-11-28", 9), ("2028-12-13", 9)):
        d = datetime.fromisoformat(a); out["row"].append([[(d + timedelta(days=i)).date().isoformat(), f(rise(d + timedelta(days=i), la, lo)[0])] for i in range(n)])
    from transits import combust_check
    out["season"] = []
    for iso in ("2028-01-05", "2028-02-08", "2028-03-22", "2028-04-28", "2028-06-02", "2028-08-29", "2028-09-08", "2028-11-08", "2028-11-24", "2028-12-20"):
        d = datetime.fromisoformat(iso); r = rise(d, la, lo)[0]; m, ad = G.month(r); cb = combust_check(d + timedelta(hours=12)); out["season"].append([iso, FN["sunsign"](r), m, f(r), ad, bool(cb["jupiter_combust"]), bool(cb["venus_combust"])])
    json.dump(out, open(os.path.join(UP, "data/extra.json"), "w"), indent=0)
    cfg = {"days": {**{f"p{i + 1}": v for i, v in enumerate(BY_HAND)}, **HOURS}, "people": "practice/people.json"}; json.dump(cfg, open(os.path.join(HERE, "days.json"), "w"))
    subprocess.run([sys.executable, "gen.py", "practice/days.json", "practice.json"], cwd=UP, check=True)
    for x in out["fest"]: print(x["name"], x["from"], x["to"], x["w"], x["date"])
    for x in out["eka"]: print(x)
    print(out["fort"], out["shraddha"], out["season"]); print([[t for _, t in r] for r in out["row"]])
if __name__ == "__main__": main()
