"""
PRASHNA (question chart): Prashna Tantra, Shatpanchasika, Prasna Marga, Tajika Neelakanthi, KP Reader 6.

The chart is cast for the moment and place the question is asked. Steps:
  1. classify the question (en / Hinglish / Hindi) into a type; health, death, pregnancy, fidelity and harm
     questions are NOT answered (flag "not_answered")
  2. the type fixes the house (and so the matter lord) and the rules from the books for that type
  3. every rule that fires adds or takes away a little and gives one plain line citing its rule id
     (rules/corpus/<book>.json); Tajika links (ithasala, ishrafa, kamboola, nakta, manau, radda) are
     judged between the lagna lord and the matter lord for every type
  4. a direction (lost item; or the side success comes from) and a tentative timing hint where the
     texts give one
Same moment, different question -> different house, matter lord and rule set, so a different answer.
KP horary by number (1-249) lives in kp.py. This is guidance for reflection, never a certainty.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime

from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD
from annual import _tajika_link, DEEPTAMSA, SPEED_RANK

# legacy keyword -> house map (kept for callers; the general type still uses it to pick a house)
QUESTION_HOUSE = {"marriage": 7, "relationship": 7, "job": 10, "career": 10, "promotion": 10, "money": 2, "gain": 11,
                  "business": 7, "property": 4, "house": 4, "vehicle": 4, "study": 4, "exam": 5, "child": 5,
                  "travel": 9, "abroad": 12, "court": 6, "debt": 6, "loan": 6, "lost item": 4, "partner": 7,
                  "love": 7, "boyfriend": 7, "girlfriend": 7, "friend": 11, "wish": 11, "brother": 3, "sister": 3,
                  "mother": 4, "father": 9, "promotion": 10}
BEN, MAL = {"Jupiter", "Venus", "Mercury", "Moon"}, {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
NINE = SEVEN + ["Rahu", "Ketu"]
KENDRA, TRIKONA, DUSTHANA = (1, 4, 7, 10), (1, 5, 9), (6, 8, 12)

MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}
SIRSHODAYA = {2, 4, 5, 6, 7, 10}          # Gemini, Leo, Virgo, Libra, Scorpio, Aquarius rise head first
PRISHTODAYA = {0, 1, 3, 8, 9}             # Aries, Taurus, Cancer, Sagittarius, Capricorn rise back first; Pisces both
# Prasna Marga 2.7-9 (prashna_marga_a_2_5): direction circle of the signs
SIGN_DIR = ["east", "east", "south-east", "south", "south", "south-west", "west", "west", "north-west",
            "north", "north", "north-east"]
# Prashna Tantra 1 (Querist) 11-17: planet directions (the Moon and nodes get none there)
PLANET_DIR = {"Sun": ("east", "prashna_tantra_1_11"), "Mars": ("south", "prashna_tantra_1_13"),
              "Mercury": ("north", "prashna_tantra_1_14"), "Jupiter": ("north-east", "prashna_tantra_1_15"),
              "Venus": ("south-east", "prashna_tantra_1_16"), "Saturn": ("west", "prashna_tantra_1_17")}
# Prashna Tantra 3 (Lost) 88-89: Moon in 1/10/7/4 -> E/S/W/N; between angles the point between them
MOON_DIR = {1: "east", 12: "south-east", 11: "south-east", 10: "south", 9: "south-west", 8: "south-west",
            7: "west", 6: "north-west", 5: "north-west", 4: "north", 3: "north-east", 2: "north-east"}
# Prashna Tantra 3 (Thief) 109-110, worded for a misplaced thing: spot shown by the planet in or ruling the 4th
SPOT = {"Saturn": "an unused, dusty or cluttered corner", "Moon": "near water (bathroom, tap, water pot)",
        "Jupiter": "near the puja place or a place of worship", "Mars": "near fire or heat (kitchen, stove)",
        "Sun": "where the head of the house usually sits", "Venus": "near a bed or in a bedroom",
        "Mercury": "near books, a desk, the dining area or where cash is kept"}
ELEMENT = {0: "fire", 1: "earth", 2: "air", 3: "water"}          # sign index % 4
ELEMENT_SPOT = {"earth": "low down, on or near the floor", "fire": "near heat or a light",
                "air": "up high or in an open, airy place", "water": "near water or a damp place"}
NATURE = lambda s: "movable" if s in MOVABLE else "fixed" if s in FIXED else "dual"
ORD = lambda n: f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"

# ---------------------------------------------------------------- question classifier
NOT_ANSWERED = [  # (category, pattern) - checked first; these are never answered from a question chart
    ("death", r"\bdeath\b|\bdie[sd]?\b|\bdying\b|\bdead\b|\balive\b|mrityu|\bmaut\b|mar ja|marega|marenge|marjayega|"
              r"zinda|jinda|jeevit|lifespan|longevity|kitni umr|kitni umar|मृत्यु|मौत|मरेगा|मर जा|जिंदा|ज़िंदा|आयु"),
    ("pregnancy", r"pregnan|conceiv|conception|garbh|\bbaby\b|santan|santaan|\bivf\b|miscarr|bachcha hoga|"
                  r"bacha hoga|child ?birth|delivery date|गर्भ|संतान|प्रेग्नेंट|बच्चा होगा"),
    ("fidelity", r"cheat|\baffair|faithful|fidelity|\bloyal|dhokha|dhoka|bewafa|extra.?marital|another (wo)?man|"
                 r"someone else|doosri aurat|dusri aurat|doosra aadmi|dusra aadmi|illicit|धोखा|बेवफा|दूसरी औरत"),
    ("health", r"health|\bsick|\bill\b|\billness|disease|bimar|beemar|tabiyat|tabiat|surgery|operation|hospital|"
               r"cancer|doctor|blood test|blood pressure|\bbp\b|sugar level|\bscan\b|dawai|ilaaj|ilaj|medicine|बीमार|स्वास्थ्य|सेहत|तबीयत|इलाज|ऑपरेशन"),
    ("harm", r"kidnap|abduct|murder|\bkill|accident|attack|\bhurt|injur|अपहरण|हत्या|दुर्घटना"),
]
PERSON_HARM = r"\bsafe\b|surakshit|theek (to|toh) hai|thik (to|toh) hai|kis haal|सुरक्षित|ठीक तो"
PERSON = (r"\b(son|daughter|husband|wife|brother|sister|father|mother|dad|mom|child|kid|friend|he|she|they|him|her|"
          r"person|boy|girl|beta|beti|bachcha|bacha|bhai|behen|bahan|pati|patni|papa|mummy|maa|dost|woh|wo)\b|"
          r"बेटा|बेटी|भाई|बहन|पति|पत्नी|पापा|माँ|दोस्त|बच्चा|वो")
RETURN = r"come back|coming back|\breturn|wapas|vapas|waapas|laut|lautega|lautegi|ghar aayega|ghar aayegi|वापस|लौट"
TRAVEL = (r"travel|trip|journey|abroad|foreign|overseas|visa|flight|videsh|vides|yatra|safar|tour|dubai|canada|usa|"
          r"america|uk\b|london|australia|out of (the )?(country|city|town)|gone to|went to|विदेश|यात्रा|सफर")
RELN = r"\bex\b|boyfriend|girlfriend|\bbf\b|\bgf\b|lover|crush|breakup|break up|patch ?up|premi|premika|प्रेमी"
TYPES = [  # (type, pattern) in order of precedence
    ("money_lent", r"\blent\b|\blend\b|udhaar|udhar|उधार|borrowed (money )?from me|money back|my money|paise wapas|"
                   r"paisa wapas|paise vapas|paisa vapas|paise lautay|rupees? back|loan (i )?gave|gave (a )?loan|"
                   r"payment (stuck|pending|back)|पैसे वापस|पैसा वापस"),
    ("missing_person", r"missing|laapata|lapata|ran away|run away|bhaag gay|bhag gay|ghar chhod|ghar chod|"
                       r"left home|kho gay|kho gai|gum ho|लापता|भाग गय|घर छोड़|खो गय|गुम"),
    ("traveller_return", RETURN),
    ("court_case", r"court|\bcase\b|lawsuit|litigation|legal|mukadma|mukadama|muqadma|kachehri|kachahri|adalat|"
                   r"judge|verdict|\bfir\b|bail|मुकदमा|अदालत|कोर्ट|केस"),
    ("exam", r"\bexam|pariksha|pareeksha|entrance|\bneet\b|\bjee\b|upsc|\bssc\b|board result|\bresult\b|"
             r"\bpass\b|clear the (test|paper)|\btest\b|परीक्षा|रिजल्ट"),
    ("job", r"\bjob|naukri|naukari|career|promotion|interview|offer letter|appointment|transfer|salary|hike|"
            r"employ|sarkari|government post|नौकरी|करियर|प्रमोशन|तबादला"),
    ("lost_item", r"\blost\b|\blose\b|misplac|can'?t find|cannot find|kho |kho$|khoya|khoyi|gum |chori|chura|stolen|"
                  r"nahi mil raha|nahin mil raha|nahi mil rahi|नहीं मिल रहा|खोया|खो |चोरी|गुम "),
    ("marriage", r"marr|shaadi|shadi|vivah|wedding|rishta|rishtaa|proposal|\bmatch\b|शादी|विवाह|रिश्ता"),
    ("property", r"property|\bflat\b|apartment|\bland\b|\bplot\b|zameen|zamin|jameen|makaan|makan|real estate|"
                 r"buy (a |the )?house|new house|ghar kharid|ghar lena|vehicle|\bcar\b|bike|ज़मीन|जमीन|मकान|प्लॉट|घर खरीद|गाड़ी"),
    ("business_deal", r"\bdeal\b|business|contract|partnership|vyapar|vyapaar|dhandha|dhanda|tender|client|"
                      r"\bsale\b|\bsell\b|investment|invest|व्यापार|बिज़नेस|बिजनेस|धंधा|सौदा|sauda"),
    ("travel", TRAVEL),
]
OBJECT = r"phone|mobile|wallet|purse|ring|chain|key|keys|bag|watch|laptop|gold|jewel|document|paper|file|card|cash|" \
         r"paise|paisa|money|cheez|saman|samaan|अंगूठी|फोन|पर्स|चाबी|सामान"
TYPE_HOUSE = {"lost_item": 4, "missing_person": 7, "traveller_return": 7, "job": 10, "marriage": 7, "travel": 9,
              "court_case": 6, "money_lent": 2, "exam": 5, "property": 4, "business_deal": 7}
TYPE_HOUSE_RULE = {"lost_item": "prashna_tantra_3_89", "missing_person": "shatpanchasika_1_2",
                   "traveller_return": "shatpanchasika_1_2", "job": "prashna_tantra_1_28", "marriage": "prashna_tantra_1_25",
                   "travel": "prashna_tantra_1_27", "court_case": "prashna_tantra_1_24", "money_lent": "kp_reader_6_h6_2",
                   "exam": "prashna_tantra_1_23", "property": "prashna_tantra_1_22", "business_deal": "prashna_tantra_1_25"}


def classify(question: str) -> dict:
    """-> {"type", "house", "not_answered": category or None}"""
    q = " " + question.lower().strip() + " "
    for cat, pat in NOT_ANSWERED:
        if re.search(pat, q):
            return {"type": "not_answered", "category": cat, "house": None}
    has = lambda p: re.search(p, q) is not None
    t = None
    for name, pat in TYPES:
        if not has(pat):
            continue
        if name == "missing_person" and not has(PERSON):
            continue                                    # "kho gaya phone": an item, not a person
        if name == "missing_person" and has(OBJECT) and not has(r"\b(son|daughter|beta|beti|bachcha|husband|wife|pati|patni)\b|बेटा|बेटी"):
            continue
        if name == "traveller_return":
            if has(RELN):                               # "will my ex come back": a relationship question
                t = "general"; break
            if not (has(PERSON) or has(TRAVEL)) or has(r"\b(i|me|main|mai)\b.*\b(return|wapas|laut)"):
                continue
        if name == "exam" and has(r"\bjob|naukri|interview"):
            continue
        t = name
        break
    t = t or "general"
    if t in ("missing_person", "traveller_return") and has(PERSON_HARM):
        return {"type": "not_answered", "category": "harm", "house": None}
    if t == "general":
        house = next((h for k, h in QUESTION_HOUSE.items() if k in q), 1)
        if has(RELN):
            house = 7
    else:
        house = TYPE_HOUSE[t]
    return {"type": t, "house": house, "category": None}


# ---------------------------------------------------------------- chart context
class Ctx:
    def __init__(self, v, house):
        self.v = v
        self.asc = SIGNS.index(v["lagna"]["sign"])
        self.lag_deg = v["lagna"]["longitude"] % 30
        self.nav_lagna = SIGNS.index(v["lagna"]["navamsa"])
        self.P = {p["name"]: p for p in v["planets"]}
        self.TP = {n: p for n, p in self.P.items() if n in DEEPTAMSA}
        self.sign = {n: SIGNS.index(p["sign"]) for n, p in self.P.items()}
        self.hof = {n: (s - self.asc) % 12 + 1 for n, s in self.sign.items()}
        self.house = house
        self.L = lambda h: SIGN_LORD[(self.asc + h - 1) % 12]
        self.l1, self.lh = self.L(1), self.L(house)
        el = (self.P["Moon"]["longitude"] - self.P["Sun"]["longitude"]) % 360
        self.waxing, self.full_moon = el < 180, abs(el - 180) <= 12
        self.ben = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if self.waxing else set())
        self.mal = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"} | (set() if self.waxing else {"Moon"})

    def in_h(self, h, group=NINE):
        return [n for n in group if self.hof.get(n) == h]

    def aspects(self, p, h):
        """Parashari sign aspect of planet p on house h (7th for all; Mars 4/8, Jupiter 5/9, Saturn 3/10)."""
        d = (h - self.hof[p]) % 12 + 1
        return d == 7 or (p == "Mars" and d in (4, 8)) or (p == "Jupiter" and d in (5, 9)) or (p == "Saturn" and d in (3, 10))

    def on(self, h, group):
        """planets of group in or aspecting house h"""
        return [n for n in group if self.hof.get(n) == h or self.aspects(n, h)]

    def link(self, a, b):
        if a == b or a not in self.TP or b not in self.TP:
            return None
        return _tajika_link(self.TP, a, b)

    def applying(self, a, b):
        k = self.link(a, b)
        return bool(k and k["applying"])

    def dig(self, p):
        return self.P[p].get("dignity") or ""

    def strong(self, p):
        return (self.dig(p) in ("exalted", "own", "moolatrikona_sign") or self.hof[p] in KENDRA) and not self.weak(p)

    def weak(self, p):
        return self.dig(p) == "debilitated" or bool(self.P[p].get("combust")) or self.hof[p] in DUSTHANA

    def power(self, p):
        s = {"exalted": 4, "moolatrikona_sign": 3, "own": 3}.get(self.dig(p), 0)
        s += 2 if self.hof[p] in KENDRA else 1 if self.hof[p] in (5, 9) else 0
        s -= 3 if self.dig(p) == "debilitated" else 0
        s -= 2 if self.P[p].get("combust") else 0
        s -= 1 if self.hof[p] in DUSTHANA else 0
        return s

    def tajika_sign_aspect(self, a_house, b_house):
        return ((b_house - a_house) % 12 + 1) in (1, 3, 4, 5, 7, 9, 10, 11)


# ---------------------------------------------------------------- rules
# each rule: (rule_id, fn(ctx) -> None | (delta, plain line))
def _r_link(c):
    if c.l1 == c.lh:
        return None
    k = c.link(c.l1, c.lh)
    if k and k["applying"]:
        how = "easily (friendly aspect)" if k["kind"] == "friendly" else "with some struggle (hostile aspect)"
        return (1.5 if k["kind"] == "friendly" else 0.8), f"{c.l1} (you) and {c.lh} (the matter) are coming together, {how}"
    return None


def _r_own(c):
    if c.l1 == c.lh:
        return 1, f"the lagna lord also rules the {ORD(c.house)} house: the matter is largely in your own hands"


def _r_ishrafa(c):
    k = c.link(c.l1, c.lh)
    if k and not k["applying"]:
        return -0.5, f"{c.l1} and {c.lh} are separating: the main chance may already have passed"


def _r_kamboola(c):
    k = c.link(c.l1, c.lh)
    if k and k["applying"] and "Moon" not in (c.l1, c.lh) and (c.applying("Moon", c.l1) or c.applying("Moon", c.lh)):
        return 0.7, "the Moon joins the coming-together of the two lords (Kamboola): strong support"


def _r_moon_matter(c):
    if c.lh != "Moon" and c.applying("Moon", c.lh) and not c.link(c.l1, c.lh):
        return 0.7, f"the Moon moves towards {c.lh}, the matter's lord: helpful"


def _r_nakta(c):
    if c.l1 == c.lh or c.link(c.l1, c.lh) or c.l1 not in c.TP or c.lh not in c.TP:
        return None
    for x in c.TP:
        if x in (c.l1, c.lh) or SPEED_RANK.index(x) > min(SPEED_RANK.index(c.l1), SPEED_RANK.index(c.lh)):
            continue
        a, b = c.link(x, c.l1), c.link(x, c.lh)
        if a and b and (a["applying"] or b["applying"]):
            return 0.8, f"{x} links {c.l1} and {c.lh} (Nakta): it can happen through another person's help"


def _r_radda(c):
    k = c.link(c.l1, c.lh)
    if k and k["applying"]:
        bad = [p for p in (c.l1, c.lh) if c.dig(p) == "debilitated" or c.P[p].get("combust") or c.P[p].get("retrograde")]
        if bad:
            return -0.8, f"{', '.join(bad)} is weak (combust, debilitated or retrograde): the link may not carry through (Radda)"


def _r_manau(c):
    k = c.link(c.l1, c.lh)
    if not (k and k["applying"]):
        return None
    for m in ("Mars", "Saturn"):
        if m in (c.l1, c.lh):
            continue
        j = c.link(k["fast"], m)
        if j and j["kind"] == "hostile":
            return -0.7, f"{m} cuts across {k['fast']} with a hard aspect (Manau): an obstruction or third party in the way"


def _r_hidden(c):
    if c.hof[c.lh] in (6, 8):
        return -1, f"the matter's lord {c.lh} sits in the {ORD(c.hof[c.lh])} house: obstacles"


def _r_l1_hidden(c):
    h = c.hof[c.l1]
    if h in (6, 8, 12) and c.l1 != c.lh:
        return -0.6, {6: "you may be your own obstacle", 8: "a heavy, worried phase for you",
                      12: "effort and money drain away"}[h] + f" ({c.l1}, your lord, in the {ORD(h)})"


def _r_house_influence(c):
    lord_on = c.lh in c.on(c.house, [c.lh])
    b, m = c.on(c.house, c.ben), c.on(c.house, c.mal)
    if (lord_on or b) and not m:
        return 0.5, f"the {ORD(c.house)} house gets its own lord's or benefics' support: it can prosper"
    if m and not (lord_on or b):
        return -0.5, f"the {ORD(c.house)} house is under malefic influence ({', '.join(m)}): it weakens"


def _r_rising(c):
    b_in = c.in_h(1, c.ben)
    m_in = c.in_h(1, c.mal)
    if b_in or (c.asc in SIRSHODAYA and not m_in):
        return 0.5, "a head-first rising sign or a benefic in the lagna: the aim tends to succeed"
    if c.asc in PRISHTODAYA and m_in:
        return -0.5, "a back-first rising sign with a malefic in the lagna: the aim meets failure or delay"
    if c.asc == 11:
        return 0.2, "Pisces rising (both ways): success after setbacks"


def _r_lagna_moon_aspects(c):
    b = set(c.on(1, c.ben)) | {p for p in c.ben if p != "Moon" and (c.hof[p] == c.hof["Moon"] or c.aspects(p, c.hof["Moon"]))}
    m = set(c.on(1, c.mal)) | {p for p in c.mal if p != "Moon" and (c.hof[p] == c.hof["Moon"] or c.aspects(p, c.hof["Moon"]))}
    if len(b) > len(m):
        return 0.3, "benefics look at the lagna or the Moon: support"
    if len(m) > len(b):
        return -0.3, "malefics look at the lagna or the Moon: resistance"


def _r_quick(c):
    if c.lh != c.l1 and c.hof[c.lh] == 1:
        return 0.5, f"the matter's lord {c.lh} is in the lagna: it can come quickly"


def _r_no_aspect(c):
    if c.lh == c.l1:
        return None
    if not (c.tajika_sign_aspect(c.hof[c.lh], 1) or c.tajika_sign_aspect(c.hof[c.lh], c.hof[c.l1])):
        return -0.5, f"{c.lh} does not look at the lagna or its lord: the aim is hard to meet"


GENERIC = [("tajika_neelakanthi_2_22", _r_link), ("prashna_tantra_2_7", _r_own),
           ("tajika_neelakanthi_2_26", _r_ishrafa), ("tajika_neelakanthi_2_32", _r_kamboola),
           ("prashna_tantra_2_6", _r_moon_matter), ("tajika_neelakanthi_2_28", _r_nakta),
           ("tajika_neelakanthi_2_41", _r_radda), ("tajika_neelakanthi_2_30", _r_manau),
           ("prashna_tantra_2_22", _r_hidden), ("prashna_tantra_4_8", _r_l1_hidden),
           ("shatpanchasika_1_4", _r_house_influence), ("shatpanchasika_1_5", _r_rising),
           ("shatpanchasika_2_3", _r_lagna_moon_aspects), ("prashna_tantra_2_6", _r_quick),
           ("prashna_tantra_2_7", _r_no_aspect)]


def _f(cond, delta, text):
    return (delta, text) if cond else None


# ---- lost item (house 4: the property; lagna and Moon the owner) -- thief wording is never used
def _li_recover(c):
    if c.hof["Moon"] == 1 and c.full_moon and (c.aspects("Jupiter", 1) or c.aspects("Venus", 1) or c.hof["Jupiter"] == 1 or c.hof["Venus"] == 1):
        return 1.5, "a full Moon in the lagna with Jupiter or Venus looking: the thing is soon found"
    if c.asc in SIRSHODAYA and c.in_h(1, c.ben) and c.on(1, c.ben):
        return 1.2, "a head-first rising sign holding benefics: it is soon recovered"
    st = [p for p in c.in_h(11, ["Jupiter", "Venus", "Mercury"]) if not c.weak(p)]
    if st:
        return 1.2, f"a strong benefic ({st[0]}) in the 11th: it is soon recovered"


def _li_moon(c):
    if c.hof["Moon"] in (1, 10) and any(c.applying("Moon", b) for b in ("Jupiter", "Venus", "Mercury")):
        return 1, "the Moon in the lagna or 10th moves towards a benefic: you get it back"


def _li_place(c):
    l4 = c.L(4)
    if c.hof[l4] == 1 or (c.hof["Moon"] == 1 and l4 != "Moon" and c.aspects(l4, 1)):
        return 1, "the 4th lord on the lagna: it is in the place you expect it to be"


def _li_sign(c):
    n, second = NATURE(c.asc), c.lag_deg >= 15
    if n == "fixed" or (n == "dual" and not second):
        return -0.7, f"a {'fixed' if n == 'fixed' else 'dual (first half)'} rising sign: hard to get back quickly"
    return 0.5, f"a {'movable' if n == 'movable' else 'dual (second half)'} rising sign: things move, it can turn up"


def _li_lagna_nature(c):
    mal_l = c.l1 in {"Sun", "Mars", "Saturn"} or bool(c.in_h(1, c.mal)) or bool([p for p in c.mal if c.aspects(p, 1)])
    ben_asp = bool(c.on(1, c.ben))
    if mal_l and not ben_asp:
        return -1, "the lagna is under malefics only: it may not come back"
    if mal_l and ben_asp:
        return 0.2, "malefics on the lagna but a benefic looks too: partly, later, or a replacement"
    if not mal_l and ben_asp:
        return 1, "the lagna is fully benefic: all of it can be recovered"
    return None


def _li_exchange(c):
    l7 = c.L(7)
    if c.l1 != l7 and ((c.hof[c.l1] == 7 and c.hof[l7] == 1) or (c.hof[c.l1] == 7 and c.applying(c.l1, l7))):
        return 1, "the lords of the 1st and 7th exchange or meet in the 7th: what was lost comes back to you"


def _li_second(c):
    l2 = c.L(2)
    if c.hof[l2] in (2, 4):
        return 0.5, f"the 2nd lord {l2} in the {ORD(c.hof[l2])}: valuables stay within reach"
    if c.in_h(4, c.mal):
        return -0.5, "malefics in the 4th: hard to reach"


def _li_mars(c):
    if c.hof["Mars"] in (7, 8):
        return -0.7, "Mars in the 7th or 8th: it is with someone else and hard to get back"
    if "Moon" in (c.L(7), c.L(8), c.L(10)) or "Jupiter" in (c.L(7), c.L(8), c.L(10)):
        return 0.5, "the Moon or Jupiter rules the 7th, 8th or 10th: it can be secured"


def _li_dropped(c):
    l7 = c.L(7)
    if c.hof[c.l1] == 7 or c.hof[l7] == 1 or c.applying(c.l1, l7):
        return 0.3, "lagna lord and 7th lord linked: it lies about where it was dropped"


LOST = [("shatpanchasika_6_3", _li_recover), ("prashna_tantra_3_83", _li_moon), ("prashna_tantra_3_75", _li_place),
        ("prashna_tantra_3_17", _li_sign), ("prashna_marga_b_29_49", _li_lagna_nature),
        ("prashna_tantra_3_78", _li_exchange), ("prashna_tantra_3_76", _li_second), ("prashna_tantra_3_77", _li_mars),
        ("prashna_tantra_3_86", _li_dropped)]


# ---- return of a traveller / missing person (house 7: return) -- no harm wording anywhere
def _tr_jv23(c):
    if c.in_h(2, ["Jupiter", "Venus"]) or c.in_h(3, ["Jupiter", "Venus"]):
        return 1.5, "Jupiter or Venus in the 2nd or 3rd: the person comes back soon"
    if c.in_h(4, ["Jupiter", "Venus"]):
        return 1, "Jupiter or Venus in the 4th: back soon after the work there is done"


def _tr_235(c):
    b = [p for p in c.ben if c.hof[p] in (2, 3, 5)]
    if len(b) >= 2:
        return 1, f"benefics ({', '.join(b)}) in the 2nd, 3rd or 5th: the person far away returns"


def _tr_67jup(c):
    if (c.in_h(6, SEVEN) or c.in_h(7, SEVEN)) and c.hof["Jupiter"] in KENDRA:
        return 1, "a planet in the 6th or 7th with Jupiter in an angle: the person returns soon"
    if c.hof["Mercury"] in (5, 9) or c.hof["Venus"] in (5, 9):
        return 0.7, "Mercury or Venus in a trine: return is shown"


def _tr_moon8(c):
    if c.hof["Moon"] == 8 and not [p for p in c.mal if p != "Moon" and c.hof[p] in KENDRA]:
        return 1, "the Moon in the 8th with no malefic in the angles: the person comes home"


def _tr_l1_app(c):
    if any(c.applying(c.l1, x) for x in c.in_h(1, SEVEN) + c.in_h(10, SEVEN)):
        return 1, "your lord moves towards a planet in the lagna or 10th: a good return"
    if c.hof[c.l1] in (4, 7) or c.applying(c.l1, c.L(7)):
        return 0.3, "your lord in the 4th/7th or moving to the 7th lord: return, but with effort"


def _tr_on_way(c):
    if c.hof[c.l1] in (3, 9) and any(c.applying(c.l1, x) for x in c.in_h(1, SEVEN)):
        return 1.2, "your lord in the 3rd/9th moves towards a planet in the lagna: already on the way back"


def _tr_on_way2(c):
    if c.hof[c.l1] in (2, 8) and any(c.applying(c.l1, x) for x in c.in_h(10, SEVEN)):
        return 1, "your lord in the 2nd/8th moves towards a planet in the 10th: on the way back"


def _tr_moon12(c):
    if c.hof[c.l1] == 12 and c.applying("Moon", c.l1):
        return 1, "the Moon moves to your lord in the 12th: an early return"
    b = [p for p in c.ben if c.hof[p] in (2, 3, 5, 6) and p != "Moon"]
    if b:
        return 0.6, f"benefics ({', '.join(b)}) in the 2nd/3rd from the lagna or the 4th: return soon"


def _tr_moon4(c):
    if (c.asc in MOVABLE or c.nav_lagna in MOVABLE) and c.hof["Moon"] == 4:
        return 1, "a movable rising sign with the Moon in the 4th: returns after finishing the work"


def _tr_fixed(c):
    n = NATURE(c.asc)
    if n == "fixed" or (n == "dual" and c.lag_deg < 15):
        return -0.7, "a fixed rising sign: the person stays where they are for now"
    return 0.4, "a movable rising sign: movement, the person is not staying put"


def _tr_moon7(c):
    if c.hof["Moon"] == 7:
        return 1, "the Moon in the 7th: the person is on the way home"


def _tr_4_11(c):
    g = ["Venus", "Sun", "Jupiter", "Mercury"]
    if c.in_h(4, g) or c.in_h(11, g):
        return 0.7, "Venus, Sun, Jupiter or Mercury in the 4th or 11th: return soon"
    if c.in_h(12, g):
        return -0.7, "these planets in the 12th: no return shown yet"


def _tr_10ret(c):
    l10 = c.L(10)
    if c.hof[l10] == 9 and c.P[l10].get("retrograde"):
        return 1, f"the 10th lord {l10} retrograde in the 9th: the person returns"
    if c.hof[c.l1] == 6:
        return 0.5, "your lord in the 6th: still on the way"


def _tr_no(c):
    if c.hof[c.l1] in (11, 12) or [p for p in c.mal if p != "Moon" and c.hof[p] in KENDRA]:
        return -0.7, "your lord in the 11th/12th or malefics in the angles: no return shown yet"


def _tr_yes(c):
    if c.dig(c.l1) in ("exalted", "moolatrikona_sign") or [p for p in c.in_h(7, ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]) if c.P[p].get("retrograde")]:
        return 1, "your lord exalted, or a retrograde planet in the 7th: the person returns"
    if c.P[c.l1].get("retrograde") and c.hof["Jupiter"] in KENDRA:
        return 1, "your lord retrograde with Jupiter in an angle: the person returns"


def _tr_left7(c):
    in8 = sorted(c.in_h(8, ["Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Sun"]), key=lambda p: c.P[p]["longitude"] % 30)
    if in8:
        p = in8[0]
        if c.P[p].get("retrograde"):
            return -0.7, f"{p}, just past the 7th, is retrograde: return is not shown yet"
        return 0.7, f"{p}, just past the 7th, moves direct: the person returns"


def _tr_moved(c):
    if c.in_h(3, c.mal) and not c.on(3, c.ben):
        return 0, "malefics in the 3rd: the person has been moving from place to place"


TRAVELLER = [("shatpanchasika_3_5", _tr_jv23), ("shatpanchasika_5_1", _tr_235), ("shatpanchasika_5_2", _tr_67jup),
             ("shatpanchasika_5_3", _tr_moon8), ("prashna_tantra_3_1", _tr_l1_app), ("prashna_tantra_3_2", _tr_on_way),
             ("prashna_tantra_3_3", _tr_on_way2), ("prashna_tantra_3_5", _tr_moon12), ("prashna_tantra_3_14", _tr_moon4),
             ("prashna_tantra_3_17", _tr_fixed), ("prashna_tantra_3_20", _tr_moon7), ("prashna_tantra_3_21", _tr_4_11),
             ("prashna_marga_b_27_39", _tr_10ret), ("prashna_marga_b_27_40", _tr_no), ("prashna_marga_b_27_41", _tr_yes),
             ("shatpanchasika_7_10", _tr_left7), ("prashna_tantra_3_8", _tr_moved)]


def _mp_far(c):
    if c.in_h(3, c.mal) or c.in_h(6, c.mal) or c.in_h(11, c.mal):
        if [p for p in c.ben if c.hof[p] in KENDRA]:
            return 1, "malefics in the 3rd/6th/11th with benefics in the angles: the person returns, however far"


MISSING = TRAVELLER + [("prashna_tantra_3_9", _mp_far)]


# ---- job (10th)
def _jb_present(c):
    if c.hof[c.l1] in KENDRA and c.dig(c.l1) in ("exalted", "own", "moolatrikona_sign") and c.applying(c.l1, "Moon"):
        return 1.2, "your lord strong in an angle moves to the Moon: the present job improves"


def _jb_new(c):
    l7 = c.L(7)
    if c.hof[l7] in KENDRA and c.dig(l7) in ("exalted", "own", "moolatrikona_sign") and c.applying(l7, "Moon"):
        return 1, f"the 7th lord {l7} strong in an angle moves to the Moon: a new employer brings benefit"


def _jb_change(c):
    if c.hof[c.l1] in KENDRA and (c.applying(c.l1, c.L(6)) or c.applying(c.l1, c.L(12))):
        return 1, "your lord in an angle moves to the 6th or 12th lord: benefit from a change of employer"
    if c.hof[c.l1] in KENDRA:
        return 0, "your lord sits in an angle without moving to the 6th/12th lord: no change of employer for now"


def _jb_exchange(c):
    l10 = c.L(10)
    if c.l1 != l10 and c.hof[c.l1] == 10 and c.hof[l10] == 1:
        return 1.2, "the lords of the 1st and 10th exchange houses: the post comes without much effort"
    if c.hof[l10] == 1 and any(c.applying(l10, b) for b in c.ben):
        return 1, f"the 10th lord {l10} in the lagna moves to a benefic: the post comes"


def _jb_kamboola(c):
    if c.applying(c.l1, c.L(10)) and c.hof["Moon"] in KENDRA:
        return 0.8, "the lords of the 1st and 10th meet with the Moon in an angle: a good position"


def _jb_post(c):
    b = c.in_h(10, c.ben) + c.in_h(7, c.ben)
    if b:
        return 0.7, f"benefics ({', '.join(b)}) in the 10th or 7th: a post or position"
    if c.in_h(11, c.mal) and c.in_h(12, c.mal):
        return -0.3, "malefics in the 11th and 12th: little gain"


def _jb_moon(c):
    if c.hof["Moon"] == 10:
        return 0.5, "the Moon in the 10th: auspicious for work"
    if c.hof["Moon"] == 1:
        return -0.3, "the Moon in the lagna: not helpful for this"


def _jb_10mal(c):
    m = [p for p in c.in_h(10, c.mal)]
    if m:
        return -0.5, f"malefics ({', '.join(m)}) in the 10th: breaks or friction at work"


def _jb_kind(c):
    if (c.on(1, c.ben) or c.on(7, c.ben)) and not [p for p in c.mal if c.hof[p] in (1, 7) and c.strong(p)]:
        return 0.3, "benefics on the lagna/7th: the employer treats you well"


JOB = [("prashna_tantra_3_72", _jb_present), ("prashna_tantra_3_73", _jb_new), ("prashna_tantra_3_71", _jb_change),
       ("prashna_tantra_2_98", _jb_exchange), ("prashna_tantra_2_100", _jb_kamboola), ("shatpanchasika_4_3", _jb_post),
       ("shatpanchasika_4_4", _jb_moon), ("prashna_marga_a_14_48", _jb_10mal), ("prashna_tantra_3_70", _jb_kind)]


# ---- marriage (7th), yes/no only
def _mr_7app(c):
    l7 = c.L(7)
    if l7 != c.l1 and (c.applying(l7, c.l1) or c.applying(l7, "Moon")):
        return 1.5, f"the 7th lord {l7} moves to your lord or the Moon: the match comes without much searching"
    if c.hof[c.l1] == 7 or c.hof["Moon"] == 7:
        return 0.8, "your lord or the Moon in the 7th: marriage with effort"


def _mr_8th(c):
    l8 = c.L(8)
    if l8 in {"Sun", "Mars", "Saturn"} and c.weak(l8):
        return -0.5, f"a weak malefic 8th lord ({l8}): obstacles"


def _mr_exchange(c):
    l7 = c.L(7)
    pairs = [(c.l1, l7), (c.l1, "Venus")]
    for a, b in pairs:
        if a == b:
            continue
        if (SIGN_LORD[c.sign[a]] == b and SIGN_LORD[c.sign[b]] == a) or (c.aspects(a, c.hof[b]) and c.aspects(b, c.hof[a])):
            return 1.2, f"{a} and {b} exchange signs or look at each other: marriage takes place"


def _mr_moon(c):
    h = c.hof["Moon"]
    afflicted = [p for p in c.mal if p != "Moon" and (c.hof[p] == h or c.aspects(p, h))]
    if h % 2 == 0 and afflicted and not c.waxing:
        return -1.2, "an afflicted Moon in an even house in the waning half: marriage is not shown now"
    if h == 8:
        return -0.7, "the Moon in the 8th: an obstacle"


def _mr_8mal(c):
    m = [p for p in c.in_h(8, c.mal) if c.dig(p) == "debilitated" and [q for q in c.mal if q != p and c.aspects(q, 8)]]
    if m:
        return -1, "a debilitated malefic in the 8th under malefic aspect: the match may fall through"


def _mr_6mal(c):
    if c.in_h(6, [p for p in c.mal if p != "Moon"]):
        return -0.7, "malefics in the 6th: talks may stall over disagreements"


def _mr_jup(c):
    if c.hof["Moon"] in (3, 5, 6, 7, 11) and (c.aspects("Jupiter", c.hof["Moon"]) or c.hof["Jupiter"] == c.hof["Moon"]):
        return 1, "the Moon in the 3rd/5th/6th/7th/11th with Jupiter looking: the marriage takes place"
    if [p for p in ("Jupiter", "Venus", "Mercury") if c.hof[p] in KENDRA + TRIKONA]:
        return 0.5, "benefics hold angles or trines: favourable"


def _mr_sat(c):
    return (0.5, "Saturn in an even house: the match is gained") if c.hof["Saturn"] % 2 == 0 else \
        (-0.5, "Saturn in an odd house: the match is not easily gained")


def _mr_7ben(c):
    b = c.in_h(7, c.ben)
    if b:
        return 0.7, f"benefics ({', '.join(b)}) in the 7th: good for marriage"


MARRIAGE = [("prashna_tantra_2_56", _mr_7app), ("prashna_tantra_2_57", _mr_8th), ("prashna_marga_b_17_16", _mr_exchange),
            ("prashna_marga_b_17_14", _mr_moon), ("prashna_marga_b_17_17", _mr_8mal), ("prashna_marga_b_17_18", _mr_6mal),
            ("shatpanchasika_7_3", _mr_jup), ("shatpanchasika_7_2", _mr_sat), ("prashna_marga_b_17_5", _mr_7ben)]


# ---- travel (9th)
def _tv_app(c):
    l9 = c.L(9)
    if l9 != c.l1 and (c.hof[c.l1] in KENDRA and c.applying(c.l1, l9) or c.hof[l9] in KENDRA and c.applying(l9, c.l1)):
        return 1.5, f"your lord and the 9th lord {l9} meet from an angle: the journey happens"


def _tv_no(c):
    l9 = c.L(9)
    if l9 != c.l1 and c.hof[l9] == 1 and c.applying(l9, c.l1):
        return -1, "the 9th lord comes to you in the lagna: the journey may not happen"


def _tv_3rd(c):
    if c.hof[c.l1] in KENDRA and any(c.applying(c.l1, x) for x in c.in_h(3, SEVEN)) and not [p for p in c.mal if c.aspects(p, c.hof[c.l1])]:
        return 1, "your lord in an angle moves to a planet in the 3rd: the journey happens"
    if len([p for p in c.mal if p != "Moon" and c.hof[p] in KENDRA]) >= 2:
        return -1, "malefics in the angles: the trip is held up"


def _tv_aim(c):
    if c.in_h(7, c.mal):
        return -0.7, "malefics in the 7th: the trip's purpose may not be met"
    if c.in_h(10, c.mal):
        return -0.5, "malefics in the 10th: hold-ups from officials or elders"


def _tv_ben(c):
    if any(c.in_h(h, c.ben) for h in (10, 7, 4)):
        return 0.5, "benefics in the 10th/7th/4th: a successful, satisfying trip"


def _tv_rising(c):
    if c.asc in MOVABLE and c.in_h(1, c.ben):
        return 0.7, "a movable rising sign holding a benefic: good for setting out"
    if c.asc in MOVABLE and c.in_h(1, c.mal):
        return -0.7, "a movable rising sign holding a malefic: setting out now is not good"
    if c.asc in FIXED and c.in_h(1, c.mal):
        return 0.3, "a fixed rising sign: turns out favourable"


TRAVEL = [("prashna_tantra_2_85", _tv_app), ("prashna_tantra_2_86", _tv_no), ("prashna_tantra_2_87", _tv_3rd),
          ("prashna_tantra_2_88", _tv_aim), ("prashna_tantra_2_92", _tv_ben), ("shatpanchasika_2_6", _tv_rising)]


# ---- court case (6th; lagna you, 7th the other side)
def _ct_lagna(c):
    if c.dig(c.l1) == "debilitated" or c.P[c.l1].get("combust"):
        return -1, f"your lord {c.l1} is weak (combust or debilitated): a win is hard"
    if c.in_h(1, [p for p in c.mal if p != "Moon"]):
        return 1, "malefics in the lagna: you have the upper hand in the dispute"


def _ct_both(c):
    m1, m7 = c.in_h(1, c.mal), c.in_h(7, c.mal)
    if m1 and m7:
        l7 = c.L(7)
        side = "you" if c.power(c.l1) >= c.power(l7) else "the other side"
        return (0.5 if side == "you" else -0.5), f"malefics in the 1st and 7th: no quick settlement; the stronger side ({side}) prevails in time"


def _ct_settle(c):
    l5 = c.L(5)
    if c.hof[c.l1] in KENDRA and c.hof[l5] in KENDRA and (c.on(c.hof[c.l1], c.ben) or c.on(c.hof[l5], c.ben)):
        return 0.5, "lords of the 1st and 5th in angles with benefics: an agreement or settlement is possible"


def _ct_6_12(c):
    l6, l12 = c.L(6), c.L(12)
    s6, s12 = c.strong(l6), c.strong(l12)
    if s12 and not s6:
        return 0.7, f"the 12th lord {l12} is strong: your side is the stronger"
    if s6 and not s12:
        return -0.7, f"the 6th lord {l6} is strong: the other side is powerful"


COURT = [("prashna_tantra_3_149", _ct_lagna), ("prashna_tantra_3_151", _ct_both), ("prashna_tantra_3_152", _ct_settle),
         ("prashna_tantra_2_114", _ct_6_12)]


# ---- money lent (2nd your money; 7th the other party; 8th their money)
def _ml_2nd(c):
    l2 = c.L(2)
    if c.hof[l2] in (7, 8):
        return -1, f"the 2nd lord {l2} in the {ORD(c.hof[l2])}: the money stays with them for now"
    if c.applying(l2, c.L(9)) or c.applying(c.L(9), l2):
        return 1, "the 2nd and 9th lords meet: the money comes back"


def _ml_exch(c):
    l7 = c.L(7)
    if c.l1 != l7 and ((c.hof[c.l1] == 7 and c.hof[l7] == 1) or (c.hof[c.l1] == 7 and c.applying(c.l1, l7)) or (c.hof[l7] == 7 and c.applying(l7, c.l1))):
        return 1, "the lords of the 1st and 7th exchange or meet in the 7th: the money comes back"


def _ml_8l(c):
    if c.hof[c.L(8)] == 1:
        return 1, f"the 8th lord (the other side's money) is in your lagna: they return it themselves"


def _ml_secure(c):
    if c.hof["Mars"] in (7, 8):
        return -0.7, "Mars in the 7th/8th: the other side holds on to it"
    if "Moon" in (c.L(7), c.L(8), c.L(10)) or "Jupiter" in (c.L(7), c.L(8), c.L(10)):
        return 0.5, "the Moon or Jupiter rules the 7th, 8th or 10th: it can be secured"


def _ml_news(c):
    l2 = c.L(2)
    if l2 != c.l1 and not c.link(c.l1, l2) and not c.tajika_sign_aspect(c.hof[c.l1], c.hof[l2]):
        return -0.5, "your lord and the 2nd lord do not connect: news of it, but no return yet"


def _ml_gain(c):
    l2 = c.L(2)
    if l2 != c.l1 and (c.applying(l2, c.l1) or c.applying(l2, "Moon")):
        return 1, f"the 2nd lord {l2} moves to your lord or the Moon: money comes in"
    if c.on(2, c.ben):
        return 0.5, "benefics on the 2nd: money comes in"


def _ml_now(c):
    l2 = c.L(2)
    places = (2,) + KENDRA + (5, 9)
    if c.hof[l2] in places and c.hof[c.l1] in places and c.hof["Moon"] in places and \
            (c.link("Moon", c.l1) or c.link("Moon", l2)) and (c.link(c.l1, l2) or c.l1 == l2):
        return 1, "Moon, your lord and the 2nd lord linked in good houses: money comes quickly"


def _ml_4(c):
    l2 = c.L(2)
    if c.hof[l2] in (2, 4):
        return 0.5, f"the 2nd lord in the {ORD(c.hof[l2])}: the money is within reach"
    if c.in_h(4, c.mal):
        return -0.5, "malefics in the 4th: hard to reach"


MONEY_LENT = [("prashna_tantra_3_94", _ml_2nd), ("prashna_tantra_3_78", _ml_exch), ("prashna_tantra_3_90", _ml_8l),
              ("prashna_tantra_3_77", _ml_secure), ("prashna_tantra_3_95", _ml_news), ("prashna_tantra_2_13", _ml_gain),
              ("prashna_tantra_2_16", _ml_now), ("prashna_tantra_3_76", _ml_4)]


# ---- exam (5th, learning)
def _ex_aim(c):
    if c.applying(c.l1, "Moon") or c.applying("Moon", c.l1):
        k = c.link(c.l1, "Moon")
        if k and k["kind"] == "friendly" and c.hof[c.l1] in KENDRA + (2, 5, 8, 11):
            return 1, "your lord and the Moon meet kindly in a strong house: the aim is met"


def _ex_gain(c):
    l11 = c.L(11)
    if l11 != c.l1 and c.link(c.l1, l11):
        extra = " and the Moon joins in" if (c.link("Moon", c.l1) or c.link("Moon", l11)) else ""
        return (1.2 if extra else 1), f"the lords of the 1st and 11th connect{extra}: gain, the wish is met"


def _ex_wish(c):
    bk = [p for p in ("Jupiter", "Venus", "Mercury") if c.hof[p] in KENDRA + TRIKONA]
    mk = [p for p in ("Sun", "Mars", "Saturn", "Rahu", "Ketu") if c.hof[p] in KENDRA + (8,)]
    if bk and not mk:
        return 1, "benefics in angles/trines and malefics away from them: the wish is fulfilled"
    if mk and not bk:
        return -0.5, "malefics in the angles or 8th: the reverse"


def _ex_3511(c):
    b = [p for p in c.ben if c.hof[p] in (3, 5, 7, 11)]
    m = [p for p in c.mal if c.hof[p] in (3, 5, 7, 11)]
    if len(b) > len(m):
        return 0.5, "benefics in the 3rd/5th/7th/11th: what you want moves forward"
    if len(m) > len(b):
        return -0.5, "malefics in the 3rd/5th/7th/11th: losses and setbacks"


def _ex_weak(c):
    moon_weak = not c.waxing and c.hof["Moon"] in DUSTHANA
    if c.weak(c.l1) and moon_weak:
        return -1, "both the lagna and the Moon are weak: the aim is hard to meet"


def _ex_mal(c):
    m = [p for p in c.mal if p != "Moon" and c.hof[p] in (1, 3, 5, 8, 9)]
    if len(m) >= 2:
        return -0.5, "malefics in the 1st/3rd/5th/8th/9th: worry and setbacks"


EXAM = [("prashna_tantra_2_113", _ex_aim), ("prashna_tantra_4_4", _ex_gain), ("shatpanchasika_4_1", _ex_wish),
        ("shatpanchasika_4_2", _ex_3511), ("prashna_tantra_2_8", _ex_weak), ("shatpanchasika_4_6", _ex_mal)]


# ---- property (4th)
def _pr_land(c):
    if (c.hof["Moon"] == 4 and c.applying(c.l1, "Moon")) or c.dig(c.l1) in ("own", "moolatrikona_sign"):
        if [p for p in c.mal if p != "Moon" and (c.hof[p] == c.hof[c.l1] or c.aspects(p, c.hof[c.l1]))]:
            return -0.7, "your lord is with or under malefics: the property may slip away"
        return 1.2, "your lord moves to the Moon in the 4th or is in its own sign: you get the property"


def _pr_4mal(c):
    m = [p for p in c.in_h(4, c.mal) if p != "Moon"]
    if m:
        return -0.7, f"malefics ({', '.join(m)}) in the 4th: you may let this property go"


def _pr_4ben(c):
    b = c.in_h(4, c.ben)
    if b:
        return 0.7, f"benefics ({', '.join(b)}) in the 4th: land, vehicles and comfort"


def _pr_kamboola(c):
    k = c.link(c.l1, c.lh)
    if k and k["applying"] and (c.applying("Moon", c.l1) or c.applying("Moon", c.lh)):
        return 0.7, "your lord and the 4th lord meet with the Moon joining: the house matter goes well"


def _pr_buy(c):
    l4, l11 = c.L(4), c.L(11)
    if l4 != l11 and c.link(l4, l11):
        return 0.7, "the 4th and 11th lords connect: buying is supported (KP houses 4, 11)"


def _pr_strong(c):
    if c.strong(c.l1) or c.in_h(1, c.ben):
        return 0.5, "a strong lagna: it can be bought and will be gainful"


PROPERTY = [("prashna_tantra_2_23", _pr_land), ("prashna_tantra_2_26", _pr_4mal), ("prashna_marga_a_14_42", _pr_4ben),
            ("prashna_tantra_2_54", _pr_kamboola), ("kp_reader_6_h4_1", _pr_buy), ("prashna_tantra_3_175", _pr_strong)]


# ---- business deal (7th: trade and transactions)
def _bd_11(c):
    s = [p for p in c.in_h(11, SEVEN) if c.strong(p) or c.dig(p) in ("exalted", "own", "moolatrikona_sign")]
    if s:
        return 0.7, f"strong planets ({', '.join(s)}) in the 11th: it sells or closes at a profit"


def _bd_venture(c):
    n = 0
    n += bool([p for p in ("Jupiter", "Venus", "Mercury") if c.hof[p] in KENDRA + TRIKONA])
    l2, l11 = c.L(2), c.L(11)
    n += bool(c.link(l2, l11) or c.link(l2, c.l1) or c.link(l11, c.l1) or l2 == l11)
    n += bool(c.strong("Jupiter") and c.strong(c.L(9)))
    if n >= 2:
        return 1, "benefics in angles/trines, the 2nd and 11th lords linked, Jupiter or the 9th lord strong: the venture succeeds"


def _bd_houses(c):
    b = [p for p in c.ben if c.hof[p] in (3, 5, 7, 11)]
    m = [p for p in c.mal if c.hof[p] in (3, 5, 7, 11)]
    if c.asc in (2, 5, 6, 10) and c.in_h(1, c.ben):
        return 0.5, "a human (biped) rising sign holding a benefic: good for the deal"
    if len(b) > len(m):
        return 0.7, "benefics in the 3rd/5th/7th/11th: the deal moves forward"
    if len(m) > len(b):
        return -0.7, "malefics in the 3rd/5th/7th/11th: loss on the deal"


def _bd_fail(c):
    m = [p for p in c.mal if p != "Moon" and c.hof[p] in (1, 3, 5, 8, 9)]
    if len(m) >= 2:
        return -0.7, "malefics in the 1st/3rd/5th/8th/9th: the deal may fail or cost money"


def _bd_gain(c):
    l11 = c.L(11)
    if l11 != c.l1 and c.link(c.l1, l11):
        return 1, "the lords of the 1st and 11th connect: gain"


def _bd_partner(c):
    l7, l11 = c.L(7), c.L(11)
    if l7 != l11 and c.link(l7, l11):
        return 0.5, "the 7th and 11th lords connect: a partnership that pays (KP houses 7, 11)"


BUSINESS = [("prashna_tantra_3_176", _bd_11), ("prashna_marga_b_27_38", _bd_venture), ("shatpanchasika_4_2", _bd_houses),
            ("shatpanchasika_4_6", _bd_fail), ("prashna_tantra_4_4", _bd_gain), ("kp_reader_6_h7_1", _bd_partner)]

GENERAL = [("shatpanchasika_4_1", _ex_wish), ("prashna_tantra_2_113", _ex_aim), ("prashna_tantra_4_4", _ex_gain)]

TYPE_RULES = {"lost_item": LOST, "traveller_return": TRAVELLER, "missing_person": MISSING, "job": JOB,
              "marriage": MARRIAGE, "travel": TRAVEL, "court_case": COURT, "money_lent": MONEY_LENT, "exam": EXAM,
              "property": PROPERTY, "business_deal": BUSINESS, "general": GENERAL}
# court: the 1st/7th contest decides, so the "you and the matter come together" link is not used there
NO_LINK = {"court_case"}
LINK_RULES = {"tajika_neelakanthi_2_22", "tajika_neelakanthi_2_26", "tajika_neelakanthi_2_32", "tajika_neelakanthi_2_28",
              "tajika_neelakanthi_2_41", "tajika_neelakanthi_2_30"}

ANSWER = {  # (yes, likely, not now)
    "lost_item": ("likely to be found", "may be found, with some searching", "not likely to turn up soon"),
    "traveller_return": ("return is shown", "return is likely, after some delay", "return not shown yet; ask again later"),
    "missing_person": ("return is shown", "return is likely, after some delay", "return not shown yet; ask again later"),
    "job": ("yes, the work matter looks good", "likely, with effort", "not now; ask again later"),
    "marriage": ("yes", "likely, with effort", "not now"),
    "travel": ("yes, the trip is shown", "likely, with some hold-ups", "not now; the trip is held up"),
    "court_case": ("the case leans your way", "mixed; a settlement or effort is needed", "the case does not lean your way now"),
    "money_lent": ("the money is likely to come back", "part or late return is likely", "return not shown yet"),
    "exam": ("good chance of success", "success with effort", "a hard attempt; prepare well"),
    "property": ("yes, the property matter looks good", "likely, with effort", "not now; ask again later"),
    "business_deal": ("yes, the deal looks good", "likely, with effort", "not now; the deal looks weak"),
    "general": ("yes, the signs are good", "likely, with effort", "not now; ask again later"),
}
NOT_ANSWERED_TEXT = {
    "health": "health questions are not answered from a question chart; please see a doctor",
    "death": "questions about death or lifespan are not answered",
    "pregnancy": "pregnancy questions are not answered from a question chart; please see a doctor",
    "fidelity": "questions about a partner's faithfulness are not answered",
    "harm": "questions about someone's safety or harm are not answered; if someone may be in danger, contact the police or a helpline",
}

_CORPUS = None


def _corpus():
    global _CORPUS
    if _CORPUS is None:
        _CORPUS = {}
        base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules", "corpus")
        for f in ("prashna_marga_a", "prashna_marga_b", "prashna_tantra", "shatpanchasika", "kp_reader_6", "tajika_neelakanthi"):
            try:
                with open(os.path.join(base, f + ".json"), encoding="utf-8") as fh:
                    for r in json.load(fh)["rules"]:
                        _CORPUS[r["id"]] = r
            except (OSError, ValueError, KeyError):
                pass
    return _CORPUS


def rules_for(qtype: str) -> list:
    """rule ids this type can use (type rules + the shared Tajika/general rules)"""
    own = [i for i, _ in TYPE_RULES.get(qtype, [])]
    gen = [i for i, _ in GENERIC if not (qtype in NO_LINK and i in LINK_RULES)]
    return list(dict.fromkeys(own + gen))


# ---------------------------------------------------------------- direction and timing
def _direction(c, qtype):
    if qtype == "lost_item":
        rules = []
        kp = [p for p in PLANET_DIR if c.hof[p] in KENDRA]
        if kp:
            p = max(kp, key=c.power)
            primary, why = PLANET_DIR[p][0], f"{p} in an angle points {PLANET_DIR[p][0]}"
            rules += ["shatpanchasika_6_4", PLANET_DIR[p][1]]
        else:
            primary, why = SIGN_DIR[c.asc], f"no planet in an angle, so the rising sign {SIGNS[c.asc]} points {SIGN_DIR[c.asc]}"
            rules += ["shatpanchasika_6_4", "prashna_marga_a_2_5"]
        moon = MOON_DIR[c.hof["Moon"]]
        rules.append("prashna_tantra_3_87" if c.hof["Moon"] in KENDRA else "prashna_tantra_3_88")
        dec = int(c.lag_deg // 10)
        place = ["near the door or entrance", "in the middle part of the house", "towards the back of the house"][dec]
        rules.append("shatpanchasika_6_2")
        n = NATURE(c.asc)
        distance = {"movable": "it may have been moved from where it was left", "fixed": "it is lying in one place, close by",
                    "dual": "in a nearby room, house or the close neighbourhood"}[n]
        rules.append("prashna_marga_b_29_10")
        occ = [p for p in c.in_h(4, SEVEN)]
        sp = max(occ, key=c.power) if occ else c.L(4)
        el = ELEMENT[((c.asc + 3) % 12) % 4]
        spot = f"{SPOT[sp]}; {ELEMENT_SPOT[el]}"
        rules += ["prashna_tantra_3_107", "prashna_tantra_3_106"]
        text = (f"look {primary} ({why}); the Moon points {moon}; {place}; {distance}; "
                f"likely spot: {spot}")
        return {"primary": primary, "moon": moon, "place": place, "distance": distance, "spot": spot,
                "text": text, "rules": rules}
    if qtype in ("job", "business_deal", "property", "travel", "general", "court_case", "exam"):
        d = SIGN_DIR[c.sign[c.l1]]
        return {"primary": d, "text": f"success comes from the {d} (your lord {c.l1} in {SIGNS[c.sign[c.l1]]})",
                "rules": ["prashna_marga_a_16_3", "prashna_marga_a_2_5"]}
    return None


def _unit(val, unit):
    if unit == "days" and val >= 14:
        val, unit = round(val / 7), "weeks"
    elif unit == "months" and val >= 24:
        val, unit = round(val / 12, 1), "years"
        val = int(val) if val == int(val) else val
    return val, (unit[:-1] if val == 1 else unit)


def _timing(c, qtype):
    if qtype in ("marriage", "exam"):
        return None                                 # marriage: yes/no only; exam: the result date is fixed
    if qtype in ("traveller_return", "missing_person"):
        sp = max([p for p in SEVEN], key=lambda p: (c.power(p), -SPEED_RANK.index(p)))
        n = c.hof[sp]
        nav = SIGNS.index(c.P[sp]["navamsa"])
        mult = {"movable": 1, "fixed": 2, "dual": 3}[NATURE(nav)]
        months = n * mult
        alt = None
        for h in range(1, 13):
            ps = c.in_h(h, SEVEN)
            if ps:
                retro = all(c.P[p].get("retrograde") for p in ps)
                days = h if retro else h * 12
                v, u = _unit(days, "days")
                alt = {"value": v, "unit": u, "rule": "shatpanchasika_5_6",
                       "text": f"or about {v} {u} (first occupied house from the lagna is the {ORD(h)}, "
                               f"{'retrograde' if retro else 'direct'} planet there)"}
                break
        speed = "fast" if c.l1 in ("Moon", "Mercury", "Venus") else "slow" if c.l1 in ("Jupiter", "Saturn") else "average"
        v, u = _unit(months, "months")
        return {"value": v, "unit": u, "tentative": True,
                "text": f"within about {v} {u} (tentative): strongest planet {sp} is {n} house(s) from the lagna, "
                        f"x{mult} for its {NATURE(nav)}-sign navamsa; your lord {c.l1} moves {speed}"
                        + (f"; {alt['text']}" if alt else ""),
                "rules": ["shatpanchasika_2_15", "prashna_tantra_3_23", "prashna_marga_b_27_42"] + ([alt["rule"]] if alt else []),
                "alt": alt}
    hs, ls = (c.asc + c.house - 1) % 12, c.sign[c.lh]
    n = (ls - hs) % 12 + 1
    mult = {"movable": 1, "dual": 2, "fixed": 3}[NATURE(ls)]
    visible = c.hof[c.lh] >= 7
    val, unit = _unit(n * mult, "days" if visible else "months")
    return {"value": val, "unit": unit, "tentative": True,
            "text": f"about {val} {unit} (tentative): {n} sign(s) from the {ORD(c.house)} house to its lord {c.lh}, "
                    f"x{mult} for a {NATURE(ls)} sign; the lord is {'above' if visible else 'below'} the horizon, so "
                    f"{'sooner' if visible else 'later'}",
            "rules": ["prashna_marga_a_14_64", "prashna_marga_b_24_68"]}


# ---------------------------------------------------------------- main
def prashna(question: str, when_local: datetime, lat: float, lon: float, tz: float = 5.5) -> dict:
    cl = classify(question)
    if cl["type"] == "not_answered":
        msg = NOT_ANSWERED_TEXT[cl["category"]]
        return {"question": question, "type": "not_answered", "category": cl["category"], "not_answered": True,
                "house": None, "lagna": None, "lagna_lord": None, "matter_lord": None, "score": None,
                "answer": msg, "verdict": "not answered", "why": [], "direction": None, "timing": None, "rules": [],
                "note": "this kind of question is not answered from a question chart"}
    qtype, house = cl["type"], cl["house"]
    b = BirthData(when_local.year, when_local.month, when_local.day, when_local.hour, when_local.minute, tz, lat, lon)
    c = Ctx(vedic_chart(b), house)
    C = _corpus()
    score, why, fired = 0.0, [], []
    seen = set()
    rule_list = TYPE_RULES[qtype] + [(i, f) for i, f in GENERIC if not (qtype in NO_LINK and i in LINK_RULES)]
    for rid, fn in rule_list:
        if (rid, fn) in seen:
            continue
        seen.add((rid, fn))
        out = fn(c)
        if not out:
            continue
        d, text = out
        score += d
        why.append(f"{text} [{rid}]")
        fired.append({"id": rid, "ref": (C.get(rid) or {}).get("ref"), "effect": d, "line": text})
    hr = TYPE_HOUSE_RULE.get(qtype)
    if hr:
        fired.insert(0, {"id": hr, "ref": (C.get(hr) or {}).get("ref"), "effect": 0,
                         "line": f"the {ORD(house)} house is read for this question"})
    yes, likely, no = ANSWER[qtype]
    verdict = "yes, the signs are good" if score >= 1.5 else "likely, with effort" if score >= 0.5 else "not now; ask again later"
    answer = yes if score >= 1.5 else likely if score >= 0.5 else no
    direction, timing = _direction(c, qtype), _timing(c, qtype)
    if direction:
        why.append(f"direction: {direction['text']} [{', '.join(direction['rules'][:2])}]")
    if timing:
        why.append(f"timing: {timing['text']} [{', '.join(timing['rules'][:2])}]")
    return {"question": question, "type": qtype, "not_answered": False, "house": house, "lagna": SIGNS[c.asc],
            "lagna_lord": c.l1, "matter_lord": c.lh, "score": round(score, 2), "answer": answer, "verdict": verdict,
            "why": why, "direction": direction, "timing": timing, "rules": fired,
            "note": "guidance for reflection, not a certainty; timing is tentative; for legal or money matters see a professional"}
