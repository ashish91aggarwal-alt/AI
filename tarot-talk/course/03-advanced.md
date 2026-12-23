# Level 3: Jyotish Pravina (Advanced, professional)

**For:** students who passed Level 2 and want to consult for money.
**Format:** 12 weeks, 24 live classes of 2 hours, plus weekly supervised consultations (each student reads 6 consenting volunteers over the course, observed by Sakshi).
**At the end the student can:** combine Parashari, Jaimini, KP and Lal Kitab on one chart without contradicting themselves; weigh hundreds of yogas with their cancellations; read the annual chart, a prashna (question) chart and a muhurta; build a gated remedy plan that explains why each remedy is given and why common ones are left out; and run an honest, safe, paid consultation and written report.
**Practice charts:** A, B and C as before, plus 6 consenting volunteer charts in the capstone.

**The thinking model for this level** (the same tiers our engine uses, `rules/weights.py`):

| Tier | Question | Tools | Rule |
|---|---|---|---|
| 0. Safety gates | Is any advice unsafe? | never-advise list, gem and daan gates | Hard yes/no. Nothing outweighs it |
| 1. Promise | Is the result promised at all? | functional nature (BPHS 34), houses, yogas, D9/D10, KP cusp sub-lord | Direction comes from here |
| 2. Capacity | How much can the planet deliver? | Shadbala, dignity, combustion, war, vargottama, Vimshopaka | Scales the result, never flips it |
| 3. Timing | When is the theme active? | Vimshottari to pratyantar, Yogini, Chara, Varshaphal | Multiplies; a yoga sleeps outside its period |
| 4. Trigger | What switches it on? | transits, Ashtakavarga bindus, double transit | Small adjustment only |

Students learn to say which tier every statement comes from. This single habit is what separates a professional from a reel-astrologer.

---

## Module A1. Strength in full (classes 1-2)

- **Shadbala** all six parts with sub-parts: Sthana (uchcha, saptavargaja, ojayugma, kendra, drekkana), Dig, Kala (nathonnatha, paksha, tribhaga, abda/masa/vara/hora, ayana, yuddha), Chesta, Naisargika, Drik. Students compute one planet fully by hand once, to understand it, then use software.
- **Ishta and Kashta phala** (good vs troublesome potential), from Uchcha and Chesta bala.
- **Bhava bala:** strength of each house.
- **Vimshopaka bala:** 20-point strength from dignity across the 16 vargas.
- **Planetary war (graha yuddha):** two of Mars, Mercury, Jupiter, Venus, Saturn within 1°; the loser's results shrink.
- **Engine link:** the engine notes "pushkara", "marana karaka sthana", "vargottama", "eclipse axis" as strength notes. Example: Chart A's Moon is in the 8th, its marana karaka sthana (a "place of distress" for the Moon), which lowers its S to 0.82 though its Shadbala ratio is 0.88.

**Exercise:** rank all 7 planets in Chart C by Shadbala ratio, then by Vimshopaka. Where do the two rankings disagree, and which would you trust for a career question?

---

## Module A2. The full yoga map: weights, cancellations and base rates (classes 3-5)

**Scale:** BPHS alone names 32 Nabhasa yogas in 1,800 varieties (BPHS 35.1-2). Phaladeepika, Saravali, Jataka Parijata and the Nadi texts add hundreds more. Popular claims of "5,000 yogas" count every variety and combination. Our engine checks 309 named yogas and doshas for every chart and lists every one as present, absent or not yet built, so a gap is never silent.

