# Level 2: Jyotish Madhyama (Intermediate)

**For:** students who passed Level 1 (or can pass its test on entry).
**Format:** 10 weeks, 20 live classes of 2 hours, weekly doubt class, and one recorded "chart clinic" a week where Sakshi reads a volunteer's chart (with written consent).
**At the end the student can:** judge whether each planet helps or hurts a given chart and how strongly; find and weigh the main yogas and their cancellations; read the D9 and D10; time themes with dasha plus transit; do kundli matching; and choose safe remedies using the same gates our engine uses.
**Practice charts:** Chart A (Pisces lagna, from Level 1), Chart B (Cancer lagna, 15 Aug 1990, 6:30 am, Mumbai) and Chart C (Libra lagna, 23 Mar 1985, 9:10 pm, Jaipur). All three are made-up people; full details in the Workbook tab.

**The one formula this level is built on** (the same one the engine runs, `rules/weights.py`):

> **Net effect of a planet = Direction (F) x Strength (S)**
> F says whether the planet is good or bad *for this lagna*. S says how much power it has. **Strength scales the result, it never flips it.** A strong functional malefic is the most troublesome planet in the chart, not the best.

---

## Module I1. Functional nature: good and bad planets for each lagna (classes 1-3)

**Teach the rules (BPHS ch. 34, verses 2-7):**
- Lords of **trikonas (1, 5, 9)** are always good.
- Lords of **3, 6, 11** (trishadaya) are bad.
- The **8th lord** is bad (except the Sun and Moon, BPHS 34.7).
- **Kendradhipati dosha:** a natural benefic (Jupiter, Venus, Mercury, Moon) that owns a kendra loses its goodness; a natural malefic owning a kendra loses its harm.
- **2nd and 12th lords** act by association: they give the result of the planets they sit with.
- **Yogakaraka:** one planet owning both a kendra and a trikona is the best planet for that lagna.
- **Maraka:** lords of 2 and 7. (Technical term only; never used to talk about death with a client.)

**Then teach the text's own table.** BPHS lists the good and bad planets for each lagna. Where the text speaks, it wins over the derived rules (our engine follows the text on 55 of 63 listed cases where the two disagree; text first).

| Lagna | Good (A) | Yogakaraka | Bad (M) | Verse |
|---|---|---|---|---|
| Aries | Jupiter, Sun | none | Saturn, Mercury, Venus | 34.19-22 |
| Taurus | Saturn, Sun | Saturn | Jupiter, Venus, Moon | 34.23-24 |
| Gemini | Venus | none | Mars, Jupiter, Sun | 34.25-26 |
| Cancer | Mars, Jupiter, Moon | Mars | Venus, Mercury | 34.27-28 |
| Leo | Mars, Jupiter, Sun | none | Mercury, Venus, Saturn | 34.29-30 |
| Virgo | Mercury, Venus | Venus (with Mercury) | Mars, Jupiter, Moon | 34.31-32 |
| Libra | Saturn, Mercury | Moon + Mercury together | Jupiter, Sun, Mars | 34.33-34 |
| Scorpio | Jupiter, Moon | Sun + Moon together | Venus, Mercury, Saturn | 34.35-36 |
| Sagittarius | Mars, Sun | Sun + Mercury together | Venus | 34.37-38 |
| Capricorn | Venus, Mercury | Venus | Mars, Jupiter, Moon | 34.39-40 |
| Aquarius | Venus, Saturn | Venus | Jupiter, Moon, Mars | 34.41-42 |
| Pisces | Mars, Moon | Mars + Jupiter together | Saturn, Venus, Sun, Mercury | 34.43-44 |

**Engine numbers:** auspicious F = +1.0, yogakaraka +1.5, malefic -1.0, mixed -0.25, neutral 0.

**Worked example, Chart A (Pisces):** good = Mars (lord of 2 and 9) and Moon (lord of 5); bad = Saturn, Venus, Sun, Mercury. So Venus in the 9th, though a natural benefic, is a *functional malefic* here (it owns the 3rd and 8th). This is why our engine ranks Venus as Chart A's most troublesome planet.

**Exercise:** fill this table for Charts B and C from the verses. Then check it against the engine's output in the Workbook. (Chart B: Cancer, so Mars is yogakaraka. Chart C: Libra, so Saturn and Mercury are good, and Venus, lord of both the lagna and the 8th, is listed *neutral*. The text names Moon with Mercury as the raja-yoga pair; the engine also marks Saturn yogakaraka by the general rule of BPHS 34.13, because it owns the 4th (kendra) and 5th (kona). Discuss why both can be true.)

