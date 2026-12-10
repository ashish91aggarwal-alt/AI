# Five cinematic transitions
Status: candidate · For: all · Source: https://www.instagram.com/reel/DgxIaQjhh1h/ (2026-12-10)
- **Mask cut:** wipe to the next shot behind an object edge crossing the frame (pole, door, person). ffmpeg: animated alpha mask following the edge; or shoot a foreground pass.
- **Morph cut:** same framing, subject changes via optical-flow morph (ffmpeg `minterpolate` between the two frames, or a face-aligned crossfade).
- **Dip to black:** 4–8 frames to black between beats; for mood, chapter or time change (trailers, flashbacks).
- **Speed-ramp cut:** speed up the end of clip A and the start of clip B (`setpts` ramps) so the cut hides in the blur.
- **Rapid cut:** clips under 0.5 s, each synced to a sharp SFX hit (sfx-library boom/whoosh) for energy.
