# Padmini report template

This is the fixed shape of every padmini report. It holds no reading and no verse: all content comes from the
person's data file. `padmini_build.py scaffold DATA CHAINS.json` writes this template as a JSON skeleton with
`TODO`s, already split by planet and pre-loaded with every finding the report must cover. `render` turns the
filled file into the report below. The gate refuses a file with a `TODO` left.

```
# <Name>: every planet, good and bad side, from the engine

<Intro: birth line · lagna · Moon sign · current period (with end date from pack.mechanism.planets.<p>.dashas)
 · the start plan in one paragraph (start_with once / daily / weekly) · "Steps marked Optional are swaps, not extra work">

What this report knew about you besides your chart       (only if `context` is not empty)
- <fact> (source: <where it came from: intake form / earlier chat / the person said so>)

## Every remedy, highest score first                      (generated: `ranked_remedies`)
How to read "Safe to continue?" · Dates to mark (from `remedy_calendar`, for the plan and the other allowed vows)
**<No.>. <Remedy>** then a list: Score · Issues it is for · Safe to continue? · Important time · Start muhurta · Procedure · Status · Book and verse
(held-back remedies have no start and no procedure)

## Your plan                                              (the rest of `intro`)

## At a glance                                            (generated from the data, never typed)
| Planet | Where it sits | Houses it rules | For or against you | Strength | What the engine does | Prayer allowed? | Prayer in plan now | Daan? |

## <Planet>: <short title>                                (order: protect, strengthen, channel, calm; higher S first)
<summary: sign, house, lordships, strength, for/against, in plain words>

### What the granths say about your <Planet>              (`granth_says`: good and hard verses, then a fair reading)
| Weight | Book and verse | Cause | What it says |          (generated from granth_readings.planets.<P>.rows)

| Weight | What the book gives | Book and verse | Now? |    (generated from cards.<P>.granth_remedies)

### Problem n / Strength n: <plain-words name>  [*(uses what we know about you)*]
- What you notice:        what the person lives through, no astrology words
- Cause in your chart:    the placement / lordship / aspect, from the data
- Rule:                   the rule that links cause and effect, with the book and verse, or the engine rule, as the data gives it
- Solution:               the remedy a granth gives (step, book and verse, weight), heaviest allowed first; what is held back and why.
                          A strength needs none. A habit or money tip never goes here (optional `support` line only)
- How it helps:           why this step answers this cause
- How the engine chose it: the granth weighing (weight and its parts), and what the balance allowed or held back

### Why no <gem / daan / puja> for <Planet>              (one per planet that people commonly give these for)
- Cause in your chart · Rule (balance rule) · So: now / next / later / not at all

# The same chart from ten other sides                     (`views`: lagna, houses, combinations, birth day, dasha,
                                                           gochar, divisional, ashtakavarga, jaimini, lal kitab)
## <Side>
<summary> · <facts table, generated> · the same Problem / Strength chains
What the granths give for this side, or a line saying that they give no remedy   (generated from view_remedies)

## Combinations (yogas) and where their steps are
| Yoga | Cause in your chart | Rule | What it promises | Steps that activate it |

## Left out for your chart, and why                      (from problem_reading.why_not)
## Sources and limits                                    (engine commit, date, and the limits list)
```

## Rules for filling it

- Every sentence must trace to the data file. If the data has no chain for a finding, move it to `dropped` and give the reason. Don't invent a chain.
- **Facts about the person** must be declared in `context` with their source, and every item that uses one gets `"uses_context": true`. This covers their work, family, marriage, platform or situation, from an intake form, earlier chats, or something you know. The report then shows a "What this report knew about you" box.
- The gate finds common personal words (tarot, clients, reels, wife...) and also the `words` you list in each context entry.
- Without any context, write neutral examples ("your work", "the people close to you").
