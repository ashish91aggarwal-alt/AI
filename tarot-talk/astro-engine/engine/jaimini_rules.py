"""
Typed Jaimini rules (re-review MUST 3, Dec 2026). Replaces the generic 'benefics minus malefics' count.

Each rule has an id, the areas it speaks to, a condition checked on the chart, the classical reading in
plain words, and its source. Rules use sign occupation AND rashi drishti (Jaimini sign aspects:
movable signs aspect fixed signs except the next one, fixed aspect movable except the one before,
dual aspect the other duals; JUS 1.1).

Status: NOTES. They are shown to the reader and the astrologer but do not change the score, because
Parashari scoring is the base school here and the reviewers advised against averaging schools.
Benefic/malefic for Moon and Mercury is contextual (waxing Moon; Mercury without malefics), as in
domain_model.natural_quality.
"""
from __future__ import annotations

from chart import SIGNS
from jaimini import rashi_aspects

SRC = "Jaimini Upadesa Sutras (JUS) ch. 1; BPHS 29-33 (arudha, upapada, karakamsha)"
NAT_MAL = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")


def is_benefic(p, ctx, so=None):
    so, lons = so or ctx["sign_of"], ctx["lons"]
    if p in ("Jupiter", "Venus"):
        return True
    if p == "Mercury":
        return not any(so[q] == so["Mercury"] for q in NAT_MAL)
    if p == "Moon":
        return ((lons["Moon"] - lons["Sun"]) % 360) <= 180
    return False


def _in_or_aspecting(sign, sign_map):
    """planets in a sign, and planets aspecting it by rashi drishti"""
    inn = [p for p, s in sign_map.items() if s == sign]
    asp = [p for p, s in sign_map.items() if s != sign and sign in rashi_aspects(s)]
    return inn, asp


