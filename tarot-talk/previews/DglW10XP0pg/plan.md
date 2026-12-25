# Plan: Line-art mind, tears put out the inner fire (tarot-talk) — 12 s 9:16, cost 0
Shot (one continuous, 30 fps, 1080x1920, code-drawn PIL frames):
- Profile: multi-strand white line-art (6-8 jittered strokes per hair curve, 1.5-2.5 px, slight glow), facing right, ~80% height, black bg; closed eye with lashes.
- Fire: layered flickering flame polygons (amber->yellow core, blurred glow) on 3 logs inside head at temple, ~9% width.
- 0-1 s: still, fire burning. 1-9 s: tears drip from eye (~1 per 0.8 s) into a bucket held by a tiny glowing white stick figure (~5% height) under the eye; figure walks to fire (1.2 s), tips bucket (water arc), walks back — 3 trips, flame shrinks 100%->60%->25%->0.
- 9-12 s: smoke wisps rise and fade; figure sits beside embers.
- Caption 8.5-12 s: 'Kuch aansu aag bujhane ke liye hote hain.' Caveat-style light handwriting font (or DejaVu fallback), #ddd, small, lower third, 0.25 s fade (user note asked for shortest caption).
Audio: tarot-talk/assets/audio/music/indian-calm-yaman-D-48s.mp3 (repo track) from 0, fade out last 2 s (audio-rules); soft pluck feel. When posting, use an in-app melancholic hum/vocalise.
Tools: Python PIL + numpy, ffmpeg libx264 -preset veryfast. Cost 0.
