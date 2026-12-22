"""Parallel paths, independent inference (owner, 22 Dec 2026: "Connect engine internally first with proper weights.
Parallel paths, independent inference. Then connect all of the parts to reports.").

Each school of jyotish reads the chart on its own, from its own books only, and reaches its own verdict per part of
life (the axes of coded_weigh.AXES). Nothing one school finds is fed into another: a rule's "books agree" bonus counts
only books of its own school. Each verdict is judged against that same school's verdicts for 300 random charts
(a percentile), so a school with many rules does not outvote one with few. Only then are the schools weighed
together, and the result says how many schools agree.

    read(chart, facts=None, wealth=None) -> {"axes": {axis: {"paths": {school: {...}}, "combined": {...}}}, "schools": ...}
    build_path_base(n=300)              -> writes "path_axes" into rules/coded_base_rate.json

Schools and weights (the weight is how much a school counts when the schools are put together):
    parashari   1.0  BPHS and the classical Parashari / Hora texts (tier A)
    nadi        0.8  Nadi texts, Deva Keralam (Chandra Kala Nadi), Bhrigu Paddhati
    jaimini     0.8  Jaimini Sutras
    lal_kitab   0.7  Lal Kitab 1939-1952
    nakshatra   0.7  results of the birth star (nakshatra-domain rules, Jyotish Kaumudi Nakshatra)
    modern      0.6  modern Hindi compendia (tier B/C)
    engine      1.0  the engine's own computation (wealth.py ratings), money only
A school's verdict on an axis counts only when it has rules that fire on that axis for this chart, and at full weight
only from 5 rules up (1 rule = a fifth of its weight). A school leans "+" / "-" when it sits in the top / bottom 20 % of
random charts. Together: "firm" only when the weighted lean is clear, two or more schools agree and none leans against.
"""
from __future__ import annotations

import bisect
import json
import os
from functools import lru_cache

import coded_eval as ce
import coded_weigh as CW

VERSION = "paths 1"
SCHOOL_W = {"parashari": 1.0, "nadi": 0.8, "jaimini": 0.8, "lal_kitab": 0.7, "nakshatra": 0.7, "modern": 0.6, "engine": 1.0}
SCHOOL_EN = {"parashari": "Parashari classics (BPHS, Phaladeepika, Saravali...)", "nadi": "Nadi texts (Deva Keralam, Bhrigu)",
             "jaimini": "Jaimini Sutras", "lal_kitab": "Lal Kitab", "nakshatra": "Birth-star texts",
             "modern": "Modern Hindi compendia", "engine": "Engine's own wealth calculation"}
NADI = {"Nadi", "deva_keralam", "bhrigu_paddhati", "Bhrigu Sutras", "saptarishi_nadi_a", "secrets_of_nadi", "prachin_nadi_jyotish", "santan_nadi"}
JAIMINI = {"Jaimini Sutras"}
MODERN = {"sahasra_jyotish_yoga", "katwe_graha_vichar", "phalit_rajendra", "jyotish_navneet", "vyavaharik_jyotish_sarvasvam",
          "jyotish_sarva_sangrah", "jyotishsar", "yogini_dasha_book",
          "astrology_of_professions", "raman_htjh_1", "raman_htjh_2", "kn_rao_mundane",
          "jataka_navaneetam", "saxena_married_life", "adhana_kundli", "velayudhan_science", "natarajan_matching", "kp_astro_secrets", "lessons_on_vedic_astrology_2", "marvel_blind_chart", "saptarishi_nadi_b", "saptarishi_nadi_c", "saral_jyotish_1", "saral_jyotish_2", "saral_jyotish_3", "saral_jyotish_4", "saral_jyotish_5", "saral_jyotish_6", "timing_of_marriage", "kp_astro_book_1", "kp_astro_book_2", "medical_astrology", "adhyatma_jyotish_vichar", "kaalsarp_dosh", "aao_jyotish_seekhen", "kp_paddhati_hindi", "kp_kundli_hindi", "ghar_baithe_jyotishi", "jyotish_evam_vastu", "gochar_vichar", "jyotish_piyush", "jyotish_rognidan", "jyotish_rahasya", "jyotish_martand", "shrimali_phalit_sutra", "jyotish_swayam_shikshak", "jyotish_lallu_puran", "manglik_dosh", "ravan_samhita", "prachin_vastu_shastra", "vastu_45_shakti", "vastu_mandan_excerpt", "vastu_puja_paddhati", "sampurna_vastushastra", "vastu_bhavan_bhaskar", "vyavsayik_vastu", "kp_seekhen", "kp_sutra_hindi", "ratna_upay", "hora_shatak", "varsh_phal_hindi", "saral_jyotish_hindi", "bharatiya_jyotish", "bharatiya_jyotish_b", "shuddh_janmapatri", "phalit_jyotish_phaladesh", "grah_shanti", "jyotish_ratnakar_a", "jyotish_ratnakar_b", "jyotish_ratnakar_c"}
NAKSHATRA_FAM = {"jyotish_kaumudi_nakshatra", "revati_nakshatra", "nakshatra_visheshtayen"}
DOMAINS = {"natal", "lal_kitab", "nakshatra"}
QN = 21                                  # quantiles kept per school and axis (0, 5, ..., 100 %)


def school_of(i: str, e: dict) -> str:
    fam = CW.corpus_meta().get(CW.base_id(i), ("B", e.get("file"), ""))[1]
    if e.get("domain") == "lal_kitab" or str(fam).lower().startswith("lal_kitab"):
        return "lal_kitab"
    if e.get("domain") == "nakshatra" or fam in NAKSHATRA_FAM:
        return "nakshatra"
    if fam in NADI:
        return "nadi"
    if fam in JAIMINI:
        return "jaimini"
    if fam in MODERN:
        return "modern"
    return "parashari"


