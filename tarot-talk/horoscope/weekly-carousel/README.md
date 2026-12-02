# Weekly horoscope carousel (Tarot Talk By Sakshi)

Weekly rashi horoscope as two Instagram carousels (pure Hindi + pure English, 15 slides each, 2160 x 2700 PNG).
Draft every Friday by 12 pm IST, posted Saturday 7 pm IST, covering the coming Monday to Sunday.

- `SKILL.md` — the `tt-weekly-horoscope-carousel` skill (method, slide plan, rules, review gate)
- `setup.sh` — installs pyswisseph, playwright, Pillow and the free fonts (needs network)
- `renderer/` — `slides.js` (layout, TT Ivory Gold theme), `lib.js` from Lemo-Opuscar `gilded-illumination` (MIT, see LEMO-OPUSCAR-LICENSE), `index.html`, `theme.json`
- `tools/` — `transits.py` (Lahiri sidereal transits), `check_text.py`, `render.py`, `finish.py` (contact sheets, grid crops, zips)
- `sample/` — the 7-13 Dec 2026 readings and captions
- `FRIDAY_TASK.txt` — text for the Friday 7:31 am IST scheduled task

Install as a skill: zip this folder as `tt-weekly-horoscope-carousel/` and upload it once in Claude skill settings. Every run pulls the latest code and SKILL.md from this folder on `main`, so later fixes only need a push here, never a new upload.
Run by hand: `bash setup.sh`, then follow section 9 of SKILL.md.
