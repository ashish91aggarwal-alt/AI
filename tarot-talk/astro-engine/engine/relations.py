"""
Relationship graph of the whole kundali.

Nodes: 9 planets (P:Sun ...) and 12 houses (H1..H12).
Edges (typed, weighted, signed, each with a source):
  planet-planet : natural / temporal / compound friendship, conjunction,
                  graha drishti (sputa strength), mutual aspect, exchange
                  (parivartana), dispositor, nakshatra (star) lord,
                  positional pairs (6/8, 2/12, 5/9, 3/11, 4/10, 1/7),
                  navamsa conjunction, planetary war, eclipse (luminary+node)
  planet-house  : owns, occupies, aspects, karaka, argala on a house
  house-house   : lord of A placed in B (bhava-bhavesh), lord exchange,
                  common lord, the six axes (1-7 ... 6-12)
Multi-step   : dispositor chain -> final dispositor, star-lord chain,
               influence propagation with decay + top explanation paths
Hyper (3+ members): stelliums, papa/shubha kartari, node axis groups,
               yogas, KP house-significator sets.
"""
from __future__ import annotations

import numpy as np
import swisseph as swe

from chart import SIGN_LORD, OWN, SIGNS
from strength import NAT_FRIENDS, drishti_value, SEVEN, compound_relations
import weights as W

NINE = SEVEN + ["Rahu", "Ketu"]
AXES = [(1, 7), (2, 8), (3, 9), (4, 10), (5, 11), (6, 12)]
AXIS_MEANING = {
    (1, 7): ("self vs partner", "स्वयं - जीवनसाथी"),
    (2, 8): ("own resources vs shared/hidden", "अपना धन - गुप्त/साझा"),
    (3, 9): ("own effort vs fortune/dharma", "पुरुषार्थ - भाग्य"),
    (4, 10): ("home vs career", "घर - करियर"),
    (5, 11): ("creation/children vs gains", "संतान/सृजन - लाभ"),
    (6, 12): ("struggle/service vs release/loss", "संघर्ष - व्यय/मोक्ष"),
}
POS_PAIR = {  # distance A->B (counted 1..12) : (name, weight)
    1: ("same sign", 0.0), 7: ("samsaptaka 1/7", 0.0),
    2: ("dwirdwadasha 2/12", -0.25), 12: ("dwirdwadasha 2/12", -0.25),
    6: ("shadashtaka 6/8", -0.5), 8: ("shadashtaka 6/8", -0.5),
    5: ("navapancham 5/9", 0.5), 9: ("navapancham 5/9", 0.5),
    3: ("3/11", 0.25), 11: ("3/11", 0.25),
    4: ("kendra 4/10", 0.25), 10: ("kendra 4/10", 0.25),
}


def whole_sign_aspects(p, s):
    offs = {7} | {"Mars": {4, 8}, "Jupiter": {5, 9}, "Saturn": {3, 10},
                  "Rahu": {5, 9}, "Ketu": {5, 9}}.get(p, set())
    return {(s + o - 1) % 12 for o in offs}


def _edge(a, b, typ, w, src, status="verified", directed=False, **detail):
    return {"a": a, "b": b, "type": typ, "weight": round(float(w), 4),
            "directed": directed, "source": src, "status": status,
            "detail": detail}


