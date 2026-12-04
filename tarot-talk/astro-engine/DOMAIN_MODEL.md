# Life-area (domain) model

One chart, read separately for each life problem. Money, health, love and the rest each use their own houses, karakas, divisional chart, arudha and rules, so the same chart gives different drivers and different remedies per area.

**Honesty note.** Blind tests on 50 + 15 real charts showed no predictive power for Jyotish rules (see `claude/jyotish-blind-test-2026-12.md`). All weights below are expert priors taken from classical texts, not fitted to outcomes. Use this model to structure a reading and choose safe remedies, not to predict events.

## Files

| File | What it holds |
|---|---|
| `rules/planets.json` (from `rules/ontology_planets.py`) | 9 planets × 12 axes: identity, classification, correspondences, body, dignity, motion, multiplication (aspects, dig bala, maturity, dasha years, war, karaka-bhava-nashaya), karakatva by area, karma (what it rewards / provokes), bhava and sthira karaka, remedies, sources |
| `rules/domains.json` (from `rules/ontology_domains.py`) | 34 life areas: houses (primary/secondary weights), karakas, gender karaka, chara karaka, varga, arudha, polarity rules, practical steps, area remedies, KP houses, muhurta, keywords, sources |
| `engine/domain_model.py` | Scoring and remedy builder |
| `tests/test_domain_model.py` | Schema and safety-gate tests on 60 random charts × 34 areas |

## The 34 areas
Self, physical health, mental health, speech, income, savings, debt, expenses (inverted), career, business, status, government, love, marriage timing, marital harmony, conception, children's wellbeing, family, mother, father, siblings, friends, property, vehicles, inheritance, school, higher education, luck, spirituality, legal, enemies, accidents, foreign travel, general.

## How a planet's weight in an area is built
For each planet and area:

1. **Relevance (how much it touches the area)**
   - Lord of an area house: 1.0 × house weight
   - Occupant: 0.8; aspect: 0.4 (nodes aspect only the 7th)
   - Natural karaka 0.6; chara karaka 0.5
   - Varga link 0.3; arudha link 0.25; node via dispositor 0.5
   - Drain (in the 12th from an area house, e.g. savings): 0.5
2. **Quality (helps or hurts)**
   - Lordship links use functional nature for the lagna: E = F × S (BPHS 34 direction × shadbala strength; strength scales, never flips)
   - Presence links use 0.6 × natural nature + 0.4 × functional
   - Karaka links use the karaka's own condition (strength, dignity, neecha bhanga, combustion, waning Moon, papa kartari) — BPHS 32-33
   - Polarity rules: malefics in 3/6/10/11 help (upachaya); 6/8/12 lords in 6/8/12 help (vipareeta); 12th helps foreign and moksha; Ketu helps moksha; 6/8 lords hurt health
   - Varga dignity is a ×1.2 / ×0.8 multiplier; D2 skipped
3. **Contribution** c = (lord + other) × q + presence × (0.6 qn + 0.4 q) + karaka × qk − 0.5 × drain × S. Negated for inverted areas (expenses).
4. **Area score** = 0.6 × planet part + 0.4 × house part, clipped to ±1. Running Vimshottari MD/AD/PD (0.45/0.35/0.20) gives the activation now.

## How remedies are chosen
- Rank = need × efficacy × tier (A 1.0, B 0.7, C 0.4) × 1.3 if the planet runs in the dasha.
- Practical steps are always first (×1.2). Remedies only support them.
- Action per planet: weak benefic → strengthen gently; strong benefic → protect; malefic → calm.
- Gem only for a clear benefic that is weak, not a maraka, not a 6/8/12 lord and not in 6/8/12.
- Daan only to calm; never daan of a helping planet's items (Lal Kitab precaution).
- In an inverted area, a helpful planet driving outflow gets conduct items only, never calming.
- Beej mantra 108 a day; higher counts only with a teacher.
- `combined_plan(focus={area: weight})` merges several areas: shared items add up, max 3 mantra/stotra, max 8 remedy items, practical steps for every area kept, calm-vs-strengthen conflicts drop daan/gem for that planet.

## Tests (60 random charts × 34 areas)
- Every gem passes the gate; every daan is for a planet being calmed.
- Scores stay in ±1; every area has a practical step; areas differ (median spread 0.68).

## Known limits
- Weights are priors, not learned. No outcome data exists that supports fitting them.
- Not yet reviewed by an outside model (ChatGPT / Gemini).
