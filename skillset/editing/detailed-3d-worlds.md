# Richly detailed 3D worlds made only with code

Status: approved look (Ashish, 25 Dec 2026, on the year-walk preview: "Mesmerising graphics"). He also said it is "very slow", so follow the speed part. Worked example with all code: [reel-year-walk](../../tarot-talk/wow-facts/reel-year-walk/README.md).

## 1. Meaning first
- Say the idea in the first line. Show it happening; a colour change is only a label. Hard time = steep climb, heavy stone, slow shoves. Easy time = level garden, the same load turned to marigolds.
- Names are objects in the world: woven into a carpet, cut in a medallion, standing as solid letters.
- Sizes tell the truth: one gate is one year, so stretches are as long as the real periods.

## 2. What makes it look carved, not modelled
1. **Three sizes of detail on every object:** big shape (arch), middle ornament (flame scrolls, lotus rows, twisted rope), small rhythm (beads, rivets, dentils). Stop before the big shape gets lost.
2. **Model the ornament, do not paint it.** Write small generators once (`ornate.py`: scroll, lotus, bead row, lathe, garland) and place them along the arch curve. Repeat one gate as an instance, two variants are enough.
3. **Two materials in contrast:** dark rough stone against warm polished gold. Gold gets dirt in its hollows and roughness that varies.
4. **Textures as pictures with height maps** (`textures.py`): cracks, flags, earth, metal wear.
5. **Small warm lights close to the ornament** (lamps at eye height and at the foot), plus one low sun. Light from the side shows carving; light from the front kills it.
6. **Depth:** something near, the subject, and something glowing far away. Mist that thickens with distance. Rows of gates give scale.
7. **Life in the cracks:** dry grass, rocks, bushes, petals, dust that only falls where it belongs.
8. **Finish** in `post.py`: bloom, one film curve, light grain, darker corners.

## 3. Camera
- Hard places: slow, small sway, shove and stall. Easy places: smooth glide.
- Cut on a matching shape (marigold ball to marigold ball).
- A view from far above explains, so put the headings there. Then return to the ground for the feeling.

## 4. Speed without losing quality (4 processors, no GPU, 720x1280)
Measured: about 95% of the time is light calculation, so only fewer full frames or a GPU help.
1. **Pictures instead of live noise** in materials; plain colours for light that has bounced; hide gates and lamps the shot cannot meet. 24 s became 10 to 17 s a frame.
2. **Draw every 4th frame in full, rebuild the rest from depth** (`warp.py`): render the frames between with 1 sample and the position pass, look each pixel up in the finished frame before and after, and keep doubtful pixels inside the colours around them. Closer to the true frame than motion guessing (error 3.0 against 4.0; with 8-frame steps 3.4 against 6.8). On the 120-gate shot 129 frames took 18 minutes instead of about 45.
3. Things that move by themselves (rolling ball, dust, words tied to the camera) need their own movement in the lookup, or draw those shots in full.
4. **Motion guessing** (`interp.py`) is good enough for slow dark shots and slow views from above, every 2nd or 4th frame. Not for flowers, gold or a rolling ball.
5. Stills first, then every 16th frame of the whole film, then the rest. Changing the ending after the render cost the most time.
6. Run no more than two renders side by side.
7. A rented GPU is the big step (minutes, not hours). It costs money, so ask first with the price.

## Film look instead of game look (Ashish, 25-26 Dec 2026)
His words: "Humari video is mostly game type, Not production hollywood movie type", then "Shukra mahadasha shall be bright not so dark to just match the theme".
- **Light with a reason.** One low sun from ahead or the side, never from behind the camera. Cut the fill light to about a quarter. Dark scene: half or more of the picture close to black. A game look is even light, everything sharp, many strong colours.
- **Mood follows meaning.** Hard time = dark evening; happy time = bright morning (side-back sun, blue sky, fresh colours). Do not darken a happy world to match a reference. Move one `day` value from 0 to 1 and sun, sky, fill and exposure change together, so the light itself tells the turn.
- **Lens.** 46 to 58 degrees tall, about f/1.4 focused on the subject, one soft object close to the camera.
- **Edge light** on the main object from behind, plus a weak soft light from the side so its texture shows.
- **Flowers and small things** need curved, wavy petals in layers (`heads()` in mkcine.py); flat folded shapes look like paper.
- **No floating glowing words** and no streaks in the air. Names stay woven or carved; the caption carries the rest.
- **Finish** (`cpost.py`): deep blacks, soft highlights, red-tinted glow only around real lights, fine grain added last.
- **Frames filled in by motion** (every 3rd drawn) work for slow glides. Where a thing changes shape, draw every frame, or it smears.
- Cost on 4 cores: about 60 to 90 s a frame at 720x1280 with two running side by side; 31 s took about 3.5 hours.

## Steady picture, no flicker, short render (Ashish, 26 Dec 2026: "Everything is just wobbling", "Flickering lights and shadows")
- **Never fill frames by motion guessing** (`interp.py`), not even in slow glides. It bends edges and shows as a wobble every drawn frame. This replaces the older advice above.
- **Few finished pictures, true shape between them.** Draw 2 to 10 pictures a shot at full size, save each pixel's 3D position, and film those (`splat.py`, `sclip.py` in `tarot-talk/wow-facts/reel-year-walk/`). Light and shadow stay fixed because they are painted once.
- **Calm camera:** one slow glide per shot at even speed, no roll, no handheld shake. When something transforms, let it rest in place.
- **Sun stays in one place inside a shot.** Change its strength and colour, not its direction.
- **Draw 7% wider than needed**, so the frame edge never falls outside a finished picture.
- **Measure before sending:** `wob.py` (jump under 0.1 px) and `flick.py` (compare with the last version). The normal quality check does not catch either.
