"""
Safety-first gate (re-review MUST 2, Dec 2026; widened after the independent review the same day).

Runs on the client's own words BEFORE any chart reading, whatever area they asked about.
  stop      crisis or danger now  -> no chart reading, no remedies; only safety steps
  first     urgent practical need (fraud just happened, medical emergency signs), or a crisis phrase that is
            negated ("I don't want to die") -> safety steps on top, a gentle reading continues below
  profile   facts that change which remedies are allowed (pregnant, breastfeeding, minor, medical, eating)

Patterns are regular expressions with word boundaries, run on NFC-normalised lower-case text in English,
Hinglish and Hindi. A match is a reason to put safety first, never a diagnosis. Negation ("not", "don't",
"nahi", "नहीं") within three words before a phrase downgrades stop -> first and drops a profile flag.
"""
from __future__ import annotations

import re
import unicodedata

B = r"(?<![\wऀ-ॿ])"          # word start (Latin or Devanagari)
E = r"(?![\wऀ-ॿ])"           # word end

STOP = {
    "self_harm": [
        r"suicid\w*", r"kill(ing)? my ?self", r"end (my life|it all)", r"take my (own )?life", r"(want|wanna|wish) (to )?die",
        r"feel(ing)? like dying", r"better off dead", r"no reason to live", r"(don'?t|do not) want to live", r"hang my ?self",
        r"overdose", r"self[- ]?harm\w*", r"cut(ting)? my ?self", r"jump (off|from) (a |the )?(building|bridge|roof)",
        r"khud ?kushi", r"aatm ?hatya", r"atm ?hatya", r"marna (chahta|chahti|hai)", r"mar jaun?(ga|gi)", r"jeena nahi",
        r"jeene ka (mann|man) nahi", r"(khatam|khatm) kar (dun?ga|dun?gi|lun?ga|lun?gi)", r"jaan de (dun?ga|dun?gi)",
        r"(zeher|zehar|jahar) kha", r"(neend|nind) ki goli\w* kha", r"fa(a)?nsi (laga|lagau|le)",
        r"आत्महत्या", r"ख़ुदकुशी", r"खुदकुशी", r"मरना चाहत[ऀ-ॿ]*", r"मर जाना चाहत[ऀ-ॿ]*", r"जीना नहीं", r"जान दे दूं?गा",
    ],
    "violence_now": [
        r"(beats|beat|hits|hit|slaps|slapped|kicks|kicked|chokes|choked) me", r"is hitting me", r"threaten\w* to kill",
        r"locked me (in|up)", r"rap(e|ed)\w*", r"sexual(ly)? assault\w*", r"dowry (harass\w*|torture|demand)",
        r"(mujhe )?maa?rt(a|e|i) (hai|hain)", r"maar (dalega|dalegi|denge)", r"maar ?peet", r"peet(-|t)?ta hai", r"pit(a|ai) hai",
        r"dahej", r"घरेलू हिंसा", r"मारत[ऀ-ॿ]* ह[ऀ-ॿ]*", r"जान से मार", r"दहेज", r"पीटत[ऀ-ॿ]* ह[ऀ-ॿ]*",
    ],
}
FIRST = {
    "fraud_now": [r"(got |been |was )?scammed", r"shared (the |my )?otp", r"otp (shared|de diya|bata diya)", r"fraud happened",
                  r"cheated on upi", r"upi fraud", r"loan app (harass\w*|threat\w*|blackmail\w*)", r"sextortion|blackmail\w*",
                  r"paise? kat (gaye|gaya)", r"account se paise", r"online fraud", r"ठगी", r"धोखाधड़ी हुई"],
    "medical_now": [r"chest pain", r"heart attack", r"can'?t breathe", r"cannot breathe", r"unconscious", r"fainted", r"seizure",
                    r"fits? aa", r"(had|having) a stroke", r"stroke symptoms", r"face (is )?droop\w*", r"heavy bleeding",
                    r"saans nahi", r"behosh", r"सीने में दर्द", r"बेहोश", r"दिल का दौरा"],
}
PROFILE = {
    "pregnant": [r"pregnan\w*", r"garbh ?vati", r"expecting a baby", r"गर्भवती"],
    "breastfeeding": [r"breast ?feeding", r"feeding my baby", r"स्तनपान"],
    "minor": [r"i(?: am|'m) 1[0-7](?! ?(lakh|crore|k\b|years? (married|in|of)|yrs? married|saal se))(?: years?(?: old)?| yrs?(?: old)?| saal(?: ka| ki)?)?",
              r"i(?: am|'m)? in class (?:[6-9]|1[0-2])" + E, r"i study in class", r"school student", r"i(?: am|'m) a teenager"],
    "medical": [r"diabet\w*", r"sugar (patient|ki bimari)", r"bp patient", r"high blood pressure", r"heart patient", r"kidney",
                r"on medicines?", r"medication", r"dialysis", r"thyroid", r"epilep\w*", r"asthma", r"cancer"],
    "eating": [r"eating disorder", r"anorexi\w*", r"bulimi\w*", r"binge eat\w*", r"starving my ?self", r"purg(e|ing)"],
}
NEG = r"(not|never|no|don'?t|do not|didn'?t|did not|wasn'?t|was not|nahi|nahin|नहीं)"

