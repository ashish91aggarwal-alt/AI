# No-miss reading system (plan, 2026-12-11)

## Problem (owner)

- Readings skip facts that were in the chart all along: house lords, nakshatra lords, yogas the engine itself found.
- Readings lean towards whatever was discussed in the chat. If something comes up in chat, it appears in the report; if it never comes up, it is missed, even when it matters (for example, debt settlement).
- What gets missed is often worth more than what gets delivered.

## Principle

A reading is built from two fixed lists, never from the conversation.

- **Chart facts** are the same for every chart: every planet, house, varga, yoga, timing system and other system.
- **Situation facts** come from the intake: debt, stock, lenders, partners, family, skills, capital, age and place. Every situation fact switches on fixed report sections and questions.

The chat can add to these lists. It can never remove anything from them.

## Layers and gates

1. **Situation layer** (`coverage.situation_items`).
   - Each intake fact maps to required sections.
   - Example: debt = yes requires:
     - a list of the debts
     - a settlement and negotiation plan
     - timing windows for lender talks
     - the order in which to repay
     - legal rights (RBI OTS / restructuring)
     - a "no new borrowing" rule
   - Example: stock = yes requires a stock clearance plan and a cash-release timeline.
2. **Chart layer** (`coverage.coverage`). Covers every fact for the domains in play: 147 for career on a typical chart.
3. **Declaration.**
   - The model or report declares each fact id as either `used` or `no effect: <reason>`.
   - `check()` lists anything left out, and the report is blocked until that list is empty.
4. **Blind reading.**
   - A fresh agent gets only the birth data, the case profile and the question. It never sees the chat.
   - Anything it raises that the report lacks is added.
5. **Attack round.**
   - Three hostile reviewers attack the report: classical Parashari, other systems (KP, Lal Kitab, Jaimini, numerology), and real life (market facts with sources).
   - Each finding is fixed, then the model is rerun.
6. **Contradiction tests.**
   - No advice may contradict other advice. Example: a planet that is "avoid in every form" cannot lead a suggestion.
   - When two engine layers disagree (for example, the month view says "Feb better" but the dasha says "care"), the report must name both and explain which one to follow.
7. **Robustness.**
   - Every score is reported only after random changes to the weights, planet fitness, mappings and skills.
   - Ties are reported as ties.
8. **Plain-language gate.** A list of banned words; every technical word is explained where it appears.
9. **Lessons become tests.** Every miss the owner catches becomes a permanent test or coverage item. Log: `reviews/LESSONS.md`.

## Execution order for the current client report (50-Year Life Path v3)

| # | Step | Gate |
| --- | --- | --- |
| 1 | Situation checklist in coverage.py | situation items listed for this case |
| 2 | Model v3 covers all chart facts | `check()` empty |
| 3 | Debt settlement and stock module (month windows 2027, lender plan, reconcile Feb) | contradiction note present |
| 4 | Blind reading | its extra points either added or answered |
| 5 | Attack round (3) | each finding fixed or answered |
| 6 | Robustness and contradiction tests | pass |
| 7 | Plain-language PDF v3 | banned-word scan empty |
| 8 | Commit generic code; client data stays out of the repo | tests pass |
