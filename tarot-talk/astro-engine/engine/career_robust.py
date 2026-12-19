"""Stable versus uncertain career conclusions under birth-time uncertainty (audit part 3, 2026-12-19).

Measured before this module (150 random charts, birth time moved -15..+15 min in 5-minute steps): a line keeps its
verdict at every shift for 67% of line-chart pairs, the first place stays the same in only 32% of charts, and the
strongest work planet stays the same in 48%. So a single ordered list overstates what the chart can say.

robust_recommendation() re-runs the reading over the stated birth-time uncertainty and sorts every conclusion into:

  stable        the same at every time in the window: safe to state
  uncertain     changes inside the window: stated as "depends on the exact birth time", never as a finding

It names a first choice ONLY when the first place (ties shared) is the same at every time; otherwise it gives the set
of lines that are 'good' at every time, unordered, and says the order cannot be decided from this birth time.
Nothing here adds a rule or a weight: it only re-reads career_fit at nearby times. The window should match how
precise the client says the time is: an hour-rounded time (most Gauquelin times that carry a local clock time) needs +-30 min or more.
"""
from __future__ import annotations

from evidence import shift

TIER = {"good": 0, "okay": 1, "not now": 2, "avoid": 3, "never": 4}


def default_window(b) -> int:
    """Birth-time window to check when the intake gives none (audit part 3, review 3).
    A time on the hour is usually rounded (69% of Gauquelin times with a local time are on the hour), so check +-30 min;
    any other time gets +-15. This is a practical default, not a rule from a text."""
    return 30 if getattr(b, "minute", None) == 0 else 15


def robust_recommendation(b, on: str, uncertainty_min: int = 15, step: int = 5, debt: bool = False) -> dict:
    import career_fit as CF
    shifts = sorted({0, -uncertainty_min, uncertainty_min, *range(-uncertainty_min, uncertainty_min + 1, step)}) if uncertainty_min else [0]
    runs, notes = {}, []
    for m in shifts:
        bb = shift(b, m) if m else b
        # each time is read exactly as the report reads the given time (with its own +-TIME_WINDOW check), so the
        # robust result can never contradict the displayed verdicts (review 1, part 3: window 0 used a different scale)
        cf = CF.career_fit(bb, on, debt=debt)
        rows = cf["work"]
        pf = cf["planets"]
        notes += [f"at {m:+d} min: {n}" for n in cf.get("notes", []) if "lagna" in n]
        runs[m] = {"verdict": {r["key"]: r["verdict"] for r in rows}, "top": sorted(CF.top_group(rows, 1)),
                   "top3": sorted(CF.top_group(rows, 3)), "planet": max(pf, key=lambda p: (pf[p]["z"], p))}
    keys = list(runs[0]["verdict"])
    lines = {}
    for k in keys:
        vs = [runs[m]["verdict"][k] for m in shifts]
        lines[k] = {"verdicts": sorted(set(vs), key=TIER.get), "stable": len(set(vs)) == 1,
                    "worst": max(vs, key=TIER.get), "best": min(vs, key=TIER.get)}
    stable_good = sorted(k for k, x in lines.items() if x["stable"] and x["best"] == "good")
    maybe_good = sorted(k for k, x in lines.items() if not x["stable"] and x["best"] == "good")
    stable_avoid = sorted(k for k, x in lines.items() if x["stable"] and x["worst"] in ("avoid", "never"))
    tops = {tuple(runs[m]["top"]) for m in shifts}
    planets = {runs[m]["planet"] for m in shifts}
    first = list(next(iter(tops))) if len(tops) == 1 else None
    if first:
        say = "first choice holds at every birth time in the window: " + ", ".join(first)
    elif stable_good:
        say = ("the order cannot be decided from this birth time; these lines are 'good' at every time in the window: "
               + ", ".join(stable_good))
    else:
        say = "no line is 'good' at every birth time in the window: the career ranking cannot be relied on for this chart"
    return {"uncertainty_min": uncertainty_min, "step_min": step, "times": shifts,
            "first_choice": first, "first_choice_stable": bool(first),
            "stable_good": stable_good, "good_at_some_times_only": maybe_good, "stable_avoid": stable_avoid,
            "work_planet": next(iter(planets)) if len(planets) == 1 else None,
            "work_planet_candidates": sorted(planets),
            "lines": lines, "say": say, "lagna_notes": notes,
            "grid": f"{len(shifts)} times, every {step} min: 'every time' means every grid point, not every minute",
            "method": "career_fit re-read at each time in the window (no smoothing, no new weights); a conclusion is "
                      "stated only if it is the same at every time"}
