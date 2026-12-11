# J cut and L cut (audio leads or trails the picture)
Status: candidate · For: all · Source: https://www.instagram.com/reel/DZ2Cv-NTV6i/ (2026-12-11)
- What: L cut = picture cuts to the next clip but the previous clip's audio carries on a beat. J cut = next clip's audio starts under the current picture, then the picture cuts.
- Why: L smooths a cut so the story reads easily; J makes the viewer wonder about the coming scene, so they stay hooked (reel: 41 s Hindi explainer with Wolf of Wall Street timeline demo).
- How (ffmpeg): offset the audio stream of clip B by -0.3 to -0.8 s (J) with `adelay`/`atrim` and `acrossfade` over the overlap; for L keep clip A's audio past the video cut by the same amount. Use on every dialogue/voiceover cut in TT talking reels and kids stories (narrator line starting over the previous shot).
