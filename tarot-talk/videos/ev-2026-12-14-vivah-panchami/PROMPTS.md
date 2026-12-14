# Vivah Panchami: "The Bow in Mithila" (animated short, prompt pack)

Made with the `animated-short-film` skill (`.claude/skills/animated-short-film/`). Demo run, 14 Dec 2026 (Vivah Panchami falls today, so this is a skill demo, not today's post).
Nothing here was generated: these are prompts to paste into ChatGPT (images) and a video tool (clips). No credits spent.
Version 2: rewritten after an independent review (scripture, hands, continuity, prompt craft). Review points and what changed are in section 8.

- Format: 9:16 vertical, 1080x1920, 30 seconds, made as two 15-second clips. If your video tool stops at 10 s, split each clip at its middle beat and run four clips.
- Look: a moving painting. Rough brushwork, flat colour planes, warm Mithila morning light, Mithila folk-art borders painted on the palace walls. Not glossy 3D, not TV-serial costume, not anime.

---

## 1. Story

**One sentence (goal, obstacle, response, payoff):** In King Janaka's court at Mithila, Shiva's great bow is so heavy that five thousand men can barely drag its iron chest, yet young Ram, with a nod from his guru, lifts it with ease, strings it and draws it until it breaks in the middle with a sound like thunder, and Sita walks down to place the victory garland on him.

**What comes from where:**

| Detail | Source |
|---|---|
| Bow kept in an eight-wheeled iron chest, dragged in by about five thousand tall men, bow smeared with sandalwood and garlanded | Valmiki, Bala Kanda 67 |
| On Vishwamitra's word Ram opens the lid himself, takes the bow at the middle with ease, strings it, draws the string to his ear, and it breaks at the middle | Valmiki, Bala Kanda 67 |
| Thunder-like crack, the ground shakes, everyone falls except Vishwamitra, Janaka, Ram and Lakshman | Valmiki, Bala Kanda 67 |
| Ram first bows inwardly to his guru; he lets the two broken pieces fall to the ground; Sita comes forward and places the jaymala | Ramcharitmanas, Bala Kand (Valmiki has the marriage agreed afterwards; the jaymala is the telling Indian viewers know) |
| Ram dark like a rain cloud (shyam), lotus eyes, long arms; Lakshman fair (gaur); Sita golden-fair | Usual descriptions in both texts |
| Choices made for the film | Ram and Lakshman carry quivers but no bows (in Valmiki they carried bows; left out so the model never shows a second bow). Sita's companions (sakhis) left out to keep identities few. |

**Screen geography (fixed for the whole film):** throne at the far end of the hall (top of frame in wides). The chest enters from frame left and stops at centre. Vishwamitra's seat, with Ram and Lakshman seated beside him, is at frame left. Sita's gallery, with steps down to the floor, is at frame right. At the chest Ram faces the throne, so in shots from behind him the gallery stays on frame right.

**Beat table (30 s)**

| Seconds | Place, action, camera | State and sound |
|---|---|---|
| 0-3 | Opening frame: everyone already in place. Rows of attendants haul the closed iron chest in from frame left on ropes, leaning hard. Low angle beside the wheels. | Wheels grinding on stone, ropes creaking. |
| 3-5 | The chest stops at centre, still closed. Janaka at the throne, worried, hands clasped. | Hall falls quiet. |
| 5-7 | Sita on the gallery at frame right, one garland in both hands, looks down at the chest. | Near silence. |
| 7-11 | Ram bows his head to Vishwamitra; the sage gives one small nod. Ram rises, walks to the chest and opens the heavy lid himself. | Footsteps, lid thud. |
| 11-15 | Ram joins his palms to the bow, then takes it with his left hand at the middle grip and lifts it out calmly and easily. The court gasps. | Low wooden creak, murmur. |
| 15-18 | He sets the lower tip on the floor by his left foot, bends the bow and slips the string loop over the upper tip with his right hand. | String snaps into place. |
| 18-21 | Bow upright in his left hand, he draws the string with his right hand to his right ear. Low camera behind his right shoulder, facing the throne. | Rising creak, held breath. |
| 21-23 | The bow cracks just above his left fist: splinters and sandalwood dust, thunder, the floor shakes, courtiers and attendants fall. Ram, Lakshman and Janaka stay on their feet, Vishwamitra stays seated, Sita stays standing on the gallery. | Thunder crack, rumble, silence. |
| 23-24.5 | Ram lets the two halves down onto the floor beside the chest. | Two wooden thuds. |
| 24.5-28 | Sita comes down the gallery steps and crosses the floor to him with the garland; Ram turns to face her. | Soft footsteps, anklets. |
| 28-30 | She places the garland over his bowed head; women on the gallery toss jasmine petals from baskets; quick rise to a high wide of the court. | Conch and bells (or the music swell in the edit). |

Editing: motivated cuts, not one continuous take.

---

## 2. Reference manifest

Make these plates in ChatGPT first. Filenames are suggestions; what matters is the order you upload them in.

| File | Role |
|---|---|
| `court.png` | Location: the empty hall |
| `ram.png` | Identity: Ram |
| `sita.png` | Identity: Sita |
| `bow-chest.png` | Prop: iron chest and Shiva's bow |
| `vishwamitra.png` | Identity: Vishwamitra |
| `lakshman.png` | Identity: Lakshman |
| `janaka.png` | Identity: Janaka |
| `opening.png` | First frame of clip A: the court with everyone in place, the chest just entering (made from the plates above) |

Per clip (fewer faces per clip keeps identities from mixing):

| Clip | References, in this order |
|---|---|
| A (0-15 s) | 1 `opening.png` (first frame), 2 `ram.png`, 3 `sita.png`, 4 `bow-chest.png`, 5 `vishwamitra.png`, 6 `janaka.png` |
| A, 4-reference tools (e.g. Kling) | 1 `opening.png`, 2 `ram.png`, 3 `sita.png`, 4 `bow-chest.png`, and use the "4-reference" lines given under clip A |
| B (15-30 s) | 1 last frame of clip A (first frame), 2 `ram.png`, 3 `sita.png`, 4 `bow-chest.png` |

---

## 3. Plate prompts (ChatGPT)

ChatGPT makes tall images at 2:3, not 9:16. Ask for "tall vertical", then crop the sides to 9:16 (or ask it to leave empty margin at the sides so the crop loses nothing). Make each character in its own fresh chat; for every plate after the first, upload the approved Ram sheet and add "same painting style as this image, different person".

### 3.1 Court (location)

```text
A single tall vertical location painting of the royal court hall of King Janaka in ancient Mithila, morning. Camera at standing eye height looking down the length of the hall. Foreground: an open floor of worn sandstone slabs, empty, wide enough for a large cart to roll in from the left. Midground: two rows of carved sandstone pillars; at the far end a low raised platform with a simple carved wooden throne. Right side: a raised side gallery with a carved wooden lattice railing and a short flight of stone steps leading down to the floor. Left side: a low seat with a black-buck deer-skin spread on it, empty, with a low bench beside it. Walls painted with Mithila folk-art borders: fish, lotus, peacocks and leaf vines in red, ochre, indigo and turmeric yellow, loosely brushed. Warm morning sunlight falls in long slanted shafts from high windows on the left; deep indigo shadow planes. Mango-leaf and jasmine garlands hang between the pillars. Chunky painterly concept art, broad irregular colour planes, rough visible brush marks, ragged painted edges, simplified graphic shadows, loose atmospheric distance. No people. No text, no letters, no watermark. Not photorealistic, not glossy 3D, not anime.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image |
| Aspect | tall vertical (2:3), crop to 9:16 |
| References | none |

### 3.2 Ram

```text
Character turnaround sheet of Shri Ram as a young prince of Ayodhya, slender and strong, broad shoulders, long arms. Skin a deep blue-black like a monsoon rain cloud (shyam) with a warm undertone, painted; never bright cartoon blue and never grey. Calm lotus-shaped eyes with relaxed upper and lower lids, gentle steady expression, no smile. Long black hair tied up in a topknot with one thin plain gold band (no tall crown; he is travelling with a sage). A white U-shaped Vaishnava tilak (urdhva pundra) with a thin red centre line on the forehead. Wardrobe: a yellow silk dhoti (pitambar) tied at the waist, a pale saffron cloth (uttariya) over the left shoulder, simple gold armlets on both upper arms, one gold necklace, a sacred thread across the chest, bare feet. One quiver of arrows on his back, held by a leather strap across the chest; no bow, hands empty. Full-body front, side and back views of the SAME person standing in a relaxed natural pose on a plain pale-grey ground; the same face, proportions, colours and ornaments in all three views. Hands relaxed at his sides, simple and clean, five fingers each. Chunky painterly concept art, rough edges, flat shadow planes, visible brushwork. No labels, no text, no watermark. Not photorealistic, not glossy 3D, not anime, not a TV-serial costume.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image |
| Aspect | 3:2 landscape (three views side by side) |
| References | `court.png` for style |

### 3.3 Sita

```text
Character turnaround sheet of Sita, princess of Mithila, a young woman of graceful build, golden-fair skin, large calm eyes with soft lids, quiet composed expression, no smile. Long black hair in one braid down her back, a light veil of thin red cloth over the back of her head. No sindoor in her hair parting (she is not yet married). Wardrobe: a deep red and saffron draped garment with a gold border, a gold waist chain, gold earrings, one gold necklace, glass and gold bangles on both wrists, silver anklets, bare feet with red alta on the edges. She holds ONE thick garland (jaymala) of white jasmine and red roses in both hands, hanging in a loop in front of her waist. Full-body front, side and back views of the SAME woman standing on a plain pale-grey ground; the same face, proportions, colours, ornaments and the same single garland in all three views. Simple clean hands, five fingers each, holding the garland naturally. Chunky painterly concept art, rough edges, flat shadow planes, visible brushwork. No labels, no text, no watermark. Not photorealistic, not glossy 3D, not anime.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image |
| Aspect | 3:2 landscape |
| References | `ram.png` for style ("different person") |

### 3.4 Shiva's bow in its iron chest

```text
Prop sheet, two views on a plain pale-grey ground. View 1: a massive long, low iron chest on eight solid iron wheels (four per side), dark aged iron shown with a few painted highlight planes, thick rope rings on the front, the heavy lid closed. View 2: the same chest with the lid open and resting back on its hinges; inside, lying lengthwise, one huge ancient bow of Shiva, about as long as a tall man, of dark aged wood and horn, slightly recurved, with a bound leather handgrip in the exact middle, smeared with pale sandalwood paste, one jasmine garland laid over it. The bowstring is already tied to the lower tip and lies slack along the length of the bow. No people. Chunky painterly concept art, broad colour planes, rough brush marks; metal shown by a few painted highlight shapes, not a polished render. No labels, no text, no watermark.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image |
| Aspect | 3:2 landscape |
| References | `court.png` for style |

### 3.5 Vishwamitra

```text
Character turnaround sheet of the great sage Vishwamitra, an elderly lean and upright rishi with a long white beard, long matted grey hair (jata) coiled in a knot on top of his head, sharp deep-set eyes, stern calm expression. Wardrobe: an ochre cloth wrapped as a lower garment, a black-buck deer-skin over the left shoulder, one rudraksha mala at the neck, bare feet. Hands empty. Full-body front, side and back views of the SAME man on a plain pale-grey ground; the same face and proportions in all three views. Simple clean hands. Chunky painterly concept art, rough edges, flat shadow planes, visible brushwork. No labels, no text, no watermark. Not photorealistic, not glossy 3D.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image |
| Aspect | 3:2 landscape |
| References | `ram.png` for style ("different person") |

### 3.6 Lakshman

```text
Character turnaround sheet of Lakshman, younger brother of Ram, a young prince, slightly shorter and leaner than Ram, fair golden skin (gaur), alert eyes, serious expression. Long black hair in a topknot with one thin gold band, a white U-shaped Vaishnava tilak with a thin red centre line. Wardrobe: a pale green silk dhoti, a light cream uttariya over the left shoulder, gold armlets, a sacred thread, bare feet. One quiver on his back on a leather strap; no bow, hands empty and relaxed. Full-body front, side and back views of the SAME young man on a plain pale-grey ground; the same face, proportions and colours in all three views. Chunky painterly concept art, rough edges, flat shadow planes, visible brushwork. No labels, no text, no watermark. Not photorealistic, not glossy 3D, not anime.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image |
| Aspect | 3:2 landscape |
| References | `ram.png` for style ("different person, his younger brother") |

### 3.7 Janaka

```text
Character turnaround sheet of King Janaka of Videha, a mature philosopher-king in his fifties, tall and calm, a short grey beard, wise tired eyes. A simple gold crown band, white and gold silk garments, a white uttariya, modest gold ornaments, bare feet. Hands empty. Full-body front, side and back views of the SAME man on a plain pale-grey ground; the same face and proportions in all three views. Chunky painterly concept art, rough edges, flat shadow planes, visible brushwork. No labels, no text, no watermark. Not photorealistic, not glossy 3D.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image |
| Aspect | 3:2 landscape |
| References | `ram.png` for style ("different person") |

### 3.8 Opening frame (make last, from the approved plates)

Upload `court.png`, `ram.png`, `sita.png`, `bow-chest.png`, `vishwamitra.png`, `lakshman.png`, `janaka.png` in one ChatGPT message, in that order, then:

```text
Using the attached images: paint the court hall from image 1, same camera and light, with these people placed in it, each looking exactly like their sheet. At frame left: Vishwamitra (image 5) seated cross-legged on the deer-skin seat, Ram (image 2) and Lakshman (image 6) seated on the low bench beside him. At the far end: King Janaka (image 7) standing by the throne, hands clasped. At frame right: Sita (image 3) standing at the gallery railing above the steps, holding her one garland in both hands; two women attendants behind her holding small baskets of jasmine petals. Along the pillars: seated courtiers, loosely painted. Entering from frame left: the closed iron chest (image 4) on its eight wheels, half in frame, pulled on thick ropes by a row of attendants leaning forward: stocky men in off-white dhotis and plain cloth turbans, varied faces, beards and builds, none resembling Ram or Lakshman. Nobody holds a bow. Keep the same chunky painterly style: broad colour planes, rough brush marks, ragged edges, flat shadow shapes. Tall vertical. No text, no watermark.
```

| Setting | Value |
|---|---|
| Model | ChatGPT image (GPT Image) |
| Type | image (multi-reference edit) |
| Aspect | tall vertical (2:3), crop to 9:16 |
| References | the seven plates, in the order listed |

**Before moving on:** check each plate for extra fingers, a second garland or second quiver, crowns that change between views, Ram's skin turning bright blue or grey, any bow in Ram's or Lakshman's hands, and any lettering. Send the plates back for an inspection pass; the master prompts below get adjusted to what the images really show (the skill's rule).

---

## 4. Master video prompts (DRAFT until the plates are checked)

### Clip A (0-15 s)

```text
CRITICAL STYLE LOCK: animate the supplied images' painted visual language throughout. A moving 2D digital painting: broad irregular colour planes, visible rough brush marks, ragged painted edges, simplified shadow shapes, loose background detail. Skin and silk keep painted texture; dust and light shafts stay bold brush shapes. Preserve the warm morning palette of saffron, turmeric, vermilion and indigo shadow. Never convert to photorealism, glossy CGI, smooth plastic skin or clean anime outlines. Do not restyle.
Reference 1: the exact first frame and the location for the whole clip. Reference 2: identity of Ram. Reference 3: identity of Sita. Reference 4: the iron chest and Shiva's bow. Reference 5: identity of Vishwamitra. Reference 6: identity of King Janaka.
Exact first frame: reference 1. Vishwamitra seated on the deer-skin at frame left, Ram and Lakshman (Ram's fair-skinned younger brother in pale green) seated beside him; Janaka standing by the throne at the far end; Sita at the gallery railing at frame right; the closed iron chest entering from frame left on ropes.
Ram: the young prince of reference 2, deep rain-cloud skin, yellow dhoti, saffron uttariya, one quiver on his back, hands empty. Sita: reference 3, holding ONE jasmine-and-rose garland in both hands the whole time. Props: ONE iron chest on eight wheels, ONE bow inside it, about as long as a man, bowstring tied to its lower tip. Attendants: stocky men in off-white dhotis and cloth turbans, varied faces, none resembling Ram or Lakshman.
Story goal: the bow that five thousand men can barely drag must be lifted.
Editing: motivated cuts; the chest always comes from frame left and stops at centre; the gallery stays at frame right.
0.0-3.0s: already moving: the attendants haul the closed chest on its eight wheels into the hall from frame left, leaning hard on thick ropes, feet braced; low angle beside the turning wheels. Sound: iron wheels grinding on stone, ropes creaking, men's breath.
3.0-5.0s: the chest rolls to a stop at the centre of the floor, lid still closed; cut to King Janaka at the throne, worried brow, hands clasped. Sound: the hall falls quiet.
5.0-7.0s: on the gallery at frame right, Sita holds the one garland in both hands and looks down at the chest, still and composed. Slow push in, medium shot. Sound: near silence, distant birds.
7.0-11.0s: Ram bows his head slightly toward Vishwamitra; the seated sage gives one small nod. Ram rises from the bench, walks across the stone floor to the chest, takes the edge of the heavy lid in both hands and swings it open until it rests back on its hinges; the bow lies inside, sandalwood-smeared, garlanded. Lakshman stays seated. Medium-wide, the camera tracks with Ram. Sound: bare footsteps, the lid's iron thud.
11.0-15.0s: Ram joins his palms before the bow for a moment, then takes it with his left hand at the leather grip in its exact middle and lifts it out of the chest calmly and easily, almost lightly, while the whole court leans forward in disbelief. He stands facing the throne, the bow held upright beside him. Low angle from beside the chest. Sound: a low wooden creak, a rising murmur.
Continuity: one Ram, one Sita, one bow, one chest, one garland; nobody else holds a bow; no duplicate characters. Hands grip with five fingers; nothing floats or passes through anything.
Motion: the attendants lean into the ropes before the chest moves; the chest's weight shows in their effort; Ram's lift is effortless by contrast.
Audio: native diegetic sound only, no music, no speech, no singing.
From first frame to last, the same painted world, character designs and rough edges remain visible. No captions, no text, no watermarks. No shift to realism or glossy 3D.
```

4-reference version (Kling): replace the reference line with "Reference 1: the exact first frame and location. Reference 2: Ram. Reference 3: Sita. Reference 4: the iron chest and Shiva's bow." and describe the other two in words where they appear: "Vishwamitra, the elderly sage with a white beard and matted grey hair, as in the first frame" and "King Janaka, the grey-bearded king in white and gold, as in the first frame".

| Setting | Value |
|---|---|
| Model | A video model that takes several references, e.g. Seedance 2 (up to 9) or Kling (up to 4; use the 4-reference version) |
| Type | image-to-video with references |
| Aspect | 9:16 |
| Duration | 15 s (if the tool caps at 10 s: run 0-7 s and 7-15 s as two clips, the second starting on the first's last frame) |
| References | 1 `opening.png`, 2 `ram.png`, 3 `sita.png`, 4 `bow-chest.png`, 5 `vishwamitra.png`, 6 `janaka.png` |

### Clip B (15-30 s)

```text
CRITICAL STYLE LOCK: animate the supplied images' painted visual language throughout. A moving 2D digital painting: broad irregular colour planes, visible rough brush marks, ragged painted edges, simplified shadow shapes, loose background detail. Skin and silk keep painted texture; dust and light shafts stay bold brush shapes. Preserve the warm morning palette of saffron, turmeric, vermilion and indigo shadow. Never convert to photorealism, glossy CGI, smooth plastic skin or clean anime outlines. Do not restyle.
Reference 1: the exact first frame: Ram standing at the open iron chest in the centre of the court, facing the throne, holding Shiva's bow upright in his left hand by its middle grip. Reference 2: identity of Ram. Reference 3: identity of Sita. Reference 4: Shiva's bow and the chest.
Positions as in the first frame: Vishwamitra, the elderly white-bearded sage, seated at frame left with Lakshman, Ram's fair-skinned younger brother in pale green, beside him; King Janaka, grey-bearded in white and gold, standing by the throne at the far end; Sita on the gallery at frame right with ONE garland in both hands, two women with small baskets of jasmine petals behind her; attendants and courtiers along the pillars.
Story goal: Ram strings and draws the bow; it breaks; Sita garlands him.
Editing: motivated cuts, same screen direction as the first frame.
0.0-3.0s: Ram sets the lower tip of the bow on the stone floor beside his left foot, presses the bow's middle with his left hand so it bends, and with his right hand lifts the slack string, which is tied at the lower tip, and slips its loop over the upper tip. The bow is strung. Medium shot. Sound: the wood groans, the string snaps taut.
3.0-6.0s: he raises the strung bow upright in his left hand and draws the string back with his right hand to his right ear; the bow bends deeper and deeper. Low camera behind his right shoulder, looking toward the throne. Sound: a rising creak, the hall holding its breath.
6.0-8.0s: the bow cracks apart at its middle, just above his left fist: a burst of splinters and sandalwood dust and a flash of painted light; the lower half stays in his left hand and the upper half swings down on the slack string. The floor shakes once; the attendants and courtiers fall to the ground and stay down. Ram stands firm; Lakshman rises to his feet; Janaka stays standing; Vishwamitra stays seated, unmoved; Sita stays standing at the gallery railing. Wide shot. Sound: one thunder crack, a deep rumble, then silence.
8.0-9.5s: Ram lowers both broken halves and lets them down onto the stone floor beside the chest. Sound: two wooden thuds.
9.5-13.0s: Sita comes down the gallery steps at frame right and walks across the stone floor towards Ram, the one garland in both hands; Ram turns to face her. Medium-wide, the camera follows her walk. Sound: soft footsteps, anklets.
13.0-15.0s: Sita stops in front of Ram, lifts the garland with both hands and places it over his slightly bowed head; the two women on the gallery toss jasmine petals from their baskets and the petals drift down as painted strokes; the camera rises quickly to a high wide view of the court, the two figures at the centre beside the chest and the broken bow. Sound: conch and temple bells.
Continuity: the bow breaks into exactly two halves which end on the floor beside the chest; Ram's hand is unhurt; the garland stays the same single garland until it rests on Ram's shoulders; nobody's face changes; no duplicate Ram or Sita.
Motion: Ram's draw is steady and calm; the break shakes the camera once, not continuously; people fall with weight and stay down; Sita walks the full path from the gallery, she never appears beside him in a cut.
Audio: native diegetic sound only, no music, no speech, no singing.
From first frame to last, the same painted world, character designs and rough edges remain visible. No captions, no text, no watermarks. No shift to realism or glossy 3D.
```

| Setting | Value |
|---|---|
| Model | same model as clip A |
| Type | image-to-video with references |
| Aspect | 9:16 |
| Duration | 15 s (if the tool caps at 10 s: run 0-8 s and 8-15 s as two clips) |
| References | 1 last frame exported from clip A, 2 `ram.png`, 3 `sita.png`, 4 `bow-chest.png` |

---

## 5. Sound plan (after the clips are back)

- Keep the native sound of both clips as a stem. Build the cue list from the real event times, not these planned ones.
- Layers: wheel grind and ropes, hall ambience, footsteps and anklets, the string snap, the thunder crack (thin everything just before it, then full weight), conch and bells on the garland.
- Music: a Ram-Sita wedding bhajan bed under the edit, following `skillset/audio-rules.md` (stem-cut or reverb tail, never an abrupt end). Duck the music to near silence for the 2 s before the crack.
- Optional narration (serious storyteller voice, per the event-reel rule):
  1. "Mithila mein Shiv ji ka ek aisa vishaal dhanush rakha tha, jise paanch hazaar log mil kar bhi mushkil se kheench paate the."
  2. "Guru Vishwamitra ke ek ishaare par Shri Ram aage badhe, aur dhanush ko pranaam karke use sahaj hi utha liya."
  3. "Jaise hi Shri Ram ne pratyancha kaan tak kheenchi, dhanush beech se toot gaya."
  4. "Tab Mata Sita ne aage badh kar Shri Ram ko jaymala pehnayi."
  5. "Margashirsha Shukla Panchami ko hua yahi pavitra vivah hum Vivah Panchami ke roop mein manate hain."
  - End card text (added in the edit, not in the video prompt): "Vivah Panchami ki shubhkaamnayein".

## 6. Run order and cost note

1. Make the 8 plates in ChatGPT through your own browser (no vidIQ credits).
2. Send them back for an inspection pass; the master prompts get adjusted to what the images really show.
3. Run ONE test of clip A only. If the look or faces fail, repair before clip B. Seedance 2 / Kling runs cost credits; nothing is run without your yes.
4. Reuse finished clips after any interruption; never regenerate an accepted clip. Save every generated file in the repo next to this pack.

## 7. QA note

Checks done: scripture details matched to Valmiki Bala Kanda 67 and the Ramcharitmanas Bala Kand bow and jaymala scenes; one independent review (section 8) and its fixes applied; prop counts, hands and screen direction locked in every prompt. Not done yet: any image or video inspection (none exist yet). Kling's current maximum clip length was not checked; the 10 s split covers it either way.

## 8. Independent review: what changed

| Review point | Fix |
|---|---|
| Ram strained to lift the bow (both texts say with ease) | Lift is now calm and easy; the strain is on the attendants |
| Attendants opened the lid (Valmiki: Ram opens it) | Ram opens the lid himself |
| "Only Vishwamitra, Janaka, Lakshman stay standing" left Ram out, and Vishwamitra is seated | Each person's state is spelled out; Sita stays standing |
| Empty first frame, then people appear from nowhere | New `opening.png` plate with everyone already in place |
| Bowstring never picked up | String is tied to the lower tip from the start |
| Break at the grip would crush Ram's hand | Break just above his left fist; the halves are described |
| Halves went back in the chest (Manas: dropped to the ground) | Halves go down on the floor |
| Clip B had a placeholder style lock | Written out in full |
| Kling 4-reference note broke numbering | References split per clip; separate 4-reference lines |
| "Hundreds" vs "hazaaron" | Five thousand everywhere (Valmiki) |
| Clip B ending overloaded | Re-timed: halves 1.5 s, Sita's walk 3.5 s, garland and rise 2 s |
| Petals from nowhere; marigold (a later import to India) | Women on the gallery toss jasmine petals from baskets; no marigold |
| Attendants undefined (face-cloning risk) | Described, "none resembling Ram or Lakshman" |
| "Polished" pulls to gloss; tilak vague; skin could go grey | Worn stone, aged wood; U-shaped urdhva pundra; deep blue-black rain-cloud skin |
| Missing settings tables; ChatGPT is 2:3 not 9:16 | All tables added; crop note added |
| Ram bows to guru first (Manas) | Added |
| Narration repeats a verb, says "daal di", doesn't name the festival | Rewritten as five lines, "pehnayi", festival line added |
