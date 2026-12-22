# Knowledge scout: handoff (state at 15 Dec 2026, 16:30 IST, after wave 6)

Read this first to continue the "grow engine knowledge" work in a new chat. Everything needed is in the repo;
nothing lives only in a chat. Branch `claude/project-thread-b2iz12`, PR 4 (merge before the 05:17 IST daily run).

## What the owner asked (Ashish, 15 Dec 2026)
- Scout teachers (first @officiallovegautam), learn topics, validate, add to the engine; do it every day from any
  good source, not one profile.
- The engine covers only what one vantage point saw; jyotish and remedies are an ocean. So measure against an
  outside-in map of the classical corpus, not the engine's own COVERAGE_MAP.md.
- "Continue till you reach 50% on your own" (done: 53%). "Keep optimizing without degrading quality."
- "Keep dropped rules in sacred reading": blocked rules are never deleted (see below).
- "Try searching harder": done for Lal Kitab, Jataka Parijata gaps, Mantra Mahodadhi (all found).

## Where things are
| What | Path |
|---|---|
| Corpus map (43 texts, 849 chapters, read marks) | `astro-engine/knowledge-map/corpus.json` |
| Coverage % and next-to-read queue | `python3 astro-engine/knowledge-map/coverage.py` |
| Reader brief (schema, safety list, curl method, wave lessons) | `astro-engine/rules/corpus/BRIEF.md` |
| Rules read from texts (41 files, 12,808 rules) | `astro-engine/rules/corpus/*.json` |
| Loader, never-advise GATE, `advisable()`, `sacred_reading()` | `astro-engine/rules/corpus_loader.py` |
| Corpus tests (schema, gate, probe, partition) | `astro-engine/tests/test_corpus.py` |
| Teacher-scout ledger and code | `astro-engine/rules/scouted_knowledge.py`, `engine/nakshatra_lore.py` |
| Daily scheduled run prompt | `scouting/knowledge-scout/daily-prompt.md` (task trig_01XiAXgJtqYNpgCPhFuxKqNz, 05:17 IST) |
| Teacher rotation and topic queue | `scouting/knowledge-scout/sources.json` |

Coverage now: 561/851 (66%), 17,205 rules (8,774 advisable, 8,431 sacred reading). samhita 100%, prashna 100%,
remedy 99%, hora 89%, jaimini 50%, muhurta 44%, kp 33%, tajika 33%, numbers 17%, vastu 6% (202 ch), swara 0%,
nadi 0%, ayurveda 0%.

Wave 6 (15 Dec, branch claude/project-thread-7fm83h, stacked on PR 4): Prashna Marga 2-32 (Raman), Hora Sara 1-32
(Santhanam, `HoraSaraRSanthanamEng`), Shatpanchasika (`ShatpanchashikaVSSastri`), Prashna Tantra (`PrashnaTantra`),
Muhurta Chintamani ch.3-5, 7-11 (`muhurta-chintamani`, Hindi tika; text has 13 ch, 12 vastu and 13 griha-pravesha
unread), Vishwakarma Prakash 1-13 (`vishwakarma-prakash`), remedy leftovers (Agni 121, Garuda 79, Wed-Sat vratas,
Manu 2/3/4/5/11 + Yajnavalkya achara). Checker: ~80 rules verified, 188 flipped to advise false, 2 known->new.
Wave 6 took ~25 min wall clock for 8 parallel readers + 6 min checker.

## Method that works (keep it)
1. Pick chapters from the `coverage.py` queue. Split into readers of ~15-25 chapters each (a 1.3 MB text is too
   much for one reader; Jataka Parijata needed 4).
2. Each reader follows BRIEF.md: verbatim text with curl (archive.org `/metadata/<id>` then `_djvu.txt`;
   wisdomlib pages), downloads only under /tmp, our own words, <= 40 words per rule, one JSON file per slug.
3. Always an independent checker per wave: ~40 sampled rules against the source, "known" claims against the
   engine file, and a scan of every advise:true rule for the never-advise list. Then apply its fixes.
   Readers consistently over-mark advise:true and "known"; the checker always finds 20-80 to block.
4. `python3 tests/test_corpus.py` must pass, then mark chapters read in corpus.json, commit, push.
5. Usage seen: ~45-75 min per reader in parallel; a 7-reader wave cost a few % of the weekly limit. No vidIQ credits.

## Safety and the sacred-reading rule
- `advise: false` + `why` for: gems, costly rites (gold, silver items, cow gifts, lakh japa, big homa), into
  water, harm to animals, ingesting non-food, fear/death/lifespan, guarantees, health cures, caste, harsh labels,
  chastity, son preference, harm to others (abhichara), body-feature judgements, controlling a spouse/child.
- `corpus_loader.advisable()` = advise true AND no GATE hit. Only these may become client advice, and only
  through an engine rule (rule-only reports).
