"""Batch D of the remedy handover (Dec 2026): inputs, money safety, version stamp.

D1  remedies the client already tried are weighed with remedy_eval (same chart, same question); habits the client says
    she overdoes reach the balance layer as her own words; whether she controls her own money is a safety input.
D2  practical-money safety: an emergency buffer comes before any fixed transfer; never borrow or use a credit card to
    keep a saving step or a remedy going; free help first (RBI-mandated Financial Literacy Centres of the lead bank,
    and Centres for Financial Literacy, run free camps and counselling), a paid adviser only if still needed.
    If someone else controls her money, money steps that need her control wait, and the safety line comes first.
D3  every plan carries the engine version and the git commit it was made from.
"""
import os
import re
import subprocess

ENGINE_VERSION = "2026.12-D"          # raise on every remedy-model batch; the git hash pins the exact code
FREE_HELP = ("free help first: your district's Financial Literacy Centre (run by the lead bank) or a Centre for Financial Literacy "
             "gives free counselling, including on debt; a paid adviser only if still needed")
NEVER_BORROW = "Never borrow or use a credit card to keep a saving step or a remedy going."
MONEY_CONTROL_LINE = ("If someone else controls your money, or you feel unsafe, your safety comes first: Women Helpline 181 is free, 24x7; "
                      "call 112 if you are in danger. The money steps here are only for money you decide on yourself.")
TRANSFER = re.compile(r"\b(transfer|move a fixed share|fixed share|automatic|auto-?debit|sip\b|recurring deposit|on the day (your )?(income|salary) arrives)", re.I)
BUFFER = re.compile(r"emergency (fund|buffer)", re.I)
BUFFER_STEP = "Keep a small emergency buffer you can reach first (one month's essentials, built slowly)."

# D1: the intake's "habits I overdo" choices, written as the client's own first-person words (balance.excess_in reads them)
OVERDO = {"shopping": "I spend on shopping", "anger": "I get angry", "overthinking": "I overthink", "overeating": "I overeat",
          "overworking": "I am a workaholic", "phone": "I am on social media all day", "gambling": "I gamble",
          "ego": "my ego clashes with people"}


