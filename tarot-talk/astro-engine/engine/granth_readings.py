"""What the granths say about this chart, verse by verse, weighed (owner, 23 Dec 2026: "Add complete proper readings
from the granths").

Every coded birth rule whose condition holds is looked up in the corpus and printed with its book and verse. Only the
old granths and their translations are read (corpus tier A and B); modern authors (tier C) are counted, not quoted.
A verse is printed only when it is about THIS placement and nothing more:
  - a verse that lists several planets, signs or houses is cut down to the part for this chart (`part` true);
  - a verse that also asks for something the coded condition does not test (another planet, "if aspected by ...") is not
    printed: it would claim more than the chart shows. It is counted under `not_printed.more_conditions`;
  - rules that fire only because something is absent ("without exaltation strength") are counted, not printed;
  - clauses on death, illness, harm to family, sex, caste or criminal labels are cut (`cut` true). The private sacred
    report is their place (engine/sacred.py). A verse with nothing left is counted under `not_printed.sensitive`.

weight (0-100) = 100 x source x place x fit x agree / 1.3
  source: weights by tier, A 1.0, B 0.8 (coded_weigh.TIER_W; Lal Kitab books x 0.7, as paths.SCHOOL_W)
  place:  1.0 the planet's own house, sign, dignity or lordship; 0.9 aspect or place from the Moon or Sun;
          0.8 karakamsa; 0.7 star or divisional chart
  fit:    good results count more when the planet is dignified, hard ones when it is not (classical_match GOOD_W, BAD_W)
  agree:  1 + 0.1 for every other book that gives the same result for the same placement, at most 1.3
The four parts are the engine's own scale, not a verse. The corpus holds short English meanings, not the Sanskrit."""
import json
import re
from collections import defaultdict

import classical_match as CM
import coded_eval as CE
import coded_weigh as CW
import sacred as S

