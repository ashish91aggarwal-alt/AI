"""One register of every named yoga, dosha and special point the engine knows, checked for EVERY chart.

Each name ends up in exactly one bucket:
  present    found in this chart (with why, planets, level)
  absent     checked by the engine, not formed in this chart
  not_built  named in the classics but no rule written yet (shown, so a gap is never silent)
coverage.py lists every present one as a fact to use, and one line saying how many were checked and found absent.
Sources: report_pack (analysis, classical, notes_layer, classical_links) plus the extra rules below
(BPHS 34-41, Phaladeepika 6-7, Saravali, Jataka Parijata 7; popular doshas labelled popular).
"""
from __future__ import annotations
import functools, os, sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(__file__))
from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD
from analysis import analyse

SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
KENDRA, KONA, DUS, UPACHAYA = {1, 4, 7, 10}, {1, 5, 9}, {6, 8, 12}, {3, 6, 10, 11}

# names the engine already checks (report_pack and its parts)
ENGINE_CHECKED = {
 "raja": ["Raja yoga (kendra-kona lords)", "Raja yoga (5th-9th lords)", "Neecha bhanga", "Viparita raja yoga (Harsha)", "Viparita raja yoga (Sarala)", "Viparita raja yoga (Vimala)", "Harsha", "Sarala", "Vimala"],
 "mahapurusha": ["Ruchaka", "Bhadra", "Hamsa", "Malavya", "Shasha"],
 "chandra": ["Gajakesari", "Sunapha", "Anapha", "Durudhara", "Kemadruma", "Adhi yoga", "Chandra-Mangal", "Amala"],
 "surya": ["Vesi", "Vasi", "Ubhayachari", "Budhaditya"],
 "nabhasa": ["Rajju", "Musala", "Nala", "Mala", "Sarpa", "Gada", "Shakata", "Vihaga", "Shringataka", "Hala", "Vajra", "Yava", "Kamala", "Vapi",
             "Yupa", "Shara", "Shakti", "Danda", "Nauka", "Koota", "Chhatra", "Chapa", "Ardhachandra", "Chakra", "Samudra",
             "Vallaki", "Daama", "Paasha", "Kedara", "Shoola", "Yuga", "Gola"],
 "wealth": ["Dhana yoga", "Lakshmi yoga", "Daridra tendency", "Parvata", "Chamara"],
 "parivartana": ["Maha parivartana", "Khala parivartana", "Dainya parivartana"],
 "other": ["Pravrajya (renunciation) tendency"],
 "popular": ["Mangal dosha", "Kaal Sarp", "Guru-chandal", "Angaraka"],
}
# named in the classics, rules written here
EXTRA = ["Maha Dhana", "Bhagya", "Maha Lakshmi", "Kalanidhi", "Swaveeryaddhana (self-earned wealth)", "Akasmika Dhana (sudden money)", "Dhana Nasha (money drain)",
         "Rina (debt pattern)", "Rina Mukti (debt clears)", "Duryoga", "Nirbhagya", "Nisswa", "Maha Viparita", "Maha Raja", "Simhasana", "Rajalakshana", "Khadga",
         "Trilochana", "Go", "Guru Mangala", "Parakrama", "Bhoomi / Griha Prapti (property)", "Uttama Griha", "Bhoomi Labha (land)", "Vahana",
         "Paitrika Sampatti (family property)", "Daridra Bhanga", "Ashtalakshmi (popular)",
         "Kahala", "Shankha", "Bheri", "Mridanga", "Shrinatha", "Kalpadruma (Parijata)", "Saraswati", "Vasumati", "Chatussagara",
         "Mahabhagya", "Pushkala", "Akhanda Samrajya", "Kusuma", "Kurma", "Matsya", "Dharma-Karmadhipati", "Brahma", "Vishnu", "Shiva",
         "Indra", "Ravi", "Gauri", "Bhaskara", "Marud", "Budha", "Shubha kartari (lagna)", "Papa kartari (lagna)",
         "Shubha kartari (Moon)", "Papa kartari (Moon)", "Shakata (Moon-Jupiter)", "Jaimini raja yoga (AK-AmK)",
         "Grahan (popular)", "Shrapit (popular)", "Vish (popular)", "Pitru dosha (popular)"]
# special points and other factors the registry also computes
POINTS = ["Bhrigu Bindu", "Yogi point", "Avayogi", "Duplicate Yogi"]
# named, rule not written yet: kept visible so the gap is known
NOT_BUILT = [  # see yoga_catalogue.py for the full outside list with statuses
"Kakshya (transit sub-division)", "Drig dasha", "Sarvatobhadra chakra", "Tajika sahams in the natal chart",
             "Garuda", "Simhasana", "Chatra (Phaladeepika)", "Sreenatha variants", "Lagnadhi", "Dur yoga", "Nirbhagya"]


