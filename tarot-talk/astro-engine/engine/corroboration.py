"""
Corroboration layer: chart facts the engine already computed but the life-area score did not use.
Added after the Dec 2026 completeness review (ChatGPT A1-A3, Gemini 'MUST' list).

Each check is scoped to ONE area and adds a small, capped adjustment plus a plain reason.
The raw score is kept next to the adjusted one, so every change can be audited.

  sav            Sarvashtakavarga bindus of the area's main houses: 28+ supports, 24 or less
                 strains; reversed for 8 and 12, where fewer bindus mean fewer losses (BPHS 66-72; 28 ~ 337/12)  +-0.04 each
  bbk            bhava (house), bhavesh (its lord) and karaka agree or not (BPHS bhava rules)    confidence only
  vargottama     main house lord in the same sign in D1 and D9 = steadier results               +0.03
  baladi         main house lord in Mrita (dead) or Bala (infant) avastha gives a small
                 share of its results (BPHS 45)                                                -0.03
  karakamsha     AK's navamsa sign (Jaimini 1.2): benefics there or in the 12th from it
                 (spirituality) or 10th from it (career, purpose)                             +-0.04
  arudha_view    AL for public image and status, UL and 2nd from UL for marriage (Jaimini):
                 natural benefics in them help, malefics strain                               +-0.03
  period_pair    mahadasha and antardasha lords' places from each other: 6/8 or 2/12 = a
                 mixed period, 1/7 or trines = cooperating (Parashari dasha rules)              timing note
Total adjustment capped at +-0.12. Confidence: high / medium / low from agreement and birth-time
stability. Weights are expert priors, like the rest of the model, not fitted to outcomes.
"""
from __future__ import annotations

from chart import SIGNS, SIGN_LORD
from strength import ashtakavarga

BEN = {"Jupiter", "Venus", "Mercury", "Moon"}
MAL = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
CAP = 0.12
W = {"sav": 0.04, "vargottama": 0.03, "baladi": 0.03, "karakamsha": 0.04, "arudha": 0.03}
KARAKAMSHA_AREAS = {"spirituality": 12, "purpose_meaning": 1, "career_job": 10, "service_giving": 12}
AL_AREAS = {"status_reputation", "public_image_online", "self_personality", "leadership"}
UL_AREAS = {"marital_harmony", "marriage_timing", "separation_divorce"}


def _sav(ctx):
    if "_sav" not in ctx:
        so = dict(ctx["sign_of"])
        so["Lagna"] = ctx["asc"]
        ctx["_sav"] = ashtakavarga({k: v for k, v in so.items() if k not in ("Rahu", "Ketu")})["sav"]
    return ctx["_sav"]


def _occupants(ctx, sign):
    return [p for p, s in ctx["sign_of"].items() if s == sign]


def _benefic_balance(ctx, signs):
    ps = [p for s in signs for p in _occupants(ctx, s)]
    return sum(1 for p in ps if p in BEN) - sum(1 for p in ps if p in MAL), ps


