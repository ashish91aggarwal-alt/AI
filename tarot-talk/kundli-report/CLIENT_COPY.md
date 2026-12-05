# Client copy and Sakshi's copy (Dec 2026)

Why: three mock clients (single woman asking about marriage and career; married homemaker asking about family, in-laws, health and stress; business owner with loans) read the 44-page report. All stopped by page 5-11. Page 1 gave labels, not answers; jargon, scary words, generic and irrelevant remedies, repeated sentences, research citations and astrologer notes in their copy.

Process: client test -> professional editor plan -> external review of the plan -> build -> client re-read -> fixes -> client re-read and external review again.

Decisions (with the review that drove each):
- Two copies from one engine run. Client copy (`src/client.js`) is a short letter-style reading; Sakshi's copy is the full report, word for word, opening with what the client was told and a log of everything the relevance filter hid. Nothing is lost silently (content_gate checks Sakshi's copy).
- Page 1: their own words, one line per question, three steps for this week, "When does it ease?" and the honesty line.
- Timing (external reviews 1-3): page 1 has "Where you are now": the current phase and how tradition reads it for money, work, business or property questions, then "This is a reading, not a date when things improve, and I cannot tell you when a problem will clear" and the chance result. No timing at all for health, marriage, children or the mind. Next-phase and "next strong good period" readings (timeline.py via report_pack `phases`) stay in Sakshi's copy for the consultation.
- Page 1 gives a plain answer per worry: a warm opening line, the reading, the strongest planet on their side (once), and what helps most.
- Months ahead: only when informative (2-8 lighter months), labelled as shared by everyone with the same Moon sign, never for health or love, never for decisions.
- Relevance filter: gambling, food and drink, fidelity, loans, business, will, relatives named by tradition, school fees, salary, pre-marriage course, road safety, pregnancy, worship (secular) only when the profile or the question makes them relevant. Planet-card habits stay in Sakshi's copy.
- Remedies in the client copy: one worship day (can be said silently), one small giving step, "never borrow for a remedy". No metals or things to wear.
- Care: care-only areas (health, mind, grief...) get care steps and no verdict; Tele-MANAS 14416 and 112 on every client copy, gently at the end; a stress note only when stress was asked.
- Wording: no jargon (lagna lord, avastha, Tajika, debilitated, combust...), no fear words (weak, heavier, sudden loss, hidden enemies), no "go steady", no "you will". Enforced by `client_gate.js`.
- Engine fixes found by the test: "business loss" no longer reads as bereavement; keywords match whole words ("car" no longer matches "career"); two practical in-law steps added to the catalog (owner review pending).

Open for the owner:
- Clients still ask "when exactly". The report gives the traditional phase reading and sends timing questions to Sakshi. Firmer windows would go against our own validation result.
- New in-law steps and the "say it silently" option for worship need owner sign-off.

Review record: reviews/2026-12-client-test/ (mock client reads 1-3, editor plan, external reviews 1-3).
Scores (mock clients, 0-10, page 1 answers / heard / worth it): 44-page report: not scored, all stopped by page 5-11; round 2: 5/4/5; round 3: 5-7/5-6/5.

Still open after review 3 (owner):
- A real phone read by two people who are not astrologers, before sending to paying clients.
- Sign-off on the two new in-law steps and "say it silently" for the worship line.
- Sakshi's copy still lists Lal Kitab items such as "wear a silver chain (costs a little)" and "water from a silver glass". The reviewer wants them removed; they are traditional low-cost items, so this is the owner's call.
- Clients still want "when exactly". The honest answer is the phase reading plus a talk with Sakshi.
