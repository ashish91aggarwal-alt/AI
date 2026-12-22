# Mistake typology: beginner course.pdf (510 pages)

**What I read.** As text: pages 1-273, 289-299, 302-312, 335-342, 347-366, 382-398, 403-412, 419-446, 454-456, 471-510 (about 380 pages). As pictures: 48 pages. The rest was only searched by script. So the counts marked "script" cover the whole book; the others cover only what I read.

**What is good (do not spend time here).** Rohan's house counting (24-36), the nazar table (137), all 12 lordship tables (157-168), navamsha and dashamsha (209-210), Vimshottari dates (178-179, 488-495), gochar dates, gun totals (36 and 28), practice nazar tables (439, 446) and almost all quiz answers are correct. The mistakes are mostly not in the astrology. They are in one page not agreeing with another.

**Root cause.** The same fact (one-word meaning, karak, sawaal to ghar, madadgaar column, label name) is typed by hand on 3 to 5 pages. Fix: keep each in ONE data file and print every page from it. That ends T04, T05, T07 and T12 for good.

---

# Part 1. Map of mistake types

How bad: **A** = student learns something wrong or cannot go on. **B** = student gets confused. **C** = looks careless.

## T01 Wrong diagram data (A, rare: 2 found)
Looks like: the text is right, the picture is wrong.
- p86: chart shows 0 in ghar 1 and 11 in ghar 12, with "Yeh chart kaat kar deewar par laga lijiye."
- p14: Shukra and Chandra labels overlap.
- Honest note: only these two in 48 pages looked at. No third example.

Detect: `grep -n "lagna=0" ch/*.txt` (one hit: ch/07.txt line 6). Add an assert 1-12 in the builder. Look at every chart page as a picture once; text checks cannot see overlap.

## T02 One number or one colour means different things (A/B, common)
- p21 boxes carry ghar numbers; p23 "Woh rashi ke number hote hain"; p87, 188, 201, 249 are ghar numbers again.
- p62 "Surya | Izzat | 5 | 1 | 7" under "Apna ghar": reads as ghar 5, means Simha.
- Hara: trikon (87), madadgaar (156), vyapaar (290). Peela: ghar 1 (86), upachay (87), kamai (290).

Detect: list every `%kundli` line; require a caption field saying `rashi` or `ghar`. List every `hl=` colour with its legend word; one colour should give one word.

## T03 One word, two meanings (A, very common for "ghar")
- p53 "ghar 7 mein, Dhanu rashi mein hai. Dhanu uska apna ghar hai": ghar = box, then ghar = rashi.
- p169 table: "Sabse achha saathi" (helper) above "Saathi aur kaam ka ghar" (spouse).
- p47 "Ghar 4 ghar aur maa ka hai": box, then home.

Detect: `grep -nE "apn[ae] ghar|uska ghar|ka ghar hai"` and `grep -nw saathi` in ch 11, 12, 22. Each hit must pass: can it be replaced by "khaana" / "spouse"? If not, change the word.

## T04 Same thing, new name (A/B, very common)
This is the owner's "mitra" and "wording badal di" case.
- "Sabse mushkil" (42-43), "Sabse asahaj" (68-79), "Neech" (146): one thing, three names. And on p60 "asahaj" means dushman ki rashi.
- One-word lists: Surya "Izzat" (62) / "Raja" (482); Kumbh "Bheed aur vichaar" (85) / "Alag soch" (483). Almost all 12 rashi words differ.
- "mitra" on 354, 366, 387; "dost" everywhere else.

Detect: a synonym table (dost/mitra, swami/maalik/malik, nazar/drishti, zoom chart/divisional/varg, neech/asahaj/mushkil, vipreet/ulta raja, ghar/bhav). Grep the banned word; allow it only on the first-use page and in the glossary. For lists: extract the word column from 62, 65, 85, 101, 482, 483, 484 and diff.

## T05 Two pages disagree on a fact or category (A, common; the most serious type)
- p154 "Lagna, ghar 5 aur ghar 9 ke swami madadgaar hote hain", but 8 of the 12 lagna pages put the lagna swami under "Beech ka" or "Parakhne wala".
- Karak of kaam: Surya (61), Budh (97), Shani (219), four grah (290), Shani+Surya (382).
- Shaadi: "2, 4, 8" (100, 217) but "7, 2, 11" (382). Paisa, Bachche, Karz, Sasural differ too.
- p122 says paap grah do well in 8 and 12; p147, 153, 487 score 8 and 12 as minus.
- p197 "Dhan yog bana", p235 "dhan yog aadha", same chart.

Detect: put every table into rows `topic, value, page`; group by topic; print topics with more than one value. For the lagna pages, compute the column from the p154 rule and compare.

## T06 Rule is not followed by its own example (A, medium; centred on ch 11)
- p149 "3 ya zyada plus" = Mazboot, but Guru gets Mazboot with "Do plus".
- p150 Chandra has three plus and is "Beech ka"; "Beech se achha" is not in the scale at all.
- p138: more than 12 degree apart = weak yuti; p108 calls the 17-degree Budh-Guru pair "mazboot".

Detect: code the score card as one function, run it on all sample charts, compare with the printed result.

## T07 Promise and content differ (B, common)
The owner's "3 words announced, others explained" case.
- p192 "Roz milne wale 12 pattern": chapter has 15; p199 summary drops one.
- p42 "har grah ke card mein yeh teen baatein milengi": Rahu (58) and Ketu (59) show three other things.
- p2 "Har chapter ek page ki quick guide": none in chapters 22 and 34 to 41.
- p302 "teen nal", p303 has a nal, a balti and a chhed.

Detect: grep number words before a noun (`(do|teen|chaar|paanch|saat|das|12|bees) (cheez|shabd|kadam|pattern|group|vote|baat|sawaal|hisse)`), then count the items that follow. Script: chapters without "Quick guide" / "Khud ko parkhiye".

## T08 Skill or word used but not taught, or taught later (A, common)
- p186 gochar stops when others are "saamne ki jagah mein": no list, so it cannot be done.
- "Rahu gives the phal of its rashi swami": used in practice answers (438, 445, 452, 459, 466), never taught.
- "peedit" on 329, 352, 364, 374, 375: never explained. "ghar 7 se chhatha" (326): counting from another ghar never taught.
- p44 uses dosti; the table comes on p60.

