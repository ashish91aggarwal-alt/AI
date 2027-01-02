# plan.md: DeZJsD8MK0Z "Kis jeev ko bhojan → kaun sa bhav" (tarot-talk)
Skill: skillset/formats.md (trial). 12 s, 1080x1920, 30 fps, build.py (Playwright/Chromium renders the 3 cards with Mukta font for Devanagari shaping, ffmpeg -preset veryfast). Cost 0.

Ref (source reel, vidIQ analysis + cover): 3 infographic cards, dark-blue ornate title banner with gold border, round gold-ringed animal photos on the left, numbered blue badge + Hindi animal name + "→ Nth भाव" + meaning in brackets, temple/marigold background, fast vertical blur between cards, flute instrumental.

| s | card | content |
|---|---|---|
| 0–2.3 | 1 | चीटियाँ → 11th भाव (आय, लाभ); मछलियाँ → 12th (मानसिक शांति, आध्यात्मिकता); कबूतर → 7th (रिश्ते, साझेदारी) |
| 2.3–6.9 | 2 | बंदर → 3rd (साहस, पराक्रम); बैल → 10th (कर्म, करियर); गौरैया → 5th (बुद्धि, संतान); हाथी → 9th (भाग्य, गुरु कृपा) |
| 6.9–12 | 3 | गाय → 4th (सुख, माता, घर); कुत्ता → 6th (शत्रु, रोग, सुरक्षा); कौआ → 8th (पितृ, अचानक घटनाएँ) |

Title on every card: "किस जीव को भोजन कराने से / कौन-सा भाव मज़बूत माना जाता है?" (framed as belief, "maana jaata hai"). Footer: "Tarot Talk By Sakshi · WhatsApp 70429 07118".
Design: our own (no copy of the source's COSMOS logo or art): deep indigo (#1b1f4a) to plum gradient, gold (#e0b450) rings and rules, warm cream text, faint mandala dots; marigold strip code-drawn at the bottom.
Motion: slow 3% push-in per card; cards change with a 0.2 s vertical motion-blur slide (ffmpeg gblur sigmaV + overlay offset). Each row fades in 0.15 s staggered on card 1 only.
Photos: CC0 iNaturalist via GBIF (photos/credits.tsv). Not the exact "feeding" shots of the source (gap).
Audio: repo track tarot-talk/assets/audio/music/indian-calm-yaman-D-48s.mp3 (free), 1.2 s fade-out at the end (skillset/audio-rules.md). When posting use an in-app flute instrumental.
Research: animal→house mapping is the source reel's own (common folk/Lal Kitab-style belief; sources vary by author), so the reel keeps "maana jaata hai". Sources: https://www.thedailyjagran.com/spiritual/why-is-feeding-birds-and-animals-considered-an-astrological-remedy-10336901 , https://www.indastro.com/astrology-articles/rationale-behind-the-astrological-significance-of-feeding-stray-birds-and-animals.html
