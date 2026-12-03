"""
PROBLEM -> REMEDY ANSWER MODE (for Tarot Talk DMs, comments and consultations).

Practical step first, then traditional remedies (mantra, daan, day, start date),
all framed as faith and support - no promised outcome. Safety filter removes
anything that harms animals, uses alcohol, costs much, or replaces a doctor,
CA or lawyer.
"""
from __future__ import annotations

import os, re, sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
from problems import detect_problem, PROBLEMS
from links import mulank, MULANK_PLANET, VASTU_TIP, planet_links
import solver

BLOCK = re.compile(r"snake|rum|liquor|alcohol|wine|kill|blood|sacrific|ivory|gemstone|ratna|buy a ", re.I)
PRO_HELP = {
    "health": ("Please see a doctor first; these practices are only for peace of mind.",
               "पहले डॉक्टर से मिलें; ये उपाय केवल मन की शांति के लिए हैं।"),
    "mental_peace": ("If you feel very low, talk to a counsellor or someone you trust today.",
                     "अगर मन बहुत भारी है तो आज ही किसी काउंसलर या भरोसेमंद व्यक्ति से बात करें।"),
    "money_debt": ("Make a list of all debts and talk to a CA or financial advisor.",
                   "सभी कर्ज़ों की सूची बनाएं और किसी CA या वित्त सलाहकार से बात करें।"),
    "business_loss": ("Check pricing, returns and slow stock with someone who knows your trade.",
                      "अपने कारोबार के जानकार के साथ दाम, रिटर्न और रुका माल जांचें।"),
    "legal_dispute": ("Speak to a lawyer before acting.", "कोई कदम उठाने से पहले वकील से बात करें।"),
}
DISCLAIMER = ("Traditional remedy for faith and support; results are not guaranteed. Never borrow money for a remedy.",
              "यह आस्था और सहारे के लिए पारंपरिक उपाय है; परिणाम की गारंटी नहीं। उपाय के लिए कभी कर्ज़ न लें।")


def safe(items):
    out = []
    for it in items:
        txt = f"{it.get('what', '')} {it.get('how', '')} {it.get('note', '')}"
        if BLOCK.search(txt) or it.get("kind") in ("gem", "homa"):     # homa/gems cost money; offered only on request
            continue
        out.append(it)
    return out


def answer(text: str, birth=None, today: datetime | None = None, max_items=4) -> str:
    today = today or datetime.now()
    probs = detect_problem(text) or ["general"]
    key = probs[0]
    P = PROBLEMS.get(key, {})
    L = [f"YOUR CONCERN / आपकी समस्या: {P.get('en', key)} / {P.get('hi', '')}", ""]
    ph = PRO_HELP.get(key)
    if ph:
        L += [f"FIRST / सबसे पहले: {ph[0]}", f"  {ph[1]}"]
    if P.get("practical"):
        L += [f"PRACTICAL STEP / व्यावहारिक कदम: {P['practical']}"]
    L += [""]
    if birth is not None:
        r = solver.solve(birth, key, today)
        plan = [x for x in r["remedy_plan"] if x["kind"] != "practical"]
        items = safe(plan)[:max_items]
        L += ["TRADITIONAL SUPPORT / पारंपरिक उपाय (from your chart):"]
        for i, x in enumerate(items, 1):
            L += [f"  {i}. {x['kind']} ({x['planet'] or 'general'}): {x['what']}",
                  f"     how: {x['how']}; start: {x['start']}; for {x['duration']}"]
    else:
        g = [f"{a}: {b_}" for a, b_, t in P.get("domain", []) if t in ("A", "B")]
        L += ["TRADITIONAL SUPPORT / पारंपरिक उपाय (general - share birth details for a personal one):"]
        for i, x in enumerate([g_ for g_ in g if not BLOCK.search(str(g_))][:max_items], 1):
            L += [f"  {i}. {x}"]
        if not g:
            L += ["  1. Hanuman Chalisa on Tuesdays and Saturdays / मंगल-शनि को हनुमान चालीसा",
                  "  2. A small daan you can easily afford, on the planet's day / अपनी सामर्थ्य के अनुसार छोटा दान"]
    if birth is not None:      # numerology + Vastu + Lal Kitab links for the person
        mp = MULANK_PLANET[mulank(birth.day)]
        focus = items[0]["planet"] if items and items[0].get("planet") in VASTU_TIP else mp
        L += ["", "HOME AND NUMBER LINKS / घर और अंक (tradition):",
              f"  Mulank {mulank(birth.day)} -> {mp}: {planet_links(mp)['free_remedy']}",
              f"  Vastu for {focus}: {VASTU_TIP[focus]}",
              f"  Lal Kitab: {focus} stands for {planet_links(focus)['lk_relatives']} - keep those bonds good."]
    L += ["", f"NOTE: {DISCLAIMER[0]}", f"  {DISCLAIMER[1]}"]
    return "\n".join(L)


if __name__ == "__main__":
    from chart import BirthData
    b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090)
    print(answer("karz bahut hai, business bhi nahi chal raha", b))
