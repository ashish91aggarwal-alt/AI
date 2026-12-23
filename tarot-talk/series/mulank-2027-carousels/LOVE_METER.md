# 2027 Love Meter (Mulank + Bhagyank carousel), v2

Higher score = better love/relationship year. Run `python3 love_scores.py` then `node render_love.js <outdir>`.
v2 (14 Dec 2026) after independent reviews by Opus, Sonnet and Haiku; v1 is in git history.

1. 2027 universal year = 2+0+2+7 = 11 -> 2 (Moon): the year's mood is feelings and bonding. This is the same for everyone;
   a person's own personal year (date + month + 2027, numero.js) can shift it. The card shows the universal-year effect only.
2. Love weight of each number's planet (karaka view), out of 10: 1 Sun 5, 2 Moon 7, 3 Jupiter 7, 4 Rahu 5, 5 Mercury 6,
   6 Venus 9, 7 Ketu 4, 8 Saturn 4, 9 Mars 6. These weights are our own judgement, not from a named book.
3. Friendship table: read live from kundli-report/src/numero.js NUM_REL (classical + Cheiro 1-4, 2-7).
   Two numbers are enemies only when BOTH list each other as hostile; one-sided dislike counts as neutral
   (the Moon itself has no enemies, so no number is hurt by a Moon year).
4. Year fit with 2: same or friend +1, neutral 0, enemy -1.
5. Pair score = average of Mulank and Bhagyank scores, +1 if friends, -1 if enemies, same number 0; rounded, kept 3-10
   (floor 3: no "no love" verdicts).
6. Bands: 9-10 Very High, 7-8 High, 5-6 Medium, 3-4 Low.

Known engine conflict (not fixed here): numero.js NUM_REL disagrees with astro-engine/rules/links.py LK_FRIENDS
(Lal Kitab) on 1-4, 2-7, 2-8, 7-9, 4-6, 6-7 and others.
