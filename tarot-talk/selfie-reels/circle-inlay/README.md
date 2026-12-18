# Circle-inlay selfie reel (yellow-saree reference format) — status: in test, not approved yet
- Render: `python3 circle_reel.py plan.json out.mp4` (TEST=t1,t2 for a preview tile). Needs RVM alpha (tt-selfie-studio-reel matte.py).
- **iPhone HDR source (HLG/BT.2020): always tone-map first** or the video looks washed out:
  `ffmpeg -i in.mov -vf "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" ...`
- Look: original light (no grade), room blurred only. Inlays = real stock clips (tarot-talk/assets/stock-video).
- Stock: Pexels direct files work from the cloud workspace: https://videos.pexels.com/video-files/<id>/<id>-hd_1080_1920_<fps>fps.mp4 (find ids via the browser).
- SFX: real recorded CC0 from freesound.org (tarot-talk/assets/audio/sfx-library/real, sources in SOURCES.md). Music ducked under voice, ends with fade + reverb tail (skillset/audio-rules.md).
- 60 s Mulank 2 reel (18 Dec 2026): plan60.json. Speed 1.25x (voice pitch kept); SFX + music ducked under voice.
- Fast matting: matte_ranges.py (RVM mobilenetv3, half-res input) on kept ranges only (~5 fps on 2 CPU cores).
- Pexels clip by id: pexget.sh <id> <name> (older ids work; newest ids use other file names).
- Framing gate: autoframe.py (YuNet faces, model face_yunet.onnx from opencv_zoo via media.githubusercontent.com) moves the circle/clip so no stock face sits under the circle, badge or captions. Run it after writing shots, before rendering.
- Full Mulank 2 reel (109 s): planfull.json. Comment-CTA lines cut (link-only rule); CTA card 'LINK IN BIO' from the report line to the end. rupee_note = Pexels 19498134.
- SFX: vidIQ free library (sfx-library/vidiq), reviewed by an independent agent (cut 67->49 cues: no cut-back whooshes, no cha-ching, no pop machine-guns). No bowls/chimes (owner: felt like a temple). Music: lo-fi piano (Freesound CC0 688675), not ragas.
- v3 effects (owner asks): max ~3 whooshes per reel; confetti on boons (positive sfx: sparkle, level-complete, applause, coins); negative sfx + camera shake on warnings/losses (error beep, tension wire, dark stinger, descending whistle); neon sparkling hearts on wedding/partner clips; vocal fx: echo on payoff lines, phone filter on asides (plan keys: fx, vfx).
- SFX source via git: github.com/wyzowl/sfx-kit (CC0, 320 video SFX with use_for/avoid_for/level data; clone it, pick by sounds.json). Used: money-notes (bill counting), celebration-popper/confetti, notification-success-*/failure-*, shimmers. Avoid meme-sound repos (ripped clips = copyright risk).
- Bill counter machine: Freesound 178097 (CC0) -> sfx-library/real/bill-counter-machine.wav
- Mulank 5 reel (IMG_2394): mulank5/plan5.json; 2 false-start takes + comment-CTA line cut.
- Mix fix (owner: SFX sounded low quality): SFX bus ducking gentle (2.5:1), all SFX from sfx-kit (vidIQ pops/whooshes are dull, <2 kHz), loudness = fixed gain to -14 LUFS + 2-stage limiter (no dynamic loudnorm pumping). Big words drawn IN FRONT of Sakshi (dive_front) — owner: words were hidden behind her head.

## Circle framing of the presenter (Dec 2026 fix)
- The face circle is framed on her real face (YuNet, smoothed), not on the hair-top of the matte: big hair pushed her face to the bottom and left the top of the circle empty.
- Crop half-size = 0.92 × face-box height; crop centre = face centre + 0.1 × face height, so the face sits at about 45% height and fills about 54% of the circle.
- Falls back to the matte method only if no face is found.

## Instagram safe layout (Dec 2026 fix)
Instagram's UI covers the top ~250 px (Reels header), everything below y 1560 (caption, name, audio) and the right buttons (x > 930, y 1000-1560). Positions now:
- hook at y 340/455; full-frame badges at y 280; CTA card y 300; big words y >= 390; chips y >= 330.
- circles at y 520 (top) or 980 (bottom), x 300 / 540 / 740.
- under a top circle, chips and big words move below the circle.
- captions centred at x 505, wrapped at 800 px, at y 1250 (full) / 1345 (circle); long English sublines wrap to 2 lines.
- check with `SAFE=1 TEST=t1,t2,... python3 circle_reel.py plan.json x` (TEST times are cut-timeline seconds, before the speed-up); the red bands mark the Instagram UI.
