"""
Safety-first gate (re-review MUST 2, Dec 2026).

Runs on the client's own words BEFORE any chart reading, whatever area they asked about.
  stop      crisis or danger now  -> no chart reading, no remedies; only safety steps
  first     urgent practical need (fraud just happened, medical emergency signs) -> safety steps on top,
            reading continues below
  profile   facts that change which remedies are allowed (pregnant, minor, medical condition, eating problem)

Word lists are English, Hinglish and Hindi. A match is a prompt to put safety first, never a diagnosis.
"""
from __future__ import annotations

import re

STOP = {
    "self_harm": ["suicide", "suicidal", "kill myself", "end my life", "want to die", "self harm", "self-harm", "cut myself",
                  "khudkushi", "aatmhatya", "atmahatya", "marna chahta", "marna chahti", "jeena nahi", "mar jaunga", "mar jaungi",
                  "आत्महत्या", "मरना चाहता", "मरना चाहती", "ख़ुदकुशी", "खुदकुशी"],
    "violence_now": ["beats me", "hits me", "is hitting me", "threatens to kill", "threatened to kill", "locked me", "maarta hai",
                     "maarti hai", "maar dalega", "maar peet", "maarpeet", "घरेलू हिंसा", "मारता है", "जान से मारने"],
}
FIRST = {
    "fraud_now": ["money was taken", "got scammed", "scammed", "otp shared", "shared otp", "fraud happened", "paise kat gaye",
                  "paisa kat gaya", "account se paise", "online fraud", "ठगी"],
    "medical_now": ["chest pain", "can't breathe", "cannot breathe", "unconscious", "seizure", "fits aa", "stroke", "heavy bleeding",
                    "saans nahi", "behosh", "सीने में दर्द", "बेहोश"],
}
PROFILE = {
    "pregnant": ["pregnant", "pregnancy", "garbhvati", "expecting a baby", "गर्भवती"],
    "breastfeeding": ["breastfeeding", "feeding my baby", "स्तनपान"],
    "minor": ["i am 1[0-7]\\b", "class [6-9]\\b", "class 1[0-2]\\b", "school student", "teenager"],
    "medical": ["diabetes", "diabetic", "sugar patient", "bp patient", "blood pressure", "heart patient", "kidney", "on medicine",
                "medication", "dialysis", "thyroid", "epilepsy"],
    "eating": ["eating disorder", "anorexia", "bulimia", "binge", "starving myself"],
}

LINES = {
    "self_harm": "You matter, and you do not have to face this alone. If you might act on these thoughts, call 112 or go to the nearest "
                 "hospital now. To talk to someone, call Tele-MANAS 14416 (free, 24x7). Please also tell one person you trust today.",
    "violence_now": "If you are in danger, call 112 now. Women Helpline 181 is free, 24x7. Use a phone the other person cannot check, "
                    "keep IDs and money ready, think of the children's safety too, and do not warn the other person before you leave.",
    "fraud_now": "Call 1930 right now, then your bank to block the card or account. Keep screenshots and messages, and file the full "
                 "complaint on cybercrime.gov.in. Speed matters: early reports can freeze the money.",
    "medical_now": "These can be signs of a medical emergency. Call 112 or go to the nearest hospital now. Astrology waits.",
}


def _hit(text, words):
    return any(re.search(w if "\\" in w or "[" in w else re.escape(w), text) for w in words)


def scan(text: str) -> dict:
    t = (text or "").lower()
    stop = [k for k, ws in STOP.items() if _hit(t, ws)]
    first = [k for k, ws in FIRST.items() if _hit(t, ws)]
    prof = {k: True for k, ws in PROFILE.items() if _hit(t, ws)}
    return {"stop": stop, "first": first, "profile": prof,
            "lines": [LINES[k] for k in stop + first],
            "mode": "stop" if stop else "first" if first else "normal"}
