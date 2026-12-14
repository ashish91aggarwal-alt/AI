# 2027 Love Meter (Mulank + Bhagyank carousel)

Higher score = better love/relationship year. Run `python3 love_scores.py` then `node render_love.js <outdir>`.

1. 2027 universal year = 2+0+2+7 = 11 -> 2 (Moon): a year of feelings and partnership.
2. Each number's love nature (its planet), out of 10: 1 Sun 5, 2 Moon 8, 3 Jupiter 6, 4 Rahu 4, 5 Mercury 6, 6 Venus 9, 7 Ketu 4, 8 Saturn 3, 9 Mars 6.
3. Year fit with the Moon (friend table from kundli-report/src/numero.js): same +2, friend +1, neutral 0, enemy -1.
4. Pair score = average of Mulank and Bhagyank scores, +1 if the two numbers are friends, -1 if enemies; rounded, kept 1-10.
5. Bands: 9-10 Very High, 7-8 High, 5-6 Medium, 3-4 Low, 1-2 Very Low.