def version() -> dict:
    """'+local' = made from this commit plus uncommitted changes under tarot-talk/ (same meaning as the JS build stamp)"""
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        h = subprocess.run(["git", "-C", here, "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=5).stdout.strip()
        dirty = bool(subprocess.run(["git", "-C", here, "status", "--porcelain", "--", "../.."], capture_output=True, text=True, timeout=5).stdout.strip())
    except Exception:
        h, dirty = "", False
    return {"engine": ENGINE_VERSION, "git": (h or "unknown") + ("+local" if dirty else "")}


def money_safety(start: dict, keys: list, profile: dict) -> dict:
    """D2 on the arbitrated plan: buffer before a transfer; transfers wait when she does not control her money"""
    if not start:
        return start
    money = any(k in ("savings_retention", "expenses_losses", "money_income", "debt_loans") for k in keys)
    lists = [start.get(k, []) for k in ("once", "daily", "weekly")]
    alltxt = [x for l in lists for x in l]
    no_control = str((profile or {}).get("money_control", "")).lower() == "no"
    held = []
    for k in ("once", "daily", "weekly"):
        keep = []
        for x in start.get(k, []):
            if TRANSFER.search(x) and no_control:      # nothing that moves money she does not decide on herself
                held.append(x)
                continue
            if money and TRANSFER.search(x) and not BUFFER.search(x):   # only money plans have a buffer step
                if not x.lower().startswith("after the emergency"):        # D2: the buffer always comes before a fixed transfer
                    x = "After the emergency buffer is in place: " + x[0].lower() + x[1:]
            keep.append(x)
        start[k] = keep
    if money and not no_control and any(TRANSFER.search(x) for l in (start["once"], start["daily"], start["weekly"]) for x in l) \
            and not any(BUFFER.search(x) for l in (start["once"], start["daily"], start["weekly"]) for x in l):
        start["once"] = [BUFFER_STEP] + start["once"]
    # the buffer step itself comes first in its list
    for k in ("once", "daily", "weekly"):
        start[k] = sorted(start[k], key=lambda x: not BUFFER.search(x))
    if held:
        start.setdefault("later", [])
        for x in held:
            start["later"].append({"text": x, "why": "waits until you decide on this money yourself; talk it through with Sakshi first"})
    fb = start.get("fallback")
    if fb:
        if money and NEVER_BORROW not in fb.get("never", []):
            fb["never"] = [NEVER_BORROW] + list(fb.get("never", []))
    if no_control:                                 # Sakshi's copy only: a printed client report must not show what she answered
        start["money_control_note"] = MONEY_CONTROL_LINE
    return start


PURPOSE = {"savings_retention": "money_debt", "expenses_losses": "money_debt", "money_income": "money_debt", "debt_loans": "money_debt",
           "career_job": "career_job", "business": "business_loss", "marital_harmony": "marital_discord", "marriage_timing": "marriage_delay",
           "children_wellbeing": "children", "education": "education", "mental_health": "mental_peace", "health_physical": "health",
           "legal_matters": "legal_dispute", "property_home": "property_home", "travel_foreign": "foreign_travel", "family_harmony": "family_peace"}


def weigh_tried(b, tried: list, keys: list, today, dec: dict | None = None) -> list:
    """D1: each remedy the client already tried, weighed for this chart and her first question (remedy_eval),
    then checked against this plan's balance decision (a remedy the balance rules out is not kept)"""
    if not tried:
        return []
    try:
        import remedy_eval as RE
    except Exception as e:                                     # the evaluator is optional; never block a reading
        return [{"text": t.get("text"), "result": t.get("result"), "error": f"{type(e).__name__}"} for t in tried]
    purpose = next((PURPOSE[k] for k in keys if k in PURPOSE), "general")
    dec = dec or {}
    out = []
    for t in tried[:5]:
        x = {"text": t["text"], "result": t.get("result")}
        try:
            ev = RE.evaluate(b, t["text"], purpose, today)
        except Exception as e:
            ev = {"error": f"{type(e).__name__}: {e}"[:120]}
        if ev.get("error"):
            x["verdict"] = "could not be weighed: Sakshi will look at it"
        else:
            sc = ev.get("score_out_of_100")
            pv = ev.get("planet_vector") or {}
            top = max(pv, key=pv.get) if pv else None
            d = dec.get(top) or {}
            x.update(score=sc, planet=top, mode=ev.get("mode"))
            helped = t.get("result") == "helped"
            if sc is not None and sc < -20:
                x["verdict"] = ("you felt it helped, but it reads as working against this question: talk it over with Sakshi before stopping"
                                if helped else "works against you for this question: stop it")
            elif ev.get("mode") == "strengthen" and d and d.get("action") != "strengthen":
                x["verdict"] = f"it builds up {top}, which this plan does not build: " + ("talk it over with Sakshi before stopping" if helped else "stop it")
            elif re.search(r"\b(donat|daan|give|feed)", t["text"], re.I) and d and not d.get("daan_ok") and d.get("action") == "calm":
                x["verdict"] = f"this plan calms {top} by prayer only, not by giving its things away: stop the giving"
            elif d.get("excess") and ev.get("mode") in ("strengthen", "propitiate"):
                x["verdict"] = f"your own words show too much {top}; nothing that adds to it: " + ("talk it over with Sakshi before stopping" if helped else "stop it")
            elif t.get("result") == "helped" and (sc is None or sc >= -20):
                x["verdict"] = "you felt it helped and it does no harm here: you may keep it in place of one plan prayer (2 prayers at most)"
            elif sc is not None and sc >= 60:
                x["verdict"] = "fits this chart: you may keep it in place of one plan prayer (2 prayers at most)"
            else:
                x["verdict"] = "weak fit: not needed now"
        if t.get("result") == "worse":
            x["verdict"] = "you felt worse with it: stop it"
        if re.search(r"\b(gem|stone|ruby|pearl|coral|emerald|sapphire|diamond|hessonite|cat'?s eye|neelam|pukhraj|moti|panna|gomed|ratna)\b", t["text"], re.I):
            x["verdict"] = "a gemstone: we never suggest gems; stop wearing it only after talking to Sakshi"
        out.append(x)
    return out
