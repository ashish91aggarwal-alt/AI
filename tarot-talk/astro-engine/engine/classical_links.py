"""
Chart-level classical patterns that the life-area model uses on top of single-planet links.
Added after the Dec 2026 outside review (ChatGPT, Gemini), which found these missing:

  dhana yogas      lords of 1, 2, 5, 9, 11 joined (conjunction, exchange, mutual aspect)       BPHS 41
  parivartana      sign exchange, classed Maha / Khala / Dainya by the houses involved          Phaladeepika 6.32-34
  viparita         6/8/12 lord in 6/8/12, formed only when it is not joined with the
                   lagna lord or a non-dusthana trikona lord (those spoil it)                   Uttara Kalamrita 4; BPHS 36
  badhaka          lord of the 11th (movable), 9th (fixed) or 7th (dual) lagna: obstruction    Prashna Marga 15 (tradition)
  birth-time       which divisional-chart lagnas change if the birth time is off by a few
                   minutes: those vargas are not used for that chart                           engine policy

Every weight here is an expert prior, like the rest of the model.
"""
from __future__ import annotations

from datetime import timedelta

from chart import BirthData, SIGN_LORD, OWN, vedic_chart, SIGNS
from analysis import aspects_of
import vargas as V

KENDRA, KONA, DUSTHANA = {1, 4, 7, 10}, {1, 5, 9}, {6, 8, 12}
SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
MOVABLE, FIXED = {0, 3, 6, 9}, {1, 4, 7, 10}

W = {"dhana": 0.25, "maha": 0.4, "khala": 0.1, "dainya": -0.25, "viparita": 0.3, "badhaka": -0.15,
     "relation": {"conjunction": 1.0, "exchange": 1.0, "mutual_aspect": 0.7}}


def _ord(n):
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def _lords(asc):
    return {h: SIGN_LORD[(asc + h - 1) % 12] for h in range(1, 13)}


def _owned(p, asc):
    return {((s - asc) % 12) + 1 for s in OWN.get(p, [])}


def relation(p, q, sign_of):
    sp, sq = sign_of[p], sign_of[q]
    if sp == sq:
        return "conjunction"
    if sp in OWN.get(q, []) and sq in OWN.get(p, []):
        return "exchange"
    if sq in aspects_of(p, sp) and sp in aspects_of(q, sq):
        return "mutual_aspect"
    return None


