# Manwa Na Maane trend reel (Panchayat 5 audio) - 2026-12-11
- Picture: Ghibli-style girl #3 (GPT Image 2.6 via vidIQ), animated 8 s with MiniMax H3 (48 credits).
- Audio per skillset/audio-rules.md:
  - Start: riser + whoosh-long-low + whoosh-long-mid stack, ending at 0.40 s where the song drops in ("Manwa na maane" from song 0.0 s).
  - Carry: song 0.0-7.56 s untouched, -14 LUFS (measured -14.2, peak -1.5 dBFS).
  - End: stem cut (demucs htdemucs --two-stems=drums): drums stop at video 6.40 s, melody/vocal stem gets an echo tail and fades 1.5 s (6.46-7.96). Last 2 s measured: -16 -> -18 -> -22 -> -27 -> -36 dB (falls away).
- In-app song on Instagram: start at song 0.0 s so the phrase lands with the reel.

## v3 (owner feedback: line was cut; whoosh not for every reel; edit to the mood)
- Mood = soft, nostalgic: no whoosh/riser. Song starts on its first word with a 30 ms fade only.
- Full couplet kept: vocal stem shows line 1 at 0-2.8 s, line 2 at 3.3-7.5 s (song time).
- Video stretched to 9.25 s by slowing the last 1.55 s (motion-interpolated, natural motion, no freeze).
- End: drums rest at 7.5 s; melody cut before the next line (7.65 s) and rings out on an echo tail to 9.25 s. Last 2 s: -17 -> -22 -> -28 -> -35 -> -42 -> -52 dB. -13.9 LUFS.
- Rule learned: pick start/end treatments from the reel's mood; never cut a sung line mid-way (check the vocal stem).

## v4 (owner: add "Dori ye kaanchi jod ke, sahi na jaaye dooriyan")
- Whisper on vocal stem: "Manwa na maane / batiyan sataye re bada" 0-6.96 s; "Dori ye kaanchi jod ke / sahi na jaaye dooriyan" 8.44-15.0 s.
- Whole clip slowed 2.1x with motion interpolation -> 16.8 s (frames checked clean). Free; 9 s extension via vidIQ would cost 54 credits.
- Audio: song 0-15.0 s whole; drums rest at 15.0; melody rings on echo tail to 16.8 s. -14.2 LUFS; last 2 s -17 -> -24 -> -30 -> -37 -> -45 -> -55 dB.
