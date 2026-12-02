"""
Weekly rashi content for Tarot Talk By Sakshi (feeds the weekly horoscope video/carousel workflow).

For each Moon sign (rashi): sections work, friends, family, kids, decisions, love, travel,
a simple remedy, and cover info (dates, good days). Tones come from classical gochar
(transit house from the rashi - Phaladeepika 26 good-house lists). Framed as tradition and
encouragement; challenging areas are phrased as 'patience/care', never fear.
Voice lines: everyday Hindi with easy English words. On-screen lines: English.
"""
from __future__ import annotations

import json, os, sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
import swisseph as swe
from chart import _planet_longitudes

RASHI = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius",
         "Capricorn", "Aquarius", "Pisces"]
RASHI_HI = ["Mesh", "Vrishabh", "Mithun", "Kark", "Singh", "Kanya", "Tula", "Vrishchik", "Dhanu", "Makar",
            "Kumbh", "Meen"]
LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
# classical gochar good houses from Moon sign (Phaladeepika 26)
GOOD = {"Sun": {3, 6, 10, 11}, "Moon": {1, 3, 6, 7, 10, 11}, "Mars": {3, 6, 11}, "Mercury": {2, 4, 6, 8, 10, 11},
        "Jupiter": {2, 5, 7, 9, 11}, "Venus": {1, 2, 3, 4, 5, 8, 9, 11, 12}, "Saturn": {3, 6, 11},
        "Rahu": {3, 6, 10, 11}, "Ketu": {3, 6, 11}}
