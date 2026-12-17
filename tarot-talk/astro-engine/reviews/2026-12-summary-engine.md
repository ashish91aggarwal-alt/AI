# Independent review: summary engine (cc70b70), 15 Dec 2026

Findings and what was done:

**Blockers (fixed)**
1. Hard yogas (Dhana Yoga Bhanga, Kemadruma, Grihanasha, Vilambita Vivaha...) were scored as good, because the registry tags every yoga_rules_more yoga "good". Fixed: the tone is read from the name (HARD / NEUTRAL lists), and unknown or neutral tones get no score. Tested.
2. The output said 65 yogas were "already counted"; only about 5 were real life-area patterns. Fixed: only yogas matching classical_links patterns count as inside the promise. The rest are listed under their areas, and scored only when their tone is clear.

**Should fix (fixed)**
3. read_period ignored lagna_ok / nav_ok inside the windows. Fixed, and cached per period.
4. Double transit allowed Saturn and Jupiter on different houses. Fixed: both must be on the same main house.
5. Switched-on counted the cycle before birth and was not weighted by duration, so whole main periods lit up. Fixed: only the lifetime counts, weighted by duration, and the sub-period lord must carry 25% of the area's largest |c|.
6. Client labels came from a hand list. Fixed: they are derived from each area's parent (health and mind areas are astrologer only; marriage, children and family areas get no timing and no book lines; other care-only areas get care steps only).
7. Timeline privacy. Fixed: † marks private areas, and care-only areas show "care period" only.
8. "A weaker layer can never overturn a stronger one" was false. Fixed: the layers can no longer reverse a clear promise. The docs now say that book placement rules overlap the planet part.
9. Book evidence went to the wrong areas. Fixed: routing is by key (mother, father, siblings, intellect, food and nature keys).
10. The output did not say what it leaves out. Fixed: a "Not included" block is now printed.

**Minor (fixed)**
- The KP map now also uses domains.json.
- Priority now uses the same pull scale as the windows.
- "High" priority needs a final effect of at least 0.15.

**Not done (next)**
- Sade Sati phase labels.
- Retrograde re-entries missed by the monthly steps.
- Additions the reviewer listed as cheap: Tara of the dasha lord, other dasha systems, varshphal, KP significator timing, Lal Kitab teva, birth-panchang lines.

**Observed, not changed**
- On the sample chart, the whole Jupiter main period reads hard for the money areas. This comes from the life-area model's own judgement of Jupiter as a functional malefic (lord of the 11th) in that chart.
