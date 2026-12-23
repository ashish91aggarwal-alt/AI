"""The 15 date choices of the practice book. For every case it searches real days of 2028, works out which lines of the condition lists of the course are true
(numbers of the lines, counted as %reading counts them), and picks one good start and two weaker ones. Writes ../data/cases.json.
A line that is moved in the course must be moved here too, because the lines are named by number."""
import sys, os, json, random, re, glob
from datetime import date, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.argv = ["x"]
import gen as G
P = json.load(open(os.path.join(HERE, "people.json"))); P.pop("_today")
U = [12, 21, 26]; PU = [11, 20, 25]; HARD = [1, 6, 9, 10, 13, 15, 17, 19, 27]; HARSH = ["Sun", "Mars", "Saturn", "Rahu", "Ketu"]; KIND = ["Jupiter", "Venus", "Mercury"]; ALL = HARSH + KIND + ["Moon"]
WED = [4, 5, 10, *U, 13, 15, 17, 19, 27]; FIX = [2, 5, 8, 11]; MOV = [1, 4, 7, 10]; FOUND = [4, 5, 7, 8, 12, 13, 14, 15, 17, 21, 22, 23, 24, 26, 27]
def lists():
    L = {}
    for f in sorted(glob.glob(os.path.join(HERE, "../en/*.txt"))):
        n = None
        for x in open(f):
            m = re.match(r"%list (\S+) \|", x)
            if m: n = m.group(1); L[n] = {"if": [], "combo": []}
            m = re.match(r"!(if|combo) (.*?) :: .*=([-+~])(\d)", x)
            if m and n: L[n][m.group(1)].append((m.group(2), {"+": 1, "-": -1, "~": 0}[m.group(3)] * int(m.group(4))))
    return {k: v["if"] + v["combo"] for k, v in L.items()}
