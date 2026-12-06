# HANDOVER: Taurus 2027 reel, real-Sakshi format (6 Dec 2026, 16:20 IST)

Start here in a new chat. Read this file, then `SCRIPT_v13_owner.md`, then `tarot-talk/cartoon-puppet/HOW_WE_WORK.md` (series rules).

## Where things stand
- **Format (owner, 3 Dec):** real Sakshi footage instead of cartoon Sakshi. Vishnu ji stays the code-drawn cartoon. Sakshi plays the Taurus person.
- **Script: LOCKED = `SCRIPT_v13_owner.md`** (the owner's own script, Sakshi likes it). Taurus lines switched to the female form. Added by us: hook, Sakshi's pitch to camera right after the Sade Sati beat (link CTA), share line, follow card, per-line delivery notes (Hera Pheri-style comic energy: Taurus quick/scheming/panicky, Bhagwan fed-up straight man). Facts checked (Taurus Moon, Lahiri). Independent review PASSED 8.6/10 on 6 Dec 16:50 IST (pitch now "bio ke link", gender-neutral share line, new hook text; see Review log in the script).
- v5 to v12 scripts are earlier rejected or superseded attempts; keep for reference only.
- **Layout: owner's direction (4 Dec)** = heaven on top, home below, soft fade between (from a reference reel the owner sent; that reel is another creator's and is NOT stored anywhere). Vishnu ji big, head to waist, sitting in clouds, face readable on a phone (owner, 5 Dec: "make god bigger"). Red "VRISHABH 2027" label at the seam. Mock: `live_tools/home_layout_mock.py`.
  - Room: three drawn rooms offered (A living room, B puja/reading room, C study). **Recommended and still to confirm:** Sakshi shoots in her real home with the top third of the frame plain wall/ceiling; heaven + Vishnu ji fade into that top part. No cut-out needed.
  - Earlier diagonal split-screen mock (`live_tools/diagonal_split_mock.py`) superseded by the top/bottom layout.
- **Vishnu ji expressions (5 Dec, owner asked "totally different expression, only face framing"):** six presets made via the `VFACE` env override: fed-up, smirk, shocked, side-eye, laughing, stern (`live_tools/vishnu_expressions.sh` has the exact values). Suggested mapping: fed-up "Teri kismat…", smirk "Kama le… Sade Sati", side-eye "Kuber bhi resignation", shocked "purana wala—", stern "NAYI!", laughing "baaki main dekh lunga".
- **Vishnu ji's voice: OPEN.** Owner wanted Akshay Kumar's voice: refused (no copying a real actor's voice; Bombay HC Oct 2025 order protects his voice). ElevenLabs voice design round 1 (3 original voices, description only, no actor name) → owner: "none good". Offered: a real person records the lines (recommended, free), or round 2 of voice design (needs owner OK; cap was 1,000 credits; ElevenLabs had about 6,394 credits left on 3 Dec, resets 9 Dec 14:13 IST; all 10 voice slots full; never delete the voices used for Sakshi, Vishnu ji or Shani ji in any content).
- **Old cartoon reel** (88.7 s, ElevenLabs) stays as the fallback: `final/molbhav-taurus_v4_cartoon_fallback.mp4`. Its paid ElevenLabs takes are in `voices/takes/` (v4_vishnu.mp3, v4_sakshi.mp3).
- **Previews kept:** `live_tools/previews/` has the six Vishnu ji expression renders + contact sheet and the 2x close-up still. Layout mock-ups with Sakshi's face were not kept (her personal footage stays out of the repo); re-run `home_layout_mock.py` to regenerate.

## Owner decisions, 6 Dec 2026 ~17:05 IST
- Room: Sakshi shoots in her real home (top third plain wall/ceiling; heaven fades in there).
- Vishnu ji voice: ElevenLabs as before, but spend NOTHING until the owner says so.
- Script: "We will make new scripts" — v13 (reviewed 8.6/10) is on hold; wait for the new script before voice or shoot sheet.

## v14 "Haan sir" (6 Dec ~18:10 IST)
- Owner idea: scene 1 = Sakshi full screen doing what Taurus did all 2026, then poof, Bhagwan on top, talk about 2027.
- `SCRIPT_v14_haansir.md`: 2026 judgement from the chart (work hustle, money in, home ignored), scene 1 options A/B/C (A recommended), full script on A. Review PASS 8.6/10. Waiting for owner OK.

## Next steps, in order
1. Owner confirms: room (A/B/C or her real home), voice route (real person or ElevenLabs round 2 with cap).
2. ~~Independent script review~~ DONE 6 Dec (8.6/10 PASS). Script still needs the owner's OK on the 3 changed team lines (hook text, pitch, share line).
3. Make Vishnu ji's voice track first (fast, fed-up straight man, punch beats), so Sakshi can shoot with it playing on set.
4. Update `SHOOT_SHEET.md` for v13 (her lines, reactions, framing: head in the lower half, top third plain).
5. Build the cut: top heaven layer (render Vishnu ji with `LAYER=vonly RENDER_W=2160 VFACE=…`, expressions keyed per line), her footage below, fade, label, captions, link sticker from the pitch, follow card. Gate 3 independent review, then owner.

## Tools added for this format (cartoon-puppet)
- `cuts/molbhav-taurus.js`: `LAYER` env = `bg` (scene + Vishnu ji), `vis` (portal + Vishnu ji), `vonly` (Vishnu ji alone), `fg` (cards/clouds/captions on transparent). `VFACE` env = JSON face override (lid, lidLow, browL, browR, browSoft, lookX, lookY, tiltF, eyeMode, mouthShape).
- `render.js`: `RENDER_W` env for sharper stills (e.g. 2160).
- `videos/molbhav-taurus/live_tools/`: `rvm_matte.py` (Robust Video Matting ONNX on CPU; model from the PeterL1n GitHub release `rvm_mobilenetv3_fp32.onnx`), `look_test_comp.py`, `diagonal_split_mock.py`, `home_layout_mock.py`, `vishnu_expressions.sh`. These read inputs from /tmp paths used in the old chat; re-create the inputs (matte frames, Vishnu still) before running.
- `layout.json`: v1 positions for the earlier format (portal, chips, safe zones). Needs a v2 for the heaven/home layout once the owner locks it.

## Footage
- Sakshi's test clips were uploaded in chat only and are NOT in the repo (personal footage; also never store other creators' reels). Ask the owner to re-send them in the new chat if needed.

## Owner rules that bit us in this round
- Ask before any paid credits (count, versions, cap). Script before voice.
- Replies short, simple, bullet points, IST times.
- Show options before building anything new; independent review for every piece; never self-approve.
- No planet/house jargon in dialogue unless the owner writes it (his v13 script does name Shani and houses: his choice).
- CTA link-based only, mid-reel before the payoff.
