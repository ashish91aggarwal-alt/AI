#!/usr/bin/env python3
"""Script pass of the rule coding (owner, 17 Dec 2026: optimise the process). Codes, with no AI, the corpus rules whose
shape is routine: remedy / conduct prescriptions, tables and definitions, and single-placement sentences
("Sun in 10th:", "Moon in Cancer", "Moon dasa ..."). Everything else is left for a coder.
Entries carry "auto": true and keep the book line as effect_text (no trait key, so they reach only the astrologer /
sacred view until a trait is assigned). Usage: python3 tools/auto_code.py [--dry]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import rule_ledger as L

PL = "Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split()
SG = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
ORD = {"1st": 1, "2nd": 2, "3rd": 3, **{f"{i}th": i for i in range(4, 13)}, "first": 1, "second": 2, "third": 3,
       "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "eleventh": 11, "twelfth": 12}
P_RX = "(" + "|".join(PL) + ")"
H_RX = r"(\d{1,2}(?:st|nd|rd|th)|" + "|".join(k for k in ORD if not k[0].isdigit()) + ")"
S_RX = "(" + "|".join(SG) + ")"
COSTLY = re.compile(r"gold|silver|gem|homa|havan|yajna|yagya|brahmin|cow|lakh|feast|image|idol|costly", re.I)
MANTRA = re.compile(r"mantra|japa|chant|recite|stotra|hymn|kavach|sukta|namah|\bom\b", re.I)
DAAN = re.compile(r"\bdaan\b|donat|\bgive\b|gift", re.I)
VRAT = re.compile(r"\bvrat|fast", re.I)
SNAN = re.compile(r"bath|snana", re.I)
PRAY = re.compile(r"worship|pray|puja|pooja|offer", re.I)
ONE = re.compile(r"[,;:]| and | with | or | if | when | aspect| lord", re.I)


def step_kind(t):
    for k, rx in (("homa", re.compile(r"homa|havan|yajna|yagya", re.I)), ("mantra", MANTRA), ("daan", DAAN), ("vrata", VRAT),
                  ("snana", SNAN), ("prayer", PRAY)):
        if rx.search(t):
            return k
    return "conduct"


def tone(r):
    t = (r.get("content") or "") + " " + (r.get("claimed_result") or "")
    neg = len(re.findall(r"loss|poor|disease|ill|enem|sorrow|death|die|danger|trouble|quarrel|wicked|cruel|debt|poverty|misery|fear|harm|evil", t, re.I))
    pos = len(re.findall(r"wealth|rich|happy|fame|honou?r|success|learned|king|prosper|gain|virtuous|fortun|comfort|respect|long life|good", t, re.I))
    return "+" if pos > neg else "-" if neg > pos else "~"


def single_cond(r):
    """one atom only, read off the rule's head; None when the sentence carries more than one condition"""
    for c in (r.get("for") or "", r.get("content") or ""):
        c = re.sub(r"\s*\([^)]*\)", "", c)
        head = re.split(r"[:;.]| gives | makes | brings |, ", c, maxsplit=1)[0]
        got = _one(head)
        if got:
            return got
    return None


def _one(head):
    m = re.fullmatch(rf"\s*{P_RX} in (?:the )?{H_RX}(?: house| bhava)?\s*", head, re.I)
    if m:
        return [{"in_house": [m.group(1).title(), ORD[m.group(2).lower()]]}], "natal"
    m = re.fullmatch(rf"\s*{P_RX} in {S_RX}(?: sign| rasi)?\s*", head, re.I)
    if m:
        return [{"in_sign": [m.group(1).title(), m.group(2).title()]}], "natal"
    m = re.fullmatch(rf"\s*{S_RX} lagna\s*", head, re.I)
    if m:
        return [{"lagna": m.group(1).title()}], "natal"
    m = re.fullmatch(rf"\s*{P_RX} (?:maha)?dasa|\s*{P_RX} (?:maha)?dasha", head, re.I)
    if m:
        return [{"dasha": (m.group(1) or m.group(2)).title()}], "period"
    m = re.fullmatch(rf"\s*{P_RX} (?:dasa|dasha),? {P_RX} (?:bhukti|antardasha|antar)\s*", head, re.I)
    if m:
        return [{"dasha": m.group(1).title()}, {"bhukti": m.group(2).title()}], "period"
    return None


def code(r):
    k = r.get("kind")
    adv = bool(r.get("advise"))
    base = {"advisable": adv, "auto": True}
    if k in ("remedy", "conduct"):
        t = r.get("content") or ""
        cost = "costly" if COSTLY.search(t) else "free" if k == "conduct" or not DAAN.search(t) else "cheap"
        tgt = {kk: v for kk, v in (("planet", r.get("planet")), ("condition", r.get("for"))) if v}
        return dict(base, domain="remedy", target=tgt or {"condition": "general"},
                    steps=[{"text": t, "kind": step_kind(t) if k == "remedy" else "conduct", "cost": cost}],
                    when=r.get("when"))
    if k in ("table", "definition"):
        return dict(base, domain="method", maps_to="unmapped", status="reference",
                    topic=r.get("for"), data=r.get("content"))
    if k in ("rule", "yoga"):
        sc = single_cond(r)
        if sc:
            cond, dom = sc
            return dict(base, domain=dom, cond=cond, traits=[], effect_text=r.get("content"), tone=tone(r), weight=1.0)
    return None


def main(dry=False):
    ids = L.corpus_ids()
    done = left = 0
    for s in ids:
        miss, _ = L.check(s, ids[s], L.load_coded(s))
        if not miss:
            continue
        p = os.path.join(L.CODED, s + ".json")
        d = json.load(open(p)) if os.path.exists(p) else {"file": s, "coder": "auto_code", "entries": {}}
        for i in miss:
            e = code(ids[s][i])
            if e:
                d["entries"][i] = e
                done += 1
            else:
                left += 1
        if not dry:
            json.dump(d, open(p, "w"), ensure_ascii=False, indent=0)
    print("auto-coded", done, "left for a coder", left)


if __name__ == "__main__":
    main("--dry" in sys.argv)