Detect: for each glossary/bold term compare first page of use with page of definition. Also list words used 3+ times that are not in the glossary (vargottama, manglik, madadgaar, parakhne wala, tatva, sthir, Lahiri, gan, peedit are missing).

## T09 "Kab kamzor" slot filled with something else (B, very common: about 50 of 204, script)
- p43: says when the weakness gets better, the opposite of the label.
- p92 "kabhi mana mat kijiye": advice. p290 "Raman ne 50 chart dekhe": evidence.
- p337: "Isme koi apvaad nahi": denies its own label.

Detect: `!rule` lines where the part after `~~` has no "ho to / hon to / bina". List of lines at the end of this file. Fix by letting the slot have four labels: Kab kamzor, Kab behtar, Dhyan, Note.

## T10 Broken or vague pointer (A/C, rare: 8; one is a safety issue)
- p341: "Aakhri do mein se kisi ka jawab 'haan' ho ... 14416": the last two questions are not the two danger questions.
- p186 "agle page par": Sade Sati is two pages on. p156 "Page 1 se 12": real pages 157-168.
- p218 "(15.5)", p263 "(7z.28)", p361 "G.52": code with no book name.

Detect: grep `agle page|pichhle page|aakhri|upar wal|Page [0-9]`, `\([0-9]+z?\.[0-9]+\)`, `G\.[0-9]+`. Let the builder fill page numbers.

## T11 Hinglish grammar: plural, oblique, agreement (C, common)
- p35 "Doosre naksha", p10 "Is naksha ko", p259 "Rashi ke naksha mein".
- p65 "Do rashi ka jod", p42 "kuch rashi mein", p16 "in do kataav bindu ko".
- p293, 304, 350 "log se" (should be "logon se"): generated text.

Detect: `(doosre|is|us|ke|kis) naksha\b`; `naksha (ko|mein|se|par)`; `(do|dono|teen|kuch|kai|kitni|sab) (rashi|dasha|suchi|paddhati|bindu|sheher|kundli)\b`; `\blog (ko|se|ke|ka|ki|mein)\b`.

## T12 Spelling variants and look-alikes (C, very common: about 150 word groups, script)
- upaay/upay, yaani/yani, bimari/beemari, shehar/sheher, majboot/mazboot, grah/graha (314, 357, 384, 401, 420, 426), Shaniwar/Shanivaar.
- Look-alikes: char (moving) / chaar (4) / chaal; vahan (vehicle) / wahan (there). p178 writes "char sawaalon" for 4.

Detect: normalise each word (aa to a, ee to i, oo to u, w to v, drop h after b/d/g) and list groups with 2+ spellings. Keep one lexicon and make the build fail on others.

## T13 The book quoting itself (C, very common: 80 pages, script)
- p24 "Course ki salah, ganit ka tareeka": for simple arithmetic. p204 "Hamari salah: course ki salah."
- p200 "Is course ka pakka niyam". p187 "hamare astro engine se nikli hai".

Detect: `grep -niE "course (ki|ka|ke|do|mein)|is (course|book)|yeh (course|book)|astro engine"`. p2 and p509 define the phrase, so change them in the same step. Keep "Is course mein Vastu nahi hai" type lines: they are real limits.

## T14 "Abhi" and "aaj" without a date (B, medium)
- p179 "Rohan: abhi Ketu, phir Shukra": wrong after 30 December 2026.
- p188 "Abhi Shani Meen mein hai"; p191 quiz question depends on it. p185 "Aaj".

Detect: `grep -nE "\b(Abhi|Aaj)\b"` in ch 14, 15, 19, 22 and 38; most other "abhi" are harmless.

## T15 Tone and speaker (C, small)
- tum forms: "jaankari doge" (37), "Jaldi karoge" (57), "mehnat karo" (116).
- Scripts say "karta hoon", "bataunga" (258, 332, 356, 400, 428) though Sakshi is a woman; both forms only on 13 and 419.

Detect: `\b\w+(oge|ogi)\b|\b(karo|jaao|kaam do)\b` outside client quotes; `(karta|sakta|batata) hoon|unga\b`.

## T16 Quiz and test format (B, small)
- p388 "Bees sawaal" numbered 1-10 twice. p473-475 "(11 se 20)" restarts at 1.
- p357 "Raman 1, p.171 ka kaunsa rule laga?": tests the reference, not the skill.
- p473 answer 10 drops the "akela" from "akela Budh".

Detect: count question numbers against the title; grep book names inside quiz blocks.

## T17 Unclear, stray or repeated line (B/C, medium)
- p100 "8 lambi umar ka rishta"; p149 "dushman par halka"; p256 "woh grah sambhal bhi raha hai": who?
- 157-168: the same Kab kamzor text 12 times.

Detect: repeats by script (same sentence 3+ times). Unclear lines need a human reader: ask "yeh / woh kaun?" at each start of sentence.

## T18 Arithmetic slip (C, rare: only 2)
- p2: 510 pages at 6-8 a day is 2 to 3 months, not "teen se chaar mahine". p57: "25 saal" though Rohan is 30.
- Honest note: all chart arithmetic I checked is right.

## T19 Example without its chart (B, rare: 4)
- p258 Dev (chart comes on p270), p151 Riya, p204 Kavita and Tara; p33 uses Tara's chart without her name.

Detect: person name in an example with no `%kundli` for that person on the same or an earlier page.

---

# Part 2. Every finding

`page | type id | quote | problem | fix`