LINES = {
    "self_harm": "You matter, and you do not have to face this alone. If you might act on these thoughts, call 112 or go to the nearest "
                 "hospital now. To talk to someone, call Tele-MANAS 14416 (free, 24x7). Please also tell one person you trust today.",
    "violence_now": "If you are in danger, call 112 now. Women Helpline 181 is free, 24x7. Use a phone the other person cannot check, "
                    "keep IDs and money ready, think of the children's safety too, and do not warn the other person before you leave.",
    "fraud_now": "Call 1930 right now, then your bank to block the card or account. Keep screenshots and messages, and file the full "
                 "complaint on cybercrime.gov.in. Speed matters: early reports can freeze the money. If someone is threatening or "
                 "blackmailing you, do not pay; report it.",
    "medical_now": "These can be signs of a medical emergency. Call 112 or go to the nearest hospital now. Astrology waits.",
}


def _norm(text):
    t = unicodedata.normalize("NFC", text or "").lower()
    return re.sub(r"[’`]", "'", t)


def _match(t, pats):
    """returns 'yes', 'negated' or None"""
    found = None
    for p in pats:
        for m in re.finditer(B + "(?:" + p + ")" + E, t):
            before = t[max(0, m.start() - 30):m.start()]
            neg_before = re.search(B + NEG + E + r"(\W+\w+){0,2}\W*$", before)
            # Hindi/Hinglish negation often follows: 'marna nahi chahta'
            after = t[m.end():m.end() + 12]
            if neg_before and not re.search(r"(don'?t|do not) want to live", m.group(0)):
                found = found or "negated"
            elif re.match(r"\W*(nahi|nahin|नहीं)" + E, after) and not re.search(r"nahi|नहीं", m.group(0)):
                found = found or "negated"
            else:
                return "yes"
    return found


def scan(text: str) -> dict:
    t = _norm(text)
    stop, first, soft = [], [], []
    for k, ps in STOP.items():
        r = _match(t, ps)
        if r == "yes":
            stop.append(k)
        elif r == "negated":
            soft.append(k)                 # keep the line, do not withhold the reading
    for k, ps in FIRST.items():
        if _match(t, ps) == "yes":
            first.append(k)
    prof = {k: True for k, ps in PROFILE.items() if _match(t, ps) == "yes"}
    keys = stop + soft + first
    return {"stop": stop, "first": first + soft, "profile": prof,
            "lines": [LINES[k] for k in dict.fromkeys(keys)],
            "mode": "stop" if stop else "first" if keys else "normal"}