def _baladi(lon):
    s, part = int(lon // 30), int((lon % 30) // 6)
    i = part if s % 2 == 0 else 4 - part
    return ["Bala", "Kumara", "Yuva", "Vriddha", "Mrita"][i]


def period_pair(ctx, chain):
    if len(chain) < 2:
        return None
    md, ad = chain[0]["lord"], chain[1]["lord"]
    if md == ad:
        return {"md": md, "ad": ad, "relation": "same", "note": f"{md} period, its own sub-period"}
    d = (ctx["sign_of"][ad] - ctx["sign_of"][md]) % 12 + 1
    rel = "mixed" if d in (6, 8, 2, 12) else "cooperating" if d in (1, 5, 7, 9) else "neutral"
    note = {"mixed": f"{ad} sits {d}th from {md}: the two period lords pull apart; results come with effort",
            "cooperating": f"{ad} sits {d}th from {md}: the period lords work together",
            "neutral": f"{ad} sits {d}th from {md}: neither strong help nor strain between period lords"}[rel]
    return {"md": md, "ad": ad, "distance": d, "relation": rel, "note": note}


def corroborate(ctx, d: dict, domain: str, rows: dict, chain: list) -> dict:
    asc, so = ctx["asc"], ctx["sign_of"]
    prim = sorted(((int(h), w) for h, w in d["houses"]["primary"].items()), key=lambda x: -x[1])
    checks, adj = [], 0.0
    if not prim:
        return {"adjust": 0.0, "checks": [], "confidence": "low", "agreement": None, "period": period_pair(ctx, chain)}
    sav = _sav(ctx)
    twelfth_good = any("12th lord and 12th-house" in x for x in d.get("polarity", []))
    for h, w in prim[:2]:
        b = sav[(asc + h - 1) % 12]
        if h == 12 and twelfth_good:
            continue                     # for moksha/foreign the 12th has no signed bindu rule
        if b >= 28 or b <= 24:
            sign = (1 if b >= 28 else -1) * (-1 if h in (8, 12) else 1)   # fewer bindus in 8/12 = fewer losses (BPHS 66-72)
            e = W["sav"] * w * sign
            adj += e
            checks.append({"check": "sav", "effect": round(e, 3),
                           "why": f"house {h} has {b} ashtakavarga points ({'above' if b >= 28 else 'below'} the average of 28)"})
    h0 = prim[0][0]
    lord = SIGN_LORD[(asc + h0 - 1) % 12]
    if ctx["vg"].get(lord, {}).get("D9") == so[lord]:
        adj += W["vargottama"]
        checks.append({"check": "vargottama", "effect": W["vargottama"], "why": f"{lord}, lord of house {h0}, is vargottama (same sign in D1 and D9)"})
    st = _baladi(ctx["lons"][lord]) if lord in ctx["lons"] else None
    if st in ("Mrita", "Bala"):
        adj -= W["baladi"]
        checks.append({"check": "baladi", "effect": -W["baladi"], "why": f"{lord}, lord of house {h0}, is in {st} avastha: gives a small share of its results"})
    if domain in KARAKAMSHA_AREAS and "AK" in ctx["chara"]:
        ak = ctx["chara"]["AK"]
        kl = ctx["vg"].get(ak, {}).get("D9")
        if kl is not None:
            tgt = (kl + KARAKAMSHA_AREAS[domain] - 1) % 12
            bal, ps = _benefic_balance(ctx, [kl, tgt])
            if bal:
                e = W["karakamsha"] * (1 if bal > 0 else -1)
                adj += e
                checks.append({"check": "karakamsha", "effect": e,
                               "why": f"karakamsha {SIGNS[kl]}: {', '.join(ps)} in it or the house that matters from it"})
    if domain in AL_AREAS or domain in UL_AREAS:
        key = "AL" if domain in AL_AREAS else "UL"
        a = ctx["arudha"].get(key)
        if a is not None:
            signs = [a, (a + 9) % 12, (a + 10) % 12] if key == "AL" else [a, (a + 1) % 12]
            bal, ps = _benefic_balance(ctx, signs)
            if bal:
                e = W["arudha"] * (1 if bal > 0 else -1)
                adj += e
                checks.append({"check": "arudha_view", "effect": e,
                               "why": f"{key} in {SIGNS[a]}: {', '.join(ps)} there or in the houses that show {'image' if key == 'AL' else 'continuity of marriage'}"})
    # bhava - bhavesh - karaka agreement (confidence, not score)
    hs = ctx["H"][h0]["score"]
    ls = rows[lord]["c"] if lord in rows else 0
    ks = [rows[p]["q_karaka"] for p in d.get("karakas", {}) if p in rows]
    kq = sum(ks) / len(ks) if ks else 0
    signs = [x > 0.05 for x in (hs, ls, kq) if abs(x) > 0.05]
    pos, neg = sum(signs), len(signs) - sum(signs)
    agree = len(signs) >= 2 and (pos == 0 or neg == 0)
    adj = max(-CAP, min(CAP, adj))
    unstable = not ctx.get("stability", {}).get("lagna_stable", True)
    # high: house, lord and karaka all point the same way; medium: two of three; low: split, too few, or lagna unsure
    conf = "low" if unstable or len(signs) < 2 else "high" if agree and len(signs) == 3 else \
        "medium" if max(pos, neg) >= 2 or agree else "low"
    return {"adjust": round(adj, 3), "checks": checks, "confidence": conf,
            "agreement": {"house": round(hs, 2), "lord": round(ls, 2), "karaka": round(kq, 2), "agree": agree},
            "period": period_pair(ctx, chain)}
