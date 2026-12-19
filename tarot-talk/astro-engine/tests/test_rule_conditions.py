"""Condition-level tests for every classical rule in wealth.py and the work-structure reader (audit part 2, 2026-12-19).

Each case builds a hand-made chart (ChartFacts.synthetic: sign indexes, Aries = 0) where the verse's conditions hold,
then breaks ONE condition at a time and checks the rule stops firing as `classical`. Lords are worked out by hand in
the comments, independently of the engine's lord table. Also checks that every cited src id exists in the corpus.

  python3 tests/test_rule_conditions.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "engine"))
sys.path.insert(0, os.path.join(ROOT, "rules"))
from evidence import ChartFacts  # noqa: E402
import wealth as W  # noqa: E402
import career_fit as CF  # noqa: E402
import rule_registry as RR  # noqa: E402
import corpus_loader  # noqa: E402

Ar, Ta, Ge, Cn, Le, Vi, Li, Sc, Sg, Cp, Aq, Pi = range(12)
fails, n = [], [0]


def chart(asc, moon_elong=0.0, **kw):
    """Every planet placed explicitly; defaults keep them out of the way (Rahu/Ketu on the 3/9 axis)."""
    opts = {k: kw.pop(k) for k in ("sav", "shadbala", "nb", "combust", "deg") if k in kw}
    return ChartFacts.synthetic(asc, kw, moon_elong=moon_elong, **opts)


def items(c):
    return W.evidence(c) + CF.structure_evidence(c)


def has(c, rid, layer="classical", sign=None):
    return any(i["id"] == rid and i["layer"] == layer and (sign is None or i["sign"] == sign) for i in items(c))


def check(name, ok):
    n[0] += 1
    if not ok:
        fails.append(name)
        print("FAIL", name)


# Base placements per lagna, chosen so that no planet sits with or aspects another unless a test moves it.
def base(asc, **over):
    d = dict(Sun=(asc + 2) % 12, Moon=(asc + 2) % 12, Mars=(asc + 2) % 12, Mercury=(asc + 2) % 12, Jupiter=(asc + 2) % 12,
             Venus=(asc + 2) % 12, Saturn=(asc + 2) % 12, Rahu=(asc + 2) % 12)
    d.update(over)
    return d


def park(asc):
    """A sign nobody in the tests looks at for this lagna: the 3rd house (ignored when a test names it)."""
    return (asc + 2) % 12


# ---------- earn.l10_place (BPHS 21.4). Aries lagna: 10th lord = Saturn (Capricorn).
P = dict(Sun=Ar, Moon=Ar, Mars=Ar, Mercury=Ar, Jupiter=Ta, Venus=Ta, Rahu=Ge)
check("21.4: 10th lord in the 10th -> +", has(chart(Ar, **P, Saturn=Cp), "earn.l10_place", sign=1))
check("21.4: 10th lord in the 3rd -> +", has(chart(Ar, **P, Saturn=Ge), "earn.l10_place", sign=1))
check("21.4: 10th lord in the 6th alone -> -", has(chart(Ar, **P, Saturn=Vi), "earn.l10_place", sign=-1))
check("21.4: 10th lord in the 6th WITH a benefic -> +", has(chart(Ar, **{**P, "Venus": Vi}, Saturn=Vi), "earn.l10_place", sign=1))
P2 = {**P, "Jupiter": Ar, "Venus": Ar}
check("21.4: 10th lord in the 2nd, no benefic -> nothing", not has(chart(Ar, **P2, Saturn=Ta), "earn.l10_place", sign=1)
      and not has(chart(Ar, **P2, Saturn=Ta), "earn.l10_place", sign=-1))

# ---------- earn.l11_place / dignity (BPHS 22.2, 22.11). Taurus lagna: 11th lord = Jupiter (Pisces); 10th = Saturn.
P = dict(Sun=Ta, Moon=Ta, Mars=Ta, Mercury=Ta, Venus=Ta, Saturn=Aq, Rahu=Cn)
check("22.2: 11th lord in the 11th -> +", has(chart(Ta, **P, Jupiter=Pi), "earn.l11_place", sign=1))
check("22.2: 11th lord in a kendra -> +", has(chart(Ta, **P, Jupiter=Sc), "earn.l11_place", sign=1))
check("22.11: 11th lord in the 6th with a malefic -> - classical", has(chart(Ta, **{**P, "Mars": Li}, Jupiter=Li), "earn.l11_place", sign=-1))
check("22.11: 11th lord in the 6th WITHOUT a malefic -> not classical", not has(chart(Ta, **P, Jupiter=Li), "earn.l11_place")
      and has(chart(Ta, **P, Jupiter=Li), "earn.l11_place", "interpretation", -1))
check("22.2: 11th lord exalted -> +", has(chart(Ta, **P, Jupiter=Cn), "earn.l11_dignity", sign=1))
check("22.2: 11th lord exalted AND combust -> still +", has(chart(Ta, **P, Jupiter=Cn, combust=("Jupiter",)), "earn.l11_dignity", sign=1))
check("22.11: 11th lord debilitated, uncancelled -> -", has(chart(Ta, **P, Jupiter=Cp), "earn.l11_dignity", sign=-1))
check("22.11: 11th lord debilitated with 2 cancellations -> nothing", not has(chart(Ta, **P, Jupiter=Cp, nb={"Jupiter": 2}), "earn.l11_dignity", sign=-1))

# ---------- earn.dhana_2_11 (BPHS 13.4). Taurus lagna: 2nd lord Mercury, 11th lord Jupiter.
P = dict(Sun=Ta, Moon=Ta, Mars=Ta, Venus=Ta, Saturn=Aq, Rahu=Cn)
check("13.4: 2nd lord in 11th and 11th lord in 2nd -> classical", has(chart(Ta, **P, Mercury=Pi, Jupiter=Ge), "earn.dhana_2_11"))
check("13.4: both together in a kendra (4th) -> classical", has(chart(Ta, **P, Mercury=Le, Jupiter=Le), "earn.dhana_2_11"))
check("13.4: together in the 2nd (not kendra/trine) -> not classical", not has(chart(Ta, **P, Mercury=Ge, Jupiter=Ge), "earn.dhana_2_11")
      and has(chart(Ta, **P, Mercury=Ge, Jupiter=Ge), "earn.dhana_2_11", "interpretation"))
check("13.4: only the 2nd lord in the 11th -> nothing classical", not has(chart(Ta, **P, Mercury=Pi, Jupiter=Sc), "earn.dhana_2_11"))

# ---------- earn.dhana_trikona (Bhavartha Ratnakara 2.3). Aries: 2nd Venus, 11th Saturn, 5th Sun, 9th Jupiter.
P = dict(Moon=Ar, Mars=Ar, Mercury=Ar, Rahu=Ge)
check("BR 2.3: 2-11 link joined by BOTH 5th and 9th lords -> classical", has(chart(Ar, **P, Venus=Le, Saturn=Le, Sun=Le, Jupiter=Le), "earn.dhana_trikona"))
check("BR 2.3: only the 5th lord -> not classical", not has(chart(Ar, **P, Venus=Le, Saturn=Le, Sun=Le, Jupiter=Ta), "earn.dhana_trikona"))

# ---------- earn.l10_dispositor (Jataka Parijata 11.10). Taurus: 10th lord Saturn; Saturn in Gemini -> dispositor Mercury.
P = dict(Sun=Ta, Moon=Ta, Mars=Ta, Venus=Ta, Jupiter=Ta, Rahu=Cn)
check("JP 11.10: dispositor of the 10th lord in the 6th -> -", has(chart(Ta, **P, Saturn=Ge, Mercury=Li), "earn.l10_dispositor", sign=-1))
check("JP 11.10: dispositor exalted -> +", has(chart(Ta, **P, Saturn=Ge, Mercury=Vi), "earn.l10_dispositor", sign=1))
check("JP 11.10: 10th lord in own sign -> no dispositor item", not any(i["id"] == "earn.l10_dispositor" for i in items(chart(Ta, **P, Saturn=Aq, Mercury=Li))))

# ---------- earn.hora_bj21 (Brihat Jataka 21.4-5)
# benefics late in an odd sign (Aries 20 deg = Moon's hora of an odd sign: "middling", not counted)
P = dict(Moon=Ta, Mercury=Ta, Jupiter=Ar, Venus=Ar, Rahu=Cn)
check("BJ 21.4: Sun, Mars, Saturn early in odd signs (Sun's hora) -> +", has(chart(Ta, **P, Sun=Ar, Mars=Ge, Saturn=Li, deg={"Sun": 5, "Mars": 5, "Saturn": 5, "Jupiter": 20, "Venus": 20}), "earn.hora_bj21", sign=1))
check("BJ 21.5: the same planets late in odd signs (Moon's hora) -> -", has(chart(Ta, **P, Sun=Ar, Mars=Ge, Saturn=Li, deg={"Sun": 20, "Mars": 20, "Saturn": 20, "Jupiter": 20, "Venus": 20}), "earn.hora_bj21", sign=-1))
check("BJ 21.5: malefic early in an EVEN sign is in the Moon's hora -> -", has(chart(Ta, **P, Sun=Ta, Mars=Cn, Saturn=Vi, deg={"Sun": 5, "Mars": 5, "Saturn": 5, "Jupiter": 20, "Venus": 20}), "earn.hora_bj21", sign=-1))

# ---------- surp.sav_10_11_12 (Jataka Parijata 10.56). Aries lagna: 10th = Cp(9), 11th = Aq(10), 12th = Pi(11).
sav = [28] * 12
sav[Cp], sav[Aq], sav[Pi], sav[Ar] = 25, 30, 24, 29
P = base(Ar)
check("JP 10.56: 11 > 10, 12 < 11, lagna > 12 -> classical +", has(chart(Ar, **P, sav=sav), "surp.sav_10_11_12", sign=1))
s2 = list(sav); s2[Ar] = 23
check("JP 10.56: lagna below the 12th -> not classical", not has(chart(Ar, **P, sav=s2), "surp.sav_10_11_12"))

# ---------- surp.l12_with_money_lords (BR 2.5), surp.l11_l12 (BR 13.13). Aries: 2nd Venus, 11th Saturn, 12th Jupiter.
P = dict(Sun=Ar, Moon=Ar, Mars=Ar, Mercury=Ar, Rahu=Ge)
check("BR 2.5: 2nd, 11th and 12th lords together -> -", has(chart(Ar, **P, Venus=Le, Saturn=Le, Jupiter=Le), "surp.l12_with_money_lords", sign=-1))
check("BR 13.13: 11th and 12th lords together -> classical +", has(chart(Ar, **P, Venus=Ta, Saturn=Cn, Jupiter=Cn), "surp.l11_l12", sign=1))
check("BR 13.13: linked only by sign exchange -> not classical", not has(chart(Ar, **P, Venus=Ta, Saturn=Pi, Jupiter=Cp), "surp.l11_l12")
      and has(chart(Ar, **P, Venus=Ta, Saturn=Pi, Jupiter=Cp), "surp.l11_l12", "interpretation"))

# ---------- surp.l12_place (UK 4.14, 4.22, BPHS 23.5-6). Taurus: 12th lord Mars.
P = dict(Sun=Ta, Moon=Ta, Mercury=Ta, Jupiter=Ta, Venus=Ta, Saturn=Aq, Rahu=Cn)
check("UK 4.14: 12th lord in the 2nd -> -", has(chart(Ta, **P, Mars=Ge), "surp.l12_place", sign=-1))
c = chart(Ta, **P, Mars=Li)
check("UK 4.22 vs BPHS 23.5: 12th lord alone in the 6th -> contested pair, both classical",
      has(c, "surp.l12_place.viparita") and has(c, "surp.l12_place.bphs", sign=-1))
check("UK 4.22: 12th lord in the 6th WITH a planet -> viparita not classical",
      not has(chart(Ta, **{**P, "Saturn": Li}, Mars=Li), "surp.l12_place.viparita"))

# ---------- prot.viparita_8 (UK 4.22). Taurus: 8th lord Jupiter.
P = dict(Sun=Ta, Moon=Ta, Mars=Ta, Mercury=Ta, Venus=Ta, Saturn=Aq, Rahu=Cn)
check("UK 4.22: 8th lord alone in the 6th -> classical", has(chart(Ta, **P, Jupiter=Li), "prot.viparita_8"))
check("UK 4.22: 8th lord in the 6th with Saturn -> not classical", not has(chart(Ta, **{**P, "Saturn": Li}, Jupiter=Li), "prot.viparita_8"))

# ---------- prot.bphs13_8 (BPHS 13.8). Taurus: 2nd Mercury, 11th Jupiter.
P = dict(Sun=Ta, Moon=Ta, Venus=Ta, Saturn=Aq)
check("BPHS 13.8: 2nd and 11th lords in 6/8/12, Mars in 11th, Rahu in 2nd -> -", has(chart(Ta, **P, Mercury=Li, Jupiter=Sg, Mars=Pi, Rahu=Ge), "prot.bphs13_8"))
check("BPHS 13.8: without Rahu in the 2nd -> nothing", not has(chart(Ta, **P, Mercury=Li, Jupiter=Sg, Mars=Pi, Rahu=Cn), "prot.bphs13_8"))

# ---------- debt.l6_place (UK 4.22). Leo: 6th lord Saturn.
P = dict(Sun=Le, Moon=Le, Mercury=Le, Jupiter=Le, Venus=Le, Rahu=Li)
check("UK 4.22: 6th lord alone in the 8th -> classical", has(chart(Le, **P, Mars=Le, Saturn=Pi), "debt.l6_place"))
check("UK 4.22: 6th lord in the 8th with Mars -> not classical", not has(chart(Le, **P, Mars=Pi, Saturn=Pi), "debt.l6_place"))

# ---------- retention (BPHS 13.1-6). Leo: 2nd lord Mercury (Virgo); 11th lord Mercury too (Gemini).
P = dict(Sun=Le, Moon=Le, Mars=Le, Venus=Le, Jupiter=Le, Saturn=Le, Rahu=Li)
check("BPHS 13.1: 2nd lord in a kendra -> +", has(chart(Le, **P, Mercury=Sc), "ret.l2_place", sign=1))
check("BPHS 13.2: 2nd lord in the 6th -> -", has(chart(Le, **P, Mercury=Cp), "ret.l2_place", sign=-1))
check("BR 1.Mesha.7: Aries, Venus exalted in the 12th -> + (exception)", has(chart(Ar, Sun=Ar, Moon=Ar, Mars=Ar, Mercury=Ar, Jupiter=Ar, Saturn=Ar, Rahu=Ge, Venus=Pi), "ret.l2_place", sign=1))
check("BPHS 13.1-2: benefic in the 2nd -> +", has(chart(Le, **{**P, "Jupiter": Vi}, Mercury=Sc), "ret.benefic_in_2"))
check("BPHS 13.1-2: malefic in the 2nd -> -", has(chart(Le, **{**P, "Saturn": Vi}, Mercury=Sc), "ret.malefic_in_2"))
check("BPHS 13.3: Jupiter with Mars -> +", has(chart(Le, **{**P, "Jupiter": Cn, "Mars": Cn}, Mercury=Sc), "ret.jupiter_13_3"))
check("BPHS 13.5: 2nd lord in a kendra joined by Jupiter AND Venus -> +", has(chart(Le, **{**P, "Jupiter": Sc, "Venus": Sc}, Mercury=Sc), "ret.l2_helped"))
check("BPHS 13.5: only Jupiter -> nothing", not has(chart(Le, **{**P, "Jupiter": Sc}, Mercury=Sc), "ret.l2_helped"))
check("BPHS 13.6: 2nd and 11th lords in 6/8/12, malefic in the 2nd -> -", has(chart(Le, **{**P, "Saturn": Vi}, Mercury=Cp), "ret.bphs13_6"))

# ---------- asset creation. Leo: 4th lord Mars (Scorpio); 10th lord Venus; 11th lord Mercury.
P = dict(Sun=Le, Moon=Le, Mercury=Le, Jupiter=Le, Venus=Le, Saturn=Le, Rahu=Li)
check("UK 4.11: 4th lord in the 4th (own) -> +", has(chart(Le, **P, Mars=Sc), "acr.l4_place", sign=1))
check("UK 4.10: 4th lord in the 8th -> -", has(chart(Le, **P, Mars=Pi), "acr.l4_place", sign=-1))
c = chart(Le, **P, Mars=Cp)
check("UK 4.11 vs 4.10: 4th lord exalted in the 6th -> contested pair", has(c, "acr.l4_place.strong") and has(c, "acr.l4_place.dusthana", sign=-1))
check("BR 13.9: Mars with the 4th lord (Aries: Moon) -> +", has(chart(Ar, Sun=Ar, Mercury=Ar, Jupiter=Ar, Venus=Ar, Saturn=Ar, Rahu=Ge, Moon=Le, Mars=Le), "acr.mars_with_l4"))
check("BR 4.6: Moon with the 4th lord (Leo: Mars) -> +", has(chart(Le, **{**P, "Moon": Sg}, Mars=Sg), "acr.moon_with_l4"))
check("BPHS 15.2: 4th lord in the 4th with a benefic aspect -> +", has(chart(Le, **{**P, "Jupiter": Cn}, Mars=Sc), "acr.4th_own_lord"))
check("BPHS 15.2: no benefic aspect -> nothing", not has(chart(Le, **P, Mars=Sc), "acr.4th_own_lord"))
check("BPHS 15.4: 10th lord with 4th lord in a trine -> +", has(chart(Le, **{**P, "Venus": Sg}, Mars=Sg), "acr.l10_with_l4"))
check("BPHS 15.4: together in the 6th -> nothing", not has(chart(Le, **{**P, "Venus": Cp}, Mars=Cp), "acr.l10_with_l4"))
check("BPHS 15.10-14: 4th and 11th lords exchange -> +", has(chart(Le, **{**P, "Mercury": Ar}, Mars=Ge), "acr.exchange_4_11"))
P3 = dict(Sun=Cn, Moon=Cn, Mars=Cn, Mercury=Cn, Saturn=Cn, Rahu=Le)    # Cancer: 4th lord Venus, 9th lord Jupiter
check("BR 4.10: 4th and 9th lords exchange -> +", has(chart(Cn, **P3, Venus=Sg, Jupiter=Li), "acr.exchange_4_9"))
check("BR 4.1: 4th and 9th lords together in the lagna -> +", has(chart(Cn, **P3, Venus=Cn, Jupiter=Cn), "acr.l4_l9_in_lagna"))

# ---------- asset preservation. Leo: 4th = Scorpio; 6th lord Saturn, 8th lord Jupiter, 12th lord Moon.
P = dict(Sun=Le, Moon=Le, Mars=Le, Mercury=Le, Jupiter=Le, Venus=Le, Rahu=Li)
check("UK 4.14 / BR 13.7: Saturn aspecting the 4th -> -", has(chart(Le, **P, Saturn=Ta), "apr.afflictor_on_4", sign=-1))
check("UK 4.14: 8th lord (Jupiter) in the 4th -> -", has(chart(Le, **{**P, "Jupiter": Sc}, Saturn=Le), "apr.afflictor_on_4", sign=-1))
check("UK 4.11 (applied to the house, interpretation): benefic Venus in the 4th -> +", has(chart(Le, **{**P, "Venus": Sc}, Saturn=Le), "apr.benefic_on_4", "interpretation", sign=1))
check("BR 13.12: 4th hemmed between malefics -> -", has(chart(Le, **{**P, "Mars": Li}, Saturn=Sg), "apr.hemmed_4"))
check("BR 13.12: one side only -> nothing", not has(chart(Le, **{**P, "Mars": Li}, Saturn=Le), "apr.hemmed_4"))

# ---------- work structure (Brihat Jataka 23.17). Aries: Saturn in the 10th (Capricorn).
P = dict(Sun=Ar, Moon=Ar, Mars=Ar, Mercury=Ar, Venus=Ar, Rahu=Ge)
check("BJ 23.17: Saturn in the 10th, no benefic aspect -> service", has(chart(Ar, **P, Jupiter=Ge, Saturn=Cp), "st.bj23_17"))
check("BJ 23.17: Jupiter aspects the 10th -> nothing", not has(chart(Ar, **P, Jupiter=Cn, Saturn=Cp), "st.bj23_17"))

# ---------- negative cases and condition breaks added after review 1 (2026-12-19, part 2)
P = dict(Moon=Ar, Mars=Ar, Mercury=Ar, Rahu=Ge)
c = chart(Ar, **P, Venus=Le, Saturn=Le, Sun=Aq, Jupiter=Le)    # 5th lord Sun only aspects the pair: not "combined"
check("BR 2.3: 5th lord linked by aspect only -> interpretation, not classical",
      has(c, "earn.dhana_trikona", "interpretation") and not has(c, "earn.dhana_trikona"))
check("BR 13.9: Mars not joined with the 4th lord -> nothing",
      not any(i["id"] == "acr.mars_with_l4" for i in items(chart(Ar, Sun=Ar, Mercury=Ar, Jupiter=Ar, Venus=Ar, Saturn=Ar, Rahu=Ge, Moon=Le, Mars=Vi))))
P = dict(Sun=Le, Moon=Le, Mercury=Le, Jupiter=Le, Venus=Le, Saturn=Le, Rahu=Li)
check("BR 4.6: Moon not linked with the 4th lord -> nothing", not any(i["id"] == "acr.moon_with_l4" for i in items(chart(Le, **P, Mars=Sg))))
check("BPHS 15.10-14: no exchange -> nothing", not any(i["id"] == "acr.exchange_4_11" for i in items(chart(Le, **{**P, "Mercury": Ar}, Mars=Sg))))
check("BR 4.10: no exchange -> nothing", not any(i["id"] == "acr.exchange_4_9" for i in items(chart(Cn, **P3, Venus=Sg, Jupiter=Cn))))
P = dict(Sun=Le, Moon=Le, Mars=Le, Mercury=Le, Jupiter=Le, Venus=Le, Rahu=Li)
check("UK 4.11 (applied to the house): no benefic on the 4th -> nothing",
      not any(i["id"] == "apr.benefic_on_4" for i in items(chart(Le, **P, Saturn=Le))))
# Taurus: 2nd lord Mercury, 4th lord Sun, 11th lord Jupiter
P = dict(Moon=Ta, Mars=Ta, Venus=Ta, Rahu=Cn, Saturn=Cn)
check("JP 11.10: 11th lord's dispositor in the 6th -> -", has(chart(Ta, **P, Sun=Ta, Jupiter=Ge, Mercury=Li), "earn.l11_dispositor", sign=-1))
check("JP 11.10: 11th lord in own sign -> no item", not any(i["id"] == "earn.l11_dispositor" for i in items(chart(Ta, **P, Sun=Ta, Jupiter=Pi, Mercury=Li))))
check("JP 11.10: 2nd lord's dispositor in the 6th -> -", has(chart(Ta, **P, Jupiter=Ta, Mercury=Le, Sun=Li), "ret.l2_dispositor", sign=-1))
check("JP 11.10: 2nd lord's dispositor in own sign -> +", has(chart(Ta, **P, Jupiter=Ta, Mercury=Le, Sun=Le), "ret.l2_dispositor", sign=1))
check("JP 11.10: 4th lord's dispositor exalted -> +", has(chart(Ta, **P, Mercury=Ta, Sun=Sg, Jupiter=Cn), "acr.l4_dispositor", sign=1))
check("JP 11.10: 4th lord's dispositor in the 6th -> -", has(chart(Ta, **P, Mercury=Ta, Sun=Sg, Jupiter=Li), "acr.l4_dispositor", sign=-1))
# hora (BJ 21.4-5): degree 5 = first half; Aries (odd sign) first half = Sun's hora, Taurus (even) first half = Moon's
D5 = {q: 5.0 for q in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")}
P = dict(Moon=Ge, Mercury=Ge, Rahu=Ge)
check("BJ 21.4: malefics in the Sun's hora of an odd sign, benefics not counted -> + classical",
      has(chart(Ar, **P, Sun=Ar, Mars=Ar, Saturn=Ar, Jupiter=Ar, Venus=Ar, deg={**D5, "Jupiter": 20.0, "Venus": 20.0}), "earn.hora_bj21", sign=1))
check("BJ 21.5: malefics in the Moon's hora -> - classical",
      has(chart(Ar, **P, Sun=Ta, Mars=Ta, Saturn=Ta, Jupiter=Ar, Venus=Ar, deg=D5), "earn.hora_bj21", sign=-1))
check("BJ 21.4 (2nd half): benefics in the Moon's hora of an even sign count for wealth (our reading of 'fortunate')",
      has(chart(Ar, **P, Sun=Cn, Mars=Cn, Saturn=Ta, Jupiter=Ta, Venus=Ta, deg={**D5, "Sun": 20.0, "Mars": 20.0, "Saturn": 20.0}), "earn.hora_bj21", "interpretation", sign=1))
c = chart(Ar, **P, Sun=Ar, Mars=Ar, Saturn=Ar, Jupiter=Ta, Venus=Ar, deg=D5)
check("BJ 21.4-5: both kinds present -> weighed by count, labelled interpretation",
      has(c, "earn.hora_bj21", "interpretation", sign=1) and not has(c, "earn.hora_bj21"))

# ---------- registry: every classical rule has src ids that exist; refs of the ids agree with the item's ref book
CORPUS = {r["id"]: r for r in corpus_loader.load_all()}
missing = [(k, s) for k, v in RR.R.items() for s in v["src"] if s not in CORPUS]
check("every registry src id exists in the corpus", not missing)
if missing:
    print("   ", missing[:5])
import random  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tools"))
from random_charts import chart as rchart  # noqa: E402
ON = "2026-12-19"
nosrc, unreg, book = set(), set(), set()
for i in range(40):
    cc = ChartFacts(rchart(i, 3), ON)
    for it in items(cc):
        if it["id"].startswith("st.cap_"):
            continue
        if it["id"] not in RR.R:
            unreg.add(it["id"])
        elif it["layer"] == "classical" and not RR.R[it["id"]]["src"]:
            nosrc.add(it["id"])
        elif it["layer"] == "classical" and it.get("ref"):
            bk = it["ref"].split(" ")[0]
            if not any(CORPUS[s]["ref"].startswith(bk) for s in RR.R[it["id"]]["src"]):
                book.add(it["id"])
check("every evidence id is in the registry", not unreg)
check("every classical item has a src id", not nosrc)
check("src ids come from the book the item names", not book)
for nm, bad in (("unregistered", unreg), ("no src", nosrc), ("book mismatch", book)):
    if bad:
        print("   ", nm, sorted(bad))

print(f"\nrule conditions: {n[0] - len(fails)} of {n[0]} pass")
sys.exit(1 if fails else 0)
