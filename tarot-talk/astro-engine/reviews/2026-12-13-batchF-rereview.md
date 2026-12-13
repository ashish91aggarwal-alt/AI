# Batch F re-review (independent, 13 Dec 2026)

Commit under review: 618f1d12 (batch F fixes). HEAD 1be69790 only touches board.json.

**Verdict: FAIL.** About half of the 12 items are properly fixed. But real readings still contain lines that break the balance decision, an area can still end with no remedy, and the new A7 rule both flags lines it should not and misses lines it should.

## Test runs (from astro-engine/)
- `N_CHARTS=5 N_READINGS=15 python3 tests/test_remedy_conflicts.py`: PASS. Completeness 48/50. End-to-end PASS on 15 readings.
- `N_CHARTS=10 python3 tests/test_remedy_conflicts_f.py`: PASS, on 53 lines (was 39).
- Kundli gates: test_model, content_gate, client_gate, test_guide_gate and test_remedy_bank all PASS.
  - Side effect: the gates and make_report.js rebuild dist/kundli_engine.js (BUILD_INFO line), which dirties the tree. I restored it with git checkout.
  - The committed dist still says git "ed106431", so it is stale.
- Both tests read with text "", so no planet is ever in excess. That means A7 never runs in either test.
- Probes are in /tmp/work/rr (p1 to p6), plus the old rx.py, probe2.py, cov.py and fast.py.

## The 12 items
1. **PARTLY.**
   - Fixed:
     - The worry stotra is kept for calmed planets (Hanuman Chalisa or Rin Mochan for "angry + loans"; probe2 charts 0, 3, 6, 8 and 10 are all fine).
     - Over 90 mixed readings (p1), no area came out empty.
   - Still broken: money_income + "I spend too much on shopping, perfume and sweets" leaves `remedies == []` in **6 of 30 charts** (p3 charts 0, 7, 10, 23, 26, 28). Kanakadhara is fed, so the fallback cannot bring it back. The docstring says "else conduct", but there is no code for that.
2. **FIXED.**
   - client.js lets `role === "area_practice"` through.
   - End-to-end through make_report: Hanuman Chalisa or Rin Mochan reaches the client copy where Mars has prayer_ok False (dates 1975-05-04 23:25, 1990-03-03 02:01, 1961-11-26 08:51, Delhi).
3. **FIXED** for jyotish.remedies. "Keep a solid piece of silver" and "Keep a square piece of silver" are now held back or flagged.
   - The same Lal Kitab lines still live on in `faults[].lal_kitab` (see new problem A).
4. **PARTLY.**
   - Clauses are now split on `.` and `;`, so "Never lie; donate green moong" is flagged.
   - Commas are not split: "Avoid shortcuts, give coconut to the river" still passes.
   - The NEG skip is now too wide. These pass:
     - "Donate black sesame on Saturdays, no priest needed"
     - "… without a pandit"
5. **PARTLY.**
   - Audited lines went from 23 to 126 on cov.py. Fault worship/daan and start_with "(X card)" lines are now covered.
   - Still not audited: `faults[].lal_kitab` (strings without a card tag), `areas[].practice`, `life_plan`.
   - A6 is now honestly labelled "audit rule only". There is still no seeded fasting case, and fast.py finds 0 readings with fasting text.
6. **PARTLY.**
   - Fixed:
     - feed dog / crows
     - offer oil at a temple
     - pour oil
     - gift blanket
     - Hindi daan
     - pray / lamp / Hanuman ji
     - the "ring bell" and "carry on" false positives
   - Still missed:
     - "Lal rang pehnein"
     - "Wear red on Tuesdays" (no A3; only A7 catches it)
     - "Float a coconut in a river"
     - "Bury sweets/honey"
     - Hindi "…रखें" keep lines
   - New false positives: HINDI_SUBST matches substrings, so:
     - "until" and "still" contain "til" and count as sesame (Saturn)
     - "toil" contains "oil" and counts as mustard oil
     - "Give your full attention until the work is done" is flagged A1
   - reconcile uses the same `_planet_items`, so it can drop good lines.
   - Test F still has its own GIVE/BUILD regex.
7. **FIXED.** The why is rebuilt.
   - Minor: a protect or channel planet that has a "support" line becomes "Calm X … is calmed in this chart", which is not its decision.
8. **FIXED.** held_back goes into Sakshi's hidden list (seen in c_A and c_B Sakshi guides).
   - Some reasons are unclear, e.g. "balance: Saturn strengthen" for a dropped "Feed crows" line.
9. **PARTLY.**
   - Within the area it is now consistent: Kanakadhara and "Support Venus: Lakshmi" are both held back.
   - The fault card still carries "Lakshmi aarti or Sri Suktam on Fridays" (`faults.worship`) for an excess Venus. A7 flags this in real readings (p1 and p3: 18 of 120 readings have A7 hits).
