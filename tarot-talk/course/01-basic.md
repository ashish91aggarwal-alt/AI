# Level 1: Jyotish Pravesh (Basic)

**For:** complete beginners, including Sakshi's tarot students. No maths needed beyond adding and counting.
**Format:** 8 weeks, 16 live classes of 90 minutes (2 a week), plus a weekly 30-minute doubt class.
**At the end the student can:** read any birth chart (kundli) aloud and describe it correctly: the lagna, where each planet sits, what each house is about, the Moon's nakshatra, the running dasha, today's panchang, and one safe remedy.
**What they cannot do yet (say this in the sales page too):** predict, judge strength, or prescribe remedies to clients. That is Level 2.

**Practice chart for this level:** Chart A (a made-up person, 1 Jan 2000, 12:00 noon, New Delhi). Every lesson uses it, so students see one chart grow in meaning. The full chart is in the Workbook tab.

---

## Module B1. What Jyotish is, and what it is not (class 1)

**Teach:**
- Jyotish = "the science of light": reading the sky at the moment of birth as a map of tendencies (karma), not a fixed fate.
- Three families taught in this course: **Parashari** (from Brihat Parashara Hora Shastra, BPHS, the main textbook), **KP** (Krishnamurti Paddhati, for exact event questions) and **Lal Kitab** (house-based, simple remedies). Level 1 is pure Parashari.
- **Sidereal zodiac.** Indian astrology measures signs against the fixed stars. Western astrology uses the seasons (tropical). Today the gap (ayanamsa) is about 24 degrees, so most people's Indian Sun sign is one sign behind their Western one. We use **Lahiri ayanamsa**, the Government of India standard.
- The classical texts the course draws on: BPHS, Brihat Jataka, Saravali, Phaladeepika, Jataka Parijata, Uttara Kalamrita, Muhurta Chintamani, Prashna Marga, Lal Kitab (1939-1952). Our rules engine already holds over 17,000 rules from these, each with its verse.

