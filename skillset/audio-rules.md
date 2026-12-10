# Audio rules for every video (all projects)
Status: approved (Ashish, 2026-12-10) · For: all · Source: https://www.instagram.com/reel/DdB4252osao/ 

1. **Music never ends abruptly.** Every video's music must end on a musical ending: cut the track at the end of a phrase/bar (find it with librosa beat/onset tracking) and/or add a fade-out of at least 1.5 s (ffmpeg `afade=t=out:st=<end-1.5>:d=1.5`). Never just stop the track at the video's last frame.
2. If the video is shorter than the phrase, either trim the edit to land on the phrase end, or fade over the last 1.5–2 s and add a soft tail (reverb tail or a closing hit from tarot-talk/assets/audio/sfx-library).
3. In-app songs (Instagram): pick the start point so the song's phrase ends with the reel; note the start time in the post notes.
4. Check before delivering: listen to the last 3 s (or look at the waveform/loudness of the last 2 s: it must fall away, not drop from full level to silence).

## Three ways to end music (from the source reel)
1. **Stem cut:** split the track (demucs `--two-stems=vocals` or `htdemucs` free, local) and at the end keep only the melody stem for the last bar, with reverb on its tail (`aecho=0.8:0.85:60|120:0.4|0.25` or a convolution reverb). Drums/bass stop, the melody rings out.
2. **Reverb tail:** cut on a beat, then add a studio reverb so the last hit decays naturally over 1.5–3 s instead of stopping.
3. **Riser + whoosh stack:** at the end, a riser into a mid + low whoosh (tarot-talk/assets/audio/sfx-library: whoosh-long-mid, whoosh-long-low) masks the cut; the music stops under the whoosh.
Plain fade-out is the fallback when none of these fit.

## Music start (riser + whoosh stack)
Source: https://www.instagram.com/reel/Df2W13mMTFC/ (2026-12-10). Before the music drops in: a riser ending exactly where the music starts, with a deep whoosh and a mid whoosh stacked under it (sfx-library whoosh-long-low + whoosh-long-mid). Never just start the track cold.

## Film-score layering for big moments
Source: https://www.instagram.com/reel/DcyZwUmBO56/ (2026-12-10). Build up to a drop in layers: tonal hit → story loop → 2 drones → cello melody → 2 transition hits (piano ping, whoosh pound) → the song's vocal stem → 3 stacked risers → drop. Use for reveals and trailer-style intros; keep each layer quiet so the stack stays clean.
