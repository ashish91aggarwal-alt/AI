# Plan: deity cartoon with names appearing, Vishnu version (tarot-talk), 7.5 s, 1080x1920, 30 fps, cost 0
- Why Vishnu: the board prompt asks for Mahadev and a Vishnu version. Vishnu ji is already an owner-approved character in cartoon-puppet (char_vishnu.js, always seated on his cloud); a Mahadev character does not exist and a new one needs owner approval first.
- One static shot: flat cream wall (#F2E5D4) and pale floor, Vishnu ji on his cloud, centred, ~69% width (cloud). One small lit diya each side (flame flickers).
- Motion: head sway +-4 degrees, period 1.5 s; breathing, earrings swing; closed smiling eyes. No whole-body slide.
- Names (Poppins Medium, final name Bold 84 px, #1A1A1A, ~66 px, fade 0.2 s) around the head, inside safe zone: Narayan from frame 1, Hari 0.5, Keshav 1.0, Madhav 1.5, Govind 2.0; all fade out 2.6-2.9; 'Vishnu ji' top centre at 3.0, held to the end.
- Audio: repo Yaman track under it, one soft ding per name, warmer ding on 3.0 s; 1.5 s fade-out. Posting: in-app devotional song, final name on its vocal hit.
- Caption: 'Aap Vishnu ji ko kis naam se bulate ho? Comment karo'.
- Tools: cartoon-puppet (resvg) + ffmpeg. Cost 0.

## Review and score (separate agents)
- Plan: ok with fixes (smaller figure, names above the crown, softer face, own 30 fps script, outlined cloud, installed font, riser stack); applied.
- Score, round 2: timing 5, framing 3, motion 4, text 4, grade 5, audio 4, feel 4. After it: stray chakra removed (not re-scored).
- Gap: figure is ~69% of frame width vs ~85% in the source, with no offerings in front; no sung line until the in-app song is added.
- Mahadev version waits for an owner-approved Mahadev character.
- Rebuild: OUT=<dir> node build.js; MUS=0.4 bash ../mix_calm.sh <dir>/v_silent.mp4 preview.mp4 7.5 1.5 0.02 0.5 1.0 1.5 2.0 3.0 3.0
