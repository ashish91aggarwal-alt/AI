---
name: tt-kundli-report
description: Use when asked for a kundli, janam patrika or astrology report for a person from their birth details (name, date, time, place) for Tarot Talk By Sakshi, in any scope (complete, general, overall, life, periods, year, month), or when the owner names this skill.
---

# Kundli report (Tarot Talk By Sakshi)

Makes a planned, sectioned kundli report from a person's details. One engine does the maths and writes every section, so the report is the same here and on the Kundli Report web page. You run the engine. You do not write the report by hand.

## 1. Take the details

Ask once for whatever is missing, then go with what you have. Never block on missing details. The report adjusts its depth by itself.

| Depth | Details given | What the report covers |
|---|---|---|
| 1 | Name only | Name number |
| 2 | Date of birth | Numbers, planets in signs, Moon sign if it did not change that day, year and month themes |
| 3 | Date and time | Exact Moon sign and nakshatra, birth panchang, dasha periods, Moon chart, life areas from the Moon |
| 4 | Date, time and place | Lagna, full kundli, houses, yogas, life areas from the lagna, Lal Kitab and Vastu notes |

If the person is unsure of the birth time, treat it as unknown and say the report is at depth 2. A guessed time gives a wrong lagna.

## 2. Pick the scope (the hierarchy)

| `--scope` | Sections |
|---|---|
| `general` | Birth details at a glance, birth panchang, numbers, favourable basics |
| `overall` | Signature, kundli and planet table, planets in houses, planet strength, yogas, element balance |
| `life` | Nine life areas: career, money, gains, marriage, home, children, luck, routine, foreign and inner life |
| `periods` | Vimshottari mahadasha timeline for life, current antardasha list, Sade Sati windows |
| `year` | Base tone of the year, Jupiter and Saturn areas, month strip, dasha in the year, sky events, personal year number. Takes `--year` |
| `month` | Month tone, seven area tones, personal Moon-day calendar, dasha to pratyantar, sky events. Takes `--year --month` |
| `complete` | All of the above, in that order (default) |

Every scope starts with "What this report is built on" and ends with "Simple remedies" and "How reliable is this report". Full template: `references/TEMPLATE.md`.

## 3. Run it

Needs Node 18 or newer. Nothing to install.

```
node scripts/make_report.js --name "Full Name" --date 1995-02-14 --time 10:20 --place Jaipur \
  --scope complete --format html --out "Kundli report Full Name.html"
```

- Leave out `--time` or `--place` when not known.
- Place not found: pass `--lat 28.79 --lon 76.14 --tz Asia/Kolkata` (or `--tz 5.5`).
- `--format text` for a chat or WhatsApp reply, `--format json` for the raw sections, `--format html` for the designed report (prints to PDF from any browser).
- `--year 2027 --month 3` choose the period for the year and month scopes. `--today YYYY-MM-DD` fixes "now" for a repeatable run.

## 4. Deliver

1. Send the HTML file. Give a short summary in chat: depth, strongest support planet, planet that needs care, current mahadasha, and the one remedy.
2. If the report shows a "Check" note (planet on a sign edge, lagna near a boundary, Moon changed sign that day), tell the person plainly and ask them to confirm the birth time.
3. For a consultation, read in this order: built-on box, signature, strength, current period, year, month, remedies.

## 5. Rules that do not bend

- Never change numbers, dates, signs or tones by hand. If something looks wrong, rerun or report the bug.
- Never add a prediction the engine did not write. No death, illness, accident, divorce or "you will" lines. Say "tradition reads this as" or "maana jaata hai".
- No fear, no secrecy, no guaranteed results. No medical, legal or investment advice.
- No gemstone, costly puja or yantra from a report. Remedies are the free ones the engine prints.
- The owner's tests found that astrological timing does not beat chance on public birth data. The report is traditional guidance for reflection, and it says so. Do not present it as a tested forecast.
- A client's birth details are private. Never put them in the public repo, in project docs, or in memory. Delete the working copy when the person asks.
- CTA stays as printed: WhatsApp 70429 07118, guidance from ₹99.

## 6. What makes this better than the big sites (keep it that way)

- Depth meter: the person sees what their details unlocked and what the next detail adds.
- One strength score feeds every section, so sections cannot contradict each other.
- Every section shows what it used and how strong its source is: Calculated, Classical text, Established practice, Popular belief.
- Edge warnings for birth-time sensitivity instead of silent guesses.
- Two transit layers named separately: base tone from slow planets, month movement from fast planets.

## 7. The web page and the engine

- Web page: the "Kundli Report" artifact. Its source is `assets/site/index.html`. It loads the same `kundli_engine.js` and `cities.json`.
- Engine source, build and tests live in the AI repo at `tarot-talk/kundli-report/`. Change text or rules only in `src/`, run `node build.js`, then `node test_model.js` (must show 0 sign, house, nakshatra and dasha-lord mismatches against the Python model) before copying the new `kundli_engine.js` into this skill and republishing the page.
- Never edit `kundli_engine.js` directly. The page and the skill must ship the same file.
