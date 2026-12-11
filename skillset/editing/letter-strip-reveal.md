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
2. Music beat grid: play the track on YouTube in the built-in browser, capture the audio in-page (hear-video-sound skill) and detect low-band onsets. Correct track: 'Varanasi - Rana Kumbha' audio (100.3 s): beat 0.667 s, first beat 0.56 s, owner's pick: use the drum section from 5.5 s (strips on beats 5.90-9.90 s), letters on the next beat, full-screen cuts start with the vocals at 11.23 s. Other cuts differ (Shobhit Agarwal 67.9 s cover: 0.602 s), so re-measure on the file actually used.
3. Timing (render2.py): black → strip i on beat i+1 → letters on the beat after the last strip → one full-frame cut per beat (slow 6% push-in) → end card. Small white flash on each hit.
4. Export the video **silent**. Never download or mix the film song. Add it in the Instagram app at upload, starting at the measured cue (Pralayam: 0:09.6).
5. Never synthesise drums or clicks for this format (owner rejected that). Only the real track goes on top.

## Mistakes made on the first try (don't repeat)
- Built without opening the reference: added gold divider lines, slide-in strips, big glowing letters, made-up sound. Always watch the source first.
- The reference is listed in `value-inbox/log.jsonl` and `skillset/trials.md`. Look there before saying there is no reference.

## Somvar (Monday Shiv blessings) version, 10 Dec 2026
- Length 18.6 s: song 5.5 → 24.1 s, so it ends where the vocal phrase ends (gap at 24.0 s).
- After the cuts, the last cut (Kedarnath) is held with a slow push-in while the vocal goes on.
- Overlays: a "SOMVAR · SHIV ASHIRWAD" tag on a dark pill at the top, the subject name on each cut, and a dark bottom gradient behind all text.
- CTA is link-based (owner rule, no comment keywords): "Om Namah Shivaya" → "Is hafte Mahadev ka sandesh aapki rashi ke liye" → a pulsing "Bio link par click karein" button that beats in time with the song → "Apni kundli ka Shiv upay paayein".
- Don't use watermarked photos in full screen (the b/w aarti photo was dropped).
- v5 (owner: "the first slide show is perfect", keep it as it is): the full-screen part now uses the other editing skills: warm grade (aalap montage), alternating slow zoom plus a punch-in on each hit, big place-reveal name cards (place-reveal), rising diya embers, and soft gold light rays on the held frame (lighting-moods: projector = enlightenment).
- CTA (owner's words): "Is hafte Mahadev ka sandesh jaanne ke liye / Consultation book kijiye (link bio mein) / aur unka ashirwaad sabko bhejiye".
- v6 (owner: v5 too weak; use our skills, e.g. the saas-bahu reel). Effects taken from tt-selfie-studio-reel:
  - Held end frame: the Murudeshwar Shiva (Commons 3840 px), cut out with rembg isnet-general-use, background dusk-graded.
  - Letter dive: a big gold DM Serif "MAHADEV" behind the statue.
  - Orbit ring: "OM NAMAH SHIVAYA" circling his head, with the back half passing behind him.
  - Two-tier CTA: a small Poppins phrase, then a big yellow keyword "CONSULTATION", then a red "Book karein: Link in Bio" button pulsing on the beat.
  - Share sticker: "Mahadev ka ashirwaad sabko bhejiye", held 4 s, above y 1620.
  - Real SFX from the skill's library under the song: boom when the vocals start, a short whoosh on each cut, a long whoosh into the Shiva frame, a whoosh on the keyword, a ding on the button.
- v7 (owner notes):
  - The orbit ring must never cross the deity's face. It is now a halo drawn fully behind Shiva.
  - The top chip now says "Mahadev ka ashirwaad sabko bhejiye", in a glowing maroon/gold banner on every full-screen shot and the end frame. The bottom sticker was removed.
  - MAHADEV rises from behind the temple roof, clipped at the roof line.
  - Depth: the photo is split into layers: a sky plate (statue removed by row interpolation), Shiva (rembg mask above the roof line), and the roof plus Nandi. Shiva rises 320 px from behind the roof while Nandi stays still in front. A long whoosh plays under the rise.

## Quality notes
- Strip width = ceil(W/N)+2 px, pasted at round(i*W/N). Otherwise 1 px black seams show.
- Letters: fade in over 0.12 s with a thin black stroke, so they read on bright strips.
- When resizing a pre-enlarged plate for zoom, resize straight to (W*z, H*z). A double scale leaves black borders.
- v8 (owner notes):
  - The share chip appears only on the last scene.
  - The music ending follows skillset/audio-rules.md, method 1 (stem cut). demucs htdemucs `--two-stems=drums` splits the song (free, CPU, about 15 s). The drums stop at the start of the last bar (song 21.24 s). The vocal and melody stem plays on to the phrase end (song 23.9 s), then rings out on an echo/reverb tail to 20.4 s. Measured falloff: -22 → -27 → -33 → -58 dB over the last 2 s, with no drop from full level.
- v9 ending fix (owner: the last word sounded weak, the lyric was not ending properly):
  - Lyrics (lyricsraag.com): "Pralayam Pralayam Dushkruta Valayam / Prabhalam Prachalam Durdhama Nilayam / Rana Kumbha!".
  - Measured vocal gaps on the demucs vocal stem: line 1 runs song 11.15–17.0 and line 2 runs 17.25–23.9. The gap at 23.90–24.15 is the line end.
  - v8 faded from 23.7, which clipped "Nilayam" and leaked the next phrase. The rule now: keep the full level to the exact gap, a 80 ms fade inside the gap, then a 10-tap echo/reverb tail (about 1.5 s, measured -20 → -26 → -30 → -34 → -38 → -44 dB).
  - Whisper cannot transcribe this Sanskrit vocal, so find line ends from vocal-stem silences (≥0.2 s below -40 dB).