---

## Module I2. Dignity and strength (classes 4-6)

**Teach, in order of how much it changes the reading:**
1. **Dignity ladder:** exalted > moolatrikona > own sign > great friend > friend > neutral > enemy > great enemy > debilitated.
2. **Combustion (asta):** a planet too close to the Sun delivers less. Our orbs: Moon 12°, Mars 17°, Mercury 14° (12° if retrograde), Jupiter 11°, Venus 10° (8° if retrograde), Saturn 15°. Engine factor: a combust planet gives 0.6 of its strength.
3. **Retrograde (vakri):** close to the Earth, bright, strong in Chesta bala; results come with delays or repeats.
4. **Vargottama:** same sign in D1 and D9. A steady, reliable planet.
5. **Avasthas:** age states (Baladi: infant, youth, adult, old, dead by degree; odd signs count forward, even signs backward), and the Lajjitadi moods. Use sparingly.
6. **Shadbala (six-fold strength, BPHS ch. 27):** Sthana (position), Dig (direction), Kala (time), Chesta (motion), Naisargika (natural), Drik (aspect). Total in rupas compared with each planet's required minimum: Sun 6.5, Moon 6, Mars 5, Mercury 7, Jupiter 6.5, Venus 5.5, Saturn 5. **Ratio above 1 = strong enough.** The engine clips the ratio between 0.4 and 1.8 and uses it as S.
7. **Ashtakavarga:** each planet gives 0 or 1 bindu to each sign; the total of all seven (Sarvashtakavarga, SAV) always adds to **337**. A house with SAV above 28 is above average.

**Do not teach Shadbala by hand calculation** (it takes hours and is error-prone). Teach what each part means, and read the numbers from software or our engine. Students learn judgement, not arithmetic.