- `corpus_loader.sacred_reading()` = everything else, each with `held_back` reason. Kept for the reader's own
  eyes in a private sacred reading of one person; never printed in client reports. Test checks
  advisable + sacred_reading == all rules.

## Open issues found by readers (logged, engine NOT changed; needs owner review)
- Lal Kitab text vs engine: Mercury pakka ghar is 7 only (`rules/links.py` has 6 and 7); Mercury maturity 34
  (`engine/classical.py` 32); andha teva = hostile planets in 10 (engine's Sun 4 + Saturn 7 is "half-blind");
  dharmi teva wider; 8->2 aspect missing; extra rin types (zalimana, unborn, daivi) and Moon in stri rin;
  Moon friendships; house 11 owner; Moon 6 "don't dig a well" vs engine's water-source remedy.
- Possible engine bugs: departed-soul curse yoga (`engine/yoga_rules_more.py:670`, Rahu in lagna vs text's
  12th); Trikona dasha always forward (`engine/rare_more.py:116`, text: even signs backward).
- Text variants: Moon AV from Jupiter (Phaladeepika 23.4), Mandi timing, Kalachakra savya/apasavya labels,
  SAV grading 30/25, Saravali AV rows (Mercury, Venus, Saturn), Venus moolatrikona 0-5 in Saravali,
  Jupiter japa 80,000 (Mantra Mahodadhi) vs engine 19,000, nakshatra-tree table differs (Mantra Mahodadhi 9).
- Wave 6: Hora Sara gives Jupiter moolatrikona Sag 0-5 (engine 0-10), Venus Libra 0-20 (engine 0-15), aspect
  fractions 3/4, 1/2, 1/4 (engine continuous); Prashna Marga 32.3-11 AV bindus for Moon, Mercury, Jupiter, Venus,
  Saturn differ from BPHS tables in engine/strength.py; Prashna Marga badhaka counted from arudha (engine from lagna).
- Earlier: gandanta windows, tithi gandanta missing, Krishna Chaturdashi 6 parts, Mercury/Ketu japa conflicts.

## Book rules in reports (15 Dec 2026, batch 1)
Owner asked for the corpus rules to reach reports "the way professionals do". Done for birth-chart placement
rules: `astro-engine/tools/classical_placements.md` (method), `rules/classical_placements.json` (1,489 conditions),
`engine/classical_match.py`, kundli report section "What the classical books agree on" (`w_books`).
Next batches: house-lord rules, navamsa, yogas with benefic/malefic groups, dasha results, Hindi lines.

## Overnight 15-16 Dec 2026 (PR 6, branch claude/project-thread-7fm83h)
- Wave 7 corpus: sarvartha_chintamani, jataka_tattva, laghu_parashari, hora_ratnam, mansagari, jaimini_sutras, nadi,
  muhurta_chintamani_c, kalaprakashika, tajika_neelakanthi, swarodaya, mayamata, ayurveda_links (all advise false: health),
  numerology (Cheiro, tier C). Coverage 72% (638/881). Checker: 49/50 match, 146 unsafe held back, 19 known-tags fixed.
- Chart checks batch 4 (reviews/2026-12-classical-batch4.md): 1,308 new, from_planet atom. Period lines need two books unless BPHS.
- Knowledge map: `python3 engine/knowledge_map.py` -> knowledge-map/engine_map.json + ENGINE_MAP.md.
- Question engine: engine/ask.py (CLI: `python3 engine/ask.py "question" --date --time --lat --lon`), tests/test_ask.py,
  reviews/2026-12-ask.md (open items listed there).
- Reader differences not applied to the engine: Tajika Asha/Mitra saham formulas; Muhurta Chintamani griha pravesh (Krishna
  paksha to Dashami, no Chaitra, no movable lagna); BPHS 4.4 body map vs classical.py BODY (Cancer/Leo); Cheiro 4=Uranus 7=Neptune;
  Mayamata Vastu Purusha head east, Soma north; Laghu Parashari maraka exceptions vs bphs34.py; Hora Ratnam vs Saravali 4 values;
  swarodaya varna swara uses first consonant (engine uses first vowel).
- Next reads: Hora Ratnam ch.1/3/4 (Book11.HoraRatnam10NoOCR), Kalaprakasika 13+ (kalaprakasika), BNN charts 60+ (bhrigu-nandi-nadi),
  Deva Keralam II-III (deva-keralam-2/3-chandrakala-nadi_202309), Manasara, Samarangana residential chapters.

## 16 Dec 2026 "complete the engine" (PR 6, same branch)
- Owner rule (16 Dec 02:40 IST): text conflicts are kept as fallbacks; engine rule first, other text next. rules/variants.py
  now holds 39 (muhurta, Tajika sahams, KP Reader house groups via kp.judge(variant='kp_reader'), vastu ayadi/doors/toilet, etc.).
- Read and checked: KP Readers 1-6, BNN complete, Deva Keralam Book I (59-2718) and Book II Achyuta part (2719-3407,
  page 68 missing), Mayamata householder chapters (mayamata_b, Dagens OCR via tesseract). Corpus 32,053 rules.
  Later the same day: Deva Keralam Books II-III complete (nadi branch fully read) and Hora Ratnam part 2 ch.6-10 read from
  Hindi page scans (tesseract hin+san; checked, health/children wording swept to held back). Corpus 38,280 rules, 81% of mapped
  chapters. What stays unread is out of scope (temple/town/sculpture vastu, Narapati war chakras), held back (ayurveda), or
  has no free source (Lal Kitab 1952 pp.235+ and the 120-yr table, a classical Lo Shu text, modern numerology books).
- New engine parts (each with a test): muhurta 10 more events + lagna_windows + loan_avoid_days; prashna types/direction/
  timing; matching porutham/cancellations/verdict; summary_engine sade sati spans, pratyantar stretch, bindus, vedha,
  agreement (+Jaimini votes); birth_shanti.py; rules/numbers_more.py (Lo Shu etc.); chart_facts.py; remedy_texts.py
  (book remedies + private sacred_reading, Hindi in rules/remedy_texts_hi.json); bhavat_bhavam.py (relatives);
  panchang_today.py; kp_timing.py; tajika_more.py (month charts, tri-pataki, patyayini); jaimini_score.py; av_reduced.py;
  vastu_layout.py (ayadi, 32 door padas, plot, rooms).
- ask.py routes all of these; two independent reviews (173 tricky questions), every leak is now a test in test_ask.py (~8 min).
- Open, needs owner: (a) marriage with birth details still gets a no-date verdict ("likely, with steady effort");
  (b) lucky colour/day rule is ours (lagna lord colour), not a book rule; (c) tri-pataki steps are one common reading,
  unverified; (d) Lal Kitab 1952 farman pp.235+ and the 120-yr varshphal table have no free copy;
  (e) Dagens vs Pandey Mayamata differences (house star from width; deposit left) kept as fallbacks.
- Out of scope by choice: temple/town/sculpture chapters of vastu texts, Narapati war chakras, ayurveda (health).

## Next steps (in order)
1. Owner merges PR 4. Then decide which open issues above to apply to the engine (batch, with tests).
2. Still unread or partial: Lal Kitab 1952 farman pp.235+ and 120-yr varshphal table (no free readable copy;
   ask owner for a clean copy); Mantra Maharnava devata khand (archive.org
   kulm-hindi-mantra-maharnava-devata-khand-ram-kumar-rai); vratas for Wed/Thu/Fri/Sat; Agni Purana ch.121.
3. Biggest gaps by size: vastu (Mayamata 36, Manasara 70, Samarangana 83), swara (Narapati Jayacharya 20),
   nadi 12, muhurta (Muhurta Chintamani 12-13, Kalaprakashika 12), hora (Sarvartha Chintamani 10, Hora Ratnam 10,
   Jataka Tattva 8, Mansagari, Laghu Parashari), Jaimini Upadesa 3-4, Tajika Neelakanthi 2-3, ayurveda 6.
   Still not readable: Yajnavalkya prayaschitta (English), Vrataraja / Nirnaya Sindhu.
4. Wire `advisable()` rules into the remedy engine only via reviewed rules (owner's remedy batches A-D rule:
   tests, T1 re-run, 60-chart check, independent review).

## Useful sources (archive.org ids unless noted)
- BPHS Santhanam: `BPHSEnglish`. Phaladeepika: `Phaladeepika2ndEd.1950ByVSubrahmanyaSastri`, wisdomlib.
- Brihat Jataka: `brihatjatakavar00iyergoog`, `BrihatJataka2ndEd.ByVSubrahmanyaSastri`.
- Brihat Samhita: wisdomlib (Iyer numbering). Saravali: `KalyanaVarmasSaravali_201707`.
- Jataka Parijata: `JatakaParijataVolIOfIIByVSubrahmanyaSastri`, `ksu.h1280.vaidyanathadiksh0000vsub` (1933 Vol II,
  fills gaps), Hindi `jataka-parijata`, Sanskrit Wikisource जातकपारिजातः.
- Uttara Kalamrita: `uttara-kalamrita-kalidas`. Bhavartha Ratnakara: `in.ernet.dli.2015.142241`. Bhrigu Sutras: `BhriguSutras`.
- Lal Kitab Hindi: `lalkitabist75_gmail_1941`, `lalkitabist75_gmail_1940`, `lalkitabist75_gmail` (1939),
  `lal-kitab-1952-grammer-portion-page-1-to-234`. Do not use paid books (Gosvami, Future Point).
- Mantra Mahodadhi English: `gyzn_mantra-mahodadhi-of-mahidhara-trans-by-many-scholars-1988-delhi-sri-satguru-publications`;
  Sanskrit-Hindi `unas-mantra-mahodadhi-mahidhar-trans.-by-sudhakar-malav`.
