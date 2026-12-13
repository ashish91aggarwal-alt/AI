"""Balance layer (remedy handover Batch B, Dec 2026). Owner's rule P1: bring a planet to "enough", never past it.

For every planet that a remedy could touch, one decision that every remedy layer follows (Sakshi's plan, the client copy):
  B1 excess   the client's own words show too much of a planet (Venus: shopping, comfort) -> channel; no strengthening, no prayer
  B2 borderline  strength ratio S within 0.1 of 1.0 when the action would build or protect it -> conduct only, birth-time check
  B3 dose     strengthen: gap 1 - S; calm: the size of its pressure -> conduct only / one prayer / prayer + a weekly item
  B4 own lord the planet being calmed rules or signifies the asked area -> prayer only, never daan (giving its things away
              would weaken what it gives that area; same rule as jyotish_diagnosis for strong planets)
  B5 cross-area  strengthen only if the planet's net pull across all scored life areas is positive, and it rules no 6/8/12
              (the lagna lord excepted: it is never weakened, only not pushed)
  B6 friend / enemy  building one planet while calming its natural friend or enemy is flagged; the larger need keeps its prayer
  B7 cap      at most MAX_PRACTICES prayers in a plan at once, across all areas (enforced in the arbiter and the client copy)
The decision is data; the wording lives in the cards and the client copy."""
import re

import domain_model as DM
from strength import NAT_FRIENDS

MAX_PRACTICES = 2
BORDER = 0.10                                    # |S - 1| at or under this is "at the enough line"
DOSE_STRENGTHEN = (0.15, 0.35)                   # gap 1 - S: under 0.15 conduct only; to 0.35 one prayer; above, prayer + weekly
DOSE_CALM = (0.30, 0.60)                         # pressure -c on an asked area: same three steps

# B1: signs of too much of a planet in the client's own words (English and Hinglish). Only excess, never a deficiency.
# Read only in the client's own first-person clauses, never a negated one ('I stopped shopping'), never one about
# someone else ('my husband gets angry'), and only for a planet that presses on the asked areas (review round 1).
EXCESS = {
    "Venus": r"\bshopping\b|\bluxur\w*|comfort (spending|buys?)|spend\w* (\w+ )?on (\w+ )?(shopping|comforts?|luxur\w*|clothes|makeup)|"
             r"\bbranded\b|overspend\w*|\bindulg\w*|too many sweets|partying|over-?shop\w*|shop(ping)? too much|\bperfumes?\b",
    "Jupiter": r"over-?promis\w*|overeat\w*|over-?eating|over-?confiden\w*|too generous|lend(ing)? to everyone|lend money to everyone",
    "Mars": r"\b(get|getting|got|am|feel) (\w+ )?angry\b|\banger\b|\btemper\b|\b(i )?(fight|fights|fighting) with\b|impulsive|\baggressive\b|\bgussa\b",
    "Sun": r"\bmy ego\b|\btoo proud\b|\barrogan\w*|\bbossy\b|\bdominating\b|\bahankar\b",
    "Moon": r"overthink\w*|over-?thinking|mood swings?|emotional eating|too sensitive|\bclingy\b",
    "Mercury": r"talk too much|\bgossip\w*|over-?analy\w*|too many (ideas|plans)",
    "Saturn": r"\bworkaholic\b|\boverwork\w*|\btoo strict\b|\bpessimis\w*|\bmiser(ly)?\b|\bstingy\b|\bkanjoos\b",
    "Rahu": r"\bobsess\w*|\bshortcuts?\b|\bgambl\w*|\bbetting\b|\bcrypto\b|social media all day|\bgreed\w*",
}
# lines that would add more of a planet the client already has too much of (dropped for an excess planet)
FEEDS = {"Venus": r"fragran|perfume|\bdecor|\bsilk|beauty|sweets?\b|lakshmi|suktam|kanakadhara",
         "Mars": r"\bred\b|spicy", "Jupiter": r"\bsweets?\b|ghee|feast", "Sun": r"\bgold\b|\bruby\b", "Rahu": r"social media"}
FIRST_PERSON = r"\b(i|i'm|im|i've|me|my|myself|main|mujhe|mera|meri|mere|hum|we)\b"
OTHER_ACTOR = (r"\b(husband|wife|spouse|partner|father|dad|papa|mother|mom|mummy|maa|son|daughter|boss|brother|sister|"
               r"in-?laws?|saas|sasur|pati|patni|friend|colleague|he|she|they|his|her)\b")
NEGATION = r"\b(no|not|never|stopped|stop|avoid|avoided|quit|without|don't|dont|nahi|na)\b"


def excess_in(text: str) -> dict:
    """planet -> the words that showed its excess, from the client's own first-person, non-negated clauses"""
    out = {}
    for cl in re.split(r"[.;!?,\n]+|\bbut\b", (text or "").lower()):
        if not re.search(FIRST_PERSON, cl) or re.search(OTHER_ACTOR, cl):
            continue
        for p, rx in EXCESS.items():
            for m in re.finditer(rx, cl):
                if re.search(NEGATION, cl[:m.start()].split(" and ")[-1]):
                    continue
                w = re.sub(r"^.*\bon (\w+ )?", "", m.group(0)).strip()
                out.setdefault(p, [])
                if w not in out[p]:
                    out[p].append(w)
    return {p: sorted(v) for p, v in out.items()}


DUSTHANA = {6, 8, 12}


