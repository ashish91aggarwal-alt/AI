"""Ashtakoota (36 guna) matching, Mangal dosha check, basic synastry.
Tables: Muhurta Chintamani 6 tradition. Where published schemes differ
(Yoni, Vashya, Gana fine points) the variant used is labelled."""
from chart import SIGNS, SIGN_LORD, NAK_SPAN, PADA_SPAN, NAKSHATRAS, OWN, EXALT, MOOLA, navamsa_sign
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
            {"Elephant", "Monkey"}, {"Sheep", "Cow"}, {"Sheep", "Buffalo"}, {"Sheep", "Mongoose"},
            {"Cow", "Buffalo"}, {"Cow", "Deer"}, {"Cat", "Deer"},
            {"Cat", "Monkey"}, {"Monkey", "Mongoose"}]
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
    detail = dosha_cancellations(boy_moon, girl_moon, k)
    return {"kootas": k, "total_of_36": total,
            "dosha_detail": detail,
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
            "source": "popular practice", "status": "popular_not_classical",
            **_manglik_cancellations(chart, {"lagna": h_lagna, "moon": h_moon, "venus": h_ven})}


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
    out = {"ashtakoota": ak, "manglik_boy": m1, "manglik_girl": m2,
           "moon_ashtakavarga_check": moon_av_check,
           "manglik_summary": mang, "synastry": synastry(chart_boy, chart_girl)}
    out["manglik_match"] = manglik_match(m1, m2)
    out["porutham"] = porutham(mb, mg)
    out["chart_comparison"] = chart_comparison(chart_boy, chart_girl)
    out["dasha_check"] = dasha_check(chart_boy, chart_girl)
    out["verdict"] = verdict(out)
    return out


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


# ---------------------------------------------------------------------------
# Depth layer (Dec 2026). Every rule below carries the ref of the corpus entry
# it was taken from (rules/corpus/*.json, our own paraphrases). Rules that are
# common practice but NOT found in the corpus say ref None and label
# "popular tradition". Output wording never predicts separation or death:
# where a text speaks of such outcomes we only say the point "does not agree".
# ---------------------------------------------------------------------------
KPK = "Kalaprakasika 13"
_N = {n: i for i, n in enumerate(NAKSHATRAS)}


def _nk(*names):
    return {_N[n] for n in names}


def _sign_dist(frm: int, to: int) -> int:
    """1-based count from sign `frm` to sign `to`."""
    return (to - frm) % 12 + 1


def _star_count(frm: int, to: int) -> int:
    """1-based count from nakshatra `frm` to nakshatra `to` (1..27)."""
    return (to - frm) % 27 + 1