@lru_cache(maxsize=1)
def school_fams() -> dict:
    out = {}
    for i, e in ce.coded().items():
        out.setdefault(school_of(i, e), set()).add(CW.corpus_meta().get(CW.base_id(i), ("B", e.get("file"), ""))[1])
    return out


def split(fired: list) -> dict:
    E = ce.coded()
    out = {}
    for i in fired:
        out.setdefault(school_of(i, E[i]), []).append(i)
    return out


def school_axes(fired: list) -> dict:
    """{school: {axis: (raw value, rules on that axis)}}: each school resolved on its own books only"""
    out = {}
    F = school_fams()
    for sc, ids in split(fired).items():
        res = CW.resolve(ids, F.get(sc))
        vals = CW.axis_values(res)
        on = {}
        for ax, (pk, mk) in CW.AXES.items():
            n = sum(len(res[k]["primary"]) for k in pk + mk if k in res)
            if n:
                on[ax] = (vals[ax], n)
        out[sc] = on
    return out


def wealth_lean(w: dict | None):
    """wealth.py ratings -> a money percentile for the engine path (Strong 0.85, Medium 0.5, Weak 0.15)"""
    if not w:
        return None
    r = w.get("ratings") or {}
    m = {"Strong": 0.85, "Medium": 0.5, "Weak": 0.15}
    xs = [m[r[k]] for k in ("earning", "surplus", "retention") if r.get(k) in m]
    return round(sum(xs) / len(xs), 3) if xs else None


@lru_cache(maxsize=1)
def path_base() -> dict:
    p = CW.BASE
    return json.load(open(p)).get("path_axes", {}) if os.path.exists(p) else {}


def pct(school: str, ax: str, val: float):
    q = (path_base().get(school) or {}).get(ax)
    if not q:
        return None
    lo, hi = bisect.bisect_left(q, val), bisect.bisect_right(q, val)
    return round(((lo + hi) / 2) / (len(q) - 1), 3) if len(q) > 1 else 0.5


def combine(paths: dict) -> dict:
    num = den = 0.0
    up, down = [], []
    for sc, x in paths.items():
        if x.get("pct") is None:
            continue
        w = SCHOOL_W[sc] * (1.0 if x.get("rules") is None else min(1.0, x["rules"] / 5))   # thin evidence counts less
        num += w * (x["pct"] - 0.5) * 2
        den += w
        if x["lean"] == "+": up.append(sc)
        elif x["lean"] == "-": down.append(sc)
    if not den:
        return None
    s = round(num / den, 3)
    lean = "+" if s >= 0.25 else "-" if s <= -0.25 else "0"
    agree = up if lean == "+" else down if lean == "-" else []
    against = down if lean == "+" else up if lean == "-" else []
    # client-strength: the schools together lean clearly, at least two schools agree and none leans the other way
    return {"score": s, "lean": lean, "agree": agree, "against": against, "n_schools": sum(1 for x in paths.values() if x.get("pct") is not None),
            "firm": lean != "0" and len(agree) >= 2 and not against and abs(s) >= 0.3}


def read(chart, facts=None, wealth=None, fired=None) -> dict:
    if fired is None:
        fired = ce.run(chart, facts, None, DOMAINS)["true"]
    SA = school_axes(fired)
    axes = {}
    for ax in CW.AXES:
        P = {}
        for sc, on in SA.items():
            if ax in on:
                val, n = on[ax]
                q = pct(sc, ax, val)
                P[sc] = {"value": round(val, 3), "rules": n, "pct": q,
                         "lean": None if q is None else "+" if q >= 0.8 else "-" if q <= 0.2 else "0"}
        if ax == "money":
            q = wealth_lean(wealth)
            if q is not None:
                P["engine"] = {"value": q, "rules": None, "pct": q, "lean": "+" if q >= 0.8 else "-" if q <= 0.2 else "0"}
        if P:
            axes[ax] = {"paths": P, "combined": combine(P)}
    return {"version": VERSION, "axes": axes, "weights": SCHOOL_W, "schools": SCHOOL_EN, "fired": len(fired)}


def build_path_base(n=300, seed=1617):
    """Per school and axis, the spread of raw values over the same random charts as coded_weigh.build_base"""
    import random
    from chart import BirthData, vedic_chart
    import bk_avastha as BK, birth_facts as BF
    rng = random.Random(seed)
    d = {}
    for _ in range(n):
        b = BirthData(rng.randint(1950, 2010), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23),
                      rng.randint(0, 59), 5.5, 28.61, 77.21)
        v_ = vedic_chart(b); c = BK.attach(ce.FullChart.from_vedic(v_, female=rng.random() < 0.5), b, v_)
        for sc, on in school_axes(ce.run(c, BF.facts(b), None, DOMAINS)["true"]).items():
            for ax, (val, _) in on.items():
                d.setdefault(sc, {}).setdefault(ax, []).append(val)
    out = {}
    for sc, A in d.items():
        for ax, v in A.items():
            if len(v) < 30:              # a school that speaks on this axis for under 10 % of charts has no usable base
                continue
            v = sorted(v)
            out.setdefault(sc, {})[ax] = [round(v[min(len(v) - 1, int(k * (len(v) - 1) / (QN - 1)))], 3) for k in range(QN)]
    j = json.load(open(CW.BASE)); j["path_axes"] = out; j["path_note"] = f"{VERSION}: paths.build_path_base, {n} charts, seed {seed}"
    json.dump(j, open(CW.BASE, "w"), indent=0)
    path_base.cache_clear()
    return out


if __name__ == "__main__":
    import sys
    if "--base" in sys.argv:
        print({k: len(v) for k, v in build_path_base().items()})
