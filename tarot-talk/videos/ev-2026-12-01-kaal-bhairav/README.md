# ev-2026-12-01-kaal-bhairav: cinematic event reel (reference build)

The first reel in tt-event-cartoon cinematic mode, approved by the owner on 1 Dec 2026. Reuse its cast, effects kit and mix for the next event reels.

## Files
- `cast/`: scripture-based characters in pure SVG code. Bhairav (four arms: damaru, trishul, khadga, kapala; flame hair; bead cords that swing), Brahma (seated, 3 front-visible heads, talking mouth), desi dog (tail joint chain, neck bend to eat), flat cartoon hands, Meru and Kashi scenes.
  The root-level `*.js` files are one-line shims, so `anim/` can `require('../scenes')` etc.
- `anim/`: the film. `film1.js` is 0-22 s and `film2.js` is 22-59.5 s; `film.js` joins them.
  - `fx.js`: 2.5D camera, hover, shake, embers, flares, titles that auto-fit.
  - `live.js`: smooth joint motion and the tandav choreography.
  - `walkers.js`: walk, leap and silhouette helpers.
  - `venv.json`: the voice envelope that drives the lip movement.
- `audio/mix.py`: the final mix. It uses the ElevenLabs score and SFX in `audio/sfx/` and the voice in `audio/voice/`. Settings: -13 LUFS, true peak -2 dBTP, voice 8-12 dB over the bed.
- `out/`: the final reel (compressed copy) and the cover.
- `SCRIPT.md`, `SCRIPT_v3.md`, `POST.md`: script, earlier draft, caption and pinned comment.

## Render
```bash
# one still:   node anim/stills.js anim/film.js out/s 15.5
# full reel:   node anim/render.js anim/film.js out/frames 59.5 24       (2 workers, about 17 min at 1080x1920)
# a range:     T0=48.0 node anim/render.js anim/film.js out/r 11.5 24   (re-render only what changed)
# draft:       DRAFT=1 ...                                              (540x960, about 8x faster)
python3 audio/mix.py out/mix.wav 59.5
ffmpeg -framerate 24 -i out/frames/f%04d.jpg -i out/mix.wav -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest out/reel.mp4
```
`render.js` loads Playwright from `/opt/npm-tools/node_modules/playwright` and Chrome from `/usr/bin/google-chrome`. Change both paths for another machine.

## What the owner asked for (the method)
See the tt-event-cartoon skill, sections 1b, 3 and 5b. In short:
- No random wobble, only smooth designed arcs.
- Silhouettes made from the real cast.
- A loka montage of restless leaps.
- An "earth shakes" impact.
- A tandav locked to the beat, with props that move.
- ElevenLabs score and SFX, never synthesised chants or effects.
- Hindi lines voiced from Devanagari when a word is mispronounced; each take checked with faster-whisper.
- Key words timed to the matching action.
- All text in the Instagram safe zone, in the bold Anton style.
