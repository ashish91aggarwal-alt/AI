# Editing techniques learned

## 2026-12-09: Beat-synced sky-replacement montage
- What: fixed foreground subject (silhouette on a rooftop ledge) held still while the sky behind it swaps every beat (0.5-1 s): sunsets, giant moons, purple clouds. 15 s, Hindi/Urdu pop track, no voice, no text. Shown as a phone-editor screen recording.
- How with our tools: cut the subject out once (rembg / segmentation), make 15-25 sky plates (image gen or free stock), ffmpeg overlay with beat times from librosa onset detection; one cut per beat. Cheap: 1 subject + sky stills.
For: tarot-talk, hindi-romance, ambient
Status: trial sent for tarot-talk (waiting review)
- Fit: Hindi romance edits, ambient/moon moods, Tarot Talk transit/moon-phase reels (subject = Sakshi cut-out, skies = moon phases).
- Example: https://www.instagram.com/reel/Da2bSB3P1Qu/
