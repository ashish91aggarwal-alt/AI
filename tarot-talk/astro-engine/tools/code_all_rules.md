# Coding every corpus rule (owner, 16 Dec 2026)

Ashish, 16 Dec 2026 11:08 IST: "code every one of 38,000 rules with weights and with right mapping ... there should
not be any conflict. If there is a conflict, then we go to fallback."

Goal: every rule id in `rules/corpus/*.json` gets exactly one machine-readable entry in
`rules/coded/<same file name>.json`. Nothing is skipped silently. `python3 tools/rule_ledger.py` checks this.

## File format

```json
{"file": "<corpus file stem>", "coder": "wave N", "entries": {
  "<rule id>": { "domain": "...", ...domain fields..., "weight": 1.0, "note": "optional" },
  "<rule id>#b": { ... }            // a rule that bundles several conditions may be split into #a, #b ...
}}
```

Every corpus id must appear (itself, or split as `id#a`, `id#b`...). Keep the corpus `advise` value: copy it as
`"advisable": true|false`. Held-back rules are still coded (they serve the private sacred reading).

## Domains and their fields

| domain | use for | fields |
|---|---|---|
| `natal` | birth-chart placement, lord, yoga, combination, varga results | `cond` (grammar A), `traits` [{key, tone}] |
| `period` | dasha / bhukti results | `cond` (grammar A with `dasha`, `bhukti`, `@dasha`, `@bhukti` atoms), `traits` |
| `transit` | gochara results | `cond` (grammar B), `traits` |
| `annual` | Tajika year chart, sahams, muntha | `cond` (grammar A, read on the year chart, add `"chart": "varsha"`), `traits` |
| `prashna` | question-chart rules | `qtype` (lost_item, traveller_return, missing_person, job, marriage, travel, court_case, money_lent, exam, property, business_deal, general, any), `cond` (grammar A on the question chart + `moon_in`, `lagna_kind` movable/fixed/dual, `head_rising`), `verdict` yes / no / delay / direction / timing / key, `value` |
| `muhurta` | electional rules | `event` (marriage, griha_pravesh, travel, property_purchase, ... or `any`), `good` / `bad` (objects with any of `tithi` [n], `nakshatra` [names], `vara` [names], `yoga` [names], `karana` [names], `lagna` [signs], `month` [names], `paksha`, `house_empty` [n], `planet_in` [[P, house]]) |
| `vastu` | building / plot / room rules | `element` (plot, slope, shape, door, room, measure, material, well, tree, site, soil, entry), `cond` (free object: e.g. `{"room": "kitchen", "zone": "SE"}`), `effect` good / bad, `traits` optional |
| `remedy` | prescriptions | `target` {planet / dosha / condition / period}, `steps` [{text, kind: prayer / mantra / daan / vrata / conduct / snana / homa / ritual, cost: free / cheap / costly}] |
| `lal_kitab` | Lal Kitab results and upay | `planet`, `house` (or `cond` grammar A), `effect` key/tone, `upay` [text] |
| `numbers` | numerology | `cond` {mulank / bhagyank / name_number / compound / missing}, `traits` |
| `swara` | swara / sarvatobhadra | `cond` (free object naming the swara, vedha, nakshatra inputs), `effect` |
| `nakshatra` | birth-star, pada, tithi, vara, yoga, karana results | `cond` {`nakshatra`, `pada`, `tithi`, `vara`, `yoga`, `karana`, `lagna_nakshatra`}, `traits` |
| `omen` | samhita / mundane rules needing an outside observation | `observe` (what must be observed, e.g. "rainbow at sunrise"), `cond` (any computable part), `effect` (text key) |
| `method` | definitions, tables, calculations, how-to | `maps_to` "engine/<file>.py:<function>" (grep to confirm it exists) and `status` built / partial / not_built; for tables also `data` (the values, when short) |
| `note` | translator notes, cosmology, praise, narrative, garbled or lost verses with no condition | `reason` (one line). Use only when there is truly no condition and no prescription. |

## Grammar A (chart conditions) — same as `engine/classical_match.py`