VERSION = "granth_readings 1"
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
PN = "|".join(PLANETS)
CASE = re.compile(r"^BNN|Deva Keralam|Nadi", re.I)      # chart cases, and Nadi verses that belong to one small part of a sign
SKIP_FAMILY = re.compile(r"prashna|prasna|vastu|muhurta|kalaprak|swar|numer|tajik", re.I)      # question, building and day texts: not birth readings
CUT = re.compile(
    r"\bdeath|\bmaraka|\baccidents?\b|enemies and eyes|distress from|affection from women|\(troubles\)|\bdie[sd]?\b|\bdying|\bdead\b|\bkill|life[- ]?span|long[- ]?li[vf]e|short[- ]?li[vf]e|longevity|\barishta|\bevils? in\b|\bfatal|suicid|widow|"
    r"disease|illness|ailment|sick|\bill\b|fever|dysentery|leprosy|epilep|asthma|cough|\bwounds?\b|injur|\bwind\b|\bbil(?:e|ious)|phlegm|rheumat|urinary|kidney|heart (?:disease|trouble|break)|"
    r"\bblind|eye(?:s)? (?:trouble|weak|pain|disease)|eye weakness|weak (?:eyes|sight)|night-blind|deaf|dumb|mute|hunchback|limb|abdom|stomach|\bpains?\b|acidity|consumption|poison|weapon|"
    r"adulter|prostitut|others?'? ?(?:s'? )?(?:wom[ae]n|wi[fv]es)|other men|sexual|sensual|lust|libid|carnal|amorous|genital|passion|concubin|barren|impoten|semen|unchaste|loose character|relations outside|affairs|interested in .*wom[ae]n|"
    r"caste|low[- ]born|brahmin killer|sudra|chandala|eunuch|thie[fv]|thievish|steal|criminal|sinful|sinner|\bsins?\b|wicked|cruel|shameless|unclean|\bdirty|deceit|deceiv|dishonest|liar|\blies\b|untruth|\bmean\b|base (?:deeds|company)|low deeds|mean (?:deeds|men)|\bvices?\b|evil|liquor|drunk|drink|meat|bastard|another'?s seed|"
    r"(?:loss|lose|loses|losing|lost|without|bereft|grief|harm|trouble|harms|destroys?|deprived|devoid|no|few|lacks?|abandon\w*|separat\w*|quarrel\w*|sorrow|pain\w*|damag\w*|opposed|hostile)\b[^,;.]{0,40}\b(?:wife|wives|spouse|husband|sons?|child(?:ren)?|daughters?|mother|father|parents?|brothers?|sisters?|siblings?|progeny|issue)\b|"
    r"\b(?:wife|wives|spouse|husband|sons?|child(?:ren)?|daughters?|mother|father|parents?|brothers?|sisters?|siblings?)\b[^,;.]{0,30}\b(?:lost|loss|dies?|suffers?|trouble\w*|unfortunate|distress\w*|blemish\w*)|"
    r"two (?:marriages|wives)|another wife|courtesan|paternity|cremate|unfaithful|promiscu|(?:addicted|attached|liked|enthused|swayed) (?:to|by) (?:young |older )?women|forbidden|consorts|among aged women|passes soon|hunched|ringworm|itching|squint|loss of sight|swollen|bodily|boils|explosives|piles|\brisk (?:of|from)|fear of dogs|(?:snake|fire) fear|year life|peaceful end|full life|child (?:cries|sneezes|comes)|wrong ?do|wrong deeds|violen|to hurt|hypocrit|depress|mental trouble|sinus|yoga cancelled|wild\b|slander|crooked|young partner|(?:belly|teeth) |moral|\bchaste|(?:servant woman|female servant)|from fire|by sword|snakes?\b|slip into|bhang|gambl|\bcheat|womani[sz]er|people due to wife|father's origin|^blood$|hundred years|lives long|seventy years|70 years|\bpartners|intrigues|jealous wife|wife (?:harsh|behaves|under)|women not|enmity over (?:women|sons)|by women|gold brick|gold worn|maidservant|lost glory|burn before|daughter-in-law|years of joy|sword of justice|conversion|atheist|usurp|takes others|questionable|bathroom|low (?:people|status|servants)|without relatives|no comfort|womenfolk|short of happiness|humour|bad spouse|wedding day|father's life|union on the 7th|in-laws|childless|desires sons|longs for sons|blemished|older women|hard heart|wife is|base men|irreligious|unrighteous|through women|bad women|ruin family|ailing|second (?:marriage|wife)|many wives|imprison|confinement|calamit|king'?s wrath|royal wrath|ugly|beggar|alms|destroys his (?:clan|family)|destroys kin|"
    # 24 Dec 2026: clauses that slipped through on a second chart: a span of life, a parent, childlessness, spouse, crime, illness
    r"\blife (?:of )?\d+|life (?:in danger|threat)|other than the husband|no offspring|robber|insan|two mothers|family (?:is )?destroyed|pass(?:es)? away|do not survive|"
    r"parted from the mother|(?:three|several) (?:wives|marriages)|various women|fond of women|other than wife|burnt by a woman|(?:no|without) marital|distress to wife|marriage and children in|"
    r"anal region|blood disorder|white patches|retching|ulcers|fracture|burn mark|misappropriat|falsif|wife's health|hostile toward the native|(?:grand)?sons?\b|\bdaughters?\b|\bchildhood\b|full bust|^children$|^siblings$|^children and kin|^spouse and wealth|sons? survives?|they are harmed|cool to sons|others?'? (?:young )?spouses|act as enemies|bad sons|troubled by son|children endangered|low women|licentious|disgrace to family|loss of kin|happiness, children|always unwell|foot trouble|unlucky for parents|bad wife|wife unsteady", re.I)
