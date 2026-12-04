"""
Corroboration layer: chart facts the engine already computed but the life-area score did not use.
Added after the Dec 2026 completeness review (ChatGPT A1-A3, Gemini 'MUST' list); reworked after the
re-review the same day, which found signed bonuses where the classics only speak of capacity.

Two kinds of check, kept apart:

  CAPACITY (how fully the area's results come, good or bad) - scales the score toward or away from zero,
  never flips or adds a direction. Factor stays within 0.85..1.10.
    sav          Sarvashtakavarga bindus of the area's first main house: 28+ (the conventional mark,
                 about 337/12) = fuller results, 24 or less = thinner. Houses 8 and 12 are skipped:
                 their bindu rules depend on the outcome asked (BPHS 66-72)                     x1.05 / x0.95
    vargottama   main house lord in the same sign in D1 and D9 = steadier, fuller results       x1.03
    baladi       main house lord's age state; share of results 1/4, 1/2, full, small, nil
                 (Bala, Kumara, Yuva, Vriddha, Mrita, BPHS 45)                    x0.90 Mrita, x0.95 Bala/Vriddha
  NOTES (shown, never scored) - the reviewers found that counting benefics minus malefics is not a
  Jaimini rule, so these are listed for the reader and the astrologer, with the convention named:
    karakamsha   AK's navamsa sign (swamsha, read in D9) and planets in D9 in it or in the 10th
                 (work) / 12th (moksha) from it. Purpose (1st) and service (12th) are modern extensions.
    arudha       AL with the 10th and 11th from it (image, work and gains as seen, kept separate);
                 UL and the 2nd from it (marriage and its continuity). Planets there are listed.
    period_pair  mahadasha and antardasha lords 6/8 or 2/12 from each other = a period with friction
                 (tradition); other distances are reported as 'no friction from placement', not as help.
  AGREEMENT (labelled 'how much the chart signals agree', not confidence in an outcome):
    house score, the house lord's own condition, and the area's karakas (weighted by the area's
    karaka weights). Missing birth-time stability, or an unstable varga used by the area, lowers it.
Weights are engineering priors, not classical prescriptions and not fitted to outcomes.
"""
from __future__ import annotations

from chart import SIGNS, SIGN_LORD
from strength import ashtakavarga

CAP_LO, CAP_HI = 0.85, 1.10
KARAKAMSHA_AREAS = {"spirituality": (12, "classical"), "career_job": (10, "classical"),
                    "purpose_meaning": (1, "modern extension"), "service_giving": (12, "modern extension")}
AL_AREAS = {"status_reputation", "public_image_online", "self_personality", "leadership"}
UL_AREAS = {"marital_harmony", "marriage_timing", "separation_divorce"}
BALADI_SHARE = {"Bala": 0.95, "Kumara": 1.0, "Yuva": 1.0, "Vriddha": 0.95, "Mrita": 0.90}


def _sav(ctx):
    if "_sav" not in ctx:
        so = dict(ctx["sign_of"])
        so["Lagna"] = ctx["asc"]
        ctx["_sav"] = ashtakavarga({k: v for k, v in so.items() if k not in ("Rahu", "Ketu")})["sav"]
    return ctx["_sav"]