def _ord(n):
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def rules(ctx, domain: str) -> list:
    so = {p: s for p, s in ctx["sign_of"].items() if p != "Lagna"}
    out = []
    add = lambda rid, why, src=SRC: out.append({"check": "jaimini", "rule": rid, "why": why, "source": src})
    ch, ar = ctx.get("chara", {}), ctx.get("arudha", {})

    # J1 AK-AmK link (JUS 1, raja yoga): conjunct, mutual rashi drishti, or in kendras from each other
    if domain in ("career_job", "status_reputation", "leadership", "business") and "AK" in ch and "AmK" in ch:
        a, m = so[ch["AK"]], so[ch["AmK"]]
        d = (m - a) % 12
        if a == m or (m in rashi_aspects(a) and a in rashi_aspects(m)) or d in (3, 6, 9, 4, 8):
            add("J1_ak_amk", f"Atmakaraka {ch['AK']} and Amatyakaraka {ch['AmK']} are linked (together, aspecting each "
                f"other, or in kendras or trines from each other): self and career pull in the same direction")
        else:
            add("J1_ak_amk", f"Atmakaraka {ch['AK']} and Amatyakaraka {ch['AmK']} are not linked: career needs a conscious "
                f"choice that fits who you are")

    # J2 karakamsha (swamsha, D9) and the 12th / 10th from it
    if domain in ("spirituality", "career_job", "purpose_meaning", "service_giving") and "AK" in ch:
        d9 = {p: v["D9"] for p, v in ctx["vg"].items() if p != "Lagna" and "D9" in v}
        kl = d9.get(ch["AK"])
        if kl is not None:
            if domain in ("spirituality", "service_giving"):
                t = (kl + 11) % 12
                inn, asp = _in_or_aspecting(t, d9)
                if "Ketu" in inn:
                    add("J2_ketu_12_kl", f"Ketu in the 12th from karakamsha ({SIGNS[t]}): classically a strong pull to "
                        "liberation and inner life")
                ben = [p for p in inn + asp if is_benefic(p, ctx, d9)]
                mal = [p for p in inn + asp if p in NAT_MAL and p != "Ketu"]
                if ben:
                    add("J2_ben_12_kl", f"{', '.join(ben)} in or aspecting the 12th from karakamsha: classically good "
                        "for spiritual progress")
                if mal and not ben:
                    add("J2_mal_12_kl", f"{', '.join(mal)} in the 12th from karakamsha without benefic help: spiritual "
                        "growth comes through effort and discipline")
            if domain in ("career_job", "purpose_meaning"):
                inn, asp = _in_or_aspecting(kl, d9)
                if inn or asp:
                    add("J2_kl_self", f"Karakamsha {SIGNS[kl]}: {', '.join(inn) or 'none'} in it, {', '.join(asp) or 'none'} "
                        "aspecting it; classically their nature shows the work and path you are drawn to"
                        + (" (applied to life purpose: modern extension)" if domain == "purpose_meaning" else ""))
                if domain == "career_job":
                    t = (kl + 9) % 12
                    inn, asp = _in_or_aspecting(t, d9)
                    if inn:
                        add("J2_kl_10", f"10th from karakamsha ({SIGNS[t]}) holds {', '.join(inn)} (modern extension; "
                            "classically the karakamsha itself shows work)")

    # J3 arudha lagna: image (AL), gains seen by others (11th from AL), losses (12th from AL), courage (3rd/6th)
    if domain in ("status_reputation", "public_image_online", "self_personality", "money_income", "leadership") and ar.get("AL") is not None:
        al = ar["AL"]
        g, l_ = (al + 10) % 12, (al + 11) % 12
        ig, ag = _in_or_aspecting(g, so)
        if ig or ag:
            ben = [p for p in ig + ag if is_benefic(p, ctx)]
            mal = [p for p in ig + ag if not is_benefic(p, ctx)]
            add("J3_al_11", f"11th from AL ({SIGNS[g]}) is occupied or aspected ({', '.join(ig + ag)}): gains are visible; "
                + ("benefics only: gains by fair means" if ben and not mal else
                   "malefics only: gains come through hard or bold means" if mal and not ben else
                   "benefics and malefics both: gains by mixed means; keep every deal clean"))
        il, al_ = _in_or_aspecting(l_, so)
        if il or al_:
            allp = il + al_
            ben = [p for p in allp if is_benefic(p, ctx)]
            add("J3_al_12", f"12th from AL ({SIGNS[l_]}): {', '.join(il) or 'none'} in it, {', '.join(al_) or 'none'} aspecting: "
                + ("spending goes to good causes" if len(ben) == len(allp) else "watch for hidden costs and leaks"))
        mal36 = [p for p in so if p in NAT_MAL and so[p] in ((al + 2) % 12, (al + 5) % 12)]
        if mal36:
            add("J3_al_3_6", f"{', '.join(mal36)} in the 3rd or 6th from AL: classically gives courage and an edge over rivals")
        ben36 = [p for p in so if is_benefic(p, ctx) and so[p] in ((al + 2) % 12, (al + 5) % 12)]
        if ben36 and not mal36:
            add("J3_al_3_6_ben", f"{', '.join(ben36)} in the 3rd or 6th from AL without malefics: classically a gentler, "
                "less combative approach; build courage deliberately")

    # J4 upapada: marriage (UL) and its continuity (2nd from UL)
    if domain in ("marital_harmony", "separation_divorce", "marriage_timing") and ar.get("UL") is not None:
        ul = ar["UL"]
        s2 = (ul + 1) % 12
        i2, a2 = _in_or_aspecting(s2, so)
        ben = [p for p in i2 + a2 if is_benefic(p, ctx)]
        mal = [p for p in i2 + a2 if p in NAT_MAL]
        if ben and mal:
            add("J4_ul_2_mixed", f"2nd from UL ({SIGNS[s2]}) has benefics ({', '.join(ben)}) and malefics ({', '.join(mal)}) "
                "in or aspecting it: continuity of marriage is helped but needs care")
        elif ben:
            add("J4_ul_2_ben", f"Benefics ({', '.join(ben)}) in or aspecting the 2nd from UL ({SIGNS[s2]}): classically "
                "supports the continuity of marriage")
        elif mal:
            add("J4_ul_2_mal", f"{', '.join(mal)} in the 2nd from UL ({SIGNS[s2]}) without benefic help: marriage needs "
                "conscious care and patience (never a prediction of separation)")
        iu, au = _in_or_aspecting(ul, so)
        if iu or au:
            add("J4_ul", f"UL in {SIGNS[ul]}: {', '.join(iu) or 'none'} there, {', '.join(au) or 'none'} aspecting; "
                "their nature colours married life")
    if domain == "service_giving":
        out = [dict(n, why=n["why"] + " (applied to service: modern extension)") if n["rule"].startswith("J2_") else n for n in out]
    return out