**How to weigh a yoga (teach as a formula, as the engine does):**
> yoga weight = base weight x relation strength (exchange 1.0, conjunction 0.9, mutual aspect 0.8) x planet strength x (1.0 if its planet's dasha runs, else 0.5) x cancellation check

**Cancellation checklist for any yoga:**
1. Does a yoga planet also own a 3/6/8/11 house? (BPHS 34.15 cancels many raja yogas this way.)
2. Is a yoga planet combust, debilitated without bhanga, or defeated in war?
3. Does it fall in 6/8/12 from lagna, or is it hemmed by malefics (papa kartari)?
4. Is it repeated in the D9 (confirmed) or broken there?
5. Is its dasha ever coming in this life? A raja yoga whose planets' periods come at age 85 matters little.

**Base rates (why "rare yoga" claims are often wrong):** the engine keeps how often each yoga appears in random charts (`rules/yoga_base_rates.json`). Some famous yogas appear in a large share of all charts. A yoga that half of humanity has cannot make someone special. Teach students to quote base rates when a client says "another astrologer told me I have a rare yoga".

**The groups to cover (with the engine's register as the syllabus):**
- Raja yogas (kendra-kona, 5-9, Jaimini AK-AmK), Viparita (Harsha, Sarala, Vimala), Neecha bhanga raja yoga
- Pancha Mahapurusha
- Lunar (Sunapha, Anapha, Durudhara, Kemadruma, Adhi, Amala, Chandra-Mangal) and solar (Vesi, Vasi, Ubhayachari, Budhaditya)
- All 32 Nabhasa: Ashraya (Rajju, Musala, Nala), Dala (Mala, Sarpa), 20 Akriti (Gada, Shakata, Vihaga ... Samudra), 7 Sankhya (Vallaki to Gola)
- Dhana and daridra yogas, the 66 "lord of X in Y" pairs (Lagnesha-Dashamesha etc.), family, property and debt yogas (Bhoomi, Vahana, Rina, Rina Mukti), marriage yogas (Satkalatra, Dvivivaha), and special points (Yogi, Avayogi, Bhrigu Bindu, Sri Lagna, Pranapada, Indu Lagna)
- Popular doshas with their labels and their own cancellations (Mangal Dosha Bhanga etc.)

**Worked example, Chart B:** Hamsa and Ruchaka (both strong, both Pancha Mahapurusha), Maha parivartana (Moon and Venus), Lakshmi and Maha Lakshmi. But two raja yogas are cancelled by BPHS 34.15. A beginner calls Chart B "full of raja yogas". A professional says "two Mahapurusha yogas and a strong exchange; the Venus-based raja yogas are cancelled; Jupiter's period (running now, to 2032) is when they work".

---

## Module A3. The relationship graph (class 6)

Teach a chart as a network, not a list (`engine/relations.py`):
- **Five-fold friendship (panchadha maitri):** natural plus temporal friendship (planets in 2, 3, 4, 10, 11, 12 from each other are temporary friends).
- **Exchanges:** Maha (between good houses), Khala (with the 3rd), Dainya (with 6/8/12).
- **Dispositor chains:** follow each planet to its sign lord, and on, until a planet in its own sign (the final dispositor). Chart A: Moon goes to Venus to Mars to Saturn, and the chain loops between Mars and Saturn (they exchange signs). So the Mars-Saturn pair quietly runs Chart A.
- **Star-lord chains** (KP thinking): a planet gives the results of its nakshatra lord first.
- **Argala and its obstruction (virodha argala):** planets in 2, 4, 11 from a house "intervene" in it; 12, 10, 3 block.
- **Kartari:** a house or planet hemmed between malefics (papa) or benefics (shubha).
- **Dispositor loops:** planets in each other's signs work as one system; read them together.

**Exercise:** draw Chart C's dispositor chains on paper and find its final dispositor(s).

---

## Module A4. Jaimini (classes 7-8)

- **Chara karakas** (7-karaka scheme, by degree within the sign): Atmakaraka (highest degree, the soul), Amatyakaraka (career), Bhratri, Matri, Putra, Gnati, Darakaraka (lowest degree, the spouse).
- **Karakamsa:** the navamsa sign of the Atmakaraka, read as a second lagna for the soul's path.
- **Rashi drishti** (sign aspects): movable signs aspect fixed signs except the adjacent one; fixed aspect movable except adjacent; dual signs aspect each other.
- **Arudha padas:** AL (how the world sees the person), A7 (partners), A10 (career image), A2 (wealth image), A11 (gains), UL / Upapada (marriage). Count from a house to its lord, then the same number again from the lord; if it lands in the house itself or the 7th from it, take the 10th from there.
- **Chara dasha:** sign-based periods (our engine follows K.N. Rao's method, one school among several; say so).

**Worked example, Chart A:** Atmakaraka = Moon (16°42' in Libra, the highest degree), Darakaraka = Jupiter (1°23'). Karakamsa = Pisces. AL: lagna lord Jupiter is in the 2nd (Aries), 2 signs from Pisces; 2 more signs from Aries gives **Taurus, the 3rd house**. Upapada falls in Gemini (4th). Chara dasha now: Capricorn (2020 to 2028).

---

## Module A5. KP: Krishnamurti Paddhati (classes 9-10)

- **Placidus cusps** with KP ayanamsa (different from the whole-sign houses used so far; tell students the two systems answer different questions).
- **Sign lord, star lord, sub lord** for every cusp and planet: 249 subs in all, by Vimshottari proportions inside each nakshatra.
- **Four-level significators** of each house: planets in the star of the occupants, the occupants, planets in the star of the house lord, the house lord.
- **Cusp sub-lord rule:** an event happens if the sub lord of the main cusp signifies the event's houses.

| Event | Main cusp | Good houses | Denial houses |
|---|---|---|---|
| Marriage | 7 | 2, 7, 11 | 1, 6, 10 |
| Job / career | 10 | 2, 6, 10, 11 | 5, 8, 12 |
| Children | 5 | 2, 5, 11 | 1, 4, 10 |
| Property | 4 | 4, 11, 12 | 3, 5, 10 |
| Foreign settling | 12 | 3, 9, 12 | 2, 4, 11 |
| Business gain | 7 | 2, 7, 10, 11 | 5, 8, 12 |
| Repaying a loan | 12 | 5, 8, 12 | 2, 6, 11 |

- **Ruling planets** of the moment of judgement, and **KP horary** (the client picks a number from 1 to 249).

**Worked example, Chart B (from the engine):** 7th cusp sub-lord is Saturn; Saturn signifies houses 4 and 12 strongly, 5, 6, 7, 8 weakly. Not a clean "yes" for marriage; the engine says "needs extra effort, consultant to review". The 5th cusp sub-lord Venus signifies 5, 6, 7, 8 strongly: "supported, with delays or effort".

**Tarot bridge for Sakshi:** KP horary is the astrologer's version of a one-card question. Sakshi can teach a combined method: draw a tarot card on the question, then cast the KP horary for the same moment, and compare.

---

## Module A6. Lal Kitab (classes 11-12)

- **House chart:** the lagna is always house 1, signs are ignored; planets keep their houses.
- **Pakka ghar** (permanent house) of each planet: Sun 1, Moon 4, Mars 3 and 8, Mercury 7 (and 6), Jupiter 2 (with 5, 9, 11), Venus 7, Saturn 8 (and 10), Rahu 12, Ketu 6 (the table as our engine keeps it; later practitioners differ on Mercury and Jupiter, so say so).
- **Sleeping planets and sleeping houses, rin (karmic debts), the 35-year cycle** of planetary rule.
- **Lal Kitab's own friendship and aspect tables**, which differ from Parashari ones.
- **Remedy grammar (our rules):** one remedy at a time; daytime only (sunrise to sunset); 40-43 days without a break (a missed day means restart); a blood relative may do it; never a remedy that harms an animal, wastes food, or throws valuables into water; never for a planet that is helping the chart.
- **Source honesty:** our corpus reads the 1940, 1941 and 1952 editions; modern Hindi commentaries add much that is not in the originals. Teach students to ask "which edition says this?"

**Worked example, Chart A:** the engine's one Lal Kitab pick is for Venus (feed a cow, donate jowar), and it blocks Lal Kitab remedies for Rahu because Rahu helps this chart.

---

## Module A7. Other dashas and the annual chart (classes 13-14)

- **Yogini dasha** (8 yoginis, 36-year cycle) as a cross-check on Vimshottari.
- **Ashtottari** (108 years; used by some for specific charts), **Kalachakra** (BPHS ch. 46-47, names only).
- **Varshaphal (Tajika):** the solar return chart each birthday; **muntha**, **year lord**, **mudda dasha** (the year's own dasha), **sahams** (sensitive points such as Punya, Vivaha, Karya), and the Tajika aspects **Ithasala** (applying, the event forms) and **Ishrafa** (separating).
- **Rule:** a promise in the birth chart is required; the annual chart only times it inside the year.

**Exercise:** compute (with the engine or software) the varshaphal for Chart C's next birthday, and write the year's three themes.

---

## Module A8. Prashna and Muhurta (classes 15-16)

**Prashna (horary), from Prashna Marga and Prashna Tantra:** the chart of the moment a question is asked. Lagna and its lord = the querent; the house of the question and its lord = the matter; Moon = the mind and flow of the matter. Omens (nimitta) at the time of the question are part of classical prashna; teach them as tradition.

**Muhurta (choosing a time), from Muhurta Chintamani:** panchang suddhi (good tithi, vara, nakshatra, yoga, karana), tarabala and chandrabala for the person, avoid Rahu kaal, Yamaganda, Gulika, Bhadra and Panchaka; a strong lagna for the event. Our engine shortlists dates for six event types (`engine/muhurta.py`) and the best start time for a remedy.

**Law before astrology:** a legal or contract deadline always comes first. A muhurta only chooses between otherwise equal days.

---

## Module A9. The science of remedies (classes 17-19)

**Classical sources the engine has read** (teach students where each remedy comes from): BPHS ch. 84 (graha shanti: japa counts, homa wood, offerings), Yajnavalkya Smriti (graha shanti), Matsya Purana ch. 93-94 (navagraha worship), Agni Purana, Mantra Mahodadhi, Navagraha stotras, vrata texts, Brihat Samhita (snana and Pushya-snana), Garuda Purana (ratna pariksha, gem testing), Lal Kitab, Vastu (Vishwakarma Prakash).

**The remedy decision, step by step (engine: `engine/solver.py`, `engine/remedy_eval.py`):**
1. **Diagnose:** which planets are the root of this problem? relevance to the problem x net effect (F x S) x running-period boost.
2. **Choose the action per planet:** strengthen (weak benefic), protect (strong benefic), calm (malefic). Never strengthen and calm the same planet.
3. **Pick remedy types in order of ease:** practical step (always first), behaviour, mantra, daan, Lal Kitab, fast, gem last.
4. **Apply the gates** (gem gate, daan gate, Lal Kitab one-at-a-time, no overshoot, never daan of a weak planet's own items, cost cap of about Rs 500, the never-advise list).
5. **Explain both sides:** for every planet, say why this remedy, and why the common remedies other astrologers suggest (a gem, daan of its items, a puja) are left out for this chart.
6. **Check for conflicts:** no remedy contradicts another; no career advice that leans on a planet the reading calls troublesome.

**The remedy evaluator:** any remedy a client brings ("feed jaggery to a bull on Tuesdays") can be broken into its ingredients (action, item, animal, day, colour, metal) and mapped to planets. Then ask: does this calm a planet that needs calming, or strengthen one that should not be strengthened? Students practise on 10 remedies collected from Instagram.

**Vastu and numbers (tier B and C links, labelled):** 8 directions to planets and deities (tier B); rooms to planets (tier C); mulank and bhagyank to planets (tier C). These are content and remedy links, not predictors.

**Fault-to-remedy funnel:** every remedy is traced to a rule (owner's rule: nothing in a report that is not traceable to an engine rule). Students learn to write, for each line of advice, the rule and the verse it came from.

---

## Module A10. The consultation and the report (classes 20-22)

**Before the session:** birth data check (time source: certificate, hospital, memory?), birth-time sensitivity (if the lagna or a key varga flips within ±5 minutes, read both and keep only what holds in both), the client's question in their words.

**The 45-minute session structure:**
1. 5 min: the question, and what the client has already tried.
2. 10 min: the chart's main picture in plain words (3 strengths, 2 challenges).
3. 15 min: the question: promise, period, practical step.
4. 10 min: remedy plan, with why and why-not, and the start date.
5. 5 min: what to do this week; what to come back with.

**Lenses before any report goes out** (from `LENSES.md`): every planet; every house; every system (D1, vargas, Vimshottari, Yogini, Jaimini, KP, Lal Kitab, numerology); time (next 3 months, year, each antardasha); people (spouse, children, parents); money; risk (worst, best, most likely case); consistency (no advice contradicts another, every date matches the engine, every claim has a basis, no fear and no fate).

**Birth-time rectification (intro):** compare 3-5 well-dated past events against dasha and transit for candidate times. Teach as an aid, not proof; our own test found it unreliable on a single person with 3 events.

**Report writing:** plain words, bands not false precision ("near-equal", "clearly ahead", never 88.1 vs 87.6), each line traced to a rule, a disclaimer on every page. Students write one full report in the Tarot Talk format.

---

## Module A11. Ethics, law and honesty (class 23)

- **What our testing showed:** on about 10,000 public life events, classical timing rules did not beat random birth times. One candidate (career start in the 10th lord's period) did not hold up as proof. Teach this openly: it is the reason the course frames jyotish as guidance and reflection.
- **Never:** predict death or lifespan, diagnose illness, promise outcomes, sell fear ("your dosha will ruin your marriage"), push costly pujas or products, or blame a spouse or family member.
- **Always:** practical step first; refer to a doctor, lawyer, counsellor or financial adviser where needed; get consent before reading anyone else's chart; keep client data private.
- **Business basics:** written consent, a clear fee and refund policy, invoices and GST if applicable, no guarantees in ads.

---

## Module A12. Capstone (class 24 and the supervised consultations)

1. Six supervised consultations on consenting volunteers (two observed live by Sakshi).
2. One full written report on one of them, in the Tarot Talk report format, with every line traced to a rule.
3. Final viva: Sakshi gives an unseen chart and a client question; 30 minutes to prepare, 20 minutes to consult.

**Pass:** all six consultations logged, report graded 70%+, viva passed. **Certificate:** "Jyotish Pravina, Tarot Talk By Sakshi, professional level". Top students can be invited to read for Tarot Talk clients under supervision (a revenue line for Sakshi too).
