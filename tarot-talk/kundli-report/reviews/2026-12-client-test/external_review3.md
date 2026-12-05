# External review 3: client copy (engine v1.3.0, Dec 2026)

Read: hard rules, review 2, client copies of Neha, Priya and Rohit (5, 6 and 6 pages), the head of Rohit's Sakshi copy, src/client.js, client_gate.js.

## Fixes 1-8
1. **Phase line plus "no date": MET.** There is no next-phase verdict. The "not a date… I cannot tell you when a problem will clear" line is on every copy, and there is no page-1 timing for health or marriage. **Leak:** Neha's "Months ahead" still lists Love "lighter months Jun, Dec; slower Jan, Apr, Aug". That is marriage timing through the back door, because the code drops only the Health column.
2. **"Tradition reads" / partner trouble: MET.** The trim leaves a stub, though: "Focus on losses."
3. **Gate checks: PARTLY.** The step-count check and the page-1 timing check are in. The gate still does not catch repeats inside one card, has no page-count check (only a 2600-word cap), does not check the months grid, and does not scan the Sakshi copy.
4. **Silver chain / gem label: PARTLY.** The gem list is now labelled "never advice", so that part is met. The Sakshi copies still say "wear a silver chain (costs a little)" (Rohit) and "drink water from a silver glass" (Neha).
5. **Log every drop: PARTLY.** Months, steps past a card's cap and page-1 timing are now logged. Still not logged: plan items past 3 per column (`pl[k].length >= 3) continue`) and remedies past 2 (`break`).
6. **"Why these steps" / owner sign-off: PARTLY.** The line is present, though generic. There is no record of owner sign-off for the mother-in-law tips or the silent mantra.
7. **One plain paragraph per worry: NOT MET.** The cards are a label, one template sentence ("Patience and a practical plan work best here.") and two steps. At 5-6 pages the copies are still thin for ₹499.
8. **Real two-person phone read: NOT MET.** reread3.md is a mock read. **Only the owner can do this:** two real non-astrologers reading on a phone.

## Hard-rule check
- No death, disease or divorce lines, no "you will", no gems, pujas or costly remedies. "Never borrow" is present.
- Care lines, Tele-MANAS/112, the honesty note and the CTA (70429 07118, ₹99) are on all three copies.
- No silent loss of content, apart from the unlogged caps in fix 5.
- **New bug:** the Sakshi copy's "What the client copy says" prints `null` on every card (Rohit and Neha). The cause is `short: null` in client.js. The gate's null check runs only on the client copy.

## Risky lines
- Neha: "Getting married, delays: This area asks more effort from you than most." A verdict with no why.
- Neha: "If-then plans for the daily work habit you keep missing." She named no habit. This was flagged in review 2 and is still there.
- Neha: "Work on your own health, finances and habits now". This is filler, placed as a marriage step.
- Neha: "Give sweets or red lentils to workers on Tuesdays". It does not fit her questions.
- Rohit: "Business… Expect slower results here… Focus on losses." On page 1, two lines of "asking more effort… till May 2028" hit hard for a stressed debtor.
- Priya: "Talk over any in-law worry with your husband or wife first". A template that does not fit her.
- Priya: "A meditation programme, about 2-3 hours a week". A heavy page-1 step.

## Verdict: SHIP AFTER FIXES
1. Drop the Love/marriage column from "Months ahead" too, and add a gate check for it.
2. Fix the `null` summary in the Sakshi copy, and run the banned-word and null checks on it.
3. Delete the silver chain and silver glass remedies from the Sakshi copy.
4. Log the plan-cap and remedy-cap drops.
5. Remove the "habit you keep missing" line, the filler marriage step and the "husband or wife" wording. Fix the "Focus on losses." stub.
6. Add one plain, chart-linked paragraph per worry (stay within about 10 pages), including a warm marriage paragraph for Neha.
7. Gate: catch repeats inside a card, and add a page-count check.
8. Owner: sign off on the mother-in-law tips and the silent mantra, and run the real two-person phone read before launch.