def build(planets: dict, chart: dict, b, asc_sign: int) -> dict:
    P = {p["name"]: p for p in chart["planets"]}
    lon = {n: P[n]["longitude"] for n in NINE}
    sign = {n: int(lon[n] // 30) for n in NINE}
    nav = {n: SIGNS.index(P[n]["navamsa"]) for n in NINE}
    house = {n: planets[n]["house"] for n in NINE}
    owns = {n: planets[n]["owns"] for n in NINE}
    E = {n: planets[n]["E"] for n in NINE}
    edges, hyper, notes = [], [], []

    # ------------------------------------------------ friendships
    comp = compound_relations({p: lon[p] for p in SEVEN})
    REL_NAME = {2: "adhimitra (great friend)", 1: "mitra (friend)",
                0: "sama (neutral)", -1: "shatru (enemy)",
                -2: "adhishatru (great enemy)"}
    for p in SEVEN:
        fr, en = NAT_FRIENDS[p]
        for q in SEVEN:
            if q == p:
                continue
            nat = 1 if q in fr else (-1 if q in en else 0)
            edges.append(_edge(p, q, "natural_relation", 0.25 * nat,
                               "BPHS ch.3 (naisargika maitri)", directed=True,
                               value=nat))
            edges.append(_edge(p, q, "compound_relation",
                               0.25 * comp[p][q], "BPHS ch.3 (panchadha maitri)",
                               directed=True, value=REL_NAME[comp[p][q]]))

    # ------------------------------------------------ conjunction / war / eclipse
    for i, p in enumerate(NINE):
        for q in NINE[i + 1:]:
            if {p, q} == {"Rahu", "Ketu"}:
                continue
            if sign[p] == sign[q]:
                orb = abs((lon[p] - lon[q] + 180) % 360 - 180)
                close = max(0.0, 1 - orb / 30)
                pol = np.sign(E[p] + E[q]) or 1
                edges.append(_edge(p, q, "conjunction", close * pol,
                                   "BPHS (yuti)", orb_deg=round(orb, 2)))
                if p in SEVEN[2:] and q in SEVEN[2:] and orb < 1:
                    jd = b.jd_ut()
                    lat = {x: swe.calc_ut(jd, {"Mars": swe.MARS, "Mercury": swe.MERCURY,
                           "Jupiter": swe.JUPITER, "Venus": swe.VENUS,
                           "Saturn": swe.SATURN}[x], swe.FLG_MOSEPH)[0][1]
                           for x in (p, q)}
                    win = max((p, q), key=lambda x: lat[x])
                    lose = q if win == p else p
                    edges.append(_edge(win, lose, "graha_yuddha", -1.0,
                                       "Surya Siddhanta 7 (winner: more northern latitude)",
                                       "verse_to_verify", directed=True,
                                       winner=win, loser=lose))
                lum = {p, q} & {"Sun", "Moon"}
                node = {p, q} & {"Rahu", "Ketu"}
                if lum and node:
                    edges.append(_edge(node.pop(), lum.pop(), "grahan_eclipse",
                                       -0.5, "popular (grahan dosha)",
                                       "popular_not_classical", directed=True,
                                       orb_deg=round(orb, 2)))

    # ------------------------------------------------ aspects
    for p in NINE:
        for q in NINE:
            if p == q or sign[q] not in whole_sign_aspects(p, sign[p]):
                continue
            if {p, q} == {"Rahu", "Ketu"}:
                continue   # always opposite; not a real relationship
            if p in SEVEN:
                v = drishti_value(p, (lon[q] - lon[p]) % 360) / 60
            else:
                v = 0.75
            v = max(v, 0.25)
            pol = 1 if planets[p]["F"] > 0 else (-1 if planets[p]["F"] < 0 else 0)
            edges.append(_edge(p, q, "aspect", v * (pol or 0.5), "BPHS ch.26",
                               directed=True, strength=round(v, 2)))
    asp = {(e["a"], e["b"]) for e in edges if e["type"] == "aspect"}
    for i, p in enumerate(NINE):
        for q in NINE[i + 1:]:
            if (p, q) in asp and (q, p) in asp:
                edges.append(_edge(p, q, "mutual_aspect", 0.5,
                                   "BPHS 34.11 (sambandha)"))

    # ------------------------------------------------ exchange (parivartana)
    for i, p in enumerate(SEVEN):
        for q in SEVEN[i + 1:]:
            if sign[p] in OWN[q] and sign[q] in OWN[p]:
                hs = {house[p], house[q]}
                if hs & {6, 8, 12}:
                    kind, w = "dainya", -0.4
                elif 3 in hs:
                    kind, w = "khala", 0.3
                else:
                    kind, w = "maha", 1.0
                edges.append(_edge(p, q, f"exchange_{kind}", w,
                                   "Phaladeepika ch.6 (parivartana)",
                                   "verse_to_verify", houses=sorted(hs)))

    # ------------------------------------------------ dispositor & star lord
    for p in NINE:
        d = SIGN_LORD[sign[p]]
        if d != p:
            edges.append(_edge(d, p, "dispositor", 0.5, "BPHS 34.16 (sign lord)",
                               directed=True))
        s = P[p]["nak_lord"]
        if s != p:
            edges.append(_edge(s, p, "star_lord", 0.5,
                               "Vimshottari/KP: planet gives results of its star lord",
                               directed=True))
        if nav[p] == sign[p]:
            edges.append(_edge(p, p, "vargottama", 0.3, "classical (vargottama)",
                               "verse_to_verify", directed=True))

    # ------------------------------------------------ positional pairs + navamsa
    for i, p in enumerate(NINE):
        for q in NINE[i + 1:]:
            if {p, q} == {"Rahu", "Ketu"}:
                continue
            dist = (sign[q] - sign[p]) % 12 + 1
            name, w = POS_PAIR[dist]
            if w:
                edges.append(_edge(p, q, "position", w, "classical (bhakoot/dasha relation)",
                                   "traditional", pair=name))
            if nav[p] == nav[q] and sign[p] != sign[q]:
                edges.append(_edge(p, q, "navamsa_conjunction", 0.3,
                                   "classical (D9 yuti)", "traditional"))

    # ------------------------------------------------ planet -> house
    for p in NINE:
        for h in owns[p]:
            edges.append(_edge(p, f"H{h}", "owns", 0.6, "lordship", directed=True))
        edges.append(_edge(p, f"H{house[p]}", "occupies", 0.5, "placement",
                           directed=True))
        for s in whole_sign_aspects(p, sign[p]):
            h = (s - asc_sign) % 12 + 1
            edges.append(_edge(p, f"H{h}", "aspects_house", 0.3, "BPHS ch.26",
                               directed=True))
    # argala on each house (BPHS ch.31): 2,4,11 (5) vs obstruction 12,10,3 (9)
    for h in range(1, 13):
        def occ(k):
            return [p for p in NINE if house[p] == (h + k - 2) % 12 + 1]
        for a, o in [(2, 12), (4, 10), (11, 3), (5, 9)]:
            ga, go = occ(a), occ(o)
            if ga and len(ga) > len(go):
                for p in ga:
                    edges.append(_edge(p, f"H{h}", "argala", 0.3 * np.sign(E[p] or 1),
                                       "BPHS ch.31 (argala)", "verse_to_verify",
                                       directed=True, from_place=a,
                                       obstructed_by=go))

    # ------------------------------------------------ house -> house
    lord_of = {h: SIGN_LORD[(asc_sign + h - 1) % 12] for h in range(1, 13)}
    for h in range(1, 13):
        l = lord_of[h]
        to = house[l]
        if to != h:
            edges.append(_edge(f"H{h}", f"H{to}", "lord_placed_in", 0.5,
                               "bhava-bhavesh (lord of A in B)", directed=True,
                               lord=l))
    for i in range(1, 13):
        for j in range(i + 1, 13):
            if lord_of[i] == lord_of[j]:
                edges.append(_edge(f"H{i}", f"H{j}", "common_lord", 0.4,
                                   "same planet rules both", lord=lord_of[i]))
            li, lj = lord_of[i], lord_of[j]
            if li != lj and house[li] == j and house[lj] == i:
                edges.append(_edge(f"H{i}", f"H{j}", "lord_exchange", 0.8,
                                   "parivartana between lords"))

    # ------------------------------------------------ chains (multi-step)
    def chain(p, nxt):
        seen = [p]
        while True:
            q = nxt(seen[-1])
            if q in seen:
                loop = seen[seen.index(q):]
                return seen, loop
            seen.append(q)
    disp_chains, star_chains = {}, {}
    finals = set()
    for p in NINE:
        c, loop = chain(p, lambda x: SIGN_LORD[sign[x]])
        disp_chains[p] = {"path": c, "ends_in": loop}
        if len(loop) == 1:
            finals.add(loop[0])
        c2, loop2 = chain(p, lambda x: P[x]["nak_lord"])
        star_chains[p] = {"path": c2, "ends_in": loop2}
    for f in finals:
        notes.append(f"{f} is the final dispositor (in own sign): the whole "
                     "chart's results route through it")

    # ------------------------------------------------ hyper relations
    by_sign = {}
    for p in NINE:
        by_sign.setdefault(sign[p], []).append(p)
    for s, mem in by_sign.items():
        if len(mem) >= 3:
            hyper.append({"type": "stellium", "members": mem,
                          "house": (s - asc_sign) % 12 + 1,
                          "weight": round(sum(E[m] for m in mem) / len(mem), 3),
                          "source": "classical (multi-planet yuti)"})
    # kartari is judged with natural malefics and benefics (classical), not functional ones
    mal = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    ben = {"Jupiter", "Venus", "Mercury", "Moon"}
    for h in range(1, 13):
        before = [p for p in NINE if house[p] == (h - 2) % 12 + 1]
        after = [p for p in NINE if house[p] == h % 12 + 1]
        if before and after:
            if set(before) <= mal and set(after) <= mal:
                hyper.append({"type": "papa_kartari", "members": before + [f"H{h}"] + after,
                              "house": h, "weight": -0.5,
                              "source": "classical (kartari yoga)",
                              "meaning": "house hemmed by harmful planets"})
            elif set(before) <= ben and set(after) <= ben:
                hyper.append({"type": "shubha_kartari", "members": before + [f"H{h}"] + after,
                              "house": h, "weight": 0.5,
                              "source": "classical (kartari yoga)",
                              "meaning": "house protected by helpful planets"})
    rh, kh = house["Rahu"], house["Ketu"]
    on_axis = [p for p in SEVEN if house[p] in (rh, kh)]
    hyper.append({"type": "rahu_ketu_axis", "members": ["Rahu", "Ketu"] + on_axis,
                  "axis": tuple(sorted((rh, kh))),
                  "meaning": AXIS_MEANING[tuple(sorted((rh, kh)))],
                  "weight": round((E["Rahu"] + E["Ketu"]) / 2, 3),
                  "source": "BPHS 34.16 / 44.22"})

    return {"edges": edges, "hyper": hyper, "notes": notes,
            "dispositor_chains": disp_chains, "star_lord_chains": star_chains,
            "final_dispositors": sorted(finals), "lord_of": lord_of,
            "_sign": sign, "_house": house}


# ------------------------------------------------ planet modifiers (Tier 2)
def planet_modifiers(g: dict) -> dict:
    """Relational capacity changes: war loser, eclipsed luminary,
    hemmed (kartari), vargottama. Multiplies S, never flips F."""
    mod = {p: {"factor": 1.0, "why": []} for p in NINE}
    R = W.RELATION_MOD
    for e in g["edges"]:
        if e["type"] == "graha_yuddha":
            l = e["detail"]["loser"]
            mod[l]["factor"] *= R["war_loser"]
            mod[l]["why"].append(f"loses planetary war to {e['detail']['winner']}")
        if e["type"] == "grahan_eclipse":
            mod[e["b"]]["factor"] *= R["eclipsed"]
            mod[e["b"]]["why"].append(f"with {e['a']} (eclipse axis)")
        if e["type"] == "vargottama":
            mod[e["a"]]["factor"] *= R["vargottama"]
            mod[e["a"]]["why"].append("vargottama")
    for hy in g["hyper"]:
        if hy["type"] in ("papa_kartari", "shubha_kartari"):
            inside = [p for p in NINE if g["_house"][p] == hy["house"]]
            f = R["papa_kartari"] if hy["type"] == "papa_kartari" else R["shubha_kartari"]
            for p in inside:
                mod[p]["factor"] *= f
                mod[p]["why"].append(hy["type"].replace("_", " "))
    return mod


# ------------------------------------------------ multi-step influence
def influence(g: dict, planets: dict) -> dict:
    """Planet->planet matrix A (q influences p) and planet->house matrix B.
    Indirect effect on a house = sum over paths of length >= 2:
        E_q * [ (lA + l^2 A^2 + ...) B ]_{q,h}
    The direct step (k=0) is already in the house score, so only the
    chain part is added -> no double counting."""
    idx = {p: i for i, p in enumerate(NINE)}
    A = np.zeros((9, 9))
    B = np.zeros((9, 12))
    types_pp = {"aspect", "conjunction", "dispositor", "star_lord",
                "exchange_maha", "exchange_khala", "exchange_dainya"}
    for e in g["edges"]:
        a, b, w = e["a"], e["b"], abs(e["weight"])
        if e["type"] in types_pp and a in idx and b in idx and a != b:
            A[idx[a], idx[b]] += w
            if not e["directed"]:
                A[idx[b], idx[a]] += w
        if e["type"] in ("owns", "occupies", "aspects_house"):
            B[idx[a], int(b[1:]) - 1] += w
    # row-normalise so influence is shared, then decay
    rs = A.sum(axis=1, keepdims=True)
    A = np.divide(A, rs, out=np.zeros_like(A), where=rs > 0)
    lam = W.RELATION_MOD["decay"]
    M = np.zeros_like(A)
    Ak = np.eye(9)
    for k in range(1, W.RELATION_MOD["max_steps"] + 1):
        Ak = Ak @ (lam * A)
        M += Ak
    H = M @ B                         # indirect planet -> house reach
    Evec = np.array([planets[p]["E"] for p in NINE])
    net = Evec @ H                    # per house
    scale = W.RELATION_MOD["network_scale"]
    house_net = {h + 1: float(net[h] * scale) for h in range(12)}

    # explanation: top paths (length 2-3) for each house
    paths = {}
    for h in range(12):
        cands = []
        for q in NINE:
            for p in NINE:
                w1 = lam * A[idx[q], idx[p]]
                if w1 <= 0 or B[idx[p], h] == 0:
                    continue
                c = planets[q]["E"] * w1 * B[idx[p], h]
                cands.append((abs(c), c, f"{q} -> {p} -> H{h+1}"))
                for r in NINE:
                    w2 = lam * A[idx[p], idx[r]]
                    if w2 <= 0 or B[idx[r], h] == 0 or r in (q, p):
                        continue
                    c2 = planets[q]["E"] * w1 * w2 * B[idx[r], h]
                    cands.append((abs(c2), c2, f"{q} -> {p} -> {r} -> H{h+1}"))
        cands.sort(reverse=True)
        paths[h + 1] = [{"path": s, "contribution": round(float(c * scale), 4)}
                        for _, c, s in cands[:3]]
    return {"house_network": house_net, "top_paths": paths,
            "spectral_radius": float(max(abs(np.linalg.eigvals(lam * A))))}


# ------------------------------------------------ axes
def axes(houses: list, g: dict) -> list:
    hs = {h["house"]: h for h in houses}
    out = []
    for a, b in AXES:
        on = [p for p in NINE if g["_house"][p] in (a, b)]
        sa, sb = hs[a]["score"], hs[b]["score"]
        out.append({"axis": f"{a}-{b}", "meaning": AXIS_MEANING[(a, b)][0],
                    "meaning_hi": AXIS_MEANING[(a, b)][1],
                    "total": round(sa + sb, 3), "balance": round(sa - sb, 3),
                    "planets_on_axis": on,
                    "nodes_here": bool({"Rahu", "Ketu"} & set(on))})
    return out


# ------------------------------------------------ pair view
PAIR_TYPES = {"compound_relation", "conjunction", "aspect", "mutual_aspect",
              "exchange_maha", "exchange_khala", "exchange_dainya", "position",
              "navamsa_conjunction", "graha_yuddha", "grahan_eclipse",
              "dispositor", "star_lord"}


BOND_TYPES = {"conjunction", "aspect", "mutual_aspect", "exchange_maha",
              "exchange_khala", "exchange_dainya", "dispositor", "star_lord",
              "navamsa_conjunction", "graha_yuddha", "grahan_eclipse"}
HARMONY_TYPES = {"compound_relation", "position", "exchange_maha",
                 "exchange_khala", "exchange_dainya", "graha_yuddha",
                 "grahan_eclipse"}


def pair_matrix(g: dict) -> list:
    """Two separate numbers for every planet pair:
       bond    = how tightly linked (conjunction, aspects, exchange,
                 dispositor, star lord...), always >= 0
       harmony = do they get along (compound friendship both ways,
                 6/8 or 5/9 placement, kind of exchange, war/eclipse)
    Tight bond + low harmony = friction (they act together but clash)."""
    pairs = {}
    for e in g["edges"]:
        if e["type"] not in PAIR_TYPES or e["a"] == e["b"]:
            continue
        if e["a"] not in NINE or e["b"] not in NINE:
            continue
        k = tuple(sorted((e["a"], e["b"])))
        d = pairs.setdefault(k, {"pair": k, "bond": 0.0, "harmony": 0.0,
                                 "links": []})
        if e["type"] in BOND_TYPES:
            d["bond"] += abs(e["weight"])
        if e["type"] in HARMONY_TYPES:
            d["harmony"] += e["weight"]
        if e["type"] == "compound_relation":
            label = f"{e['a']} sees {e['b']} as {e['detail']['value']}"
        elif e["type"] == "position":
            label = e["detail"]["pair"]
        elif e["directed"]:
            label = f"{e['a']} {e['type']} {e['b']}"
        else:
            label = e["type"]
        d["links"].append(label)
    out = []
    for d in pairs.values():
        d["bond"], d["harmony"] = round(d["bond"], 3), round(d["harmony"], 3)
        if d["bond"] >= 0.5 and d["harmony"] <= -0.25:
            d["reading"], d["reading_hi"] = "friction (linked but clashing)", "टकराव"
        elif d["bond"] >= 0.5 and d["harmony"] >= 0.25:
            d["reading"], d["reading_hi"] = "alliance (linked and friendly)", "सहयोग"
        elif d["bond"] >= 0.5:
            d["reading"], d["reading_hi"] = "working link (neutral)", "सामान्य संबंध"
        else:
            d["reading"], d["reading_hi"] = ("distant", "दूर का संबंध")
        out.append(d)
    return sorted(out, key=lambda d: -(d["bond"] + abs(d["harmony"])))


def derived_reading(b, relation: str, area: str = "general", today=None) -> dict:
    """Bhavat-bhavam reading of a relative from the client's chart; lives in bhavat_bhavam.py (lazy import: analysis imports this module)."""
    from bhavat_bhavam import derived_reading as _dr
    return _dr(b, relation, area, today)
