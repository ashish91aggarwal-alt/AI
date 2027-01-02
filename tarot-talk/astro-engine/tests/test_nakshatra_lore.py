"""Tests for engine/nakshatra_lore.py (knowledge scout batch 1, 15 Dec 2026)."""
import os, sys
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData, vedic_chart, NAKSHATRAS
import nakshatra_lore as L
from scouted_knowledge import ADOPTED, REJECTED, WEIGHT

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

nk = lambda name: NAKSHATRAS.index(name) + 1

# Navatara: Ashwini's Naidhana (vadha) = Punarvasu, Vishakha, Purva Bhadrapada; Param Mitra = Ashlesha, Jyeshtha, Revati
rows = {r["tara"]: r["nakshatras"] for r in L.navatara(1)["rows"]}
check("ashwini vadha", rows["Naidhana"] == ["Punarvasu", "Vishakha", "Purva Bhadrapada"], rows["Naidhana"])
check("ashwini param mitra", rows["Parama Mitra"] == ["Ashlesha", "Jyeshtha", "Revati"], rows["Parama Mitra"])
# Chitra: Mitra = Uttara Ashadha, Krittika, Uttara Phalguni; Param Mitra includes Hasta (27th)
rows = {r["tara"]: set(r["nakshatras"]) for r in L.navatara(nk("Chitra"))["rows"]}
check("chitra mitra", rows["Mitra"] == {"Uttara Ashadha", "Krittika", "Uttara Phalguni"}, rows["Mitra"])
check("chitra param mitra", rows["Parama Mitra"] == {"Shravana", "Rohini", "Hasta"}, rows["Parama Mitra"])
check("count inclusive", L.count_from(nk("Chitra"), nk("Uttara Ashadha")) == 8)
check("dasha tara", L.dasha_lord_tara(nk("Chitra"), nk("Purva Ashadha"))["tara"] == "Naidhana")

# Special nakshatras for Magha (published worked example): Karma Mula, Sanghatika P.Bhadrapada,
# Samudayika Revati, Adhana Ashwini, Vainashika Mrigashira, Jati Pushya, Desha Ashlesha
sp = {r["name"]: r["nakshatra"] for r in L.special_nakshatras(nk("Magha"))["rows"]}
exp = {"Janma": "Magha", "Karma": "Mula", "Sanghatika": "Purva Bhadrapada", "Samudayika": "Revati",
       "Adhana": "Ashwini", "Vainashika": "Mrigashira", "Jati": "Pushya", "Desha": "Ashlesha"}
for k, v in exp.items():
    check(f"magha {k}", sp[k] == v, sp[k])
hit = L.transit_on_special(nk("Magha"), {"Saturn": nk("Mula"), "Jupiter": nk("Hasta")})["hits"]
check("transit on karma star", len(hit) == 1 and hit[0]["special"] == "Karma" and hit[0]["malefic"], hit)

# Mukha: 9 each
cnt = {}
for n in NAKSHATRAS:
    m = L.nakshatra_mukha(n)["mukha"]; cnt[m] = cnt.get(m, 0) + 1
check("mukha 9/9/9", cnt == {"Urdhva": 9, "Adho": 9, "Tiryak": 9}, cnt)
check("pushya urdhva", L.nakshatra_mukha("Pushya")["mukha"] == "Urdhva")
check("ashwini tiryak", L.nakshatra_mukha("Ashwini")["mukha"] == "Tiryak")

# Lochana: standard groups
for n, l in [("Rohini", "Andha"), ("Revati", "Andha"), ("Purva Ashadha", "Andha"), ("Uttara Ashadha", "Manda"),
             ("Ashwini", "Manda"), ("Bharani", "Madhya"), ("Purva Bhadrapada", "Madhya"), ("Krittika", "Sulochana"),
             ("Uttara Bhadrapada", "Sulochana"), ("Mula", "Sulochana")]:
    check(f"lochana {n}", L.nakshatra_lochana(n)["lochana"] == l, L.nakshatra_lochana(n)["lochana"])

# Paya
check("paya", [L.janma_paya(h)["paya"] for h in (1, 2, 3, 4)] == ["Swarna", "Rajat", "Tamra", "Loha"])

# SAV readings on a real chart: trikonas sum to the chart's SAV total (337)
c = vedic_chart(BirthData(1990, 1, 1, 10, 0, 5.5, 28.6, 77.2))
t = L.sav_trikona(c)["totals"]
check("sav total 337", sum(t.values()) == 337, t)
inc = L.sav_income_house(c)
check("income house is 11-back", (inc["income_house"] + 10 - 1) % 12 + 1 == inc["highest_sav_house"], inc)

# D9 7th-house partner nature (C): reel example, Venus in D9 7th -> romantic and stylish
d9 = L.d9_seventh_partner_nature(["Venus", "Sun"])
check("d9 venus", d9["tier"] == "C" and list(d9["traits"]) == ["Venus"] and "romantic" in d9["traits"]["Venus"], d9)
check("d9 no harsh words", not any(w in v for v in L.D9_SEVENTH_NATURE.values() for w in ("obsess", "cheat", "aggressive")))

# Ledger: every adopted item has a tier and a source; nothing adopted carries a guarantee word
for r in ADOPTED:
    check(f"tier {r[0]}", r[1] in WEIGHT, r)
    check(f"source {r[0]}", len(r[3]) > 5, r)
    check(f"no guarantee {r[0]}", not any(w in r[2].lower() for w in ("100%", "guarantee", "definitely")), r)
check("rejected listed", len(REJECTED) >= 5)

# Star class work (BS 98.6-11): Rohini fixed -> lasting starts; Mula sharp -> held back; Hasta laghu + BS chara fallback
r = L.star_class_work("Rohini")
check("rohini sthira", r["classes"][0]["class"] == "sthira" and "lasting" in r["classes"][0]["work"] and r["tier"] == "A", r)
r = L.star_class_work("Mula")
check("mula held back", r["classes"][0]["held_back"] and r["classes"][0]["work"] is None, r)
r = L.star_class_work("Hasta")
check("hasta laghu + chara fallback", r["classes"][0]["class"] == "laghu" and r["fallback"]["class"] == "chara", r)
check("every star has a class", all(L.star_class_work(n)["classes"] for n in NAKSHATRAS), None)

# BPHS 24 house lords (read 19 Dec): 9th lord in 12th = loss of fortune, spends on good acts (sloka 108);
# 9th lord in 7th = happiness after marriage (103); lagna lord in lagna is sloka 1
r = L.bhava_lord_verse(9, 12)
check("9L in 12 sloka 108", r["source"] == "BPHS 24.108 (Santhanam)" and r["lines"] and "spends" in r["lines"][0]["text"], r)
r = L.bhava_lord_verse(9, 4)
check("9L in 4 home and mother", "mother" in r["lines"][0]["text"] and r["tier"] == "A", r)
check("9L in 7 marriage held back", not L.bhava_lord_verse(9, 7)["lines"] and L.bhava_lord_verse(9, 7, True)["lines"][0]["held_back"])
check("9L in 6 enemies gated", not L.bhava_lord_verse(9, 6)["lines"])
check("1L in 1 sloka 1", L.bhava_lord_verse(1, 1)["source"] == "BPHS 24.1 (Santhanam)")
check("all 144 present", all(L.bhava_lord_verse(a, b, True)["lines"] for a in range(1, 13) for b in range(1, 13)))
check("held back hidden", all(not l["held_back"] for a in range(1, 13) for b in range(1, 13) for l in L.bhava_lord_verse(a, b)["lines"]))

# BPHS 25 upagrahas by house (read 20 Dec): Dhuma in 9th = sons, fortune, rich, religious (Santhanam 25.10);
# Dhuma in 6th: "free from disease" half is health, held back; classical.py names map to BPHS names
r = L.upagraha_house_verse("Dhuma", 9)
check("dhuma 9 sloka 25.10", r["refs"] == ["BPHS 25.10"] and "fortune" in r["lines"][0]["text"], r)
check("dhuma 6 body/health halves held back", len(L.upagraha_house_verse("Dhuma", 6)["lines"]) == 1 and
      len(L.upagraha_house_verse("Dhuma", 6, True)["lines"]) == 3)
check("no body words shown", not any(w in l["text"].lower() for n in ["Dhuma", "Vyatipata", "Paridhi", "Chapa", "Dhwaja",
      "Gulika", "Pranapada"] for h in range(1, 13) for l in L.upagraha_house_verse(n, h)["lines"]
      for w in ("strong body", "physically", "disease", "illness")))
check("alias Parivesha->Paridhi", L.upagraha_house_verse("Parivesha", 1)["upagraha"] == "Paridhi")
check("all 84 placements present", all(L.upagraha_house_verse(n, h, True)["refs"] for n in
      ["Dhuma", "Vyatipata", "Paridhi", "Chapa", "Dhwaja", "Gulika", "Pranapada"] for h in range(1, 13)))
