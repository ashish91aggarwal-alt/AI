# Reel: walk through the years (fact bank idea 42, picked by Ashish 25 Dec 2026)
Colour alone did not carry the meaning, so hardship and comfort are shown happening. One arch is one year. Shani's path has 19 arches in a storm; Shukra's has 20 in a garden. The exchanged 3 years 2 months sit at their true place: years 6.81 to 9.98 of Shani's dasha bloom, years 12.83 to 16.0 of Shukra's are stormy.

`walk.py W H SPP outdir 1,2,3,4` makes the stills (needs bpy). It uses `world.py` (as `hworld.py`), `post.py` and the carpets from `../reel-two-havelis/` (`carpet.py`, plus `carpet(0, None, None, 0)` for the plain Shani one). The sun reaches the ground only where a cloud sheet above has a hole, and `bloom()`/`alive()` switch every plant, stone and raindrop at the same line.
720x1280 takes about 45 s a frame at 16 samples on 4 cores. Status: four stills sent, moving shot not made yet.

## Climb version (Ashish, 25 Dec, 4:20 PM IST: "Instead of drowned area, shani time can be shown as hardship, effort complaint, slow")
`climb.py` replaces the storm. Hard years are a steep, dusty climb behind a cracked stone ball, with complaints (KAB TAK?, AUR KITNA?, THAK GAYE) hanging in rusted iron. In the exchanged years the path is level, a garden, and the load becomes a ball of marigolds. Stills 1, 7, 2, 3, 6, 5. For the moving shot: the camera must be slow and laboured on the climbs and glide in the garden.

## Moving preview (Ashish, 25 Dec: "Go / Optimize the process without loosi g qualitu", then "Have details like these" with a picture of carved black stone, gold flame-work and brass lamps)
- `textures.py` paints the stone, earth and metal pictures, `ornate.py` models the carving (flame scrolls, lotus, beads, turned pillars), `film.py` is the world plus the whole camera, stone and word timeline (`film()`).
- `film.py W H SPP outdir from:to:step 24` renders missing frames only. `go5.sh 0 999999` and `go5.sh 1 999999` run side by side, every 16th frame first, so faults show early. Paths point at `/tmp/yr`; run `textures.py` there first, with the carpets from `../reel-two-havelis/carpet.py`.
- Speed: patterns are pictures instead of live noise, bounced light uses plain colours, each shot keeps only the lamps and gates it can meet, and the slow closing aerial is rendered every 4th frame and filled in by motion. Samples and size stay the same.
- `edit/plan.py` holds the voice times and captions; change `ST` when Sakshi's voice comes in.
- `join.py dir out.mp4 24 864` joins the frames and fills the skipped ones by motion. Alone on the machine a 720x1280 frame takes 10 to 17 s at 8 samples (climb.py: 24 s, with less detail).
- Sent 25 Dec 2026: `year-walk-preview-v1.mp4`, 36 s, guide voice. To better in the full version: last sky words "3 SAAL 2 MAHINE" are pale, lawn tiles show from above.

## Version 2 (Ashish, 25 Dec, 8:48 PM IST: "Mesmerising graphics", "Its very slow", and his script order: 120 saal, then Shani and Shukra equal)
- New opening: `mkroad.py` makes `road.py` from `film.py`: one winding road of 120 gates, nine mahadashas in their true lengths and order from Shani. Blossom = the four gentle planets (63 years), bare = the other five (57).
- `road.sh` renders every 4th frame in full and all frames once with 1 sample and positions; `warp.py` rebuilds the frames between. 129 frames took 18 minutes (about 45 if all were drawn in full).
- `cut2.py out.mp4` puts the new opening and the finished frames in his order; `edit-v2/` holds the words and times.

## Film look (Ashish, 25 Dec, 9:36 PM IST: "Humari video is mostly game type, Not production hollywood movie type", with a dark kitchen at sunset as the target)
- Measured: the target has 74% very dark pixels and almost only amber; our frames had 27%, light from the camera side and many colours.
- `mkcine.py` makes `cine.py` from `film.py`: one low sun from ahead, about a quarter of the old fill light, thin air for depth, darker and glossier stone, narrow amber palette, longer lens with shallow focus, a soft edge light on the ball. `cine.py W H SPP outdir g1,g2,s1,s2` draws the four test stills; `cpost.py out.png a.exr` is the film finish (exposure 0.5 was the pick).
- Floating glowing words are left out; the names stay woven in the carpets.
- Ashish, 25 Dec, 10:31 PM IST: "Shukra mahadasha shall be bright not so dark to just match the theme". So `mkcine.py day` makes `day.py` (`g1`, `g2`): Shukra in a bright morning, side-back sun, blue sky, fresh colours, finish at exposure 0.9. `mkcine.py` alone makes `cine.py` for Shani's dark evening (`s1`, `s2`). Flowers now have layered, wavy petals (`heads()`).
- Moving test: `cine.py 720 1280 12 mv s1@0:61:3` and `day.py 720 1280 12 mv g1@0:61:3` side by side, then `mvjoin.py out.mp4` (every 3rd frame drawn, rest filled by motion). 42 drawn frames took about 33 minutes, so the whole 31 s reel is about 3 to 4 hours on this machine.

## Version 3, whole reel in the film look (Ashish, 26 Dec, 6:54 AM IST: "complete it")
- `mkreel.py` makes `reel.py` (needs day.py): shots A to G, `reel.py 720 1280 12 rl C@0:88:3`. `mkroad3.py` makes the opening crane shot and `road3sky.py`, a clean sky strip that covers the floating word.
- `full1.sh`, `full2.sh`, `full3.sh` are the render queues; the stone-to-flowers frames (C 22-55, E 11-35) are drawn one by one.
- `cut3.py pic.mp4` joins, finishes and enlarges to 1080x1920; `edit-v3/plan.py` holds words and times; `poster.py` makes the poster.

## Steady version (Ashish, 26 Dec, 2:51 PM IST: "Everything is just wobbling", "takes too much time to render", "Flickering lights and shadows")
- Causes, measured with `wob.py` and `flick.py`: every 3rd frame was drawn and the rest guessed by motion, so the picture jumped about 1.3 px every 3rd frame; light was sampled again for each drawn frame, so it shimmered; the camera and ball rolled fast.
- `mksteady.py` makes `steady.py` (needs reel.py), `mksteadyroad.py` makes `steadyroad.py` (needs road3.py). Three passes, 1080x1920: `key` (finished picture, 10 samples, about 80 s), `pos` (true position of every pixel, 5 s), `cam` (camera only). Queues: `keys2.sh`, `keys3.sh`.
- `splat.py` lays the finished pictures on their true 3D shape and films that from the camera of each frame; `sclip.py SHOT 0 N 0 out.mp4` makes a clip, about 1 to 2 s a frame.
- In the stone-to-flowers shots the stone rests and the camera glides less than a metre, with a finished picture every 6 frames while light and flowers change.
- Result on that shot: jump 1.3 to 0.05 px, flicker 8.5 to 0.7.
- Whole reel (v4): `keys2.sh`, `keys3.sh` draw, `clips.sh` and `re.sh` build the clips, join in the order R A B C D E F G, then `edit-v4/edl.json`; `poster4.py` makes the poster. About 1.5 hours at 1080x1920 on 4 cores.
- `splat.level()`: while light changes, a place seen by only one picture gets the light of the moment. Without it a pale copy of the gate showed in the sky.
- Measured: jump 0.05 to 0.09 px in the ground shots, up to 0.17 px in the opening road (thin branches).
