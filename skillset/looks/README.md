# Film looks

Two layers, from the reference reel Ashish shared on 2026-12-14 (one shot re-lit as 18 films):

1. **Relight templates (the main thing, `relight/`)**: each look is a full lighting setup (time of day, key, fill, rim,
   practical lamps on/off, ambient, haze, contrast, palette), written as one reusable prompt that rebuilds the
   scene's light with an image or video model while keeping the person, pose, room and framing.
2. **Colour presets (`cinema/`, below)**: an ffmpeg grade to match the palette after a relight, or when there are no credits.
   Ashish said on 2026-12-14 that he wants the relight, not filters, so this layer is only a finishing touch.

## Relight: how to use

```bash
python3 -I skillset/looks/relight/relight.py --list
python3 -I skillset/looks/relight/relight.py pi-golden-sunset            # still / first-frame prompt
python3 -I skillset/looks/relight/relight.py wick-neon --video           # video-to-video prompt
```
- **Still or thumbnail**: give the source frame as the reference image to an image model (vidIQ `vidiq_image_generate`
  with `referenceImages`, or ChatGPT / Nano Banana) with the printed prompt. 12 credits on vidIQ.
- **Video clip (up to 15 s)**: vidIQ `vidiq_generate_video`, model `minimax-h3`, `videoUrls` = the clip (public link),
  prompt = the `--video` prompt. About 57 credits for a 5 s clip at 768p. Longer videos: cut into <=14 s pieces,
  same prompt per piece, then join.
- **Alternative for a talking shot**: relight the first frame as a still, then use it as `startFrameUrl` for image-to-video.
- The source needs a public link (this repo is public: push the file and use its raw.githubusercontent.com link).
- Save every relit output in the repo (credits rule), e.g. next to the video it belongs to.

Test on our dresser clip frame: `relight/test/` (pi-golden-sunset, wick-neon, azkaban-moonlight, blackhawk-bleach).
The room, saree, jewellery and pose held; light sources really changed (curtains glow, window-frame shadows, neon rim).
Weakest: azkaban-moonlight came out evenly dark without the under-glow on the face; add a visible phone/diya in frame for it.

---

# Colour presets (one setting = one look, for any video)

Status: **trial** (made 2026-12-14 from a reference reel Ashish shared; waiting for his pick of favourites).

The reference reel showed ONE static shot (man on a sofa with a laptop) re-lit in the style of 18 films,
cutting every 1 s. Transitions ignored. Each film look is now a preset you apply to any clip by name.

## Use

```bash
python3 -I skillset/looks/apply_look.py --list                          # all looks + what each feels like
python3 -I skillset/looks/apply_look.py pi-golden-sunset in.mp4 out.mp4 # default strength 0.85
python3 -I skillset/looks/apply_look.py wick-neon in.mp4 out.mp4 --strength 0.6 --light 0.5 --grain 8
python3 -I skillset/looks/apply_look.py martian-dust still.png out.png  # works on images too
```

- `--strength` 0..1: look vs original. Bright/daylight footage (selfies): 0.8-1. Already dark footage: 0.5-0.6 (the looks were fitted on a bright daylight base, so they darken).
- `--light` 0..1: the look's broad light shaping (window side brighter, lamp side warmer, vignette). Set 0 for wide shots or non-portrait framing.
- `--grain` 0..30: film grain. Audio is copied untouched. Grade first, then add captions/text on top so text keeps its colours.

## The 18 looks (`cinema/`)

| id | from | feel / when to use |
|---|---|---|
| joker-sodium | Joker | dirty sodium-orange, deep shadows; tense, lonely |
| quiet-place-dusk | A Quiet Place | muted olive dusk + warm lamp; quiet suspense |
| alice-cool-fairytale | Alice in Wonderland | cool blue with warm pops; dreamy, eerie |
| gangster-tungsten | American Gangster | flat greenish tungsten; gritty realism |
| assassin-backlight | Assassin's Creed | cold blue-grey, backlit; mystery |
| avatar-bio-glow | Avatar | deep blue night, cyan glow; magical, night ritual |
| blackhawk-bleach | Black Hawk Down | bleached, hard sun; harsh truth |
| deadpool-teal-gold | Deadpool 2 | teal shadows + golden key; punchy, modern |
| dunkirk-overcast | Dunkirk | soft overcast grey-teal; calm, serious |
| azkaban-moonlight | Harry Potter (Azkaban) | dark cold blue night; secret, spooky |
| wick-neon | John Wick | saturated blue; drama, power |
| jurassic-jungle-haze | Jurassic World FK | warm hazy sun, earthy; adventurous |
| pi-golden-sunset | Life of Pi | orange golden hour; hope, divine |
| lucy-blue-gold | Lucy | blue room with warm lamp split; intense focus |
| fury-road-desert | Mad Max: Fury Road | hot orange + teal, contrast; fire, urgency |
| tenet-steel-teal | Tenet | steel teal-green; cerebral, controlled |
| budapest-pastel | Grand Budapest Hotel | bright soft pastel; sweet, cheerful |
| martian-dust | The Martian | warm dusty amber; warm, grounded, positive |

Suggested Tarot Talk fits: Sakshi talking-head = `martian-dust`, `pi-golden-sunset`, `budapest-pastel`, `dunkirk-overcast`;
Shani / Rahu / warning reels = `azkaban-moonlight`, `wick-neon`, `joker-sodium`; festival / divine = `pi-golden-sunset`, `avatar-bio-glow`.

## How they were made (and limits)

`build_looks.py` compares each look frame with the untouched base frame, pixel for pixel (overlays masked):
1. **grade** = per-channel tone curves + saturation match, baked into `<id>.cube` (25^3 3D LUT, also loads in CapCut desktop / Premiere / Resolve).
2. **light** = what the grade can't explain, smoothed into `<id>_light.png` (gain map, 128 = no change).
Fit errors are in `cinema/fit_report.json`; side-by-side check in the project file `looks/cinema-looks-vs-reference.jpg`.

Limit: the reference was **re-lit with AI** (new shadows, laptop glow on the face, red rim light in John Wick, backlight halo).
A colour preset cannot add light that wasn't filmed, so these give the palette and mood, not the exact relight.
For that, light the shoot that way, or relight a still with an image model.

Rebuild after changing the method: `python3 -I build_looks.py cinema/ref cinema/looks.json cinema`.
New look sets from another "same shot, many grades" reel: extract base + look frames into `<set>/ref`, write `<set>/looks.json`, run the builder, use `--set <set>`.
