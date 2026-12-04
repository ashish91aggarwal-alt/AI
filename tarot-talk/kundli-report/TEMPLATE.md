# Kundli report template (v1.2)

One engine (`kundli_engine.js`) builds this template for the web page, the PDF and the skill. Order is fixed and reader-first.

## Inputs
name, date of birth, time of birth, place of birth (city, or latitude, longitude and time zone), scope, year, month.

Optional "about you": relationship (single, in a relationship, married), work (student, job, business, homemaker, looking for work), children (yes, no, planning), loans or debt (yes, no), what matters most (love, work, money, health, family, growth). These change wording and order only. They never change the maths.

Report choices on the page: Full report, One month, One year, Year change (for example 2026 to 2027).

## Depth
1 Name only → 2 Date → 3 Date and time → 4 Date, time and place. A part that needs more than the person gave shows a "Locked" note saying what to add. Birth-time risks show as "Please check" notes under the title.

## Chapters and parts (complete report)

| Chapter | Part | Scope | Min depth | What it holds |
|---|---|---|---|---|
| 1 Your snapshot | Snapshot | complete, overall | 2 | Lagna, Moon sign, birth star, strongest planet, planet that needs care, period now, month tone, year tone, one thing to do first |
| Your questions | Your questions | complete, life | 4 | Only when the person asked about problems (`--problems`, skill only): per problem a tone, the period now, why (pressure and support planets), what helps (practical step, one mantra, conduct, offering, stotra), care line for sensitive areas; then gems to avoid and one combined routine. From the life-area model in `astro-engine` |
| 2 Where you are now | The period you are in | periods | 2 (3 for dasha) | Mahadasha and sub-period reading, next mahadasha, Sade Sati status |
| | Closing the year | transition | 2 | What the year was about, how next year compares, what to leave behind, what changes next year, a closing practice |
| | This month | month | 2 | Month tone, six area readings worded for the person, what each planet touches, Moon-day calendar, dasha to pratyantar, sky events, practice |
| | This year / Next year | year | 2 | Overall energy, Jupiter, Saturn and Rahu-Ketu areas, six areas with lighter and go-steady months, month-by-area grid, each slow transit with what it touches and a remedy for those months, be careful about, make use of, dasha in the year, sky events, personal year, main practice |
| 3 Your life areas | Life areas | life | 2 (Moon sign known) | Nine areas, each with tone, reasons and "what helps" |
| 4 Simple remedies | Remedies | all | 2 | Free remedy, Vastu tip and Lal Kitab relation for up to three planets, remedy rules |
| 5 Who you are | Your signature | overall | 2 | Lagna, Moon, Sun and birth-star readings |
| | Birth details | general | 1 | Name, born, lagna, Moon sign, nakshatra, Sun sign, mulank, bhagyank, name number |
| | Your numbers | general | 1 | Mulank, bhagyank, name number in two systems, how they sit together |
| | Favourable basics | general | 2 | Ruling planet, day, colours, direction |
| 6 Your chart in detail | Your kundli | overall | 2 | North Indian chart (lagna chart at depth 4, Moon chart below it), planet table |
| | Planets in your houses | overall | 4 | One reading for each of the nine planets |
| | Planet strength | overall | 2 | Score bars with reasons, strongest support, planet that needs care |
| | Yogas and patterns | overall | 2 | Budhaditya, Gajakesari, Chandra-Mangal, Mahapurusha, Yogakaraka, Manglik, Kaal Sarp |
| | Element balance | overall | 2 | Fire, earth, air, water |
| | Birth panchang | general | 3 | Vaar, tithi, paksha, nakshatra, deity, yoga |
| 7 Your life timeline | Mahadasha timeline | periods | 3 | Timeline bar and table for life, sub-periods of the current mahadasha |
| | Sade Sati windows | periods | 2 (Moon sign known) | All windows with ages |
| 8 About this report | About | all | 1 | Depth meter, what to add next, accuracy check, what is classical and what is popular belief, what the report is not |

In a single-scope report, remedies move to just before "About this report". A chapter with one part shows that part's title as the chapter title.

## Fixed rules in the text
- Tones are only: Supportive, Mixed, Go steady.
- Planet strength is scored once (dignity, house, direction, vargottama, combustion) and reused everywhere.
- Year base tone uses Jupiter, Saturn, Rahu, Ketu from the Moon sign. Month movement uses Sun, Mars, Mercury, Venus on the 15th of the month. Both use the classical good-house table from the model. The snapshot, the year strip and the month part read the same values.
- Dates are shown in IST. Rahu and Ketu use the mean node. Ayanamsa is Lahiri. Houses are whole-sign.
- No source badges on parts or cards.
- Six areas everywhere: love, work or studies, money, health and routine, family, personal growth. Tone comes from the classical transit table counted from the Moon sign. The life area a transit touches is counted from the lagna when the birth place is known.
- Requested by Sakshi (3 Dec 2026): more on the coming year, month-wise and area-wise, love by relationship status, work by student, job or business, cautions, and remedies tied to each transit period.

## Theme
| Token | Value | Use | Contrast |
|---|---|---|---|
| Page | #fffbf3 | background | |
| Ink | #2a1a14 | body text | 16.2 on page |
| Muted | #6b5a50 | labels, captions | 6.4 on page |
| Kumkum | #9b1c2e (#7a1626 dark) | header, titles, main button | 7.8 on page; cream text on it 7.6 |
| Haldi gold | #c98a1b line, #99590a text | rules, Hindi sub-titles, tips | text 5.4 on page |
| Supportive | #1b6e45 on #e3f3ea | tone | 5.4 |
| Mixed | #7d5700 on #fbefd0 | tone | 5.7 |
| Go steady | #a63f17 on #fbe4d8 | tone | 5.1 |

Type: Mukta 17px, line height 1.6, measure about 65 characters; Rozha One for report title and chapter titles only. PDF text is drawn larger than the usual A4 body so it reads on a phone.

## Accuracy gate
`test_model.js` compares the engine with the Python model (Swiss Ephemeris) on 400 charts. Release only with 0 mismatches in lagna, sign, house, nakshatra and dasha lord.
