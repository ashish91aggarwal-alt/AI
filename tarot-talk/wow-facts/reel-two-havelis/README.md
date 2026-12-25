# Reel: two havelis (fact bank idea 42)
Shukra stays in Shani's dasha exactly as long as Shani stays in Shukra's: 3 years 2 months. One haveli stands twice across night water with the light reversed. One unbroken shot; every frame is a pure function of time.

Work in `/tmp/hv` (paths in the scripts point there). Needs `pip install bpy` for the picture and opencv, OpenEXR, numpy for finishing.
1. `world.py`: the building, from rules in metres
2. `python bake.py 2048 16`: lamp and moon light on the stone, once (about 8 minutes); then `python smooth.py`
2b. `python carpet.py`: the two woven carpets (needs Cinzel black as `fonts/cinzel.ttf`, made from the @fontsource/cinzel package)
3. `python shot.py 720 1280 8 24 fin4 0:773`: frames, about 5 s each on 4 cores (1080x1920 about 22 s); safe to restart
4. `python film.py fin4 pic.mp4 24 773`, then `python plan.py pic.mp4 720 1280 24`
5. `edit.py render edl.json out.mp4` from `../reel-672/`

New voice: replace `g0.wav` to `g4.wav`, set `ST` and `END` in `plan.py`, and move the camera keys in `shot.py` (`camera`) to match.
Music and water are the ones used in `../reel-672/`.

Open for the full reel (second review): the bottom knob of the lantern looks faceted from close (more segments in `lantern`), a plain block sticks out of the right pillar at the end (the side blocks "where the arches begin" in `world.py`), finer marble on the walls, slightly softer arrival at 11.5-12.5 s, and the closing lines with the link-in-bio CTA.

## Version 2 (25 Dec 2026): meaning first
Ashish on version 1: cool graphics, but the meaning takes time. So the lines say "mushkil waqt" and "sukh" outright, flat labels put each name and its time inside the scene (hall name, lantern name, "3 saal 2 mahine"), and the shot holds longer at the end (30.8 s). `plan.py` holds the new line times. Still a 720p preview with the guide voice.
First-time viewer tests moved the main point into the first line ("3 saal 2 mahine sukh ke bhi hain"): understood at about 3 s instead of 18 s.

## Version 3 (25 Dec 2026): Mughal carpets and flying words
Ashish: "Mahadasha shall be a detailed carpet mughal may be / And lamp wordings shall fly by like 3d spacing". `carpet.py` draws each hall's carpet with its mahadasha name woven in; `shot.py` lays it under the baked floor light and hangs the lamp words as solid letters (`WORDS`) that the camera passes. The name on the golden carpet is swapped for plain pattern while out of sight, so it never reads upside down. 32.2 s.