VAGUE = re.compile(r"text (?:unclear|incomplete|partly|lost|garbled)|as given|verse lost|not standard|irrelevant|incoherent|as printed|claim\)", re.I)
# a verse that sorts charts by kind of sign, part of a sign or group of houses: which part applies cannot be told from the short text
SORTS = re.compile(r"\b(?:fixed|dual|movable)\b|\bothers?:|\b(?:1st|2nd|3rd):|\bin \d+, \d+|panaphara|apoklima|parallel sloka|: loss$|Kshudhita|^same\b|^otherwise\b|quarter|Shiva$|weak\)|\([^)]*$|^In \d|^Each gives|even or odd|Adhama|: even in|malefic in 5th|malefic sign|^First a|^Malefics in|^A well, or|^Comfort \d|^Enjoys$|^Snakes|^May slip|^Fire, rearing|Moon in 1st|; in (?:trikona|kendra)|^Unfortunate$|^Unlucky$|^Stupid$|^Large navel$|\bdebility$|^[^(]*\)|^\d+, \d|^Loss \d|^Mars in 7th$|^Digestive fire$|^Daughters?$", re.I)
MORE = re.compile(r"\b(?:if|when|unless|provided|aspected|joined by|conjunct|hemmed|between two|together with|with (?:a |the )?(?:malefics?|benefics?)|shashtyamsa|vaiseshik\w*|gopur\w*|mridu|haddas?|lagna lord|\d+(?:st|nd|rd|th) lord|vargottama|navamsa|navamsha|trims[ah]\w*|drekkana|decanate|dwadas\w*|dvadas\w*|hora|amsa|retrograde|combust|exalted|debilitated|transit\w*|dasa|dasha|bhukti|sub[- ]?period|full moon|waning|waxing|day birth|night birth|\d+(?:st|nd|rd|th) from)\b", re.I)
SIGN_RX = "|".join(CM.SIGNS)
ACT_REF = re.compile(r"^Lal Kitab.* (?:remedy|conduct)$")


def _segment(text, p, sign, house):
    """(the part of a list verse meant for this planet, sign or house, was it cut) or (None, True) when the part cannot be told"""
    body = re.sub(r"\s*\[[^\]]*\]\s*$", "", text).strip()
    m = re.match(rf"^({PN}) in Aries to Pisces:\s*(.+)$", body)
    if m:
        seg = [x.strip(" .") for x in m.group(2).split(";")]
        return (f"{seg[CM.SIGNS.index(sign)]}", True) if m.group(1) == p and len(seg) == 12 else (None, True)
    lab = [(re.sub(rf"^(?:{PN}) in ", "", x.partition(":")[0]).strip(), x.partition(":")[2].strip()) for x in re.split(r"[;.]\s+", body) if ":" in x]
    lab = [(a, t) for a, t in lab if re.fullmatch(rf"(?:(?:{PN}) signs?(?: \([^)]*\))?|(?:{SIGN_RX})(?:,? (?:and |or )?(?:{SIGN_RX}))*|own signs?|Saturn's signs?)", a)]
    if len(lab) >= 2:                 # "Jupiter in Mars signs: ...; Venus signs: ...; Leo: famous": take the sign named, else its lord's
        lord = CM.LORD[CM.SIGNS.index(sign)]
        mine = [t for a, t in lab if re.search(rf"\b{sign}\b", a)] or [t for a, t in lab if a.startswith(f"{lord} sign") or a.startswith("own sign") and lord == p]
        return (mine[0].strip(" ."), True) if len(mine) == 1 else (None, True)
    head, sep, rest = body.partition(":")
    lead = head if sep and not re.search(rf"\b(?:{PN})\b", head) else ""
    parts = [x.strip(" .") for x in re.split(r";|\.\s", rest if lead else body) if x.strip(" .")]
    led = [x for x in parts if re.match(rf"^(?:{PN})\b(?! in (?:own|lagna|a kendra)\b.*:)", x)]
    names = {re.match(rf"^({PN})\b", x).group(1) for x in led}
    if len(names) >= 2:
        mine = [x for x in led if re.match(rf"^{p}\b", x)]
        if len(mine) != 1:
            return None, True
        return re.sub(rf"^{p}\b[\s:,]*(?:in [^:,;]*:\s*)?", "", mine[0]), True
    byh = [x for x in parts if re.match(r"^in (?:lagna|(?:the )?\d+(?:st|nd|rd|th))", x)]
    if byh:
        o = {1: r"lagna|1st", 2: "2nd", 3: "3rd"}.get(house, f"{house}th")
        mine = [x for x in parts if re.match(rf"^(?:\d+\w\w lord |{p} )?in [^:]*\b(?:{o})\b", x)]
        return (mine[0].partition(":")[2].strip(), True) if len(mine) == 1 and ":" in mine[0] else (None, True)
    return body, False


