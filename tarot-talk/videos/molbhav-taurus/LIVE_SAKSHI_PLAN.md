# Taurus mol-bhaav v5: real Sakshi instead of cartoon Sakshi (plan, 3 Dec 2026, 16:45 IST)

Owner, 3 Dec 2026 16:30 IST: "There is a change in plan and format. I want actual Sakshi video morphed into reel instead of using cartoon Sakshi. So plan and draft accordingly."

## The format
- **Real Sakshi** (filmed on a phone, cut out from her background) stands in the locked Jaipur Hawa Mahal scene, in the right half of the frame, waist-up, nearer the camera than the street.
- **Vishnu ji stays the cartoon** (deities are never filmed), in his spark portal top-left, as in v4. His ElevenLabs lines (Samar, already paid in v4) are reused: no new credits.
- **Sakshi speaks her own lines in her own voice** (Lalita is dropped). Trust is the point of the pitch: a real face asking people to book a real reading converts better than a cartoon.
- Cards (top right), captions, the two meme thought-clouds and the Instagram safe zones stay as in v4. Cards, clouds and captions sit in a layer above her; the scene and Vishnu ji sit below her.

## Three looks to test first (Gate 1: owner picks one before the shoot)
On a short existing clip of Sakshi (any 10–20 s vertical video of her talking) I render the same 5-second moment three ways:
- **A. Natural:** her real video, cut out, colour-matched to the scene's morning light, a soft rim of sunlight on the frame-right side, a contact shadow on the footpath. Most trustworthy; reads as "Sakshi visiting a cartoon world".
- **B. Printed:** the same cut-out "printed" in the silkscreen style (a few flat inks, paper grain, slight off-register edge) so she belongs to the poster world. Still clearly her, lips readable.
- **C. Her room:** no Jaipur scene. She is filmed in her real reading room, and cartoon Vishnu ji's portal opens in her room (AR style); the cards float beside her. Cheapest to shoot, most "real creator".
Recommendation: **A**, because the pitch needs her real, trustworthy face, and it keeps the locked scene. B if A looks pasted-on in the test.

## How it gets made (no GPU, nothing paid)
1. **Look test** on an existing clip (above). Owner picks A, B or C.
2. **Shoot** with the shoot sheet (`SHOOT_SHEET.md`) and a **guide track**: Vishnu ji's lines with gaps and a soft beep where each of her lines goes. She hears it in one earbud from a second phone, speaks in the gaps and reacts while he speaks, so timing and reactions are natural in one take. 3 full takes plus a 5-second empty-background shot.
3. **Footage check** before editing: focus, light, sound, eyeline, nothing cut off. Re-shoot only if a check fails.
4. **Cut-out:** green cloth → ffmpeg chroma key (fast, clean). Plain wall → Robust Video Matting (open-weight, runs on CPU). Edge clean-up and colour match.
5. **Edit:** three layers (scene + Vishnu ji / Sakshi video / cards, clouds, captions), timing from her take (`script.json` rebuilt from her line times), Vishnu ji's lines placed in her gaps, music and the vine boom as before.
6. **Gate 3** independent review (same checklist plus: her edges, light match, lip sync, eyeline to Vishnu ji), fixes, then the owner.

## What changes in the reel (script v5 draft = v4 lines, new order)
Following the insight rules (1 Dec 2026): cold open with the hook as big text in frame 1; the link CTA starts mid-reel and never after the payoff; end on a share line and a follow card.
1. **Frame 1 (cold open):** real Sakshi already mid-gesture as the portal sparks, big text: "VRISHABH 2027: Sade Sati June se?"
2. K01 to V14 as in v4 (complaint, the three bargains with their 2027 catches, Sade Sati), memes "Abhi maza aayega na bhidu" and "Hey Bhagwan" as her thoughts.
3. V15 "Par darna nahi hai…" (Vishnu ji).
4. **K18 pitch moves here** (to camera, right after the Sade Sati catch, where the urgency is highest) and ends on the owner's words "2027 ko manifest karna hai toh link pe click karo". The link sticker appears here and stays to the end.
5. V16 Shukra gift, Vishnu ji leaves.
6. K17 verdict (the payoff): "… Touchwood to Vrishabh!"
7. K19 now only the share line: "Aur ye video usko bhejo jisse apna 2027 jaanna hai." Follow card.
Length stays ≤ 90 s; her natural pace decides the final time (trim pauses, not facts).

## Open questions for the owner
- Look A, B or C (after the test).
- Is there a green cloth, or a plain wall to use? (Green is cleaner and faster; a ₹500–800 cloth is enough.)
- Does she want to keep the black advocate look (black blazer, white shirt) as the "wakeel"?
- OK to move the pitch before the verdict (insight rule)?
