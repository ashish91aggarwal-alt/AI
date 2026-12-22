"""Depth checks for engine/matching.py: dosha cancellations, manglik
exceptions, porutham, chart comparison, dasha check, verdict.
All charts are fictional, built by hand from chosen longitudes."""
import os, sys, json, random
from datetime import datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import (SIGNS, SIGN_LORD, NAK_SPAN, PADA_SPAN, PLANETS, dignity, navamsa_sign,
                   nakshatra_info, vimshottari, BirthData, vedic_chart)
import matching as M

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

SIGN = {s: i for i, s in enumerate(SIGNS)}
NAK = {n: i for i, n in enumerate(M.NAKSHATRAS)}


def star(name, pada=1):
    """longitude in the middle of a pada of a nakshatra"""
    return NAK[name] * NAK_SPAN + (pada - 1) * PADA_SPAN + PADA_SPAN / 2


def at(sign, deg=15.0):
    return SIGN[sign] * 30 + deg


def make_chart(lagna, lons, born=datetime(1995, 3, 10, 6, 0), combust=()):
    """Fictional chart. lagna: sign name; lons: planet -> longitude. Missing
    planets get harmless defaults; Ketu is always opposite Rahu."""
    default = {"Sun": at("Leo", 2), "Moon": at("Taurus"), "Mars": at("Leo", 20), "Mercury": at("Virgo", 5),
               "Jupiter": at("Sagittarius", 3), "Venus": at("Libra", 8), "Saturn": at("Aquarius", 9),
               "Rahu": at("Gemini", 11)}
    L = {**default, **lons}
    L["Ketu"] = (L["Rahu"] + 180) % 360
    asc = SIGN[lagna]
    def body(name, lon):
        s = int(lon // 30)
        d = {"name": name, "longitude": lon, "sign": SIGNS[s], "house": (s - asc) % 12 + 1,
             "navamsa": SIGNS[navamsa_sign(lon)], **nakshatra_info(lon)}
        if name != "Lagna":
            d["dignity"] = dignity(name, s)
            d["combust"] = name in combust
            d["retrograde"] = name in ("Rahu", "Ketu")
        return d
    lag_lon = asc * 30 + 10
    planets = [body(p, L[p]) for p in PLANETS]
    return {"lagna": body("Lagna", lag_lon), "planets": planets,
            "houses": [{"house": h + 1, "lord": SIGN_LORD[(asc + h) % 12]} for h in range(12)],
            "moon_sign": SIGNS[int(L["Moon"] // 30)], "vimshottari": vimshottari(L["Moon"], born)}


def all_text(obj):
    return json.dumps(obj).lower()


# --- existing keys and signatures kept ---
a = make_chart("Aries", {"Moon": star("Rohini", 1)})
b = make_chart("Libra", {"Moon": star("Hasta", 2)})
m = M.match(a, b)
for k in ("ashtakoota", "manglik_boy", "manglik_girl", "moon_ashtakavarga_check", "manglik_summary", "synastry"):
    check("old key " + k, k in m)
for k in ("manglik_match", "porutham", "chart_comparison", "dasha_check", "verdict"):
    check("new key " + k, k in m)
ak = M.ashtakoota(star("Rohini"), star("Hasta"))
for k in ("kootas", "total_of_36", "reading", "boy", "girl", "doshas", "cancellations", "note", "source", "status",
          "dosha_detail"):
    check("ashtakoota key " + k, k in ak)
mg = M.manglik(a)
for k in ("from_lagna", "from_moon", "from_venus", "manglik", "strength_of_manglik", "mars_in_own_or_exalted",
          "source", "status", "manglik_status", "manglik_cancellations"):
    check("manglik key " + k, k in mg)

# --- 1. dosha cancellations ---
# same star Rohini (excellent list), different pada: nadi dosha cancelled by Kalaprakasika
d = M.ashtakoota(star("Rohini", 1), star("Rohini", 3))["dosha_detail"]["nadi"]
check("nadi present same star", d["present"])
check("nadi cancelled Rohini", d["status"] == "cancelled", d)
check("nadi ref KPK", any(c["ref"] and "Kalaprakasika" in c["ref"] for c in d["cancellations"]), d)
check("pada rule popular", any(c["label"] == "popular tradition" and c["ref"] is None for c in d["cancellations"]))
# same star Bharani (avoid list): only popular easing, not cancelled
d = M.ashtakoota(star("Bharani", 1), star("Bharani", 2))["dosha_detail"]["nadi"]
check("Bharani not cancelled", d["status"] == "eased", d)
check("Bharani avoid note", "same_star_note" in d, d)
# Ashwini (Adi) and Ardra (Adi), different signs, different stars: plain nadi dosha
d = M.ashtakoota(star("Ashwini"), star("Ardra"))["dosha_detail"]["nadi"]
check("nadi plain present", d["status"] == "present", d)
# bhakoot 6/8 Aries-Scorpio share lord Mars: cancelled, Prasna Marga 21.10 cited
k = M.ashtakoota(at("Aries", 5), at("Scorpio", 5))
d = k["dosha_detail"]["bhakoot"]
check("bhakoot present 6/8", d["present"], k["kootas"])
check("bhakoot cancelled same lord", d["status"] == "cancelled", d)
check("bhakoot PM ref", any(c["ref"] == "Prasna Marga 21.10" for c in d["cancellations"]), d)
# bhakoot 5/9 Taurus-Virgo (Venus/Mercury, natural friends): Agni Purana 121.3
d = M.ashtakoota(at("Taurus", 5), at("Virgo", 5))["dosha_detail"]["bhakoot"]
check("bhakoot Agni Purana", any(c["ref"] == "Agni Purana 121.3" for c in d["cancellations"]), d)
# gana: Krittika (Rakshasa, Aries part) boy vs Swati (Deva, Libra) girl, Moon signs opposite
k = M.ashtakoota(star("Krittika", 1), star("Swati", 2))
d = k["dosha_detail"]["gana"]
check("gana present", d["present"], k["kootas"])
check("gana cancelled by opposite signs", d["status"] == "cancelled", d)
# gana with no help: Magha (Rakshasa, Leo) boy, Bharani (Manushya, Aries) girl; Sun-Mars lords
d = M.ashtakoota(star("Magha", 1), star("Bharani", 1))["dosha_detail"]["gana"]
check("gana present 2", d["present"], d)

# --- 3. porutham ---
p = M.porutham(star("Jyeshtha"), star("Ashwini"))
check("vedha Ashwini-Jyeshtha", p["points"]["vedha"]["status"] == "disagree", p["points"]["vedha"])
p = M.porutham(star("Ashlesha"), star("Ashwini"))      # both Pada rajju
check("rajju same group", p["points"]["rajju"]["status"] == "disagree", p["points"]["rajju"])
check("rajju key flag", not p["key_points_ok"]["rajju"] or "cancelled_by" in p["points"]["rajju"])
p = M.porutham(star("Rohini"), star("Ashwini"))        # groom 4th from bride
check("mahendra 4th", p["points"]["mahendra"]["status"] == "agree", p["points"]["mahendra"])
check("dina 4th agree", p["points"]["dina"]["status"] == "agree", p["points"]["dina"])
p = M.porutham(star("Krittika"), star("Ashwini"))      # groom 3rd from bride
check("dina 3rd disagree", p["points"]["dina"]["status"] == "disagree", p["points"]["dina"])
check("stree deergha 3rd", p["points"]["stree_deergha"]["status"] == "disagree")
p = M.porutham(star("Hasta"), star("Mrigashira"))      # Hasta (Kantha) / Mrigashira (Siro); Virgo-Taurus
check("ten points", len(p["points"]) == 10, list(p["points"]))
check("each point has ref", all(x["ref"] for x in p["points"].values()))
# rajju flaw with the Kalaprakasika exception (same Moon-sign lord): Rohini (Taurus) and Swati (Libra) both Kantha
p = M.porutham(star("Swati"), star("Rohini"))
check("rajju+vedha Rohini-Swati", p["points"]["rajju"]["status"] == "disagree" and p["points"]["vedha"]["status"] == "disagree")
check("exception marks cancelled", "cancelled_by" in p["points"]["rajju"], p["points"]["rajju"])
check("vedha counter view", "counter_view" in p["points"]["vedha"])

# --- 2. manglik ---
# Mars exalted in Capricorn, 7th from Cancer lagna: cancelled
c = make_chart("Cancer", {"Mars": at("Capricorn", 10), "Moon": at("Taurus"), "Venus": at("Gemini"),
                          "Jupiter": at("Gemini", 2)})
mg = M.manglik(c)
check("manglik raw", mg["manglik"], mg)
check("manglik cancelled", mg["manglik_status"] == "cancelled", mg)
# Mars in Gemini 8th from Scorpio lagna; Jupiter/Venus/Mercury placed so nothing helps
c_bad = make_chart("Scorpio", {"Mars": at("Gemini", 10), "Moon": at("Aquarius", 3), "Venus": at("Sagittarius", 2),
                               "Jupiter": at("Capricorn", 20), "Mercury": at("Virgo", 3), "Saturn": at("Libra", 5),
                               "Rahu": at("Leo", 1), "Sun": at("Virgo", 20)})
mg = M.manglik(c_bad)
check("manglik present", mg["manglik"] and mg["manglik_status"] == "present", mg)
c_none = make_chart("Taurus", {"Mars": at("Cancer", 10), "Moon": at("Taurus", 2), "Venus": at("Taurus", 20)})
check("no dosha", M.manglik(c_none)["manglik_status"] == "no_dosha", M.manglik(c_none))
mm = M.manglik_match(M.manglik(c_bad), M.manglik(c_none))
check("one-sided -> careful look", mm["status"] == "needs a careful look", mm)
mm = M.manglik_match(M.manglik(c_bad), M.manglik(c_bad))
check("both -> balanced", mm["status"] == "balanced", mm)
check("manglik labelled", mm["label"] == "popular tradition")
for cc in M.manglik(c)["manglik_cancellations"]:
    check("cancel labelled popular", cc["label"] == "popular tradition", cc)

# --- 4. chart comparison ---
strong = make_chart("Aries", {"Venus": at("Pisces"), "Jupiter": at("Cancer"), "Saturn": at("Libra", 20),
                              "Mars": at("Leo", 20), "Sun": at("Leo", 2)})   # 7th lord Venus exalted in 12th? no: Pisces is 12th
c7 = M.chart_comparison(strong, strong)["boy"]
check("7th lord is Venus", c7["seventh_lord"]["planet"] == "Venus")
strong2 = make_chart("Capricorn", {"Moon": at("Cancer"), "Jupiter": at("Cancer", 20), "Venus": at("Taurus"),
                                   "Sun": at("Aries", 1), "Saturn": at("Aquarius"), "Mars": at("Aries", 20),
                                   "Mercury": at("Aries", 25)})
c7 = M.chart_comparison(strong2, strong2)["boy"]
check("Moon 7th lord in 7th strong", c7["seventh_lord"]["condition"] == "strong", c7["seventh_lord"])
check("Jupiter exalted in 7th strong", c7["jupiter"]["condition"] == "strong", c7["jupiter"])
weak = make_chart("Aries", {"Venus": at("Virgo", 10), "Saturn": at("Virgo", 12), "Jupiter": at("Capricorn"),
                            "Sun": at("Virgo", 15)}, combust=("Venus",))
c7 = M.chart_comparison(weak, weak)["boy"]
check("debilitated 7th lord in 6th strained", c7["seventh_lord"]["condition"] == "strained", c7["seventh_lord"])
check("debilitated Jupiter strained", c7["jupiter"]["condition"] == "strained", c7["jupiter"])
cmp = M.chart_comparison(strong2, weak)
check("d9 present", cmp["d9_lagna"]["relation"] in ("harmonious", "neutral", "tense"))
check("score range", 0 <= cmp["score_0_1"] <= 1)

# --- dasha check (tentative) ---
dc = M.dasha_check(weak, weak, on="2010-01-01")
check("dasha tentative", dc["label"] == "tentative")
check("dasha has periods", dc["boy"]["periods"], dc)
# Venus dasha with Venus (7th and 2nd lord) debilitated in 6th for Aries lagna -> difficult
both = [M.dasha_check(weak, weak, on=f"{y}-06-01") for y in range(1995, 2080)]
check("same chart: both flags agree", all(x["both_difficult_now"] == x["boy"]["difficult"] for x in both))
check("some difficult period found", any(x["both_difficult_now"] for x in both))

# --- 5. verdict ---
banned = ("death", "die ", "dies", "widow", "divorce", "separation", "kill")
good = M.match(strong2, make_chart("Cancer", {"Moon": at("Capricorn"), "Venus": at("Taurus"), "Jupiter": at("Pisces"),
                                              "Mars": at("Leo", 20), "Saturn": at("Capricorn", 25)}))
check("weights sum 100", sum(good["verdict"]["weights"].values()) == 100)
for case in (m, good):
    v = case["verdict"]
    check("band valid", v["band"] in ("supportive", "mixed", "needs a careful look"), v)
    check("score 0-100", 0 <= v["score_of_100"] <= 100, v)
poor = M.match(c_bad, make_chart("Taurus", {"Moon": star("Ashwini"), "Mars": at("Cancer", 10), "Venus": at("Taurus", 20)}))
# fictional poor pair: built to have one-sided manglik plus Ashtakoota flaws
check("poor wording", poor["verdict"]["band"] != "supportive", poor["verdict"])
random.seed(7)
for i in range(300):
    lons = {p: random.uniform(0, 360) for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu")}
    lons2 = {p: random.uniform(0, 360) for p in lons}
    x = M.match(make_chart(random.choice(SIGNS), lons), make_chart(random.choice(SIGNS), lons2))
    v = x["verdict"]
    check("fuzz score", 0 <= v["score_of_100"] <= 100, v)
    check("fuzz porutham", 0 <= x["porutham"]["agreement_of_10"] <= 10)
    if v["band"] == "needs a careful look":
        check("careful look wording", "needs a careful look" in v["text"])
    new = {k_: x[k_] for k_ in ("manglik_match", "porutham", "chart_comparison", "dasha_check", "verdict")}
    new["dosha_detail"] = x["ashtakoota"]["dosha_detail"]
    new["m"] = [{k_: x[w][k_] for k_ in ("manglik_status_text", "manglik_cancellations")}
                for w in ("manglik_boy", "manglik_girl")]
    t = all_text(new)
    for w in banned:
        check("no fear wording", w not in t, (w, i))
bands = set()
for i in range(300):
    lons = {p: random.uniform(0, 360) for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu")}
    lons2 = {p: random.uniform(0, 360) for p in lons}
    bands.add(M.match(make_chart(random.choice(SIGNS), lons), make_chart(random.choice(SIGNS), lons2))["verdict"]["band"])
check("all three bands reachable", bands == {"supportive", "mixed", "needs a careful look"}, bands)

# --- a real computed chart (fictional birth data) still works end to end ---
r = M.match(vedic_chart(BirthData(1992, 8, 14, 9, 40, 5.5, 26.85, 80.95)),
            vedic_chart(BirthData(1994, 2, 3, 22, 15, 5.5, 12.97, 77.59)))
check("real charts verdict", r["verdict"]["band"] in ("supportive", "mixed", "needs a careful look"))

print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:30]: print(" -", f)
sys.exit(1 if fails else 0)
