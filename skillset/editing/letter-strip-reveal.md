# Beat-synced letter-strip reveal
Status: trial (tarot-talk) · For: tarot-talk, ambient, kids · Source: https://www.instagram.com/reel/DgREMTgIzmA/ (2026-12-10)
Worked example: `tarot-talk/videos/mahadev-letter-strip/` (render2.py, photo fetch scripts, credits).

## What the reference does (watched frame by frame, 10 Dec 2026)
- Word VARANASI, 8 strips, on black. Audio: "Pralayam Pralayam" (Varanasi film, SS Rajamouli).
- Strips **cut in** left to right on drum hits. No slide, no zoom, **no divider lines**: strips butt edge to edge.
- Each strip is a full-height vertical crop of a different photo (sadhu, river, fire, ghats, Shiva face…).
- Letters stay hidden until every strip is in, then **all appear together**: small white serif, wide spacing, lower third (~76% height), one centred per strip.
- Then full-frame **fast cuts on the beats** (aarti, red fireworks, flying birds over sand), about 1 per beat.

## How we build it (no tokens per frame, no paid calls)
1. Photos: Wikimedia Commons only, CC0/CC BY-SA, via the API with a User-Agent and 15–20 s gaps (it rate-limits with 429). Pick by title words (pick.py) so the subject is right (e.g. rudraksha beads, not leaves). Check a contact sheet before rendering. Credits go in the reel caption.
2. Music beat grid: play the track on YouTube in the built-in browser, capture the audio in-page (hear-video-sound skill) and detect low-band onsets. Beat differs by version: YouTube cut 0.6725 s; owner's file (Shobhit Agarwal, 67.9 s) 0.602 s (~100 BPM), song start 17.598 s. Always re-measure on the file actually used (fit period+phase to low-band onsets).
3. Timing (render2.py): black → strip i on beat i+1 → letters on the beat after the last strip → one full-frame cut per beat (slow 6% push-in) → end card. Small white flash on each hit.
4. Export the video **silent**. Never download or mix the film song. Add it in the Instagram app at upload, starting at the measured cue (Pralayam: 0:09.6).
5. Never synthesise drums or clicks for this format (owner rejected that). Only the real track goes on top.

## Mistakes made on the first try (don't repeat)
- Built without opening the reference: added gold divider lines, slide-in strips, big glowing letters, made-up sound. Always watch the source first.
- The reference is listed in `value-inbox/log.jsonl` and `skillset/trials.md`. Look there before saying there is no reference.
