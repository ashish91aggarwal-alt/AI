# Batch F review: remedy audit, reconcile, pickers, checklist (independent reviewer, 13 Dec 2026)

Verdict: **FAIL**. Both tests pass, but the audit cannot see the defects that real readings contain.

## Test runs (from astro-engine/)
- `N_CHARTS=10 N_READINGS=10 python3 tests/test_remedy_conflicts.py`: PASS. Completeness 46/49. "PASS end-to-end" on 10 readings.
- `N_CHARTS=10 python3 tests/test_remedy_conflicts_f.py`: PASS. It checked only **39 remedy lines on 10 charts**, so very little is covered.
- Probe scripts (all in /tmp/work): probe.py (15 charts x 2 areas), probe2.py (12 charts with excess text, debt + money), probe3.py, rx.py (regex cases), cov.py (audit coverage), plan.py, fast.py, rules.py (owner-rule scan).

## Ranked must-fix list
1. **reconcile() drops the worry's stotra and can leave an area with no remedy at all.** `if d.get("excess"): dropped` fires for any excess, including a *calmed* planet whose prayer balance.py explicitly keeps ("a calmed planet keeps its calming prayer"). It also fires when the stotra is not a FEEDS line (Rin Mochan is not in FEEDS["Mars"]). Nothing replaces the dropped stotra.
   - probe2, debt_loans + "I get angry a lot and my temper is bad. I took loans.":
     - charts 0 and 8 end with `remedies == []`. Hanuman Chalisa is held back.
     - chart 3: Mars is calm with prayer_ok True, yet "Rin Mochan Mangal Stotra on Tuesdays." is held back.
     - charts 6 and 10: Rin Mochan is held back and only a Lal Kitab "feed a black dog" line or one Mercury line is left.
   - Fix:
     - Drop a worry stotra only when `d["action"] != "calm"` and `re.search(FEEDS[p], text)`.
     - If an area would end with nothing, put in a calming or conduct line, and never return empty remedies silently.
2. **The client copy undoes the engine's "keep the worry stotra" decision.** In kundli-report/src/client.js:228/231, `prayOk(r.planet)` filters `jd.remedies` with no exception for `role === "area_practice"`. Every worry stotra whose planet has prayer_ok False is hidden from the client as "balance: no prayer for X now". Examples: Rin Mochan when Mars is at dose "conduct" (probe3 chart 7, debt), Kanakadhara when Venus is protect, Aditya Hridayam when Sun is protect or strengthen at conduct dose. So the engine, the audit (A2 exempts area_practice) and the report disagree. That breaks "one decision".
3. **Live A3 violations get past both reconcile and the audit.** Lal Kitab "keep" lines with a multi-word object do not match `keep (a|an|the)?\s*\w*\s*(in|at|on)`:
   - "Lal Kitab, for Mars in your 7th house: Keep a solid piece of silver at home." Mars is calm, prayer_ok False, daan_ok False, own_lord (probe3 chart 7, debt and money).
   - "Lal Kitab, for Saturn in your 8th house: Keep a square piece of silver." Saturn is calm, prayer_ok False (probe chart 7, marriage).
   - Fix: match `\bkeep\b[^.;]{0,40}\b(piece|coin|ball|square|item|object|silver|gold|copper|iron)\b` or tag LK lines with direction in data, not by regex.
4. **The audit skips the whole line on a negation.** `if re.search(r"\b(no|never|not|avoid|instead of)\b[^.]{0,40}\b(give|donat|daan|gem|wear)", low): continue` skips A1–A6 for that line, not just the negated clause.
   - FN: "Never lie; donate green moong" (Mercury calm, daan_ok False) passes.
   - FN: "Avoid shortcuts, give coconut to the river" passes.
   - Fix: split on `[;.,]` and skip only the negated clause.
5. **The audit's coverage is tiny, so "end-to-end" is not true.**
   - `_lines` yields only dicts that have both `text` and `planet`. On real readings that is only `areas[*].jyotish.remedies`, about 6 lines per reading (cov.py: 23 lines audited against about 2,200 string leaves).
   - Not audited:
     - `start_with.once/daily/weekly` (strings such as "Lakshmi aarti or Sri Suktam on Fridays (Venus card)")
     - the fault card `daan` / `worship` strings
     - `life_plan`, `practice`, `optional`
     - the plan_dates fallback text
   - A6 is vacuous. Test section 5 passes `{"pregnant": ...}` only to audit(), not to reading(), and no fasting text reaches any audited field (fast.py: 0 of 24 readings). Test F's fasting check walks dicts only, but start_with lines are strings.
   - Fix: audit the strings that carry a `(Planet card)` tag or `planet` metadata, and seed one reading that is known to contain fasting text.
6. **Regex false negatives and false positives** (rx.py, Saturn/Mars/Mercury calm, prayer_ok False, daan_ok False):
   - GIVE misses:
     - "Feed a black dog on Saturdays"
     - "Feed black urad to crows" (feed is not in GIVE)
     - "Offer mustard oil at a Shani temple" ("offer" counts only as "offer … to the poor/needy/temple/priest")
     - "Pour oil on a Shani idol"
     - "Gift a blanket to the poor"
     - "Float a coconut in a river" (coconut has no Saturn weight of 0.5 or more)
     - "Bury sweets/honey in an earthen pot"
   - Hindi and Hinglish are not seen at all:
     - "Shaniwar ko sarson ka tel daan karein" (sarson is not in SUBSTANCE, which has only 30 English words)
     - "सरसों का तेल दान करें"
     - "Lal rang pehnein"
   - PRAY has no `pray|prayer|aarti|diya|lamp|paath|path`. "Pray to Hanuman ji", "Light a lamp for Hanuman" and reconcile's own "Calm Ketu: Ganesha on Tuesdays or Saturdays." all look like non-prayer to A2.
   - KEEP false positives:
     - "Ring the temple bell on Thursdays" (A3)
     - "Carry on with your work steadily" (A3)
     - the real plan line "Say no to new responsibilities you cannot carry (Saturn card)" (A3)
   - FAST would false-flag "fast food" and "as fast as".
   - Test F uses a different GIVE and BUILD regex from the audit, so the two tests do not agree on what a violation is.
