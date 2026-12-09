# Ghost / soul-leaving-body effect
Status: candidate · For: tarot-talk, hindi-romance · Source: https://www.instagram.com/reel/DfpJsm6q016/ (2026-12-10)
- What: a see-through copy of the person rises/acts while the real one stays still. Hook: "Yeh kaise kiya?"
- How: tripod, two takes from the same spot (still pose, then the action). Stack take 2 over take 1, opacity ~50%, split mask with feather so only the moving part blends. ffmpeg: `[1]format=rgba,colorchannelmixer=aa=0.5[g];[0][g]overlay`.
- Tarot idea: Sakshi meditating while her "aura" self stands and draws a card.
