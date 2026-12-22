# Mistake ledger: Level 2 course

| Kind | What was wrong | What was done | How it stays right |
|---|---|---|---|
| Number | Meera's birth nakshatra was written as Shatabhisha. | It is Dhanishta, number 23. | Tables are printed from the engine, not typed. |
| Number | The year lord of one practice person differed by method. | The course uses the exact exaltation degree (Tajika Neelakanthi 1.62). | Engine fault noted below. |
| Verse | "Hora Ratnam 8zo to 8zr" was a file label, not a verse. | It is now "Hora Ratnam, chapter 8". | Unsure verses are cited by chapter only. |
| Term order | Words stood in goal lists before their explanation. | Goals now use plain words. | `make.js` checks every term. |
| Fragment | Table cells held half sentences. | They were rewritten as sentences. | `make.js` checks cells of four words or more. |
| Numbering | The final test restarted at 1 in each part. | Questions run from 1 to 50 like the answers. | Numbers are written in the table. |
| Layout | Headings stood alone at the foot of a page. | Page breaks were added. | Every page was looked at. |
| Wording | A few lines used pictures in words ("full room with a thin floor"). | They say the fact directly. | Read once as a student. |
| Spelling (Hinglish) | The same word was spelled two ways: poochta and poochhta, rukaavat and rukawat, jeet-ta and jeetta, mehengi and mehngi. | One spelling is used everywhere. | Search for these pairs before a build. |
| Pure Hindi (Hinglish) | Words such as bhavishyavani, raksha, ekatra, pavitra, kismat and majboot stood in a few lines. | They are now prediction, protect, focused, holy, luck and strong. | `style-hi.json` and a word search. |
| English left over (Hinglish) | "Question", "Yes", "No", "None" and "Living practice" stood in Hinglish tables. | They are Sawaal, haan, nahi, koi nahi and aaj ke astrologers ki practice. | Tables come from `hi/facts.js`. |
| Numbers (Hinglish) | Numbers, planets, signs and months could change in translation. | Every line was compared with its English line by script. No wrong value was found. | Run the comparison again after an edit. |

## Engine faults found, not changed
- `engine/rare_more.py`, `tajika_balas`: exaltation strength is counted from the start of the sign and not from the exact degree.
- Yoni points: five animal pairs get 2 where the common table gives 3. The course uses the common table.

## Not checked
Verses come from the engine's rule files. They were not compared again with printed books.
