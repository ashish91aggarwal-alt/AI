// ================= daylife.js : how a transit or a period feels in day-to-day life (owner, 14 Dec 2026) =================
// Owner: "you have explained many transits, positions etc but very little on how a client will experience them in day
// to day life". And (same day): no line that is not inferred from a rule. So every line here is a plain-life reading of
// one classical rule, nothing of our own:
//  - GOCHAR_LIFE: Brihat Samhita ch. 104 (Graha-gochara), results of each planet in each house counted from the natal
//    Moon (Sun vv. 5-7, Mars 11-18, Mercury 19-24, Jupiter 25-31, Venus 32-38, Saturn 39-45; tr. N. Chidambaram Iyer).
//    Rahu and Ketu are not in that chapter; the common dictum "Shanivat Rahu, Kujavat Ketu" (Rahu acts like Saturn,
//    Ketu like Mars) is used, so Rahu reads Saturn's row and Ketu reads Mars's row.
//  - HOUSE_LIFE: BPHS house significations (ch. 11-23): a period lord brings up the matters of the houses it sits in and
//    rules (BPHS dasha-phala), and these are those matters as they show up in an ordinary day.
// Softened by the report's safety rules: no illness, death, accident, separation-for-good or jail forecasts; the text's
// "disease / imprisonment / poison" become what a person notices (tiring days, feeling stuck, friction), never an event.
const GOCHAR_LIFE = {
  Sun: ["Days feel tiring and you run around more than usual; small sums go out fast.",
    "Money slips out in small ways; check promises and bills twice.",
    "What you push for moves; rivals give way and you feel settled.",
    "Home feels less restful; small friction with spouse or family over plans.",
    "Your ideas meet opposition; people argue with your plans more than usual.",
    "Pending problems ease and rivals back off; routine work feels lighter.",
    "More running around for others; you have to give way to partners or clients.",
    "Little support from spouse or partners; you end up handling things alone.",
    "Seniors or elders may oppose you, and for a while you feel less respected.",
    "Work gets noticed; what you aim for at work comes through.",
    "Gains and respect come; a good time for asks and follow-ups.",
    "Shortcuts fail; only clean, proper ways get results now."],
  Mars: ["Short temper and rushed days; small hassles pile up.",
    "Arguments over money or words, and trouble with authority; keep papers and valuables safe.",
    "Energy and courage are high; bold effort brings gains.",
    "People around you feel difficult; friction at home or nearby.",
    "Plans and children's matters bring friction; you feel less bright and sure of yourself.",
    "You win against rivals and handle problems on your own terms.",
    "Quick tempers with spouse or partners; arguments flare fast.",
    "Sudden expenses and loss of face are possible; avoid risky moves.",
    "Things move slowly, money leaks, and elders or seniors are displeased.",
    "Hard work pays well; a good time to push work forward.",
    "Success and recognition for effort; gains come in.",
    "Many expenses and irritations; tempers run high at home."],
  Mercury: ["Bad advice and gossip cost money; check facts before acting, especially on trips.",
    "Mixed: some criticism, but deals and money still move.",
    "Friends help, but careless acts bring trouble with officials or rivals.",
    "Family matters go well and gains come through home or relatives.",
    "Small quarrels at home with spouse or children.",
    "People like your work; you are noticed for skill.",
    "Talks with partners turn into arguments; keep words measured.",
    "Good for deals, paperwork and gains; things feel easy.",
    "Work hits hurdles; papers and plans get stuck.",
    "Rivals fall back and money comes through work.",
    "Good news, helpful friends and gains.",
    "Rivals talk against you; keep your records clean."],
  Jupiter: ["Money goes out, you may shift place or role, and disagreements rise.",
    "Money and family support grow; things feel secure.",
    "Work meets obstacles and you may have to move or change position.",
    "Relatives cause trouble and little feels enjoyable at home.",
    "Good time for children's matters, property and wise choices; things prosper.",
    "A heavy feeling: even good surroundings do not cheer you, and routine weighs.",
    "Comfort, good company of your spouse, good food and vehicles; partnerships feel good.",
    "Tiring travel and worries; things feel heavier than they are.",
    "Influence, luck and success; work gets done well.",
    "Changes at work or in where you live, and money is tighter.",
    "Money and standing come back; gains return.",
    "Expenses and let-downs, especially around travel."],
  Venus: ["Comforts, nice things and pleasant company.",
    "Money and gifts come; family life feels good.",
    "Respect and influence grow; rivals back off.",
    "Friends support you and you feel strong.",
    "A happy time with family and children; money comes.",
    "Embarrassment or trouble through pleasures; keep away from excess.",
    "Relationship matters bring misunderstanding or trouble.",
    "Comforts and luxuries come unexpectedly.",
    "Happiness, good deeds and money.",
    "Quarrels and embarrassment, often at work.",
    "Gains through friends; pleasant things come.",
    "Comforts shrink; spending on pleasure leaves little."],
  Saturn: ["Slow, heavy days: more distance from family, travel or a move, money drains, and you feel overlooked.",
    "Comforts shrink; money from others comes but does not stay.",
    "Hard work finally pays: help, standing and wins over rivals.",
    "Home feels unsettled, friends drift and doubts creep in; little feels comfortable.",
    "Children's matters and money feel stuck, and plans lead to arguments.",
    "Rivals and pending problems clear; comfort comes back.",
    "More time away from spouse and family, and much running around.",
    "Delays, running around, and a feeling of being stuck.",
    "Ill-will from others, and daily duties slip; things feel against you.",
    "Lots of work, but money and credit do not match the effort.",
    "Gains and money come in, though you may turn strict or harsh.",
    "Sad, heavy feelings and expenses; things you counted on fall away."] };