def _ctx(b: BirthData, on: str):
    v = vedic_chart(b); r = analyse(b, on)
    asc = SIGNS.index(v["lagna"]["sign"])
    lon = {p["name"]: p["longitude"] for p in v["planets"]}; lon["Asc"] = v["lagna"]["longitude"]
    s = {p: int(l // 30) for p, l in lon.items()}
    h = {p: (s[p] - asc) % 12 + 1 for p in s}
    nav = {p["name"]: SIGNS.index(p["navamsa"]) for p in v["planets"]}
    L = {k: SIGN_LORD[(asc + k - 1) % 12] for k in range(1, 13)}
    P = r["planets"]
    return v, r, asc, lon, s, h, nav, L, P


def _rel_kendra(a, b_, s): return (s[a] - s[b_]) % 12 in (0, 3, 6, 9)


def extra_yogas(b: BirthData, on: str, male: bool = True) -> list[dict]:
    v, r, asc, lon, s, h, nav, L, P = _ctx(b, on)
    out = []
    def add(n, members, why, src, w=0.3, kind="good"):
        out.append({"name": n, "members": members, "why": why, "source": src, "weight": w, "kind": kind})
    strong = lambda p: P[p]["S"] >= 1.0 and P[p]["dignity"] != "debilitated"
    good_place = lambda p: h[p] in KENDRA | KONA or P[p]["dignity"] in ("exalted", "own", "moolatrikona_sign")
    l1 = L[1]
    if _rel_kendra(L[4], L[9], s) and strong(l1): add("Kahala", [L[4], L[9], l1], "4th and 9th lords in kendras from each other, lagna lord strong", "BPHS 36 / Phaladeepika 6")
    if _rel_kendra(L[5], L[6], s) and strong(l1): add("Shankha", [L[5], L[6], l1], "5th and 6th lords in kendras from each other, lagna lord strong", "Phaladeepika 6")
    if all(h[p] in KENDRA for p in ("Venus", "Jupiter", l1)) and strong(L[9]): add("Bheri", ["Venus", "Jupiter", l1, L[9]], "Venus, Jupiter and lagna lord in kendras, 9th lord strong", "Phaladeepika 6")
    if strong(l1) and any(P[p]["dignity"] == "exalted" and h[p] in KENDRA | KONA for p in SEVEN): add("Mridanga", [l1], "lagna lord strong, an exalted planet in a kendra or trine", "BPHS 36 (simplified)")
    if P[L[7]]["dignity"] == "exalted" and h[L[7]] == 10 and s[L[10]] == s[L[9]]: add("Shrinatha", [L[7], L[9], L[10]], "7th lord exalted in the 10th, 10th lord with 9th lord", "Phaladeepika 6")
    d1 = SIGN_LORD[s[l1]]; d2 = SIGN_LORD[s[d1]]; d3 = SIGN_LORD[nav[d2]]
    if all(good_place(x) for x in {l1, d1, d2, d3}): add("Kalpadruma (Parijata)", sorted({l1, d1, d2, d3}), "lagna lord and its chain of sign lords all in kendras, trines or dignity", "BPHS 36")
    if all(h[p] in KENDRA | KONA | {2} for p in ("Jupiter", "Venus", "Mercury")) and P["Jupiter"]["dignity"] in ("own", "exalted", "moolatrikona_sign", "friend"):
        add("Saraswati", ["Jupiter", "Venus", "Mercury"], "Jupiter, Venus, Mercury in kendras, trines or 2nd; Jupiter well placed", "Phaladeepika 6")
    ben = [p for p in ("Jupiter", "Venus", "Mercury") if h[p] in UPACHAYA] + (["Moon"] if h["Moon"] in UPACHAYA else [])
    if len(ben) >= 3: add("Vasumati", ben, "benefics in upachaya houses (3, 6, 10, 11)", "Phaladeepika 6")
    if all(any(h[p] == k for p in SEVEN + ["Rahu", "Ketu"]) for k in KENDRA): add("Chatussagara", [], "all four kendras occupied", "Phaladeepika 6")
    sun_up = (s["Sun"] - asc) % 12 + 1 in (7, 8, 9, 10, 11, 12)
    odd = lambda x: x % 2 == 0
    if male and sun_up and odd(asc) and odd(s["Sun"]) and odd(s["Moon"]): add("Mahabhagya", ["Sun", "Moon"], "day birth, lagna, Sun and Moon in odd signs", "BPHS 36")
    if not male and not sun_up and not odd(asc) and not odd(s["Sun"]) and not odd(s["Moon"]): add("Mahabhagya", ["Sun", "Moon"], "night birth, lagna, Sun and Moon in even signs", "BPHS 36")
    dm = SIGN_LORD[s["Moon"]]
    if s["Moon"] == s[l1] and (h[dm] in KENDRA) and any(h[p] == 1 and strong(p) for p in SEVEN): add("Pushkala", ["Moon", l1, dm], "Moon with lagna lord, their sign lord in a kendra, a strong planet in the lagna", "BPHS 36 (simplified)")
    if any(L[k] == "Jupiter" for k in (2, 5, 11)) and any((s[L[k]] - s["Moon"]) % 12 in (0, 3, 6, 9) for k in (2, 9, 11)) and strong(L[11]):
        add("Akhanda Samrajya", ["Jupiter", L[11]], "Jupiter rules 2/5/11, a lord of 2/9/11 in a kendra from the Moon, 11th lord strong", "Phaladeepika 6")
    if asc in (1, 4, 7, 10) and h["Venus"] in KENDRA and h["Moon"] in KONA and h["Saturn"] == 10: add("Kusuma", ["Venus", "Moon", "Saturn"], "fixed lagna, Venus in kendra, Moon in trine, Saturn in the 10th", "Phaladeepika 6")
    benef = [p for p in ("Jupiter", "Venus", "Mercury") if h[p] in (5, 6, 7)]
    malef = [p for p in ("Sun", "Mars", "Saturn") if h[p] in (1, 3, 11)]
    if len(benef) >= 2 and len(malef) >= 2: add("Kurma", benef + malef, "benefics in 5-7, malefics in 1, 3, 11", "Phaladeepika 6")
    if any(h[p] in (1, 9) for p in ("Sun", "Mars", "Saturn")) and any(h[p] == 5 for p in SEVEN) and any(h[p] in (4, 8) for p in ("Sun", "Mars", "Saturn")):
        add("Matsya", [], "malefics in 1/9 and 4/8, planets in the 5th", "Phaladeepika 6 (simplified)")
    if L[9] != L[10] and (s[L[9]] == s[L[10]] or (s[L[9]] - s[L[10]]) % 12 == 6 or (SIGN_LORD[s[L[9]]] == L[10] and SIGN_LORD[s[L[10]]] == L[9])):
        add("Dharma-Karmadhipati", [L[9], L[10]], "9th and 10th lords together, opposite or exchanging", "BPHS 39")
    if all(_rel_kendra(x, y, s) for x, y in (("Jupiter", L[9]), ("Venus", L[11]))) and _rel_kendra("Mercury", L[1], s):
        add("Brahma", ["Jupiter", "Venus", "Mercury"], "Jupiter and Venus in kendras from 9th and 11th lords, Mercury kendra from lagna lord", "Phaladeepika 6 (simplified)")
    if s[L[9]] == s[L[10]] and h[L[9]] == 2: add("Vishnu", [L[9], L[10]], "9th and 10th lords together in the 2nd", "Phaladeepika 6 (simplified)")
    if h[L[5]] == 9 and h[L[9]] == 10 and h[L[10]] == 5: add("Shiva", [L[5], L[9], L[10]], "5th lord in 9th, 9th lord in 10th, 10th lord in 5th", "Phaladeepika 6")
    if SIGN_LORD[s[L[5]]] == L[11] and SIGN_LORD[s[L[11]]] == L[5] and h["Moon"] == 5: add("Indra", [L[5], L[11], "Moon"], "5th and 11th lords exchange, Moon in the 5th", "Phaladeepika 6")
    if h["Sun"] == 10 and h[L[10]] == 3 and s[L[10]] == s["Saturn"]: add("Ravi", ["Sun", L[10], "Saturn"], "Sun in the 10th, 10th lord in the 3rd with Saturn", "Phaladeepika 6")
    if (s["Mercury"] - s["Sun"]) % 12 == 1 and (s["Moon"] - s["Sun"]) % 12 == 10 and (s["Jupiter"] - s["Moon"]) % 12 in (4, 8):
        add("Bhaskara", ["Sun", "Mercury", "Moon", "Jupiter"], "Mercury 2nd from Sun, Moon 11th from Sun, Jupiter trine from Moon", "Phaladeepika 6")
    if (s["Jupiter"] - s["Venus"]) % 12 in (4, 8) and (s["Moon"] - s["Jupiter"]) % 12 == 4 and h["Sun"] in KENDRA:
        add("Marud", ["Venus", "Jupiter", "Moon", "Sun"], "Jupiter trine from Venus, Moon 5th from Jupiter, Sun in a kendra", "Phaladeepika 6")
    if h["Jupiter"] == 1 and (s["Moon"] - s["Jupiter"]) % 12 in (3, 6, 9) and (s["Rahu"] - s["Moon"]) % 12 == 1:
        add("Budha", ["Jupiter", "Moon", "Rahu"], "Jupiter in lagna, Moon in kendra from it, Rahu 2nd from Moon", "Phaladeepika 6 (simplified)")
    if P[L[10]]["dignity"] in ("exalted", "own") and nav[L[10]] in (EXALT.get(L[10], -1),) and s["Moon"] == s[L[10]]:
        add("Gauri", [L[10], "Moon"], "10th lord dignified and with the Moon", "Phaladeepika 6 (simplified)")
    phase = (lon["Moon"] - lon["Sun"]) % 360
    moon_benefic = 90 <= phase <= 270          # Shukla ashtami to Krishna ashtami (BPHS 3)
    for ref, nm in ((asc, "lagna"), (s["Moon"], "Moon")):
        n2 = [p for p in SEVEN + ["Rahu", "Ketu"] if s[p] == (ref + 1) % 12 and not (nm == "Moon" and p == "Moon")]
        n12 = [p for p in SEVEN + ["Rahu", "Ketu"] if s[p] == (ref - 1) % 12 and not (nm == "Moon" and p == "Moon")]
        benf = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if moon_benefic else set())
        malf = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if moon_benefic else {"Moon"})
        if n2 and n12 and set(n2) <= benf and set(n12) <= benf: add(f"Shubha kartari ({nm})", n2 + n12, f"benefics on both sides of the {nm}", "BPHS / Jaimini (kartari)")
        if n2 and n12 and set(n2) <= malf and set(n12) <= malf: add(f"Papa kartari ({nm})", n2 + n12, f"malefics on both sides of the {nm}", "BPHS / Jaimini (kartari)", -0.3, "hard")
    if (s["Moon"] - s["Jupiter"]) % 12 in (5, 7, 11) and h["Moon"] not in KENDRA: add("Shakata (Moon-Jupiter)", ["Moon", "Jupiter"], "Moon 6th, 8th or 12th from Jupiter, Moon not in a kendra", "Phaladeepika 6", -0.2, "hard")
    from jaimini import jaimini, rashi_aspects
    j = jaimini(v, b.utc(), on)
    ck = {x["karaka"]: x["planet"] for x in j.get("chara_karakas", [])}
    ak, amk = ck.get("Atmakaraka"), ck.get("Amatyakaraka")
    if ak and amk and ak in s and amk in s:
        a_, m_ = s[ak], s[amk]
        if a_ == m_ or (m_ in rashi_aspects(a_) and a_ in rashi_aspects(m_)):
            add("Jaimini raja yoga (AK-AmK)", [ak, amk], f"Atmakaraka {ak} and Amatyakaraka {amk} together or in mutual sign aspect", "Jaimini Upadesa Sutra 1")
    for lum in ("Sun", "Moon"):
        nd = [n for n in ("Rahu", "Ketu") if s[n] == s[lum]]
        if nd: add("Grahan (popular)", [lum] + nd, f"{lum} with {nd[0]}", "popular", -0.1, "popular")
    if s["Saturn"] in (s["Rahu"],): add("Shrapit (popular)", ["Saturn", "Rahu"], "Saturn with Rahu", "popular", -0.1, "popular")
    if s["Saturn"] == s["Moon"]: add("Vish (popular)", ["Saturn", "Moon"], "Saturn with the Moon", "popular", -0.1, "popular")
    pd = [f"Sun with {n}" for n in ("Rahu", "Ketu", "Saturn") if s[n] == s["Sun"]] + [f"{n} in the 9th" for n in ("Rahu", "Ketu") if h[n] == 9]
    if pd: add("Pitru dosha (popular)", ["Sun"], "; ".join(pd) + " (popular rule, no classical source)", "popular", -0.1, "popular")
    return out


