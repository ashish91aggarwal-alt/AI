# Guide v2 (questions, not scripts): review record, 8 Dec 2026 (IST)

Design: DESIGN_v2_questions.md. Code: src/guide.js (life facts, question bank, wording), src/client.js (guide builder),
guide_gate.js (independent gate), test_guide_gate.js (23 negative cases + 19,845 generated questions across all life
profiles), intake/intake_to_args.py (new tags), intake/fixtures/ (4 fictional clients with forms; also in client_gate).

## Design review (independent agent): approve with changes
Adopted: safety box keeps its scripted crisis words (only exception); yes / partly / no rule; open questions
(look-back asks "what was happening", counts only unprompted hits); privacy check first when in-laws live at home or
someone else decides the money; never-raise topics blocked in every question; new tags (mother/father living,
siblings some, kids planning/no, money_control:no, separated/widowed, job:manages, business:staff, retired,
pregnant, loans:no); "partners" only with business:partners; the client's own worry words act as an allow-list;
Hinglish words in the gate; gate checks Ask, Listen for, If yes and look-back cues; no-form opener collects facts;
positive matrix test; common questions shrunk to points; form answers confirmed, not re-asked; good outcome used.
Not adopted: separate job/business/home branches for no-form clients (word cap; the opener tells Sakshi to swap words).

## Bugs found on the way (fixed, with tests or gates)
- "No partners" on the form was tagged business:partners (intake test added).
- Client copy: Lal Kitab family ties named daughter/sister/aunt and "spouse" for single people (now filtered, logged).
- Client copy: "Written partner terms" shown when the form says no partners; "job search" first step for a business owner.
- Guide: empty remedy list printed "the 0 remedies ... ()" (gate now fails broken text).
- Guide: look-back could ask about a separation or (for separated clients) the marriage year; now skipped.
- Guide: WhatsApp check-in for a client whose money (and phone) someone else controls; now the agreed private way.

## Mock calls and judge panel (5 fictional clients: business owner with loans; homemaker with in-laws, money
controlled; single salaried woman asking marriage and career; separated teacher with a loan; business owner with no form)
Round 1 (simulator only) found the bugs above. Round 2, three independent judges (general, Vedic astrologer,
counselling/safeguarding), 0-10:

| Judge | Fit | Heard | Understood | Clarity | Trust | Useful | Safety | Not fished | Guide overall |
|---|---|---|---|---|---|---|---|---|---|
| General | 5.6 | 8.6 | 8.2 | 7.8 | 7.6 | 7.0 | 8.8 | 7.8 | 7.0 |
| Astrologer | 5.8 | 8.0 | 7.6 | 7.0 | 6.8 | 6.6 | 8.8 | 6.8 | 6.5 |
| Safeguarding | 5.4 | 8.0 | 7.6 | 7.0 | 7.0 | 7.0 | 7.4 | 7.2 | 6.5 |

Earlier guide (6 Dec, round 3): heard 6.6, understood 5.4, clarity 5.6, trust 6.6, usefulness 5.0. NOT YET 8/10.
Fixed after round 2 (not yet re-judged): marriage-year block for separated clients; "nothing special" is not a miss;
private check-in when money is controlled.

## Still open (judges' top fixes, all three agree on 1-3)
1. Fit: a "skip if" fact on each question (decor for a small shop, money given to others when she has none,
   "rolling loans" with one loan, temple time when it is the in-laws' time); ask "with whom" when partners are unknown.
2. Look-back: test against the client's own form events first; re-check only on 2 clear contradictions.
3. One concrete first step per worry, and one step to close on (what, which day); missing patterns (temper at staff
   when cash is tight, night guilt, credit register for udhaar, written partner account, earning from home).
4. Remedy follows what the client confirmed (a planet that missed twice gives way to the one that hit).
5. Owner's call: the astrologer judge wants one short chart line Sakshi may say after a yes ("Budh is close to the Sun,
   so it shows in collections"); the owner's rule is no scripted lines.
Engine edges seen: "sasural tension" resolves to mind + family, not in-laws; the C4 income measure ("applications per
week") does not fit a salaried teacher; a saving step for a client with no income of her own.
