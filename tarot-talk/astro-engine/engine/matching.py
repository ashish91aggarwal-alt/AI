"""Ashtakoota (36 guna) matching, Mangal dosha check, basic synastry.
Tables: Muhurta Chintamani 6 tradition. Where published schemes differ
(Yoni, Vashya, Gana fine points) the variant used is labelled."""
from chart import SIGNS, SIGN_LORD, NAK_SPAN
from strength import NAT_FRIENDS

NADI = {}
for i in range(27):
    NADI[i] = ["Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi"][i % 6]
GANA = dict(zip(range(27), [
    "Deva", "Manushya", "Rakshasa", "Manushya", "Deva", "Manushya", "Deva", "Deva", "Rakshasa",
    "Rakshasa", "Manushya", "Manushya", "Deva", "Rakshasa", "Deva", "Rakshasa", "Deva", "Rakshasa",
    "Rakshasa", "Manushya", "Manushya", "Deva", "Rakshasa", "Rakshasa", "Manushya", "Manushya", "Deva"]))
YONI = dict(zip(range(27), [
    "Horse", "Elephant", "Sheep", "Serpent", "Serpent", "Dog", "Cat", "Sheep", "Cat",
    "Rat", "Rat", "Cow", "Buffalo", "Tiger", "Buffalo", "Tiger", "Deer", "Deer",
    "Dog", "Monkey", "Mongoose", "Monkey", "Lion", "Horse", "Lion", "Cow", "Elephant"]))
SWORN = [{"Cow", "Tiger"}, {"Elephant", "Lion"}, {"Horse", "Buffalo"}, {"Dog", "Deer"},
         {"Cat", "Rat"}, {"Serpent", "Mongoose"}, {"Sheep", "Monkey"}]
UNFRIENDLY = {"Horse": {"Cow", "Tiger", "Lion"}, "Elephant": {"Tiger"},
              "Sheep": {"Dog", "Rat", "Tiger", "Lion"}, "Serpent": {"Cat", "Rat", "Cow", "Buffalo"},
              "Dog": {"Sheep", "Rat", "Tiger", "Mongoose", "Lion"},
              "Cat": {"Serpent", "Tiger", "Mongoose", "Lion"},
              "Rat": {"Sheep", "Serpent", "Dog", "Mongoose"}, "Cow": {"Horse", "Serpent", "Lion"},
              "Buffalo": {"Serpent", "Tiger", "Lion"},
              "Tiger": {"Horse", "Elephant", "Sheep", "Dog", "Cat", "Buffalo", "Deer", "Monkey", "Lion"},
              "Deer": {"Horse", "Tiger", "Lion"}, "Monkey": {"Tiger"}, "Mongoose": {"Dog", "Rat"},
              "Lion": {"Horse", "Sheep", "Dog", "Cat", "Cow", "Tiger", "Deer"}}
FRIENDLY = [{"Horse", "Serpent"}, {"Horse", "Deer"}, {"Horse", "Monkey"},
            {"Elephant", "Sheep"}, {"Elephant", "Serpent"}, {"Elephant", "Buffalo"},
            {"Elephant", "Monkey"}, {"Sheep", "Cow"}, {"Sheep", "Buffalo"}, {"Sheep", "Mongoose"}]
VARNA = {3: 4, 7: 4, 11: 4, 0: 3, 4: 3, 8: 3, 1: 2, 5: 2, 9: 2, 2: 1, 6: 1, 10: 1}


