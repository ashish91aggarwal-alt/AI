// Chapter 7 starts from this data: the compound numbers. node src/compounds.js writes en/07.txt
// [number, page, tone and points, meaning, group]. Cheiro prints 10 to 32, 37, 43 and 51; the others repeat an earlier number. Hard words of the book are softened.
const C=[[10,79,"+2","It is the wheel of fortune. A name becomes known, and the person's own wish decides whether for good or for bad."],
[11,79,"-2","It asks for care with hidden opposition. The person checks promises twice and avoids secret plans."],
[12,79,"-2","It shows a person who gives too much for the plans of others. Clear limits are needed."],
[13,80,"~2","It is a number of change. Old plans end and new ones begin, and power must be used kindly."],
[14,80,"~2","It is a number of movement, money and meeting people. It is good for trade, and risks taken on the word of others need care."],
[15,80,"+2","It gives charm, good speech, music and art. It is good for receiving help and money."],
[16,81,"-2","It asks the person to plan early and to keep a second plan ready."],
[17,81,"+2","It is the star of peace and love. The person rises above trouble, and the name is remembered."],
[18,81,"-2","It warns about quarrels over money or property, even in the family. Written agreements help."],
[19,82,"+2","It is the number of the Sun. It promises happiness, success and respect."],
[20,82,"~2","It is a call to a new purpose. Worldly results come late, and patience is needed."],
[21,82,"+2","It is the crown. Success and honour come after long effort."],
[22,82,"-2","It shows a good person who trusts too easily and wakes up late. A second opinion helps."],
[23,82,"+2","It is the royal star. Help comes from people in high places, and plans succeed."],
[24,83,"+2","It gives the help of people with position, and gain through love and friendship."],
[25,83,"+2","It gives strength through experience. Success comes after early tests, because the person observes well."],
[26,83,"-2","It asks for care with partners, loans and the advice of others. Read every paper before you sign."],
[27,83,"+2","It is the sceptre. The person's own ideas and courage bring good results and authority."],
[28,83,"-2","It shows great promise that needs protection. Save early and trust slowly, above all in business."],
[29,83,"-2","It shows uncertain promises and unreliable friends. Decisions should wait for clear facts."],
[30,83,"~2","It is a number of thought. The mind is strong, and money matters may be left aside by choice."],
[31,84,"~2","It is a number of thought and distance. The person works well alone and may feel lonely."],
[32,84,"+2","It is a number of many people working together. It is fortunate when the person keeps to their own judgement."],
[37,84,"+2","It is good for friendship, love and every kind of partnership."],
[43,84,"-2","It shows upset plans and arguments. Another spelling is the easier choice."],
[51,85,"~2","It gives sudden progress and the nature of a fighter. It also makes rivals, so care is needed."]];
const AL={33:24,34:25,35:26,36:27,38:29,39:30,40:31,41:32,42:24,44:26,45:27,46:37,47:29,48:30,49:31,50:32,52:43};
const one=n=>n>9?one([...String(n)].reduce((a,b)=>a+ +b,0)):n;
const cond=a=>a.map(([n,p,t,m])=>`!if The compound number is ${n} :: ${m} ^ Cheiro, Book of Numbers, page ${p} =${t}`);
const o=`@ch 7 | Compound numbers | The total before the last step has its own picture, and it shows what stands behind a name.
@can find the compound number of a name; say whether it is easy, mixed or needs care; compare two spellings with the same single digit
>> Two names can both end in 6, and still they do not feel the same. One came from 15 and the other one from 24. This number before the last step is the compound number.
The **compound number** shows the hidden influence. The single digit shows how the person appears to others.
!rule Cheiro, Book of Numbers, page 78 :: The single number shows how a person appears in the eyes of others. The compound number shows the influences behind the person.
### Which compound numbers lead to which digit
%data compounds
### Three groups
| Easy to use | Mixed | Needs care |
| 10, 15, 17, 19, 21, 23, 24, 25, 27, 32, 37 | 13, 14, 20, 30, 31, 51 | 11, 12, 16, 18, 22, 26, 28, 29, 43 |
Numbers above 32 mostly repeat an earlier number.
%data alias
===
### Compound numbers from 10 to 21
%list comp1 | Compound numbers 10 to 21
${cond(C.slice(0,12)).join("\n")}
### Compound numbers from 22 to 51
%list comp2 | Compound numbers 22 to 51
${cond(C.slice(12)).join("\n")}
### Compound numbers above 52
!rule Modern practice :: Cheiro stops at 52, the number of weeks in a year. For a bigger total, add the digits once and read the new number. For 56 you add 5 and 6 and read 11.
!tip Totals above 52 appear in names with one very long word. In a name of several words you add single digits, so the total stays small.
### Special combinations
!combo The single digit suits the Mulank, and the compound number is easy to use :: This is the best result that a spelling can give. ^ Cheiro, Book of Numbers, page 88 =+4
!combo The single digit suits the Mulank, but the compound number needs care :: The name fits the person, and one habit from the list should go with it. ^ Modern practice =~4
!combo The person has Mulank 4 or 8, and the name also gives 4 or 8 :: The serious side is doubled. A small change to 1, 3, 5 or 6 is a good idea when the name is still open. ^ Cheiro, Book of Numbers, page 88 =-4
!combo The short name and the full name both have an easy compound number :: The person is supported at home and at work. ^ Modern practice =+4
===
### A worked comparison: two spellings
Devika Nair is a designer. She was born on 21 July 1989, so her Mulank is 3 and her Bhagyank is 1. She asks whether the letter R of her father's name should stand in the middle.
%data nw_DEVIKA_NAIR
%data nw_DEVIKA_R_NAIR
The present name gives 10, the wheel of fortune, and the digit 1. The longer name gives 12 and the digit 3. The 3 is the same as her Mulank, but 12 needs care. The 1 is the same as her Bhagyank, and 10 is easy to use.
%reading list=comp1 rows=1
Both spellings are good in one place. The present name has the better compound number, it costs nothing, and everybody knows it. She keeps it.
!together The single digit suits, and the compound number is easy :: The support is much bigger. Keep the name and stop calculating. ^ Modern practice
!together The single digit does not suit, and the compound number needs care :: The pressure is much bigger. If the name is still open, choose another one. If the name is old and loved, keep it. ^ Modern practice
!together The single digit suits, but the compound number needs care :: Both are close. Look at the second list of the name, which means the sound and the meaning. ^ Modern practice
!mistake "The name gives 16, so something terrible will happen." :: The number 16 only asks for planning. Say it as advice, never as a threat.
!mistake Adding all letters of a long name in one line. :: Bring every word to one digit first, and then add the digits.
!point The single digit is what others see, and the compound number is what stands behind it.
!point Easy numbers are 10, 15, 17, 19, 21, 23, 24, 25, 27, 32 and 37.
!point A number that needs care gives an advice, and it never gives a fear.
?? A name gives 24 and another name gives 33. Is there a difference? :: No. The number 33 has the same meaning as 24.
?? Which picture belongs to 19? :: The Sun belongs to 19. It promises happiness, success and respect.
`;
require("fs").writeFileSync(__dirname+"/../en/07.txt",o);
module.exports={C,AL};
