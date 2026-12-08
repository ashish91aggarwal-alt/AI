"""Outcome store (remedy handover D4, Dec 2026): day-1 and day-30 numbers per remedy and chart pattern, so later
plans can rank remedies by what actually helped. Consented only, and pseudonymous: no name or birth details are stored,
but a plan code plus the chart pattern could be traced back by someone holding Sakshi's guide, so the guide files stay
private and no code-to-client list is ever kept in the repo.

What is stored: a random plan code, the engine version, and the chart PATTERN (lagna sign, Moon sign, running
major/sub-period lords, the asked life areas with their tones, and each planned remedy as planet + action + kind).
Never stored: name, birth date, time or place, the client's words, contact details.
Where: a private folder OUTSIDE the repo (env TT_OUTCOMES_DIR, default ~/.tt-private/outcomes). The repo is public;
this module refuses to write inside it.

CLI:
  python3 outcomes.py checkin --code TT-ABC123 --day 30 --before "6,4" --after "4,3" --done 0.8 [--measure 5]
  python3 outcomes.py summary            # per remedy pattern: count and mean change (lower rating = better)
"""
import argparse
import json
import os
import secrets
import sys
from datetime import date

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ALPH = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def store_dir() -> str:
    d = os.path.normcase(os.path.realpath(os.path.expanduser(os.environ.get("TT_OUTCOMES_DIR", "~/.tt-private/outcomes"))))
    repo = os.path.normcase(os.path.realpath(REPO))
    try:
        inside = os.path.commonpath([d, repo]) == repo
    except ValueError:                                   # different drives (Windows): not inside
        inside = False
    if inside:
        raise RuntimeError("outcome store must be outside the (public) repo")
    os.makedirs(d, exist_ok=True)
    return d


def new_code() -> str:
    return "TT-" + "".join(secrets.choice(ALPH) for _ in range(6))


def pattern(out: dict, ctx: dict) -> dict:
    """the anonymised chart pattern and the remedies in the plan (no birth details, no words)"""
    v = ctx["r"]["chart"]
    md, ad = (out.get("period_lords") or [None, None])[:2]
    rem = []
    for c in out.get("faults", []):
        d = c.get("balance") or {}
        if c.get("worship_in_plan") in ("once", "daily", "weekly", "monthly"):
            rem.append({"planet": c["planet"], "action": d.get("action"), "kind": "prayer"})
        if any(x.get("in_plan") in ("once", "daily", "weekly", "monthly") for x in c.get("remedies", [])):
            rem.append({"planet": c["planet"], "action": d.get("action"), "kind": "conduct"})
        if c.get("daan"):
            rem.append({"planet": c["planet"], "action": d.get("action"), "kind": "daan"})
    return {"lagna": v["lagna"]["sign"], "moon": ctx["P"]["Moon"]["sign"], "md": md, "ad": ad,
            "areas": [{"key": a["key"], "tone": a.get("tone"), "client_says_hard": bool(a.get("mismatch"))} for a in out.get("areas", [])],
            "remedies": rem}


def _append(name, rec):
    with open(os.path.join(store_dir(), name), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def record_plan(code: str, pat: dict, version: dict, consent: bool) -> bool:
    if not consent:
        return False
    _append("plans.jsonl", {"code": code, "made": date.today().isoformat(), "version": version, "pattern": pat})
    return True


def record_checkin(code: str, day: int, before: list, after: list, done: float | None, measure: float | None, consent: bool = False) -> bool:
    if not consent:
        return False
    _append("checkins.jsonl", {"code": code, "day": int(day), "before": before, "after": after, "done": done, "measure": measure,
                               "on": date.today().isoformat()})
    return True


def summary() -> dict:
    d = store_dir()
    plans = {}
    for line in open(os.path.join(d, "plans.jsonl"), encoding="utf-8") if os.path.exists(os.path.join(d, "plans.jsonl")) else []:
        r = json.loads(line); plans[r["code"]] = r
    agg = {}
    for line in open(os.path.join(d, "checkins.jsonl"), encoding="utf-8") if os.path.exists(os.path.join(d, "checkins.jsonl")) else []:
        c = json.loads(line)
        p = plans.get(c["code"])
        if not p or not c["before"] or not c["after"]:
            continue
        change = sum(c["after"]) / len(c["after"]) - sum(c["before"]) / len(c["before"])
        for r in p["pattern"]["remedies"]:
            k = f"{r['planet']}/{r['action']}/{r['kind']}"
            a = agg.setdefault(k, {"n": 0, "sum": 0.0, "done": 0.0})
            a["n"] += 1; a["sum"] += change; a["done"] += c.get("done") or 0
    return {k: {"n": a["n"], "mean_change": round(a["sum"] / a["n"], 2), "mean_done": round(a["done"] / a["n"], 2)} for k, a in sorted(agg.items())}


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("checkin")
    c.add_argument("--code", required=True); c.add_argument("--day", type=int, default=30)
    c.add_argument("--before", required=True); c.add_argument("--after", required=True)
    c.add_argument("--done", type=float); c.add_argument("--measure", type=float)
    c.add_argument("--consent", action="store_true", help="required: the client ticked the anonymous-numbers box")
    sub.add_parser("summary")
    a = ap.parse_args(argv)
    if a.cmd == "checkin":
        nums = lambda s: [float(x) for x in s.split(",") if x.strip()]
        if not a.consent:
            print("not saved: --consent is required (the client must have ticked the anonymous-numbers box)"); return 1
        record_checkin(a.code, a.day, nums(a.before), nums(a.after), a.done, a.measure, consent=True)
        print("saved")
    else:
        print(json.dumps(summary(), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
