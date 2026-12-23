// Every fact of the health course that is worked out from a chart, or that appears on more than one page. Used by en/facts.js and hi/facts.js.
const fs = require("fs");
const SEVEN = "Sun Moon Mars Mercury Jupiter Venus Saturn".split(" "), DATE = "2026-12-22";
const FR = { Sun: "Moon Mars Jupiter", Moon: "Sun Mercury", Mars: "Sun Moon Jupiter", Mercury: "Sun Venus", Jupiter: "Sun Moon Mars", Venus: "Mercury Saturn", Saturn: "Mercury Venus" };
const EN_ = { Sun: "Venus Saturn", Moon: "", Mars: "Mercury", Mercury: "Moon", Jupiter: "Mercury Venus", Venus: "Sun Moon", Saturn: "Sun Moon Mars" };
const EX = { Sun: 1, Moon: 2, Mars: 10, Mercury: 6, Jupiter: 4, Venus: 12, Saturn: 7 };
const T = {
  en: {
    months: "January February March April May June July August September October November December".split(" "),
    area: ["Head", "Face and throat", "Arms and shoulders", "Chest", "Upper belly", "Waist and intestines", "Lower belly", "Private parts", "Thighs", "Knees", "Calves and ankles", "Feet"],
    ask: ["They ask about headaches and a tired mind.", "They ask about teeth, eyes, voice and neck.", "They ask about shoulder pain and work with the hands.", "They ask about breathing, the chest and peace of mind.", "They ask about hunger and digestion.", "They ask about the bowels and daily meals.", "They ask about the lower back and passing water.", "They ask about private matters, often with some shyness.", "They ask about hip pain and long hours of sitting.", "They ask about knee pain and climbing stairs.", "They ask about cramps and swelling in the lower leg.", "They ask about foot pain, sleep and rest."],
    hum: { Sun: "Pitta", Moon: "Vata and Kapha", Mars: "Pitta", Mercury: "All three", Jupiter: "Kapha", Venus: "Vata and Kapha", Saturn: "Vata", Rahu: "Vata", Ketu: "Vata" },
    tis: { Sun: "Bones", Moon: "Blood", Mars: "Marrow", Mercury: "Skin", Jupiter: "Fat", Venus: "Reproductive tissue", Saturn: "Muscle and sinew", Rahu: "None given", Ketu: "None given" },
    care: { Sun: "Get soft morning light and wake at a fixed time.", Moon: "Drink enough water and protect your sleep.", Mars: "Cool your anger and exercise safely.", Mercury: "Care for your skin and reduce screen time.", Jupiter: "Eat fewer sweets and move every day.", Venus: "Rest enough and eat clean food.", Saturn: "Stretch your joints and keep fixed hours.", Rahu: "Cut down on screens, tea and coffee.", Ketu: "Clean small wounds and do not stay alone for too long." },
    third: ["the first part, from the head to the face", "the middle part, from the neck to the navel", "the last part, from the hips to the feet"],
    parts: [["Head", "Eyes", "Ears", "Nose", "Temples", "Chin", "Face"], ["Neck", "Shoulders", "Arms", "Sides", "Chest", "Belly", "Navel"], ["Lower belly", "Private parts", "Groin", "Thighs", "Knees", "Calves", "Feet"]],
    ages: { infant: ["Infant", "One quarter"], youth: ["Youth", "Half"], adult: ["Adult", "Full"], old: ["Old", "Very little"], worn: ["Worn out", "None"] },
    lev: ["Low", "Middle", "High"], bin: n => n <= 3 ? "Needs care" : n === 4 ? "Mixed" : "Supportive", yes: "Yes", no: "No", half: "Half", one: "One", zero: "Zero",
    h: { sign: "Sign", house: "House", area: "Part of the body", ask: "What clients ask about it", pl: "Planet", hum: "Humour", tis: "Tissue", care: "What to take care of", parts: ["If the first 10 degrees rise", "If the middle 10 degrees rise", "If the last 10 degrees rise"], from: "Counted from", stands: "Stands in", places: "Places that get a bindu", gets: "Houses that get a bindu", bin: "Bindus", res: "Result", sav: "Total bindus", str: "Strength in rupas", need: "Needed", ratio: "Strength divided by need", deg: "Degree", age: "Age", gives: "How much it can give", start: "Starts", end: "Ends", main: "Main period", sub: "Sub-period", check: "Check", find: "What the chart shows", pts: "Points", vote: "Vote", b1: "Bindus of Saturn", d30: "Sign in the D30 chart", dh: "House in the D30 chart", d27: "Sign in the D27 chart", dh7: "House in the D27 chart", owns: "Houses it rules", cand: "Office", own: "Planet" },
    c: { lord: "Lord of house 1", sun: "The Sun", moon: "The Moon", h1: "House 1", tot: "Total out of 4", d9: "Lord of house 1 in D9", md: "Main period", ad: "Sub-period", tr: "Saturn's transit", v1w: "Vote 1", v1: "Vote 1, birth chart", v2: "Vote 2, zoom chart", v3: "Vote 3, time", all: "Yes votes" },
    st: { strong: "Strong", middle: "Middle", weak: "Weak" }, is: (p, r) => `${p} is ${r}.`, gentle: "Gentle", harsh: "Harsh", none: "nobody", h1: (g, h) => `Gentle: ${g}. Harsh: ${h}.`,
    d9: (p, r, w) => `${p} is in ${r}, ${w}.`, dig: { ex: "its exalted sign", own: "its own sign", fr: "a friend's sign", neu: "a neutral sign", en: "an enemy's sign", de: "its debilitated sign" },
    per: (p, r, o) => `${p} is ${r} and rules ${o}.`, node: (n, r, p) => `${n} is in ${r}, so ${p} is read. `, hs: a => (a.length > 1 ? "houses " : "house ") + (a.length > 1 ? a.slice(0, -1).join(", ") + " and " + a[a.length - 1] : a[0]), tr: (r, h, n) => `Saturn is in ${r}, house ${h}, with ${n} ${n === 1 ? "bindu" : "bindus"}.`,
    y: { muntha_lord: "The lord of the Muntha sign holds this office.", janma_lagna_lord: "The lord of the birth rising sign holds this office.", varsha_lagna_lord: "The lord of the year's rising sign holds this office.", din_ratri_pati: "The lord of the Moon's sign holds it, because the year began at night.", tri_rashi_pati: "A fixed table gives this lord from the year's rising sign." }, lvl: ["Low", "Medium", "High"], self: "House 1 (rising sign)"
  },
  hi: {
    months: "January February March April May June July August September October November December".split(" "),
    area: ["Sir", "Face aur gala", "Arms aur shoulders", "Chest", "Upper pet", "Kamar aur intestines", "Lower pet", "Private parts", "Thighs", "Knees", "Calves aur ankles", "Feet"],
    ask: ["Sir dard aur dimaag ki thakan poochhte hain.", "Daant, aankhein, awaaz aur gardan poochhte hain.", "Shoulder ka dard aur haath ka kaam poochhte hain.", "Saans, chest aur mann ki shaanti poochhte hain.", "Hunger aur digestion poochhte hain.", "Pet saaf hona aur roz ka khana poochhte hain.", "Lower back aur urine ki baat poochhte hain.", "Private baat poochhte hain, aksar sharam ke saath.", "Hip ka dard aur lambi sitting poochhte hain.", "Knee ka dard aur seedhi chadhna poochhte hain.", "Lower leg ke cramps aur sujan poochhte hain.", "Feet ka dard, neend aur aaraam poochhte hain."],
    hum: { Sun: "Pitta", Moon: "Vata aur Kapha", Mars: "Pitta", Mercury: "Teeno", Jupiter: "Kapha", Venus: "Vata aur Kapha", Saturn: "Vata", Rahu: "Vata", Ketu: "Vata" },
    tis: { Sun: "Haddi", Moon: "Khoon", Mars: "Bone marrow", Mercury: "Skin", Jupiter: "Fat", Venus: "Reproductive tissue", Saturn: "Muscles", Rahu: "Nahi diya", Ketu: "Nahi diya" },
    care: { Sun: "Subah ki halki dhoop lijiye aur fixed time par uthiye.", Moon: "Paani poora pijiye aur neend ko bachaiye.", Mars: "Gussa thanda kijiye aur exercise safe rakhiye.", Mercury: "Skin ka dhyan rakhiye aur screen kam kijiye.", Jupiter: "Meetha kam khaiye aur roz chaliye.", Venus: "Poora aaraam kijiye aur saaf khana khaiye.", Saturn: "Joints ko stretch kijiye aur time fixed rakhiye.", Rahu: "Screen, chai aur coffee kam kijiye.", Ketu: "Chhote zakhm saaf rakhiye aur zyada akele mat rahiye." },
    third: ["pehla part, yaani sir se face tak", "beech ka part, yaani gardan se navel tak", "aakhri part, yaani hips se feet tak"],
    parts: [["Sir", "Aankhein", "Kaan", "Naak", "Temples", "Chin", "Face"], ["Gardan", "Shoulders", "Arms", "Sides", "Chest", "Pet", "Navel"], ["Lower pet", "Private parts", "Groin", "Thighs", "Knees", "Calves", "Feet"]],
    ages: { infant: ["Infant", "Ek chauthai"], youth: ["Youth", "Aadha"], adult: ["Adult", "Poora"], old: ["Old", "Bahut kam"], worn: ["Worn out", "Kuch nahi"] },
    lev: ["Low", "Middle", "High"], bin: n => n <= 3 ? "Care chahiye" : n === 4 ? "Mixed" : "Supportive", yes: "Haan", no: "Nahi", half: "Aadha", one: "Ek", zero: "Zero",
    h: { sign: "Sign", house: "House", area: "Body ka part", ask: "Client kya poochhta hai", pl: "Planet", hum: "Humour", tis: "Tissue", care: "Kis cheez ka dhyan", parts: ["Pehle 10 degree rise hon to", "Beech ke 10 degree rise hon to", "Aakhri 10 degree rise hon to"], from: "Kahan se ginna hai", stands: "Kahan baitha hai", places: "Kin places ko bindu milta hai", gets: "Kin houses ko bindu mila", bin: "Bindu", res: "Result", sav: "Total bindu", str: "Rupa mein strength", need: "Kitna chahiye", ratio: "Strength divided by zaroorat", deg: "Degree", age: "Age", gives: "Kitna de sakta hai", start: "Shuru", end: "Khatam", main: "Main period", sub: "Sub-period", check: "Check", find: "Chart mein kya mila", pts: "Points", vote: "Vote", b1: "Shani ke bindu", d30: "D30 chart mein sign", dh: "D30 chart mein house", d27: "D27 chart mein sign", dh7: "D27 chart mein house", owns: "Kin houses ka lord", cand: "Position", own: "Planet" },
    c: { lord: "House 1 ka lord", sun: "Surya", moon: "Chandra", h1: "House 1", tot: "4 mein se total", d9: "House 1 ka lord, D9 mein", md: "Main period", ad: "Sub-period", tr: "Shani ka transit", v1w: "Vote 1", v1: "Vote 1, birth chart", v2: "Vote 2, zoom chart", v3: "Vote 3, time", all: "Haan wale votes" },
    st: { strong: "Strong", middle: "Middle", weak: "Weak" }, is: (p, r) => `${p} ${r} hai.`, gentle: "Gentle", harsh: "Harsh", none: "koi nahi", h1: (g, h) => `Gentle: ${g}. Harsh: ${h}.`,
    d9: (p, r, w) => `${p} ${r} mein hai, yaani ${w} mein.`, dig: { ex: "exalted sign", own: "apne sign", fr: "friend ke sign", neu: "neutral sign", en: "enemy ke sign", de: "debilitated sign" },
    per: (p, r, o) => `${p} ${r} hai aur ${o} ka lord hai.`, node: (n, r, p) => `${n} ${r} mein hai, isliye ${p} ko dekha. `, hs: a => "house " + (a.length > 1 ? a.slice(0, -1).join(", ") + " aur " + a[a.length - 1] : a[0]), tr: (r, h, n) => `Shani ${r} mein hai, yaani house ${h}, jahan ${n} bindu hain.`,
    y: { muntha_lord: "Yeh Muntha ke sign ka lord hai.", janma_lagna_lord: "Yeh birth Lagna ka lord hai.", varsha_lagna_lord: "Yeh saal ke Lagna ka lord hai.", din_ratri_pati: "Yeh Chandra ke sign ka lord hai, kyunki saal raat ko shuru hua.", tri_rashi_pati: "Yeh lord saal ke Lagna se ek fixed table mein milta hai." }, lvl: ["Low", "Medium", "High"], self: "House 1 (Lagna)"
  }
};
// The fifteen areas of Chapter 20: houses, signs, natural rulers, and the cells of the table of thirds that belong to each. One planet counts once for an area.
const AREA = [["head", [1], [0], "Sun", ["0:0", "0:4"]], ["eyes", [2, 12], [1, 11], "Sun Moon Venus", ["0:1"]], ["ears", [3, 11], [2], "Jupiter", ["0:2"]], ["throat", [2], [1], "Mercury Saturn", ["0:3", "0:5", "0:6", "1:0"]],
  ["arms", [3, 11], [2], "Mercury", ["1:1", "1:2"]], ["chest", [3, 4], [2, 3], "Moon Mercury", ["1:3", "1:4"]], ["heart", [4, 5], [3, 4], "Sun Moon", ["1:4"]], ["digest", [5, 6], [4, 5], "Jupiter Mercury", ["1:5", "1:6"]],
  ["water", [7], [6], "Venus Moon", ["2:0"]], ["private", [8], [7], "Venus Mars", ["2:1", "2:2"]], ["thighs", [9], [8], "Jupiter", ["2:3"]], ["joints", [10], [9], "Saturn Sun", ["2:4"]], ["legs", [11], [10], "Saturn", ["2:5"]], ["feet", [12], [11], "Saturn", ["2:6"]], ["skin", [6], [5], "Mercury", []]];
