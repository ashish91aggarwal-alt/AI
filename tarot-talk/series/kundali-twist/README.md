# Kundali Twist: how this series is thought out and how it works

Start here if you are picking up this series. The tracker is the "Kundali Twist" sheet inside the main content calendar:
https://claude.ai/artifact/UbosEiCnzGuFjvBKi6eJan (tab "Kundali Twist"). The main calendar is the "Calendar" tab of the same Sheet.

- Owner (Ashish) approved the idea on 7 Dec 2026. "Kundali Twist" is a working name; the owner has not picked the final name.
- Lane: `production` (owns `tarot-talk/series/`). Reviews: `reviewer`.

## The idea (why it exists)

- The owner wrote the first hook: "Kuch aisi kundali jinko thik karna sabse mushkil hota h".
- That hook is NOT a topic. It is bait. It sounds like hard astrology so people stop scrolling.
- The answer is a twist about people, habits and choices, not planets.
  Example: "Sabse mushkil kundali us insaan ki hoti hai jo khud badalna nahi chahta. Upaay bhi tab kaam karte hain jab aap karte ho."
- Lesson from 7 Dec: the first reading (a session, Claude) took the hook literally and listed hard yogas (Kaal Sarp, Shrapit, etc.).
  The owner said that is wrong. Do not turn hooks into astrology-topic episodes.

## Episode structure (every reel)

1. **Hook, 0-3 s.** Sakshi to camera, one line that sounds like a serious astrology claim. Hook text on screen in frame 1.
2. **Short pause / build, 3-8 s.** One beat that makes the viewer expect a planet, dasha or yoga answer.
3. **Twist, by 10-15 s at the latest.** The real answer is about the person. Must land early: if viewers feel tricked, they skip and stop trusting the page.
4. **Why it is true, 15-35 s.** Two or three plain sentences, warm, no lecture. Full flowing sentences (owner rule: no start-stop "AI slop" rhythm).
5. **Bridge to astrology + CTA, last 5-8 s.** Planets matter too, and so do your habits; a personal reading looks at both.
   Spoken and on-screen: "link par click kijiye". Never "comment X", "bio" or "DM".
6. **Share line.** Who to send it to ("usse bhejo jo hamesha achhe time ka intezaar karta hai").

Length 30-45 s. Sakshi real footage, talking head. Sells: personal reading / consultation.

## Rules

- Hook must sound genuinely astrological; twist must be honest and kind, never mocking the viewer or astrology itself.
- No fear words (saavdhan, barbaad, maut). Research: fear titles flop on Hindi astrology pages.
- No false astrology facts in the hook. It can ask a question, not state something wrong as fact.
- Owner writes or approves every hook and every twist. Rows written by Claude are marked "Claude draft" in the sheet.
- Every script gets an independent review (8/10 to pass) before the row's Status becomes "Script". Never self-approve.
- Test new hooks as Trial reels (2-3 opening variants); the winner (skip rate under 55%) becomes the main post.

## Working steps for a session

1. `git pull --rebase`, `team.py start --role production`.
2. Read this file, then the "Kundali Twist" sheet.
3. Draft hook + twist + script for the next "Idea" row; send to the owner.
4. Owner OK -> independent review -> fix -> Status "Script".
5. When a post date is set: fill "Post date" on the series sheet AND add a row to the main Calendar tab (Type = "Kundali Twist").
   Never make a separate calendar.
6. After posting: Status "Posted"; at the Sunday review add skip rate, shares and link clicks in Notes.
7. Commit with `[tt:production]` and `team.py sync -m "..."`.

## Sheet rules (also written at the top of the sheet)

- Never delete, rename, reorder or rewrite rows without the owner's clear OK in that chat.
- Only add rows, or update Status, Post date and Notes as work moves.
- Change this file when the owner changes a rule, and say so in the commit message.