7. **The rewritten line carries a "why" that contradicts it.** reconcile turns "Support X" into "Calm X: deity" but keeps the old why and adds to it. Real output (probe3 chart 3, money): "Calm Jupiter: … Thursdays." with why "…Jupiter rules what you asked about, so tradition strengthens it through prayer rather than giving its things away. No giving away of its things here…". The reverse (calm turned to Support for a strengthen planet) keeps "tradition calms it through prayer only". The why must be rebuilt.
8. **held_back is never shown anywhere.** A grep over all .py and .js files finds no consumer. Sakshi's copy cannot see what reconcile removed or why, which undercuts the checklist item "Why common remedies are left out" (marked True). Add it to Sakshi's hidden list with the balance reason.
9. **Excess Venus is handled inconsistently within one area.** With "I do too much shopping and buy luxury things", "Kanakadhara Stotram or Sri Suktam" is held back, but "Calm Venus: Lakshmi (Sri Suktam) on Fridays." is kept in the same area (probe2 chart 4). balance.FEEDS["Venus"] lists `lakshmi|suktam|kanakadhara`. The audit never checks FEEDS or excess, so it cannot catch this.
10. **Checklist True flags that the code does not really do:**
    - "Jaimini ishta devata (12th from Karakamsha)", "Jaimini Atmakaraka deity (remedy_universe.jaimini_deities)", "KP cusp sub-lord deity prayer (kp_deity)": the functions exist, but no reading, report or test calls them. A grep across the repo finds them only in remedy_universe.py and the remedy_bank.csv catalogue.
    - "Navagraha kavach", "Sundarkand", "Pipal worship (Saturday)" (EXTRA_PRACTICE), and "eclipse days (ECLIPSE_PRACTICE)": catalogue rows only, never given to a client.
    - "Gochar remedies (plan_dates.triggers)": triggers gives re-check dates and wording, not remedies.
    - "End-to-end audit covers plan_dates lines inside the reading": false, see item 5.
    - "kundli report Vastu/worship now follow balance (report.js, client.js)": only partly true, see item 2. Also, when there is no problems input (XB is empty), every Vastu tip is still given.
    - "Conflict test: fasting vs client health profile (A6)": vacuous. "Conflict test … daan only when daan_ok, end-to-end (A1)": limited to 30 English substance words.
    - ECLIPSE text says "if your chart allows giving (balance check)", but no code applies that gate.
11. **Jaimini ishta devata.** The core rule is right: AK's navamsa = Karakamsha, then the 12th sign from it in D9, an occupant decides (Rahu and Ketu included), otherwise the sign's lord. This matches the standard method ([jagannathhora.com/ishta-devata](https://jagannathhora.com/ishta-devata/)). Gaps:
    - With several occupants the code takes the first in chart list order. The tradition takes the strongest, mainly by navamsa dignity.
    - The deity comes from the generic PLANET table (for Saturn: "Shani; Hanuman; Bhairav"). Jaimini's own list is: Sun Shiva, Moon Gauri, Mars Skanda, Mercury Vishnu, Jupiter Samba Shiva, Venus Lakshmi, Saturn Vishnu, Rahu Durga, Ketu Ganesha. So the "ishta_deity" for Saturn is wrong for this rule.
    - Some readers compare Saturn with Rahu for Aquarius and Mars with Ketu for Scorpio and take the stronger. That is optional; the current lord-only choice is defensible.
    - The 6th from Amatyakaraka in D9 is a separate, later reading (work or palana devata), not ishta. Strongest-planet methods are not the Jaimini rule. Neither is needed, but the "how" string should say which rule was used.
    - The AK should come from Sun to Saturn only (7-karaka scheme), unless the engine deliberately uses 8.
    - kp_deity (the deity of the cusp sub-lord) is not established KP practice. Tier C is the right label, and it should be labelled as a reader custom.
12. **Owner rules** (rules.py scan of 10 readings plus code read):
    - No gems, no fear wording and no building changes found. The Vastu tips are "keep clean, fix leaks" only.
    - Ungated giving:
      - classical.inauspicious_birth gives "feeding the needy" to everyone.
      - DOSHA "Gandmool / Gandanta birth" gives "Feed the needy on that day" to everyone.
      - Neither is gated by daan_ok, which goes against "daan only when calming". It is mild because it is food, not a planet's substance, but it should follow the gate or be labelled as general seva.
      - inauspicious_birth also names "the chapter's shanti puja only if the family wishes it". That is acceptable as written (not required), but it is consultant-only and must not reach the client copy.
    - Costly puja (pre-existing, not batch F): the property practice "Bhumi / Vastu puja before purchase or move (on a chosen muhurta)" is a priest puja. It should read "simple home prayer, no paid puja needed".

## Other notes
- 18 of 30 areas in probe.py have no jyotish block at all, because JD.diagnose returns None for children, marital_harmony, mental_health, legal and health. This is not reconcile's fault, but those areas rely only on the DOMAINS practice lines.
- Lagna gandanta: the window is ±3°20' (one navamsa) around the water–fire junctions. That is the usual consultant-view width. It is consultant-only (factors.py), which is right.
- Hanuman Chalisa as the debt fallback is sound. It is exactly the calming Mars prayer, and that is why dropping it for an "angry" client (item 1) is backwards.