Atoms (a list = AND; `{"any": [...]}` = OR; `{"all": [...]}` nests): in_house [P,n], in_sign [P,S], not_in_sign,
from_moon [P,n], from_sun [P,n], from_planet [X,Y,n], lagna S, dignity [P,d], with [P,Q], not_with, aspected_by [P,Q],
aspects_house [P,n], alone P, lord_in [h,n], lords_together [h1,h2], lord_with [h,P], lord_dignity [h,d],
lord_aspected_by [h,P], lords_exchange [h1,h2], benefic_in n, malefic_in n, no_malefic_in, no_benefic_in,
house_aspected_by_benefic n, house_aspected_by_malefic n, strong P, weak P, kendra P, trikona P, dusthana P,
lord_kendra h, lord_trikona h, lord_dusthana h, lord_strong h, lord_weak h, empty_from [P,n], meets_first [X,Y],
in_navamsa [P,S], navamsa_lagna S, navamsa_dignity [P,d], navamsa_lord [P,Q], vargottama P, in_drekkana [P,S],
dasha P, bhukti P, bhukti_from_dasha n, dasha_lord_of h.

New atoms allowed in this pass (the evaluator will be extended to read them; use exactly these names):
in_nakshatra [P, nak], nakshatra_pada [P, nak, pada], degree_range [P, from, to] (degrees within the sign),
combust P, retrograde P, karaka [role, P] (Jaimini: atma/amatya/...; role names lowercase), karakamsa_sign S,
house_from_karakamsa [P, n], in_varga [varga, P, S] (D2..D60 as "D10"), female true, day_birth / night_birth,
paksha shukla|krishna, tithi n, vara name, house_occupants_count [n, k], planets_in_kendra k.

## Grammar B (transit)
`{"transit": P, "from_moon": n}` or `"from_lagna"`, optional `"vedha": false`, `"own_bindus_min": k`,
`"natal_planet": Q` (transit over natal Q).

## Traits and weights
- Trait keys: reuse `rules/classical_placements.json` `vocab` / `period_vocab` keys whenever the meaning fits.
  A new key goes in your file's `"new_vocab": {key: {"theme", "tone", "client": false, "en", "hi"}}` (client
  false until reviewed). Themes: money, career, nature, mind, home, learning, relations, status, travel, faith,
  health, looks, marriage, children, family, longevity, other.
- tone `+`, `-` or `~` (mixed). `weight` default 1.0; set 0.5 for a hedged rule ("sometimes", "may"), 1.5 when
  the text calls it certain or very strong. Book tier weighting is applied by the engine, not by you.

## Conflicts
Do not drop or edit a rule because another book disagrees. `tools/rule_conflicts.py` finds same-condition
opposite-tone pairs after coding; the engine keeps the stronger as primary and the other as fallback.

## Rules for coders
- One entry per id. Read every rule. Max 6 atoms; if a rule needs more, split it (#a, #b) or use `note` with why.
- Never invent conditions the rule does not state. If a planet is implied but unnamed, use `note` / weight 0.5.
- Health, death, longevity, children's sex, caste, fidelity results: code them (domain + cond) with
  `"advisable": false` and theme health / longevity / children etc. Never put them in client vocab.
- Validate: `python3 tools/rule_ledger.py --file <stem>` must report 0 missing, 0 schema errors.
- Write only your assigned `rules/coded/*.json` files. No commit.

## Additions after wave 1
- `"Lagna"` may be the subject of degree_range, in_varga, vargottama, in_navamsa. `{"not": cond}` is allowed.
- Nadiamsa: `in_varga ["D150", P or "Lagna", <nadiamsa name>]`.
- Never leave a natal/period `cond` empty. If the condition needs something the grammar lacks (avastha, bala,
  count of planets, arudha, saham, sphuta), use domain `method` with `status: "not_built"`, a `needs` field naming
  what is missing, and keep `traits` so it can be switched on when the evaluator learns it.
- Sub-period levels below bhukti: a `levels` field {pratyantar: P, ...} on a period entry.

## Additions, 26 Dec 2026
- `"@L5"` may stand wherever a planet can: the lord of the 5th house; `"@L9/Moon"` is the lord of the 9th from the
  Moon. So `{"aspected_by": ["@L10", "@L5"]}`, `{"combust": "@L1"}`, `{"aspects_house": ["@L1", 1]}`. When one planet
  rules both houses, `with`, `aspected_by` and `from_planet` answer False.
- `count_at_least [n, [cond, ...]]`: at least n of the listed conditions hold (e.g. three planets exalted).
- `all_in_signs [signs]`: Sun to Saturn all inside the named signs.
- `good_vargas_min [P, n]`: own or exaltation sign in at least n of the ten vargas (Parijata 2 ... Paravata 6,
  Devaloka 7), from the engine's `good_vargas`.