def vashya_group(lon):
    s, d = int(lon // 30), lon % 30
    if s in (0, 1) or (s == 8 and d >= 15) or (s == 9 and d < 15):
        return "Chatushpada"
    if s in (2, 5, 6, 10) or (s == 8 and d < 15):
        return "Manava"
    if s in (3, 11) or (s == 9 and d >= 15):
        return "Jalachara"
    return "Vanachara" if s == 4 else "Keeta"


def _rel(a, b):
    if a == b:
        return 1
    fr, en = NAT_FRIENDS[a]
    return 1 if b in fr else (-1 if b in en else 0)


def ashtakoota(boy_moon: float, girl_moon: float) -> dict:
    bn, gn = int(boy_moon // NAK_SPAN), int(girl_moon // NAK_SPAN)
    bs, gs = int(boy_moon // 30), int(girl_moon // 30)
    k = {}
    k["varna"] = 1.0 if VARNA[bs] >= VARNA[gs] else 0.0
    vb, vg = vashya_group(boy_moon), vashya_group(girl_moon)
    k["vashya"] = 2.0 if vb == vg else (0.0 if {vb, vg} == {"Manava", "Vanachara"} else 1.0)
    def tara_ok(a, b):
        return ((b - a) % 27 % 9 + 1) not in (3, 5, 7)
    k["tara"] = 1.5 * tara_ok(gn, bn) + 1.5 * tara_ok(bn, gn)
    yb, yg = YONI[bn], YONI[gn]
    if yb == yg:
        k["yoni"] = 4.0
    elif {yb, yg} in SWORN:
        k["yoni"] = 0.0
    elif {yb, yg} in FRIENDLY:
        k["yoni"] = 3.0
    elif yg in UNFRIENDLY.get(yb, set()) or yb in UNFRIENDLY.get(yg, set()):
        k["yoni"] = 1.0
    else:
        k["yoni"] = 2.0
    lb, lg = SIGN_LORD[bs], SIGN_LORD[gs]
    r1, r2 = _rel(lb, lg), _rel(lg, lb)
    k["graha_maitri"] = {(1, 1): 5, (1, 0): 4, (0, 1): 4, (0, 0): 3, (1, -1): 1, (-1, 1): 1,
                         (0, -1): 0.5, (-1, 0): 0.5, (-1, -1): 0}[(r1, r2)]
    gb, gg = GANA[bn], GANA[gn]
    k["gana"] = 6.0 if gb == gg else {frozenset({"Deva", "Manushya"}): 5.0,
                                      frozenset({"Deva", "Rakshasa"}): 1.0,
                                      frozenset({"Manushya", "Rakshasa"}): 0.0}[frozenset({gb, gg})]
    dist = (gs - bs) % 12 + 1
    k["bhakoot"] = 0.0 if dist in (2, 12, 5, 9, 6, 8) else 7.0
    k["nadi"] = 0.0 if NADI[bn] == NADI[gn] else 8.0
    total = sum(k.values())
    doshas, cancels = [], []
    if k["nadi"] == 0:
        doshas.append("Nadi dosha")
        if bs == gs and bn != gn:
            cancels.append("Nadi: same sign, different nakshatra (common cancellation)")
        if bn == gn and bs != gs:
            cancels.append("Nadi: same nakshatra, different sign (common cancellation)")
    if k["bhakoot"] == 0:
        doshas.append("Bhakoot dosha")
        if lb == lg or _rel(lb, lg) == 1 and _rel(lg, lb) == 1:
            cancels.append("Bhakoot: sign lords same or friends (common cancellation)")
    return {"kootas": k, "total_of_36": total,
            "reading": ("excellent" if total >= 28 else "good" if total >= 18 else "weak"),
            "boy": {"nakshatra_index": bn + 1, "nadi": NADI[bn], "gana": gb, "yoni": yb},
            "girl": {"nakshatra_index": gn + 1, "nadi": NADI[gn], "gana": gg, "yoni": yg},
            "doshas": doshas, "cancellations": cancels,
            "note": "18+ is the usual minimum; the full charts matter more than the score",
            "source": "Muhurta Chintamani 6 tradition",
            "status": "yoni/vashya/gana fine points: one published variant"}


def manglik(chart: dict) -> dict:
    P = {p["name"]: p for p in chart["planets"]}
    mars = P["Mars"]
    h_lagna = mars["house"]
    moon_s = int(P["Moon"]["longitude"] // 30)
    h_moon = (int(mars["longitude"] // 30) - moon_s) % 12 + 1
    ven_s = int(P["Venus"]["longitude"] // 30)
    h_ven = (int(mars["longitude"] // 30) - ven_s) % 12 + 1
    bad = {1, 2, 4, 7, 8, 12}
    return {"from_lagna": h_lagna in bad, "from_moon": h_moon in bad,
            "from_venus": h_ven in bad,
            "manglik": h_lagna in bad or h_moon in bad or h_ven in bad,
            "strength_of_manglik": sum([h_lagna in bad, h_moon in bad, h_ven in bad]),
            "mars_in_own_or_exalted": mars["dignity"] in ("own", "exalted", "moolatrikona_sign"),
            "source": "popular practice", "status": "popular_not_classical"}


def match(chart_boy: dict, chart_girl: dict) -> dict:
    mb = next(p for p in chart_boy["planets"] if p["name"] == "Moon")["longitude"]
    mg = next(p for p in chart_girl["planets"] if p["name"] == "Moon")["longitude"]
    ak = ashtakoota(mb, mg)
    m1, m2 = manglik(chart_boy), manglik(chart_girl)
    mang = ("both manglik - balanced (common view)" if m1["manglik"] and m2["manglik"]
            else "one side manglik - check cancellations with consultant"
            if m1["manglik"] or m2["manglik"] else "no manglik issue")
    from strength import ashtakavarga
    def moon_av(c):
        so = {p["name"]: int(p["longitude"] // 30) for p in c["planets"]}
        so["Lagna"] = SIGNS.index(c["lagna"]["sign"])
        return ashtakavarga(so)["bav"]["Moon"], so["Moon"]
    ab, mbs = moon_av(chart_boy)
    ag, mgs = moon_av(chart_girl)
    moon_av_check = {"girl_moon_in_boy_moonAV": ab[mgs], "boy_moon_in_girl_moonAV": ag[mbs],
                     "good": ab[mgs] >= 4 and ag[mbs] >= 4,
                     "source": "BPHS 70 (Moon Ashtakavarga)", "tier": "A"}
    return {"ashtakoota": ak, "manglik_boy": m1, "manglik_girl": m2,
            "moon_ashtakavarga_check": moon_av_check,
            "manglik_summary": mang, "synastry": synastry(chart_boy, chart_girl)}


def synastry(a: dict, b: dict) -> list:
    """Cross-chart links: same sign (conjunction) or 7th (opposition)."""
    A = {p["name"]: int(p["longitude"] // 30) for p in a["planets"]}
    B = {p["name"]: int(p["longitude"] // 30) for p in b["planets"]}
    A["Lagna"], B["Lagna"] = SIGNS.index(a["lagna"]["sign"]), SIGNS.index(b["lagna"]["sign"])
    keys = ["Lagna", "Moon", "Venus", "Mars", "Sun", "Jupiter", "Saturn"]
    out = []
    for x in keys:
        for y in keys:
            d = (B[y] - A[x]) % 12 + 1
            if d in (1, 7):
                out.append({"a": x, "b": y, "link": "same sign" if d == 1 else "opposite"})
    # adopted from teacher notes (with source weight)
    Ar = {p["name"]: int(p["longitude"] // 30) for p in a["planets"]}
    Br = {p["name"]: int(p["longitude"] // 30) for p in b["planets"]}
    for v, m_, who in ((Ar, Br, "A-Venus/B-Mars"), (Br, Ar, "B-Venus/A-Mars")):
        if v["Venus"] == m_["Mars"]:
            out.append({"a": "Venus", "b": "Mars", "link": f"attraction ({who})", "tier": "B"})
        if v["Venus"] == m_["Rahu"]:
            out.append({"a": "Venus", "b": "Rahu", "link": "friction risk", "tier": "C"})
    from chart import SIGN_LORD as SL
    la, lb = SIGNS.index(a["lagna"]["sign"]), SIGNS.index(b["lagna"]["sign"])
    if (la + 6) % 12 == lb or (lb + 6) % 12 == la:
        out.append({"a": "Lagna", "b": "7th", "link": "one's 7th sign is the other's lagna", "tier": "C"})
    # house overlays: where each person's key planets fall in the other's chart
    for who, X, Y, ly in (("B in A", B, A, la), ("A in B", A, B, lb)):
        for p in ("Moon", "Venus", "Jupiter", "Saturn", "Mars"):
            h = (X[p] - ly) % 12 + 1
            if h in (1, 5, 7, 9, 11) and p in ("Moon", "Venus", "Jupiter"):
                out.append({"a": p, "b": f"house {h}", "link": f"{who}: {p} supports house {h}", "tier": "C"})
            if h in (1, 7, 8) and p in ("Saturn", "Mars"):
                out.append({"a": p, "b": f"house {h}", "link": f"{who}: {p} presses house {h}; needs patience", "tier": "C"})
    # lagna lords' friendship (naisargika)
    FR = {"Sun": {"Moon", "Mars", "Jupiter"}, "Moon": {"Sun", "Mercury"}, "Mars": {"Sun", "Moon", "Jupiter"}, "Mercury": {"Sun", "Venus"},
          "Jupiter": {"Sun", "Moon", "Mars"}, "Venus": {"Mercury", "Saturn"}, "Saturn": {"Mercury", "Venus"}}
    a1, b1 = SL[la], SL[lb]
    rel = "friends" if (b1 in FR[a1] and a1 in FR[b1]) or a1 == b1 else "one-sided" if (b1 in FR[a1] or a1 in FR[b1]) else "neutral or opposed"
    out.append({"a": f"lagna lord {a1}", "b": f"lagna lord {b1}", "link": f"temperaments: {rel}", "tier": "C"})
    return out
