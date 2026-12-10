# Notes: sky swap preview
## What I did
- Wikimedia Commons API (and en.wikipedia API) returned HTTP 429 from this machine's shared IP all session. Worked around with plain category pages (Category:Moonrises, Moon_in_twilight, Crescent_moon, Sky_with_the_Moon) to get file names, then upload.wikimedia.org 1280px thumbnails (md5 path) and each file's `?action=raw` wikitext for the licence. 22 downloaded, 14 used; all licences recorded in credits.txt (raw wikitext saved in img/lic/).
- Sky fit: cover-crop to 1080x1920, auto-centred on the brightest blurred point (the moon) placed at ~33% height; per-shot colour tint ramps indigo → gold; bottom gradient darkens toward the rooftop.
- Silhouette: PIL polygons drawn at 2x then LANCZOS-downscaled (clean anti-aliased edge), shifted to sit on a parapet at y≈1645.
- Finale: real full-moon photo (Luc Viatour) screen-blended at 900 px onto a drawn indigo→gold gradient + soft glow (blur 40). Gradient is code-made, moon is a real photo.
- Text: Poppins Bold 78 px, white, blurred offset shadow, centred at y≈300–410 (top third).
- Audio: numpy 100 BPM beat grid; every cut lands on a beat frame (frame counts rounded from cumulative time, no drift).
- Encode: frames piped to ffmpeg, libx264 -preset veryfast -crf 18, yuv420p, AAC 160k, +faststart. Render ~10 s.
## Fix pass (once)
- Dropped two skies that read badly behind the figure (03 UConn: a building blacked out half the frame; 21 Popayán: too dark), replaced with 09 (huge gibbous) and 14 (Beaver moon). Moved the parapet/figure down 110 px; the black band at the bottom was too tall.
## Gaps
- No Sakshi cut-out yet: the drawn silhouette is a placeholder (simple, a bit geometric). Swap in rembg cut-out of Sakshi, filled black, same position.
- No licensed song: the beat track is a placeholder; real post uses an in-app Hindi song, and cut times must be re-snapped to that song's beats (librosa onset).
- Moon phase order is approximate (some "crescent" photos are waning/morning shots). Purnima date not included in text (needs astro-engine date).
- Thumbnails are 1280 px wide, so landscape shots are upscaled ~2.25x (soft at full size). For the final, download originals.
- Some upscaled shots (07 B&W, 11) don't match others' colour; a stronger shared grade would help.
- CC BY-SA images need attribution in the post caption or credits.
## Settings that helped
- Brightest-point crop keeps the moon visible above the figure in most shots.
- 2x supersampled silhouette = clean edges at 1080p.
- Two-speed cutting (2 beats then 1 beat) reads as a build into the full-moon payoff.