def _moon_yoga(t, cause):
    """a verse on Sunapha (2nd from the Moon) and Anapha (12th) in one breath: keep the half that applies"""
    m = re.match(r"^(.*?)[;.]\s*Anapha:\s*(.+)$", t)
    if not m:
        return re.split(r"[;.]\s*(?:Kemadruma|Sunapha|Durudhara)\s*:", t)[0]
    return m.group(1) if "2nd from the Moon" in cause else re.split(r"[;.]\s*[A-Z]\w+:", m.group(2))[0]


def _strip_head(t, p):
    """drop the opening words that only repeat the placement ('Saturn in the 4th:'), which the cause column already says"""
    h, sep, rest = t.partition(":")
    if sep and rest.strip() and len(h) < 110:
        return h, rest.strip()
    return "", t


NEG = re.compile(r"\b(?:without|lacks?|lacking|loss|loses?|losing|lost|devoid|bereft|deprived|fears?|troubled? (?:by|to|through)|sorrow|harms?|destroys?|hates?|danger|against|unlucky)\b|^(?:wife|husband|spouse|death|enmity|gains? through|livelihood)\b", re.I)


def _clean(t):
    """cut the clauses a client report never prints; (text, was anything cut)"""
    keep, cut = [], False
    for sent in re.split(r"(?<=[;.])\s+", t):
        cl = [c for c in re.split(r",\s+", sent.strip(" ;."))]
        ok = []
        for x in cl:
            if CUT.search(x):
                if NEG.search(x):       # "without spouse, children and wealth": the rest of the list hangs on the cut word
                    break
            else:
                ok.append(x)
        cut |= len(ok) < len(cl)
        if ok:
            keep.append(", ".join(ok))
    s = "; ".join(k for k in keep if k)
    s = re.sub(r"^(?:and|but|yet|or)\s+", "", s).strip(" ,;")
    return s[:1].upper() + s[1:], cut


def _kind(cond_txt, cause):
    c = cause
    if re.search(r"nakshatra|\bpada\b", c): return "star", 0.7
    if re.search(r"karakamsha", c): return "karakamsa", 0.8
    if re.search(r"navamsa|in D\d+|drekkana", c): return "divisional chart", 0.7
    if re.search(r"\bstate\b", c): return "state", 0.7
    if re.search(r"aspect", c): return "aspect", 0.9
    if re.search(r"from the (?:Moon|Sun)|from (?:Moon|Sun)", c): return "from the Moon or Sun", 0.9
    if re.search(r"\d+\w\w lord", c): return "house lord", 1.0
    if re.search(r"in the \d+\w\w house", c): return "house", 1.0
    if re.search(rf"in (?:{SIGN_RX})\b", c): return "sign", 1.0
    return "strength", 0.8


def _tone(e):
    t = {x["tone"] for x in CW.traits_of(e)}
    return "+" if t == {"+"} else "-" if t == {"-"} else "~"


def _agree(e, fam):
    ag = CW.agreement()
    n = max((len(ag.get((e["domain"], CW.canon(e.get("cond")), t["key"], t["tone"]), {fam})) for t in CW.traits_of(e)), default=1)
    return min(1.3, 1 + 0.1 * (n - 1))


