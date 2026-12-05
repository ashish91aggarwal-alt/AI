"""
Corroboration layer: chart facts the engine already computed but the life-area score did not use.
Added after the Dec 2026 completeness review (ChatGPT A1-A3, Gemini 'MUST' list); reworked after the
re-review the same day, which found signed bonuses where the classics only speak of capacity.

Two kinds of check, kept apart:

  CAPACITY (how fully the area's results come, good or bad) - scales the score toward or away from zero,
  never flips or adds a direction. Factor stays within 0.85..1.10.
    (SAV bindus were here; removed because the house part already counts them: evidence ledger dedupe)
    baladi       main house lord's age state; share of results 1/4, 1/2, full, 1/4, nil
                 (Bala, Kumara, Yuva, Vriddha, Mrita, BPHS 45)               factor 0.85 + 0.15 x share
    (vargottama removed: shadbala's saptavargaja bala already holds D9 dignity)
  NOTES (shown, never scored): typed Jaimini rules in jaimini_rules.py (AK-AmK link, karakamsha 10th/12th,
  AL 11th/12th/3rd/6th, UL and 2nd from UL, all with rashi drishti). Earlier version, kept for the record:
    karakamsha   AK's navamsa sign (swamsha, read in D9) and planets in D9 in it or in the 10th
                 (work) / 12th (moksha) from it. Purpose (1st) and service (12th) are modern extensions.
    arudha       AL with the 10th and 11th from it (image, work and gains as seen, kept separate);
                 UL and the 2nd from it (marriage and its continuity). Planets there are listed.
    period_pair  mahadasha and antardasha lords 6/8 or 2/12 from each other = a period with friction
                 (tradition); other distances are reported as 'no friction from placement', not as help.
  Also notes: argala / virodhargala on the main house (BPHS 31), KP cusp sub-lord cross-check for areas
  with a KP event, and Jupiter-Saturn double transit over the main houses now.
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
BALADI_SHARE = {"Bala": 0.25, "Kumara": 0.5, "Yuva": 1.0, "Vriddha": 0.25, "Mrita": 0.0}   # BPHS 45, as classical.py
BALADI_FACTOR = lambda share: round(0.85 + 0.15 * share, 3)          # share 1 -> x1.00, 0 -> x0.85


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


def _argala(ctx, h):
    """BPHS 31 / Jaimini: planets in the 2nd, 4th and 11th from a house intervene for it (argala);
    planets in the 12th, 10th and 3rd obstruct that (virodhargala). Shown as a note."""
    asc, so = ctx["asc"], ctx["sign_of"]
    s = (asc + h - 1) % 12
    at = lambda k: [p for p, x in so.items() if x == (s + k - 1) % 12]
    arg = {2: at(2), 4: at(4), 11: at(11)}
    vir = {12: at(12), 10: at(10), 3: at(3)}
    live = [k for k, ps in arg.items() if ps and len(ps) > len(vir[{2: 12, 4: 10, 11: 3}[k]])]
    if not live:
        return None
    names = sorted({p for k in live for p in arg[k]})
    return {"check": "argala", "rule": "argala", "why": f"argala on house {h}: {', '.join(names)} in the "
            f"{', '.join(_ord(k) for k in live)} from it, not outnumbered by planets in the obstructing houses: "
            "outside events step in for this area", "source": "BPHS 31; JUS 1.1"}


def _kp_note(ctx, d, b):
    ev = d.get("kp")
    if not ev or b is None:
        return None
    try:
        import kp as KP
        from chart import kp_chart
        if "_kp" not in ctx:
            ctx["_kp"] = kp_chart(b)
        j = KP.judge(ctx["_kp"], ev)
    except Exception:
        return None
    return {"check": "kp", "rule": "kp_sub_lord", "why": f"KP cross-check: the {_ord(j['cusp'])} cusp sub-lord {j['cusp_sub_lord']} "
            f"reads {({'supported': 'supportive', 'supported with delays/effort': 'supportive with effort'}).get(j['verdict'], 'mixed (an astrologer should look closer)')} "
            f"for {ev.replace('_', ' ')} (KP is a separate school: a cross-check, not scored)", "source": j["source"]}


def _double_transit(ctx, d, b, today):
    if b is None or today is None:
        return None
    try:
        import transits as T
        from chart import vedic_chart
        if "_vc" not in ctx:
            ctx["_vc"] = vedic_chart(b)
        hs = T.double_transit(ctx["_vc"], today)
    except Exception:
        return None
    prim = [int(h) for h in d["houses"]["primary"]]
    hit = [h for h in prim if h in hs]
    if not hit:
        return None
    return {"check": "transit", "rule": "double_transit", "why": f"Jupiter and Saturn both touch house {', '.join(map(str, hit))} "
            "by transit now: a classic window for this area to move (with the running period's support)", "source": "K.N. Rao double-transit practice"}


def corroborate(ctx, d: dict, domain: str, rows: dict, chain: list, b=None, today=None) -> dict:
    asc, so = ctx["asc"], ctx["sign_of"]
    prim = sorted(((int(h), w) for h, w in d["houses"]["primary"].items()), key=lambda x: -x[1])
    if not prim:
        return {"capacity": 1.0, "checks": [], "notes": [], "confidence": "low", "agreement": None,
                "period": period_pair(ctx, chain)}
    checks, notes, cap = [], [], 1.0
    h0 = prim[0][0]
    # SAV bindus are already in the house part (domain_model), so they are not counted again here
    lord = SIGN_LORD[(asc + h0 - 1) % 12]
    # vargottama is not added: shadbala's saptavargaja bala already counts D9 dignity (independent review)
    st = _baladi(ctx["lons"][lord])
    if BALADI_SHARE[st] < 1:
        f = BALADI_FACTOR(BALADI_SHARE[st])
        cap *= f
        checks.append({"check": "baladi", "factor": f,
                       "why": f"{lord}, lord of house {h0}, is in {st} avastha: classically it gives "
                              f"{ {0.5: 'half', 0.25: 'a quarter', 0.0: 'little'}[BALADI_SHARE[st]] } of its results"})
    cap = max(CAP_LO, min(CAP_HI, cap))

    import jaimini_rules as JR                      # typed Jaimini rules, shown as notes (not scored)
    notes = JR.rules(ctx, domain)
    for extra in (_argala(ctx, h0), _kp_note(ctx, d, b), _double_transit(ctx, d, b, today)):
        if extra:
            notes.append(extra)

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