HNAME = {1: "Lagnesha", 2: "Dhanesha", 3: "Sahajesha", 4: "Chaturthesha", 5: "Panchamesha", 6: "Shashtesha", 7: "Saptamesha",
         8: "Ashtamesha", 9: "Navamesha", 10: "Dashamesha", 11: "Labhesha", 12: "Vyayesha"}
MALIKA = {1: "Lagna", 2: "Dhana", 3: "Sahaja", 4: "Sukha", 5: "Putra", 6: "Shatru", 7: "Kalatra", 8: "Randhra", 9: "Bhagya", 10: "Karma", 11: "Labha", 12: "Vyaya"}


def family_yogas(b: BirthData, on: str) -> list[dict]:
    """Whole families at once, so no member is forgotten: every house-lord pair link (66 pairs: together, mutual
    aspect, exchange), Malika, Shubha/Papa forms of the Moon and Sun yogas, Sun kartari, Lagnadhi, Shubha/Ashubha,
    Kemadruma bhanga, Nipuna, every planet pair together (yuti), Arudha wealth."""
    from analysis import aspects_of
    from jaimini import jaimini
    v, r, asc, lon, s, h, nav, L, P = _ctx(b, on)
    out = []
    add = lambda n, m, why, src, kind="good": out.append({"name": n, "members": m, "why": why, "source": src, "weight": 0.1, "kind": kind})
    asp = lambda a, t: t in aspects_of(a, s[a])
    for i in range(1, 13):
        for k in range(i + 1, 13):
            a, c = L[i], L[k]
            if a == c: add(f"{HNAME[i]}-{HNAME[k]} (one planet)", [a], f"{a} rules both houses {i} and {k}", "BPHS 34", "pattern"); continue
            how = "together" if s[a] == s[c] else "exchange" if SIGN_LORD[s[a]] == c and SIGN_LORD[s[c]] == a else "mutual aspect" if asp(a, s[c]) and asp(c, s[a]) else ""
            if how:
                # a link, not a yoga by itself: shown for reading, no score (the scored raja/dhana yogas come from the engine rules)
                add(f"{HNAME[i]}-{HNAME[k]} ({i}-{k} lords, {how})", [a, c], f"lord of house {i} ({a}) and lord of house {k} ({c}): {how}", "BPHS 34-41 (lord links)", "pattern")
    occ = {h[p] for p in SEVEN}
    for st in range(1, 13):
        run = [((st + j - 1) % 12) + 1 for j in range(7)]
        if all(x in occ for x in run) and len(occ) == 7:
            add(f"{MALIKA[st]} Malika", SEVEN, f"seven planets in seven houses in a row from house {st}", "Phaladeepika 6")
    benf = {"Jupiter", "Venus", "Mercury"}; malf = {"Mars", "Saturn"}
    phase = (lon["Moon"] - lon["Sun"]) % 360
    for ref, nm, fam in (("Moon", "Moon", ("Sunapha", "Anapha", "Durudhara")), ("Sun", "Sun", ("Vesi", "Vasi", "Ubhayachari"))):
        five = [p for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn") if p != ref]
        n2 = [p for p in five if s[p] == (s[ref] + 1) % 12]; n12 = [p for p in five if s[p] == (s[ref] - 1) % 12]
        tag = fam[2] if n2 and n12 else fam[0] if n2 else fam[1] if n12 else None
        if tag:
            grp = set(n2 + n12)
            q = "Shubha" if grp <= benf else "Papa" if grp <= malf else "Mixed"
            add(f"{q} {tag}", sorted(grp), f"{q.lower()} planets next to the {nm}", "BPHS 37-38", "pattern")
    n2 = [p for p in SEVEN + ["Rahu", "Ketu"] if s[p] == (s["Sun"] + 1) % 12]; n12 = [p for p in SEVEN + ["Rahu", "Ketu"] if s[p] == (s["Sun"] - 1) % 12]
    mb = {"Moon"} if 90 <= phase <= 270 else set()
    if n2 and n12 and set(n2 + n12) <= benf | mb: add("Shubha kartari (Sun)", n2 + n12, "benefics on both sides of the Sun", "BPHS")
    if n2 and n12 and set(n2 + n12) <= malf | {"Rahu", "Ketu"} | ({"Moon"} - mb): add("Papa kartari (Sun)", n2 + n12, "malefics on both sides of the Sun", "BPHS", "hard")
    l68 = [p for p in benf if h[p] in (6, 7, 8)]
    if len(l68) >= 2 and not any(h[p] in (6, 7, 8) for p in malf | {"Sun"}): add("Lagnadhi", l68, "benefics in 6, 7, 8 from lagna, no malefic there", "BPHS 37")
    in1 = [p for p in SEVEN if h[p] == 1]
    if in1 and set(in1) <= benf | ({"Moon"} if 90 <= phase <= 270 else set()): add("Shubha (lagna)", in1, "only benefics in the lagna", "Phaladeepika 6")
    if in1 and set(in1) <= malf | {"Sun"}: add("Ashubha (lagna)", in1, "only malefics in the lagna", "Phaladeepika 6", "hard")
    km = r.get("yogas", [])
    if any(y["yoga"] == "Kemadruma" and y.get("cancelled_because") for y in km): add("Kemadruma bhanga", ["Moon"], "Kemadruma cancelled", "BPHS 37")
    if s["Sun"] == s["Mercury"] and abs((lon["Sun"] - lon["Mercury"] + 180) % 360 - 180) >= 4: add("Nipuna (Budhaditya, Mercury not combust)", ["Sun", "Mercury"], "Sun and Mercury together, Mercury clear of the Sun", "popular / Phaladeepika")
    nine = SEVEN + ["Rahu", "Ketu"]
    for i, a in enumerate(nine):
        for c in nine[i + 1:]:
            if s[a] == s[c] and {a, c} != {"Rahu", "Ketu"}: add(f"{a}-{c} yuti", [a, c], f"{a} and {c} in the same sign (house {h[a]})", "conjunction (Phaladeepika 18)", "pattern")
    j = jaimini(v, b.utc(), on)
    al = SIGNS.index(j["arudha_padas"]["AL"]["sign"])
    near = [p for p in SEVEN if (s[p] - al) % 12 in (1, 10)]
    if [p for p in near if p in benf]: add("Arudha Dhana (benefic 2nd/11th from AL)", near, "benefics 2nd or 11th from the arudha lagna", "Jaimini")
    a11, a12 = SIGNS.index(j["arudha_padas"]["A11"]["sign"]), SIGNS.index(j["arudha_padas"]["A12"]["sign"])
    add(f"A11-A12 relation ({(a12 - a11) % 12 + 1} from A11)", [], "gains vs losses image: kendra/trikona = earns more than spends", "Jaimini", "pattern")
    return out


def money_property_yogas(b: BirthData, on: str) -> list[dict]:
    """Second batch (career, money, debt, property), from Jataka Parijata 7, BPHS 41-42, Phaladeepika 6. Simplified where marked."""
    from analysis import aspects_of
    v, r, asc, lon, s, h, nav, L, P = _ctx(b, on)
    out = []
    add = lambda n, m, why, src, kind="good": out.append({"name": n, "members": m, "why": why, "source": src, "weight": 0.15, "kind": kind})
    asp = lambda a, t: s[t] in aspects_of(a, s[a]) if t in s else False
    link = lambda a, c: a == c or s[a] == s[c] or (asp(a, c) and asp(c, a)) or (SIGN_LORD[s[a]] == c and SIGN_LORD[s[c]] == a)
    good = lambda p: P[p]["dignity"] in ("exalted", "own", "moolatrikona_sign") or P[p]["S"] >= 1.1
    weak = lambda p: P[p]["dignity"] == "debilitated" and not P[p].get("neecha_bhanga") or P[p]["S"] < 0.8
    kk = KENDRA | KONA
    if link(L[2], L[11]) and (link(L[2], L[5]) or link(L[2], L[9]) or link(L[11], L[5]) or link(L[11], L[9])):
        add("Maha Dhana", sorted({L[2], L[11], L[5], L[9]}), "2nd and 11th lords linked, and with the 5th or 9th lord", "BPHS 41 (simplified)")
    if good(L[9]) and h[L[9]] in kk: add("Bhagya", [L[9]], "9th lord strong in a kendra or trine", "Phaladeepika 6")
    if good(L[9]) and h[L[9]] in kk and good("Venus") and h["Venus"] in kk: add("Maha Lakshmi", [L[9], "Venus"], "9th lord and Venus both strong in kendras or trines", "Phaladeepika 6")
    if h["Jupiter"] in (2, 5) and (s["Jupiter"] in (s["Mercury"], s["Venus"]) or asp("Mercury", "Jupiter") or asp("Venus", "Jupiter")):
        add("Kalanidhi", ["Jupiter", "Mercury", "Venus"], "Jupiter in the 2nd or 5th with or seen by Mercury or Venus", "Phaladeepika 6")
    if link(L[1], L[2]) and h[L[1]] in kk: add("Swaveeryaddhana (self-earned wealth)", [L[1], L[2]], "lagna lord linked with the 2nd lord, in a kendra or trine", "Jataka Parijata 7 (simplified)")
    if L[8] not in (L[2], L[11]) and (link(L[8], L[2]) or link(L[8], L[11])): add("Akasmika Dhana (sudden money)", [L[8], L[2], L[11]], "8th lord linked with the 2nd or 11th lord", "Jataka Parijata 7 (simplified)")
    if h[L[2]] == 12 or (h[L[12]] == 2 and any(h[m] == 2 for m in ("Mars", "Saturn", "Sun", "Rahu"))):
        add("Dhana Nasha (money drain)", [L[2], L[12]], "2nd lord in the 12th, or 12th lord in the 2nd with a malefic", "Jataka Parijata 7", "hard")
    if L[6] not in (L[2], L[11], L[1]) and (link(L[6], L[2]) or link(L[6], L[11]) or h[L[1]] == 6):
        add("Rina (debt pattern)", [L[6], L[2], L[11]], "6th lord linked with the 2nd or 11th lord, or lagna lord in the 6th", "BPHS 6th-house rules (simplified)", "hard")
    if h[L[6]] in DUS and h[L[6]] != 6 or (weak(L[6]) and good(L[11])):
        add("Rina Mukti (debt clears)", [L[6], L[11]], "6th lord in another hidden house, or weak 6th lord with a strong 11th lord", "classical (simplified)")
    if h[L[10]] in DUS: add("Duryoga", [L[10]], "10th lord in the 6th, 8th or 12th", "Phaladeepika 6", "hard")
    if h[L[9]] in DUS and weak(L[9]): add("Nirbhagya", [L[9]], "9th lord weak in a hidden house", "Phaladeepika 6", "hard")
    if weak(L[2]) and any(h[m] == 2 for m in ("Mars", "Saturn", "Rahu", "Ketu")): add("Nisswa", [L[2]], "weak 2nd lord, malefic in the 2nd", "Phaladeepika 6", "hard")
    vp = [L[x] for x in (6, 8, 12) if h[L[x]] in DUS and h[L[x]] != x]
    if len(vp) >= 2: add("Maha Viparita", vp, "two or more hidden-house lords in other hidden houses", "Uttara Kalamrita (simplified)")
    if SIGN_LORD[s[L[1]]] == L[5] and SIGN_LORD[s[L[5]]] == L[1] and L[1] != L[5]: add("Maha Raja", [L[1], L[5]], "lagna and 5th lords exchange signs", "BPHS 39")
    if all(h[p] in (2, 6, 8, 12) for p in SEVEN): add("Simhasana", SEVEN, "all planets in 2, 6, 8, 12", "Jataka Parijata 7")
    if all(h[p] in KENDRA for p in ("Jupiter", "Venus", "Mercury", "Moon")): add("Rajalakshana", ["Jupiter", "Venus", "Mercury", "Moon"], "Jupiter, Venus, Mercury, Moon in kendras", "Jataka Parijata 7")
    if SIGN_LORD[s[L[2]]] == L[9] and SIGN_LORD[s[L[9]]] == L[2] and h[L[1]] in kk: add("Khadga", [L[2], L[9], L[1]], "2nd and 9th lords exchange, lagna lord in kendra/trine", "Phaladeepika 6")
    if len({(s[x] - s["Sun"]) % 12 for x in ("Moon", "Mars")} - {4, 8}) == 0: add("Trilochana", ["Sun", "Moon", "Mars"], "Sun, Moon, Mars in trines from each other", "Phaladeepika 6")
    if s["Jupiter"] == s[L[2]] and P["Jupiter"]["dignity"] in ("moolatrikona_sign", "own", "exalted") and P[L[1]]["dignity"] == "exalted": add("Go", ["Jupiter", L[2], L[1]], "strong Jupiter with 2nd lord, lagna lord exalted", "Phaladeepika 6")
    if s["Jupiter"] == s["Mars"] or (s["Jupiter"] - s["Mars"]) % 12 == 6: add("Guru Mangala", ["Jupiter", "Mars"], "Jupiter and Mars together or opposite", "popular / Saravali")
    if good(L[3]) and good("Mars") and h[L[3]] in kk: add("Parakrama", [L[3], "Mars"], "strong 3rd lord in kendra/trine, strong Mars", "Jataka Parijata (simplified)")
    if good(L[4]) and h[L[4]] in kk: add("Bhoomi / Griha Prapti (property)", [L[4]], "4th lord strong in a kendra or trine", "Phaladeepika 6 (simplified)")
    if good(L[4]) and h[L[4]] in kk and any(asp(x, L[4]) or s[x] == s[L[4]] for x in ("Jupiter", "Venus", "Mercury")): add("Uttama Griha", [L[4]], "strong 4th lord in kendra/trine with a benefic link", "Phaladeepika 6 (simplified)")
    if link(L[4], "Mars") and not weak("Mars"): add("Bhoomi Labha (land)", [L[4], "Mars"], "4th lord linked with Mars (land karaka)", "classical (simplified)")
    if link(L[4], "Venus") and not weak("Venus") and not weak(L[4]): add("Vahana", [L[4], "Venus"], "4th lord linked with Venus (vehicles)", "classical (simplified)")
    if L[4] != L[9] and link(L[4], L[9]) and not weak(L[4]) and not weak("Sun"): add("Paitrika Sampatti (family property)", [L[4], L[9], "Sun"], "4th lord linked with the 9th lord, 4th lord and Sun not weak", "classical (simplified)")
    from classical import wealth_ascetic_yogas
    if any(y["yoga"].startswith("Daridra") for y in wealth_ascetic_yogas(v, P)) and (good("Jupiter") or good(L[1])): add("Daridra Bhanga", ["Jupiter", L[1]], "a Daridra pattern eased by a strong Jupiter or lagna lord", "classical (simplified)")
    if h["Rahu"] == 6 and h["Jupiter"] in KENDRA: add("Ashtalakshmi (popular)", ["Rahu", "Jupiter"], "Rahu in the 6th, Jupiter in a kendra", "popular", "popular")
    return out


def points(b: BirthData) -> dict:
    v = vedic_chart(b)
    lon = {p["name"]: p["longitude"] for p in v["planets"]}
    NAK = 360 / 27
    NAK_LORD = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"] * 3
    bb = ((lon["Rahu"] + ((lon["Moon"] - lon["Rahu"]) % 360) / 2)) % 360
    yogi = (lon["Sun"] + lon["Moon"] + 93 + 1 / 3) % 360
    avayogi = (yogi + 186 + 2 / 3) % 360
    f = lambda x: {"sign": SIGNS[int(x // 30)], "deg": round(x % 30, 2), "nak_lord": NAK_LORD[int(x // NAK)]}
    return {"Bhrigu Bindu": f(bb), "Yogi point": {**f(yogi), "yogi_planet": NAK_LORD[int(yogi // NAK)]},
            "Avayogi": {**f(avayogi), "avayogi_planet": NAK_LORD[int(avayogi // NAK)]},
            "Duplicate Yogi": {"planet": SIGN_LORD[int(yogi // 30)]}, **_more_points(b)}


def _more_points(b):
    from points_more import special
    sp = special(b)
    from points_more import time_upagrahas, sphutas, natal_sahams
    return {"Time upagrahas": time_upagrahas(b), "Sphutas": sphutas(b), "Natal sahams": natal_sahams(b), "Sri Lagna": sp["Sri Lagna"], "Pranapada": sp["Pranapada"], "Varnada Lagna": sp["Varnada Lagna"],
            "Sensitive degrees": sp["sensitive_degrees"], "Shayanadi states": sp["shayanadi"]}


@functools.lru_cache(maxsize=16)
def _engine_yogas(key):
    import report_pack as R
    b = BirthData(*key)
    return tuple((y["name"], tuple(y.get("members") or []), y.get("why", ""), y.get("level", "")) for y in R.pack(b, datetime(2026, 1, 1), yogas_only=True)["yogas"])


def register(b: BirthData, on: str, male: bool = True) -> dict:
    key = (b.year, b.month, b.day, b.hour, b.minute, b.tz_hours, b.lat, b.lon)
    eng = [{"name": n, "members": list(m), "why": w, "level": lv, "source": "engine"} for n, m, w, lv in _engine_yogas(key)]
    ext = extra_yogas(b, on, male) + family_yogas(b, on) + money_property_yogas(b, on)
    import yoga_rules_more as YM
    more = YM.run(b, on)
    ym_base = {m["name"].split(" (")[0].lower() for m in more}
    ext = [y for y in ext if y["name"].split(" (")[0].split(" /")[0].lower() not in ym_base]   # the corrected rule set wins
    ext += [{"name": m["name"], "members": m["members"], "why": m["why"], "source": m["source"], "weight": 0.1,
             "kind": "pattern" if m["group"] in ("bhava", "mind", "body", "family", "info") else "good", "sensitive": m["sensitive"], "conf": m["conf"],
             "base_rate": m.get("base_rate"), "conflict": m.get("conflict")}
            for m in more if m["present"]]
    present = eng + [{**y, "level": "popular" if y["kind"] == "popular" else "pattern" if y["kind"] == "pattern" else "rule"} for y in ext if not any(e["name"].startswith(y["name"].split(" (")[0]) for e in eng)]
    names = list(dict.fromkeys([n for g in ENGINE_CHECKED.values() for n in g] + [e for e in EXTRA if e.split(" (")[0].lower() not in ym_base] + [m["name"] for m in more]))
    pn = [p["name"] for p in present]
    hit = lambda n: any(x == n or x.startswith(n + " ") or x.startswith(n + "(") or n.startswith(x.split(" (")[0] + " (") and x.split(" (")[0] == n.split(" (")[0] for x in pn)
    absent = [n for n in names if not hit(n)]
    for p in present: p.setdefault("sensitive", False); p.setdefault("conf", "classical" if p.get("source") == "engine" else "simplified")
    return {"present": present, "absent": absent, "not_built": NOT_BUILT, "points": points(b),
            "checked": len(names), "source_note": "engine (analysis, classical, notes_layer, classical_links) + yoga_registry rules"}


if __name__ == "__main__":
    b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)  # fictional sample
    R_ = register(b, "2026-12-11")
    print("checked", R_["checked"], "| present", len(R_["present"]), "| absent", len(R_["absent"]), "| not built", len(R_["not_built"]))
    for p in R_["present"]: print(" +", p["name"], "-", p["why"][:70])
    print(R_["points"])