- 2 | T07 | "Har chapter ek page ki quick guide aur chhote sawaalon par khatam hoga." | No quick guide in ch 22, 34-41; no quiz in ch 22, 38, 40, 41 | "Level 1 se 5 ke chapter ..." or add them
- 2 | T07 | "Das mein se saat sahi hon to aage badhiye." | Chapter quizzes have 4 to 7 questions | "Do se zyada galat hon to..."
- 2 | T07 | "Har niyam ke neeche likha hoga ki woh kis purani kitaab se aaya hai." | Many rules carry only "Course ki salah" | "Jahan niyam kitaab se hai, wahan kitaab ka naam hoga"
- 2 | T13 | "wahan 'course ki salah' likha hoga" | Defines the self-citation; must go together with the tags | Delete the vaada; keep "Jahan kitaab ka naam nahi, wahan hamari tarkeeb hai" at most once
- 2 | T18 | "Rozana 6 se 8 page ... teen se chaar mahine" | 510/8 = 64 days, 510/6 = 85 days | "do se teen mahine"
- 10 | T11 | "Is naksha ko kundli" | Oblique | "Is nakshe ko"
- 11 | T10 | "har niyam ke neeche inka zikr aayega" with a list of books | Hora Ratnam, Deva Keralam (151), Jyotishsar (201), Phalit Rajendra (202), KP Reader, Saral Jyotish (188), Kalaprakasika (185) are not in it | Add "aur kitaabein: page 508"
- 12 | T12 | "upaay" (4, 12) vs "upay" (87 times) | Two spellings | "upay"
- 14 | T01 | sky diagram: the Shukra and Chandra labels overlap | Two labels cannot be read | Move one label
- 14 | T05 | "aap beech mein" | p43: "Surya ... beech mein hota hai aur baaki sab uske aas-paas ghoomte hain" | On p43 add "asal mein; kundli mein hum Prithvi se dekhte hain"
- 14 | T08 | diagram names Shani, Guru, Shukra, Mangal, Budh | The grah names are introduced only on p15 | Swap the pages or put Hindi/English names in the diagram
- 15 | T11 | "dono suchi" | Plural | "dono suchiyan" / "dono list"
- 16 | T11 | "In do kataav bindu ko", "Suraj aur chaand jab in bindu ke paas" | Oblique plural | "binduon ko", "binduon ke paas"
- 18 | T11 | "Baaki sab usi se ginti hoti hai" | Case marker missing | "Baaki sab ki ginti usi se hoti hai"
- 20 | T11 | "Dono paddhati", "kitni rashi hain" | Plural | "Dono paddhatiyan", "kitni rashiyan hain" (p18 says rashiyan)
- 23 | T02 | "Woh rashi ke number hote hain" | p21 has just drawn the same boxes with ghar numbers; from here on both kinds are used | One-line caption under every chart: "Number = rashi" or "Number = ghar"
- 24 | T13 | "Course ki salah, ganit ka tareeka" | Arithmetic needs no source | Delete
- 26 | T17 | half-empty pages (also 11, 14, 65, 485) | Minor | Layout
- 33 | T19 | exercise chart is Tara's (named on p152) | Not said, so the link is lost | Name it
- 34 | T13 | "course ki salah" for a drawing tip (also 35) | Self-citation | Delete
- 35 | T03 | "naksha" for kundli; also a body map on p66/p250 and mann ka naksha on p337 | One word for several pictures | "kundli" for the chart always; "naksha" only for the body map
- 35 | T11 | "Doosre naksha" | Plural/oblique | "Doosre nakshe"
- 35 | T17 | "Aage ka har niyam in do baaton par chalta hai" | Overclaim; dasha and gochar do not | "Aage ke zyada niyam"
- 37 | T15 | "jaankari doge" | tum form in an aap book | "denge"
- 38 | T14 | Umar: "30 saal" | Goes stale | "Janm 1996; December 2026 mein 30 saal"
- 42 | T03 | "Apna ghar: jis rashi ka woh maalik hai." | "ghar" was fixed as one of 12 khaane on p21. Now it is a rashi | "Apni rashi"
- 42 | T07 | "Aage har grah ke card mein yeh teen baatein milengi" (Apna ghar, Sabse khush, Sabse mushkil) | p58 Rahu and p59 Ketu show "Kaam, Dost, Hamesha saamne" instead | Add "Rahu aur Ketu ka apna ghar tay nahi hai, isliye..." on p42 and p58
- 42 | T11 | "kuch rashi mein aaraam milta hai" | Oblique plural | "kuch rashiyon mein"
- 43 | T03 | "Surya apne ghar mein ho" | Same | "apni rashi mein"
- 43-59 | T08 | every "Example: Rohan" uses ghar meanings | Ghar meanings are taught in ch 7 | One-line mini list of 12 ghar before p43
- 43 | T09 | "Kab kamzor: Guru saath ho ya Surya apne ghar mein ho to kamzori kaafi sambhal jati hai." | (a) here it says when the weakness is LESS, the opposite of the label; (b) p42 says kamzor = mushkil rashi, so a Surya in its own rashi can never be kamzor | "Kab sambhal jata hai: Guru saath ho ya Guru ki nazar ho"
- 44 | T08 | "Mangal Surya ka dost hai. Isliye Surya yahan aaraam se" | Dosti is taught on p60 | "(dosti ki table page 60 par)" or move the table before p43
- 45 | T06 | counting rule: 1 to 7 = badh raha, 8 or more = "ghat raha hai" | Next line: "Bilkul 1 ya 7 aaye to app mein dekhiye" | "2 se 6 = badh raha; 1 ya 7 = app"
- 45 | T12 | "yaani" (about 10) vs "yani" (about 28) | Two spellings | "yani"
- 46 | T12 | chaal (movement) / char (moving rashi) / chaar (4); vahan (vehicle) / wahan (there); meen / mein | Look-alikes a phone reader mixes up. p178 even writes "char sawaalon" for 4 | "gaadi" for vahan; "Char (chalne wali)" with capital and gloss; "chaar" for 4 always
- 47 | T03 | "Ghar 4 ghar aur maa ka hai" | ghar = khaana, then ghar = home | "Ghar 4 makaan aur maa ka hai"
- 49 | T08 | "Surya ka dost" reasoning for Mangal in Simha | Same | Same
- 49 | T15 | "kaam do" | Same | "dijiye"
- 51 | T17 | "ek vaada kam karna lekin use poora karna" | Meaning unclear | "Kam vaade karna, par jo karein use poora karna"
- 52 | T15 | "jaao" | Same | "jaiye"
- 53 | T03 | "ghar 7 mein, Dhanu rashi mein hai. Dhanu uska apna ghar hai" | Two meanings of ghar in two sentences | "Dhanu uski apni rashi hai"
- 55 | T03 | "Tula uska apna ghar hai. Ghar 5 kala" | Same | "Tula uski apni rashi hai"
- 56 | T05 | Shani's body parts vs p48 and p251 (nas, maanspeshi move between Budh, Mangal, Shani) | Student cannot learn one list | One body list
- 57 | T15 | "Jaldi karoge" | Same | "karenge"
- 57 | T18 | "25 saal ki umar mein sab kuch milne ki ummeed nahi" | Rohan is 30 (p38, p233) | "30 saal"
- 58 | T07 | Sharir cell: "Nashe se door rehna," darr | A body-part cell holds advice | Body parts in the cell; advice in Caution
- 58 | T07 | Rahu and Ketu pages have no "Agar chart mein" table and no Remedy | The other seven grah have both | Add, or say where they are (p416-417)
- 58 | T08 | "badhne wale gharon" | Upachay taught on p87 | "(page 87)"
- 60 | T04 | "dushman ki rashi mein ho to asahaj" | Later "Sabse asahaj" means neech | asahaj only for dushman rashi, "sabse mushkil (neech)" for the other
- 60 | T05 | "Apni team mein aaraam, doosri team mein thoda khinchav." | In the table just above, Mangal's enemy is only Budh; Shukra and Shani are "na dost na dushman". Guru-Shani also neutral | "Team sirf yaad rakhne ka shortcut hai; pakka jawab table se"
- 60 | T08 | "Chandra / Surya, Budh" as dost but "Budh / ... Dushman: Chandra" | One-sided friendship looks like a misprint; how to read the table is never said | Add: "Row wala grah doosre ko kaisa maanta hai. Dosti ek taraf ki bhi ho sakti hai." with this example
- 61 | T05 | "Naukri aur izzat / Surya / Shani, Budh" | Karak of kaam changes: p97 "Budh", p219 "Naukri, mehnat, dukh: Shani", p290 four grah, p382 "Shani, Surya" | One table: Naukri = Shani, Pad/izzat = Surya, Vyapaar = Budh, Salah = Guru. Repeat it unchanged
- 62 | T02 | "Surya / Izzat / 5 / 1 / 7" (Apna ghar / khush / mushkil) | Bare rashi numbers under a heading "Apna ghar" read as "ghar 5" | Write "Simha (5)" as p43 does
- 62 | T04 | Surya "Izzat", Rahu "Bhookh" | p482 ready reference: Surya "Raja", Rahu "Chaah" | One master list, printed from one file
- 62 | T15 | "yaad karo" | Same | "kijiye"
- 63 | T03 | "Har rashi kisi ek grah ka ghar hai" | Same | "Har rashi ka ek maalik grah hai"
- 64 | T11 | "dono sheher mein" | Oblique plural | "dono sheheron mein"
- 65 | T11 | "Do rashi ka jod" | Oblique plural | "Do rashiyon ka jod"
- 66 | T05 | Kark: "Chhaati" | p71 "Chhaati, dil", while p43 gives dil to Surya | One body list
- 66 | T17 | body map repeated on p250 | Same picture twice | Refer back
- 67 | T07 | "Har page par wahi hisse honge" (4 listed) | Pages 68-79 also have Kaam mein, Sharir etc. | List all parts
- 67 | T08 | "teen cheezein mazboot hon: Chandra," rashi aur uska swami | How a RASHI is mazboot/kamzor is never taught | Add one line
- 68-79 | T04 | "Sabse asahaj yahan" | p42-43 promised the name "Sabse mushkil"; p146 changes it again to "Neech" | One label everywhere: "Sabse mushkil (neech)"
- 68-79 | T13 | "course ka saaransh" on 12 pages | Self-citation | Keep only the Brihat Jataka part
- 80 | T12 | "dusron" | Elsewhere "doosron" | "doosron"
- 84 | T03 | "saathi grah" (also p51) used for a planet sitting together | Third meaning | "saath baitha grah"
- 85 | T04 | Mesh "Sabse pehle kadam", Kumbh "Bheed aur vichaar", Meen "Samundar" | p483: "Shuruaat", "Alag soch", "Daya". Almost all 12 differ | One master list
- 85 | T06 | Q6 answer: "Jab Chandra, rashi ya uska swami kamzor ho" | p67 says "Teeno kamzor hon" | Same wording
- 85 | T11 | "Aag tatva ki teen rashi" | Plural | "teen rashiyan"
- 86 | T01 | chart prints 0 in ghar 1, 1 in ghar 2 ... 11 in ghar 12, under "Yeh chart kaat kar deewar par laga lijiye." | Off by one. The student has just learnt (p23) that numbers in the khaane are rashi; there is no rashi 0. This is the chart he is told to cut out and keep. Source: ch/07.txt line 6, `lagna=0` | Draw it with ghar numbers 1-12 (or no numbers), and make the builder stop on lagna outside 1-12
- 86 | T02 | "Peela ghar aap khud hain." / "Hare ghar sabse shubh" | Next page peela = upachay ("Peela: upachay") | One fixed colour legend for the book
- 87 | T02 | group chart with numbers 1-12 = ghar | After p23 the student reads them as rashi | Caption "Yahan number = ghar"
- 87 | T02 | "Peela: upachay. Ghar 6 aur 10 bhi upachay hain." | Colour changes meaning in one page turn; 6 and 10 are upachay but not yellow | Fixed legend, two-colour or striped boxes
- 87 | T05 | "Paap grah 3, 6, 10 aur 11 mein achha kaam karte hain." | p122 adds ghar 8 and 12 for paap grah | Remove 8 and 12 from p122, or explain "virodh dabta hai, par grah kamzor"
- 87 | T07 | "Gharon ke chaar group" | p89 and p101 give ghar 2 the group "Aam ghar", never defined; p484 leaves ghar 2 blank | Add: "Ghar 2 kisi group mein nahi: aam ghar" and print it on p484
- 88-99 | T02 | "Client ke sawaal" box is red like "Mushkil taraf"; "Is ghar mein kya hai" is green like "Achhi taraf" | Looks as if client questions are bad things | Neutral colour for both boxes
- 88-99 | T08 | rules use nazar and swami ki taakat, e.g. p90 "shubh grah ho ya uski nazar ho" | Nazar is ch 10 | Signpost as p42 does
- 92 | T03 | "Ghar 5 mein Shukra apne ghar mein hai" | A beginner reads "Shukra owns ghar 5" | "apni rashi mein"
- 92 | T09 | "Kab kamzor: ... kabhi mana mat kijiye" | Advice | "Client se: ..."
- 93 | T12 | "bimari" vs "beemari" on 25 pages | Two spellings | "beemari"
- 94 | T03 | Guru "apne ghar" mein in ghar 7 | Same | "apni rashi mein"
- 95 | T09 | "Kab kamzor: Uttara Kalamrita 4.14 ke hisaab se Budh ghar 8 mein bhi sukh de sakta hai" | An exception that makes it better | "Kab achha: ..."
- 97 | T05 | "Karak grah: Budh" for ghar 10 | See above | "Surya, Shani, Budh, Guru" or a pointer
- 100 | T03 | "Karak Guru apne ghar mein mazboot hai" | Same | "apni rashi mein"
- 100 | T05 | Shaadi 7 with "2 parivar, 4 sukh, 8 lambi umar" | p382 "7, 2, 11" | One master sawaal-to-ghar table
- 100 | T05 | Paisa 2 with "11 kamai, 12 kharch, 9 kismat" | p217 "11, 5, 9" | Same
- 100 | T12 | "shehar" vs "sheher" | Two spellings | "sheher"
- 100 | T17 | "8 lambi umar ka rishta" | Long life, or a long relationship? | "8 rishta kitna lamba chalega"
- 101 | T04 | ghar one-word list | p484 and p65 use different words for the same ghar | One master list
- 107 | T08 | "Swami kamzor ho to phal chauthai, beech ka ho to aadha" | Weakness measured only in ch 11 | Signpost
- 107 | T09 | "Isliye ek hi line sunkar kabhi poora faisla mat dijiye" | Advice | "Dhyan"
- 108 | T17 | "Yeh aapka dost nahi, aap khud hain." | "Yeh" has only the page heading to point to; and p150-169 call the same lagna swami "saathi"/"madadgaar" | "Lagna ka swami aapka dost nahi, aap khud hain."
- 116 | T15 | "mehnat karo" | Same | "kijiye"
- 122 | T05 | "Ghar 6, 8 aur 12 mein ulta hota hai: paap grah wahan virodh aur kharch ko dabate hain" | p147, p153, p487 score 8 and 12 as minus | Same
- 134 | T04 | "nazar"; elsewhere "drishti" | Two names; both in the glossary with no "same thing" note at first use | "nazar (drishti)" once, then nazar
- 135 | T02 | nazar chart: "ghar ki jagah nahi, grah se ginti likhi hai" | The important warning is only in the small Srot line | Put it above the chart in normal text
- 135 | T08 | "Rahu aur Ketu ki alag nazar ... nahi ginenge" | p134 "Har grah apne se saatve ghar ko dekhta hai": does the 7th count for Rahu? Settled only on p439/487 | "Rahu, Ketu ki koi nazar nahi ginenge, saatvi bhi nahi"
- 138 | T06 | yuti more than 12 degrees apart is weak | p108 "Budh ke saath Guru bhi hai, isliye ishaara mazboot hai"; p136, p150, p196 use the 17-degree Budh-Guru pair at full strength | Add "17 degree door, isliye halka" in each
- 146 | T04 | "Uchch" / "Neech" | Never says loudly that this is the "Sabse khush / Sabse mushkil" of p42 | Teach both names together on p42 and use one form after that
- 147 | T05 | "Baaki gharon mein achhi jagah." | p153 and p487 give plus only for 1,4,7,10,5,9,2,11; ghar 3 for a shubh grah is unanswered | Say "ghar 3 mein shubh grah: 0"
- 149 | T06 | "3 ya zyada plus" (minus kam) = Mazboot and then Guru "Do plus, koi minus nahi ... Mazboot" | The very first worked example breaks the rule | Write the shortcut as a rule: "Uchch/swarashi + koi minus nahi = Mazboot"
- 149 | T06 | Guru row: Shani ki nazar scored 0 | p150 Budh, same ghar, same Shani: minus | Same nazar, same mark
- 149 | T17 | "dushman par halka" | Can be read two ways | "Budh Guru ka dushman hai, isliye asar halka"
- 150 | T02 | Disha column "+4" | Reads as plus four; it means "plus, ghar 4" | "+ (ghar 4)"
- 150 | T03 | "Guru (salah, saathi)" | Helper or spouse? | "jeevan saathi"
- 150 | T06 | Surya: 2 plus, 1 minus = "Beech se achha"; p152 Tara Shukra: 2 plus, 1 minus = "Mazboot" | Same score, two answers (the swarashi reason is not said there) | Compute the result from one formula
- 150 | T06 | Chandra: 3 plus (rashi, ghar, disha), minus = "Beech ka" | By p149 "3 ya zyada plus, minus kam" = Mazboot | Same
- 150 | T06 | "Beech se achha" | A fourth result that is not in the p149 scale; explained only in the Srot line | Add the row on p149
- 150 | T06 | Surya: minus for Mangal ki nazar | Mangal is Surya's dost; p148 says a dost paap grah is light | 0, or say why
- 150 | T06 | Shani row lists Ketu and Mangal, not the nazar of Chandra from ghar 4 | Rohan's Chandra is ghatta hua (paap by p42), and p235 lists it as looking at ghar 10 | Add it
- 151 | T08 | "paap grah se ghira ho" | "ghira" never explained | "dono taraf ke ghar mein paap grah"
- 151 | T19 | Riya used as example with no chart | Student cannot check | Print a small chart or list
- 152 | T06 | "Har ek par chhah jaanch" | The answer for Budh skips saath/nazar | Show all six
- 154 | T05 | "Lagna, ghar 5 aur ghar 9 ke swami madadgaar hote hain." | The next pages mark the lagna swami "Beech ka" (Mesh 157, Mithun 159, Tula 163, Vrishchik 164, Dhanu 165, Makar 166, Meen 168) or "Parakhne wala" (Vrishabh 158): 8 of 12 | Either put lagna swami in the madadgaar column always, or add the exception to the rule itself
- 154 | T09 | "Kab kamzor: Ghar 8 ka swami saath mein trikon ka bhi swami ho to achha phal deta hai." | Opposite of the label | "Kab badal jata hai"
- 155 | T05 | "Baaki chhah lagna mein ... do grah milkar yeh kaam karte hain" | p157 and p159 print "Yogkarak: Koi ek nahi" and give no pair; p163 gives one | Give the pair on all of them
- 156 | T02 | hara/laal/beige boxes in the lagna charts | hara was trikon and laal dusthan on p87; here they mean madadgaar/parakhne wala. Beige "beech ka" is not in the legend | Add beige to the legend; use new colours for this job
- 156 | T10 | "Page 1 se 12 mein se wahi page kholiye" | The pages are 157-168 | "Page 157 se 168"
- 157-168 | T03 | "aapke saathi hain" in the lagna pages | saathi was taught as spouse (ghar 7) | "madadgaar hain"
- 157-168 | T17 | the same "Kab kamzor" text on all 12 lagna pages | Student stops reading the slot | Say it once on p156
- 158 | T05 | Vrishabh, Surya (4): "Madadgaar" | No rule on p154 covers a grah that owns only ghar 4, 7 or 10 | Add the kendra swami rule to p154
- 159 | T05 | Mithun, Shani (8, 9): "Beech ka" | p154: ghar 8 swami who is also trikon swami "achha phal deta hai" | Say why, or change the column
- 163 | T05 | Tula page adds a yogkarak pair | p486 omits it | Same table on both
- 167 | T05 | Kumbh, Budh (5, 8): "Beech ka", but p161 Simha, Guru (5, 8): "Madadgaar" | Same pair of ghar, two answers | One answer for one pair; make the table from code
- 169 | T03 | "Shukra ... Sabse achha saathi" / "Guru ... Saathi aur kaam ka ghar" | saathi = helper in one row and spouse in the next | "madadgaar" for the helper, "jeevan saathi" for the spouse
- 169 | T05 | "Lagna ka swami: hamesha apna aadmi" | Comes after 12 pages that said otherwise; talks only of "parakhne wala", not of "beech ka" | Move before p157 and cover both cases
- 178 | T04 | dasha strip Ke, Su, Ch, Ma | p25 and p485 teach "Mo" for Chandra. "Ch" is new | "Mo" in the strip or explain
- 178 | T11 | "do dasha" | Plural | "do dashayein"
- 179 | T14 | "Rohan: abhi Ketu, phir Shukra" | Wrong after 30 December 2026, i.e. 8 days after this PDF | "22 December 2026 ko: Ketu"
- 180 | T05 | Guru: "Mithun lagna ke liye parakhne wala" | p181 for the same Guru: "Dono achhe." | "Shukra achha, Guru mazboot par imtihaan lene wala"
- 181 | T05 | "Mahadasha Guru, mazboot. Dono achhe." | See above | Same
- 181 | T08 | "ek doosre se 6 ya 8 ghar door" | No counting example; from which grah? | Add one worked count
- 185 | T14 | "Aaj ... Shani: Meen" | Goes stale | Print the date
- 186 | T08 | "jab doosre grah uske saamne ki jagah mein hon" | No list of which places stop which. The student cannot do it | Give the list or drop the rule
- 186 | T10 | "agle page par iska naam aur sach" | Sade Sati is on p188, two pages on | "Do page baad" or a real page number from code
- 187 | T13 | "Yeh table hamare astro engine se nikli hai" (also 188, 498) | Student does not know or need this | "Tareekhein Lahiri ayanamsha se"
- 187 | T14 | "Abhi se 3 June 2027" (also 498) | Goes stale | "22 December 2026 se 3 June 2027"
- 187 | T17 | table repeated on p498 | Harmless in a reference chapter, but both must be updated together | One source
- 188 | T02 | small chart, numbers = ghar counted from Chandra | Third meaning of the number, not labelled on the picture | Caption
- 188 | T14 | "Abhi Shani Meen mein hai" | Goes stale | "2025 se 2027 tak"
- 191 | T14 | quiz Q1 "Abhi (Shani Meen)" | The answer becomes wrong | Fix the date in the question
- 192 | T07 | "Roz milne wale 12 pattern pehchan lenge" | Chapter teaches 12 numbered + Raja, Dhan, Vipreet = 15 | "15 pattern"
- 197 | T04 | "Ulta raja yog" as title, "vipreet" in the last line, "Vipreet" later | The student searches for a name he saw once | Title: "Vipreet (ulta) raja yog"
- 197 | T05 | "Dhan yog bana." | p235 calls the same yog in the same chart "dhan yog aadha" | One verdict
- 197 | T06 | rule wants swami "mazboot hokar"; Chandra and Shani are both "Beech ka" (p150) | p192 says "lagbhag nahi"; then the example accepts lagbhag | "Pattern bana, par grah beech ke hain: aadha"
- 199 | T07 | quick guide list drops Shubhakartari (no. 7) | Announced list and summary list differ | Generate the summary from the chapter list
- 200 | T13 | "Is course ka pakka niyam" | Self-citation | "Pakka niyam"
- 201 | T02 | small chart, numbers = ghar | Same | Caption
- 201 | T09 | "Kuch kitaabein ghar 2 bhi jodti hain" | A note | "Note"
- 203 | T12 | "Mangalwar"; "Shanivaar" (56) vs "Shaniwar" (14 pages); "Mangalvaar" (5 pages) | -vaar and -war mixed | "-vaar" for all seven days
- 204 | T09 | "Phir seedha mazboot grah aur dasha par jaiye" | An instruction | "Ab kya karein"
- 204 | T13 | "Hamari salah: course ki salah." | Empty line | Delete
- 204 | T19 | Kavita and Tara used without chart | Same | Same
- 205-215 | T04 | chapter title "Divisional chart", text "zoom chart", also "varg" | Three names | "zoom chart (D9, D10)" everywhere
- 210 | T17 | rule repeated on p295 with a different "Kab kamzor" | Which one is right? | Same text
- 217 | T05 | "Shaadi, saajhedaari / 7 / 2, 4, 8" | p382 "7, 2, 11" | Same
- 217 | T05 | "Bachche, pyaar / 5 / 7, 9" | p100 "9, 2", p382 "5, 9" | Same
- 218 | T04 | "malik" (also p224); elsewhere maalik; also swami | Three forms of one thing | swami everywhere, "swami (maalik)" at first use
- 218 | T10 | "(15.5)" | A code without the book's name | "Phaladeepika 15.5"
- 219 | T05 | "Naukri, mehnat, dukh / Shani" | See above | Same
- 219 | T06 | "isliye course do ko 'haan' maanta hai" | Rule in the same box says "teeno" | "Do milein to haan, teeno milein to pakka haan"
- 219 | T09 | "Kitaab 'teeno' kehti hai ... course do ko haan maanta hai" | A note on method | "Note"
- 219 | T13 | "course do ko 'haan' maanta hai" | Self-citation | "do milein to haan maaniye"
- 221 | T06 | vote 3: gochar row says "Badlaav, zimmedari" and the vote is still Haan | The row is neither haan nor nahi | Give each row haan/nahi
- 227 | T11 | "apna kaam log ko dikhana" | Oblique plural | "logon ko"
- 233 | T07 | "Har vishay par teen vote likhenge" | Vishay 1, 7, 8 have none and vishay 2 has no total. The model reading does not follow its own method | Fill the votes or say which vishay do not need them
- 234 | T03 | "Sabse bada saathi: Shukra" | Same | "Sabse bada madadgaar"
- 234 | T05 | Budh "Lagna swami" in the Madadgaar / Beech / Parakhne column | p159 says Budh is "Beech ka" for Mithun | "Lagna swami (madadgaar)" on both pages
- 234 | T07 | "Mithun ke liye" column: Rahu "Naya, bechain", Ketu "Alag soch" | The other rows give madadgaar/parakhne wala | "-- (ghar aur saath wale grah se dekhiye)"
- 235 | T05 | "kaam aur kismat ka jod (Budh, Guru)" | Kismat = ghar 9 (Shani). Budh owns 1, 4; Guru 7, 10 | "lagna aur kaam ka jod"
- 238 | T08 | "upay (chhota kaam ya aadat...)" | Defined inside a quote on p238; used since p4 and in Remedy boxes from p44 | Define at p44
- 249 | T02 | small chart, numbers = ghar | Same | Caption
- 251 | T13 | "Aadat: course ki salah" (also 257, 265, 343, 349, 401, 416-417) | Self-citation inside an external one | Keep the external half only
- 252 | T09 | "Swami kis rashi mein hai, yeh samay thoda galat ho tab bhi nahi badalta" | Reader cannot tell what is weak here | Rewrite
- 253 | T09 | "Isliye Shani ya Mangal lagna swami ho to darna nahi" | Reassurance | "Dhyan"
- 256 | T17 | "woh grah sambhal bhi raha hai" | "Woh" could be any of three | Name the grah
- 258 | T15 | "dua karta hoon" (also 332, 356, 396, 400, 428, 481: bataunga, dunga, sakta hoon) | Scripts are male only; the brand voice is Sakshi. p13 gives both, p419 says "change it" only at the end | "karta/karti hoon" or a note at the first script
- 258 | T19 | Dev quiz gives placements in words, no chart | Dev's chart first appears on p270 | Print the chart
- 259 | T11 | "Rashi ke naksha mein" | Oblique | "nakshe mein"
- 263 | T10 | "(7z.28)" | Looks like a typing error | Name the book
- 266 | T08 | "Ghar 7 ke swami ki rashi se 1, 5 ya 9" | Janm rashi or gochar rashi? | "janm chart mein ghar 7 ka swami jis rashi mein hai"
- 290 | T02 | "Ghar 6 (laal)", "Ghar 7 (hara)", "Ghar 2, 11 (peela)" | hara here = business, not trikon | Fixed legend
- 290 | T05 | "Ghar 10 ke chaar karak hain: Guru, Surya, Budh, Shani." | See above | Good version; copy this one back to 61, 97, 219, 382
- 290 | T09 | "Kab kamzor: Raman ne 50 chart dekhe, sirf lagbhag 15 mein akela ghar 10 kaafi tha." | Evidence | "Saboot"
- 293 | T11 | table cell "saathi, log se" judi (also 304, 350) | Generated text without the oblique form | "logon se"; store both forms in the data file
- 293 | T17 | "Poora dhyan isi ghar par" boilerplate (also 304, 350, 362) | Generated sentence repeated | Write one real line for each chart
- 302 | T05 | "Karz kab utrega?" "Ghar 6, 12" | p382 "6, 11", p100 "11, 2" | Same
- 302 | T07 | "aap teen nal" ... "aane wala, bachne wala, aur behne wala" | p303: one nal, one balti, one chhed | "ek nal, ek balti, ek chhed"
- 305-306 | T09 | rules 6, 7, 10: notes and advice in the slot | Same | "Dhyan"
- 305 | T10 | "(22.11)" | Same | Name the book
- 314 | T12 | "graha kharab hai" (also 357, 384, 401, 420, 426: graha) | The book writes "grah" everywhere else | "grah"
- 315 | T02 | "Ghar 7 (neela)", "Ghar 4 (hara)" | Both are kendra but have two colours | Fixed legend
- 337 | T09 | "Kab kamzor: ... Isme koi apvaad nahi" | Label contradicts its own text | Remove the label
- 338-339 | T09 | rules 4, 5, 8: same | Same | "Dhyan"
- 338 | T12 | "majboot" | Typing error | "mazboot"
- 341 | T10 | "Aakhri do mein se kisi ka jawab 'haan' ho ... 14416" | SAFETY. The last two questions are "Kisne kaha...? Usne paise maange?" and self-harm. The one about hearing voices is no. 3 (the same sentence then adds "ya awaazein") | "Khud ko nuksaan wale sawaal ka jawab haan ho, ya awaazein sunai deti hon..."
- 348 | T02 | "Ghar 2, 11 (peela)", "Ghar 9 (neela)", "Ghar 12 (laal)" | neela was kendra; ghar 9 is trikon | Fixed legend
- 348 | T08 | "ghar 4 se chhatha" (also 315, 326) | Counting a ghar from another ghar is used but not taught as a skill | Half page with one example before ch 24
- 352 | T08 | "neech ya peedit" (also 329, 364, 374, 375) | Peedit never explained, not in the glossary | "dabaav mein (paap grah saath ya dekh raha)"
- 354 | T04 | "Guru mitra rashi mein" | The book says dost everywhere else; mitra appears only 3 times | "dost ki rashi"
- 355 | T11 | "Om ke Chandra Dhanu mein hain" | Number: other pages say "Rohan ka Chandra ... hai" | "Om ka Chandra Dhanu mein hai"
- 357 | T16 | "Raman 1, p.171 ka kaunsa rule laga?" | Asks for a citation, not a skill | Ask which rule in words
- 361 | T10 | "G.52" (also p363) | Internal code | Remove or name
- 364 | T09 | "Mobile sabse bada dushman"; "Ek din pehle padhna is bachche ke liye nahi" | Advice | "Tip"
- 364 | T12 | "Ghat ta Chandra" | Broken word | "Ghatta Chandra"
- 366 | T04 | "Vrishabh (mitra ki rashi)" | Same | "dost ki rashi"
- 382 | T05 | "Naukri kab? / Shani, Surya", "Promotion? / Surya" | See above | Same
- 382 | T05 | "Shaadi kab? / 7, 2, 11" | 11 never taught as a shaadi ghar on p100/217 | Same
- 383 | T05 | Saas / sasural "8, 10, 4" | p217 Sasural "8", p388 and p475 saas = 10 | Same
- 387 | T04 | "Guru mitra ki rashi" | Same | "dost ki rashi"
- 388 | T16 | "Bees sawaal" but numbered 1-10 twice | Answers cannot be matched | 1-20
- 388 | T16 | "Vishay ka pehla vote?" | Too short to understand | "Kisi vishay ka pehla vote kahan se aata hai?"
- 389 | T07 | "Is level ke baad aap:" + "Client form aur 45 minute ka flow" | Sentence does not finish; other levels use verbs | "... bana payenge"
- 407 | T12 | "kyonki" | Elsewhere "kyunki" (23) | "kyunki"
- 407 | T13 | "Is course ka order" | Self-citation | "Order"
- 425 | T12 | "Buddhvaar" | Budhvaar | "Budhvaar"
- 434 | T07 | "Is level ke baad aap:" + "5 practice kundli, poore jawab ke saath" | Same | "... khud padh payenge"
- 438 | T08 | answer table: Rahu, "rashi swami", Shani jaisa phal | Rule used in the practice answers (also 445, 452, 459, 466) but never taught; p84 says read by ghar and saath wala grah | Teach on p84
- 472 | T07 | "Jawab har page ke neeche hain" | Hissa B answers are on p476, Hissa C on p478 | Say where
- 473 | T12 | "poorab" | Elsewhere "purab" | "purab"
- 473 | T16 | Q10 answer: shubh grah includes "Budh" | p42 said "akela Budh" | "akela Budh"
- 473-475 | T16 | heading "(11 se 20)" but list restarts at 1 | Same | Continue numbering
- 482 | T04 | "Surya / Raja", "Rahu / Chaah" | See above | Same
- 482 | T05 | "Dost team: Surya, Chandra, Mangal, Guru. Doosri team: Budh, Shukra, Shani." | Repeats the shortcut without the exceptions | Point to the table
- 486 | T05 | "Lagna ka swami hamesha apna aadmi" | The table on the same page lists it elsewhere | Same fix
- 488 | T04 | dasha strip "Ch" | Same | Same
- 501 | T07 | yog reference drops still more patterns | Same | Same
- 505-507 | T08 | "Har shabd jo aapne seekha" | Not in the glossary: vargottama (11 pages), manglik (8), madadgaar (29), parakhne wala (23), sthir (13), tatva (19), Lahiri, Vimshottari, parivartan, vipreet, Kemadruma, Amala, Shubhakartari, Hamsa group, Sunapha/Anapha/Durudhara, gan, peedit | Add
- 509 | T13 | definition of the phrase | Must go with the tags | Delete