def patterns(ctx) -> list:
    """returns [{name, kind: +1/-1, members, houses, weight, why, src}] for one chart"""
    asc, so, P = ctx["asc"], ctx["sign_of"], ctx["P"]
    L = _lords(asc)
    S = lambda ms: min(P[m]["S"] for m in ms)
    out = []

    # dhana yogas: wealth-house lords joined
    wealth = {1, 2, 5, 9, 11}
    pairs = {}
    for h1 in sorted(wealth):
        for h2 in sorted(wealth):
            p, q = L[h1], L[h2]
            if h1 >= h2 or p == q:
                continue
            r = relation(p, q, so)
            if r:
                key = tuple(sorted((p, q)))
                pairs.setdefault(key, {"r": r, "roles": set()})["roles"] |= {(p, h1), (q, h2)}
    for (p, q), v in pairs.items():
        # strength (shadbala, already reduced for combustion and debilitation) sets how much it delivers
        w = W["dhana"] * W["relation"][v["r"]] * S([p, q])
        roles = ", ".join(f"{_ord(h)} lord {m}" for m, h in sorted(v["roles"], key=lambda x: x[1]))
        out.append(dict(name="Dhana yoga", kind=1, members=[p, q], houses=[2, 11], weight=round(w, 3),
                        why=f"{roles} joined by {v['r'].replace('_', ' ')}; delivers in proportion to their strength",
                        areas=["money_income", "savings_retention", "business", "debt_loans"], src="BPHS 41"))

    # parivartana (sign exchange)
    for i, p in enumerate(SEVEN):
        for q in SEVEN[i + 1:]:
            if so[p] in OWN.get(q, []) and so[q] in OWN.get(p, []):
                hp, hq = (so[q] - asc) % 12 + 1, (so[p] - asc) % 12 + 1      # houses whose signs they hold
                hs = {hp, hq}
                if hs & DUSTHANA:
                    k, w = "Dainya parivartana", W["dainya"]
                elif 3 in hs:
                    k, w = "Khala parivartana", W["khala"]
                else:
                    k, w = "Maha parivartana", W["maha"]
                out.append(dict(name=k, kind=1 if w > 0 else -1, members=[p, q], houses=sorted(hs),
                                weight=round(w * S([p, q]), 3), why=f"{p} and {q} exchange signs (houses {sorted(hs)})",
                                src="Phaladeepika 6.32-34"))

    # viparita, with the spoiling condition
    dus_lords = {L[h] for h in DUSTHANA}
    for dh, nm in ((6, "Harsha"), (8, "Sarala"), (12, "Vimala")):
        l = L[dh]
        h_in = P[l]["house"]
        if h_in not in DUSTHANA:
            continue
        if 1 in _owned(l, asc):
            out.append(dict(name=f"{nm} (mixed)", kind=0, members=[l], houses=[dh, h_in], weight=0.0,
                            why=f"{_ord(dh)} lord {l} in house {h_in}, but {l} is also the lagna lord: read as mixed, no bonus",
                            src="engine policy (conservative)"))
            continue
        if h_in == dh:
            continue                          # own-house dusthana: not the strict viparita raja yoga
        joined = [g for g in SEVEN if g != l and so[g] == so[l] and g not in dus_lords]
        if joined:
            continue                          # association with a non-dusthana lord spoils it
        out.append(dict(name=f"Viparita raja yoga ({nm})", kind=1, members=[l], houses=[dh, h_in],
                        weight=round(W["viparita"] * min(1.2, P[l]["S"]), 3),
                        why=f"{_ord(dh)} lord {l} in the {_ord(h_in)}, another dusthana, joined by no other lord",
                        areas=["debt_loans", "enemies_competition", "legal_disputes", "status_reputation", "general"],
                        src="Uttara Kalamrita 4; BPHS 36"))

    # raja yogas already found by the main analysis (kendra-kona and 5th-9th lords), not cancelled
    for y in ctx.get("r", {}).get("yogas", []):
        if y["yoga"].startswith("Raja yoga") and not y.get("cancelled_because"):
            out.append(dict(name=y["yoga"], kind=1, members=y["members"], houses=[10, 1, 9],
                            weight=round(0.3 * min(1.0, abs(y["effective_weight"])), 3), why=y["why"],
                            areas=["career_job", "status_reputation", "government_authority", "business", "general", "luck_fortune"],
                            src=y["source"]))

    # badhaka
    bh = 11 if asc in MOVABLE else (9 if asc in FIXED else 7)
    bl = L[bh]
    out.append(dict(name="Badhaka lord", kind=-1, members=[bl], houses=[bh], weight=W["badhaka"], scored_by="drivers", why=f"{bl} rules the {_ord(bh)}, the obstruction (badhaka) house for this lagna",
                    src="Prashna Marga 15 (tradition)"))
    return out


def pattern_effect(pats, d, active, key=None):
    """area-level effect of chart patterns: sum of weights x overlap with the area's houses.
    Badhaka counts only when its lord is linked to the area's houses, and more when running in the dasha."""
    hw = {int(h): w for h, w in d["houses"]["primary"].items() if w > 0}     # primary houses only: no leaking
    tot, used = 0.0, []
    for p in pats:
        if p.get("areas") and key not in p["areas"]:
            continue
        if p.get("scored_by") or not p["weight"]:
            continue
        ov = max((hw.get(h, 0) for h in p["houses"]), default=0)
        if not ov:
            continue
        w = p["weight"] * ov
        tot += w
        used.append({**p, "effect": round(w, 3)})
    return max(-0.3, min(0.3, tot)), used, round(tot, 3)


VARGAS_CHECKED = ["D2", "D3", "D4", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D30"]


def birth_time_stability(b: BirthData, minutes: int = 5) -> dict:
    """lagna sign and each varga lagna at birth time -/+ minutes. Unstable ones are not to be trusted."""
    def at(sec):
        u = b.utc() + timedelta(seconds=sec) + timedelta(hours=b.tz_hours)
        b2 = BirthData(u.year, u.month, u.day, u.hour, u.minute, b.tz_hours, b.lat, b.lon, second=u.second)
        v = vedic_chart(b2)
        moon = [p["longitude"] for p in v["planets"] if p["name"] == "Moon"][0]
        return v["lagna"]["longitude"], moon
    samples = [at(s) for s in range(-minutes * 60, minutes * 60 + 1, 30)]
    lag = [V.all_vargas({"Lagna": l})["Lagna"] for l, _ in samples]
    moo = [V.all_vargas({"Moon": m})["Moon"] for _, m in samples]
    unstable = [v for v in VARGAS_CHECKED if len({x[v] for x in lag}) > 1 or len({x[v] for x in moo}) > 1]
    return {"minutes": minutes, "step_seconds": 30, "lagna_stable": len({int(l // 30) for l, _ in samples}) == 1,
            "unstable_vargas": unstable, "lagna_longitude": round(samples[len(samples) // 2][0], 3)}
