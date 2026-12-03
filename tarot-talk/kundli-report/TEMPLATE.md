# Kundli report template (v1.0)

One engine (`kundli_engine.js`) builds this template for the web page and the skill. Section order is fixed.

## Inputs
name, date of birth, time of birth, place of birth (city, or latitude, longitude and time zone), scope, year, month.

## Depth
1 Name only → 2 Date → 3 Date and time → 4 Date, time and place. A section that needs more than the person gave shows a "Locked" note saying what to add.

## Sections

| # | Scope | Section | Min depth | Source strength | What it holds |
|---|---|---|---|---|---|
| 0 | all | What this report is built on | 1 | Calculated | Depth meter, what is covered, what to add next, edge warnings |
| 1 | general | Birth details at a glance | 1 | Calculated | Name, born, lagna, Moon sign, nakshatra, Sun sign, mulank, bhagyank, name number |
| 2 | general | Birth panchang | 3 | Calculated | Vaar (sunrise rule at depth 4), tithi, paksha, nakshatra, deity, yoga |
| 3 | general | Your numbers | 1 | Popular belief | Mulank, bhagyank, name number in two systems, how they sit together |
| 4 | general | Favourable basics | 2 | Popular belief | Ruling planet, day, colours, direction |
| 5 | overall | Your signature | 2 | Classical text | Lagna, Moon, Sun and birth-star readings |
| 6 | overall | Your kundli | 2 | Calculated | North Indian chart (lagna chart at depth 4, Moon chart below it), planet table |
| 7 | overall | Planets in your houses | 4 | Classical text | One reading for each of the nine planets |
| 8 | overall | Planet strength | 2 | Established practice | Score bars with reasons, strongest support, planet that needs care |
| 9 | overall | Yogas and patterns | 2 | Per card | Budhaditya, Gajakesari, Chandra-Mangal, Mahapurusha, Yogakaraka, Manglik, Kaal Sarp |
| 10 | overall | Element balance | 2 | Calculated | Fire, earth, air, water |
| 11 | life | Life areas | 2 (Moon sign known) | Classical text | Nine areas, each with tone, reasons and "what helps" |
| 12 | periods | Major periods | 3 | Classical text | Mahadasha timeline, current period reading, antardasha table, next period |
| 13 | periods | Saturn's long transits | 2 (Moon sign known) | Established practice | Sade Sati windows for life, current status |
| 14 | year | Year ahead | 2 | Classical text | Base tone, Jupiter and Saturn areas, 12-month strip, slow-planet table, dasha in the year, sky events, personal year, practice |
| 15 | month | Month | 2 | Classical text | Month tone, seven area tones, Moon-day calendar, dasha to pratyantar, sky events, practice |
| 16 | all | Simple remedies | 2 | Established practice | Free remedy, Vastu tip and Lal Kitab relation for up to three planets, remedy rules |
| 17 | all | How reliable is this report | 1 | Calculated | Accuracy check, source labels, what the report is not |

## Fixed rules in the text
- Tones are only: Supportive, Mixed, Go steady.
- Planet strength is scored once (dignity, house, direction, vargottama, combustion) and reused everywhere.
- Year base tone uses Jupiter, Saturn, Rahu, Ketu from the Moon sign. Month movement uses Sun, Mars, Mercury, Venus. Both use the classical good-house table from the model.
- Dates are shown in IST. Rahu and Ketu use the mean node. Ayanamsa is Lahiri. Houses are whole-sign.

## Accuracy gate
`test_model.js` compares the engine with the Python model (Swiss Ephemeris) on 400 charts. Release only with 0 mismatches in lagna, sign, house, nakshatra and dasha lord.
