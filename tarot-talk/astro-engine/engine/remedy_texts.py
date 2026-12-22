"""Book remedies from the classical corpus, for a chart, a planet, a dosha or a dasha period.

    book_remedies(b, planet=None, dosha=None, period=None, *, today=None, balance=None, area="career_job",
                  include_costly=False, max_lines=8) -> list[line]
    book_remedies_full(...same...) -> {"lines", "held_back", "period", "planets", "balance_used"}
    sacred_reading(b, today=None, max_lines=40) -> {"private": True, "for_clients": False, "lines", "counts", "note"}

Sources: rules/corpus_loader.advisable() remedies (advise true, no GATE hit) and the BPHS dasha-chapter remedies
(bphs_w5b / bphs_w5c, `when` = "MD/AD") for the running or named period.
Owner rules kept here:
  * no gems (corpus GATE + own check), no costly puja (homa, yagya, gold, cow, feeding Brahmins, priest ...) unless
    include_costly; costly lines are marked costly=True either way;
  * giving (daan) of a planet's things only when problem_reading's balance says daan_ok for that planet (a weak
    planet's own items are never given away); a giving line whose planet cannot be told is dropped;
  * free practices first; no fear / health / death words in client lines;
  * each line keeps its corpus id and verse in "src" (ask.py strips sources for clients).
sacred_reading is the PRIVATE astrologer view of held-back rules (corpus_loader.sacred_reading) that hold for this
chart; never for clients.
"""
from __future__ import annotations

import functools
import json
import os
import re
import sys
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "rules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import corpus_loader as CL  # noqa: E402
from chart import BirthData, PLANETS_HI, SIGNS  # noqa: E402
import chart_facts as CF  # noqa: E402

I = re.I
NINE = CF.NINE
NOT_NATAL = ("manasara", "mayamata", "vishwakarma", "samarangana", "brihat_samhita_w5", "swarodaya", "muhurta", "kalaprakashika",
             "ayurveda", "numerology", "garuda", "prashna", "brihat_samhita_47")
GEM = re.compile(CL.GATE[0][1] + r"|\bstone\b|\bring\b", I)
COSTLY = re.compile(r"\b(homa|havan|hawan|yagya|yajna|yagna|anushthan\w*|gold\w*|silver|cows?|bulls?|buffalo|brahmins?|priests?|feast|"
                    r"1008|lakh|crore|ritual release|vrishotsarga|well\b|temple|install\w*|image|idol|metal|canopy|elephant|horse|land)\b", I)
DAAN = re.compile(r"\b(give|giving|gives|donat\w*|daan|dana\b|charity|gift\w*|offer\w* (to|food)|feed\w*|distribut\w*)\b", I)
UNSAFE = re.compile(r"\b(death|die|dies|dying|dead|disease\w*|ill|illness|sick\w*|cure\w*|fever|danger\w*|enem\w*|accident\w*|misfortune|"
                    r"evil|harm\w*|suffer\w*|loss|losses|widow\w*|curse\w*|ruin\w*|sister|brother|husband|wife|son|daughter|"
                    r"father|mother|child\w*|pregnan\w*|marriage|bodily|maraka|lifespan|longevity|surgery|blood)\b", I)
CROSS_REF = re.compile(r"^(do|use|perform) the \w+('s)? (own )?remed|remedy (of|helps)|'s remedy helps|remedy each|remedies of", I)
OTHER_SYS = re.compile(r"\b(mantra mahodadhi|sage \w+, metre|nyasa|viniyoga|purashcharana|pitha|dikpalas?|angas|\d{1,3},\d{3})\b|cinders|seven births", I)
STEP = re.compile(r"^(remedy:\s*)?([\w' -]{2,40}:\s*)?(recite|read|chant|worship|repeat|keep|observe|offer|fast|eat|take care|light|plant|water|"
                  r"serve|respect|feed|give|donate|bathe|use|pray|meditate|do|visit|avoid|begin|remember|listen|bow|help|care|honour|honor|"
                  r"wear clean|put|apply|sprinkle|throw|bury|carry|stay|speak|be |treat|look after|show|draw|sing|hear)\b|\bjapa\b\.?$|^\w[\w' -]{2,40} (path|japa|stotra|vrata)\b", I)
