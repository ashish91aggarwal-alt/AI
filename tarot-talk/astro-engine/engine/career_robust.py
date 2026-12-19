"""Stable versus uncertain career conclusions under birth-time uncertainty (audit part 3, 2026-12-19).

Measured before this module (150 random charts, birth time moved -15..+15 min in 5-minute steps): a line keeps its
verdict at every shift for 67% of line-chart pairs, the first place stays the same in only 32% of charts, and the
strongest work planet stays the same in 48%. So a single ordered list overstates what the chart can say.

robust_recommendation() re-runs the reading over the stated birth-time uncertainty and sorts every conclusion into:

  stable        the same at every time in the window: safe to state
  uncertain     changes inside the window: stated as "depends on the exact birth time", never as a finding

Part 4: it never names a first choice (that depends on the catalogue), and a conclusion must also survive the
alternative readings and weight changes in work_profile.robust. Nothing here adds a rule or a weight. The window should match how
precise the client says the time is: an hour-rounded time (most Gauquelin times that carry a local clock time) needs +-30 min or more.
"""
from __future__ import annotations

from evidence import shift

TIER = {"good": 0, "okay": 1, "not now": 2, "avoid": 3, "never": 4, "not assessable": 5}


def default_window(b) -> int:
    """Birth-time window to check when the intake gives none (audit part 3, review 3).
    A time on the hour is usually rounded (69% of Gauquelin times with a local time are on the hour), so check +-30 min;
    any other time gets +-15. This is a practical default, not a rule from a text."""
    return 30 if getattr(b, "minute", None) == 0 else 15


def robust_recommendation(b, on: str, uncertainty_min: int = 15, step: int = 5, debt: bool = False) -> dict:
    """Since part 4 a wrapper over work_profile.robust: a conclusion must hold at every birth time in the window AND
    under every alternative reading and weight change. There is no first choice across occupations (no such key):
    the first place depends on which occupations are listed, the chart does not."""
    import work_profile as WP
    R = WP.robust(b, on, uncertainty_min, step)
    rec = R["recommendation"]
    O = R["occupations"]
    lines = {k: {"verdicts": sorted(x["verdicts"], key=lambda v: TIER.get(v, 9)), "stable": x["stable"],
                 "worst": max(x["verdicts"], key=lambda v: TIER.get(v, 9)), "best": min(x["verdicts"], key=lambda v: TIER.get(v, 9)),
                 "breaks_on": x["breaks_on"], "share_same": x["share_same"]} for k, x in O.items()}
    wp = rec["work_planets"]
    # role assessment coverage rule (19 Dec 2026): an occupation read on under half of its essential duties gets no
    # verdict, however stable; it is named as withheld, not as supported
    thin = sorted(k for k, x in rec.get("occupations_supported_partial_scope", {}).items()
                  if (lambda a, n: 2 * a < n)(*map(int, x["read_on"].split()[0:3:2])))
    shown = [k for k in rec["occupations_supported"] if k not in thin]
    if rec["traits_supported"] or rec["occupations_supported"]:
        say = ("these hold at every birth time in +-%d min and under every alternative reading: work characteristics %s; "
               "occupations that express them %s (unordered, no first choice)"
               % (uncertainty_min, ", ".join(rec["traits_supported"]) or "none", ", ".join(shown) or "none")) + (
              "; these rest on an optional convention layer: " + ", ".join(f"{k} ({'/'.join(v)})" for k, v in rec["depends_on_layer"].items())
              if rec["depends_on_layer"] else "") + (
              "; read only on part of their defining characteristics (not a full fit): " +
              ", ".join(f"{k} ({x['read_on']})" for k, x in rec["occupations_supported_partial_scope"].items() if k not in thin)
              if [k for k in rec.get("occupations_supported_partial_scope", {}) if k not in thin] else "") + (
              "; judgement withheld (under half of their essential duties can be read): " + ", ".join(thin) if thin else "")
    else:
        say = R["say"]
    return {"uncertainty_min": uncertainty_min, "step_min": step, "times": R["times"],
            "stable_good": rec["occupations_supported"], "good_at_some_times_only": rec["occupations_depend"],
            "stable_avoid": sorted(set(rec["occupations_against"]) | {k for k, x in O.items() if x["stable"] and x["verdict"] == "never"}),
            "traits_supported": rec["traits_supported"], "traits_limited": rec["traits_limited"],
            "depends_on_layer": rec["depends_on_layer"],
            "stable_good_full_scope": rec.get("occupations_supported_full_scope", []),
            "stable_good_partial_scope": rec.get("occupations_supported_partial_scope", {}),
            "stable_good_withheld_for_coverage": thin,
            "work_planet": wp[0] if len(wp) == 1 else None, "work_planet_candidates": wp,
            "lines": lines, "say": say, "lagna_notes": [], "variants": R["variants"], "layer_effects": R["layer_effects"],
            "grid": f"{len(R['times'])} times x {len(R['variants'])} readings, every {step} min: 'every time' means every grid point",
            "method": R["method"]}
