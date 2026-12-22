# Plan: watercolour doodle + arc quote (tarot-talk), 8 s, 1080x1920, 30 fps, cost 0
- 0-8 s: one shot. White paper #f7f6f2 (multi-scale grain + emboss), faint uneven yellow wash. Face-up girl (closed-eye smile, hair spread, arms out), yellow dress of layered translucent strokes + crayon hatch + sketchy outline, ~78% frame width, slightly above centre, spinning CCW 10 deg/s, no sway.
- 0.6-3.6 s: arc text types letter by letter just above the dress: "aapki khushi, aapki zimmedari" (Caveat, OFL, from npm @fontsource/caveat, #444, lowercase); 3.6 s tiny code-drawn sparkle (no emoji font).
- 6.5-8 s: small plain line under the figure: "aaj ka tarot message: comment HAPPY".
- Audio: numpy-synthesised soft piano + convolution reverb, 2 s fade-out (audio-rules.md). Posting: in-app soft piano, phrase ending at 8 s.
- Tools: Python/PIL/numpy + ffmpeg (libx264 veryfast, yuv420p, AAC). Cost 0 (vidIQ watch 10 credits, research).
- Research: vidIQ walkthrough of https://www.instagram.com/reel/Df05_I6g36_/ (single shot, slow CCW spin, typed arc text, watercolour paper, soft piano).
- Rebuild: python3 build.py <outdir>

## Review
- Plan ok; first score 4/3/3/3/2/4/2. Round-1 fixes applied (scale, no disc, CTA line, slow spin, handwritten font, white embossed paper, stroke dress, face-up girl). Not re-scored.
- Remaining gap: dress yellow paler and less painterly than ref; paper texture finer than the ref's rough cold-press.