**"Kab kamzor" lines to look at** (script list, source file and line, 51 candidates; a few are fine):

- ch/07.txt: line 42, 64, 97
- ch/08.txt: line 20
- ch/09.txt: line 11
- ch/11.txt: line 32, 47
- ch/14.txt: line 6
- ch/15.txt: line 7, 23
- ch/17.txt: line 11, 39
- ch/18.txt: line 18, 48
- ch/19.txt: line 37, 55
- ch/20.txt: line 18
- ch/23.txt: line 40
- ch/24.txt: line 9, 82, 86, 92, 103
- ch/25.txt: line 9, 35, 36, 41, 43
- ch/26.txt: line 10, 71, 77
- ch/27.txt: line 39, 42, 45, 46
- ch/28.txt: line 9, 55
- ch/29.txt: line 37, 38, 43, 44
- ch/30.txt: line 23, 29, 31, 32, 38
- ch/31.txt: line 9
- ch/32.txt: line 9, 55, 56
- ch/40.txt: line 119

---

# Part 3. The 10 worst things

1. **p86**: the chart the student is told to cut out and put on the wall is numbered 0 to 11.
2. **p154 against 157-168**: the rule says lagna swami is madadgaar; 8 of 12 tables say otherwise. Whoever learns the rule gets 8 lagna wrong.
3. **p149-150**: the strength score card does not follow its own scale, starting with the first example. The student cannot copy the method.
4. **61, 97, 219, 290, 382**: the karak of kaam is different on each page. Kaam is one of the most asked client questions.
5. **100, 217, 302, 382-383**: sawaal to ghar tables disagree for Shaadi, Paisa, Bachche, Karz and Sasural.
6. **42, 53, 55, 62, 63, 92, 94, 100**: "apna ghar" means a rashi. This breaks the most basic idea of the book (ghar is not rashi); p62 even prints bare numbers.
7. **p341**: the self-harm safety line points to "aakhri do" questions, and one of those is only about who asked for money. Small fix, but do it first.
8. **42 / 60 / 68-79 / 146**: Sabse mushkil, asahaj and neech: one idea with three names, and one of the names also has another meaning.
9. **87, 122, 147, 153, 487**: is a paap grah in ghar 8 or 12 good or bad? The book says both.
10. **"Kab kamzor"**: about 50 of 204 boxes hold advice, notes or the opposite of the label, so the student stops trusting the slot.

Just outside the ten: promises not kept (12 pattern, quick guide, Rahu-Ketu cards), and rules nobody can apply because the skill is missing (p186, p326, p438).
