"""engine/vastu_layout.py: ayadi formulas (hand-worked from the verses; the corpus holds no worked numeric example),
door padas, plot shapes, rooms, combined reading, Hindi on every client line, no fear / forbidden words.
python3 tests/test_vastu_layout.py"""
import os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
import vastu_layout as VL
import variants as VR

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

DEV = re.compile(r"[ऀ-ॿ]")
BAD_EN = re.compile(r"\b(death|die|dies|dead|disease\w*|illness|sick\w*|fear\w*|theft|poverty|ruin\w*|destr\w*|harm\w*|widow\w*|curse\w*|"
                    r"danger\w*|misfortune|grief|sorrow|quarrel\w*|enem\w*|demolish\w*|demolition|homa|havan|yagya|yajna|gem\w*)\b", re.I)
BAD_HI = re.compile(r"मृत्यु(?!ंजय)|मौत|रोग|बीमारी|भय|डर|चोरी|गरीबी|नाश|विधवा|हानि|दुख|शाप|खतरा|आग(?!्नेय|े)|तोड़|हवन|यज्ञ")
REF = re.compile(r"Mayamata|Manasara|Samarangana|Vishwakarma Prakash|modern|rules/|vastu_layout")

def lines_ok(tag, r):
    for x in r.get("client", []) + r.get("steps", []):
        check(f"{tag} keys", set(x) >= {"en", "hi", "src"}, x)
        check(f"{tag} hindi", bool(DEV.search(x["hi"])), x["hi"])
        check(f"{tag} no fear en", not BAD_EN.search(x["en"]), x["en"])
        check(f"{tag} no fear hi", not BAD_HI.search(x["hi"]), x["hi"])
        check(f"{tag} src ref", bool(REF.search(x["src"])), x["src"])
    for x in r.get("astro", []):
        check(f"{tag} astro flagged", x.get("client") is False, x)

# ---- 1. ayadi, Mayamata 26.206-210 hand-worked: L=15, B=9 hasta, perimeter 48, sum 24
a = VL.ayadi(15, 9)
it = a["items"]
check("aya 15x8 mod 12 = 0 -> 12", it["aya_vyaya"]["aya"] == 12, it["aya_vyaya"])
check("vyaya 15x9 mod 10 = 5", it["aya_vyaya"]["vyaya"] == 5, it["aya_vyaya"])
check("aya > vyaya good", it["aya_vyaya"]["good"] is True)
check("yoni 9x3 mod 8 = 3 Simha (South), good", (it["yoni"]["n"], it["yoni"]["name"], it["yoni"]["direction"], it["yoni"]["good"]) == (3, "Simha", "S", True), it["yoni"])
check("star 15x8 mod 27 = 12 Uttara Phalguni", (it["nakshatra"]["n"], it["nakshatra"]["name"]) == (12, "Uttara Phalguni"), it["nakshatra"])
check("star even -> Manasara fallback not good", it["nakshatra"]["good"] is False)
check("tithi 48x9 mod 30 = 12 Shukla Dvadashi", (it["tithi"]["n"], it["tithi"]["name"]) == (12, "Shukla Dvadashi"), it["tithi"])
check("vara 48x9 mod 7 = 5 Thursday good", (it["vara"]["name"], it["vara"]["good"]) == ("Thursday", True), it["vara"])
check("amsha 24x4 mod 9 = 6 good", (it["amsha"]["n"], it["amsha"]["good"]) == (6, True), it["amsha"])
check("overall good (5 of 6)", (a["good_count"], a["overall"]) == (5, "good"), (a["good_count"], a["overall"]))
lines_ok("ayadi", a)

# second hand case: L=12, B=8 -> aya 12, vyaya 8, yoni 24%8=0 -> 8 Kaka, star 96%27=15 Swati, perim 40: 360%30=0 Amavasya, 360%7=3 Tuesday, amsha 80%9=8
b = VL.ayadi(8, 12)                 # sides swapped on purpose: longer side is the length
ib = b["items"]
check("swap sides", (b["length_hasta"], b["breadth_hasta"]) == (12, 8))
check("case2 values", (ib["aya_vyaya"]["aya"], ib["aya_vyaya"]["vyaya"], ib["yoni"]["name"], ib["nakshatra"]["name"], ib["tithi"]["name"],
                       ib["vara"]["name"], ib["amsha"]["n"]) == (12, 8, "Kaka", "Swati", "Amavasya", "Tuesday", 8),
      (ib["aya_vyaya"], ib["yoni"]["name"], ib["nakshatra"]["name"], ib["tithi"]["name"], ib["vara"]["name"], ib["amsha"]["n"]))