**Worked example, Chart A:** the Sun's Shadbala ratio is 1.27 and Venus's is 1.36: both strong. Both are functional malefics, so both come out "very challenging" (-1.27 and -1.36). Jupiter (lagna lord) ratio 1.51: "very favourable". Mercury is combust (7°40' Sagittarius, about 9° from the Sun).

**Exercise:** in Chart B, find every exalted planet (Moon in Taurus, Jupiter in Cancer) and every planet near the Sun. In Chart C, find the two debilitated planets (Jupiter in Capricorn, Mercury in Pisces) and the exalted one (Venus in Pisces).

---

## Module I3. Neecha bhanga and other cancellations (class 7)

**Big idea for students:** no yoga or dosha is read alone. Every one has cancellation conditions. A "debilitated planet" can become a strong one; a "raja yoga" can sleep.

**Neecha bhanga (cancellation of debilitation), the conditions our engine checks:**
- The lord of the sign where the planet is debilitated is in a kendra from the lagna or the Moon.
- The lord of the planet's exaltation sign is in a kendra.
- The planet that is exalted in that sign is in a kendra (or sits with it).
- The sign lord aspects it, or sits with it, or the two exchange signs.
- The planet is exalted in the navamsa.

**Worked example, Chart C:** Jupiter is debilitated in Capricorn (4th house). Mars, who is exalted in Capricorn, sits in Aries in the 7th, a kendra. The Moon, lord of Jupiter's exaltation sign Cancer, also sits in the 7th. So two cancellation conditions hold. Mercury is debilitated in Pisces, but Pisces' lord Jupiter is in a kendra (4th) and Venus, exalted in Pisces, sits right with Mercury. The engine's yoga register reports Neecha bhanga for Mercury ("its sign lord Jupiter in kendra"). Class exercise: the register names only Mercury's; students check Jupiter's conditions by hand and explain why a teacher would still call Jupiter's debility "cancelled" here.

**Raja yoga cancellation, Chart B:** Venus (4th lord, a kendra) sits with Jupiter (9th lord, a kona) in the lagna. That looks like a big raja yoga. But Venus also owns the 11th, a hard house for this purpose, so BPHS 34.15 cancels it. The engine marks it "cancelled", not "present". This is the single most common mistake beginners make: counting a yoga without checking its lords' other houses.

**Other cancellations to teach:**
- **Kemadruma** (no planet in the 2nd or 12th from the Moon) is cancelled when the Moon is in a kendra or planets sit in kendra from the Moon.
- **A yoga sleeps outside its dasha.** The engine gives a yoga half weight (0.5) when none of its planets is running a period.
- **Combust or debilitated yoga planets** weaken the yoga (strength multiplies through).

---

## Module I4. Judging a house (classes 8-9)

**Teach the six parts of a house, with the engine's weights so students know what matters most:**

| Part | Weight | What to look at |
|---|---|---|
| House lord | 0.32 | Where it sits (kendra/kona good, 6/8/12 bad), its strength and dignity |
| Occupants | 0.22 | Natural benefics help, malefics hurt, but malefics in 3/6/10/11 help |
| Aspects | 0.13 | Same as occupants, at half the force |
| Ashtakavarga (SAV) | 0.13 | Above 28 bindus helps |
| Karaka | 0.08 | The natural significator (e.g. Venus for marriage, Jupiter for children) |
| Chains | 0.12 | Indirect links through sign lords (Level 3 topic) |

**Two rules every student must know:**
- **Viparita raja yoga:** a lord of 6, 8 or 12 placed in 6, 8 or 12 turns harm into gain (Harsha, Sarala, Vimala). Engine bonus +0.5.
- **Bhavat bhavam:** the house as far from a house as that house is from the lagna (e.g. the 9th from the 9th is the 5th, so the 5th also shows the father's luck).

**Worked example, Chart A, 4th house (home, mother):** Gemini, lord Mercury in the 10th (kendra) but combust and a functional malefic. No occupants. Saturn aspects it. The engine scores the 4th at -0.28, one of the weaker houses.

**Exercise:** judge the 7th and 10th houses of Chart B in one paragraph each using the six parts. Then compare with the engine's house list.

---

## Module I5. Yogas I: the core set (classes 10-12)

The engine checks **309 named yogas and doshas** for every chart (`engine/yoga_registry.py`), and keeps each one in one of three buckets: present, absent, or not yet built. In Level 2 students learn the 30 that matter most. Level 3 covers the rest.

**Teach with definition, cancellation and example:**

| Yoga | Rule | Weakened when | In our charts |
|---|---|---|---|
| **Pancha Mahapurusha** (Ruchaka, Bhadra, Hamsa, Malavya, Shasha) | Mars, Mercury, Jupiter, Venus or Saturn in own or exalted sign in a kendra | Planet combust or badly afflicted | Chart B: Hamsa (Jupiter exalted in lagna) and Ruchaka (Mars in Aries, 10th). Chart C: Ruchaka (Mars in Aries, 7th) |
| **Raja yoga** | A kendra lord and a trikona lord linked by exchange (weight 1.0), conjunction (0.9) or mutual aspect (0.8) | One of the two also owns a 3/6/8/11 house (BPHS 34.15), or no dasha of the planets | Chart A: Jupiter (kendra) and Moon (5th lord) by mutual aspect, present. Charts B and C: formed but **cancelled** by BPHS 34.15, because Venus (B) and Mercury (C) also own a hard house |
| **Dhana yoga** | Lords of 1, 2, 5, 9, 11 linked | Same | All three charts |
| **Viparita raja** (Harsha, Sarala, Vimala) | 6th, 8th, 12th lord in a dusthana | Lord also afflicted heavily | Chart B: Sarala (8th lord Saturn in the 6th). Chart C: Sarala (8th lord Venus in the 6th) and Vimala (12th lord Mercury in the 6th) |
| **Gajakesari** | Jupiter in a kendra from the Moon | Jupiter debilitated, combust or in enemy sign | Charts A and C |
| **Chandra yogas**: Sunapha / Anapha / Durudhara / Kemadruma | Planets in 2nd / 12th / both / neither from the Moon | Kemadruma cancelled as in I3 | Chart A: Sunapha. Chart B and C: Anapha |
| **Surya yogas**: Vesi / Vasi / Ubhayachari | Planets in 2nd / 12th / both from the Sun | | Chart A: Vasi. Charts B, C: Vesi |
| **Budhaditya** | Sun and Mercury together, Mercury not deeply combust | Mercury deeply combust | Charts A and C |
| **Chandra-Mangal** | Moon and Mars together | | Chart C |
| **Lakshmi yoga** | 9th lord strong in kendra/kona, lagna lord strong | | Chart B |
| **Parivartana** (exchange): Maha / Khala / Dainya | Two lords in each other's signs | Dainya (involves 6/8/12) is mixed | Chart B: Maha parivartana (Moon and Venus swap Taurus and Cancer, linking houses 1 and 11). Chart A: Dainya (Mars and Saturn swap, houses 2 and 12) |

**Popular doshas, taught with honesty labels** (the engine marks each one):
- **Mangal dosha:** Mars in 1, 2, 4, 7, 8 or 12 from lagna, Moon or Venus. *Popular practice, not in BPHS.* Common cancellations: Mars in own or exalted sign, or with or seen by Jupiter, both partners manglik. Charts A and C have it; Chart C's is cancelled (Mars in its own sign). It shows from at least one point in a large share of all charts, so it must never be used to frighten.
- **Kaal Sarp:** all planets between Rahu and Ketu. *A modern idea, not in the classical texts. No costly puja is needed.*
- **Grahan, Pitru, Guru-Chandal, Angaraka:** popular labels; read the actual planets instead.

**Exercise:** for Chart B, list every Pancha Mahapurusha and Raja yoga, then say which ones are active in the current dasha (Jupiter-Mercury, May 2025 to Aug 2027).

---

## Module I6. Divisional charts (vargas) (classes 13-14)

**Teach the four that matter most for clients:**
- **D9 Navamsa:** marriage, spouse, dharma, and the inner strength of every planet. A planet strong in D1 but debilitated in D9 promises more than it delivers.
- **D10 Dashamsa:** career detail.
- **D7 Saptamsa:** children.
- **D4 Chaturthamsa:** property and home.
Introduce D2 (wealth), D3 (siblings), D12 (parents), D16 (vehicles), D20 (spiritual), D24 (learning), D30 (troubles), D60 (past karma) as names only. The engine computes all 16 (`engine/vargas.py`) plus Vimshopaka (20-point varga strength).

**Birth time warning:** D9 changes every 3°20', D10 every 3°, D60 every half degree. With a birth time off by a few minutes, high vargas can flip. Our rule: if a varga lagna flips within ±5 minutes of birth time, read both versions and keep only what holds in both.

**Worked example, Chart B:** the lagna is Cancer at 29°49', only 11 arc-minutes from Leo. A birth time just 1 minute later could make the lagna Leo, which changes every functional nature. This is a **sandhi lagna**. Teach students to spot it and say so to the client.

---

## Module I7. Timing: dasha with transit (classes 15-16)

**Dasha rules (engine weights in brackets):**
- The mahadasha lord sets the theme (0.6), the antardasha lord the sub-theme (0.4).
- An antardasha lord in 6/8/12 from the mahadasha lord gives friction (-0.25); in kendra or kona from it, smoother (+0.15).
- If the antardasha lord is hostile to the mahadasha lord or to the lagna lord, the period scores lower (Phaladeepika 20.28; -0.2).
- A planet's results do not "expire" when its mahadasha ends; it still acts through sub-periods and transits.

**Transit (gochar) rules:**
- Read transits from the natal Moon. Each planet has good houses from the Moon, and a **vedha** (blocking) house that cancels the good result.
- **Sade Sati:** three phases, Saturn in the 12th, 1st and 2nd from the Moon. **Dhaiya:** Saturn in the 4th or 8th from the Moon.
- **Double transit:** an event theme is "switched on" when both Jupiter and Saturn aspect or occupy the related house or its lord.
- **Ashtakavarga in transit:** a planet passing a sign where it has 4+ bindus in its own BAV gives easier results.

**Honest framing (repeat it every class):** our engine was tested on public data and these timing rules did not beat chance. Students learn to say "this period's theme is..." and "a good window to act is...", never "you will marry in June".

**Worked example, Chart A:** Saturn-Ketu now (Feb 2026 to Apr 2027, "challenging", activates houses 2, 11, 12: money and expenses). Then Saturn-Venus (Apr 2027 to Jun 2030, "very challenging", the two strongest malefics together, Venus in the 8th from Saturn). The engine flags it as a "health care period": in client language, "take care of health routines and keep savings strong".

---

## Module I8. Life areas: reading a question (classes 17-18)

The engine reads 34 life areas. Teach the eight clients ask about most, each with houses, karakas and the varga:

| Area | Houses | Karaka | Varga |
|---|---|---|---|
| Marriage and spouse | 7, 2, 11 (and 8 for continuity) | Venus (Jupiter for a woman, traditionally) | D9 |
| Career | 10, 6 (job), 7 (business), 2, 11 | Sun, Saturn, Mercury, Jupiter | D10 |
| Money and savings | 2, 11, 9, 5; 12 as drain | Jupiter, Venus | D2 |
| Debt | 6, 8, 12 | Saturn, Mars | |
| Children | 5, 9 | Jupiter | D7 |
| Property | 4, 11 | Mars, Venus, Saturn | D4 |
| Foreign travel and settling abroad | 12, 9, 3, 7 | Rahu | |
| Health | 1, 6, 8 | Sun, Moon | |

**Method (same as `engine/solver.py`):** for the question, weigh 8 factors: house promise, house lords, karakas, yogas, KP promise, running dasha, transits, annual chart. The final answer is "promise" (is it there?) plus "period" (is it active?) plus "practical step".

**Exercise (class 18, pairs):** student A plays a client with a question ("shaadi mein deri", "naukri nahi mil rahi"); student B answers from Chart C in 10 minutes. Then swap.

---

## Module I9. Kundli matching (class 19)

**Ashtakoota, 36 points:** Varna 1, Vashya 2, Tara 3, Yoni 4, Graha Maitri 5, Gana 6, Bhakoot 7, Nadi 8. Traditionally 18+ is acceptable.
**Teach the limits:** gunas compare only the two Moons. Always also read: both 7th houses, Venus/Jupiter, D9, Mangal dosha from both charts with cancellations, and the running dashas. Nadi dosha and Bhakoot dosha have classical cancellations (same nakshatra lord, same rashi lord, friendship of rashi lords) that students must check before calling a match "bad".
**Ethics:** never break a match on gunas alone. Say what is strong, what needs work, and suggest a conversation, not a puja.

**Exercise:** match Chart B (as groom) with Chart C (as bride) by hand, then check in the engine (`engine/matching.py`).

---

## Module I10. Choosing remedies with gates (class 20)

**Three actions, one per planet (never mix):**
- A **weak benefic** for the lagna: **strengthen** gently (mantra, worship, wear its colour, eventually a gem after expert review).
- A **strong benefic:** **protect** (conduct, gratitude). No need to strengthen.
- A **malefic** for the lagna: **calm** (behaviour, mantra, daan of its items, fasting).

**Gates (Tier 0 in our engine; nothing outweighs them):**
- **Gem only for a clear benefic** (F at least +0.5) that is weak, not a maraka, not the 6th lord, not the 8th lord without a trikona. Never for a functional malefic: it magnifies harm.
- **No daan of a helping planet's items** (it weakens it). Never daan of a weak planet's own items.
- **Lal Kitab: one remedy at a time, in daylight, 40-43 days without a break;** a blood relative may do it.
- **Don't overshoot:** a remedy brings a planet to a good level, not beyond. Too much of even a good planet harms (an over-strong Venus can bring indulgence).
- **Priority = need x ease x dasha boost.** Behaviour first (ease 1.0), mantra (0.9), daan (0.85), Lal Kitab (0.8), fast (0.6), gemstone last (0.35).
- **Mantra counts** (BPHS ch. 84, verified from the Sanskrit): Sun 7,000; Moon 11,000; Mars 10,000; Mercury 9,000; Jupiter 19,000; Venus 16,000; Saturn 23,000; Rahu 18,000; Ketu 17,000. For clients, 108 a day; the full count only with a teacher.

**Worked example, Chart A** (the engine's actual output): 1) behaviour for Venus (respect spouse and women, cleanliness), 2) behaviour for the Sun (respect father, Surya arghya), 3) Venus beej mantra, 4) Venus daan on Friday, 5) Sun mantra, 6) Saturn behaviour (its dasha is running). **Not advised:** gemstones for Sun, Mercury, Venus, Saturn, Ketu (functional malefics); daan of Moon or Rahu items (they help this chart).

**Exercise:** write the remedy plan for Chart C. Then check it against the engine and explain every difference.

---

## Level 2 assessment

1. **Written test (40 marks):** functional nature table for 4 lagnas; 10 yoga definitions with one cancellation each; dasha arithmetic; ashtakoota scoring.
2. **Chart reading (40 marks):** a full written reading of a new chart (given on the day): F x S for all 9 planets, the 3 strongest and 3 weakest houses, 5 yogas with status (active or sleeping), the current and next antardasha theme, and a gated remedy plan with "why" and "why not" for each planet.
3. **Viva (20 marks):** a 15-minute mock consultation with Sakshi playing the client.

Pass mark 65%. Certificate: "Jyotish Madhyama, Tarot Talk By Sakshi".