check("upagraha held back hidden", all(not l["held_back"] for n in ["Gulika", "Dhuma", "Pranapada"]
      for h in range(1, 13) for l in L.upagraha_house_verse(n, h)["lines"]))

import graha_shanti_texts as G
check("naivedya 9 planets", set(G.NAIVEDYA) == set(G.MANDALA_SEAT) == set(G.VEDIC_MANTRA_OPENING))
check("no meat offering", G.NAIVEDYA["Rahu"] is None and "Rahu" in G.NAIVEDYA_REJECTED)
import json
C = json.load(open(os.path.join(ROOT, "knowledge-map", "corpus.json")))
for t in C["texts"]:
    check("corpus read in range " + t["text"], all(t.get("first", 1) <= c < t.get("first", 1) + t["chapters"] for c in t["read"] + t.get("order", [])), t["read"])

# 21 Dec: eight chara karakas (BPHS 32), worked example
lons = {"Sun": 25.5, "Moon": 40.2, "Mars": 72.9, "Mercury": 113.0, "Jupiter": 158.1,
        "Venus": 200.7, "Saturn": 281.3, "Rahu": 333.0}   # Rahu 3 deg in sign -> 27
k = L.chara_karakas_8(lons)
names = [x["planet"] for x in k["karakas"]]
check("ck8 order", names == ["Rahu", "Sun", "Mercury", "Venus", "Mars", "Saturn", "Moon", "Jupiter"], names)
check("ck8 rahu reversed", k["karakas"][0]["degrees"] == 27.0, k["karakas"][0])
check("ck8 pitri fifth", k["karakas"][4] == {"karaka": "Pitrikaraka", "planet": "Mars", "degrees": 12.9})
check("ck8 no ties", k["ties"] == [], k["ties"])
k2 = L.chara_karakas_8(dict(lons, Moon=55.5))   # Moon 25.5 = Sun 25.5: same longitude in sign
check("ck8 tie flagged", ("Sun", "Moon") in k2["ties"] or ("Moon", "Sun") in k2["ties"], k2["ties"])
check("ck8 same whole degree is not a tie", L.chara_karakas_8(dict(lons, Moon=55.9))["ties"] == [])

# 22 Dec: BPHS 41.18-27 (lords by good vargas) and BPHS 11.14-16 (house wellbeing)
check("good vargas Sun 0.6 Leo", L.good_vargas("Sun", 120.6) == 9)   # Leo in D1 D2 D3 D7 D10 D12 D16, Aries in D9 D30; D60 Virgo does not count
check("kendra lord Parijata", "liberal" in L.lord_amsa_verse(10, 2)["text"])
check("9th lord Airavata", L.lord_amsa_verse(9, 9)["text"].endswith("Rama and Yudhishthira."))
h = L.lord_amsa_verse(5, 5)
check("held-back line hidden", h["held_back"] and h["text"] is None and L.lord_amsa_verse(5, 5, True)["text"])
check("no designation below 2", L.lord_amsa_verse(1, 1)["amsa"] is None and L.lord_amsa_verse(1, 1)["text"] is None)
try:
    L.lord_amsa_verse(2, 3); check("2nd lord refused", False)
except ValueError:
    pass
# worked chart, Aries lagna: Mars (1st and 8th lord) at 15 Capricorn = 10th house, exalted, adolescent in an even sign
wc = {"lagna": {"longitude": 5.0}, "planets": [{"name": n, "longitude": x} for n, x in
      dict(Sun=40, Moon=100, Mars=285, Mercury=50, Jupiter=95, Venus=70, Saturn=200, Rahu=310, Ketu=130).items()]}
w1 = L.house_wellbeing(wc, 1)
check("wellbeing lagna supports", len(w1["supports"]) == 3 and "awake" in " ".join(w1["supports"]), w1)
check("wellbeing lagna strains", w1["strains"] == [], w1)   # Mars aspects Aries by his 4th aspect
w9 = L.house_wellbeing(wc, 5)      # Leo, lord Sun in Taurus with Mercury (3rd and 6th lord)
check("wellbeing evil lord", any("Mercury" in x for x in w9["strains"]), w9)
import classical as CL
from strength import SEVEN as _S
def moods(lons, aspects=()):
    ch = {"lagna": {"longitude": 5.0, "sign": "Aries"}, "planets": [{"name": n, "longitude": x} for n, x in lons.items()]}
    return CL.avasthas(ch, set(aspects))
base = {p["name"]: p["longitude"] for p in wc["planets"]}
def mood(p, lons, aspects=()): return " ".join(moods(lons, aspects)[p]["lajjitadi"])
check("own sign outside moolatrikona is not Garvita", "Garvita" not in mood("Mars", dict(base, Mars=215)))
check("moolatrikona is Garvita", "Garvita" in mood("Mars", dict(base, Mars=5)))
check("debilitated is asleep", moods(dict(base, Venus=155))["Venus"]["jagradadi"]["result_share"] == 0.0)
check("with Saturn is Kshudhita", "Kshudhita" in mood("Venus", dict(base, Venus=203)))
check("benefic aspect is Mudita", "Mudita" in mood("Saturn", base, {("Jupiter", "Saturn")}))
check("Sun and a malefic together is Kshobhita", "Kshobhita" in mood("Mercury", dict(base, Mars=45)))

# 23 Dec: BPHS 45.40-155 states, BPHS 66 and 68 tables, BPHS 72 totals
# Santhanam's example: Sun in Krittika (3), 3rd navamsa, birth star Krittika, 30 gh 33 vigh (31st ghati), Scorpio lagna -> Netrapani
check("shayanadi example", L.shayanadi_state(1, 3, 3, 3, 31, 8) == "Netrapani")
check("shayanadi remainder 0 is Nidra", L.shayanadi_state(1, 1, 1, 1, 2, 8) == "Nidra")
NINE = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
check("all 108 states have a verse", all(L.shayanadi_verse(p, s, True)["lines"] for p in NINE for s in L.SHAYANADI_STATES))
v = L.shayanadi_verse("Jupiter", "Sabha")["lines"]
check("Jupiter Sabha", len(v) == 1 and v[0]["ref"] == "BPHS 45.93" and "learning" in v[0]["text"], v)
check("held back hidden", L.shayanadi_verse("Sun", "Shayana")["lines"] == [] and L.shayanadi_verse("Sun", "Shayana", True)["lines"][0]["held_back"])
import av_reduced as AR
from strength import AV as _AV, AV_TOTALS as _T, ashtakavarga as _ak
so = {"Sun": 9, "Moon": 2, "Mars": 1, "Mercury": 10, "Jupiter": 10, "Venus": 10, "Saturn": 7, "Lagna": 10}
B = AR.ashtakavarga_bphs(so)
check("BPHS totals", all(sum(B["bav"][p]) == n for p, n in _T.items()) and sum(B["bav"]["Lagna"]) == 49, {p: sum(r) for p, r in B["bav"].items()})
check("BPHS sav", sum(B["sav"]) == 337 and sum(B["sav_with_lagna"]) == 386)
M = _ak(so)
check("only Moon and Venus differ", {p for p in _AV if B["bav"][p] != M["bav"][p]} <= {"Moon", "Venus"})
check("main tables untouched", _AV["Moon"]["Jupiter"] == [1, 4, 7, 8, 10, 11, 12] and _AV["Venus"]["Mars"] == [3, 5, 6, 9, 11, 12])
# Santhanam's worked chart (signs from Aries = 0): his Sun row, and his pinda totals 148 (Sun), 115 (Jupiter), 197 (Saturn)
check("Sun row of the example", M["bav"]["Sun"] == [4, 3, 4, 6, 5, 2, 3, 6, 5, 5, 3, 2], M["bav"]["Sun"])
occ = {so[p] for p in CL.SEVEN}
def yoga_pinda(row):
    e = AR.ekadhipatya_bphs(CL.trikona_shodhana(row), occ)
    return sum(e[s] * (CL.RASHI_GUNAKA[s] + sum(CL.GRAHA_GUNAKA[q] for q in CL.SEVEN if so[q] == s)) for s in range(12))
check("pinda of the example", [yoga_pinda(M["bav"][p]) for p in ("Sun", "Jupiter", "Saturn")] == [148, 115, 197])
check("smaller occupied: subtract vs set equal", AR.ekadhipatya_bphs([1] + [0] * 6 + [3] + [0] * 4, {0})[7] == 2
      and CL.ekadhipatya_shodhana([1] + [0] * 6 + [3] + [0] * 4, {0})[7] == 1)
