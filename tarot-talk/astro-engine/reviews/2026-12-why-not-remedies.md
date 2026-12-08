# Why this remedy, and why not the usual ones (owner request, 8 Dec 2026 IST)

Owner: clients hear "wear this gem, give this daan, do this puja" from many astrologers; the report must say, per planet, why we do what we do and why the common remedies for that planet are left out for this chart.

## Research
- Gems amplify a planet; they do not correct it; "when in doubt, no gem" (jagannathhora.com KP risk view; astromitra; jyotisha learn page).
- Daan of a planet's items reduces it; tradition cautions against giving the items of a planet that works for you (common "what not to donate" guidance).
- Softer remedies first: prayer, conduct, small giving where it fits.

## Change
- `engine/remedy_why.py`: reasons per planet from the balance decision (state: calm / channel / at the line / strengthen / strong / left as it is / cross-area block / dusthana block) and faults (a debilitated or combust planet is never called "strong"). Lal Kitab items count as giving only when they are giving (feed, offer, flow, donate).
- `problem_reading.py`: output `why_not`.
- Client copy: new remedy-chapter section "Why these remedies, and not the usual ones" (planets in the remedy week, the ruling planet, the strongest helper; the plan wins over the draft reason). General line: no gems, costly pujas, paid jaap, yantras or rudraksha; feeding animals, oil to Shani, offerings in water count as daan. "How the remedies work" paragraph folded into it; a few trims to stay under 2,600 words (Om 2,596).
- Sakshi's reference: full reasons table for the focus planets; others folded.
- Gate (`guide_gate.checkWhyNot`): gems only as "no <gem> (" in that section (English and Hindi names), section required, other banned words stay banned. Tests: `tests/test_remedy_why.py`, `test_guide_gate.js`.

## Review (independent agent, 2 rounds)
Round 1: approve with changes (6 must-fix: "protect" is not "strong"; reasons vs plan; plan planets; "prayer is enough" when no prayer; wrong day; gate holes) — all fixed.
Round 2: approve with changes (Lal Kitab non-giving items; doubled brackets; plain intro; a reason for "left as it is") — all fixed.
Open (owner): the card layer can say "Support Venus ... strengthens through prayer" where the balance layer says calm; the new section follows the plan, but the two layers should agree (engine issue, not fixed here).

## Gates
All astro-engine tests, sweep 60 (HARD none), intake test, test_model (retro 1, pre-existing), content_gate, client_gate (8 people), test_guide_gate: pass. Plan snapshot before/after: identical.