def _pada(lon: float) -> int:
    return int((lon % NAK_SPAN) // PADA_SPAN) + 1


def _mutual_nat_friends(a: str, b: str) -> bool:
    return a == b or (_rel(a, b) == 1 and _rel(b, a) == 1)


# Kalaprakasika 13 (Rasyadhipathi) friendship table for matching. "X: all but Y"
# lists read literally. Saturn's entry only names Jupiter as hostile; we read it
# as "all but Jupiter" (interpretation, flagged in output).
_ALL7 = {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"}
KPK_FRIENDS = {"Mars": {"Mercury", "Venus"}, "Venus": _ALL7 - {"Sun", "Moon", "Venus"},
               "Mercury": _ALL7 - {"Sun", "Mercury"}, "Moon": {"Mercury", "Jupiter"},
               "Sun": {"Jupiter"}, "Jupiter": _ALL7 - {"Mars", "Jupiter"},
               "Saturn": _ALL7 - {"Jupiter", "Saturn"}}
KPK_HOSTILE = {("Saturn", "Jupiter")}


def _kpk_lords_ok(a: str, b: str) -> bool:
    """Same lord or friends both ways in the Kalaprakasika table."""
    return a == b or (b in KPK_FRIENDS[a] and a in KPK_FRIENDS[b])


# Kalaprakasika 13 (Vasyam): sign -> signs vasya to it (0 = Aries)
KPK_VASYA = {0: {4, 7}, 1: {3, 4}, 2: {5}, 3: {7, 8}, 4: {6}, 5: {2, 11}, 6: {9},
             7: {5, 3}, 8: {11}, 9: {10, 0}, 10: {0}, 11: {9}}


def _vasya(a: int, b: int) -> bool:
    return b in KPK_VASYA[a] or a in KPK_VASYA[b]


# Kalaprakasika 13 (common janma nakshatra): when both share one birth star
SAME_STAR_GOOD = _nk("Rohini", "Ardra", "Magha", "Hasta", "Vishakha", "Shravana",
                     "Uttara Bhadrapada", "Revati")
SAME_STAR_NEUTRAL = _nk("Ashwini", "Krittika", "Mrigashira", "Punarvasu", "Pushya",
                        "Purva Phalguni", "Uttara Phalguni", "Chitra", "Anuradha",
                        "Purva Ashadha", "Uttara Ashadha")
SAME_STAR_AVOID = _nk("Bharani", "Ashlesha", "Swati", "Jyeshtha", "Mula", "Dhanishta",
                      "Shatabhisha", "Purva Bhadrapada")

# Kalaprakasika 13 (Rajju) groups and (Vedhai) pairs
RAJJU = {}
for _g, _names in (("Pada", ("Ashwini", "Ashlesha", "Magha", "Jyeshtha", "Mula", "Revati")),
                   ("Ooru", ("Bharani", "Pushya", "Purva Phalguni", "Anuradha", "Purva Ashadha",
                             "Uttara Bhadrapada")),
                   ("Nabhi", ("Krittika", "Punarvasu", "Uttara Phalguni", "Vishakha",
                              "Uttara Ashadha", "Purva Bhadrapada")),
                   ("Kantha", ("Rohini", "Ardra", "Hasta", "Swati", "Shravana", "Shatabhisha")),
                   ("Siro", ("Mrigashira", "Chitra", "Dhanishta"))):
    for _n in _names:
        RAJJU[_N[_n]] = _g
VEDHA = [_nk(a, b) for a, b in (
    ("Ashwini", "Jyeshtha"), ("Bharani", "Anuradha"), ("Krittika", "Vishakha"),
    ("Rohini", "Swati"), ("Ardra", "Shravana"), ("Punarvasu", "Uttara Ashadha"),
    ("Pushya", "Purva Ashadha"), ("Ashlesha", "Mula"), ("Magha", "Revati"),
    ("Purva Phalguni", "Uttara Bhadrapada"), ("Uttara Phalguni", "Purva Bhadrapada"),
    ("Hasta", "Shatabhisha"))] + [_nk("Mrigashira", "Chitra", "Dhanishta")]
# Kalaprakasika 13 (Yoni): hostile pairs (yoni table itself = YONI above, same as the text)
KPK_YONI_HOSTILE = [{"Monkey", "Sheep"}, {"Deer", "Elephant"}, {"Horse", "Buffalo"},
                    {"Cow", "Tiger"}, {"Rat", "Cat"}, {"Serpent", "Rat"},
                    {"Serpent", "Mongoose"}, {"Dog", "Deer"}]
# Kalaprakasika 13 (Rasi): 6/8 pairs exempted
KPK_68_EXEMPT = [{0, 5}, {8, 1}, {6, 11}, {10, 3}, {4, 9}, {2, 7}]
# Kalaprakasika 13 (star pairs)
KPK_PAIR_UNSUITED = [_nk(a, b) for a, b in (
    ("Krittika", "Ashlesha"), ("Ashlesha", "Swati"), ("Chitra", "Purva Ashadha"),
    ("Anuradha", "Dhanishta"), ("Dhanishta", "Bharani"), ("Shatabhisha", "Krittika"))]
KPK_PAIR_HAPPY = [_nk(a, b) for a, b in (
    ("Ardra", "Uttara Phalguni"), ("Purva Phalguni", "Anuradha"), ("Chitra", "Pushya"),
    ("Punarvasu", "Hasta"))]


# --------------------------- 1. dosha cancellations ---------------------------
def dosha_cancellations(boy_moon: float, girl_moon: float, k: dict = None) -> dict:
    """Nadi, Bhakoot and Gana dosha with the cancellations the corpus gives.

    Each dosha: present (bool), cancellations [{rule, ref, label, strength}],
    status 'none' | 'cancelled' | 'eased' | 'present'. strength 'full' means
    the text says the flaw may be ignored; 'partial' means it only lessens it
    or it is popular practice without a text in the corpus.
    Muhurta Chintamani prakarana 6 (Vivaha), the usual home of nadi
    exceptions, is NOT in the corpus (only prakaranas 3-5, 7-13), so the nadi
    exceptions here are either Kalaprakasika's same-star rules or popular."""
    if k is None:
        k = ashtakoota(boy_moon, girl_moon)["kootas"]
    bn, gn = int(boy_moon // NAK_SPAN), int(girl_moon // NAK_SPAN)
    bs, gs = int(boy_moon // 30), int(girl_moon // 30)
    bp, gp = _pada(boy_moon), _pada(girl_moon)
    lb, lg = SIGN_LORD[bs], SIGN_LORD[gs]
    opposite = _sign_dist(bs, gs) == 7
    kpk_lords = _kpk_lords_ok(lb, lg)
    out = {}

    def finish(present, cancels, extra=None):
        st = "none"
        if present:
            st = ("cancelled" if any(c["strength"] == "full" for c in cancels)
                  else "eased" if cancels else "present")
        d = {"present": present, "status": st, "cancellations": cancels if present else []}
        d.update(extra or {})
        return d

    # Nadi
    nc = []
    if k["nadi"] == 0:
        if bn == gn:
            if bn in SAME_STAR_GOOD:
                nc.append({"rule": f"same birth star {NAKSHATRAS[bn]}: listed as excellent for both",
                           "ref": f"{KPK} (common janma nakshatra)", "label": "text", "strength": "full"})
            elif bn in SAME_STAR_NEUTRAL:
                nc.append({"rule": f"same birth star {NAKSHATRAS[bn]}: listed as neutral (acceptable)",
                           "ref": f"{KPK} (common janma nakshatra)", "label": "text", "strength": "partial"})
            if bp != gp:
                nc.append({"rule": "same nakshatra, different pada", "ref": None,
                           "label": "popular tradition", "strength": "partial"})
            if bs != gs:
                nc.append({"rule": "same nakshatra, different Moon sign", "ref": None,
                           "label": "popular tradition", "strength": "partial"})
        elif bs == gs:
            nc.append({"rule": "same Moon sign, different nakshatra", "ref": None,
                       "label": "popular tradition", "strength": "partial"})
    nadi_extra = {"support_for_dosha": "Prasna Marga 21.50 (three rows of nine stars; same row to be avoided)"}
    if bn == gn and bn in SAME_STAR_AVOID:
        nadi_extra["same_star_note"] = f"{KPK}: shared birth star {NAKSHATRAS[bn]} is on the 'avoid' list"
    out["nadi"] = finish(k["nadi"] == 0, nc, nadi_extra)

    # Bhakoot (2/12, 5/9, 6/8). d = groom's sign counted from bride's
    d = _sign_dist(gs, bs)
    bc = []
    if k["bhakoot"] == 0:
        if lb == lg or _mutual_nat_friends(lb, lg):
            if d in (2, 12, 5, 9):
                bc.append({"rule": "Moon-sign lords same or friends (2/12 or trine)",
                           "ref": "Agni Purana 121.3", "label": "text", "strength": "full"})
            bc.append({"rule": "Moon-sign lords same (or friendly): flaw removed",
                       "ref": "Prasna Marga 21.10", "label": "text",
                       "strength": "full" if lb == lg else "partial"})
        if _vasya(bs, gs):
            bc.append({"rule": "one Moon sign is vasya to the other: flaw removed",
                       "ref": "Prasna Marga 21.10 (vasya table from Kalaprakasika 13)",
                       "label": "text", "strength": "full"})
        if kpk_lords:
            bc.append({"rule": "Moon-sign lords same or friends (Kalaprakasika table): rasi flaw may be ignored",
                       "ref": f"{KPK} (exception)", "label": "text", "strength": "full"})
        if d == 2 and bs % 2 == 1:
            bc.append({"rule": "groom 2nd from bride in an even sign: counted good",
                       "ref": f"{KPK} (Rasi)", "label": "text (reading of 'that sign' = groom's sign)",
                       "strength": "full"})
        if d in (6, 8) and {bs, gs} in KPK_68_EXEMPT:
            bc.append({"rule": "6/8 sign pair on the exempt list",
                       "ref": f"{KPK} (Rasi)", "label": "text", "strength": "full"})
        if d in (12, 9, 8):
            bc.append({"rule": f"groom's Moon {d}th from bride's: this direction is counted favourable",
                       "ref": f"{KPK} (Rasi)", "label": "text (direction rule)", "strength": "partial"})
    out["bhakoot"] = finish(k["bhakoot"] == 0, bc, {"groom_from_bride": d})

    # Gana (dosha when the koota scores 0 or 1, i.e. a Rakshasa clash)
    gc = []
    gana_bad = k["gana"] <= 1
    if gana_bad:
        if _star_count(bn, gn) > 14:
            gc.append({"rule": "bride's star beyond the 14th from the groom's: Rakshasa flaw lessens",
                       "ref": f"{KPK} (Ganam)", "label": "text", "strength": "partial"})
        if kpk_lords or opposite:
            gc.append({"rule": "Moon-sign lords same or friends, or Moon signs opposite: gana flaw may be ignored",
                       "ref": f"{KPK} (exception)", "label": "text", "strength": "full"})
        if k["graha_maitri"] >= 4:
            gc.append({"rule": "graha maitri 4 or 5 offsets gana", "ref": None,
                       "label": "popular tradition", "strength": "partial"})
    out["gana"] = finish(gana_bad, gc)
    out["friendship_note"] = ("Kalaprakasika's own friend table is used for its rules; Saturn's entry "
                              "read as 'all but Jupiter' (interpretation)")
    return out


# ------------------------------- 2. manglik ----------------------------------
_MOVABLE = {0, 3, 6, 9}
# KP Reader 4 (Mitigation of Mars): house -> signs where Mars gives no dosha
_HOUSE_SIGN_EXC = {2: {0, 7, 2, 5}, 4: {6, 1, 0, 7}, 7: {0, 3, 7, 9},
                   8: {8, 11, 3, 9}, 12: {2, 5, 1, 6}}
_KENDRA = {1, 4, 7, 10}


def _aspects(planet: str, from_sign: int, to_sign: int) -> bool:
    d = _sign_dist(from_sign, to_sign)
    extra = {"Mars": {4, 8}, "Jupiter": {5, 9}, "Saturn": {3, 10}}.get(planet, set())
    return d == 7 or d in extra


def _manglik_cancellations(chart: dict, frames: dict) -> dict:
    """Traditional cancellations of Mangal dosha, all labelled popular tradition
    (the dosha itself is popular, not a BPHS rule). Refs point to the corpus
    entry; ref None = common practice not found in the corpus."""
    P = {p["name"]: p for p in chart["planets"]}
    S = {n: int(p["longitude"] // 30) for n, p in P.items()}
    ms = S["Mars"]
    lag = SIGNS.index(chart["lagna"]["sign"])
    bad = {1, 2, 4, 7, 8, 12}
    frames_bad = {f: h for f, h in frames.items() if h in bad}
    cancels, frame_ok = [], set()
    T = "popular tradition"
    for f, h in frames_bad.items():
        if h in (4, 7) and ms in {0, 7, 9, 3}:
            frame_ok.add(f)
            cancels.append({"rule": f"Mars in {SIGNS[ms]} in the {h}th from {f}", "frame": f,
                            "ref": "KP Reader 4, Mitigation of Mars", "label": T, "strength": "full"})
        elif ms in _HOUSE_SIGN_EXC.get(h, set()):
            frame_ok.add(f)
            cancels.append({"rule": f"Mars in {SIGNS[ms]} in the {h}th from {f} (sign-house exception)",
                            "frame": f, "ref": "KP Reader 4, Mitigation of Mars", "label": T,
                            "strength": "full"})
    glob = []
    if ms in _MOVABLE:
        glob.append(("Mars in a movable sign", "KP Reader 4, Mitigation of Mars", "full"))
    if ms in (4, 3) or ms in OWN["Mars"] or ms == EXALT["Mars"]:
        glob.append((f"Mars in {SIGNS[ms]} (Leo, Cancer, own or exalted)",
                     "KP Reader 4, Mitigation of Mars", "full"))
    elif SIGN_LORD[ms] in NAT_FRIENDS["Mars"][0]:
        glob.append((f"Mars in a friend's sign ({SIGNS[ms]})", "KP Reader 4, Mitigation of Mars", "full"))
    if S["Jupiter"] == ms or _aspects("Jupiter", S["Jupiter"], ms):
        glob.append(("Jupiter joins or aspects Mars", "KP Reader 4, Mitigation of Mars", "full"))
    if S["Mercury"] == ms or _aspects("Mercury", S["Mercury"], ms):
        glob.append(("Mercury joins or aspects Mars", "KP Reader 4, Mitigation of Mars", "full"))
    if S["Moon"] == ms:
        glob.append(("Moon with Mars", "KP Reader 4, Mitigation of Mars", "full"))
    if any(S[x] == ms for x in ("Saturn", "Rahu", "Ketu")) or _aspects("Saturn", S["Saturn"], ms):
        glob.append(("Saturn, Rahu or Ketu with Mars, or Saturn's aspect (only some authors)",
                     "KP Reader 4, Mitigation of Mars", "partial"))
    for g in ("Jupiter", "Venus"):
        hl, hm = _sign_dist(lag, S[g]), _sign_dist(S["Moon"], S[g])
        if hl in _KENDRA or hm in _KENDRA:
            glob.append((f"{g} in a kendra from lagna or Moon", None, "partial"))
    for rule, ref, st in glob:
        cancels.append({"rule": rule, "frame": "all", "ref": ref, "label": T, "strength": st})
    if not frames_bad:
        status, text = "no_dosha", "No Mangal dosha by the popular rule."
    elif any(c["strength"] == "full" and c["frame"] == "all" for c in cancels) or set(frames_bad) <= frame_ok:
        status = "cancelled"
        text = "Mangal dosha by the popular rule, but cancelled by a traditional exception."
    elif cancels:
        status = "partly_cancelled"
        text = "Mangal dosha by the popular rule, partly eased by traditional exceptions."
    else:
        status, text = "present", "Mangal dosha by the popular rule, no traditional exception applies."
    # KP Reader 4 (Mars and marriage): counted from Venus strongest, Moon next, lagna weakest
    w = {"venus": 3, "moon": 2, "lagna": 1}
    live = [f for f in frames_bad if f not in frame_ok]
    return {"manglik_status": status, "manglik_status_text": text,
            "manglik_cancellations": [c for c in cancels if c["frame"] in frames_bad or c["frame"] == "all"]
            if frames_bad else [],
            "manglik_weight": sum(w[f] for f in live) if status in ("present", "partly_cancelled") else 0,
            "manglik_weight_ref": "KP Reader 4, Mars and marriage (Venus > Moon > lagna)",
            "manglik_label": "popular tradition"}


def manglik_match(m1: dict, m2: dict) -> dict:
    """One clear status for the pair. KP Reader 4 (Matching with Mars dosha):
    match within the same group (unmitigated / mitigated / none)."""
    grp = {"present": "unmitigated", "partly_cancelled": "mitigated",
           "cancelled": "mitigated", "no_dosha": "none"}
    g1, g2 = grp[m1["manglik_status"]], grp[m2["manglik_status"]]
    refs = ["KP Reader 4, Matching with Mars dosha"]
    if m1["manglik"] and m2["manglik"]:
        status, text = "balanced", "Both have Mangal dosha by the popular rule, which tradition treats as balancing."
        refs.append("BPHS 80.48-49 (same yoga in both partners ceases)")
    elif g1 == g2:
        status, text = "fine", ("Neither has Mangal dosha." if g1 == "none"
                                else "Both are in the same Mangal group.")
    elif "unmitigated" in (g1, g2):
        status, text = "needs a careful look", "One side has Mangal dosha with no traditional exception."
    else:
        status, text = "mostly fine", "One side has Mangal dosha, but it is cancelled or eased by tradition."
    return {"status": status, "text": text, "groups": {"boy": g1, "girl": g2},
            "refs": refs, "label": "popular tradition",
            "gender_note": "Some authors (KP Reader 4) say Mars in 2 or 7 does not harm in a woman's chart and "
                           "in 1, 4 or 8 not in a man's; not applied to the status."}


# ------------------------------ 3. porutham ----------------------------------
def porutham(boy_moon: float, girl_moon: float) -> dict:
    """South Indian ten agreements (dasa porutham), Kalaprakasika 13.
    Counts run from the bride's star/sign to the groom's. Each point:
    'agree' | 'middling' | 'disagree'. Rajju and Vedha are the key points;
    flaws of Rajju, Vedha, Gana and Rasi are marked cancelled when the
    Kalaprakasika exception applies (Moon-sign lords same or friends, or Moon
    signs opposite). At least five points should agree (Kalaprakasika 13)."""
    bn, gn = int(boy_moon // NAK_SPAN), int(girl_moon // NAK_SPAN)
    bs, gs = int(boy_moon // 30), int(girl_moon // 30)
    bp = _pada(boy_moon)
    n = _star_count(gn, bn)          # groom's star from bride's, 1..27
    lb, lg = SIGN_LORD[bs], SIGN_LORD[gs]
    exc = _kpk_lords_ok(lb, lg) or _sign_dist(gs, bs) == 7
    P = {}

    def put(name, status, why, ref=f"{KPK}"):
        P[name] = {"status": status, "why": why, "ref": ref}

    # Dina
    pair = {bn, gn}
    rnd, pos = (n - 1) // 9, (n - 1) % 9 + 1
    if n == 1:
        st = ("agree" if bn in SAME_STAR_GOOD else "middling" if bn in SAME_STAR_NEUTRAL else "disagree")
        put("dina", st, f"same birth star ({NAKSHATRAS[bn]})", f"{KPK} (common janma nakshatra)")
    elif n == 27:
        put("dina", "middling" if bs == gs else "disagree",
            "groom's star 27th from bride's" + (" (same sign: smaller flaw)" if bs == gs else ""), f"{KPK} (Dinam)")
    elif n == 22:
        put("dina", "disagree", "22nd star (Vadha-Vainasika)", f"{KPK} (Dinam)")
    elif rnd == 0 and pos in (3, 5, 7):
        if pos == 7 and pair in KPK_PAIR_HAPPY:
            put("dina", "agree", "7th star, but a listed happy pair overrides", f"{KPK} (star pairs)")
        else:
            put("dina", "disagree", f"groom's star {n}th from bride's", f"{KPK} (Dinam)")
    elif rnd == 1 and (pos, bp) in ((3, 1), (5, 4), (7, 3)):
        put("dina", "disagree", f"second round, {n}th star in the barred quarter", f"{KPK} (Dinam)")
    else:
        put("dina", "agree", f"groom's star {n}th from bride's", f"{KPK} (Dinam); KP Reader 4, Dina porutham")
    # Gana
    gb, gg = GANA[bn], GANA[gn]
    if gb == gg:
        put("gana", "agree", f"both {gb}", f"{KPK} (Ganam)")
    elif {gb, gg} == {"Deva", "Manushya"}:
        put("gana", "middling", "Deva with Manushya", f"{KPK} (Ganam)")
    else:
        eased = _star_count(bn, gn) > 14
        put("gana", "middling" if eased else "disagree",
            f"{gb} with {gg}" + ("; bride's star beyond 14th from groom's eases it" if eased else ""),
            f"{KPK} (Ganam)")
    # Mahendra, Stree deergha
    put("mahendra", "agree" if n in (4, 7, 10, 13, 16, 19, 22, 25) else "disagree",
        f"groom's star {n}th from bride's", f"{KPK} (Mahendram)")
    put("stree_deergha", "agree" if n > 13 else "middling" if n > 7 else "disagree",
        f"groom's star {n}th from bride's (beyond 13th wanted; some accept beyond 7th)",
        f"{KPK} (Stree-deergham)")
    # Yoni
    yb, yg = YONI[bn], YONI[gn]
    put("yoni", "agree" if yb == yg else "disagree" if {yb, yg} in KPK_YONI_HOSTILE else "middling",
        f"{yb} and {yg}", f"{KPK} (Yoni)")
    # Rasi
    d = _sign_dist(gs, bs)
    if d in (1, 7, 8, 9, 10, 11, 12):
        put("rasi", "agree", f"groom's Moon {d} from bride's" + (" (same sign: not addressed, treated as agree)"
                                                                   if d == 1 else ""), f"{KPK} (Rasi)")
    elif d == 2 and bs % 2 == 1:
        put("rasi", "agree", "groom 2nd from bride, even sign (exception)", f"{KPK} (Rasi)")
    elif d == 6 and {bs, gs} in KPK_68_EXEMPT:
        put("rasi", "agree", "groom 6th from bride, exempt pair", f"{KPK} (Rasi)")
    else:
        put("rasi", "disagree", f"groom's Moon {d} from bride's", f"{KPK} (Rasi)")
    # Rasyadhipati
    if (lb, lg) in KPK_HOSTILE or (lg, lb) in KPK_HOSTILE:
        st = "disagree"
    elif _kpk_lords_ok(lb, lg):
        st = "agree"
    elif lg in KPK_FRIENDS[lb] or lb in KPK_FRIENDS[lg]:
        st = "middling"
    else:
        st = "disagree"
    put("rasyadhipati", st, f"lords {lb} and {lg}", f"{KPK} (Rasyadhipathi)")
    # Vasya
    put("vasya", "agree" if _vasya(bs, gs) else "disagree", f"{SIGNS[bs]} and {SIGNS[gs]}", f"{KPK} (Vasyam)")
    # Rajju (key)
    same_r = RAJJU[bn] == RAJJU[gn]
    put("rajju", "disagree" if same_r else "agree",
        f"both in {RAJJU[bn]} rajju" if same_r else f"{RAJJU[gn]} and {RAJJU[bn]} rajju", f"{KPK} (Rajju)")
    # Vedha (key)
    vedha = bn != gn and any(pair <= v for v in VEDHA)
    put("vedha", "disagree" if vedha else "agree",
        "the two stars are a vedha pair" if vedha else "no vedha", f"{KPK} (Vedhai); Prasna Marga 21.46")
    # Kalaprakasika exception for Rajju, Vedha, Gana, Rasi
    for key in ("rajju", "vedha", "gana", "rasi"):
        if P[key]["status"] == "disagree" and exc:
            P[key]["cancelled_by"] = f"{KPK} (exception): Moon-sign lords same or friends, or Moon signs opposite"
    if P["vedha"]["status"] == "disagree" and exc:
        P["vedha"]["counter_view"] = "Prasna Marga 21.46: vedha overrides other agreements"
    val = {"agree": 1.0, "middling": 0.5, "disagree": 0.0}
    score = sum(val[p["status"]] if "cancelled_by" not in p else 0.5 for p in P.values())
    notes = []
    if any(pair == x for x in KPK_PAIR_UNSUITED):
        notes.append(f"{KPK} (star pairs): this star pair is listed as unsuited")
    if pair in KPK_PAIR_HAPPY:
        notes.append(f"{KPK} (star pairs): this star pair is listed as a happy match")
    key_ok = {k_: P[k_]["status"] != "disagree" or "cancelled_by" in P[k_] for k_ in ("rajju", "vedha")}
    return {"points": P, "agreement_of_10": score, "minimum_met": score >= 5,
            "key_points_ok": key_ok, "main_five": ["dina", "gana", "yoni", "rasi", "rajju"],
            "notes": notes,
            "rules": f"{KPK}: ten points, at least five should agree; Dina and Rajju first. "
                     "KP Reader 4 (Defect in dasa porutham): star matching uses only the Moon, so it is a "
                     "partial view."}


# --------------------------- 4. chart comparison -----------------------------
_MALEFICS = {"Saturn", "Mars", "Rahu", "Ketu"}   # Sun closeness is covered by combustion
_BENEFICS = {"Jupiter", "Venus", "Mercury", "Moon"}


def _planet_condition(chart: dict, name: str) -> dict:
    P = {p["name"]: p for p in chart["planets"]}
    p = P[name]
    s = int(p["longitude"] // 30)
    good, bad = [], []
    dig = p.get("dignity", "")
    if dig in ("own", "exalted", "moolatrikona_sign"):
        good.append(f"{dig.replace('_sign', '')} sign")
    if dig == "debilitated":
        bad.append("debilitated")
    if p.get("combust"):
        bad.append("combust")
    if name in NAT_FRIENDS and SIGN_LORD[s] in NAT_FRIENDS[name][1]:
        bad.append(f"in an enemy's sign ({SIGNS[s]})")
    if p["house"] in (6, 8, 12) and dig not in ("own", "exalted", "moolatrikona_sign"):
        bad.append(f"in house {p['house']}")
    if p["house"] in (1, 4, 5, 7, 9, 10):
        good.append(f"in house {p['house']} (kendra/trikona)")
    with_mal = [q for q, x in P.items() if q in _MALEFICS and q != name and int(x["longitude"] // 30) == s]
    with_ben = [q for q, x in P.items() if q in _BENEFICS and q != name and int(x["longitude"] // 30) == s]
    if with_mal:
        bad.append("with " + ", ".join(with_mal))
    if with_ben:
        good.append("with " + ", ".join(with_ben))
    sc = len(good) - len(bad) - (1 if dig == "debilitated" else 0)   # debilitation counts double
    return {"planet": name, "sign": SIGNS[s], "house": p["house"], "good": good, "weak": bad,
            "condition": "strong" if sc >= 1 and not bad else "strained" if sc <= -1 else "mixed"}


def _one_chart(chart: dict) -> dict:
    lag = SIGNS.index(chart["lagna"]["sign"])
    l7 = SIGN_LORD[(lag + 6) % 12]
    c7 = _planet_condition(chart, l7)
    c7["role"] = "7th lord"
    ven, jup = _planet_condition(chart, "Venus"), _planet_condition(chart, "Jupiter")
    val = {"strong": 1.0, "mixed": 0.5, "strained": 0.0}
    score = (2 * val[c7["condition"]] + val[ven["condition"]] + val[jup["condition"]]) / 4
    return {"seventh_lord": c7, "venus": ven, "jupiter": jup, "score_0_1": round(score, 2),
            "refs": ["BPHS 18.1 (7th lord own/exalted: good)", "BPHS 18.2 (7th lord in 6/8/12: weak)",
                     "BPHS 18.3 (Venus with a malefic)", "BPHS 18.4-5 (strong 7th lord; debilitated, "
                     "combust or enemy sign weak)"]}


def _cross_checks(husband: dict, wife: dict) -> list:
    """Prasna Marga 20.47-48: wife's Moon sign against the husband's chart."""
    Ph = {p["name"]: p for p in husband["planets"]}
    lag = SIGNS.index(husband["lagna"]["sign"])
    wm = int(next(p for p in wife["planets"] if p["name"] == "Moon")["longitude"] // 30)
    l7 = SIGN_LORD[(lag + 6) % 12]
    l7s = int(Ph[l7]["longitude"] // 30)
    base = {l7s: "the sign of husband's 7th lord", navamsa_sign(Ph[l7]["longitude"]): "the 7th lord's navamsa",
            int(Ph["Venus"]["longitude"] // 30): "Venus's sign", navamsa_sign(Ph["Venus"]["longitude"]): "Venus's navamsa"}
    if l7 in EXALT:
        base.setdefault(EXALT[l7], "7th lord's exaltation sign")
        base.setdefault((EXALT[l7] + 6) % 12, "7th lord's debilitation sign")
    hits = []
    for s_, why in base.items():
        if wm == s_:
            hits.append({"hit": why, "ref": "Prasna Marga 20.47"})
        elif _sign_dist(s_, wm) in (5, 9):
            hits.append({"hit": f"5th/9th from {why}", "ref": "Prasna Marga 20.47"})
    ll = SIGN_LORD[lag]
    if wm == int(Ph[ll]["longitude"] // 30):
        hits.append({"hit": "the sign of husband's lagna lord", "ref": "Prasna Marga 20.48"})
    return hits


def _d9(chart: dict) -> int:
    n = chart["lagna"].get("navamsa")
    return SIGNS.index(n) if n else navamsa_sign(chart["lagna"]["longitude"])


def chart_comparison(chart_boy: dict, chart_girl: dict) -> dict:
    """Beyond the Moon: 7th lord, Venus and Jupiter in each chart (BPHS 18),
    the wife's Moon against the husband's chart (Prasna Marga 20.47-48) and
    D9 lagna relation (popular practice). KP Reader 4 (introduction) and
    Prasna Marga 17.2: judge each chart on its own first."""
    a, b = _one_chart(chart_boy), _one_chart(chart_girl)
    cross = _cross_checks(chart_boy, chart_girl)
    da, db = _d9(chart_boy), _d9(chart_girl)
    dist = _sign_dist(da, db)
    rel = ("harmonious" if dist in (1, 5, 7, 9, 3, 11) else "tense" if dist in (6, 8, 2, 12) else "neutral")
    la, lb_ = SIGN_LORD[da], SIGN_LORD[db]
    lords = "friends" if _mutual_nat_friends(la, lb_) else (
        "opposed" if _rel(la, lb_) == -1 or _rel(lb_, la) == -1 else "neutral")
    d9_score = {"harmonious": 1.0, "neutral": 0.5, "tense": 0.25}[rel]
    if lords == "friends" and rel != "harmonious":
        d9_score += 0.25
    elif lords == "opposed":
        d9_score *= 0.5
    d9 = {"boy_d9_lagna": SIGNS[da], "girl_d9_lagna": SIGNS[db], "distance": dist, "relation": rel,
          "lords": f"{la} and {lb_}: {lords}", "score_0_1": round(d9_score, 2),
          "label": "popular practice (no corpus rule)"}
    score = (a["score_0_1"] + b["score_0_1"]) / 2
    if cross:
        score = min(1.0, score + 0.1)
    return {"boy": a, "girl": b, "wife_moon_in_husband_chart": cross, "d9_lagna": d9,
            "score_0_1": round(score, 2)}


# ------------------------------ dasha check ----------------------------------
def _period_difficult(chart: dict, lord: str) -> list:
    lag = SIGNS.index(chart["lagna"]["sign"])
    owns = {h for h in range(1, 13) if SIGN_LORD[(lag + h - 1) % 12] == lord}
    P = {p["name"]: p for p in chart["planets"]}
    why = []
    if owns & {6, 8, 12} and not owns & {1, 5, 9}:
        why.append(f"{lord} rules house " + "/".join(str(h) for h in sorted(owns & {6, 8, 12})))
    if P[lord].get("dignity") == "debilitated":
        why.append(f"{lord} debilitated")
    if P[lord]["house"] in (8, 12):
        why.append(f"{lord} in house {P[lord]['house']}")
    return why


def dasha_check(chart_boy: dict, chart_girl: dict, on: str = None) -> dict:
    """TENTATIVE. Are both running a difficult Vimshottari period (maha or
    antar lord ruling 6/8/12 without 1/5/9, debilitated, or in 8/12) on the
    same date? The engine's timing tests did not beat chance (README), and
    KP Reader 4 (Dasa-sandhi) says coinciding periods are no reason to reject
    a match, so this is a note for timing patience, never a verdict."""
    from chart import current_dasha
    from datetime import date
    on = on or date.today().isoformat()
    res = {}
    for who, c in (("boy", chart_boy), ("girl", chart_girl)):
        if "vimshottari" not in c:
            res[who] = None
            continue
        chain = current_dasha(c["vimshottari"], on)[:2]
        why = [w for l in chain for w in _period_difficult(c, l)]
        res[who] = {"periods": chain, "difficult": bool(why), "why": why}
    both = bool(res.get("boy") and res.get("girl") and res["boy"]["difficult"] and res["girl"]["difficult"])
    return {"on": on, **res, "both_difficult_now": both,
            "text": ("Both are running demanding periods now; tradition would advise patience with timing."
                     if both else "No overlap of demanding periods found for this date."),
            "label": "tentative", "refs": ["KP Reader 4, Dasa-sandhi (coinciding periods not a reason to reject)"]}


# -------------------------------- verdict ------------------------------------
VERDICT_WEIGHTS = {"chart_condition": 30, "ashtakoota": 20, "porutham": 20, "manglik": 15,
                   "d9": 5, "moon_ashtakavarga": 5, "dasha": 5}


def verdict(m: dict) -> dict:
    """One summary for the pair, 0-100, from the parts of match().

    Weights (VERDICT_WEIGHTS, total 100):
      chart_condition 30 - 7th lord, Venus, Jupiter in each chart and the wife's
          Moon against the husband's chart. Largest because KP Reader 4
          (introduction) and Prasna Marga 17.2 both say to judge each chart
          first and call star matching a partial view.
      ashtakoota 20 - 36 guna total, scaled; nadi/bhakoot already inside it.
      porutham 20 - ten agreements of Kalaprakasika 13, scaled by agreement/10.
      manglik 15 - pair status: fine/balanced 1, mostly fine 0.75, needs a
          careful look 0.25 (popular tradition, so not higher).
      d9 5 - D9 lagna relation, popular practice only.
      moon_ashtakavarga 5 - BPHS 70 check already in match().
      dasha 5 - tentative; only takes points off when both run demanding
          periods together.
    Red flags (each caps the band): nadi, bhakoot or gana dosha not cancelled
    by a text rule (popular easing alone does not clear it); rajju or vedha flaw not cancelled; one-sided Mangal dosha
    with no exception. One red flag caps the band at "mixed"; two or more give
    "needs a careful look". Bands: 70+ "supportive", 50-69 "mixed", below 50
    "needs a careful look". The wording never predicts separation, illness or
    death; weak matches are only said to need a careful look by a consultant."""
    W = VERDICT_WEIGHTS
    ak, po, mm = m["ashtakoota"], m["porutham"], m["manglik_match"]
    cc, dc = m["chart_comparison"], m["dasha_check"]
    parts = {
        "chart_condition": cc["score_0_1"],
        "ashtakoota": ak["total_of_36"] / 36,
        "porutham": po["agreement_of_10"] / 10,
        "manglik": {"fine": 1.0, "balanced": 1.0, "mostly fine": 0.75,
                    "needs a careful look": 0.25}[mm["status"]],
        "d9": cc["d9_lagna"]["score_0_1"],
        "moon_ashtakavarga": 1.0 if m["moon_ashtakavarga_check"]["good"] else 0.4,
        "dasha": 0.0 if dc["both_difficult_now"] else 1.0,
    }
    score = round(sum(W[k_] * v for k_, v in parts.items()), 1)
    flags = []
    for dname, d in ak["dosha_detail"].items():
        if isinstance(d, dict) and d.get("status") in ("present", "eased"):
            flags.append(f"{dname} dosha not cancelled by a text rule")
    for key in ("rajju", "vedha"):
        if not po["key_points_ok"][key]:
            flags.append(f"{key} does not agree (key point)")
    if mm["status"] == "needs a careful look":
        flags.append("one-sided Mangal dosha (popular tradition)")
    band = "supportive" if score >= 70 else "mixed" if score >= 50 else "needs a careful look"
    order = ["supportive", "mixed", "needs a careful look"]
    if len(flags) >= 2:
        band = "needs a careful look"
    elif flags and order.index(band) < 1:
        band = "mixed"
    text = {"supportive": "The traditional checks mostly support this match.",
            "mixed": "Some traditional checks agree and some do not; worth discussing with a consultant.",
            "needs a careful look": "This match needs a careful look: several traditional checks do not agree."}[band]
    return {"score_of_100": score, "band": band, "text": text, "red_flags": flags,
            "parts_0_1": {k_: round(v, 2) for k_, v in parts.items()}, "weights": dict(W),
            "note": "Tradition-based guide, not a prediction. Both people's choices matter more than any score."}