sv = [31, 30, 25, 24, 28, 28, 28, 28, 28, 28, 30, 29]          # Aries lagna: lagna 31, 10th 28, 11th 30, 12th 29
b = L.sav_house_bands(sv, 0)
check("SAV bands", [b["bands"][h] for h in (1, 2, 3, 4)] == ["raised", "middling", "middling", "weakened"], b)
check("SAV wealth sign", b["wealth_and_comfort"] and not L.sav_house_bands([28] * 12, 0)["wealth_and_comfort"])
lt = L.life_thirds({"Jupiter": 1, "Venus": 4, "Saturn": 2, "Sun": 5, "Moon": 8, "Mars": 9, "Rahu": 10})["parts"]
check("life thirds", [lt[k]["lean"] for k in lt] == ["easier", "mixed", "needs more effort"], lt)

# 24 Dec: BPHS 5-7, 27, 28 (engine/bphs_strength.py)
import bphs_strength as BS
from strength import shadbala as _sb, compound_relations as _cr
from chart import BirthData as _BD, vedic_chart as _vc
check("60 shashtiamsa names", len(BS.D60) == 60 and sum(k for _, k in BS.D60) == 33, sum(k for _, k in BS.D60))
check("D60 odd and even", BS.shashtiamsa(0.1)["name"] == "Ghora" and BS.shashtiamsa(59.9)["name"] == "Ghora"
      and BS.shashtiamsa(30.1)["name"] == "Chandrarekha" and BS.shashtiamsa(40.2)["name"] == "Vishadagdha")
check("D60 sign example", BS.shashtiamsa(270 + 13 + 25 / 60)["sign"] == "Pisces")          # Santhanam: Venus Capricorn 13:25
check("scheme weights are 20", all(abs(sum(w.values()) - 20) < 1e-9 for w in BS.SCHEMES.values()))
check("scheme name counts", [len(BS.VARGA_NAMES[k]) for k in BS.VARGA_NAMES] == [5, 6, 9, 15])
b84 = _BD(1984, 2, 17, 22, 35, 5.5, 28.6, 77.2)                                            # Santhanam's worked chart
l84 = {p["name"]: p["longitude"] for p in _vc(b84)["planets"]}
v84 = BS.vimshopaka_scheme(l84, "shadvarga")["Venus"]
check("vimshopaka example 16.8", v84 == {"score_of_20": 16.8, "band": "wholly favourable"}, v84)
import vargas as _V
check("sixteen-division scheme matches vargas.py", {p: x["score_of_20"] for p, x in BS.vimshopaka_scheme(l84).items()}
      == {p: x["score_of_20"] for p, x in _V.vimshopaka({p: l84[p] for p in _S}).items()})
check("vimshopaka bands", [BS.vimshopaka_band(x)[:4] for x in (4.9, 5, 12, 15, 15.1)] == ["not ", "some", "midd", "midd", "whol"])
check("varnada example", BS.varnada_bphs(6, 7) == 0)                                       # Libra and Scorpio give Aries
hv = BS.hora_effect("Jupiter", 2.0)
check("hora", hv["hora"] == "Sun" and hv["works"] and hv["hora_strong"] and hv["share"] == "full" and not BS.hora_effect("Venus", 2.0)["works"]
      and BS.hora_effect("Venus", 44.0)["hora"] == "Moon" and BS.hora_effect("Venus", 44.0)["share"] == "nil" and BS.hora_effect("Mercury", 20.0)["works"], hv)
check("sun distance", BS.sun_distance_share(190, 10) == 1 and BS.sun_distance_share(10, 10) == 0 and BS.sun_distance_share(350, 80) == 0.5)
check("karaka houses", BS.karaka_houses(9) == ["Sun", "Moon"] and BS.karaka_houses(7) == ["Venus"] and BS.karaka_houses(8) == [])
check("drekkana order", [BS.drekkana_bala_bphs(p, x) for p, x in (("Sun", 5), ("Venus", 15), ("Saturn", 25), ("Saturn", 15))] == [15, 15, 15, 0])
hl = BS.house_lord_divisions({"lagna": {"longitude": 5.0}, "planets": [{"name": "Mars", "longitude": 0.1}]}, 1)
check("house lord divisions", hl["d60"] == "Ghora" and hl["strain"] and hl["d16_lord"] == "Mars" and not hl["support"], hl)
s84 = _sb(b84); r84 = _cr({p: l84[p] for p in _S})
ik = BS.ishta_kashta_bphs(s84)
check("ishta and kashta make 60", all(abs(x["ishta"] + x["kashta"] - 60) < 0.02 for x in ik.values()))
pn = BS.shadbala_parts_needed(s84)
check("parts needed", pn["Moon"]["sthana"]["need"] == 133 and pn["Mars"]["chesta"]["need"] == 40 and
      all(abs(sum(v["have"] for v in pn[p].values()) + s84["planets"][p]["components_virupa"]["naisargika"] + s84["planets"][p]["components_virupa"]["drik"]
              + s84["planets"][p]["components_virupa"].get("yuddha", 0) - s84["planets"][p]["total_virupa"]) < 0.5 for p in pn))
check("saptavargaja units", all(BS.saptavargaja_bphs(p, l84[p], r84) == sum({22.5: 20, 7.5: 10, 3.75: 4, 1.875: 2}.get(v, v)
      for v in s84["planets"][p]["saptavarga_detail"].values()) for p in _S))
far = {p: 0.0 for p in _S}; far["Jupiter"] = 180.0                                         # only Jupiter aspects 0 Aries, in full
check("drik adds the whole of Jupiter", BS.drik_bala_bphs("Sun", far) == 75.0, BS.drik_bala_bphs("Sun", far))
dv = BS.drishti_value_bphs
check("special aspects by the verse", [dv("Saturn", x) for x in (45, 60, 75, 255, 285)] == [30, 60, 52.5, 45, 30]
      and [dv("Mars", x) for x in (75, 90, 105, 195, 225)] == [37.5, 60, 45, 60, 45]
      and [dv("Jupiter", x) for x in (105, 120, 135, 225, 255)] == [52.5, 60, 45, 52.5, 45] and dv("Venus", 180) == 60 and dv("Saturn", 180) == 60)
import rare_more as _RM
from strength import DEEP_EXALT as _DE
_b0 = _RM._base
_RM._base = lambda b: dict(_b0(b), lon=dict(_b0(b)["lon"], **_DE))
check("full years at deep exaltation", _RM.longevity(b84)["Pindayu Dasha"]["years"] == {p: float(n) for p, n in _RM.FULL.items()})
_RM._base = _b0
check("rising bala", [BS.bhava_rising_bala(s, "day") for s in (7, 0)] == [15, 0] and BS.bhava_rising_bala(11, "twilight") == 15 and BS.bhava_rising_bala(9, "night") == 15)
import coded_eval as _CE
check("Scorpio rises head first", _CE.HEAD_RISING == {2, 4, 5, 6, 7, 10})
g = L.lagna_lord_aim(4)
check("lagna lord's aim", g["aim"] == "moksha" and g["houses"] == [4, 8, 12] and L.lagna_lord_aim(10)["aim"] == "artha")

# 25 Dec 2026: Tajika exaltation strength (Samjna Tantra 1.31-32), worked example Sun 11s 0d 4m 28s -> 15.56
_u = _RM.uchcha_20
check("tajika uchcha example", abs(_u("Sun", 330 + 4 / 60 + 28 / 3600) - 15.56) < 0.01, _u("Sun", 330.0745))
check("tajika uchcha full and nil", all(abs(_u(p, d) - 20) < 1e-9 and abs(_u(p, (d + 180) % 360)) < 1e-9 for p, d in _DE.items()))
check("tajika uchcha used", _RM.tajika_balas(b84)["Pancha Vargeeya Bala"]["planets"]["Mars"]["uchcha"] == round(_u("Mars", _b0(b84)["lon"]["Mars"]), 2))
lm = L.luck_after_marriage
check("luck after marriage", [(lm(h, True) or {}).get("tier") for h in range(1, 13)] == [None, None, "A", None, "C", "A", "A", None, "C", "A", "A", None]
      and lm(5) is None and lm(9) is None and lm(10)["tier"] == "A")
# 28 Dec 2026: Tajika Neelakanthi's own year-chart ways (fallback), the edition's worked example: Sun 11s 0d 4m 28s,
# Jupiter enemy, Venus and Saturn neutral, Moon friend -> 7.5 + 15.56 + 7.5 + 5 + 3.75
_TJ = _RM.tajika_relation
_so = {"Sun": 11, "Moon": 7, "Jupiter": 2, "Venus": 0, "Saturn": 0}
check("tajika friendship by place", [_TJ("Sun", p, _so) for p in ("Jupiter", "Venus", "Moon", "Sun")] == ["enemy", "neutral", "friend", "own"])
check("tajika decanates", [_RM.tajika_decanate_lord(x) for x in (5, 15, 25, 35, 45, 55, 330.07)] == ["Mars", "Sun", "Venus", "Mercury", "Moon", "Saturn", "Saturn"])
check("tajika hadda table", all(t[-1][1] == 30 and sorted(l for l, _ in t) == ["Jupiter", "Mars", "Mercury", "Saturn", "Venus"] for t in _RM.HADDA_TN)
      and [i for i in range(12) if _RM.HADDA_TN[i] != _RM.HADDA[i]] == [2, 8] and _RM.hadda_lord(330.07, _RM.HADDA_TN) == "Venus")
