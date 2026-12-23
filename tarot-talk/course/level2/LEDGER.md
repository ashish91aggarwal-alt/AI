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
| English left over (Hinglish) | "Question", "Yes", "No", "None" and "Living practice" stood in Hinglish tables. | They are question, haan, nahi, koi nahi and aaj ke astrologers ki practice. | Tables come from `hi/facts.js`. |
| Numbers (Hinglish) | Numbers, planets, signs and months could change in translation. | Every line was compared with its English line by script. No wrong value was found. | Run the comparison again after an edit. |
| Length | One book had become too long for the new topics. | The course is now two volumes with 50 chapters. The chapter numbers run through both. | `volumes.py` splits the text and adds the volume to every cross reference. |
| Word list (Hinglish) | Older words such as sawaal, jawab, madad, aadat and kismat stood in 297 places. | They are question, answer, help, habit and luck now. | `kit/style-hi.json` stops the build. |
| Practice answers | Hand-written answers could differ from the engine. | Most sheets are made from the engine data together with their answers. Special lagnas, Gulika, the panchang, arudhas and Ithasala were also calculated again by hand for some lines. | `practice-drills.js` makes the sheet and its answer from the same number. |
| Practice sheet | The sheet about a debilitated planet used other rules than chapter 26. | It uses the ways of recovery of chapter 26. | Read both side by side after an edit. |
| Layout (practice) | Calendars were wider than the page, and wide yoga tables could not be read. | Columns have fixed widths, and six small charts replace one table. | Every page was looked at. |
| Two spellings (Hinglish) | Mangal dosh and Mangal dosha both stood in the new books. | Mangal dosha is used, as in the volumes. | The words of each new book are compared with the words of the volumes. |
| Numbers (Hinglish) | Numbers could change in the practice book and the quick notes. | Every line was compared with its English line by script. No wrong value was found. | Run the comparison again after an edit. |
| Condition lists | Some conditions pointed to the line above ("has them", "from it", "in those houses") and could not be understood alone in the practice book. | They now name the house, the point or the number in full, in both languages. | Every condition is read alone once. |
| Condition lists | Verse numbers and book names were missing or wrong in some new lines. | They were compared with the rule files of the engine and corrected. | The build stops at a line without a source or points. |
| Condition lists (Hinglish) | Numbers, planets and signs could change in translation. | All lines were compared with English by script. No wrong value was found. | `conditions/place.py` needs the same number of lines in both languages. |
| Quick notes, all chapters | The notes had only the top conditions. Common mistakes and points to remember were missing in the course too. | Every chapter of the course and of the notes now has five parts in one order. | The notes take all of it from the main book with `%guide`, so the two cannot differ. |
| Chapters 5, 12, 14, 15, 16, 18, 21, 25, 27 | Conditions that need two things together stood in the normal lists. | They moved to a list "Special combinations". | Edit `conditions/more-*.txt` (mistakes, points) and `conditions/weigh-*.txt` (combined results). |
| Quick notes, all chapters | The small note beside a condition was printed in the volumes only. | The quick notes now print it with the label "Note". A script compared every line. |
| Chapter 3, planetary war | The note said that Venus always wins, right after "the northern planet wins". | It now says that this verse adds it and that other writers use only the northern position. |
| Hinglish condition sentences | "ka lord ki dasha" was wrong grammar. | It is now "ke lord ki dasha" in Volume 2, the quick notes and the practice book. |
| Remedies | The course explained remedies, but a student could add any remedy of their own. | There is one fixed set of 101 numbered remedies in Chapters 43 and 44. The guide prints the whole set. | Every remedy is a `!rem` line, and a client can only get a remedy with a number. |
| Clients | The course had full readings, but no complete consultation. | Chapters 49 to 57 have nine clients, from the birth time to the remedy. | `%client` needs all nine parts in the fixed order. |
| Volume 3 | Volume 2 had become too long. | Remedies, readings and clients are Volume 3, Chapters 43 to 61. The final test is Chapter 59 now. | `volumes.py` holds the last chapter of each volume. |
| Client dates | Some shared transit dates were one day late, because the sky was checked at noon. | They use the day of the sign change itself, for example 26 November 2027 and 23 February 2028. | `consult/sky.py` checks the end of each day. |
| Client text | Jupiter was described as already in Cancer. It is in Leo until 25 January 2027. | The text of six clients was corrected. | Compare the text with the gochar table above it. |
| Client names | One client had the same name as a client of the basic course. | She is Neeru now. | Compare names with the contents list of the basic course. |
| Hinglish clients | Numbers could change in translation. | A script compared every line with English. | Run the comparison again after an edit. |

## Engine faults found
- `engine/rare_more.py`, `tajika_balas`: exaltation strength is counted from the start of the sign and not from the exact degree. This is not changed yet. The course uses the exact degree.
- Yoni points: five animal pairs got 2 where the common table gives 3. This is corrected in the engine now, and the course always used the common table.

## Not checked
Verses come from the engine's rule files. They were not compared again with printed books.