const ROW = h => ({ 1: 0, 2: 1, 12: 1, 3: 2, 11: 2, 4: 3, 10: 3, 5: 4, 9: 4, 6: 5, 8: 5, 7: 6 })[h];
const AN = {
  en: { head: "Head", eyes: "Eyes", ears: "Ears", throat: "Nose, throat, teeth", arms: "Arms and shoulders", chest: "Chest and breath", heart: "Heart area", digest: "Digestion", water: "Lower back, water system", private: "Private health", thighs: "Hips and thighs", joints: "Knees, joints, bones", legs: "Lower legs", feet: "Feet", skin: "Skin and nerves", h: ["Area", "Houses", "Signs", "Natural rulers"], p: ["Area", "Planets that point to it", "Count"], none: ["None", "No area has three planets.", "0"] },
  hi: { head: "Sir", eyes: "Aankhein", ears: "Kaan", throat: "Naak, gala, daant", arms: "Arms aur shoulders", chest: "Chest aur saans", heart: "Heart area", digest: "Digestion", water: "Lower back, water system", private: "Private health", thighs: "Hips aur thighs", joints: "Knees, joints, bones", legs: "Lower legs", feet: "Feet", skin: "Skin aur nerves", h: ["Area", "Houses", "Signs", "Natural rulers"], p: ["Area", "Kaun se planets ishara karte hain", "Count"], none: ["Koi nahi", "Kisi area mein teen planets nahi hain.", "0"] }
};
// facts("en") is for the main book. facts("en", folder) reads the health.json and charts.json of another folder, such as practice/.
const make = (lang, DIR = __dirname) => M => {
  const H = JSON.parse(fs.readFileSync(DIR + "/health.json")), CH = JSON.parse(fs.readFileSync(DIR + "/charts.json")), INFO = {};
  const t = T[lang], P = M.P, R = M.R, row = M.row, SW = M.SW, D = {}, A = M.score, and = lang === "hi" ? " aur " : " and ";
  const list = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + and + a[a.length - 1];
  const day = s => { const [y, m, d] = s.split("-").map(Number); return `${d} ${t.months[m - 1]} ${y}`; };
  const dig = (p, s) => EX[p] === s + 1 ? "ex" : EX[p] === (s + 6) % 12 + 1 ? "de" : SW[s] === p ? "own" : FR[p].split(" ").includes(SW[s]) ? "fr" : EN_[p].split(" ").includes(SW[s]) ? "en" : "neu";
  D.bodymap = () => [row(["", t.h.sign, t.h.house, t.h.area, t.h.ask]), ...R.map((r, i) => row([i + 1, r, i + 1, t.area[i], t.ask[i]]))];
  D.bodyplanets = () => [row([t.h.pl, t.h.hum, t.h.tis, t.h.care]), ...Object.keys(P).map(p => row([P[p], t.hum[p], t.tis[p], t.care[p]]))];
  D.bodythirds = () => [row([t.h.house, ...t.h.parts]), ...["1", "2, 12", "3, 11", "4, 10", "5, 9", "6, 8", "7"].map((h, i) => row([h, ...t.parts.map(x => x[i])]))];
  D.bindurule = () => [row([t.h.from, t.h.places]), ...Object.entries(H.AV.Saturn).map(([p, a]) => row([p === "Lagna" ? t.self : P[p], a.join(", ")]))];
  D.bindurulemoon = () => [row([t.h.from, t.h.places]), ...Object.entries(H.AV.Moon).map(([p, a]) => row([p === "Lagna" ? t.self : P[p], a.join(", ")]))];
  D.ages_scale = () => [row([t.h.age, t.h.gives]), ...Object.values(t.ages).map(row)];
  const an = AN[lang], cards = {};
  D.areas = () => [row(an.h), ...AREA.map(([k, h, z, q]) => row([an[k], h.join(", "), z.map(x => R[x]).join(", "), q.split(" ").map(x => P[x]).join(", ")]))];
  for (const [n, k] of Object.entries(H.cases)) {
    const s = A[n], pl = Object.fromEntries(s.planets.map(p => [p.p, p])), L = k.L, hs = x => (x - L + 12) % 12 + 1, lv = x => x <= 25 ? 0 : x <= 30 ? 1 : 2;
    D["sav_" + n] = () => [row([t.h.house, t.h.sign, t.h.sav, t.h.res]), ...k.sav.map((v, i) => row([i + 1, R[(L + i) % 12], v, t.lev[lv(v)]]))];
    D["bindu_" + n] = () => [row([t.h.house, t.h.sign, t.h.b1, t.h.res]), ...k.bav.Saturn.map((v, i) => row([i + 1, R[(L + i) % 12], v, t.bin(v)]))];
    D["binduwork_" + n] = () => [row([t.h.from, t.h.stands, t.h.places, t.h.gets]), ...Object.entries(H.AV.Saturn).map(([p, a]) => { const h0 = hs(k.sign_of[p]); return row([p === "Lagna" ? t.self : P[p], `${lang === "hi" ? "House" : "House"} ${h0}`, a.join(", "), a.map(x => (h0 + x - 2) % 12 + 1).sort((x, y) => x - y).join(", ")]); })];
    D["shad_" + n] = () => [row([t.h.pl, t.h.str, t.h.need, t.h.ratio]), ...SEVEN.map(p => row([P[p], k.shad[p][0].toFixed(1), k.shad[p][1].toFixed(1), k.shad[p][2].toFixed(2)]))];
    D["ages_" + n] = () => [row([t.h.pl, t.h.sign, t.h.deg, t.h.age, t.h.gives]), ...SEVEN.map(p => row([P[p], R[k.sign_of[p]], k.lon[p].toFixed(1), ...t.ages[k.ages[p]]]))];
    D["periods_" + n] = () => [row([t.h.main, t.h.sub, t.h.start, t.h.end]), ...k.ads.map(a => row([P[a[0]], P[a[1]], day(a[2]), day(a[3])]))];
    D["d30_" + n] = () => [row([t.h.pl, t.h.d30, t.h.dh]), row([t.self, R[k.d30.L], 1]), ...Object.keys(P).map(p => row([P[p], R[k.d30.p[p][0]], k.d30.p[p][1]]))];
    D["d27_" + n] = () => [row([t.h.pl, t.h.d27, t.h.dh7]), row([t.self, R[k.d27.L], 1]), ...Object.keys(P).map(p => row([P[p], R[k.d27.p[p][0]], k.d27.p[p][1]]))];
    const press = p => p === "Rahu" || p === "Ketu" || (["Sun", "Mars", "Saturn"].includes(p) || p === "Moon" && !s.waxing) && pl[p].res !== "strong", inH = h => s.houses[h - 1].sits.filter(press), weak = p => pl[p].res === "weak";
    const helped = p => { const h = s.houses[pl[p].house - 1]; return [...h.sits, ...h.sees].some(q => q !== p && (["Jupiter", "Venus", "Mercury"].includes(q) || q === "Moon" && s.waxing) && !weak(q)); };
    const point = Object.fromEntries(AREA.map(([a, h, z, q, th]) => { const u = new Set(); h.forEach(x => { inH(x).forEach(p => u.add(p)); if (weak(SW[(L + x - 1) % 12])) u.add(SW[(L + x - 1) % 12]); }); z.forEach(x => inH((x - L + 12) % 12 + 1).forEach(p => u.add(p))); q.split(" ").filter(weak).forEach(p => u.add(p)); for (let x = 1; x < 13; x++) if (th.includes(`${k.third - 1}:${ROW(x)}`)) inH(x).forEach(p => u.add(p)); return [a, Object.keys(P).filter(p => u.has(p) && !helped(p))]; }));
    D["point_" + n] = () => { const r = Object.entries(point).filter(x => x[1].length > 2).sort((a, b) => b[1].length - a[1].length); return [row(an.p), ...(r.length ? r.map(([a, v]) => row([an[a], list(v.map(x => P[x])) + ".", v.length])) : [row(an.none)])]; };
    // the health card: three votes, worked out the way Chapter 2 and Chapter 29 explain
    const lord = SW[L], pt = r => ({ strong: 1, middle: .5, weak: 0 })[r], wax = s.waxing, h1 = [...new Set([...s.houses[0].sits, ...s.houses[0].sees])].filter(p => p !== lord);
    const soft = p => ["Jupiter", "Venus", "Mercury"].includes(p) || p === "Moon" && wax, g = h1.filter(soft), b = h1.filter(p => !soft(p)), hp = g.length > b.length ? 1 : g.length === b.length ? .5 : 0;
    const p4 = [pt(pl[lord].res), pt(pl.Sun.res), pt(pl.Moon.res), hp], tot = p4.reduce((x, y) => x + y, 0), v1 = tot >= 3;
    const ns = R.indexOf(CH[n].D9.planets[lord][0]), dd = dig(lord, ns), v2 = ["ex", "own", "fr"].includes(dd);
    const cur = k.ads.find(a => a[2] <= DATE && DATE < a[3]), read = p => { const q = p === "Rahu" || p === "Ketu" ? SW[pl[p].sign] : p, x = pl[q], bad = x.owns.some(h => [6, 8, 12].includes(h)) && q !== lord; return { ok: x.res !== "weak" && !bad, txt: (q !== p ? t.node(P[p], R[pl[p].sign], P[q]) : "") + t.per(P[q], t.st[x.res].toLowerCase(), t.hs(x.owns)) }; };
    const m = read(cur[0]), a = read(cur[1]), sat = H.sky.Saturn.filter(x => x[1] <= DATE).pop()[0], sh = hs(sat), sb = k.bav.Saturn[sh - 1], v3 = [m.ok, a.ok, sb >= 4].filter(Boolean).length >= 2;
    const n1 = x => x === 1 ? "1" : x === .5 ? "½" : "0", yn = x => x ? t.yes : t.no, num = x => String(Math.floor(x) || (x % 1 ? "" : 0)) + (x % 1 ? "½" : ""), votes = [v1, v2, v3].filter(Boolean).length;
    INFO[n] = { k, s, pl, L, lord, ns, dd, wax, press, weak, helped, inH, point, g, b, hp, p4, tot, v1, v2, v3, votes, cur, m, a, sat, sh, sb };
    cards[n] = { v1, v2, v3, tot, votes, m: m.ok, a: a.ok, sb };
    D["card1_" + n] = () => [row([t.h.check, t.h.find, t.h.pts]), row([t.c.lord, t.is(P[lord], t.st[pl[lord].res].toLowerCase()), n1(p4[0])]), row([t.c.sun, t.is(P.Sun, t.st[pl.Sun.res].toLowerCase()), n1(p4[1])]), row([t.c.moon, t.is(P.Moon, t.st[pl.Moon.res].toLowerCase()), n1(p4[2])]), row([t.c.h1, t.h1(list(g.map(x => P[x])) || t.none, list(b.map(x => P[x])) || t.none), n1(hp)]), row([`**${t.c.tot}**`, `**${t.c.v1w}: ${yn(v1)}**`, `**${num(tot)}**`])];
    D["card2_" + n] = () => [row([t.h.check, t.h.find, t.h.vote]), row([t.c.d9, t.d9(P[lord], R[ns], t.dig[dd]), yn(v2)])];
    D["card3_" + n] = () => [row([t.h.check, t.h.find, t.h.vote]), row([`${t.c.md}: ${P[cur[0]]}`, m.txt, yn(m.ok)]), row([`${t.c.ad}: ${P[cur[1]]}`, a.txt, yn(a.ok)]), row([t.c.tr, t.tr(R[sat], sh, sb), yn(sb >= 4)]), row([`**${t.c.v3}**`, "", `**${yn(v3)}**`])];
    D["card_" + n] = () => [row([t.c.v1, t.c.v2, t.c.v3, t.c.all, t.h.res]), row([yn(v1), yn(v2), yn(v3), votes, `**${t.lvl[votes >= 3 ? 2 : votes === 2 ? 1 : 0]}**`])];
  }
  for (const p of ["Saturn", "Jupiter", "Rahu"]) D["sky_" + p] = () => [row([t.h.sign, t.h.start, t.h.end]), ...H.sky[p].map((x, i, z) => row([R[x[0]], i ? day(x[1]) : (lang === "hi" ? "2026 se pehle" : "Before 2026"), z[i + 1] ? day(z[i + 1][1]) : (lang === "hi" ? "2031 ke baad" : "After 2031")]))];
  if (H.year) D.yearlords = () => [row([t.h.cand, t.h.own]), ...Object.entries(H.year.year_lord_candidates).map(([k, p]) => row([t.y[k], P[p]]))];
  if (H.year) D.yearmarks = () => [row(lang === "hi" ? ["Candidate", "20 mein se marks", "Saal ke chart mein house", "Kya Lagna ko dekhta hai?"] : ["Candidate", "Marks out of 20", "House in the yearly chart", "Does it look at the rising sign?"]), ...Object.entries(H.year.marks).sort((a, b) => b[1][0] - a[1][0]).map(([p, m]) => row([P[p], m[0].toFixed(1), m[1], [2, 6, 8, 12].includes(m[1]) ? t.no : t.yes]))];
  for (const k of Object.keys(M.DATA)) if (/^score_/.test(k)) { const f = M.DATA[k]; D[k] = (...a) => f(...a).map(r => typeof r === "string" ? r.replace(/\((\S+) (\d+)\)/g, "($1\u00a0$2)") : r); }
  if (process.env.SHOW) { console.log(cards); }
  return { D, INFO, H, t, an, dig, press: { AREA, ROW } };
};
module.exports = (lang, dir) => M => make(lang, dir)(M).D;
module.exports.full = make;