_e, _t = (_RM.tajika_balas(b84, w)["Pancha Vargeeya Bala"]["planets"] for w in ("engine", "tajika"))
check("tajika way leaves exaltation strength and the default alone", all(_e[p]["uchcha"] == _t[p]["uchcha"] for p in _e) and _e != _t
      and _RM.tajika_balas(b84)["Pancha Vargeeya Bala"]["planets"] == _e)
_ov = _RM._base
_RM._base = lambda b: dict(_ov(b), lon=dict(_ov(b)["lon"], Sun=330 + 4 / 60 + 28 / 3600), so=dict(_ov(b)["so"], **_so))
_s = _RM.tajika_balas(b84, "tajika")["Pancha Vargeeya Bala"]["planets"]["Sun"]
_RM._base = _ov
check("tajika worked example", (_s["kshetra"], _s["hadda"], _s["drekkana"], _s["navamsa"]) == (7.5, 7.5, 5.0, 3.75) and abs(_s["total"] - 39.31) < 0.02, _s)

# Bhava Kutuhalam 15 on made-up charts: Aries lagna, Saturn (lord of 10 and 11) and its opposites
import classical_match as _cm
_Ch = _cm.Chart
_bk = json.load(open(os.path.join(ROOT, "rules", "coded", "bhava_kutuhalam_c.json")))["entries"]
def _on(n, md=None, **sg):
    pos = dict(Sun=0, Moon=1, Mars=2, Mercury=0, Jupiter=8, Venus=1, Saturn=6, Rahu=5, Ketu=11); pos.update(sg)
    v = _bk["bhava_kutuhalam_c_" + n]["cond"]
    return all(_cm.atom(_Ch(pos, 0, md=md), a) if not set(a) & {"any", "all", "not"} else _walk(_Ch(pos, 0, md=md), a) for a in (v if isinstance(v, list) else [v]))
def _walk(c, a):
    if isinstance(a, list): return all(_walk(c, x) for x in a)
    k, v = next(iter(a.items()))
    return any(_walk(c, x) for x in v) if k == "any" else all(_walk(c, x) for x in v) if k == "all" else (not _walk(c, v)) if k == "not" else _cm.atom(c, a)
check("BK 15.50 gains", _on("15_49") and not _on("15_50") and _on("15_50", Saturn=0) and _on("15_50", Saturn=5) and not _on("15_49", Saturn=5))
check("BK 15.43 work", not _on("15_43") and _on("15_43", Saturn=0) and _on("15_43", Saturn=7))
check("BK 15.32 marriage", not _on("15_33") and _on("15_33", Venus=6, Jupiter=2) and not _on("15_33", Venus=5, Jupiter=2))
check("BK 16 periods", _on("16_14", md="Saturn") and not _on("16_14", md="Mars") and _on("16_15", md="Jupiter") and _on("16_35", md="Jupiter") and not _on("16_35", md="Jupiter", Jupiter=9))

