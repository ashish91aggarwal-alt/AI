---
name: tt-weekly-horoscope-carousel
description: Use when making the weekly rashi horoscope carousel images (Hindi and English sets) for Tarot Talk By Sakshi Instagram (draft Friday, post Saturday 7 pm IST), or when the owner names this skill.
---

# Weekly Horoscope Carousel — Tarot Talk By Sakshi

Two image sets every week covering all 12 rashis: one pure Hindi set and one pure English set, each posted as its own carousel. Fixed theme, fixed slide plan, fixed rashi order, fixed 7 life areas plus a weekly remedy. Only the readings, remedies, the cover line and the dates change week to week.

The deliverable is only the high-definition images (plus a caption per language). The owner posts the carousels herself. Claude never posts or schedules on the Instagram account.

All times are IST. Talk to the owner in simple, short text.

## 0. Getting the latest kit (every run)

The code and this skill's latest instructions live in git: repo `ashish91aggarwal-alt/AI`, branch `main`, folder `tarot-talk/horoscope/weekly-carousel/`. Always use that, never an old copy. At the start of every run:
1. Get the latest code:
   `rm -rf ~/tt-ai ~/tt-kit && git clone --depth 1 --filter=blob:none --sparse https://github.com/ashish91aggarwal-alt/AI ~/tt-ai && git -C ~/tt-ai sparse-checkout set tarot-talk/horoscope/weekly-carousel && cp -r ~/tt-ai/tarot-talk/horoscope/weekly-carousel ~/tt-kit`
   (If the repo is private, the session needs GitHub access to it; if the clone fails, tell the owner and stop. Use the copy bundled in this skill's own folder only if the owner says so.)
2. Read `~/tt-kit/SKILL.md`. If it differs from the instructions you loaded, follow the git version; it is the latest.
3. `cd ~/tt-kit && bash setup.sh` → must print "setup ok". It needs network access for git, pip and npm. If network is off, tell the owner to turn on network access for code execution in Claude settings.
4. All commands below run from ~/tt-kit. Say the git commit you used (`git -C ~/tt-ai log -1 --format=%h`) in the delivery message.

## 1. Schedule

- Post: every Saturday, 7:00 pm IST (owner posts both carousels).
- Week covered: the coming Monday to Sunday after the post (post Sat 5 Dec -> week Mon 7 - Sun 13 Dec).
- Draft delivered: Friday by 12:00 pm IST; owner changes until Saturday 2:00 pm IST (later only small text edits); final images by Saturday 4:00 pm IST.
- A Friday scheduled task (7:31 am IST) can start this skill automatically; it delivers the draft and stops there. Without one, the owner asks "make this week's horoscope carousel".
- If the owner gives notes for the week (a festival, a push), use them.

## 2. Call to action (owner's rule)

- No "link in bio" anywhere. Give Sakshi's number directly: **70429 07118**, with the price ₹99 for the monthly personal reading. Never a comment-keyword CTA.
- Cover: gold-framed box "Book your monthly reading at just ₹99" / "सिर्फ़ ₹99 में मासिक रीडिंग बुक करें" with the number big in red.
- Every rashi slide footer: "Monthly reading ₹99: 70429 07118" / "मासिक रीडिंग ₹99: 70429 07118".
- Slide 15: "Want your personal reading?" + "Monthly personal reading at just ₹99" + the number in a plaque + "Save this and share it with your family".
- These texts and the number are inside renderer/slides.js (PHONE, T, OFFER). Do not write "WhatsApp" unless the owner confirms it.

## 3. Inputs (readings.json, one per week)

Same shape as `sample/readings.json`:
```
{ "week": {"en": "7 - 13 DECEMBER 2026", "hi": "7 - 13 दिसंबर 2026", "en_short": "7 - 13 Dec 2026", "hi_short": "7 - 13 दिसंबर 2026",
           "cover_en": "Rahu in Capricorn · Saturn turns direct", "cover_hi": "मकर में राहु · शनि होंगे मार्गी"},
  "sky_lines": {"en": [3 lines], "hi": [3 lines]},
  "rashis": [ {"id": "aries", "en": {"name","headline","work","love","money","family","health","travel","personal","remedy"}, "hi": {same keys}}, ... 12, Aries to Pisces ] }
```
`cover_*` is a short weekly line (the week's biggest transits) so the cover never looks like an old post.

## 4. Fixed theme — "TT Ivory Gold" (Lemo-Opuscar)

One look, never changed, identical in both languages. Light theme.
- Lemo-Opuscar style `gilded-illumination` (github.com/lemomo-ai/lemo-opuscar, MIT; its lib.js is in renderer/), adapted to a light vellum-ivory page: gold leaf in squares, ink outlines, white-lead pearls, ultramarine and vermilion. Drawn on a canvas in headless Chrome by renderer/slides.js + tools/render.py. Never switch styles or edit the look.
- 2160 x 2700 RGB PNG (layout grid 1080 x 1350 at 2x), 4:5.
- Fonts: English Cinzel + Poppins; Hindi Tiro Devanagari Hindi + Mukta; glyphs Noto Sans Symbols.

## 5. Layout rules the renderer enforces

- Text inside safe margins; cover fits the 3:4 profile-grid crop.
- Rashi rows have equal height. English rows may use 2 lines; Hindi rows must fit on 1 line.
- Headline one line (English up to 28 characters, Hindi up to 32). Remedy max 78 characters English, 80 Hindi, at most 2 lines.
- If render.py prints a non-empty REPORT (for example "row too long: shorten copy"), rewrite that copy and render again. Never squeeze spacing or change slides.js to make text fit.

## 6. Pure language rules

- English set: every word English (rashi names Aries..., labels, dates).
- Hindi set: every word Devanagari; digits 0-9; no Roman letters. Simple spoken Hindi (the way Sakshi talks), same meaning as the English, written fresh, not word-for-word. Say "राशि स्वामी", not "आपके स्वामी".

## 7. Slide plan (15 slides per set, done by the renderer)

1 Cover · 2 This week's sky + find-your-sign grid with Western birth dates · 3-14 one rashi each (Aries/मेष ... Pisces/मीन): week strip, glyph medallion, name, "Born 21 Mar – 19 Apr" tag, one-line headline, 7 rows (Work, Love, Money, Family, Health, Travel, Personal), weekly remedy box, phone footer · 15 Close with ₹99 + number.
Birth dates are Western (tropical) Sun-sign dates (owner's choice), fixed in slides.js.

## 8. Writing the readings and remedies

- Vedic (sidereal, Lahiri), read from the Moon sign; houses counted from the rashi.
- `python3 tools/transits.py <monday>T00:00 weeks/<monday>/transits.json` for the Monday-Sunday transits (ingresses, retrograde/direct, Moon's path, New/Full Moon). Never guess positions. Name days by weekday.
- Read at least 3 weekly rashi sources for the same week (web search); take what agrees; resolve conflicts with the computed transits; own words only.
- Every line specific and usable (an action, a day, or a caution); every rashi clearly different; at least 3 positives and 1 honest caution per rashi; no fear words; health = general wellbeing only, no diagnoses or medicines; money = no stock, crypto or investment tips; full clear sentences.
- Remedy: one simple, safe, traditional practice for that week tied to the rashi lord or the week's transits (a day, a deity, a mantra, a donation, a lamp). Different for every rashi.
- Write English first, then Hindi.

## 9. Build steps (each week)

1. `mkdir -p ~/tt-kit/weeks/<monday>`; compute transits.
2. Research; write weeks/<monday>/readings.json.
3. `python3 tools/check_text.py weeks/<monday>/readings.json` until ALL CHECKS PASS.
4. `python3 tools/render.py weeks/<monday>` until REPORT is []. (Claude never hand-makes images; only code renders them.)
5. `python3 tools/finish.py weeks/<monday> <label e.g. 14-20Dec>` → contact sheets, cover grid crops, two zips. Look at the contact sheets.
6. Independent review by a separate agent that did not write the readings: astrology against transits.json, Hindi fluency and meaning, format at phone size, grid crop, typos. Fix everything it raises; have it re-check. Never self-approve.
7. Write caption_en.txt and caption_hi.txt (below).
8. Send the owner: the two zips, both captions, both contact sheets, and one line with the week's main transits.
9. Apply owner changes, re-run steps 3-5 and send again.

## 10. Captions

English:
```
Weekly Horoscope | <dates>
Work, love, money, family, health, travel and you — all 12 signs, with a weekly remedy.
Find your sign on slide 2 and swipe to it.

Monthly personal reading with Sakshi at just ₹99: call 70429 07118.
Save this for the week and send it to your family.

#weeklyhoroscope #horoscope #astrology #zodiac #rashifal #tarottalkbysakshi
```
Hindi:
```
साप्ताहिक राशिफल | <तिथियाँ>
काम, प्रेम, धन, परिवार, सेहत, यात्रा और आप — सभी 12 राशियाँ।
स्लाइड 2 पर अपनी राशि देखें और वहाँ तक स्वाइप करें।

साक्षी से मासिक निजी रीडिंग सिर्फ़ ₹99 में: कॉल करें 70429 07118
इसे सेव करें और परिवार के साथ शेयर करें।

#राशिफल #rashifal #saptahikrashifal #horoscope #tarottalkbysakshi
```
Keep 5-8 hashtags.