CLAIM = re.compile(r";\s*(after it|said|relief|\w+ protects|brings?|by \w+'s grace|praised|the book|text says)[^;]*", I)
DAAN_PLANET = [(r"masoor|toor|red lentil", ("Mars",)), (r"mustard|sarson|\btil\b|sesame|black|iron|oil", ("Saturn",)),
               (r"chana|gram|turmeric|haldi|yellow", ("Jupiter",)), (r"rice|milk|white|curd", ("Moon",)), (r"wheat|jaggery|\bgud\b|copper", ("Sun",)),
               (r"moong|green", ("Mercury",)), (r"dogs?\b|blanket", ("Ketu",)), (r"coconut|barley|radish", ("Rahu",)), (r"perfume|ghee|sugar", ("Venus",))]
DOSHA = {"manglik": (("Mars",), r"manglik|mangal|kuja"), "mangal": (("Mars",), r"manglik|mangal|kuja"),
         "sade sati": (("Saturn",), r"sade|saturn|shani"), "sadesati": (("Saturn",), r"sade|saturn|shani"), "dhaiya": (("Saturn",), r"saturn|shani"),
         "shani": (("Saturn",), r"saturn|shani"), "kaal sarp": (("Rahu", "Ketu"), r"kaal|sarp|serpent|naga|rahu|ketu"),
         "kalsarp": (("Rahu", "Ketu"), r"kaal|sarp|serpent|naga|rahu|ketu"), "pitru": (("Sun",), r"pitr|ancestor|shraddha|tarpan"),
         "pitra": (("Sun",), r"pitr|ancestor|shraddha|tarpan"), "grahan": (("Sun", "Moon", "Rahu"), r"eclipse|grahan"),
         "guru chandal": (("Jupiter", "Rahu"), r"guru|jupiter|rahu"), "rahu": (("Rahu",), r"rahu"), "ketu": (("Ketu",), r"ketu")}
HI_NAMES = [("Vishnu Sahasranama", "विष्णु सहस्रनाम"), ("Shiva Sahasranama", "शिव सहस्रनाम"), ("Durga Saptashati", "दुर्गा सप्तशती"),
            ("Mahamrityunjaya", "महामृत्युंजय"), ("Mrityunjaya", "महामृत्युंजय"), ("Shatarudriya", "शतरुद्रीय"), ("Aditya Hridayam", "आदित्य हृदय स्तोत्र"),
            ("Aditya Hridaya", "आदित्य हृदय स्तोत्र"), ("Hanuman Chalisa", "हनुमान चालीसा"), ("Gayatri", "गायत्री"), ("Goddess Durga", "देवी दुर्गा"),
            ("Goddess Lakshmi", "देवी लक्ष्मी"), ("Lord Vishnu", "भगवान विष्णु"), ("Lord Shiva", "भगवान शिव"), ("Durga path", "दुर्गा पाठ"),
            ("Durga", "दुर्गा"), ("Lakshmi", "लक्ष्मी"), ("Vishnu", "विष्णु"), ("Shiva", "शिव"), ("Ganesha", "गणेश"), ("Ganapati", "गणपति"),
            ("Hanuman", "हनुमान"), ("Narasimha", "नृसिंह"), ("Krishna", "कृष्ण"), ("Rama", "राम"), ("Rudra", "रुद्र"), ("Surya", "सूर्य"),
            ("Navagraha", "नवग्रह"), ("Chandra", "चंद्र"), ("Shani", "शनि"), ("Mangal", "मंगल"), ("Budha", "बुध"), ("Shukra", "शुक्र"), ("Bhairava", "भैरव"), ("Kali", "काली"), ("Saraswati", "सरस्वती"), ("Sun", "सूर्य"), ("Moon", "चंद्र"),
            ("Mars", "मंगल"), ("Mercury", "बुध"), ("Jupiter", "गुरु"), ("Venus", "शुक्र"), ("Saturn", "शनि"), ("Rahu", "राहु"), ("Ketu", "केतु"),
            ("Tuesday", "मंगलवार"), ("Saturday", "शनिवार"), ("Sunday", "रविवार"), ("Monday", "सोमवार"), ("Wednesday", "बुधवार"),
            ("Thursday", "गुरुवार"), ("Friday", "शुक्रवार")]


@functools.lru_cache(maxsize=1)
def _advisable_remedies() -> tuple:
    """corpus_loader.advisable(kind="remedy") read once per process (the corpus is static during a run)"""
    return tuple(CL.advisable(kind="remedy"))


HI_TABLE = os.path.join(HERE, "..", "rules", "remedy_texts_hi.json")


