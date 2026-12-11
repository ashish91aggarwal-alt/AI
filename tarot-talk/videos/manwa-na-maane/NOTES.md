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

## v5 plan: "fading partner" (owner: 2-person frame, partner fades; stop the scroll; caption does the rest)
Skills used: editing/ghost-effect.md, editing/sky-swap.md (approved), editing/lighting-moods.md (golden hour = nostalgia), audio-rules.md.
- 0.0 s frame 1: couple laughing with chai, BUT he is already 15% see-through (ghost-effect). Odd detail = scroll stop ("why is he transparent?"). No text.
- 0-7 s ("Manwa na maane / batiyan sataye re bada"): she laughs, leans on him; steam from both kulhads; he slowly glows warmer and more see-through (15% -> 50%).
- 7-8.4 s breath gap: sky swap starts, golden sunset slides to dusk (beat-synced per sky-swap.md).
- 8.4-13.7 s ("Dori ye kaanchi jod ke / sahi na jaaye"): he turns to golden dust drifting up into the sky; her laugh softens; his kulhad's steam stops.
- 13.7-15 s ("dooriyaan"): he is gone; she turns her head to the empty place; only her kulhad steams. Sky is night, moon.
- 15-16.8 s: echo tail (v4 audio), hold on her face.
- Build: paid image-to-video from the full-size couple frame (one clip, model does the dissolve and her turn = natural joint motion), then local: ghost opacity ramp, sky swap, gold particles, grade (warm -> cool). Audio = v4 mix.
- Needs: full-size couple image (941x1672) from ChatGPT chat "Create sunset anime image" (owner uploads).

## v5 built (2026-12-12 00:2x IST)
- Owner images from ChatGPT looked washed out: graded locally (contrast 1.12, saturation 1.35, gamma 0.95, S-curve) to match the earlier rich look.
- MiniMax H3 10 s from the graded couple frame (60 credits). Model left his head floating ~0.7 s: fixed locally by blending his area toward a clean end plate (ghost 12% from frame 1 -> 30% -> gone by 7.2 s), warm glow + rising gold dust.
- Slowed 1.656x (motion interpolation) to 16.75 s; audio = v4 mix (both lines, echo tail).

## v6 (35 s, owner audio with 2 paras)
- "Something is wrong" from frame 1: boy grey/cold, 38-50% see-through, flickers fully away on a few frames; she stays in full colour. Hook text 0-3.5 s: "Dhyan se dekho... kuch toh galat hai".
- Memory (v5 clip, 16.75 s) -> 0.75 s white flash -> present night girl crying (girl3 clip slowed 2.39x, 19.1 s).
- Lyrics on screen at 70% height, timed by whisper on the vocal stem: L1 0-5.8 / 17-23.2, L2 8.5-16.4 / 25-32.9.
- Audio: full 34.5 s owner clip, drums rest at 32.95, melody echo tail to 35.0; louder per owner: -11.8 LUFS, TP -1.

## v8 (owner): no flicker/glitch, boy only faded grey; one solid caption whole reel: "Wo aaj bhi yaad aate hain..." (Lora italic, top 13%).