10. **PARTLY.**
    - The checklist wording is now honest for gochar, A6 and eclipse giving.
    - `reading["traditions"]` (Jaimini ishta, KP deity, eclipses, Kavach / Sundarkand / Pipal) is computed without errors (90/90). But no report shows it: grep finds no consumer in kundli-report/src, and it does not appear in the Sakshi guides.
    - The eclipse giving gate uses any(Sun, Moon) daan_ok, not the Sun for solar and the Moon for lunar eclipses as its comment says.
    - With no problems input, Vastu tips are unchanged.
11. **PARTLY.**
    - Fixed:
      - Jaimini deity table (Saturn is Vishnu, etc.)
      - AK uses 7 karakas
      - "how" names the rule
    - Not fixed:
      - The "strongest occupant" is picked by the highest degree, not by navamsa dignity.
      - kp_deity is still a plain "tier C" with no "reader custom" label.
12. **PARTLY.**
    - The Bhumi/Vastu puja wording is fixed (simple family prayer, optional, nothing costly).
    - Ungated "feeding the needy" is unchanged in classical.inauspicious_birth and in the Gandmool line of remedy_universe.

## New problems introduced
- **A. Fault-card Lal Kitab lines break the balance and contradict held_back.**
  - Fed through audit(): 14 of 60 `faults[].lal_kitab` lines break the balance (p6):
    - "Keep a solid piece of silver" (Mars protect)
    - "Wear a stainless-steel ring" (Mercury calm)
    - "Give milk at a Bhairav temple" (Moon strengthen, no daan_ok)
    - "Visit places of worship" (Moon, no prayer_ok)
  - The Sakshi guide shows them as "Lal Kitab, optional". In c_A the same line, "Mercury in house 12: Wear a stainless-steel ring", is also listed as held back ("Mercury is to be calmed"). That is two decisions in one copy.
- **B. A7 false positives on giving lines.**
  - "Give red lentils (masoor) … on Tuesdays" for an excess Mars and "Give white sweets … to women in need" for an excess Venus are flagged. Giving these away calms the planet.
  - A7 should skip clauses that give things away. Because both tests use no excess text, the tests can neither see these false positives nor the real hits.
- **C. marital_harmony now routes to "marriage".** It gets "Katyayani mantra (for marriage) … for a good match", a prayer for finding a spouse, even when the client is already married and wants harmony (p4).
- **D. Duplicate Hanuman Chalisa in the new legal lens.**
  - The legal stotra and "Calm Saturn/Mars: … Hanuman Chalisa" sit in one area in 11 of 120 readings.
  - The client copy dedupes by planet, but this is untidy in the engine and in the Sakshi copy.
- **E. Minor:**
  - The legal house label for the 8th is "sudden trouble", a mild fear wording if it ever reaches the client.
  - No fear wording or costly items were found in the children/legal output (p1, p4). Santana Gopala and Hanuman Chalisa both carry sensible "alongside a lawyer" / "gentler choice" whys.
- **F. Outside batch F, seen in the probes:**
  - excess_in does not catch "over-shop" or "I shop too much" (only the word "shopping").
  - make_report with `--problems "I get angry very fast and I took loans, I also over-shop"` routes to "Business and trade", not debt.

## Remaining must-fix (max 8)
1. Never leave an area with empty remedies. Add the conduct or calming fallback the docstring promises (money + Venus excess: 6 of 30 empty).
2. Run fault cards through the same decision:
   - Reconcile `faults[].lal_kitab` and `faults[].worship` against balance and excess.
   - Add `faults[].lal_kitab` (with the fault's planet), `areas[].practice` and `life_plan` to `_lines`.
   - Then the Sakshi guide cannot show a line that held_back drops.
3. A7: skip clauses that give things away (a calming daan is not feeding). Add readings with excess text (angry, shopping, sweets) to test_remedy_conflicts.py so that A7 and reconcile's FEEDS path are actually tested.
4. Use word boundaries for HINDI_SUBST ("until"/"still" → til, "toil" → oil). Replace the "black dog"/"crows" → sesame hack with real Saturn/Rahu tags.
5. NEG and clause handling:
   - Split on commas too.
   - Skip only a clause that *starts* with or negates the verb, not any clause containing "no/without".
   - Catch "wear red", "lal rang pehnein", "float a coconut" and "…रखें" (A3/A1).
6. Make test_remedy_conflicts_f.py import its regex and rules from remedy_audit, so there is one definition of a violation.
7. marital_harmony: give a harmony prayer (Gauri-Shankar / Uma-Maheshwara) to married clients, and keep Katyayani only for marriage timing.
8. Either show `reading["traditions"]` in Sakshi's copy or set those checklist rows back to False. Also:
   - Fix the eclipse gate per eclipse type.
   - Choose the ishta among several occupants by navamsa dignity.
   - Label kp_deity as a reader custom.
   - Gate or relabel "feed the needy" (inauspicious birth / Gandmool) as general seva.
