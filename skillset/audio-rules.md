# Audio rules for every video (all projects)
Status: approved (Ashish, 2026-12-10) · For: all · Source: https://www.instagram.com/reel/DdB4252osao/ (technique details to be added when that reel is triaged)

1. **Music never ends abruptly.** Every video's music must end on a musical ending: cut the track at the end of a phrase/bar (find it with librosa beat/onset tracking) and/or add a fade-out of at least 1.5 s (ffmpeg `afade=t=out:st=<end-1.5>:d=1.5`). Never just stop the track at the video's last frame.
2. If the video is shorter than the phrase, either trim the edit to land on the phrase end, or fade over the last 1.5–2 s and add a soft tail (reverb tail or a closing hit from tarot-talk/assets/audio/sfx-library).
3. In-app songs (Instagram): pick the start point so the song's phrase ends with the reel; note the start time in the post notes.
4. Check before delivering: listen to the last 3 s (or look at the waveform/loudness of the last 2 s: it must fall away, not drop from full level to silence).
