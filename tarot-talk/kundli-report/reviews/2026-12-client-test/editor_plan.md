# Editor plan: two-copy kundli report (client copy + Sakshi's copy)

Basis: feedback.md (Neha, Priya, Rohit), the three reports, report.js / problem_reading.py / report_pack.py. No code changed.

## 1. CLIENT COPY (target 8-12 phone pages)

Order is fixed. Max lengths are hard caps (a gate should count them).

| # | Section | What it says | Max | Data that feeds it |
|---|---|---|---|---|
| 1 | Cover + letter (p1) | "Dear Neha, you asked about shaadi mein deri and career growth." 1 line per question with the short answer + rough window. Top 3 steps this week. One reassurance line. Sign-off "— Sakshi". | 1 page, ~120 words | `problems.areas[].title`, tone, window (see 4); `start_with.once/daily` top 3; meta.name |
| 2 | Answer cards (1 per question) | **Short answer** (1-2 lines, plain). **Why** (1 line, plain, no house numbers). **What to do** (max 3 steps, practical first). **When it eases** (window + how-sure word). **Care line** only if health/mind/children/safety. | 1/2 page each; ≤ 90 words | `areas[].tone`, `sides`, `causes[0]` rewritten, `do_first[0:3]` (+1 card habit if room), window, `areas[].care` |
| 3 | This week: 3 steps | 3 checkboxes, each ≤ 12 words, with a day. "Takes about N minutes a day." | 1/3 page | `start_with.once[0]`, `daily[0:2]`, `remedy_start` date for the one worship step |
| 4 | Your next 12 months | One line per month: "Jan – go slow on new loans; Mar – good month to talk to bank". Mark 2-3 "better months" and 1-2 "careful months" only for the client's own areas. | 1 page | year grid (month × area tones), current month tone, AD/PD end dates, `transits` sky events (only if one changes advice) |
| 5 | Your planets in 2 lines | Max 3 planets (top `faults` touching their questions): line 1 what it stands for, line 2 what it asks of you. | 1/3 page | `faults[0:3]` strategy line + `PL_KEY` |
| 6 | Small daily remedies | 3-5 free items. One worship day only (from fault #1). One silent-mantra option. Line "Never borrow or pay big money for a remedy." | 1/2 page | `faults[0].worship`, 1 daan, 1 conduct step, `start_with.practices[0]`; relevance filter (§4) |
| 7 | If you feel low / safety (only when mind, stress, grief, safety, health asked) | Gentle box, after the answer cards, not on p1-2: "If stress ever feels too heavy, you don't have to carry it alone. Tele-MANAS 14416 is free, 24x7. In an emergency, call 112." Health: "For any health worry, a doctor comes first; this report only helps with routine." | 4 lines | `areas[].care`, `problems.must` (the stop-mode crisis gate stays exactly as is) |
| 8 | Check your birth time (soft) | "Your reading uses birth time 12:28. If your hospital record says a different time, message us and we'll re-check, free." Only shown when `birth_time.lagna_stable` is false or minutes ≤ 10. | 3 lines | `pack.birth_time` |
| 9 | Talk to Sakshi | "Message Sakshi if: you want exact months for X / your birth time differs / nothing eases by day 30." WhatsApp 70429 07118, guidance from ₹99. Pre-written WhatsApp text with their name. | 1/3 page | `CTA`, area titles |
| 10 | Your chart at a glance (optional, last) | Lagna, Moon sign, nakshatra, current period with end date, small kundli image. | 1/2 page | `identity` rows, kundli block |
| 11 | Honesty note | "This is traditional guidance for reflection and planning. It is not a tested forecast and not medical, legal or financial advice." | 1 line | `about` |

Day-30 check (one line inside section 3): "On day 30, rate each worry 0-10. If nothing moved, message Sakshi." Replaces the fallback ladder.

Removed from client copy: planet cards, how-to-read legend, F1/F2 tags, "For your astrologer" boxes, 44-part whole-life list, gems to avoid, Lal Kitab notes, numerology, Tajika, dasha tables, research citations, transit tables, Moon-day calendar, festivals list (keep max 2 festivals only if one is the worship day).

## 2. ASTROLOGER COPY (Sakshi's consultation copy)

Header: client's questions, profile, birth-time stability, the client copy's answers and windows (so Sakshi sees what the client was told).
Then, in order: snapshot (helper/pressure); question-by-question technical (sides with levels, causes, patterns, avastha, Argala, varga notes, confidence); full planet cards (all 4 steps, Lal Kitab steps, daan/seva); fallback ladder stages 1-3; whole-life plan; dasha (MD/AD/PD, Yogini, Ashtottari, Chara, Kalachakra, Narayana, conditional); month + year sections incl. transit table with vedha/bindus, double transit, Tajika varshaphal, sahams, mudda; life areas + house lords; yogas incl. cancelled; strength (shadbala, vimshopaka, ishta-kashta, deeptadi); Lal Kitab notes, rin, sleeping houses; numerology; Sade Sati windows; trees; Vastu tips; festivals; gems to avoid (reason: never sold, kept for Sakshi's reference); research citations; `astrologer.consultant_only` items; "Left out for you" list (`start_with.dropped`) and filter log (§4).
Also: a "likely WhatsApp questions" list per client (from Rohit: loans clear when, which month better, birth time, 3 daily things, partner loss) with the data row that answers each.

Dropped with stated reason (nowhere): "Strongest pressure" label in client view (scary verdict, kept in astrologer copy); "Do this first: write about loss" as headline (kept as a step only if grief was asked).

## 3. Wording guide (banned → plain)

| Banned | Use |
|---|---|
| weak / in need of support (planet) | "needs a little care" / "works slowly for you" |
| strongest pressure | "the planet asking the most effort from you" |
| debilitated / uncomfortable sign | "works slowly; results come after effort" |
| combust / "servant crushed by the king" | "its voice gets lost; write things down" |
| heavier month / demanding year | "a slower month — keep it simple" / "a year of steady effort" |
| go steady (as an answer) | the actual step: "pay minimums first, no new loans till March" |
| mixed | "some help, some effort" + what each side is |
| this period presses on this area | "this phase (till May 2028) asks more effort here" — once per report, not per card |
| sudden losses / hidden enemies / debts that drag | "unplanned expenses" / "office politics" / "old dues" |
| fear, delay, harshness, gloom | "patience and slow progress" |
| lagna lord, house numbers, avastha, Argala, Tajika, muntha, vedha, bindus, dasha/antardasha | "your main planet", area name, — (astrologer copy), "this phase", "the phase till <date>" |
| Mahamrityunjaya / kidneys / hormones as remedy text | removed from client; health = one routine line + "doctor first" |
| you will | "tradition reads this as" / "this tends to" |
| Hinglish touch | allowed in letter and headings: "shaadi", "sasural", "karz", "chinta mat kijiye" sparingly |

Rule: no sentence repeated across answer cards (a gate should diff cards).

## 4. Relevance filter (hide unless profile/question fits)

Profile fields available: relation, work, kids, debt, focus, preference, gender (engine).
- Gambling, betting, speculation, scams lines: only if money/business/debt asked.
- Alcohol, meat, eggs, tobacco: hide by default in client copy (personal lifestyle; Lal Kitab version → astrologer copy). Show only if addiction/health was asked.
- Flirting, affairs, "keep loyal": only if relation = committed/married AND love/marriage asked; never for single marriage-delay clients.
- EMI, loans, debt order: only if debt = true or debt/money asked.
- Business, partners, stock, pricing, 13-week cash flow: only if work = business.
- Will, nominations, legacy, property papers: hide unless property/inheritance asked or age ≥ 50.
- Daughter, sister, bua (Lal Kitab relatives), children's studies, school fees, "support a student's fees": only if kids = yes (school fees) — never "daughter" unless stated.
- Mother-in-law / sasural tips: show if in-laws asked (Priya needs practical MIL tips — add 2 from `do_first`).
- Pregnancy/conception: only if kids = planning, always with doctor line.
- Worship days: keep 1; secular preference → zero worship, silent breathing line instead.
- Costed items ("silver chain", blankets, elder-care seva): max 1, marked "only if easy".
Every hidden item is logged in the astrologer copy with the rule that hid it.

## 5. "When it eases" from existing data (no new claims)

Build per question, in this order:
1. **Current sub-period end** (`dasha` AD end, e.g. 30 May 2028). If `areas[].now` says the period presses (dasha_activation < -0.15): "Tradition reads this phase as heavier for money until about mid-2028."
2. **Next sub-period lord's role** for the area: helpful if that planet is a support for the area, effortful if a driver. → "From mid-2028 the next phase is read as lighter."
3. **Slow transits in the next 12 months**: lighter months for that area from the year grid / transit list (e.g. "June 2027 is read as a better month for business").
4. Output: a window like "slowly easier from Jun 2027; clearer from mid-2028".
5. **How sure** word: only "rough guide" or "fair guide"; never "high". Use "fair guide" only when steps 1-3 agree; else "rough guide". Add once: "Timing in astrology is a traditional guide; Sakshi can check it with you."
6. Never promise an outcome ("debt will clear"): say "the pressure is read as easing"; tie it to the steps ("with the list-and-pay plan, most people see progress within 6-12 months" is NOT allowed unless sourced — use "steady payments make this phase lighter").

## 6. Gaps: what current data cannot support (flag)

- **Client's own words** are not passed to report.js (only area titles). The p1 letter needs `input.problems.text` / original question string passed through.
- **Next-sub-period role per area** is not in `problems.areas` (drivers/supports are dropped; only text). Needs engine to add `drivers`, `supports`, and next AD lord + dates per area. `timeline.py` already computes per-AD direction for 11 areas but is not in the pack — wire `timeline()[area].future` (map domain keys → timeline areas; some questions, e.g. in-laws, have no timeline area → fall back to rule 1 only).
- **Month line per question**: year grid has only 6 broad areas and is Moon-sign based (shared by everyone with the same Moon sign). OK as "tradition reads", but cannot claim it is personal; map debt→Money, marriage→Love, sasural→Family.
- **Marriage timing for Neha**: pack has 7th-lord/Venus/Jupiter/upapada facts but no timing window; only dasha/transit rules above. Must not say "marriage in 2027".
- **"Will debt clear"**: engine has no outcome model; answer only as "pressure eases" + plan.
- **Confidence** (`areas[].confidence`) measures chart-factor agreement, not timing accuracy; owner's blind test shows timing ≈ chance, so it cannot be shown as "high" for timing.
- **Short plain "why" line**: `causes` are technical; needs a plain-text field (or a mapping table per planet × area) — avoid generating new claims.
- **Repeated "this period presses" sentence**: comes from engine `now` text; client copy must say it once.
- **MIL practical tips, silent mantra option**: check catalog has them; if not, they are new content needing owner review.
- **Page-count gate**: renderer has no page budget; needs a test that the client PDF is ≤ 12 pages.
