# Plan: static Shiv-Parvati art + romantic song (tarot-talk), 10 s, 1080x1920, 30 fps, cost 0
- Painting: "Shiva and Parvati. Gouache." Wellcome Collection V0018247, Public Domain Mark, https://wellcomecollection.org/works/kqrdgcga (Indian miniature; the two look into each other's eyes, night-blue ground). Trial asked for a generated Kailash/tapasya painting; a real public-domain one keeps it free (Ashish's note on another trial: use direct images, not generation).
- 0-10 s: one static 9:16 crop, tight on the two faces and upper bodies, frame/border cropped out. No zoom (matches source). Grade: deeper green-blue ground, warm gold highlights, soft vignette, light grain baked once.
- 7.0 s: small text fades in over 0.5 s, lower third inside safe zone: "Jiska intezaar hai, / woh bhi soch raha hai" (cream serif, soft shadow).
- Audio: repo track tarot-talk/assets/audio/music/indian-calm-yaman-D-48s.mp3, 0.5 s riser + whoosh-long-low/mid into the music, 2 s fade-out. Posting: trending Hindi love song from the in-app library.
- Caption: 3-line general love reading + 'Comment SHIV'.
- Tools: PIL + ffmpeg. Cost 0.

## Review and score (separate agents)
- Plan: ok with fixes (correct work link, tighter crop, gentle masked grade, dark band behind text, named riser stack); applied.
- Score, round 2: timing 5, framing 3, motion 5, text 4, grade 3, audio 3, feel 2. After it: green shift masked to the ground only (not re-scored).
- Gap: reads as a museum miniature, not an intimate cinematic close-up. A tender-touch painting closes it: 1 AI image, 12 vidIQ credits (GPT Image 2.6), only after Approve spend.
- For Ashish: "woh bhi soch raha hai" sounds like a sure claim; safer with "shayad".
- Rebuild: python3 build.py <Wellcome V0018247 full jpg> <outdir>; bash ../mix_calm.sh <outdir>/s_silent.mp4 preview.mp4 10 2