# 27 Dec 2026: mirror house, and Bhava Kutuhalam 1, 3, 6, 9
check("mirror house", [L.mirror_house(h)["mirror"] for h in range(1, 13)] == [1, 3, 5, 7, 9, 11, 1, 3, 5, 7, 9, 11])
import random as _rnd
_be = json.load(open(os.path.join(ROOT, "rules", "coded", "bhava_kutuhalam_e.json")))["entries"]
def _fc(female=True, lagna=0, llon=None, **lon):
    base = dict(Sun=5, Moon=35, Mars=65, Mercury=10, Jupiter=245, Venus=40, Saturn=185, Rahu=155, Ketu=335); base.update(lon)
    from chart import navamsa_sign as _nv
    ll = lagna * 30 + 1 if llon is None else llon
    return _CE.FullChart({p: int(x // 30) for p, x in base.items()}, int(ll // 30), nav={p: _nv(x) for p, x in base.items()},
                         nav_lagna=_nv(ll), lon=base, lagna_lon=ll, female=female, md="none", ad="none")
_ev = lambda n, c: _CE.evaluate(_be["bhava_kutuhalam_e_" + n], c)
check("BK 9.15 Jupiter 7th", _ev("9_15_a", _fc(lagna=2)) is True and _ev("9_15_a", _fc(lagna=2, female=False)) is False and _ev("9_15_b", _fc(lagna=9, Jupiter=95)) is True)
check("BK 9.34 trimsamsa", _ev("9_34_mercury", _fc(Moon=30 + 8)) is True and _ev("9_34_jupiter", _fc(Moon=30 + 15)) is True and _be["bhava_kutuhalam_e_9_34_jupiter"]["advisable"] is False and _ev("9_34_mercury", _fc(Moon=30 + 15)) is False)
def _one(lon, lag, v):         # each sign group fires exactly one of its five trimsamsa rows for the Moon
    c = _fc(Moon=lon, llon=lag)
    return sum(_ev(f"9_{v}_{p}", c) is True for p in ("mars", "saturn", "jupiter", "mercury", "venus"))
_r = _rnd.Random(3)
check("BK 9.33-39 one row each", all(_one(s * 30 + _r.uniform(0, 29.9), (s * 30 + 120) % 360 + 1, v) == 1
      for v, ss in {33: (0, 7), 34: (1, 6), 35: (2, 5), 36: (3,), 37: (4,), 38: (8, 11), 39: (9, 10)}.items() for s in ss for _ in range(8)))
_cv = json.load(open(os.path.join(ROOT, "rules", "classical_placements.json")))["vocab"]
check("BK held rules carry no client trait", not [k for k, e in _be.items() if not e["advisable"] for t in e.get("traits", []) if (_cv.get(t["key"]) or {}).get("client")])
check("BK ch.3 and 6 held back", all(e["advisable"] is False for k, e in _be.items() if k.startswith(("bhava_kutuhalam_e_3_", "bhava_kutuhalam_e_6_"))))

# 29 Dec 2026: Tajika corrections and Hayanaratna 2 and 5
import annual as _AN, tajika_more as _TM, rare_more as _RM
check("tri-rashi lords", _AN.TRI_RASHI[8:] == [("Saturn", "Saturn"), ("Mars", "Mars"), ("Jupiter", "Jupiter"), ("Moon", "Moon")] and _AN.TRI_RASHI[7] == ("Mars", "Venus"))
check("muntha houses", sorted(_AN.MUNTHA_GOOD) == [1, 2, 3, 5, 9, 10, 11])
from chart import BirthData as _BD, SIGNS as _S, SIGN_LORD as _SL
_b, _seen = _BD(1990, 3, 14, 6, 30, 5.5, 28.61, 77.21), {}
_acts = []
for _y in range(2000, 2024):
    _v = _AN.varshaphal(_b, _y); _seen[_v["muntha_house"]] = _v["muntha_reading"]
    _vl = _S.index(_v["varsha_lagna"])
    check(f"tri-rashi in chart {_y}", _v["year_lord_candidates"]["tri_rashi_pati"] == _AN.TRI_RASHI[_vl][0 if _v["_day"] else 1])
    _yb = _TM.year_balas(_b, _y)
    check(f"year lord grade {_y}", _yb["year_lord_grade"] == _TM.year_lord_grade(_yb["pancha_vargiya"][_yb["year_lord_by_pancha_vargiya"]]["vimshopaka_of_20"]))
    check(f"acting lord {_y}", _yb["year_lord_by_pancha_vargiya"] == "Moon" or (_yb["acting_lord"], _yb["acting_why"]) == (_yb["year_lord_by_pancha_vargiya"], ""))
    _pv = _RM.tajika_balas(_v["_birth"], "tajika")["Pancha Vargeeya Bala"]["planets"]; _c = _v["year_lord_candidates"].values()
    _P = {p["name"]: int(p["longitude"] // 30) for p in _v["_chart"]["planets"]}
    _see = [p for p in _c if (_vl - _P[p]) % 12 + 1 not in (2, 6, 8, 12)]
    _want = max(_see or _c, key=lambda p: _pv[p]["vimshopaka_of_20"]) if not _see or max(_pv[p]["vimshopaka_of_20"] for p in _c) >= 5 else _v["year_lord_candidates"]["muntha_lord"]
    check(f"year lord by the texts' strength {_y}", _v["year_lord"] == _want == _yb["year_lord_by_pancha_vargiya"] and _v["year_lord_shadbala"] in _c)
    _acts.append((_v["year_lord"], _TM.year_balas(_b, _y, "engine")["year_lord_by_pancha_vargiya"], _v["year_lord_shadbala"]))
check("the fallbacks differ in some years", any(a != e for a, e, _ in _acts) and any(a != s for a, _, s in _acts))
check("muntha reading", all((_seen[h] == "growth year") == (h not in (4, 6, 7, 8, 12)) for h in _seen) and {4, 7} & set(_seen) and {2, 3} & set(_seen))
check("grade limits", [_TM.year_lord_grade(x) for x in (4.9, 5, 6, 6.1, 12, 12.1)] == ["powerless", "little", "little", "middling", "middling", "full"])
def _mc(**lon):
    base = dict(Sun=100, Moon=35, Mars=101, Mercury=102, Jupiter=103, Venus=104, Saturn=105); base.update(lon)
    return {"planets": [{"name": p, "longitude": x, "retrograde": False} for p, x in base.items()]}
check("Moon rule: tri-rashi", _TM.moon_rule(_mc(), "Moon")[0] == "Moon")
check("Moon rule: closest link", _TM.moon_rule(_mc(Jupiter=157, Saturn=220), "Venus")[0] == "Jupiter")     # Moon 5 deg Taurus, Jupiter 7 deg Virgo, Saturn 10 deg Scorpio
check("Moon rule: past link does not count", _TM.moon_rule(_mc(Moon=60 + 28, Jupiter=120 + 22, Sun=10, Mars=11, Mercury=12, Venus=13, Saturn=14), "Venus")[0] == "Mercury")
check("Moon rule: own sign", _TM.moon_rule(_mc(Moon=118, Sun=10, Mars=11, Mercury=12, Jupiter=13, Venus=14, Saturn=15), "Venus")[0] == "Moon")
_hr = json.load(open(os.path.join(ROOT, "rules", "coded", "hayanaratna.json")))["entries"]
check("Hayanaratna held back", all(not e["advisable"] for k, e in _hr.items() if k.startswith(("hayanaratna_5_12_", "hayanaratna_5_15_"))))
check("Hayanaratna held rules carry no client trait", not [k for k, e in _hr.items() if not e["advisable"] for t in e.get("traits", []) if (_cv.get(t["key"]) or {}).get("client")])

# 30 Dec 2026: Hayanaratna 3 and 4 (worked examples from the texts)
import sahams_more as _SM
def _yc(asc, **lon):
    base = dict(Sun=0, Moon=0, Mars=0, Mercury=0, Jupiter=0, Venus=0, Saturn=0, Rahu=0, Ketu=180); base.update(lon)
    return {"lagna": {"longitude": asc, "sign": _S[int(asc // 30)]},
            "planets": [{"name": p, "longitude": x % 360, "retrograde": False} for p, x in base.items()]}
_yg = lambda v, a, b: {y["yoga"] for y in _AN.tajika_yogas(v) if set(y["between"]) == {a, b}}
_lk = lambda v, a, b, *w: _AN._tajika_link({p["name"]: p for p in v["planets"]}, a, b, *w)
# Samjna Tantra 2.26-27: Virgo lagna, Mercury Leo 10, Jupiter Pisces 12, Moon Sagittarius (or Taurus) 11
for _m in (251, 252, 41, 42):
    check(f"Nakta example {_m}", _yg(_yc(155, Mercury=130, Jupiter=342, Moon=_m, Sun=105, Mars=65, Venus=95, Saturn=20), "Mercury", "Jupiter") == {"Nakta"})
check("Nakta beyond orb (Yadava 6.15)", "Nakta" in _yg(_yc(335, Jupiter=342, Mercury=152, Moon=97, Sun=130, Mars=65, Venus=125, Saturn=28), "Jupiter", "Mercury"))
check("no Nakta when the Moon reaches both", "Nakta" not in _yg(_yc(155, Mercury=130, Jupiter=342, Moon=245, Sun=105, Mars=65, Venus=95, Saturn=20), "Mercury", "Jupiter"))
# Samjna Tantra 2.29-30: Libra lagna, Venus Aries 16, Moon Taurus 6, Jupiter Cancer 10
check("Yamaya example", _yg(_yc(185, Venus=16, Moon=36, Jupiter=100, Sun=355, Mercury=1, Mars=200, Saturn=140), "Venus", "Moon") == {"Yamaya"})
# Yadava 6.20: Virgo lagna, Mercury 10, Jupiter Pisces 17, Mars Gemini 11, or behind at 9: Manau both ways
for _m in (71, 69):
    check(f"Manau example {_m}", "Manau" in _yg(_yc(155, Mercury=160, Jupiter=347, Mars=_m, Moon=28, Sun=140, Venus=125, Saturn=118), "Mercury", "Jupiter"))
check("no Manau without Mars", "Manau" not in _yg(_yc(155, Mercury=160, Jupiter=347, Mars=29, Moon=28, Sun=140, Venus=125, Saturn=118), "Mercury", "Jupiter"))
# Kamboola by the lord of the matter only: Aries lagna, Mars 20 and Sun 17 Aries, Moon Cancer 14 (Samjna Tantra 2.48); then a Moon that has passed Sun but not Mars
_kb = dict(Mars=20, Sun=17, Mercury=350, Venus=340, Jupiter=65, Saturn=215)
check("Kamboola example", "Kamboola" in _yg(_yc(2, Moon=104, **_kb), "Mars", "Sun") and "Kamboola" in _yg(_yc(2, Moon=108.5, **_kb), "Mars", "Sun") and "Kamboola" not in _yg(_yc(2, Moon=112, **_kb), "Mars", "Sun"))
check("Kamboola by the matter's lord alone", "Kamboola" in _yg(_yc(122, Moon=104, Mars=20, Sun=17, Mercury=350, Venus=340, Jupiter=65, Saturn=215), "Sun", "Mars") and "Kamboola" in _yg(_yc(122, Moon=108.5, Mars=20, Sun=17, Mercury=350, Venus=340, Jupiter=65, Saturn=215), "Sun", "Mars"))
check("aspect by sign", _lk(_yc(5, Sun=1, Moon=119), "Sun", "Moon") is None and _lk(_yc(5, Sun=10, Moon=105), "Sun", "Moon")["aspect"] == 90 and _lk(_yc(5, Sun=105, Moon=10), "Sun", "Moon")["aspect"] == 270)
_P = {p["name"]: p for p in _yc(5, Mars=226, Sun=122)["planets"]}
check("itthasala points example", _TM.link_points(_P, "Sun", "Mars") == {"points": 1.33, "applying": True, "days": 168} and _AN._tajika_link(_P, "Sun", "Mars") is None)
check("isarapha points", _TM.link_points({**_P, "Sun": {"longitude": 141}}, "Sun", "Mars")["points"] == round(20 * 5 / 15, 2))
_lp = lambda f, sl, **k: _TM.link_points({"Moon": {"longitude": f, **k}, "Saturn": {"longitude": sl}}, "Moon", "Saturn")
check("equal degrees are a full ithasala", _lp(12, 12) == {"points": 20.0, "applying": True, "days": 0} and _lp(12.5, 12)["applying"] and not _lp(13, 12)["applying"])
check("retrograde swifter planet turns it round", _lp(14, 12, retrograde=True)["applying"] and not _lp(10, 12, retrograde=True)["applying"])
# Hayanaratna 3.13: Leo lagna, Sun Libra 7, Saturn Aries 9, Mars Aries 6: help through another
_dd = _yc(125, Sun=187, Saturn=9, Mars=6, Moon=45, Mercury=170, Venus=230, Jupiter=310)
for _p in _dd["planets"]:
    _p["dignity"] = {"Sun": "debilitated", "Saturn": "debilitated", "Mars": "moolatrikona_sign"}.get(_p["name"])
check("Dutthottha example", _yg(_dd, "Sun", "Saturn") == {"Dutthottha-davira"})
# Samjna Tantra 2.58-60: Leo lagna, Sun Aries 8, Mars Aquarius 12, Moon last degree of Virgo, Saturn exalted in Libra
def _gk(dig, **k):
    v = _yc(125, **{**dict(Sun=8, Mars=312, Moon=179.5, Saturn=183, Mercury=350, Venus=20, Jupiter=46), **k})
    for p in v["planets"]: p["dignity"] = dig if p["name"] == "Saturn" else None
    return {y["yoga"] for y in _AN.tajika_yogas(v) if y["between"] == ["Moon"]}
check("Gairi-kamboola example", _gk("exalted") == {"Gairi-kamboola"} and _gk(None) == {"Khallasara"} and _gk("exalted", Moon=165) != {"Gairi-kamboola"})
check("fortune, day and night examples", round(_SM.saham_table(_yc(250, Sun=128 + 1 / 6, Moon=192 + 1 / 6), True)["Punya"], 6) == 344 and round(_SM.saham_table(_yc(74, Sun=128 + 1 / 6, Moon=192 + 1 / 6), False)["Punya"], 6) == 10)
check("fortune without the extra sign", round(_SM.saham_table(_yc(250, Sun=128 + 1 / 6, Moon=192 + 1 / 6), True, False)["Punya"], 6) == 314)
_st = _SM.saham_table(_yc(5, Sun=100, Moon=40, Mars=200, Mercury=90, Jupiter=250, Venus=70, Saturn=300), True)
check("ability when Mars rules the lagna", _st["Samartha"] == _AN.saham_point(250, 200, 5) and _st["Daridra"] == _st["Punya"] and _st["Gaurava"] == _AN.saham_point(250, 40, 100))
_same = {"Punya (fortune)": "Punya", "Yasas (fame)": "Yasas", "Mahatmya (greatness)": "Mahatmya", "Samartha (ability)": "Samartha", "Karma (work)": "Karma",
         "Artha (money)": "Artha", "Paradesa (abroad)": "Paradesha", "Labha (gains)": "Labha", "Vanik (trade)": "Vanik", "Vidya (learning)": "Vidya"}
for _y in range(2000, 2012):
    _v = _AN.varshaphal(_b, _y); _c, _d = _v["_chart"], _v["_day"]
    _t, _e, _f = _SM.saham_table(_c, _d), _AN.sahams(_c, _d), _AN.sahams(_c, _d, "tajika_neelakanthi")
    check(f"two saham tables agree {_y}", all(_e[k]["sign"] == _S[int(_t[m] // 30)] for k, m in _same.items())
          and _f["Mitra (friends)"]["sign"] == _S[int(_t["Mitra"] // 30)] and _f["Asha (hopes)"]["sign"] == _S[int(_t["Asha"] // 30)])
    _n = _AN.sahams(_c, _d, "no_extra_sign")
    check(f"no extra sign {_y}", all((_S.index(_e[k]["sign"]) - _S.index(_n[k]["sign"])) % 12 in (0, 1) for k in ("Vidya (learning)", "Karma (work)", "Artha (money)")))
_w = _yc(5, Sun=200, Moon=150, Mars=65, Mercury=215, Jupiter=250, Venus=310, Saturn=75, Rahu=95, Ketu=275)
_r1 = _SM.saham_reading(_w, True, "Karma", 70.0)      # Gemini: Mars and Saturn inside, Jupiter opposite, lord Mercury in the 8th
check("saham strength", _r1["grade"] == "middling" and _r1["lord_ok"] is False and "Jupiter" in _r1["helped_by"] and {"Mars", "Saturn"} <= set(_r1["hurt_by"]))
_r2 = _SM.saham_reading(_yc(5, Sun=75, Moon=50, Mars=70, Mercury=20, Jupiter=245, Venus=130, Saturn=65, Rahu=95, Ketu=275), True, "Karma", 70.0)
check("trouble first, good later", _r2["order"] == "trouble first, good later" and _r2["grade"] == "strong")
check("held and reversed sahams", {"Mrityu", "Roga", "Vivaha", "Putra", "Bandhana"} <= _SM.HELD and _SM.saham_reading(_w, True, "Roga")["reversed"] and not {"Karma", "Punya", "Artha"} & _SM.HELD and _SM.REVERSED <= _SM.HELD <= set(_SM.SAHAMS))

# 31 Dec 2026: Hayanaratna 6 (the twelve houses of the year chart)
import year_houses as _YH
_y1 = _yc(5, Sun=335, Moon=100, Mars=65, Mercury=340, Jupiter=95, Venus=40, Saturn=155, Rahu=215, Ketu=35)      # Aries lagna, made-up chart
_h2 = _YH.house_state(_y1, 2)      # Taurus: Venus (its lord) and Ketu sit there; Jupiter and Moon from Cancer, Sun and Mercury from Pisces, Saturn from Virgo see it
check("house state", set(_h2["helped_by"]) == {"Venus", "Jupiter", "Moon", "Mercury"} and set(_h2["hurt_by"]) == {"Sun", "Saturn", "Ketu"} and _h2["state"] == "good")
check("house lord at home raises its house", _h2["lord"] == "Venus" and _h2["lord_raises_from"] == ["house"] and _h2["lord_lowers_from"] == [])
_h6 = _YH.house_state(_y1, 6)      # Saturn sits in the 6th: helps, as the Tajika authors say
check("sixth house turned round for planets in it", "Saturn" in _h6["helped_by"] and _h6["lord"] == "Mercury" and _h6["lord_lowers_from"] == ["lagna"])
check("no aspect to the next sign", "Mars" not in _h2["helped_by"] + _h2["hurt_by"])
check("Moon by tithi", [_YH.moon_is_benefic(0, m) for m in (89, 90, 180, 269, 270)] == [False, True, True, True, False])
check("travel direction", _YH.travel_direction(_y1, {"Mars": 5, "Venus": 9}) == "south" and _YH.travel_direction(_y1, {"Mars": 9, "Jupiter": 9}) == "north"
      and _YH.travel_direction(_y1, {"Mars": 9, "Venus": 9}) == "east" and _YH.travel_direction(_y1, {}) == "east")
_y2 = _yc(5, Sun=335, Moon=200, Mars=100, Mercury=340, Jupiter=95, Venus=40, Saturn=155)
check("equal travel planets in angles", _YH.travel_direction(_y2, {"Mars": 9, "Jupiter": 9}) == "north" and _YH.travel_direction(_y2, {"Moon": 9, "Jupiter": 9}) == "unclear")
_h6r = {k: e for k, e in _hr.items() if k.startswith("hayanaratna_6_")}
_pk = lambda b, p, h: [e for k, e in _h6r.items() if k.startswith(f"hayanaratna_6_{h + 1}_{b}_{p.lower()}")]
check("both planet-in-house lists complete", all(_pk(b, p, h) for b in ("pk", "mn") for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu") for h in range(1, 13)))
_v = _AN.varshaphal(_b, 2010)["_chart"]
_sh, _al = _YH.house_lines(_v), _YH.house_lines(_v, include_held=True)
check("year house lines", _sh and all(not x["held"] for x in _sh) and {x["id"] for x in _sh} < {x["id"] for x in _al})
_asc = int(_v["lagna"]["longitude"] // 30)
check("each line fits its planet's house", all(f"in house {(int(next(p['longitude'] for p in _v['planets'] if p['name'] == x['planet']) // 30) - _asc) % 12 + 1}:" in x["text"] for x in _al))
check("every planet has a line from each book", all(any(x["planet"] == p and b in x["id"] for x in _al) for p in ("Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu") for b in ("_pk_", "_mn_")))
check("no death, birth or marriage forecast is shown", not [r["id"] for r in json.load(open(os.path.join(ROOT, "rules", "corpus", "hayanaratna.json")))["rules"]
      if r["id"].startswith("hayanaratna_6_") and r["advise"] and __import__("re").search(r"\bdeath|\bdies\b|child is born|children come|children increase|happiness from children, money|a spouse|spouse is found|wedding takes|good health|pregnan", r["content"])])

# 1 Jan 2027: Hayanaratna 7 (periods inside the year), the text's own examples
import year_periods as _YP
from datetime import datetime as _DT, date as _DA
_dms = lambda d, m=0, s=0: d + m / 60 + s / 3600
_near = lambda got, want, tol=0.02: len(got) == len(want) and all(a == p and abs(x - y) <= tol for (a, x), (p, y) in zip(got, want))
_ex = {"Mercury": _dms(2, 18, 24), "Sun": _dms(9, 36, 59), "Venus": _dms(16, 36, 26), "Jupiter": _dms(19, 23, 37), "Mars": _dms(19, 57, 8), "Saturn": _dms(21, 57, 3), "Moon": _dms(28, 16, 31)}
_raw = __import__("points_more").patyayini(_ex, _dms(8, 53, 2), _DT(2000, 1, 1)); _tot = sum(x["days"] for x in _raw)
check("patyayini example 7.1", _near([(x["lord"], x["days"] / _tot * 360) for x in _raw], [("Mercury", 29.37), ("Lagna", 83.74), ("Sun", 9.33), ("Venus", 89.01), ("Jupiter", 35.48), ("Mars", 7.11), ("Saturn", 25.45), ("Moon", 80.52)], 0.1))
check("aspect periods example 7.3", _near(_YP.aspect_periods({"Saturn": 10, "Moon": 40, "Sun": 50, "Jupiter": 20, "Mercury": 30}), [("Sun", 120), ("Moon", 96), ("Mercury", 72), ("Jupiter", 48), ("Saturn", 24)])
      and _near(_YP.aspect_periods({"Sun": 40, "Mars": 25, "Venus": 15, "Moon": 10}, 30), [("Sun", 13.33), ("Mars", 8.33), ("Venus", 5), ("Moon", 3.33)]))
_sv = 360 / 7
check("hour periods example 7.4", _near(_YP.hour_periods("Venus", _dms(3, 3)), [("Mercury", _dms(40, 6, 51)), ("Moon", _sv), ("Saturn", _sv), ("Jupiter", _sv), ("Mars", _sv), ("Sun", _sv), ("Venus", _sv), ("Mercury", _dms(11, 18, 51))]))
check("hadda periods example 7.5", _near(_YP.hadda_periods(120 + _dms(8, 53, 10)), [("Venus", _dms(25, 22)), ("Saturn", 84), ("Mercury", 72), ("Mars", 72), ("Jupiter", 72), ("Venus", _dms(34, 38))]))
_HT = """Ju 72 Ve 72 Me 96 Ma 60 Sa 60/Ve 96 Me 72 Ju 96 Sa 60 Ma 36/Me 72 Ve 72 Ju 60 Ma 84 Sa 72/Ma 84 Ve 72 Me 72 Ju 84 Sa 48/Ju 72 Ve 60 Sa 84 Me 72 Ma 72/Me 84 Ve 120 Ju 48 Ma 84 Sa 24
Sa 72 Me 96 Ju 84 Ve 84 Ma 24/Ma 84 Ve 48 Me 96 Ju 60 Sa 72/Ju 144 Ve 60 Me 48 Ma 60 Sa 48/Me 84 Ju 84 Ve 96 Sa 48 Ma 48/Me 84 Ve 72 Ju 84 Ma 60 Sa 60/Ve 144 Ju 48 Me 36 Ma 108 Sa 24""".replace("\n", "/").split("/")
check("hadda table 7.5, all twelve signs", all(" ".join(f"{p[:2]} {d:.0f}" for p, d in _YP.hadda_periods(30 * i)) == _HT[i] for i in range(12)))
check("natural periods example 7.6", _near(_YP.natural_periods("Mars", 240 + _dms(19, 57, 8)), [("Mars", _dms(2, 0, 35)), ("Mercury", 27), ("Venus", 60), ("Jupiter", 54), ("Sun", 60), ("Saturn", 150), ("Moon", 3), ("Mars", _dms(3, 59, 25))]))
_ro = 40 + 40 / 3 * 2 / 3      # Rohini, 40 of 60 ghatis gone; the eighth year
check("mudda example 7.9", _near(_YP.mudda(_ro, 7), [("Venus", 20), ("Sun", 18), ("Moon", 30), ("Mars", 21), ("Rahu", 54), ("Jupiter", 48), ("Saturn", 57), ("Mercury", 51), ("Ketu", 21), ("Venus", 40)]))
check("mudda first years 7.9", [_YP.mudda(_ro, n)[0][0] for n in (0, 1, 2)] == ["Moon", "Mars", "Rahu"])
check("mudda sub-periods table 7.9", _near(_YP.mudda_subs("Moon")[:3], [("Moon", 4), ("Mars", 2.5), ("Rahu", 3.5)]) and _near(_YP.mudda_subs("Venus")[-1:], [("Ketu", 5)]) and all(abs(sum(x for _, x in _YP.mudda_subs(p)) - d) < 1e-9 for p, d in _YP.MUDDA))
check("Balarama example 7.10", _near(_YP.balarama(280 / 3 + 40 / 3 * 0.2), [("Sun", 9), ("Moon", 50), ("Mars", 26.67), ("Mercury", 56.67), ("Saturn", 33.33), ("Jupiter", 63.33), ("Rahu", 40), ("Venus", 70), ("Sun", 11)]))
check("Balarama stars", [_YP.balarama(x)[0][0] for x in (67, 121, 161, 214, 254, 278, 281, 294, 334, 0, 27, 66)] == ["Sun", "Moon", "Mars", "Mercury", "Saturn", "Saturn", "Saturn", "Jupiter", "Rahu", "Rahu", "Venus", "Venus"])
check("Mahadeva stars", [_YP.mahadeva(k * 40 / 3 + 1)[0][0] for k in (5, 7, 8, 11, 14, 17, 20, 23, 26, 1, 2, 4)] == ["Sun", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Ketu", "Venus", "Venus"])
check("every system fills the year", all(abs(sum(d for _, d in x) - 360) < 1e-6 for l in range(0, 360, 7) for x in (_YP.mudda(l, 5), _YP.mahadeva(l), _YP.balarama(l), _YP.hadda_periods(l), _YP.hour_periods("Sun", l / 6), _YP.natural_periods("Venus", l))))
check("lagna period by decanate", [_YP.lagna_period_tone(x) for x in (5, 15, 25, 35, 45, 55, 65, 75, 85)] == ["good", "middling", "poor", "bad", "good", "neutral", "bad", "middling", "good"])
check("which system", _YP.systems_to_use({}) == ["tasira"] and _YP.systems_to_use({"moon": True, "birth_moon_lord": True}) == ["natural", "mudda"] and _YP.systems_to_use({}, 0) == ["house tasira"]
      and _YP.systems_to_use({"moon": True}, 7) == ["tasira", "natural"] and _YP.systems_to_use({k: True for k in ("least_degrees", "lagna", "hour_lord", "hadda_lord", "moon", "birth_moon_lord", "year_moon_lord")}, 3) == ["tasira"])
for _yy in range(2001, 2012):
    _s0 = _DT.fromisoformat(_AN.varshaphal(_b, _yy)["return_moment_local"]); _n0 = _DT.fromisoformat(_AN.varshaphal(_b, _yy + 1)["return_moment_local"])
    _m0, _m1 = _AN.mudda_dasha(_b, _yy, _s0), _AN.mudda_dasha(_b, _yy, _s0, "balance")
    _moon = next(p["longitude"] for p in _AN.vedic_chart(_b)["planets"] if p["name"] == "Moon")
    check(f"mudda fills the year {_yy}", all(abs((_DA.fromisoformat(m[-1]["end"]) - _n0.date()).days) <= 1 and all(p["end"] == q["start"] for p, q in zip(m, m[1:])) for m in (_m0, _m1)))
    check(f"mudda two ways agree {_yy}", _near([(x["lord"], x["days"]) for x in _m1], _YP.mudda(_moon, _yy - _b.year)) and _m0[0]["lord"] == _m1[0]["lord"] == _m1[-1]["lord"])
_h7 = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "rules", "corpus", "hayanaratna.json")))["rules"] if r["id"].startswith("hayanaratna_7_")}
_has = lambda k: any(i in _h7 for i in (k + "_g", k + "_h"))
_sevn = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"]
check("period results complete", all(_has(f"hayanaratna_7_7_{a}_{p}_{g}") for p in _sevn for a, gs in (("ts", ("full", "mid", "low", "burnt")), ("vm", ("full", "mid", "low", "lost"))) for g in gs))
check("sub-period results complete", all(_has(f"hayanaratna_7_8_{p}_{q}") for p in _sevn for q in _sevn if p != q) and all(_has(f"hayanaratna_7_10_{p}_{q}") for p, _, _ in [(x[0].lower(), 0, 0) for x in _YP.BALARAMA] for q in [x[0].lower() for x in _YP.BALARAMA]))
check("every period and sub-period reads", all(_YP.period_lines(p, 3 * k + 1, include_held=True) for p in _YP.HALF_GOOD for k in range(5))
      and all(_YP.period_lines(p, 10, sub=q, system="patyayini", include_held=True) for p in _YP.HALF_GOOD for q in _YP.HALF_GOOD))
check("lagna and second Rahu lines are reached", _YP.period_lines("Lagna", 13) and len(_YP.period_lines("Rahu", sub="Rahu", system="mudda", include_held=True)) == 2 and not _YP.period_lines("Saturn", 3, house=11))
_pl = _YP.period_lines("Saturn", 5.5, house=11)
check("weak planet in a helping house gives half", [x["half"] for x in _pl] == [True] and not _YP.period_lines("Saturn", 5.5, house=8) and "sub" not in _pl[0])
check("held period lines stay held", all(not x["held"] for p in _YP.HALF_GOOD for x in _YP.period_lines(p, 13)) and any(x["held"] for x in _YP.period_lines("Venus", 13, include_held=True)))
check("no death, birth, marriage or illness line is shown", not [i for i, r in _h7.items() if r["advise"] and i.endswith("_g") and __import__("re").search(r"\bdeath|child|wife|women|illness|disease|enem|good health|robber|daughter", r["content"])])

# 2 Jan 2027: Hayanaratna 8 (month and day charts)
import month_day as _MD
from datetime import datetime as _DT
# the text's example, p.909-921: born Saturday 2 July 1616, 34;33 ghatis after sunrise at Ajmer, Sagittarius rising, Moon in Dhanishtha; 33rd year from
# Thursday 51;15 ghatis (about 1:41 on 3 July 1648 by local time, p.919), second month from Monday 23;49 ghatis: 31.54 days later
_sh = _BD(1616, 7, 2, 19, 10, 4.975, 26.45, 74.64)
_d1, _d31 = _MD.day_entry(_sh, 1648, 1), _MD.day_entry(_sh, 1648, 31)
_sv = _AN.vedic_chart(_sh)
check("Shah Shuja birth chart", _sv["lagna"]["sign"] == "Sagittarius" and next(p for p in _sv["planets"] if p["name"] == "Moon")["nakshatra_no"] == 23)
check("Shah Shuja year start", abs((_DT.fromisoformat(_d1["entry_local"]) - _DT(1648, 7, 3, 1, 41)).total_seconds()) < 3 * 3600, _d1["entry_local"])
check("Shah Shuja second month", abs((_DT.fromisoformat(_d31["entry_local"]) - _DT.fromisoformat(_d1["entry_local"])).total_seconds() / 86400 - 31.54) < 0.2)
_sun = lambda v: next(p["longitude"] for p in v["planets"] if p["name"] == "Sun")
check("day chart: Sun one degree on", abs((_sun(_MD.day_entry(_b, 2026, 101)["chart"]) - _sun(_MD.day_entry(_b, 2026, 1)["chart"])) % 360 - 100) < 0.01)
check("month start is day 30m + 1", all(_MD.day_entry(_b, 2026, 30 * (m - 1) + 1)["entry_local"][:13] == _TM.masa_pravesh(_b, 2026, m)["entry_local"][:13] for m in (1, 2, 7, 12)))
_ml = {w: _MD.month_lord(_b, 2026, 2, w) for w in ("varsha_tantra", "yadava", "lagna", "ninth")}
check("month lord candidates", len(_ml["varsha_tantra"]["candidates"]) == 6 and set(_ml["varsha_tantra"]["candidates"]) - set(_ml["yadava"]["candidates"]) == {"birth_lagna_lord"}
      and all(x["lord"] in x["candidates"].values() for x in _ml.values()))
_dl = _MD.day_lord(_b, 2026, 300)
check("day lord has seven candidates", len(_dl["candidates"]) == 7 and _dl["lord"] in _dl["candidates"].values())
# p.951-953: Aries haddas 6, 6, 8, 5, 5; inside Jupiter's six days Jupiter, Saturn, Mercury, Ketu, Venus, Sun; inside Venus's Venus, Sun, Moon, Mars, Rahu, Jupiter
_mh = _MD.month_haddas(0)
check("month haddas example", [(x["planet"], x["days"]) for x in _mh] == [("Jupiter", 6), ("Venus", 6), ("Mercury", 8), ("Mars", 5), ("Saturn", 5)]
      and _mh[0]["subs"] == ["Jupiter", "Saturn", "Mercury", "Ketu", "Venus", "Sun"] and _mh[1]["subs"] == ["Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter"])
check("month haddas fill 30 days", all(sum(x["days"] for x in _MD.month_haddas(s)) == 30 for s in range(12)))
check("sub-period tone", [_MD.sub_tone(*x) for x in (("Jupiter", "Venus"), ("Jupiter", "Saturn"), ("Saturn", "Jupiter"), ("Mars", "Saturn"))] == ["good", "hard", "hard", "hard"])
# p.967: remainders 1, 6, 9, 2, 4, 8, 7, 3, 5 for Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu; same star = 1, so 4 + tithi + weekday
check("day period remainders", [_MD.day_period(5, 5, t, 1) for t in (5, 1, 4, 6, 8, 3, 2, 7, 9)] == ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"])
_ms = lambda m, asc=5, **k: _MD.moon_state(_yc(asc, Moon=m, Sun=m - 20), **k)
check("moon states", [_ms(60 + x)["no"] for x in (0, 2.4, 2.5, 29.9)] == [1, 1, 2, 12] and _ms(60 + 8)["state"] == "victory")
check("moon state turned in the eighth", (lambda x: x["turned"] and x["tone"] == "hard" and x["state"] == "love")(_ms(224, 5)) and _ms(74, 5, birth_moon=220.0)["turned"])
check("hard state softened in a benefic's ninth-part", _ms(218, 5)["turned"] and _ms(218, 5)["softened"] and _ms(218, 5)["tone"] == "good")
_h8 = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "rules", "corpus", "hayanaratna.json")))["rules"] if r["ref"].startswith("Hayanaratna 8.")}
check("chapter 8: no death, birth, wife, illness or enemy line is shown", not [i for i, r in _h8.items() if r["advise"] and __import__("re").search(r"\bdeath|child|wife|wives|illness|disease|enem|good health|robber|hunt|prostitut|women|woman|wedding|\bson\b|lovemaking|verse|gloss|uncertain", r["content"])])
check("sixth and twelfth only when asked", not _ms(155, 5)["turned"] and _ms(155, 5, wide=True)["turned"])
# ninth-part links: Aries 5 rising (ninth-part Taurus, Venus); lagna lord Mars at Aries 1 (ninth-part Aries, Mars): X Mars, Y Venus for the 1st
_nl = lambda **k: _MD.ninth_part_links(_yc(5, **{**dict(Mars=1, Venus=121, Moon=61), **k}))[1]
check("ninth-part link good", _nl() == {"lords": ("Mars", "Venus"), "state": "good"})
check("ninth-part link hard", _nl(Venus=91, Moon=181)["state"] == "hard" and _nl(Venus=31)["state"] is None and _nl(Moon=31)["state"] is None)
# 1st house by its own two lords: Y Venus (ninth-part of the lagna), Z Mars (ninth-part Mars stands in)
_ol = lambda **k: _MD.own_lord_links(_yc(5, **{**dict(Mars=1, Venus=121, Moon=61), **k}))[1]["state"]
check("own lords", _ol() == "good" and _ol(Venus=91, Moon=181) == "hard" and _ol(Venus=2, Moon=92) == "hard" and _ol(Venus=2, Moon=3) is None)
_lp2 = _MD.lords_placed(_yc(5, Mars=155, Saturn=160, Jupiter=125, Sun=125, Venus=215, Moon=40, Mercury=65), {"lagna": "Mars", "month": "Jupiter", "year": "Venus", "muntha": "Sun"})
_lpc = _yc(5, Mars=155, Saturn=65, Jupiter=125, Sun=125, Venus=130, Moon=40, Mercury=100)      # Mars in the 6th, Saturn sees it from the 3rd by a square
check("main lords placed", [_lp2[k]["state"] for k in ("lagna", "month", "year")] == ["hard", "good if strong", "hard"] and _lp2["lagna"]["house"] == 6 and _lp2["muntha"]["state"] is None)
check("main lords: day rule wants joining, month rule strength", _MD.lords_placed(_lpc, {"year": "Mars"})["year"]["state"] == "hard" and _MD.lords_placed(_lpc, {"year": "Mars"}, day=True)["year"]["state"] is None
      and _MD.lords_placed(_lpc, {"month": "Jupiter"}, {"month": True})["month"]["state"] == "good" and _MD.lords_placed(_lpc, {"month": "Jupiter"}, {"month": False})["month"]["state"] is None)
check("the Moon as a house's ninth-part lord", _MD.ninth_part_links(_yc(11, Mars=1, Moon=121))[1] == {"lords": ("Mars", "Moon"), "state": "good"})
def _bs(back, front, retro=(), asc=5, **k):
    v = _yc(asc, **{**dict.fromkeys(("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"), 125), **{p: 335 for p in back}, **{p: 35 for p in front}})
    for p in v["planets"]: p["retrograde"] = p["name"] in retro
    return _MD.besieged(v, **k)
check("hemmed in", _bs(("Mars",), ("Saturn",), ("Saturn",)) == "malefics" and _bs(("Mars",), ("Saturn",)) is None and _bs(("Mars",), ("Saturn",), ("Mars", "Saturn")) is None)
check("hemming in cancelled", _bs(("Mars", "Jupiter"), ("Saturn", "Moon"), ("Saturn",)) is None and _bs(("Mars", "Jupiter"), ("Saturn",), ("Saturn",)) == "malefics")
check("hemmed in by degree", _bs(("Mars",), ("Saturn",), ("Saturn",), same_degree=True) == "malefics" and _bs(("Mars",), ("Saturn",), ("Saturn",), asc=9, same_degree=True) is None)
check("hemmed in by benefics", _bs(("Venus",), ("Jupiter",), ("Jupiter",)) == "benefics")
_vt = _MD.house_lines(_MD.day_entry(_b, 2026, 31)["chart"], True)
check("three house lists in a month chart", {i["id"].split("_")[3] for i in _vt} == {"vt", "pk", "mn"} and not any("_vt_" in i["id"] for i in _YH.house_lines(_MD.day_entry(_b, 2026, 31)["chart"], True)))

print("FAIL\n" + "\n".join(fails) if fails else f"nakshatra lore: all checks passed")
sys.exit(1 if fails else 0)
