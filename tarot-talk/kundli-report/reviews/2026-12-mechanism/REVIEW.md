# Review: periods at three levels and each planet's working (9 Dec 2026)

Owner's request: periods first (mahadasha, sub-period, pratyantar), what they do to the chart, then per planet: behaviour, houses ruled,
conjunctions, drishti cast and received, dashas it runs, how we treat it (DO / options / left out with reasons), expected result,
channel, and the system each remedy comes from.

Built: `astro-engine/engine/planet_mechanism.py` (data, in `report_pack`), `kundli-report/src/mechanism.js` (two Part 2 chapters),
`--scope remedy` (Part 1 plan + the two chapters + doshas, Lal Kitab, numbers, remedy catalogue). Test: `astro-engine/tests/test_planet_mechanism.py`.

Independent review (separate helper, not the author):
- Round 1: APPROVE WITH FIXES. Astrology checks clean (drishti offsets and houses, received aspects, conjunction symmetry,
  pratyantar continuity and lengths). Must-fix: dangling references in remedy scope, planet cards' DO lines differed from Part 1,
  period treatment clashed with planet verdicts, garbled role wording, remedy scope without questions, threshold range.
- Round 2: all six fixed; two wording items (drishti note, "and"-joined area names) fixed after.

Gates after the change: client_gate PASS, content_gate PASS, test_guide_gate PASS, test_model 0 mismatches in lagna, sign, house,
nakshatra, dasha lord; test_planet_mechanism PASS.

Known limits: period readings come from the timeline model (dasha lords x relevance x net effect, plus slow transits); the owner's
blind test found dasha timing no better than chance, so the report keeps it as traditional guidance. Health, mind and children are
never read by period.