GOCHAR_LIFE.Rahu = GOCHAR_LIFE.Saturn;   // Shanivat Rahu
GOCHAR_LIFE.Ketu = GOCHAR_LIFE.Mars;     // Kujavat Ketu
const HOUSE_LIFE = ["you are busy with yourself: your routine, your looks and how people see you",
  "family talk, savings, food and words: what you say carries weight",
  "many calls, messages, short trips and pushing things yourself; siblings come up",
  "home, mother, vehicles and property papers take your time; peace at home matters more",
  "children, studies, plans and big decisions; you think about the future more",
  "dues, loans, daily work and competitors fill the days",
  "spouse, partners, clients and contracts: much of the day is about other people",
  "sudden turns, other people's money, insurance and paperwork; things change without warning",
  "seniors, father, teachers, faith and long trips; luck and advice come through elders",
  "work and status take most of your time; you are judged by what you get done",
  "income, friends, contacts and wishes; people you know bring openings",
  "expenses, travel, foreign links, sleep and time alone; money and energy go outward"];
const DAYLIFE_SRC = "Day-to-day lines: transits from Brihat Samhita ch. 104 (counted from your Moon sign; Rahu read like Saturn and Ketu like Mars, as the common rule says); periods from the BPHS meanings of the houses the period planet sits in and rules.";
const dayLife = (p, hFromMoon) => (GOCHAR_LIFE[p] || [])[hFromMoon - 1] || "";
const periodLife = houses => houses.filter((v, i, a) => a.indexOf(v) === i).map(h => HOUSE_LIFE[h - 1]).join("; ");
// The same transit can be blocked (vedha) or relieved (vipareeta vedha) by another planet (Phaladeepika 26). Then the
// plain-life line is qualified so it never contradicts the "supportive / go steady" verdict printed beside it.
// Houses where Brihat Samhita 104 gives good results (Rahu read like Saturn, Ketu like Mars). Where this differs from the
// Phaladeepika good-house list the report uses for its verdict (GOOD in data.js), the line says the texts differ.
const BS_GOOD = { Sun: [3, 6, 10, 11], Mars: [3, 6, 10, 11], Mercury: [2, 4, 6, 8, 10, 11], Jupiter: [2, 5, 7, 9, 11], Venus: [1, 2, 3, 4, 5, 8, 9, 11], Saturn: [3, 6, 11] };
BS_GOOD.Rahu = BS_GOOD.Saturn; BS_GOOD.Ketu = BS_GOOD.Mars;
const dayLifeG = (p, h, vedha, relieved) => { const t = dayLife(p, h); if (!t) return "";
  const lc = t.charAt(0).toLowerCase() + t.slice(1);
  if (BS_GOOD[p].includes(h) !== GOOD[p].includes(h)) return "The texts differ here: Brihat Samhita reads it as \"" + lc.replace(/\.$/, "") + "\", while the transit list used for the verdict counts it as " + (GOOD[p].includes(h) ? "supportive" : "a go-steady position") + ".";
  if (vedha) return "Usually: " + lc.replace(/\.$/, "") + ", but now " + vedha + " blocks it, so expect less of this.";
  if (relieved) return "Usually: " + lc.replace(/\.$/, "") + ", but now " + relieved + " eases it, so expect it only lightly.";
  return t; };