def _area_lords(k, ctx):
    d = DM.DOMAINS[k]
    houses = {int(h) for h in (d.get("houses", {}).get("primary") or {})}
    lords = {p for p, x in ctx["P"].items() if set(x.get("owns", [])) & houses}
    return lords | set((d.get("karakas") or {}).keys())


def decide(ctx, readings: dict, text: str = "", today=None, gender=None, b=None) -> dict:
    """readings: asked area key -> domain_reading. Returns planet -> decision dict."""
    ex = excess_in(text)
    asked = {k: r for k, r in readings.items() if r.get("score_mode") == "scored"}
    net = {}
    if b is not None and today is not None:                   # B5: pull across every scored area
        for k, d in DM.DOMAINS.items():
            if k.startswith("_") or d.get("score_mode") != "scored":
                continue
            r = readings.get(k) or DM.domain_reading(b, k, today, gender, ctx)
            for p, v in r["planets"].items():
                net[p] = net.get(p, 0.0) + v["c"]
    lords = set()
    for k in asked:
        lords |= _area_lords(k, ctx)
    out = {}
    for p in ctx["P"]:
        rows = next((r["planets"] for r in asked.values() if p in r["planets"]), None)
        if rows is None:
            continue
        v = rows[p]
        act = DM.action_for(p, rows, ctx)[0]
        verb = "calm" if act.startswith("calm") else "strengthen" if act.startswith("strengthen") else "channel" if act.startswith("neutral") else "protect"
        S, owns = v.get("S", 1.0), set(v.get("owns", []))
        press = max([-r["planets"][p]["c"] for r in asked.values() if p in r["planets"]] + [0.0])
        flags, why = [], []
        borderline = p not in ("Rahu", "Ketu") and abs(S - 1.0) <= BORDER and verb in ("strengthen", "protect")
        excess = p in ex and (press > 0.15 or 1 in owns)                # B1: only a planet that bears on the questions
        if excess and verb != "calm":                                   # a calmed planet keeps its calming prayer
            verb = "channel"
        if excess:
            why.append("the client's own words show too much of it (" + ", ".join(ex[p]) + ")")
        if borderline:                                                  # B2
            flags.append("birth_time_check")
            why.append(f"its strength is at the enough line (S {S:.2f}); a small birth-time error could flip it")
        if verb == "strengthen" and net:                                # B5
            if net.get(p, 0) < 0:
                verb = "protect"; flags.append("cross_area_block")
                why.append("building it would pull more life areas down than up")
            elif owns & DUSTHANA and not owns & {1, 5, 9}:              # a trikona lord that also owns a dusthana may still be built
                verb = "protect"; flags.append("dusthana_block")
                why.append("it rules a 6th, 8th or 12th house, so building it builds those too")
        # B3 dose
        if verb == "strengthen":
            gap = 1.0 - S
            dose = "conduct" if gap < DOSE_STRENGTHEN[0] else "practice" if gap < DOSE_STRENGTHEN[1] else "practice+weekly"
        elif verb == "calm":
            dose = "conduct" if press < DOSE_CALM[0] else "practice" if press < DOSE_CALM[1] else "practice+weekly"
        else:
            dose = "conduct"                                            # channel / protect: living it well is the remedy
        if borderline and dose != "conduct":
            dose = "conduct"
        own = p in lords and verb == "calm"                              # B4
        if own:
            why.append("it also rules or signifies what you asked about, so it is calmed by prayer only, never by giving its things away")
        out[p] = {"action": verb, "dose": dose, "prayer_ok": dose != "conduct" and not (excess and verb != "calm"),
                  "daan_ok": dose == "practice+weekly" and verb == "calm" and not own,   # giving a planet's things away weakens it: only for planets being calmed (owner, 12 Dec 2026)
                  "need": round((1.0 - S) / DOSE_STRENGTHEN[1] if verb == "strengthen" else press / DOSE_CALM[1] if verb == "calm" else 0.0, 2),
                  "excess": ex.get(p, []) if excess else [], "borderline": borderline, "own_lord": own,
                  "pressure": round(press, 2), "S": round(S, 2), "net": round(net.get(p, 0.0), 2),
                  "flags": flags, "why": why}
    # B6 friend / enemy between a built planet and a calmed one: the larger need keeps its prayer
    built = [p for p, d in out.items() if d["action"] == "strengthen" and d["prayer_ok"]]
    calmed = [p for p, d in out.items() if d["action"] == "calm" and d["prayer_ok"]]
    for p in built:
        fr, en = NAT_FRIENDS.get(p, (set(), set()))
        for q in calmed:
            if q in fr or q in en:
                need_p, need_q = out[p]["need"], out[q]["need"]               # same scale: share of the top dose band
                lose = p if need_p < need_q else q
                rel = "friend" if q in fr else "enemy"
                out[lose]["prayer_ok"] = False
                out[lose]["flags"].append("friend_enemy")
                out[lose]["why"].append(f"{p} would be built while its natural {rel} {q} is calmed; the larger need keeps the prayer")
    return out


def practice_order(cards, dec):
    """B7: which cards keep their prayer, at most MAX_PRACTICES, larger need first"""
    ok = [c for c in cards if c.get("worship") and dec.get(c["planet"], {}).get("prayer_ok", True)]
    ok.sort(key=lambda c: -dec.get(c["planet"], {}).get("need", 0))
    return [c["id"] for c in ok[:MAX_PRACTICES]]
