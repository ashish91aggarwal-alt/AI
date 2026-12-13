"""
Jyotish diagnosis per worry (Dec 2026, owner's direction after the client-copy test).

For a worry the client asks about (debt, money, business, career, marriage, family), read the chart through four
lenses and name the fault lines in plain words, then map Jyotish remedies and chart-based conduct to each line:

  BUILD     the houses that should grow the thing (2nd and 11th for money ...)
  LEAK      where it drains (12th; a build-house lord sitting in the 12th)
  OBSTRUCT  what blocks or binds it (6th debt and disputes, 8th stuck money and sudden turns, Saturn's delay)
  BURN      what consumes it (Mars, Rahu, Sun heat on the build houses or their lords)

Rules used (all already in the engine's classical layer):
  - bhavesha phala (BPHS ch. 24): a build-house lord in 6/8/12 sends that house's results into debt, sudden
    events or expenses; a 6/8/12 lord sitting in a build house brings debt, obstacles or outgo into it
  - dignity and state: debilitated (with neecha bhanga noted), combust, weak avastha, low shadbala
  - natural malefics occupying or aspecting a build house; natural benefic aspect softens
  - karakas for the worry (Jupiter for wealth, Venus/Jupiter for marriage by gender, Moon for home and mind)
  - the running dasha: a fault planet that rules the current period is "active now" (no date is promised)

Remedy logic (tradition, said as tradition): a benefic that should build is strengthened (its own day, worship,
honouring what it signifies); a malefic that burns or blocks is pacified (daan of its items, seva to the people it
rules, its deity's prayer); Lal Kitab's house remedy for that planet in that house; the worry's own classical stotra.
No gems, costly pujas or yantras. Never borrow or skip a payment for a remedy.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "rules"))

from analysis import aspects_of  # noqa: E402
from chart import SIGNS  # noqa: E402

build_lords_g, kar_g = set(), set()
BOOK = json.load(open(os.path.join(HERE, "..", "rules", "remedy_rulebook.json"), encoding="utf-8"))
CAT = json.load(open(os.path.join(HERE, "..", "rules", "remedy_catalog.json"), encoding="utf-8"))["planet_entries"]

MALEFIC = {"Saturn", "Mars", "Rahu", "Ketu", "Sun"}
BENEFIC = {"Jupiter", "Venus", "Mercury", "Moon"}
BASE_WORD = HOUSE_WORD = {1: "self and body", 2: "savings and kept wealth", 3: "effort and courage", 4: "home and peace of mind", 5: "children and wisdom",
              6: "debts, disputes and daily strain", 7: "partners and clients", 8: "stuck money and sudden turns", 9: "luck and blessings",
              10: "work and name", 11: "gains and income", 12: "expenses and outgo"}
PLAIN = {"Sun": "confidence and authority", "Moon": "the mind and feelings", "Mars": "energy, haste and property", "Mercury": "trade, skill and accounts",
         "Jupiter": "wealth, wisdom and blessings", "Venus": "comfort, love and luxury", "Saturn": "duty, delay and hard work", "Rahu": "craving, risk and illusion",
         "Ketu": "detachment and loss of interest"}
DEITY = {"Sun": "Surya (water to the rising Sun, Aditya Hridayam) on Sundays", "Moon": "Shiva (water to a Shivling, Om Namah Shivaya) on Mondays",
         "Mars": "Hanuman (Hanuman Chalisa) on Tuesdays", "Mercury": "Ganesha or Vishnu Sahasranama on Wednesdays",
         "Jupiter": "Vishnu or your guru (Vishnu Sahasranama, Guru stotra) on Thursdays", "Venus": "Lakshmi (Sri Suktam) on Fridays",
         "Saturn": "Hanuman or Shani (Hanuman Chalisa, a mustard-oil lamp at a temple, never left unattended) on Saturdays",
         "Rahu": "Durga (Durga Chalisa) on Saturdays", "Ketu": "Ganesha on Tuesdays or Saturdays"}

# lenses per worry: (build houses, leak houses, obstruct houses, karakas)
LENSES = {
    "money":    dict(build=[2, 11], leak=[12], obstruct=[6, 8], karaka=["Jupiter", "Venus", "Moon"]),
    "debt":     dict(build=[2, 11], leak=[12], obstruct=[6, 8], karaka=["Jupiter", "Mars", "Moon"]),
    "business": dict(build=[7, 10, 11], leak=[12], obstruct=[6, 8], karaka=["Mercury", "Jupiter", "Saturn"]),
    "career":   dict(build=[10, 11, 6], leak=[12], obstruct=[8], karaka=["Sun", "Saturn", "Mercury"]),
    "marriage": dict(build=[7, 2, 11], leak=[12], obstruct=[6, 8], karaka=["Venus", "Jupiter"]),
    "family":   dict(build=[4, 2], leak=[12], obstruct=[6, 8], karaka=["Moon", "Venus"]),
    "in_laws":  dict(build=[10, 3, 7], leak=[12], obstruct=[6, 8], karaka=["Moon", "Venus"]),
    # batch F (13 Dec 2026): areas that had no jyotish lens before
    "children": dict(build=[5, 9, 11], leak=[12], obstruct=[6, 8], karaka=["Jupiter"]),
    "health":   dict(build=[1, 11], leak=[12], obstruct=[6, 8], karaka=["Sun", "Moon"]),
    "mind":     dict(build=[4, 1, 5], leak=[12], obstruct=[6, 8], karaka=["Moon", "Mercury"]),
    "legal":    dict(build=[6, 11, 9], leak=[12], obstruct=[8], karaka=["Saturn", "Mars", "Jupiter"]),
}
AREA_GROUP = [("debt", ("debt", "loan")), ("money", ("money", "saving", "income", "expens", "wealth", "scam")),
              ("business", ("business", "startup")), ("career", ("career", "job", "promotion", "burnout", "status")),
              ("in_laws", ("in_laws",)), ("marriage", ("marri", "marital", "love", "spouse", "romance", "intimacy")), ("family", ("family", "home", "property")),
              ("children", ("children", "child", "conception")), ("legal", ("legal", "court", "dispute", "enemies"))]
# health and mind stay care-only on purpose (client copy 'careonly' card: Sun/Moon support + medical care);
# their lenses in LENSES are kept for Sakshi's use, not routed through AREA_GROUP
WORRY_STOTRA = {"debt": ("Rin Mochan Mangal Stotra", "Tuesdays", "Mars"), "money": ("Kanakadhara Stotram or Sri Suktam", "Fridays", "Venus"),
                "business": ("Ganesha and Lakshmi prayer at your workplace", "Wednesdays and Fridays", "Mercury"),
                "career": ("Aditya Hridayam", "Sundays", "Sun"), "marriage": ("Katyayani mantra (for marriage) or Gauri-Shankar prayer", "Mondays", "Venus"),
                "family": ("Om Namah Shivaya with the family", "Mondays", "Moon"), "in_laws": ("Om Namah Shivaya", "Mondays", "Moon"),
                "children": ("Santana Gopala mantra (or Vishnu Sahasranama)", "Thursdays", "Jupiter"),
                "health": ("Mahamrityunjaya mantra, alongside your doctor's care", "Mondays", "Moon"),
                "mind": ("Om Namah Shivaya, a few quiet minutes", "Mondays", "Moon"),
                "legal": ("Hanuman Chalisa", "Tuesdays and Saturdays", "Mars")}
# conduct dimensions that answer each lens
LENS_DIMS = {"LEAK": ["desires", "values", "money"], "BURN": ["speech", "emotions", "conduct"], "OBSTRUCT": ["conduct", "time", "work"],
             "NOT BUILDING": ["values", "name", "learning"]}
LENS_WORD = {"LEAK": "drains", "BURN": "burns", "OBSTRUCT": "blocks", "NOT BUILDING": "holds back"}


def group_of(area_key: str) -> str | None:
    if area_key == "in_laws":
        return "in_laws"
    for g, keys in AREA_GROUP:
        if any(k in area_key for k in keys):
            return g
    return None


def _ord(n):
    return f"{n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'}"


def _nb(p):
    return ""          # filled per chart in diagnose()


DIG = {"exalted": "its strongest sign (exalted)", "own": "its own sign", "moolatrikona": "its best sign", "moolatrikona_sign": "its best sign"}   # chart.py says moolatrikona_sign


def _state(P, ch, p):
    """plain weaknesses of a planet, and whether they are softened"""
    x = P[p]; cp = next((c for c in ch["planets"] if c["name"] == p), {})
    bad, soft = [], []
    if x.get("dignity") == "debilitated":
        bad.append(f"is in its weakest sign ({x['sign']})")
        if x.get("neecha_bhanga"):
            soft.append("other parts of the chart repair this (neecha bhanga), so it gives after effort")
    if cp.get("combust"):
        bad.append("sits too close to the Sun, so its results come quietly")
    if (x.get("shadbala_ratio") or 1) < 0.9:
        bad.append("has low strength")
    dig = DIG.get(x.get("dignity") or "")
    if dig:
        soft.append(f"is strong in {dig}")
    return bad, soft


GROUP_HOUSE = {"in_laws": {10: "marital home", 3: "spouse's family ties", 7: "marriage and spouse"},
               "marriage": {7: "marriage and spouse", 2: "family life after marriage", 11: "wishes fulfilled"},
               "family": {4: "home and peace of mind", 2: "family and family money"},
               "children": {5: "children and conception", 9: "blessings and the next generation"},
               "health": {1: "body and vitality", 6: "illness and recovery"},
               "mind": {4: "peace of mind", 5: "thinking and mood"},
               "legal": {6: "disputes you can win", 9: "justice and support", 8: "unexpected turns"}}


def diagnose(r: dict, area_key: str, gender: str | None = None) -> dict | None:
    out = _diagnose(r, area_key, gender)
    if out and "marital" in area_key:        # married couples: a harmony prayer, not the prayer for finding a match
        for x in out.get("remedies", []):
            if x.get("answers") is None and "Katyayani" in x["text"]:
                x["text"] = "Uma-Maheshwara (Gauri-Shankar) prayer together on Mondays."
                x["why"] = "Shiva and Parvati together are the traditional prayer for harmony in a marriage."
    return out


def _diagnose(r: dict, area_key: str, gender: str | None = None) -> dict | None:
    g = group_of(area_key)
    if not g:
        return None
    global HOUSE_WORD
    HOUSE_WORD = {**BASE_WORD, **GROUP_HOUSE.get(g, {})}
    L = dict(LENSES[g]); kar = list(L["karaka"])
    P, H, ch = r["planets"], {h["house"]: h for h in r["houses"]}, r["chart"]
    if g == "marriage":        # Venus and the 7th lord for every chart (no assumption about the spouse's gender)
        kar = ["Venus", H[7]["lord"]]
    asc = SIGNS.index(ch["lagna"]["sign"])
    sign_of = {c["name"]: SIGNS.index(c["sign"]) for c in ch["planets"]}
    occ = {h: [c["name"] for c in ch["planets"] if c["house"] == h] for h in range(1, 13)}
    asp = {p: {(s - asc) % 12 + 1 for s in aspects_of(p, sign_of[p])} for p in sign_of}
    dnow = next((d for d in r["dasha"] if d["start"] <= r["on"] < d["end"]), r["dasha"][0] if r["dasha"] else None)
    running = {dnow["md"], dnow["ad"]} if dnow else set()
    global _nb
    _nb = lambda p: " (its weakness is repaired by other parts of the chart, so it gives after effort)" if P[p].get("neecha_bhanga") else ""
    lines = {}
    build_lords = {H[h]["lord"] for h in L["build"]}

    def exempt(p):
        """planets the chart counts on: the lagna lord, a 5th or 9th lord, a yogakaraka, or a dusthana lord in a dusthana (viparita)"""
        x = P[p]; o = set(x.get("owns", []))
        return bool(o & {1, 5, 9}) or x.get("role") == "yogakaraka" or bool(o & {6, 8, 12} and x.get("house") in (6, 8, 12))   # viparita
    def add(planet, lens, weight, fact, house=None, short=None):
        if exempt(planet) and lens != "NOT BUILDING":
            return
        e = lines.setdefault(planet, {"planet": planet, "lens": lens, "weight": 0, "facts": [], "houses": set(), "short": short})
        if short and weight > e["weight"]:
            e["short"] = short
        if weight > e["weight"]:
            e["lens"], e["weight"] = lens, weight
        if fact not in e["facts"]:
            e["facts"].append(fact)
        if house:
            e["houses"].add(house)

    for h in L["build"]:
        lord, lh = H[h]["lord"], H[h]["lord_in_house"]
        if lh == 12:
            add(lord, "LEAK", 1.0, f"{lord}, the ruler of your {_ord(h)} house ({HOUSE_WORD[h]}), sits in the 12th, the house of {HOUSE_WORD[12]}: what your {_ord(h)} house brings tends to flow out", h,
                f"{lord} rules your {HOUSE_WORD[h]} but sits in the house of outgo" + _nb(lord))
        elif lh == 6:
            add(lord, "OBSTRUCT", 0.9, f"{lord}, the ruler of your {_ord(h)} house ({HOUSE_WORD[h]}), sits in the 6th, the house of {HOUSE_WORD[6]}: it gets tied up in dues and disputes", h,
                f"{lord} rules your {HOUSE_WORD[h]} but sits in the house of debts and disputes" + _nb(lord))
        elif lh == 8:
            add(lord, "OBSTRUCT", 0.9, f"{lord}, the ruler of your {_ord(h)} house ({HOUSE_WORD[h]}), sits in the 8th, the house of {HOUSE_WORD[8]}: it gets stuck or turns suddenly", h,
                f"{lord} rules your {HOUSE_WORD[h]} but sits in the house of stuck money and sudden turns" + _nb(lord))
        bad, soft = _state(P, ch, lord)
        if bad:
            add(lord, "NOT BUILDING", 0.7, (f"it " if lord in lines else f"{lord}, the ruler of your {_ord(h)} house, ") + " and ".join(bad) + (f"; but {soft[0]}" if soft else ""), h, f"{lord}, the ruler of your {HOUSE_WORD[h]}, " + bad[0] + (", but " + soft[0] if soft else ""))
        for p in occ[h]:
            if p in MALEFIC and p not in build_lords and h not in (3, 6, 11):   # malefics in upachaya houses grow results
                lens = "OBSTRUCT" if p == "Saturn" else "LEAK" if p == "Ketu" else "BURN"
                add(p, lens, 0.6, f"{p} ({PLAIN[p]}) sits in your {_ord(h)} house ({HOUSE_WORD[h]})", h, f"{p} ({PLAIN[p]}) sits in your house of {HOUSE_WORD[h]}")
    for p in ("Saturn", "Mars"):                                           # Rahu's aspect is disputed, so not used alone
        hs = [h for h in L["build"] if h not in (3, 6, 11) and h in asp[p] and p not in occ[h] and p not in build_lords and not any(h in asp[b] for b in ("Jupiter",))]
        if hs:
            add(p, "OBSTRUCT" if p == "Saturn" else "BURN", 0.45, f"{p} ({PLAIN[p]}) casts its glance on your " + " and ".join(_ord(h) for h in hs) +
                f" house{'s' if len(hs) > 1 else ''} (" + "; ".join(HOUSE_WORD[h] for h in hs) + ") with no help from Jupiter", hs[0],
                f"{p} ({PLAIN[p]}) puts pressure on your " + " and ".join(HOUSE_WORD[h] for h in hs))
    for h in L["leak"] + L["obstruct"]:
        lord, lh = H[h]["lord"], H[h]["lord_in_house"]
        if lh in L["build"] and lord not in ("Jupiter", "Venus", "Mercury") and lord not in build_lords:  # benefic lords of 6/8/12 in a build house are mild
            add(lord, "LEAK" if h == 12 else "OBSTRUCT", 0.5 if (h, lh) in ((6, 11), (12, 2)) else 0.8, f"{lord}, the ruler of your {_ord(h)} house ({HOUSE_WORD[h]}), sits in your {_ord(lh)} house ({HOUSE_WORD[lh]}): {HOUSE_WORD[h].split(',')[0]} sit inside it", lh,
                f"{lord}, the ruler of your {HOUSE_WORD[h]}, sits inside your {HOUSE_WORD[lh]}")
    if "money" in g or g in ("debt", "business"):
        s11, s12, s2 = H[11].get("sav"), H[12].get("sav"), H[2].get("sav")
        if s11 is not None and s12 is not None and s12 > s11:
            lord12 = H[12]["lord"]
            add(lord12, "LEAK", 0.65, f"in your Ashtakavarga the 12th house (outgo) has {s12} points against {s11} for the 11th (income): tradition reads this as spending that outruns earning", 12, "your chart gives outgo more points than income")
    lord6 = H[6]["lord"]; h6 = P[lord6].get("house")
    if g == "debt" and DIG.get(P[lord6].get("dignity") or "") and h6 not in (6, 8, 12) and 1 not in P[lord6].get("owns", []):
        # BPHS ch. 24: a strong 6th lord gives the 6th house's own results (loans, dues, disputes) force; in 6/8/12 it is Harsha (viparita) instead
        add(lord6, "OBSTRUCT", 0.75, f"{lord6}, the ruler of your 6th house ({HOUSE_WORD[6]}), is strong in {DIG[P[lord6]['dignity']]} and sits in your {_ord(h6)} house ({HOUSE_WORD[h6]}): "
            "tradition reads a strong debt-house ruler as loans and dues that stay active, while also giving the strength to carry and clear them", 6,
            f"{lord6}, the ruler of your house of debts, is strong in your chart, so loans tend to stay active, though you have the strength to clear them")
        if lord6 in lines:
            lines[lord6].update(calm=True, label="Keeps loans active", about="debts and loans", verb="keeps % active")
    for k in kar:
        bad, soft = _state(P, ch, k)
        if bad and (P[k].get("E", 0) < 0 or not soft):
            add(k, "NOT BUILDING", 0.55, f"{k}, the natural giver of {PLAIN[k]}, " + " and ".join(bad) + (f"; but {soft[0]}" if soft else ""), None, f"{k}, the giver of {PLAIN[k]}, " + bad[0] + (", but " + soft[0] if soft else ""))
    out = sorted(lines.values(), key=lambda e: (-e["weight"], -abs(P[e["planet"]].get("E", 0))))[:3]
    for e in out:
        e["houses"] = sorted(e["houses"])
        e["active_now"] = e["planet"] in running
        e["fact"] = "; ".join(e["facts"][:2])
    # what is on your side: the strongest positive planet among build lords and karakas, or a wealth yoga
    cands = ({H[h]["lord"] for h in L["build"]} | set(kar)) - {e["planet"] for e in out}
    cands = {p for p in cands if not _state(P, ch, p)[0] and P[p].get("house") not in (6, 8, 12)} | {p for p in P if P[p].get("role") == "yogakaraka" and not _state(P, ch, p)[0] and P[p].get("house") not in (6, 8, 12)}
    best = max(cands, key=lambda p: P[p].get("E", -9)) if cands else None
    side = None
    if best and P[best].get("E", 0) > 0.15:
        ruled = [HOUSE_WORD[h] for h in L["build"] if H[h]["lord"] == best]
        side = f"{best} ({PLAIN[best]})" + (f", the ruler of your {' and '.join(ruled)}," if ruled else "") + " is strong in your chart; tradition reads it as the part that keeps working for you"
    PRI = {"marriage": ("Gaja", "Lakshmi", "Raja"), "family": ("Harsha", "Gaja", "Raja"), "in_laws": ("Harsha", "Gaja", "Raja"),
           "money": ("Dhana", "Lakshmi", "Gaja", "Raja"), "debt": ("Harsha", "Dhana", "Lakshmi"), "business": ("Dhana", "Raja", "Gaja"), "career": ("Raja", "Gaja", "Dhana")}.get(g, ("Raja",))
    good_y = sorted([y for y in r["yogas"] if not y.get("cancelled_because") and any(w in y["yoga"] for w in PRI)], key=lambda y: next(i for i, w in enumerate(PRI) if w in y["yoga"]))
    if good_y:
        y = good_y[0]
        side = (side + ". You also have " if side else "Your chart has ") + f"a {y['yoga'].split(' (')[0]} ({y['why'].replace('_', ' ').replace(' (kendra lord)', '').replace(' (kona lord)', '')}), which tradition counts as support"
    jb, js = _state(P, ch, "Jupiter")
    jo = set(P["Jupiter"].get("owns", []))
    jfm = jo <= {3, 6, 8, 11}                                                  # Jupiter rules only troubled houses (Taurus, Libra lagna)
    jkd = ch["lagna"]["sign"] in ("Gemini", "Virgo")                            # kendradhipati dosha: Jupiter in a kendra is not a shield here
    jin = [h for h in L["build"] if "Jupiter" in occ[h] and not (jkd and h in (1, 4, 7, 10))]
    jh = [h for h in L["build"] if h in asp["Jupiter"] and h not in jin and "Jupiter" not in occ[h]]
    if (jh or jin) and not jb and not jfm and "Jupiter" not in [e["planet"] for e in out]:
        bits = ([f"sitting in your {' and '.join(_ord(h) for h in jin)} house ({'; '.join(HOUSE_WORD[h] for h in jin)})"] if jin else []) + \
               ([f"casting its glance on your {' and '.join(_ord(h) for h in jh)} house ({'; '.join(HOUSE_WORD[h] for h in jh)})"] if jh else [])
        side = (side + ". You also have " if side else "Your chart has ") + "Jupiter (wisdom, children and blessings) " + " and ".join(bits) + "; tradition reads this as a protective eye over it"
    global build_lords_g, kar_g
    build_lords_g, kar_g = build_lords, set(kar)
    if g == "marriage" and dnow and H[7]["lord"] in (dnow["md"], dnow["ad"]):
        side = (side + ". " if side else "") + f"You are running the period of {H[7]['lord']}, your 7th lord, which tradition counts as opening the door to marriage"
    rem, conduct = _remedies(out, g, P, r)
    return {"group": g, "lines": [{k: v for k, v in e.items() if k != "facts"} for e in out], "side": side,
            "running": dnow and {"md": dnow["md"], "ad": dnow["ad"], "end": dnow["end"][:10]}, "remedies": rem, "conduct": conduct}


def _remedies(lines, g, P, r):
    rem, conduct, seen, lkrem = [], [], set(), []
    for i, e in enumerate(lines):
        p, b = e["planet"], BOOK["planets"][e["planet"]]
        problem = LENS_WORD[e["lens"]]
        x = P[p]; owns = x.get("owns", [])
        rules_worry = p in build_lords_g or p in kar_g
        support = 1 in owns or rules_worry or (e["lens"] not in ("BURN", "OBSTRUCT") and (x.get("role") in ("benefic", "yogakaraka") or x.get("F", 0) > 0) and not (set(owns) & {6, 8, 12}))
        verb = LENS_WORD[e["lens"]]
        fact = e.get("short") or e["fact"]
        if e.get("calm"):
            support = False
        if e.get("calm") and DIG.get(x.get("dignity") or ""):
            what = f"Calm {p}: {DEITY[p]}."
            why = f"{fact}. {p} is strong in its sign, so tradition calms it through prayer only and does not give its things away, which would weaken what else it stands for."
            kind = "calm"
        elif (1 in owns or support) and not e.get("calm"):
            hon = next((x.strip() for x in b["free_remedy"].split(".") if x.strip() and not any(w in x.lower() for w in ("chalisa", "namah", "aarti", "puja", "mantra", "stotra", "water to the sun", "daan", "angry", "anger"))), b["seva"])
            what = f"Support {p}: {DEITY[p]}; and {hon[0].lower() + hon[1:]}."
            why = (f"{fact}. " + ("It is your ruling planet (lagna lord), so tradition supports it rather than calming it." if 1 in owns else
                   f"{p} rules what you asked about, so tradition strengthens it through prayer rather than giving its things away." if rules_worry else
                   f"{p} works for your chart, so tradition supports it to hold on to what it rules."))
            kind = "support"
        else:
            dn = b['daan'][0].lower() + b['daan'][1:]
            what = f"Calm {p}: {dn}{'' if 'small' in dn else ' (small, within your means)'}; and {DEITY[p]}."
            why = f"{fact}."
            kind = "calm"
        what = what.replace(" on saturday", " on Saturday").replace(" on sunday", " on Sunday")
        if p not in seen:
            rem.append({"text": what, "day": b["day"], "planet": p, "answers": i, "why": why, "kind": kind})
            seen.add(p)
        lk = (b.get("lal_kitab") or {}).get(str(P[p]["house"])) if isinstance(b.get("lal_kitab"), dict) else None
        if lk and not lkrem:
            lkrem.append({"text": f"Lal Kitab, for {p} in your {_ord(P[p]['house'])} house: {lk[0]}.", "day": None, "planet": p, "answers": i, "lk": True,
                        "why": f"Lal Kitab's own remedy for {p} placed in your {_ord(P[p]['house'])} house, the placement behind this line."})
        dims = LENS_DIMS[e["lens"]]
        c = next((x for d in dims for x in CAT if x["planet"] == p and x["dim"] == d and x.get("cost", 0) == 0 and x["text"] not in [k["text"] for k in conduct]), None)
        if c and len(conduct) < 3:
            conduct.append({"text": c["text"], "planet": p, "answers": i,
                            "why": f"{p}'s own virtue ({BOOK['planets'][p]['persona'].get('gift', '') if isinstance(BOOK['planets'][p].get('persona'), dict) else ''}), aimed at the line where it {(e.get('verb') or LENS_WORD[e['lens']] + ' %').replace('%', 'this area')}."})
    st = WORRY_STOTRA.get(g)
    lord6 = next((h["lord"] for h in r["houses"] if h["house"] == 6), None)
    if g == "debt" and not any(e["planet"] in ("Mars", lord6) for e in lines):
        st = ("Hanuman Chalisa", "Tuesdays and Saturdays", "Mars")
    stx = []
    if st:
        stx.append({"text": f"{st[0]} on {st[1]}.", "day": st[1], "planet": st[2], "answers": None,
                    "why": {"debt": "Devotional tradition calls Mangal the remover of debt (rina-harta); this stotra is said for loans.", "money": "Lakshmi's stotras are the traditional prayer for wealth that stays.",
                     "business": "Ganesha clears obstacles and Lakshmi brings trade; tradition pairs them at the workplace.", "career": "The Sun gives standing at work; Aditya Hridayam is its classical hymn.",
                     "marriage": "The traditional prayer for a good match and a settled married life.", "family": "Shiva and the Moon calm the home and the mind.", "in_laws": "Said for peace in a joint family.",
                     "children": "Santana Gopala is the traditional prayer to Krishna for children; Vishnu Sahasranama is the gentler choice.",
                     "health": "The traditional prayer for recovery and long life, said alongside medical care, never instead of it.",
                     "mind": "Shiva's name is the traditional calm for a restless mind; it is no substitute for talking to someone or seeing a doctor.",
                     "legal": "Hanuman is prayed to for courage and protection in disputes; the real work is a good lawyer and clean papers."}.get(g, "The classical prayer for this worry.")})
    calm = [x for x in rem[1:] if lines[x["answers"]].get("calm")]
    order = rem[:1] + stx + calm + lkrem + [x for x in rem[1:] if x not in calm]
    return order[:5], conduct


if __name__ == "__main__":
    import argparse
    from analysis import analyse
    from chart import BirthData
    a = argparse.ArgumentParser()
    a.add_argument("--date"); a.add_argument("--time"); a.add_argument("--lat", type=float); a.add_argument("--lon", type=float)
    a.add_argument("--tz", type=float, default=5.5); a.add_argument("--area", default="debt_loans"); a.add_argument("--gender"); a.add_argument("--today", default="2026-12-05")
    x = a.parse_args(); y, m, d = map(int, x.date.split("-")); hh, mm = map(int, x.time.split(":"))
    r = analyse(BirthData(y, m, d, hh, mm, x.tz, x.lat, x.lon), x.today)
    print(json.dumps(diagnose(r, x.area, x.gender), indent=1, ensure_ascii=False))
