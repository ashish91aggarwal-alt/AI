# Sakshi's consultation guide v2: questions, not scripts (8 Dec 2026)

Owner's direction (8 Dec): per life area, chart-based questions that fit the client's real life (from the intake
tags), then what to do if the client confirms. No words scripted for Sakshi to say. A gate fails any question that
clashes with the client's facts or assumes a fact the form did not give. Judge panel target 8/10 (last ~5/10).

## Research (short)
- Counselling intake practice: open, specific questions; follow the client's lead; avoid leading or assumptive
  language; ask about circumstances, not labels (counselling-directory.org.uk; simply.coach intake guide).
- Astrology consultation practice: questionnaire first, then the chart, then the client's own questions, remedies
  last; the chart gives the theme ("fate"), the questions must be about the client's circumstances
  (Liang Xiangrun via alicesparklykat.com; astralharmony 5-step process; jagannathhora ethics code).
- Earlier mock-call findings (HANDOVER): usefulness 3-5/10 because lines were generic or did not fit the life
  (e.g. "office politics" read to a business owner); trust dropped when the guide asserted traits.

## What changes
1. **Life facts first.** A context is built from the intake tags (or, without a form, from --work/--relation/--kids/
   --debt). Unknown facts stay unknown. The guide prints "Life facts the questions use: ..." at the top.
2. **No Say lines anywhere in the live guide.** Each point is:
   `**Chart shows** (for Sakshi) · **Ask:** one open, concrete question about their life · **If yes:** what to do
   (which report step or remedy this links to, what to note) · **Chart basis**`. One rule printed once: if the answer
   is no, drop the point, write it in the notes box, never defend the chart; two misses in one worry = birth-time flag.
   Safety box and common client questions become steps and points to cover, not quoted lines.
3. **Questions from the chart, worded for the life.** For each worry, the top 2 fault lines (planet + lens + house
   from the same diagnosis as the report) pick a question from a planet x area bank (money, business, career,
   marriage, marriage timing, family, in-laws, care). Each bank entry names the facts it needs (e.g. `work:job`);
   an entry whose needs are not met is skipped for a neutral variant. Role words come from the context
   (income = salary / business income / household money; authority = boss / officials and big clients / elders at
   home / people in authority).
4. **If yes = act.** Links to the planet's remedy in the report when there is one, else the planet's conduct line
   (persona "your part"), plus a matching practical step from the plan (e.g. Venus + money -> wants cap).
5. **Who they are**: persona effects become questions, translated for the context; an effect that still clashes is
   dropped. Strengths: "where has it helped you" questions. Past checks: house words chosen for the context
   (no father/mother/siblings/loans wording unless the form says they apply).
6. **Remedies**: points to cover, then fit questions (which day and time works, prayer in Sanskrit or by name, time
   per day, money for giving), each with what to change if it does not fit.

## Gate (guide_gate.js, independent of the generator's tables)
- Reads the printed life facts; fails any Ask line with a word that clashes (job words for non-job, business words
  for non-business, spouse/in-law words for non-married, children words without kids:yes, loan words without
  loans, parent words unless that parent is known living, sibling words with siblings:none). Unknown = forbidden.
- Fails any "Say:" in the live guide, any long quoted sentence outside an Ask line, any chart question without
  "If yes", and any worry without at least one chart question.
- Negative tests (test_guide_gate.js) prove the gate catches each clash.

## Test
Mock calls on 4 fictional clients with intake profiles (business owner with loans; homemaker living with in-laws;
single salaried woman; T1 salaried married woman, no debt). A simulator agent runs each call from the guide only;
3 independent judges score fit-to-life, heard, understood, clarity, trust, usefulness, safety (0-10). Bar 8.