LST = lists()
def moonrow(p, T): b = T <= 15; return {1: 1, 2: 3 if b else 2, 3: 4, 4: 5, 5: 3 if b else 6, 6: 7, 7: 8, 8: 9, 9: 3 if b else 10, 10: 11, 11: 12, 12: 13}[p]
def ctx(iso, t, city, d, who):
    m = G.moment(iso, t, city); h = lambda s: int(s[:2]) * 60 + int(s[3:5]) + (1440 if s.endswith("+") else 0); now = h(t)
    seg = lambda k: next(x for x in d["seg"][k] if h(x[2]) > now or x is d["seg"][k][-1])
    c = {"iso": iso, "t": t, "wd": d["wd"], "T": m["tithi"], "N": m["nakshatra"], "Y": m["yoga"], "K": m["karana"], "L": int(m["lagna"] // 30) + 1, "ms": int(m["pl"]["Moon"][0] // 30) + 1, "sun": int(m["pl"]["Sun"][0] // 30) + 1,
         "H": {k: v[1] for k, v in m["pl"].items()}, "S": {k: int(v[0] // 30) + 1 for k, v in m["pl"].items()}, "retro": [k for k, v in m["pl"].items() if v[2] and k not in ("Rahu", "Ketu")], "month": d["month"], "adh": d["adhika"], "now": now, "noon": (h(d["sunrise"]) + h(d["sunset"])) / 2,
         "rahu": h(d["rahu"][0]) <= now < h(d["rahu"][1]), "seg": {k: seg(k)[2] if h(seg(k)[2]) < 1440 + h(d["sunrise"]) else None for k in ("tithi", "nakshatra", "yoga", "karana")}, "sunrise": d["sunrise"], "sunset": d["sunset"], "rk": d["rahu"], "hora": next(x[0] for x in d["hora"] if h(x[1]) <= now < h(x[2]))}
    c["t15"] = (c["T"] - 1) % 15 + 1; c["bright"] = c["T"] <= 15; c["vishti"] = 2 <= c["K"] <= 57 and (c["K"] - 2) % 7 == 6
    c["who"] = []
    for w in who:
        x = BORN[w]; c["who"].append({"tara": (c["N"] - x["nak"]) % 9 + 1, "count": (c["N"] - x["nak"]) % 27 + 1, "moon": (c["ms"] - x["ms"]) % 12 + 1, "sun": (c["sun"] - x["ms"]) % 12 + 1, "jup": (c["S"]["Jupiter"] - x["ms"]) % 12 + 1, "lagm": (c["L"] - x["ms"]) % 12 + 1, "lagl": (c["L"] - x["lag"]) % 12 + 1})
    return c
BORN = {}
for k, v in P.items():
    m = G.moment(f"{v[0]}-{v[1]:02d}-{v[2]:02d}", f"{v[3]:02d}:{v[4]:02d}", v[7]); BORN[k] = {"nak": m["nakshatra"], "ms": int(m["pl"]["Moon"][0] // 30) + 1, "lag": int(m["lagna"] // 30) + 1}
# One fact is counted once: the Moon of the person is taken from moonlist, so travellist 7 and carlist 5 are not used.
# rules: list name -> function(context) -> numbers of the lines that are true
def inn(c, ps, hs): return any(c["H"][p] in hs for p in ps)
def pick(*a): return [n for n, x in a if x]
AVOID = lambda c: c["T"] in (4, 9, 14, 19, 24, 29, 30)
def season(c): return pick((1, c["sun"] in (9, 12)), (3, c["comb"]), (4, c["sun"] != 12 and (c["month"], c["T"]) >= (4, 11) and (c["month"], c["T"]) < (8, 11) and c["month"] >= 4), (7, c["sun"] in (10, 11, 12, 1, 2, 3)), (8, c["sun"] in (4, 5, 6, 7, 8, 9)))
def wedstar(c): N = c["N"]; return pick((1, N == 4), (2, N == 5), (3, N == 10), (4, N in U), (5, N == 13), (6, N in (15, 17)), (7, N == 27), (8, N == 19), (9, N == 8), (10, N not in WED and N != 8), (11, any(int(c["raw"][p] // (40 / 3)) + 1 == N for p in HARSH)))
def wedday(c):
    g = c["t15"] in (2, 3, 5, 7, 10, 11, 13) and c["T"] <= 23; k = c["wd"] in (1, 3, 4, 5)
    return pick((1, g), (2, c["T"] in (6, 8, 12, 15, 16, 21, 23) and not g), (3, c["T"] > 23), (4, k), (5, not k), (6, c["vishti"] or c["Y"] in (17, 27)), (7, "Jupiter" in c["retro"]), (8, c["S"]["Jupiter"] == 5 and c["sun"] != 1), (9, c["S"]["Jupiter"] == 5 and c["sun"] == 1), (10, c["N"] in WED and g and k))
def wedperson(c):
    a, b = c["who"]; bad = lambda x: x["moon"] in (4, 8, 12); ok = lambda x: not bad(x) and not (x["moon"] in (2, 5, 9) and not c["bright"]); j = a["jup"]; s = b["sun"]; dig = c["S"]["Jupiter"] in (4, 9, 12)
    return pick((1, ok(a) and ok(b)), (2, bad(a) or bad(b)), (3, a["tara"] in (2, 4, 6, 8, 9) or b["tara"] in (2, 4, 6, 8, 9)), (4, any(x["count"] in (1, 3, 5, 7, 19) for x in (a, b))), (5, s in (3, 6, 10, 11)), (6, s in (1, 2, 5, 7, 9)), (7, s in (4, 8, 12)), (8, j in (2, 5, 7, 9, 11)), (9, j in (1, 3, 6, 10)), (10, j in (4, 8, 12)), (11, j in (4, 8, 12) and dig), (12, j in (4, 8, 12)))
def wedchart(c):
    H = c["H"]; seven = any(v == 7 for v in H.values())
    return pick((1, not seven), (2, seven), (3, H["Jupiter"] == 1), (4, H["Venus"] == 1), (5, H["Mercury"] == 1), (6, H["Moon"] == 2), (7, H["Moon"] in (1, 6, 8, 12)), (8, H["Venus"] == 6), (9, H["Mars"] == 8), (10, inn(c, ["Mercury", "Jupiter", "Venus", "Rahu"], [8])), (11, inn(c, KIND, [12])), (12, any(v == 11 for v in H.values())), (13, H["Jupiter"] in (1, 4, 5, 9, 10)))
def engage(c):
    a, b = c["who"]; bad = lambda x: x["count"] in (1, 3, 5, 7, 19); m = lambda x: x["moon"] in (1, 3, 6, 7, 10, 11) or (x["moon"] in (2, 5, 9) and c["bright"]); H = c["H"]; st = lambda x: x["tara"] in (2, 4, 6, 8, 9)
    return pick((1, c["N"] in WED), (2, c["T"] <= 23), (3, AVOID(c)), (4, c["wd"] in (1, 3, 4, 5)), (5, bad(a) or bad(b)), (6, c["L"] in (3, 6, 7)), (7, 1 in (H["Venus"], H["Jupiter"])), (8, any(v == 7 for v in H.values())), (9, c["vishti"]), (10, st(a) and st(b) and m(a) and m(b)))
def found(c): x = c["who"][0]; return pick((1, c["N"] in FOUND), (2, c["L"] in FIX), (3, c["L"] in MOV), (4, c["wd"] in (0, 2)), (7, inn(c, KIND, [1, 2, 9])), (8, inn(c, HARSH, [3, 6, 11])), (9, inn(c, ALL, [8])), (10, c["sun"] in (3, 6, 9, 12)), (11, x["count"] in (1, 10)))
def home(c):
    x = c["who"][0]; g = c["T"] in (16, 2, 3, 5, 7, 10, 17, 18, 20, 22, 25, 11, 13); H = c["H"]; s = c["N"] in (4, 5, 14, 17, 27, *U); s2 = c["N"] in (7, 8, 13, 22, 24); k = c["wd"] in (1, 3, 4, 5)
    return pick((1, s), (2, s2), (3, g), (4, AVOID(c)), (5, k), (6, c["wd"] == 6), (7, c["wd"] in (0, 2)), (8, c["L"] in FIX), (9, x["lagm"] in (3, 6, 10, 11)), (10, x["lagm"] == 8 or x["lagl"] == 8), (11, not inn(c, ALL, [4, 8])), (12, inn(c, HARSH, [4])), (13, inn(c, ALL, [8])), (14, inn(c, KIND, [1])), (15, c["now"] <= c["noon"] + 24), (16, x["moon"] == 1), (17, (s or s2) and g and k and c["L"] in FIX))
def travel(c):
    x = c["who"][0]; N = c["N"]
    return pick((1, N in (1, 7, 17, 5, 8, 27, 13, 22, 23)), (2, N in (4, 12, 14, 19, 21, 24, 26)), (3, N in (2, 3, 6, 9, 10, 15, 16, 18, *PU)), (4, c["t15"] in (2, 3, 5, 7, 10, 11, 13)), (5, c["t15"] in (4, 6, 8, 9, 12, 14, 15) or c["T"] == 1), (6, x["tara"] in (1, 3, 5, 7)), (8, c["vishti"] or c["Y"] in (17, 27)), (10, c["sun"] in (4, 8, 12)), (11, N in (13, 8, 1, 17)))
def way(c):
    e = {"east": (1, 6), "south": (4,), "west": (0, 5), "north": (2, 3)}[c["dir"]]; f = {"east": 0, "south": 1, "west": 2, "north": 3}[c["dir"]]; o = ((c["ms"] - 1) % 4 - f) % 4; H = c["H"]
    return pick((1, c["wd"] in e), (4, o == 0), (5, o == 1), (6, o in (2, 3)), (7, c["L"] in (12, 11)), (8, c["L"] in (2, 5, 7)), (9, inn(c, KIND, [1, 4, 5, 7, 9, 10])), (10, H["Moon"] in (1, 6, 8, 12)))
def shop(c):
    N = c["N"]; s = N in (1, 8, 13, 4, 5, 14, 17, 27, *U); b = c["t15"] in (4, 6, 8, 9, 12, 14); l = c["L"] in (2, 3, 5, 7, 8)
    return pick((1, N in (1, 8, 13)), (2, N in (4, *U)), (3, N in (5, 14, 17, 27)), (4, c["wd"] == 5), (5, c["wd"] == 3), (6, c["wd"] in (1, 4)), (7, b), (8, l), (9, inn(c, KIND, [10, 11])), (10, c["H"]["Moon"] == 11), (11, inn(c, ALL, [8])), (12, c["hora"] in KIND), (13, N == 8 and c["wd"] == 4), (14, s and l and not b and c["T"] != 30))
def job(c):
    x = c["who"][0]; N = c["N"]; good = x["tara"] in (2, 4, 6, 8, 9) and (x["moon"] in (1, 3, 6, 7, 10, 11) or (x["moon"] in (2, 5, 9) and c["bright"])); e = not inn(c, ALL, [8])
    return pick((1, N in (13, 1, 8)), (2, N in (4, 22, 27, *U)), (3, N in (5, 7, 17)), (4, c["wd"] in (0, 3, 4, 5)), (5, c["wd"] in (2, 6)), (6, c["t15"] in (4, 9, 14)), (7, good), (8, inn(c, KIND, [1])), (9, e), (10, e and inn(c, HARSH, [3, 6, 11])))
def loan(c): return pick((4, c["wd"] == 2), (6, c["wd"] in (3, 5) and c["N"] in (13, 19, 5, 27)), (7, c["N"] in (17, 1) and c["H"]["Moon"] == 1))
def gold(c): return pick((1, c["N"] in (8, 13, 5, 17, 22, 23, 24, 6, *U)), (2, c["wd"] in (1, 3, 4, 5)), (3, c["t15"] in (4, 9, 14, 15)), (4, c["vishti"] or c["K"] in (58, 59, 60, 1)), (5, c["L"] in FIX), (6, c["H"]["Jupiter"] == 1), (7, c["H"]["Saturn"] == 1))
def land(c):
    s = c["N"] in (1, 4, 5, 7, 8, 13, 15, 17, 22, 23, 24, *U)
    return pick((1, s), (2, c["wd"] in (1, 2, 3, 6)), (3, c["t15"] in (4, 9, 14) or c["vishti"]), (4, c["H"][["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"][c["wd"]]] == 1), (5, c["L"] in FIX), (7, s and c["wd"] == 2 and c["H"]["Mars"] == 1))
CAR = [1, 4, 5, 7, 12, 13, 14, 15, 17, 21, 22, 26, 27]
def car(c): return pick((1, c["N"] in CAR), (2, c["wd"] == 5), (3, c["wd"] in (0, 2)), (4, c["t15"] in (1, 6, 11) or c["T"] == 15), (6, c["H"]["Venus"] in (1, 4, 10, 11)), (7, not inn(c, ALL, [8])), (8, c["wd"] == 5 and c["t15"] in (2, 7, 12) and c["N"] in (1, 2, 6, 12, 14, 15, 20, 27)))
def study(c):
    H = c["H"]
    return pick((1, c["N"] in (5, 6, 7, 8, 13, 14, 15, 22, 23, 24)), (2, c["N"] in (1, 4, 27, *U)), (3, c["wd"] == 3), (4, c["wd"] == 4), (5, c["wd"] == 5), (6, c["wd"] == 0), (7, c["wd"] == 1), (8, c["wd"] in (2, 6)), (9, c["t15"] in (2, 3, 5, 6, 10, 11) or c["T"] == 16), (10, c["t15"] in (4, 8, 9, 14, 15)), (11, c["L"] in (3, 6, 9, 12)), (12, c["L"] in FIX), (13, c["now"] <= c["noon"] + 24), (14, inn(c, KIND, [1, 4, 5, 7, 9, 10])), (15, c["N"] == 13 and c["wd"] == 3 and c["L"] in (3, 6)), (16, c["wd"] == 3 and H["Mercury"] == 1 and c["L"] == 6))
def naming(c):
    H = c["H"]; J = H["Jupiter"] in (1, 4, 7, 10)
    return pick((3, c["N"] in (1, 4, 5, 6, 7, 8, 12, 13, 15, 17, 22, 23, 24, 27)), (4, c["wd"] in (1, 3, 4, 5)), (5, c["t15"] in (4, 6, 8, 9, 10, 14, 15)), (6, c["vishti"] or c["K"] == 58), (7, c["L"] in FIX), (8, c["L"] in (3, 6, 9, 12) and inn(c, KIND, [1])), (9, not inn(c, ALL, [8])), (10, c["now"] > c["noon"] + 24), (11, H["Jupiter"] in (1, 4, 5, 7, 9, 10) and inn(c, HARSH, [11]) and H["Mercury"] in (1, 4, 7, 10)), (12, c["bright"] and (H["Venus"] == 11 or inn(c, HARSH, [11])) and (J or H["Moon"] in (1, 4, 7, 10))))
def hair(c):
    N = c["N"]; b = (1, 5, 7, 8, 13, 14, 22, 23, 27); f = (4, 15, 24, *U); x = c["who"][0]; e = [p for p in ALL if c["H"][p] == 8]
    return pick((2, c["sun"] in (10, 11, 12, 1, 2, 3)), (3, c["sun"] in (4, 5, 6, 7, 8, 9)), (4, N in b), (5, N in f), (6, N not in b + f), (7, c["wd"] in (3, 4, 5)), (8, c["wd"] == 1 and c["bright"]), (9, c["t15"] in (2, 3, 5, 7, 10, 11, 13)), (10, c["T"] > 20), (12, c["L"] in (2, 3, 4, 6, 7, 10, 12)), (13, e == ["Venus"]), (14, bool(e) and e != ["Venus"]), (16, x["tara"] in (1, 3, 5, 7) and (x["moon"] in (5, 9) or c["ms"] == 2)))
def tara(c): return [c["who"][0]["tara"]]
def moon(c): return [moonrow(c["who"][0]["moon"], c["T"])]
def stop(c): return pick((1, c["vishti"]), (2, c["Y"] in (17, 27)), (6, c["T"] == 30))
def yoga(c): return pick((1, c["Y"] == 17), (2, c["Y"] == 27), (6, c["Y"] not in HARD), (7, c["Y"] in (16, 21, 22, 23, 24)))
def rahu(c): return pick((1, c["rahu"]))
def kar(c): return pick((7, c["vishti"]))
def lagna(c): h = c["H"]; return pick((1, h["Jupiter"] == 1), (2, h["Venus"] == 1), (6, inn(c, HARSH, [1])), (7, not inn(c, ALL, [8])), (8, inn(c, HARSH, [8])), (11, h["Moon"] in (6, 8, 12)))
def cover(c): return pick((1, c["H"]["Jupiter"] in (1, 4, 7, 10)), (2, 11 in (c["H"]["Moon"], c["H"]["Sun"])))
END = [("yogawork", yoga), ("rahulist", rahu)]; ONE = [("taralist", tara), ("moonlist", moon)]
EV = {"wedding": [("seasonlist", season), ("wedstar", wedstar), ("wedday", wedday), ("wedperson", wedperson), ("wedchart", wedchart), ("rahulist", rahu)],
      "engage": [("engagelist", engage), *END], "found": [("seasonlist", season), ("foundlist", found), ("karanawork", kar), *ONE, *END], "home": [("seasonlist", season), ("homelist", home), ("karanawork", kar), *ONE, *END],
      "travel": [("travellist", travel), ("travelway", way), ("moonlist", moon), *END], "shop": [("shoplist", shop), ("karanawork", kar), *ONE, *END], "job": [("joblist", job), ("karanawork", kar), *ONE, *END], "loan": [("loanlist", loan), *ONE, ("coverlist", cover), *END],
      "gold": [("goldlist", gold), *ONE, *END], "land": [("landlist", land), *ONE, *END], "car": [("carlist", car), ("karanawork", kar), *ONE, *END], "study": [("studylist", study), ("karanawork", kar), *ONE, *END],
      "naming": [("naminglist", naming), *ONE, *END], "hair": [("hairlist", hair), ("karanawork", kar), *ONE, *END]}
def judge(ev, c):
    out = []; tot = [0, 0]; bad = []
    for name, f in EV[ev]:
        r = f(c)
        for n in r:
            p = LST[name][n - 1][1]; tot[p < 0] += p
            if p < 0: bad.append((p, name, n))
        out.append([name, r])
    return out, tot, sorted(bad)
def rows(ev, res):   # numbers counted over all lists in order, as %reading does. The kit puts lists in the order of the book
    order = [n for n in LST if n in dict(res)]; k = 0; o = []
    for n in order: o += [k + i for i in dict(res)[n]]; k += len(LST[n])
    return order, sorted(o)
CASES = [  # name of the case, event, people, city, first day, number of days, extra
 ("engage", "engage", ["ila", "jatin"], "Nagpur", "2028-02-01", 75), ("wedding", "wedding", ["deepa", "farhan"], "Bhopal", "2028-04-14", 40), ("found", "found", ["lalit"], "Lucknow", "2028-01-16", 80), ("home", "home", ["seema"], "Jaipur", "2028-01-16", 120),
 ("travel1", "travel", ["zoya"], "Chennai", "2028-07-01", 50, "north"), ("travel2", "travel", ["hitesh"], "Delhi", "2028-09-20", 60, "west"), ("shop", "shop", ["komal"], "Chandigarh", "2028-08-01", 80), ("job", "job", ["ekta"], "Hyderabad", "2028-06-01", 60),
 ("loan", "loan", ["rakesh"], "Indore", "2028-03-01", 120), ("gold", "gold", ["pallavi"], "Delhi", "2028-10-01", 60), ("land", "land", ["tushar"], "Bhopal", "2028-05-01", 90), ("car", "car", ["uma"], "Mumbai", "2028-09-01", 90),
 ("study", "study", ["aditi"], "Kolkata", "2028-06-10", 60), ("naming", "naming", ["chetan"], "Mumbai", "2028-11-01", 45), ("hair", "hair", ["ojas"], "Ahmedabad", "2028-01-20", 100)]
SKIP = ("2028-04-27", "2028-05-05", "2028-01-31"); ECL = {str(x)[:10] for x in G.MU._eclipse_dates(G.datetime(2028, 1, 1), 366, G.TZ)}
def sunchange(d): x = G.moment(d["iso"], "00:01", d["place"])["pl"]["Sun"][0]; return int(x // 30) != int((x + 1.02) % 360 // 30)
def search(a):
    case, ev, who, city, first, n, *ex = a; C = []; d0 = date.fromisoformat(first); h = lambda s: int(s[:2]) * 60 + int(s[3:5]) + (1440 if s.endswith("+") else 0)
    from transits import combust_check
    for i in range(n):
        iso = (d0 + timedelta(i)).isoformat(); d = G.day(iso, city)
        if iso in SKIP or iso in ECL or d["adhika"] or (d["month"] == 6 and d["tithi"] > 15) or sunchange(d): continue
        cb = combust_check(G.datetime.fromisoformat(iso + "T12:00:00")); comb = [k for k in ("Jupiter", "Venus") if cb[k.lower() + "_combust"]]
        for L, a, b in d["lagna"]:
            m = (max(h(a), h(d["sunrise"]) + 20) + min(h(b), h(d["sunset"]) - 20)) // 2 // 5 * 5
            if min(h(b), h(d["sunset"])) - max(h(a), h(d["sunrise"])) < 60 or not 480 <= m <= 1080 or h(a) > m or h(b) < m: continue
            t = f"{m // 60:02d}:{m % 60:02d}"; c = ctx(iso, t, city, d, who); c["comb"] = comb; c["raw"] = {k: v[0] for k, v in G.moment(iso, t, city)["pl"].items()}
            if ex: c["dir"] = ex[0]
            # nothing may be close to a border, and the seven yogas with a first part are left out
            if c["Y"] in HARD and c["Y"] not in (17, 27) or any(0 <= m - h(x[1]) < 25 and x[1] != d["sunrise"] or 0 <= h(x[2]) - m < 25 for k in ("tithi", "nakshatra", "karana", "yoga", "sign") for x in d["seg"][k]) or min(abs(m - h(c["rk"][0])), abs(m - h(c["rk"][1]))) < 15: continue
            res, tot, bad = judge(ev, c); C.append((sum(tot), tot, bad, res, c))
    return C
def main():
    from multiprocessing import Pool
    rnd = random.Random(5); out = {}; seen = {}
    with Pool(4) as pool: found_ = pool.map(search, CASES, chunksize=1)
    for (case, ev, who, city, first, n, *ex), C in zip(CASES, found_):
        C.sort(key=lambda x: -x[0])
        clean = [x for x in C if not x[4]["rahu"] and not x[4]["comb"] and not (ev == "loan" and x[4]["wd"] != 2 and not dict(x[3])["loanlist"]) and not (ev == "shop" and x[4]["wd"] not in (1, 3, 4, 5)) and not any(p <= -3 for p, *_ in x[2])]
        if not clean: print(case, "HAS NO CLEAN DATE", C[0][0], [LST[a][b - 1][0] for p, a, b in C[0][2]]); continue
        w = clean[0]; got = [w]
        for low, high in ((3, 8), (7, 16)):
            z = [x for x in C if low <= w[0] - x[0] <= high and x[2] and x[2][0][0] <= -3 and all(abs((date.fromisoformat(x[4]["iso"]) - date.fromisoformat(g[4]["iso"])).days) > 1 for g in got) and all(x[4]["L"] != g[4]["L"] or x[4]["wd"] != g[4]["wd"] for g in got)]
            z = z or [x for x in C if low <= w[0] - x[0] <= high + 6 and x[4]["iso"] not in [g[4]["iso"] for g in got]]
            fault = lambda x: seen.get(x[2][0][1:], 0) + 3 * any(x[2][0][1:] == g[2][0][1:] for g in got if g[2]); rnd.shuffle(z); z.sort(key=fault); got.append(z[0]); seen[z[0][2][0][1:]] = seen.get(z[0][2][0][1:], 0) + 1
        got.sort(key=lambda x: x[4]["iso"]); c2 = []
        for s, tot, bad, res, c in got:
            order, r = rows(ev, res); c.pop("raw"); c2.append({**c, "sum": s, "tot": tot, "lists": order, "rows": r, "bad": [[p, a, b] for p, a, b in bad], "best": c["iso"] == w[4]["iso"]})
        out[case] = {"event": ev, "who": who, "city": city, "dir": ex[0] if ex else "", "c": c2}
        print(case, [(x["iso"], x["t"], x["sum"], x["best"], [LST[a][b - 1][0][:45] for p, a, b in x["bad"]][:4]) for x in c2])
    out = {"born": BORN, "cases": out}; json.dump(out, open(os.path.join(HERE, "../data/cases.json"), "w"), indent=0)
if __name__ == "__main__": main()