WEIGHT = {"Jupiter": 3, "Saturn": 3, "Rahu": 2, "Ketu": 1, "Mars": 1.5, "Venus": 1.5, "Mercury": 1.5, "Sun": 1, "Moon": 0.5}
SECTIONS = {  # section -> houses it reads, with the planets that matter most
    "work": ([10, 6], ["Saturn", "Sun", "Mercury", "Rahu", "Jupiter"]),
    "friends": ([11, 3], ["Jupiter", "Mercury", "Venus"]),
    "family": ([2, 4], ["Moon", "Jupiter", "Venus", "Mars"]),
    "kids": ([5], ["Jupiter", "Sun", "Ketu"]),
    "decisions": ([9, 1], ["Jupiter", "Mercury", "Saturn"]),
    "love": ([7, 5], ["Venus", "Mars", "Moon", "Jupiter"]),
    "travel": ([3, 9, 12], ["Moon", "Rahu", "Jupiter", "Saturn"]),
}
VOICE = {  # (good, mixed, care) lines; everyday Hindi with easy English words
    "work": ("Work me is week aapki mehnat dikhegi, kisi senior se support mil sakta hai.",
             "Work me thoda balance rakhna hai, ek ek task finish karo.",
             "Work me patience rakho, jaldi me koi bada decision mat lo."),
    "friends": ("Friends ke saath achha time, koi purana dost yaad kar sakta hai.",
                "Friends ke saath baat saaf rakho, misunderstanding na ho.",
                "Is week har baat sab se share mat karo, apni energy bachao."),
    "family": ("Family me pyaar aur support milega, ghar ka mahaul halka rahega.",
               "Family me thodi bahut kahasuni ho sakti hai, aap shaant rahiye.",
               "Ghar walon ki health aur feelings ka dhyan rakhiye, sunna zyada, bolna kam."),
    "kids": ("Bachchon ki taraf se khushi ki baat aa sakti hai.",
             "Bachchon ke saath thoda extra time do, unki baat suno.",
             "Bachchon ki padhai aur health pe thoda dhyan dena hai."),
    "decisions": ("Important decisions ke liye ye week support karta hai, apne gut pe bharosa rakho.",
                  "Decisions se pehle ek baar kisi experienced se salah le lo.",
                  "Bade decisions ko thoda hold karo, saari details check karke hi aage badho."),
    "love": ("Love life me warmth rahegi, ek chhota sa surprise rishta mazboot karega.",
             "Partner ke saath expectations clear rakho.",
             "Love me ego ko side rakho, choti baat ko badi mat banao."),
    "travel": ("Travel ke plan ban sakte hain, safar faydemand rahega.",
               "Travel me documents aur timing double check karo.",
               "Agar zaroori na ho to lamba safar is week avoid karo, ya extra care se jao."),
}
SCREEN = {  # English on-screen text
    "work": ("Work: effort gets noticed", "Work: one task at a time", "Work: go slow, no rush"),
    "friends": ("Friends: good company", "Friends: keep words clear", "Friends: protect your energy"),
    "family": ("Family: warm and supportive", "Family: stay calm", "Family: listen more"),
    "kids": ("Kids: happy news", "Kids: give them time", "Kids: care for study & health"),
    "decisions": ("Decisions: trust your gut", "Decisions: take advice first", "Decisions: hold big moves"),
    "love": ("Love: warmth & surprises", "Love: clear expectations", "Love: drop the ego"),
    "travel": ("Travel: fruitful trips", "Travel: double-check plans", "Travel: only if needed"),
}
REMEDY = {  # simple, free or cheap, safe - by the planet asking for most care
    "Saturn": ("Shaniwar ko kisi zaroorat-mand ki madad karo, aur 'Om Shanaishcharaya Namah' 11 baar bolo.",
               "Saturday: help someone in need"),
    "Rahu": ("Budhwar ko 'Om Raam Rahave Namah' 18 baar, aur phone/screen time thoda kam.", "Less screen, calm mind"),
    "Ketu": ("Ganesh ji ko durva chadhao, din me 5 minute meditation.", "5 minutes of silence daily"),
    "Mars": ("Mangalwar ko Hanuman Chalisa padho, gussa aaye to 10 tak gino.", "Tuesday: Hanuman Chalisa"),
    "Sun": ("Raviwar subah Surya ko jal do, papa ya seniors ka respect.", "Sunday: water to the Sun"),
    "Moon": ("Somwar ko Shiv ji ko jal, maa se baat zaroor karo.", "Monday: call your mother"),
    "Mercury": ("Budhwar ko gaay ko hari ghaas, kisi bachche ki padhai me help.", "Wednesday: green for a cow"),
    "Jupiter": ("Guruvar ko kisi teacher ya bade ka aashirwad lo, peeli cheez ka daan.", "Thursday: elders' blessing"),
    "Venus": ("Shukravar ko Lakshmi aarti, ghar me safai aur khushboo.", "Friday: clean, fragrant home"),
}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def positions(when: datetime):
    T = _planet_longitudes(swe.julday(when.year, when.month, when.day, 6.5), swe.SIDM_LAHIRI, False)
    return {p: int(T[p][0] // 30) for p in T}


def rashi_week(start: datetime) -> list:
    mid = positions(start + timedelta(days=3))
    daily = [positions(start + timedelta(days=k)) for k in range(7)]
    out = []
    for r in range(12):
        hfrom = {p: (s - r) % 12 + 1 for p, s in mid.items()}
        sec = {}
        strain = {}
        for name, (houses, pls) in SECTIONS.items():
            sc = 0.0
            for p in pls:
                w = WEIGHT[p]
                if hfrom[p] in houses:            # planet passing through this area's house
                    sc += w if hfrom[p] in GOOD[p] else -w
                    if hfrom[p] not in GOOD[p]:
                        strain[p] = strain.get(p, 0) + w
            # general tone of the main planets for the week
            sc += 0.3 * sum((1 if hfrom[p] in GOOD[p] else -1) * WEIGHT[p] for p in pls) / len(pls)
            tone = 0 if sc > 0.2 else (1 if sc > -1.2 else 2)
            sec[name] = {"tone": ["good", "mixed", "care"][tone], "voice": VOICE[name][tone], "screen": SCREEN[name][tone]}
        for p in ("Saturn", "Rahu", "Mars", "Ketu"):
            if hfrom[p] not in GOOD[p]:
                strain[p] = strain.get(p, 0) + WEIGHT[p] * 0.5
        rem_pl = max(strain, key=strain.get) if strain else LORD[r]
        good_days = [DAYS[(start.weekday() + k) % 7] for k in range(7)
                     if ((daily[k]["Moon"] - r) % 12 + 1) in GOOD["Moon"]]
        best = [s for s, v in sec.items() if v["tone"] == "good"]
        out.append({"rashi": RASHI[r], "rashi_hi": RASHI_HI[r], "week": f"{start.date()} to {(start + timedelta(days=6)).date()}",
                    "cover": {"good_days": good_days[:3], "good_points": [SCREEN[s][0] for s in best][:3]},
                    "sections": sec, "remedy": {"planet": rem_pl, "voice": REMEDY[rem_pl][0], "screen": REMEDY[rem_pl][1]},
                    "screen_footer": "Traditional guidance, not a prediction"})
    return out


def as_text(items) -> str:
    L = []
    for it in items:
        L += [f"=== {it['rashi']} / {it['rashi_hi']}  ({it['week']}) ===",
              f"COVER: good days {', '.join(it['cover']['good_days']) or '-'} | {' · '.join(it['cover']['good_points']) or 'steady week'}"]
        for s, v in it["sections"].items():
            L += [f"  [{v['tone']:5s}] {v['screen']:32s} | VO: {v['voice']}"]
        L += [f"  REMEDY ({it['remedy']['planet']}): {it['remedy']['screen']} | VO: {it['remedy']['voice']}",
              f"  footer: {it['screen_footer']}", ""]
    return "\n".join(L)


if __name__ == "__main__":
    s = datetime.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now()
    items = rashi_week(s)
    if "--json" in sys.argv:
        print(json.dumps(items, ensure_ascii=False, indent=1))
    else:
        print(as_text(items))