check("case2 overall adjust", b["overall"] == "adjust", b["overall"])
lines_ok("ayadi2", b)

# owner star -> tara (Samarangana 26): house Swati(15) from Rohini(4): count 12 -> tara 3 avoided; from Ashwini: count 15 -> tara 6 good
check("tara 3 from Rohini", VL.ayadi(12, 8, owner_nakshatra="Rohini")["items"]["nakshatra"]["tara"] == 3)
t = VL.ayadi(12, 8, owner_nakshatra=1)["items"]["nakshatra"]
check("tara 6 from Ashwini good", (t["tara"], t["verdict"]) == (6, "good"), t)
check("Hindi owner name", VL.ayadi(12, 8, owner_nakshatra="रोहिणी")["items"]["nakshatra"]["owner"] == "Rohini")
check("same star astro only", any("equals" in x["en"] for x in VL.ayadi(12, 8, owner_nakshatra="Swati")["astro"]))

# units: 30 ft x 20 ft -> 20 x 13.33 -> 20 x 13 hasta; 9.144 m = 20 hasta
check("ft to hasta", (VL.ayadi(30, 20, "ft")["length_hasta"], VL.ayadi(30, 20, "ft")["breadth_hasta"]) == (20, 13))
check("m to hasta", VL.ayadi(9.144, 6.096, "m")["length_hasta"] == 20)

# variants (texts differ): Manasara vyaya from width (9x9=81 -> 1); VP from area 135
m = VL.ayadi(15, 9, variant="manasara")["items"]
check("manasara vyaya from width", m["aya_vyaya"]["vyaya"] == 1, m["aya_vyaya"])
v = VL.ayadi(15, 9, variant="vishwakarma")
iv = v["items"]
check("VP yoni area mod 8 = 7 Gaja", iv["yoni"]["name"] == "Gaja", iv["yoni"])          # 135 % 8 = 7
check("VP income x8/12, debt x3/8", (iv["aya_vyaya"]["aya"], iv["aya_vyaya"]["vyaya"]) == (1080 % 12 or 12, 405 % 8 or 8), iv["aya_vyaya"])
check("VP ayu astro only", any("Ayu" in x["en"] for x in v["astro"]) and not any("Ayu" in x["en"] for x in v["client"]))
mv = VL.ayadi(15, 9, variant="mayamata_village")["items"]
check("village sum x3/8", mv["yoni"]["n"] == (24 * 3) % 8 or 8)
for var in ("mayamata_village", "manasara", "vishwakarma"):
    lines_ok(f"ayadi {var}", VL.ayadi(17, 11, variant=var, owner_nakshatra="Pushya"))
check("suggest finds good nearby", VL.suggest_measure(12, 8)[0]["overall"] == "good")

# ---- 2. entrance
check("E4 best", VL.entrance("East", 4)["verdict"] == "best")
check("S4 Grihakshata best by name", VL.entrance("south", "Grihakshata")["pada"] == 4)
check("W2 side door", VL.entrance("W", "W2")["verdict"] == "side_door_ok")
e = VL.entrance("E", 8)
check("E8 not preferred, steps given", e["verdict"] == "not_preferred" and len(e["steps"]) == 4, e["verdict"])
check("E8 theft only astro", e["vp_result"] == "theft" and not any("theft" in x["en"] for x in e["client"]))
check("north variant manasara N3", VL.entrance("N", 3, variant="manasara")["verdict"] == "best" and VL.entrance("N", 3)["verdict"] != "best")
check("N3 texts differ noted", any("differ" in x["en"] for x in VL.entrance("N", 3)["astro"]))
check("best_entrances first is pada 4", all(VL.best_entrances(s)[0]["pada"] == 4 for s in "ESWN"))
check("all 32 padas named", sum(len(v) for v in VL.PADAS.values()) == 32 and len({n for v in VL.PADAS.values() for n in v}) == 32)
try:
    VL.entrance("NE", 1); check("diagonal facing refused", False)
except ValueError:
    pass
for s in "ESWN":
    for p in range(1, 9):
        lines_ok(f"door {s}{p}", VL.entrance(s, p))