def _baladi(lon):
    s, part = int(lon // 30), int((lon % 30) // 6)
    i = part if s % 2 == 0 else 4 - part
    return ["Bala", "Kumara", "Yuva", "Vriddha", "Mrita"][i]


def _in_signs(sign_map, signs):
    want = list(dict.fromkeys(signs))                 # dedupe (1st from karakamsha = karakamsha itself)
    return [p for p, s in sign_map.items() if s in want]


def _ord(n):
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def period_pair(ctx, chain):
    if len(chain) < 2:
        return None
    md, ad = chain[0]["lord"], chain[1]["lord"]
    if md == ad:
        return {"md": md, "ad": ad, "relation": "same", "note": f"{md} period, its own sub-period"}
    d = (ctx["sign_of"][ad] - ctx["sign_of"][md]) % 12 + 1
    if d in (6, 8, 2, 12):
        return {"md": md, "ad": ad, "distance": d, "relation": "friction",
                "note": f"{ad} sits {_ord(d)} from {md}: by tradition the two period lords pull apart, so results come with effort"}
    return {"md": md, "ad": ad, "distance": d, "relation": "no_friction",
            "note": f"{ad} sits {_ord(d)} from {md}: no friction from their placement"}


def corroborate(ctx, d: dict, domain: str, rows: dict, chain: list) -> dict:
    asc, so = ctx["asc"], ctx["sign_of"]
    prim = sorted(((int(h), w) for h, w in d["houses"]["primary"].items()), key=lambda x: -x[1])
    if not prim:
        return {"capacity": 1.0, "checks": [], "notes": [], "confidence": "low", "agreement": None,
                "period": period_pair(ctx, chain)}
    checks, notes, cap = [], [], 1.0
    h0 = prim[0][0]
    if h0 not in (8, 12):
        b = _sav(ctx)[(asc + h0 - 1) % 12]
        if b >= 28 or b <= 24:
            f = 1.05 if b >= 28 else 0.95
            cap *= f
            checks.append({"check": "sav", "factor": f, "why": f"house {h0} has {b} ashtakavarga points "
                           f"({'at or above' if b >= 28 else 'below'} the usual mark of 28), so its results come "
                           f"{'more' if b >= 28 else 'less'} fully"})
    lord = SIGN_LORD[(asc + h0 - 1) % 12]
    if ctx["vg"].get(lord, {}).get("D9") == so[lord]:
        cap *= 1.03
        checks.append({"check": "vargottama", "factor": 1.03, "why": f"{lord}, lord of house {h0}, is vargottama: steadier results"})
    st = _baladi(ctx["lons"][lord])
    if BALADI_SHARE[st] < 1:
        cap *= BALADI_SHARE[st]
        checks.append({"check": "baladi", "factor": BALADI_SHARE[st],
                       "why": f"{lord}, lord of house {h0}, is in {st} avastha: it gives only part of its results"})
    cap = max(CAP_LO, min(CAP_HI, cap))

    if domain in KARAKAMSHA_AREAS and "AK" in ctx["chara"]:
        n, conv = KARAKAMSHA_AREAS[domain]
        ak = ctx["chara"]["AK"]
        d9 = {p: v["D9"] for p, v in ctx["vg"].items() if p != "Lagna" and "D9" in v}
        kl = d9.get(ak)
        if kl is not None:
            ps = _in_signs(d9, [kl, (kl + n - 1) % 12])
            notes.append({"check": "karakamsha", "convention": f"swamsha (D9); house {n} from it ({conv})",
                          "why": f"karakamsha {SIGNS[kl]}" + (f"; in D9 there or {_ord(n)} from it: {', '.join(ps)}" if ps
                                                            else "; no planet there or in the house that matters from it")})
    for key, offs, label in (("AL", [(0, "image"), (9, "work as others see it"), (10, "gains as others see them")], AL_AREAS),
                             ("UL", [(0, "marriage"), (1, "continuity of marriage")], UL_AREAS)):
        if domain in label and ctx["arudha"].get(key) is not None:
            a = ctx["arudha"][key]
            for o, what in offs:
                ps = _in_signs(so, [(a + o) % 12])
                if ps:
                    notes.append({"check": "arudha", "why": f"{what}: {', '.join(ps)} in {SIGNS[(a + o) % 12]} ({_ord(o + 1)} from {key})"})

    # agreement of three signals (not independent proof: the house score already uses some of the same planets)
    hs = ctx["H"][h0]["score"]
    ls = rows[lord]["q_karaka"] if lord in rows else 0            # the lord's own condition, not its total contribution
    kw = {p: w for p, w in d.get("karakas", {}).items() if p in rows}
    kq = sum(rows[p]["q_karaka"] * w for p, w in kw.items()) / sum(kw.values()) if kw else 0
    signs = [x > 0.05 for x in (hs, ls, kq) if abs(x) > 0.05]
    pos, neg = sum(signs), len(signs) - sum(signs)
    agree = len(signs) >= 2 and (pos == 0 or neg == 0)
    level = 0 if len(signs) < 2 else 2 if agree and len(signs) == 3 else 1 if max(pos, neg) >= 2 else 0
    stab = ctx.get("stability")
    if not stab or not stab.get("lagna_stable", False):
        level = 0                                                  # unknown or unstable lagna
    elif d.get("varga") and d["varga"][0] in stab.get("unstable_vargas", []):
        level = max(0, level - 1)
    conf = ["low", "medium", "high"][level]
    return {"capacity": round(cap, 3), "checks": checks, "notes": notes, "confidence": conf,
            "agreement": {"house": round(hs, 2), "lord_condition": round(ls, 2), "karaka": round(kq, 2), "agree": agree},
            "period": period_pair(ctx, chain)}