@functools.lru_cache(maxsize=1)
def _hi_table() -> dict:
    """rule id -> hand-checked Hindi step (rules/remedy_texts_hi.json); {} if the file is missing"""
    try:
        with open(HI_TABLE, encoding="utf-8") as f:
            return {k: v for k, v in json.load(f).items() if not k.startswith("_")}
    except (OSError, ValueError):  # pragma: no cover
        return {}


@functools.lru_cache(maxsize=1)
def _sacred() -> tuple:
    return tuple(CL.sacred_reading())


def _hi_names(s: str) -> str:
    for en, hi in HI_NAMES:
        s = re.sub(r"\b" + re.escape(en) + r"\b", hi, s)
    return s


def hi_text(content: str) -> str:
    """Hindi for the common remedy shapes (recite / worship / japa / repeat mantra); otherwise a Hindi frame."""
    t = re.sub(r"^remedy:\s*", "", content.strip(), flags=I).split(";")[0].rstrip(".")
    if len(t) > 60:
        return ""
    m = re.match(r"^(recite|read|chant)\s+(the\s+)?(.+?)(\s+(daily|regularly|as prescribed))?$", t, I)
    if m:
        return f"{_hi_names(m.group(3))} का पाठ करें।"
    m = re.match(r"^(do\s+)?(.+?)\s+japa(\s+as prescribed)?$", t, I)
    if m and len(m.group(2)) < 40:
        return f"{_hi_names(m.group(2))} जप करें।"
    m = re.match(r"^worship\s+(the\s+)?(.+?)(\s+with .+)?$", t, I)
    if m and len(m.group(2)) < 60:
        return f"{_hi_names(m.group(2).replace(' and ', ' और '))} की पूजा करें।"
    m = re.match(r"^(.{2,30}?)\s+path$", t, I)
    if m:
        return f"{_hi_names(m.group(1))} पाठ करें।"
    m = re.match(r"^repeat\s+('[^']+')", t, I)
    if m:
        return f"मंत्र का जप करें: {m.group(1)}।"
    return ""                                             # no safe Hindi shape: caller frames the English step


def _period(b, today, period):
    """-> (md, ad) or (planet, None); period None = the running Vimshottari period"""
    if isinstance(period, (tuple, list)):
        return (period[0], period[1] if len(period) > 1 else None)
    if isinstance(period, str) and period.strip():
        ps = [p for p in re.split(r"[/\-, ]+", period.strip()) if p]
        ps = [next((n for n, rx in CF.PLANET_RX if re.search(rx, x, I)), x.title()) for x in ps]
        return (ps[0], ps[1] if len(ps) > 1 else None)
    on = _on(today)
    c = CF.ctx(b, on)
    d = c["r"]["dasha"][0] if c["r"].get("dasha") else None
    return (d["md"], d["ad"]) if d else (None, None)


def _on(today) -> str:
    return (today if isinstance(today, str) else (today or date.today()).isoformat())[:10]


def _balance(b, today, area):
    import problem_reading as PR
    t = datetime.fromisoformat(_on(today))
    try:
        return PR.reading(b, [area], t).get("balance") or {}
    except Exception:  # pragma: no cover
        return {}


def _house_ok(r, house_of) -> bool:
    """Lal Kitab style 'Saturn in house 9' rules hold only when the chart has that placement."""
    f = str(r.get("for") or "")
    m = re.search(r"\b(sun|moon|mars|mercury|jupiter|venus|saturn|rahu|ketu)\b[^.;]{0,25}?\b(in|house)\s*(house\s*)?(\d{1,2})(\s*(,|or|and)\s*(\d{1,2}))*", f, I)
    if not m:
        return not re.search(r"\bhouse \d", f, I)
    p = m.group(1).title()
    nums = {int(x) for x in re.findall(r"\d{1,2}", f[m.start():m.end()])}
    return house_of.get(p) in nums


def _daan_planets(r):
    t = r.get("content", "")
    hit = [ps for rx, ps in DAAN_PLANET if re.search(rx, t, I)]
    if hit:
        return tuple(dict.fromkeys(p for ps in hit for p in ps))
    return (r["planet"],) if r.get("planet") in NINE else ()