def _row(i, c, planet):
    """one printable row, or the reason it is not printed"""
    e = S._entries()[i]
    tier, fam, ref = CW.corpus_meta().get(CW.base_id(i), ("B", e.get("file"), ""))
    if tier == "C":
        return "modern"
    if CASE.search(ref):
        return "case_verse"
    if SKIP_FAMILY.search(fam) or SKIP_FAMILY.search(ref):
        return "other_subject"
    cause = S.cause(c, e)
    if "not present" in cause or cause.startswith("no ") or cause == "the whole chart":
        return "absence"
    q = S._corpus().get(CW.base_id(i), {})
    text = q.get("content") or ""
    if VAGUE.search(text) or float(e.get("weight") or 1) < 0.75 or any(e.get(f) for f in ("age", "timing")):
        return "more_conditions"
    sign = CM.SIGNS[c.sign[planet]] if planet else CM.SIGNS[c.lagna]
    house = c.house(planet) if planet else 1
    t, part = _segment(text, planet or "", sign, house)
    if not t:
        return "more_conditions"
    head, body = _strip_head(_moon_yoga(t, cause), planet)
    kind, place = _kind(None, cause) if planet else ("lagna", 1.0)
    # everything the verse asks for must be in the coded cause
    either = rf"\b(?:{planet} or (?:{PN})|(?:{PN}) or {planet})\b"       # "Ketu or Rahu denotes ...": one of them is enough
    named = set(re.findall(rf"\b({PN})\b", re.sub(r"Moon'?s (?:sign|hora)|Sun'?s (?:sign|hora)", "", re.sub(either, planet or "", body))))
    if named - set(re.findall(rf"\b({PN})\b", cause)):
        return "more_conditions"
    body = re.sub(r"\s*\((?:[^)]*\b(?:text|lost|OCR|scan|partly|verse|view)\b[^)]*|some)\)", "", body)
    body = "; ".join(x for k, x in enumerate(re.split(r"\s*;\s*", body)) if not (k and re.match(r"^[\w' -]{3,24}:", x)))
    body = "; ".join(x for x in body.split("; ") if not re.match(rf"^in (?!{sign}\b)(?:{SIGN_RX})\b", x))
    m = re.match(r"^(?:By benefics:\s*)?(.*?)[.;]\s*By malefics:", body)
    if m:                               # a yoga verse with a half for benefics and a half for malefics
        if set(re.findall(rf"\b({PN})\b", cause)) - {"Sun", "Moon", "Mercury", "Jupiter", "Venus"}:
            return "more_conditions"
        body = m.group(1)
    if re.match(r"^(?:Livelihood|Wealth|Income)\b", head):
        body = head.strip() + " " + body[:1].lower() + body[1:]
    if SORTS.search(body) or len(set(re.findall(rf"\b({SIGN_RX})\b", body))) >= 2:
        return "more_conditions"
    if MORE.search(body):
        return "more_conditions"
    hn = set(re.findall(rf"\b({PN})\b", head)) - set(re.findall(rf"\b({PN})\b", cause))
    if head and (re.search(r"\band\b|\bwith\b|;", head) and hn and not re.search(r"\bor\b|,", head)):
        return "more_conditions"
    if head and re.search(r"\b(?:aspected by|with|if|when|unless|hemmed|between|and Saturn|and Mars)\b", head) and not re.search(r"aspect|\bwith\b", cause):
        return "more_conditions"
    body, cut = _clean(body)
    if SORTS.search(body):              # a fragment left once the private clauses are cut
        return "more_conditions"
    if len(body.split()) < 1 or not re.search(r"[a-z]{3}", body):
        return "sensitive"
    ref = re.sub(r"\s*\(third part, gutka\), approx\. line .*$", "", ref) + (f", {planet} in house {house}" if "approx. line" in ref and planet else "")
    p = planet
    g = b = 0.5
    if p:
        d = c.dig(p) if p not in ("Rahu", "Ketu") else "neutral"
        g, b = CM.GOOD_W[d], CM.BAD_W[d]
        if p in c.combust and p != "Moon":
            g = 0.0
    tone = _tone(e)
    fit = 0.5 + 0.5 * (g if tone == "+" else b if tone == "-" else (g + b) / 2)
    src = CW.TIER_W.get(tier, 0.8) * (0.7 if "lal kitab" in ref.lower() else 1)
    agree = _agree(e, fam)
    return {"id": i, "ref": ref, "book": fam, "tier": tier, "kind": kind, "cause": cause, "text": body, "tone": tone, "cut": cut, "part": part,
            "weight": round(100 * src * place * fit * agree / 1.3), "parts": {"source": round(src, 2), "place": place, "fit": round(fit, 2), "agree": round(agree, 2)},
            "traits": [[t["key"], t["tone"]] for t in CW.traits_of(e)]}