# ---- 3. plot
check("square good", VL.plot_check("square")["shape"]["verdict"] == "good")
check("rectangle 1.2 good", VL.plot_check("rectangle", ratio=1.2)["shape"]["verdict"] == "good")
check("rectangle 1.8 fair", VL.plot_check("rectangle 1.8")["shape"]["verdict"] == "fair")
check("rectangle 2.5 not preferred", VL.plot_check("rectangle:2.5")["shape"]["verdict"] == "not_preferred")
check("irregular not preferred", VL.plot_check("irregular")["shape"]["verdict"] == "not_preferred")
check("round differs", VL.plot_check("round")["shape"]["verdict"] == "differs")
check("gaumukhi home good", VL.plot_check("gaumukhi")["shape"]["verdict"] == "good")
check("sherdaha shop good, home fair", VL.plot_check("sherdaha", use="shop")["shape"]["verdict"] == "good"
      and VL.plot_check("shermukhi")["shape"]["verdict"] == "fair")
check("gaumukhi marked modern", "modern" in VL.plot_check("gaumukhi")["client"][0]["src"])
p = VL.plot_check("square", slope="south-west", extensions=["NE", "SW", "SE"], cuts=["NE"])
check("slope SW not preferred + step", p["slope"]["verdict"] == "not_preferred" and p["steps"])
check("ext NE good, SW not, SE mixed", [x["verdict"] for x in p["extensions"]] == ["good", "not_preferred", "mixed"], p["extensions"])
check("cut listed", p["cuts"][0]["verdict"] == "not_preferred")
check("slope NE good", VL.plot_check("square", slope="ishan")["slope"]["verdict"] == "good")
lines_ok("plot", p)
for sh in ("square", "rectangle 3", "irregular", "round", "triangle", "gaumukhi", "sherdaha"):
    lines_ok(f"plot {sh}", VL.plot_check(sh, slope="W", extensions=["W"], cuts=["SW"]))

# ---- 4. rooms
r = VL.room_check({"kitchen": "SE", "puja": "NE", "master bedroom": "SW", "toilet": "NE", "stairs": "centre", "well": "S",
                   "sump": "N", "brahmasthana": "pillar", "bed head": "W", "garage": "E"})
R = r["rooms"]
check("kitchen good", R["kitchen"][0]["verdict"] == "good")
check("puja good", R["puja"][0]["verdict"] == "good")
check("toilet NE not preferred", R["toilet"][0]["verdict"] == "not_preferred")
check("stairs centre not preferred", R["stairs"][0]["verdict"] == "not_preferred")
check("sump N ok (fallback)", R["water_tank"][0]["verdict"] == "ok")
check("bed head W -> free step", R["bed_head"]["verdict"] == "not_preferred" and any("head of the bed" in s["en"] for s in r["steps"]))
check("brahmasthana pillar flagged", R["brahmasthana"]["verdict"] == "not_preferred")
check("unknown room no_rule", R["garage"][0]["verdict"] == "no_rule")
check("kitchen NE allowed by Manasara", VL.room_check({"kitchen": "NE"})["rooms"]["kitchen"][0]["verdict"] == "ok")
check("open centre good", VL.room_check({"centre": "open"})["rooms"]["brahmasthana"]["verdict"] == "good")
check("well south harsh result astro only", any("Well in the south" in x["en"] for x in r["astro"]))
lines_ok("rooms", r)

# ---- 5. combined
L = VL.layout_reading(30, 20, "ft", owner_nakshatra="Rohini", facing="East", pada=7, slope="W", cuts=["SW"],
                      rooms={"kitchen": "NW", "toilet": "SW", "master bedroom": "SW", "brahmasthana": "open"}, planning=True)
check("sections", set(L["sections"]) >= {"ayadi", "entrance", "plot", "rooms"}, list(L["sections"]))
check("summary parts 4", L["summary"]["parts"] == 4, L["summary"])
check("steps have no demolition", not any(re.search(r"\b(move|shift) the door|break|rebuild\b", s["en"], re.I) and "not" not in s["en"].lower()
                                          and "do not" not in s["en"].lower() for s in L["steps"]))
lines_ok("layout", L)
check("facing only gives best door", VL.layout_reading(facing="north")["client"][-1]["en"].find("N4") >= 0)

# ---- variants registry
for vid in ("vastu_ayadi_house", "vastu_house_star_owner", "vastu_door_pada", "vastu_round_plot", "vastu_toilet", "vastu_stairs"):
    check(f"variant {vid}", vid in VR.BY_ID and VR.fallbacks(vid))
check("variant text clean", not any(BAD_EN.search(f["rule"]) for v in VR.VARIANTS if v["topic"] == "vastu" for f in v["fallbacks"]))

print(f"vastu_layout: {len(fails)} fails")
for f in fails: print("FAIL", f)
print("vastu_layout:", "PASS" if not fails else "FAIL"); sys.exit(1 if fails else 0)
