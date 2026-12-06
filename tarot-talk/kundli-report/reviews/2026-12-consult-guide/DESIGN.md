# Sakshi's consultation guide: design (6 Dec 2026)

Owner: Sakshi needs a section-wise guide for talking to the client, about the worries they told and about the ones the chart shows. Most jyotishis start with personality: overall nature, habits that hurt or help. "A true chest of knowledge." Language: English. The guide is Sakshi's ONLY document (it replaces the "Sakshi note"; logs and reference go at the back).

Research (consultation practice): verify lagna, Moon sign and nakshatra first; read personality, strengths and karmic patterns from the chart; then dashas and transits; then the client's specific questions; remedies last; the client should leave with hope, not fear. Counselling style: ask, listen, reflect.

## Order (one A4 PDF, "Name (Sakshi guide).pdf")

0. **Before the call** (1 page): client's words for each worry; profile (married, work, kids, debt); what the report told them (3 steps, worry tones); birth-time check; current period in one line; 30-minute call plan with minutes per section.
1. **Who they are** (opens the call): lagna, Moon sign, nakshatra in plain words; their nature from the lagna lord and Moon; strengths = the 2 strongest planets (persona "gift"); habits that may be hurting = the faulted planets (persona fault "effects" for that exact condition, e.g. Mars combust = "holding back, then exploding"); element balance. Each item: **Say** (a line to speak), **Ask** (an open question that lets the client confirm or correct it), **Chart basis** (for Sakshi), **Avoid** (what not to say).
2. **Where they are now**: running mahadasha and antardasha (what tradition says each lord brings, said gently), Sade Sati / dhaiya, the big transits; Say / Ask / Basis / Avoid. No dates as promises.
3. **Their worries, one by one** (from the same diagnosis as the report, so Sakshi never contradicts it): what the chart shows (fault lines in plain words), what is on their side, Say, Ask (2-3), likely questions with a ready answer ("When will it ease?", "Is it my fault?", "Will this remedy work?"), Avoid. Care-only areas (health, mind, grief, addiction, safety): care lines only, the doctor / counsellor line, no verdict.
4. **What the chart shows that they did not ask** (top 3): from the 34-area model, the areas with the most pressure that the client did not raise, with medium or high confidence. Excluded from this list: divorce, accidents, death, domestic safety, addiction, grief (never raised by Sakshi); health and mind only as a gentle check-in ("how is your sleep and energy?"). Each: why it shows (chart basis), Ask first (let the client say whether it is real), Say only if they confirm, Avoid.
5. **Remedies walk-through**: what to start this week and why (same 3 steps as the report's page 1), how the remedy chapter is laid out, the 0-10 score now and at day 43, never borrow.
6. **Closing**: a hopeful line from their strongest support, the day-43 check, the ₹99 guidance follow-up, WhatsApp 70429 07118. No pressure selling.
7. **Reference (back of the guide)**: everything in today's Sakshi note, unchanged: what the client copy left out (log), the dasha forecast per area (not for the client), likely WhatsApp questions, and the interpretive chapters (snapshot, questions, now, life areas, who you are, chart in detail, timeline, research). Nothing is dropped (content_gate checks report + guide).

## Data sources (no new astrology invented)
- Personality: lagna, lagna lord, Moon, nakshatra, element balance (report); planet strength (report_pack shadbala/roles); planet_persona.json gift, shadow and fault effects by condition.
- Now: dasha lords (report), Sade Sati (report), transits (report).
- Worries: problem_reading areas[].jyotish (the report's diagnosis).
- Not asked: domain_model.all_domains scores (negative = pressure), with JD.diagnose lines for the matching worry group where one exists.
- Disagreement rule: where the 34-area model and the worry diagnosis disagree on the same area, the guide follows the worry diagnosis and notes "the life-area model reads this lighter/heavier" in Chart basis.

## Rules
- English, plain; Say lines are short (one breath), no jargon without its meaning, no fear words, no "you will".
- Never: death, disease, accident, divorce predictions; gems, costly pujas, yantras; borrowing for remedies.
- Health / mind: care lines and the doctor / counsellor line; Tele-MANAS 14416 and 112.

## Gates (guide_gate in client_gate.js)
- Every asked worry has a section with Say, Ask, Basis, Avoid and at least 2 likely questions.
- Who-they-are has at least 2 strengths and 1 habit-to-watch, each with Say and Ask.
- Not-asked has 0-3 items, none from the never-raise list, each with Ask before Say.
- No banned predictions or fear words in Say lines; the closing has the CTA.
- content_gate: report + guide keep all 67 tracked items.

## Test before the owner sees it
- Independent design review (this document).
- Build; then mock consultations: one agent plays Sakshi using only the guide, one plays the client (3 mock clients: Om/Ravi/Meera charts with their worries). Client scores: felt understood, trust, worth ₹499, would book again (0-10). Bar: average 8+, no item below 7; fixes and re-run until met.
- Independent Jyotish review of the finished guide for the three charts.

## Mock-call transcripts
The round 1-3 mock-call transcripts are not kept in this public repo (one used the owner's own chart and life details). Scores and findings are in HANDOVER.md.