def _dedupe(rows):
    """one line per verse and meaning; the heaviest first"""
    seen, out = set(), []
    for r in sorted(rows, key=lambda r: (-r["weight"], r["ref"], r["id"])):
        k = (r["ref"], r["text"].lower())
        if k in seen:
            continue
        seen.add(k); out.append(r)
    return out


def _together(rows):
    """traits that two or more books give this planet, and what the books dispute"""
    V = S._vocab(); T = defaultdict(lambda: {"score": 0.0, "books": set(), "refs": []})
    for r in rows:
        for k, tone in r["traits"]:
            v = V.get(k)
            if not v or not v.get("client") or v["theme"] in ("health", "looks", "children", "longevity") or tone == "~" or v["tone"] not in (tone, "0"):
                continue
            x = T[(k, tone, v["en"])]
            x["score"] += r["weight"] / 100; x["books"].add(r["book"]); x["refs"].append(r["ref"])
    out = [{"key": k, "en": en, "tone": tn, "score": round(x["score"], 2), "books": sorted(x["books"]), "refs": list(dict.fromkeys(x["refs"]))}
           for (k, tn, en), x in T.items() if len(x["books"]) >= 2]
    return sorted(out, key=lambda x: (-x["score"], x["key"]))


ORD = lambda n: {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")
AREA = {1: "self and body", 2: "money, speech, family", 3: "courage, siblings", 4: "home, mother, vehicles", 5: "learning, children", 6: "debts, rivals, service",
        7: "partner, trade", 8: "sudden change", 9: "fortune, father, dharma", 10: "work and name", 11: "gains, friends", 12: "spending, far places"}


GOOD_FROM_MOON = {"Jupiter": [2, 5, 7, 9, 11], "Saturn": [3, 6, 11], "Rahu": [3, 6, 11], "Ketu": [3, 6, 11]}      # Jyotish Sarva Sangrah p.51


def _gochar(c, tr) -> list:
    """verses for the slow planets' place from the birth Moon today; a verse that lists houses is cut to the house that applies"""
    out = []
    for i, e in CE.coded().items():
        if e.get("domain") != "transit" or not isinstance(e.get("cond"), dict) or "from_moon" not in json.dumps(e["cond"]) or CE.evaluate(e, c, None, tr) is not True:
            continue
        tier, fam, ref = CW.corpus_meta().get(CW.base_id(i), ("B", e.get("file"), ""))
        if tier == "C" or CASE.search(ref) or "natal_planet" in json.dumps(e["cond"]):
            continue
        ps = set(re.findall(r'"transit": "(\w+)"', json.dumps(e["cond"])))
        if len(ps) != 1:
            continue
        p = ps.pop(); h = (tr[p] - c.sign["Moon"]) % 12 + 1; t = S._corpus()[CW.base_id(i)]["content"]
        m = re.match(rf"^{p} in houses 1-12: (.+?)\.?$", t)
        if m and len(m.group(1).split(", ")) == 12:
            x = m.group(1).split(", ")[h - 1]
        else:
            m = re.search(rf"(?:^|; )(?:{p} )?(?:in )?{ORD(h)}: ([^;]+)", t)
            if not m or not t.startswith(p):
                continue
            x = m.group(1)
        x, cut = _clean(x.strip(" ."))
        if x and not re.search(r"marriage|bride|wedding", t, re.I):
            out.append({"id": i, "ref": ref, "book": fam, "tier": tier, "planet": p, "from_moon": h, "cause": f"{p} now in {CM.SIGNS[tr[p]]}, {ORD(h)} from your birth Moon",
                        "text": x, "cut": cut, "part": True, "weight": round(100 * CW.TIER_W[tier] * 0.9 * 0.75 / 1.3)})
    return sorted(_dedupe(out), key=lambda r: (r["planet"], -r["weight"], r["ref"]))


def _houses(c, planets, sav) -> list:
    out = []
    for h in range(1, 13):
        s = (c.lagna + h - 1) % 12; lord = CM.LORD[s]
        n = sav[s] if sav else None
        rows = [r for r in planets[lord]["rows"] if r["kind"] == "house lord" and re.search(rf"\b{ORD(h)} lord", r["cause"])]
        rows.sort(key=lambda r: (not r["ref"].startswith("BPHS 24"), -r["weight"]))
        out.append({"house": h, "area": AREA[h], "sign": CM.SIGNS[s], "lord": lord, "lord_house": c.house(lord), "occupants": [p for p in PLANETS if c.house(p) == h],
                    "points": n, "points_band": None if n is None else "strong" if n > 30 else "weak" if n < 25 else "middling", "points_ref": "BPHS 72.6",
                    "over_40": bool(n and n > 40), "verses": [{k: r[k] for k in ("id", "ref", "text", "tone", "weight")} for r in rows[:3]]})
    return out


DIG = {"own": [("Sun", 4), ("Moon", 3), ("Mars", 0), ("Mars", 7), ("Mercury", 2), ("Mercury", 5), ("Jupiter", 8), ("Jupiter", 11), ("Venus", 1), ("Venus", 6), ("Saturn", 9), ("Saturn", 10)],
       "exalted": [("Sun", 0), ("Moon", 1), ("Mars", 9), ("Mercury", 5), ("Jupiter", 3), ("Venus", 11), ("Saturn", 6)],
       "debilitated": [("Sun", 6), ("Moon", 7), ("Mars", 3), ("Mercury", 11), ("Jupiter", 9), ("Venus", 5), ("Saturn", 0)]}


def _vargas(lons, asc) -> dict:
    """where each planet falls in D9 (marriage, inner strength) and D10 (work), with sign dignity"""
    import vargas as V
    out = {}
    for n, f in (("D9", lambda x: int(x * 9 // 30) % 12), ("D10", V.d10)):
        a = f(asc)
        out[n] = {"lagna": CM.SIGNS[a], "planets": {}}
        for p in PLANETS:
            s = f(lons[p])
            out[n]["planets"][p] = {"sign": CM.SIGNS[s], "house": (s - a) % 12 + 1, "dignity": next((k for k, v in DIG.items() if (p, s) in v), None)}
    return out


def views(b, c, base, sav=None, transits=None, panchang=None, md=None, ad=None, lons=None, asc=None) -> dict:
    """the same chart read from every other side the books use; each view keeps its own verses"""
    P = base["planets"]
    pick = lambda f: _dedupe([dict(r, planet=p) for p in PLANETS for r in P[p]["rows"] if f(r)])
    birth = []
    for k in ("tithi", "tithi_group", "vara", "nakshatra", "yoga", "karana"):
        x = (panchang or {}).get(k)
        if x:
            t, cut = _clean(x["literal"].strip(" ."))
            if t:                       # nothing left once the private clauses are cut: the limb is skipped
                birth.append({"id": f"mansagari_janma:{k}", "limb": k, "name": x["name"], "ref": "Mansagari, birth results (" + k.replace("_", " ") + ")", "text": t, "cut": cut, "tier": "B", "weight": 46})
    out = {"lagna": base["lagna"], "birth_day": birth, "houses": _houses(c, P, sav), "combinations": base["combinations"], "dasha": base["period"],
           "gochar": _gochar(c, transits or {}), "divisional": pick(lambda r: r["kind"] == "divisional chart"),
           "jaimini": pick(lambda r: r["kind"] == "karakamsa") + [r for r in base["combinations"] if "karakamsha" in r["cause"]],
           "lal_kitab": pick(lambda r: "lal kitab" in r["ref"].lower()) + [r for r in base["combinations"] if "lal kitab" in r["ref"].lower()]}
    if lons:
        out["vargas"] = _vargas(lons, asc)
    out["gochar_places"] = [{"planet": p, "sign": CM.SIGNS[s], "from_moon": h, "good": h in GOOD_FROM_MOON[p], "good_places": GOOD_FROM_MOON[p], "points": sav[s] if sav else None,
                             "ref": "Jyotish Sarva Sangrah p.51"} for p, s in sorted((transits or {}).items()) for h in [(s - c.sign["Moon"]) % 12 + 1]]
    lag = (c.lagna, CM.LORD[c.lagna])
    hard_h = [x for x in out["houses"] if x["points_band"] == "weak"]
    minus = defaultdict(float)
    for r in base["combinations"]:
        if r["tone"] == "-":
            for p in r["planets"]:
                minus[p] += r["weight"]
    top = sorted(minus, key=lambda p: (-minus[p], p))[:2]
    call = {"lagna": sorted({lag[1]} | {p for p in PLANETS if c.house(p) == 1 and p in ("Sun", "Mars", "Saturn", "Rahu", "Ketu")}, key=PLANETS.index),
            "houses": sorted({x["lord"] for x in hard_h}, key=PLANETS.index), "combinations": sorted(top, key=PLANETS.index),
            "dasha": [p for p in (md, ad) if p], "gochar": [x["planet"] for x in out["gochar_places"] if not x["good"]]}
    out["points_to"] = call
    return out


def summary(o) -> dict:
    """counts a reader can check: verses printed, and verses that fire but are not printed, with the reason"""
    n = {"planets": sum(len(x["rows"]) for x in o["planets"].values()), "lagna": len(o["lagna"]), "combinations": len(o["combinations"]), "period": len(o["period"])}
    skip = defaultdict(int)
    for x in [y["not_printed"] for y in o["planets"].values()] + [o.get("not_printed_chart") or {}]:
        for k, v in x.items():
            skip[k] += v
    return {"printed": n, "total": sum(n.values()), "not_printed": dict(skip)}


def _for_her(r):
    """the old verses speak to a man: in a woman's report "wife" is printed as "spouse"; the chart's own flag is put in words"""
    t = re.sub(r"\b([Ww])ife\b", lambda m: "Spouse" if m[1] == "W" else "spouse", r["text"])
    return dict(r, text=t, cause=re.sub(r"\bfemale: True\b", "a verse for women", r["cause"], flags=re.I))


def read(b, female=None, md=None, ad=None) -> dict:
    c = S._chart(b, female=female, md=md, ad=ad)
    P, NP = {p: [] for p in PLANETS}, {p: defaultdict(int) for p in PLANETS + ["chart"]}
    lagna, combos, period = [], [], []
    for i in S.fire(c, {}, ("natal", "lal_kitab")):
        e = S._entries()[i]
        pl = sorted(S.planets_behind(c, e) & set(PLANETS), key=PLANETS.index)
        one = pl[0] if len(pl) == 1 else None
        r = _row(i, c, one)
        if isinstance(r, dict) and ACT_REF.search(r["ref"]):
            r = "act"                    # a thing to do, not a reading: a remedy is shown only once it is weighed
        if isinstance(r, dict) and female:
            r = _for_her(r)
        if isinstance(r, str):
            NP[one or "chart"][r] += 1
        elif one:
            P[one].append(r)
        elif pl:
            combos.append(dict(r, planets=pl, kind="combination"))
        elif "lagna" in r["cause"]:
            lagna.append(r)
        else:
            NP["chart"]["other"] += 1
    if md:
        for i in S.fire(c, {}, ("period",)):
            pl = S.planets_behind(c, S._entries()[i]) & set(PLANETS)
            r = _row(i, c, sorted(pl)[0] if len(pl) == 1 else None)
            if isinstance(r, str):
                NP["chart"]["period_" + r] += 1
            else:
                period.append(dict(_for_her(r) if female else r, planets=sorted(pl)))
    out = {"version": VERSION, "planets": {}, "lagna": _dedupe(lagna), "combinations": _dedupe(combos), "period": _dedupe(period),
           "not_printed_chart": dict(NP["chart"])}
    for p in PLANETS:
        rows = _dedupe(P[p])
        out["planets"][p] = {"rows": rows, "agree": _together(rows), "not_printed": dict(NP[p]), "books": sorted({r["book"] for r in rows})}
    return out