**Honesty lesson (Sakshi's differentiator):** our own engine was tested on about 10,000 real life events from public records. Classical *timing* rules did not beat chance. So in this course, jyotish is taught as a language for reflection, guidance and remedies, never as a guaranteed forecast. Students learn to say "the chart suggests" and "tradition says", never "this will happen".

**Tarot bridge:** in tarot, a card shows energy, not a verdict. Same in jyotish: a planet shows energy, the house shows where in life it plays out.

**Exercise:** students write their own birth date, exact time (from birth certificate if possible) and place. Explain why the time matters: the lagna moves about 1 degree every 4 minutes, and changes sign roughly every 2 hours.

---

## Module B2. The nine grahas (classes 2-4)

**Teach one table, learn it by heart:**

| Graha | Hindi | Nature | Karaka (signifies) | Day | Colour | Own signs | Exalted (deep) | Debilitated |
|---|---|---|---|---|---|---|---|---|
| Sun | सूर्य | malefic (mild) | self, father, government, authority, health, soul | Sunday | red / saffron | Leo | Aries 10° | Libra 10° |
| Moon | चंद्र | benefic when bright (waxing) | mind, mother, emotions, public, water | Monday | white | Cancer | Taurus 3° | Scorpio 3° |
| Mars | मंगल | malefic | courage, siblings, land, energy, surgery, police | Tuesday | red | Aries, Scorpio | Capricorn 28° | Cancer 28° |
| Mercury | बुध | benefic (takes on company) | speech, intellect, trade, writing, maths, friends | Wednesday | green | Gemini, Virgo | Virgo 15° | Pisces 15° |
| Jupiter | गुरु | great benefic | wisdom, teacher, children, wealth, dharma, husband (for a woman) | Thursday | yellow | Sagittarius, Pisces | Cancer 5° | Capricorn 5° |
| Venus | शुक्र | benefic | love, spouse, wife (for a man), comfort, art, vehicles, luxury | Friday | white / pink | Taurus, Libra | Pisces 27° | Virgo 27° |
| Saturn | शनि | great malefic | work, discipline, delay, servants, old age, justice, longevity | Saturday | black / blue | Capricorn, Aquarius | Libra 20° | Aries 20° |
| Rahu | राहु | shadow malefic | obsession, foreign, technology, sudden rise, illusion | (Saturday) | smoky | (disputed) | (disputed) | (disputed) |
| Ketu | केतु | shadow malefic | detachment, spirituality, past life, cuts, research | (Tuesday) | grey / mixed | (disputed) | (disputed) | (disputed) |

Teach clearly: Rahu and Ketu are not bodies but the two points where the Moon's path crosses the Sun's path. They are always exactly opposite each other and always move backwards. Texts differ on their exaltation signs (Taurus/Scorpio vs Gemini/Sagittarius), so we do not use exaltation for them.

**Moolatrikona** (the planet's "office", stronger than own sign): Sun Leo 0-20°, Moon Taurus 4-30°, Mars Aries 0-12°, Mercury Virgo 16-20°, Jupiter Sagittarius 0-10°, Venus Libra 0-15°, Saturn Aquarius 0-20°.

**Natural friendship (BPHS ch. 3):**

| Planet | Friends | Neutral | Enemies |
|---|---|---|---|
| Sun | Moon, Mars, Jupiter | Mercury | Venus, Saturn |
| Moon | Sun, Mercury | Mars, Jupiter, Venus, Saturn | none |
| Mars | Sun, Moon, Jupiter | Venus, Saturn | Mercury |
| Mercury | Sun, Venus | Mars, Jupiter, Saturn | Moon |
| Jupiter | Sun, Moon, Mars | Saturn | Mercury, Venus |
| Venus | Mercury, Saturn | Mars, Jupiter | Sun, Moon |
| Saturn | Mercury, Venus | Jupiter | Sun, Moon, Mars |

Memory trick: two "teams". Sun, Moon, Mars, Jupiter (the royal team) vs Mercury, Venus, Saturn (the business team). Mostly friends inside a team, wary across teams.

**Tarot bridge (memory aid only; it comes from Western occult tradition, not from the jyotish texts):** Magician = Mercury, High Priestess = Moon, Empress = Venus, Wheel of Fortune = Jupiter, Tower = Mars, The Sun = Sun, The World = Saturn. Students already know these cards, so the planets "click" faster.

**Exercise (class 4):** each student writes a 5-line "planet persona" for every graha in first person ("I am Saturn. I teach through delay..."). Sakshi reads the best ones aloud. This is the same planet-persona idea the engine uses (`rules/planet_persona.json`).

---

## Module B3. The twelve rashis (class 5)

| # | Sign | Hindi | Lord | Element | Quality | Body part |
|---|---|---|---|---|---|---|
| 1 | Aries | मेष | Mars | Fire | Movable (chara) | head |
| 2 | Taurus | वृषभ | Venus | Earth | Fixed (sthira) | face, throat |
| 3 | Gemini | मिथुन | Mercury | Air | Dual (dvisvabhava) | arms, shoulders |
| 4 | Cancer | कर्क | Moon | Water | Movable | chest, heart |
| 5 | Leo | सिंह | Sun | Fire | Fixed | stomach, upper belly |
| 6 | Virgo | कन्या | Mercury | Earth | Dual | intestines, waist |
| 7 | Libra | तुला | Venus | Air | Movable | lower belly, kidneys |
| 8 | Scorpio | वृश्चिक | Mars | Water | Fixed | private parts |
| 9 | Sagittarius | धनु | Jupiter | Fire | Dual | thighs, hips |
| 10 | Capricorn | मकर | Saturn | Earth | Movable | knees |
| 11 | Aquarius | कुंभ | Saturn | Air | Fixed | calves, ankles |
| 12 | Pisces | मीन | Jupiter | Water | Dual | feet |

Teach the pattern, not the list: elements repeat Fire-Earth-Air-Water; qualities repeat Movable-Fixed-Dual. Odd signs are "male" (outgoing), even signs "female" (receptive).

**Tarot bridge:** fire = Wands, earth = Pentacles, air = Swords, water = Cups. Tarot students already think in elements.

**Exercise:** for Chart A, list each planet's sign, its element and its quality. Which element dominates? (Answer in the Workbook.)

---

## Module B4. The twelve bhavas (houses) (classes 6-7)

| House | Name | Main meanings |
|---|---|---|
| 1 | Tanu | self, body, health, personality, overall life |
| 2 | Dhana | savings, family, speech, food, face |
| 3 | Sahaja | courage, younger siblings, effort, short travel, communication |
| 4 | Sukha | mother, home, property, vehicles, inner peace, schooling |
| 5 | Putra | children, intelligence, creativity, romance, past merit, mantra |
| 6 | Ripu | debts, disease, enemies, competition, service, daily job |
| 7 | Kalatra | spouse, partners, business partnerships, public dealings |
| 8 | Ayu | sudden events, hidden matters, others' money, research, transformation |
| 9 | Bhagya | luck, father, guru, dharma, long travel, higher learning |
| 10 | Karma | career, status, actions, government |
| 11 | Labha | income, gains, elder siblings, friends, wishes fulfilled |
| 12 | Vyaya | expenses, losses, foreign lands, sleep, hospitals, moksha |

**House groups (learn these, everything later depends on them):**
- **Kendra** (angles, pillars): 1, 4, 7, 10. Power to act.
- **Trikona** (trines, luck): 1, 5, 9. Grace and merit. The 1st is both.
- **Dusthana** (hard houses): 6, 8, 12.
- **Upachaya** (houses that grow with time): 3, 6, 10, 11. Malefics do well here.
- **Maraka** (houses that can bring endings): 2 and 7. Never used to talk about death with clients; in our course they are only a technical term.

**Exercise:** in Chart A, which houses are empty? Which houses hold two planets? Which planets sit in a kendra, which in a dusthana?

---

## Module B5. Drawing and reading the chart (classes 8-9)

**Teach:**
- **North Indian chart:** houses are fixed (1st house is always the top diamond); the sign numbers move. **South Indian chart:** signs are fixed (Pisces top left); the lagna is marked. Students must read both.
- **Lagna** = the sign rising in the east at birth. It sets house 1, and from it every other house in order (whole-sign houses, as our engine uses).
- **House lord** = the lord of the sign on that house. Example: Chart A lagna is Pisces, so house 1 lord is Jupiter, house 2 (Aries) lord is Mars, and so on.
- **Graha drishti (aspects, BPHS ch. 26):** every planet aspects the 7th house from itself. Mars also aspects the 4th and 8th. Jupiter also the 5th and 9th. Saturn also the 3rd and 10th. In our engine, Rahu and Ketu aspect only the 7th (some teachers add 5th and 9th; we say traditions differ).
- **Conjunction** = two planets in the same sign. Closer degrees = stronger link.

**Reading order (teach this as a fixed ritual, like a tarot spread):**
1. Lagna sign and its lord. Where is the lagna lord?
2. Moon sign and nakshatra.
3. Each planet: sign, house, own/exalted/debilitated, with whom.
4. Each house: its lord, where the lord sits, who sits in it, who aspects it.

**Worked example, Chart A:** Pisces lagna at 13°. Lagna lord Jupiter sits in the 2nd house (Aries) with Saturn, which is debilitated there. The Moon is in Libra in the 8th. The Sun and Mercury are together in the 10th (Sagittarius). Mars is in the 12th (Aquarius), Venus in the 9th (Scorpio), Rahu in the 5th, Ketu in the 11th.

**Exercise:** draw Chart A in both North and South Indian style by hand. Then list the aspects Jupiter and Saturn cast from the 2nd house. (Jupiter aspects houses 6, 8, 10. Saturn aspects 4, 8, 11.)

---

## Module B6. The 27 nakshatras (classes 10-11)

**Teach:**
- The zodiac's 360° split into 27 nakshatras of 13°20' each; each has 4 padas of 3°20'. 27 x 4 = 108 padas (the reason a mala has 108 beads is often linked to this).
- Nakshatra lords repeat in a fixed cycle of nine: **Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury.**

| Lord | Nakshatras |
|---|---|
| Ketu | Ashwini, Magha, Mula |
| Venus | Bharani, Purva Phalguni, Purva Ashadha |
| Sun | Krittika, Uttara Phalguni, Uttara Ashadha |
| Moon | Rohini, Hasta, Shravana |
| Mars | Mrigashira, Chitra, Dhanishta |
| Rahu | Ardra, Swati, Shatabhisha |
| Jupiter | Punarvasu, Vishakha, Purva Bhadrapada |
| Saturn | Pushya, Anuradha, Uttara Bhadrapada |
| Mercury | Ashlesha, Jyeshtha, Revati |

- The **Moon's nakshatra** at birth (janma nakshatra) is the most used point: it sets the dasha, the name syllable, and daily tarabala.
- Each nakshatra has a deity, symbol, gana (deva / manushya / rakshasa) and nature. Teach two per day as stories (e.g. Rohini, the Moon's favourite; Ashlesha, the coiled serpent). The engine's `nakshatra_lore.py` has the lore for slides.

**Tarot bridge:** run a "nakshatra card" exercise: Sakshi draws a tarot card for each of the 27 nakshatra symbols and students discuss the match. Good reel material too.

**Exercise:** Chart A's Moon is at Libra 16°42', in Swati pada 4. Who is the nakshatra lord? (Rahu.) Find the nakshatra of every planet in Chart A from the table in the Workbook.

---

## Module B7. Vimshottari dasha, the life calendar (classes 12-13)

**Teach:**
- Vimshottari = 120-year cycle of planetary periods (mahadasha), in the same order as the nakshatra lords:

| Lord | Ketu | Venus | Sun | Moon | Mars | Rahu | Jupiter | Saturn | Mercury | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| Years | 7 | 20 | 6 | 10 | 7 | 18 | 16 | 19 | 17 | 120 |

- The first dasha at birth belongs to the lord of the Moon's nakshatra. Only the part of that period still left is lived (the "balance"), based on how far the Moon has travelled through the nakshatra.
- Each mahadasha splits into nine **antardashas** in the same order, starting with its own lord. Antardasha length = (MD years x AD years) / 120 years.
- During a period, the lord's houses and karakatva become the "theme" of life.

**Worked example, Chart A:** Moon in Swati (Rahu's nakshatra). Birth dasha = Rahu, with 4 years 5 months 8 days left. Then Jupiter 16 years (2004-2020), then Saturn 19 years (2020-2039). In December 2026 the person runs **Saturn mahadasha, Ketu antardasha** (Feb 2026 to Apr 2027).

**Exercise:** compute the length of Saturn-Venus antardasha (19 x 20 / 120 = 3.17 years, about 3 years 2 months) and check it against the engine's date (Apr 2027 to Jun 2030).

---

## Module B8. Panchang and the sky today (class 14)

**Teach the five limbs:**
1. **Tithi:** lunar day, every 12° of Moon ahead of Sun. 30 tithis, 15 in the bright half (Shukla) and 15 in the dark half (Krishna). Purnima = full moon, Amavasya = new moon.
2. **Vara:** weekday, ruled by a planet.
3. **Nakshatra:** where the Moon is today.
4. **Yoga:** Sun + Moon longitude divided into 27 parts of 13°20'.
5. **Karana:** half a tithi; 11 karanas; Vishti (Bhadra) is avoided for new starts.

Plus: **Rahu kaal** (a 1.5-hour slot of the day, avoided for starts; the order by weekday is in the memory line "Mother Saw Father Wearing The Turban Suddenly": Mon 2nd slot, Sat 3rd, Fri 4th, Wed 5th, Thu 6th, Tue 7th, Sun 8th of the eight daytime parts), **sunrise-based day** (the Hindu day starts at sunrise).

**Gochar (transit) basics:** slow planets matter most: Saturn stays about 2.5 years in a sign, Jupiter about 1 year, Rahu-Ketu about 1.5 years. **Sade Sati** = Saturn passing the 12th, 1st and 2nd sign from the natal Moon (about 7.5 years, three phases).

**Exercise:** students open any panchang app and read today's five limbs aloud. Then: in which sign is Saturn now, and is anyone in class in Sade Sati?

---

## Module B9. First, safe remedies (class 15)

**Teach the order the engine uses, always:**
1. **Practical step first** (doctor, lawyer, budget, conversation). Remedies support it, never replace it.
2. **Behaviour (aachran):** the cheapest and strongest remedy. Sun: respect father and seniors, offer water to the rising Sun. Moon: care for mother, keep sleep regular. Saturn: honesty, help workers, no alcohol.
3. **Mantra:** the beej mantra of the planet, 108 times a day (one mala). Higher counts (the BPHS ch. 84 full count, e.g. Sun 7,000, Saturn 23,000) only with a teacher.
4. **Small daan** on the planet's day.

**Never-advise list (from our engine's safety gates), taught on day one of remedies:**
- No gemstones in Level 1 (a wrong gem strengthens a harmful planet).
- No daan of a planet's own items if that planet is helping the chart: giving its things away weakens it.
- No costly pujas, no products, no fear words ("curse", "dosha will ruin you"), no animal harm, no throwing things in rivers, nothing that puts the client in debt.
- No death, lifespan or illness predictions, ever.

**Exercise:** each student writes one week of a simple personal remedy routine for their own Moon (behaviour + 108 mantra). They keep a 7-day log.

---

## Module B10. Putting it together (class 16)

Each student reads Chart A aloud in 5 minutes using the reading ritual from B5: lagna, Moon, every planet, every house, running dasha, one remedy. Peer feedback. Sakshi demonstrates the same reading in 3 minutes as the model.

---

## Level 1 assessment

**Part A: 25 questions (answers at the end of the Workbook)**
1. Which ayanamsa do we use?
2. Name the four kendra houses.
3. Name the three trikona houses.
4. Which planet is exalted in Libra?
5. Which planet is debilitated in Cancer?
6. Mars aspects which houses from itself?
7. Saturn aspects which houses from itself?
8. Who is the lord of Scorpio?
9. Which are the upachaya houses?
10. How many years is Venus mahadasha?
11. Total years of Vimshottari?
12. Who rules the nakshatras Pushya, Anuradha and Uttara Bhadrapada?
13. What is the 4th house about? Give three meanings.
14. Which element is Capricorn?
15. Who is the natural enemy of the Sun among Venus, Jupiter, Moon?
16. Size of one nakshatra in degrees?
17. Size of one pada?
18. What is Sade Sati?
19. Which karana is avoided for new starts?
20. In the North Indian chart, what stays fixed: signs or houses?
21. Why does birth time matter? Give the "4 minutes" rule.
22. What comes before any remedy?
23. Why is a gemstone not given in Level 1?
24. What is a tithi?
25. Which house shows foreign lands and expenses?

**Part B: chart description.** A new chart (Chart B, in the Workbook) is given. The student writes one page: lagna and its lord, Moon sign and nakshatra, every planet's sign, house and dignity, the running dasha, and one safe remedy with its reason. Pass mark 60%.

**Certificate:** "Jyotish Pravesh, Tarot Talk By Sakshi". Students who pass can join Level 2.