def _client_ok(r) -> str | None:
    """None when the rule may be shown to a client, else why not"""
    t = " ".join(str(r.get(k) or "") for k in ("content", "for", "claimed_result"))
    if GEM.search(t):
        return "gem"
    if UNSAFE.search(t):
        return "fear, health or family-prediction words"
    if CROSS_REF.search(r.get("content", "")):
        return "points to another planet's remedy (not a step by itself)"
    if OTHER_SYS.search(t) or len(r.get("content", "")) > 220:
        return "ritual detail, not a simple step"
    body = re.sub(r"^remedy:\s*", "", r.get("content", "").strip(), flags=I)
    if not STEP.search(body):
        return "not a step a person can do (statement or praise)"
    if re.match(r"(\w+ )?(it|this|these|them|that|they)\b", body, I) or re.search(r"\bchart \d", str(r.get("ref") or ""), I):
        return "needs the book's context (refers to something before it, or one example chart)"
    return None


def book_remedies_full(b: BirthData, planet=None, dosha=None, period=None, *, today=None, balance=None, area="career_job",
                       include_costly=False, max_lines=8) -> dict:
    on = _on(today)
    md, ad = _period(b, on, period) if (period is not None or (planet is None and dosha is None)) else (None, None)
    planets = []
    if planet:
        planets.append(planet)
    dkey = None
    if dosha:
        dkey = next((k for k in DOSHA if k in dosha.lower()), None)
        planets += list(DOSHA[dkey][0]) if dkey else []
    for p in (md, ad):
        if p and p not in planets:
            planets.append(p)
    c = CF.ctx(b, on)
    house_of = {p: c["P"][p]["house"] for p in NINE}
    bal = balance if balance is not None else _balance(b, on, area)
    rows, held = [], []

    def consider(r, kind):
        why = _client_ok(r)
        costly = bool(COSTLY.search(r.get("content", "")))
        daan = bool(DAAN.search(r.get("content", "")))
        if why:
            held.append({"id": r["id"], "why": why}); return
        if costly and not include_costly:
            held.append({"id": r["id"], "why": "costly (owner rule: no costly puja)"}); return
        if daan:
            dp = _daan_planets(r)
            if not dp or not all((bal.get(p) or {}).get("daan_ok") for p in dp):
                held.append({"id": r["id"], "why": "giving away " + ("/".join(dp) or "an unknown planet") + "'s things is not advised for this chart now (balance daan_ok False)"})
                return
        pl = r.get("planet")
        txt = CLAIM.sub("", re.sub(r"^remedy:\s*", "", r["content"].strip(), flags=I)).strip()
        txt = txt[0].upper() + txt[1:]
        txt = txt if txt.endswith(".") else txt + "."
        h = _hi_table().get(r["id"]) or hi_text(txt)
        if kind == "dasha":
            en = f"For the {md}{'-' + ad if ad else ''} period, the book suggests: {txt}"
            hi = f"{PLANETS_HI.get(md, md)}{'-' + PLANETS_HI.get(ad, ad) if ad else ''} दशा के लिए ग्रंथ का उपाय: {h or txt}"
        elif pl in NINE:
            en = f"For {pl}: {txt}"
            hi = f"{PLANETS_HI[pl]} के लिए ग्रंथ का उपाय: {h or txt}"
        else:
            en, hi = txt, "ग्रंथ का उपाय: " + (h or txt)
        rows.append({"en": en, "hi": hi, "src": f"corpus {r['id']} ({r.get('ref')})", "id": r["id"], "ref": r.get("ref"), "planet": pl,
                     "kind": kind, "tier": r.get("tier"), "daan": daan, "costly": costly, "free": not daan and not costly,
                     "balance_checked": daan})

    adv = [r for r in _advisable_remedies() if not r["_file"].startswith(NOT_NATAL)]
    seen = set()
    # 1. BPHS dasha-chapter remedies for the period
    if md:
        whens = {f"{md}/{ad}"} if ad else {f"{md}/{md}", f"{md} dasha"}
        for r in adv:
            if r["_file"].startswith("bphs_w5") and str(r.get("when")) in whens:
                consider(r, "dasha"); seen.add(r["id"])
    # 2. dosha keyword rules
    if dkey:
        rx = DOSHA[dkey][1]
        for r in adv:
            if r["id"] not in seen and re.search(rx, str(r.get("for") or ""), I) and _house_ok(r, house_of):
                consider(r, "dosha"); seen.add(r["id"])
    # 3. planet rules (Lal Kitab ones only where the chart has that placement)
    for p in planets:
        for r in adv:
            if r["id"] in seen or r.get("planet") != p or str(r.get("when") or "").count("/") == 1:
                continue
            if _house_ok(r, house_of):
                consider(r, "planet"); seen.add(r["id"])
    order = {"dasha": 0, "dosha": 1, "planet": 2}
    rows.sort(key=lambda x: (not x["free"], x["costly"], order[x["kind"]], planets.index(x["planet"]) if x["planet"] in planets else 9,
                             str(x["tier"]) != "A", x["id"]))
    out, dup = [], set()
    for x in rows:
        k = re.sub(r"\bas prescribed\b|[^a-z ]", "", x["en"].split(": ", 1)[-1].lower()).strip()
        if k not in dup:
            dup.add(k); out.append(x)
    return {"lines": out[:max_lines], "held_back": held, "period": {"md": md, "ad": ad}, "planets": planets,
            "balance_used": {p: {"daan_ok": (bal.get(p) or {}).get("daan_ok", False), "prayer_ok": (bal.get(p) or {}).get("prayer_ok", False)}
                             for p in planets}}


def book_remedies(b: BirthData, planet=None, dosha=None, period=None, **kw) -> list:
    return book_remedies_full(b, planet, dosha, period, **kw)["lines"]


# ------------------------------------------------------------------ private sacred reading
def sacred_reading(b: BirthData, today=None, max_lines=40) -> dict:
    """PRIVATE: held-back corpus rules (advise false or a gate hit) that hold for this chart. Never for clients."""
    # 22 Dec 2026: selection moved to engine/sacred.py (every coded birth rule, not only the first 2,700 placements)
    import birth_facts as BF
    import sacred as SA
    on = _on(today)
    c = CF.ctx(b, on)
    sac = {r["id"]: r for r in _sacred()}
    share = SA.base().get("share") or {}
    fired = [i for i in SA.fire(SA._chart(b), BF.facts(b)) if SA.is_held(i)]
    fired.sort(key=lambda i: (share.get(i, 0.0), i))          # rarest first: what is most particular to this chart
    ids = list(dict.fromkeys(SA.CW.base_id(i) for i in fired))
    by_atom = len(ids)
    house_of = {p: c["P"][p]["house"] for p in NINE}
    sign_of = {p: c["P"][p]["sign"] for p in NINE}
    kw = []
    for r in sac.values():
        p = r.get("planet")
        if p not in NINE or r["id"] in ids or r.get("kind") not in ("remedy", "conduct", "rule"):
            continue
        f = str(r.get("for") or "") + " " + str(r.get("when") or "")
        if re.search(r"\bhouse\s*\d", f, I) and _house_ok(r, house_of) or re.search(r"\b" + p + r"\b[^.;]{0,12}\bin\s+" + sign_of[p] + r"\b", f, I):
            kw.append(r["id"])
    lines = []
    for rid in ids + kw:
        r = sac[rid]
        lines.append({"en": r["content"], "hi": "निजी पठन (ग्राहक के लिए नहीं): " + r["content"], "src": f"corpus {rid} ({r.get('ref')})",
                      "id": rid, "kind": r.get("kind"), "planet": r.get("planet"), "held_back": r.get("held_back"),
                      "matched_by": "coded rule (engine/sacred.py)" if rid in ids else "planet/house keyword", "private": True})
        if len(lines) >= max_lines:
            break
    return {"private": True, "for_clients": False, "lines": lines, "counts": {"by_atoms": by_atom, "by_keyword": len(kw), "shown": len(lines)},
            "note": "Astrologer's private sacred reading only (Ashish, 15 Dec 2026): held-back rules kept for judgement, never shown or "
                    "said to a client as advice."}


if __name__ == "__main__":  # fictional sample
    _b = BirthData(1991, 7, 4, 14, 35, 5.5, 23.03, 72.58)
    R = book_remedies_full(_b, today="2026-12-15")
    print(R["period"], R["planets"], R["balance_used"])
    for x in R["lines"]:
        print(" ", x["kind"], x["free"], "|", x["en"], "|", x["hi"], "|", x["src"])
    print("held", len(R["held_back"]), R["held_back"][:5])
    for p in ("Saturn", None):
        for x in book_remedies(_b, planet=p, dosha=None if p else "sade sati", today="2026-12-15", balance=R and {}):
            print("  >", x["en"], "|", x["hi"])
    S = sacred_reading(_b, "2026-12-15")
    print(S["counts"]); [print("  S", x["matched_by"], x["en"][:90]) for x in S["lines"][:5]]
