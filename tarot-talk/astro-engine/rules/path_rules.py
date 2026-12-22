"""Rule registry for the 50-year path reports (owner's order, 14 Dec 2026).

Owner: "Don't give any suggestions which are not evident from the engine. Anything which is not inferred from
any rule shall not be there in the report. Such suggestions are nothing but personal suggestions."

So every sentence a path report prints is made by `Trace.say(rule_id, text)`, and `rule_id` must be a key of RULES.
The report carries the trace; `profession-report/checks.py --profile path` strips every traced sentence and the
plain facts (dates, ages, scores, planet and period names) from every cell, and fails the report if any word is left:
a hand-written line (a session's own advice, a plan's "what" text, a readings file) has no rule and cannot pass.

Each rule says where it comes from (`source`) and what it allows the report to say (`says`). A rule's `kind`:
  chart   read from the birth chart by a classical rule
  engine  computed by the engine (scores, balance decision, year plan)
  owner   the owner's standing rule for how a fact is shown
  explain how to read the report; gives no advice
"""

RULES = {
    # ---- chart: classical reading rules
    "BPHS.house": dict(kind="chart", source="BPHS ch. 11-23 (what each house stands for)",
                       says="Each house stands for fixed matters of life; a planet that rules, sits in or aspects a house brings those matters up."),
    "BPHS.dasha_lord": dict(kind="chart", source="BPHS dasha-phala chapters; Phaladeepika ch. 20",
                            says="A period gives the results of the houses its lord rules, sits in and aspects. A node with no house works through the lord of its sign."),
    "BPHS.dignity": dict(kind="chart", source="BPHS ch. 3 (exaltation, debilitation, own sign)",
                         says="A debilitated planet gives weak results, an exalted or own-sign planet strong results."),
    "SIG.service_trade": dict(kind="chart", source="BPHS / Phaladeepika house significations: 6th = service (naukri), 7th = trade and partners, 10th = profession",
                              says="If a period lord links to the 6th house and not the 7th, a job (service) is favoured; if to the 7th and not the 6th, own trade or partnership is favoured; if both or neither, the chart does not choose."),
    "GOCHARA.lagna": dict(kind="chart", source="Gochara (Phaladeepika ch. 26), read from the lagna: good houses Saturn 3, 6, 11; Rahu 3, 6, 11; Jupiter 2, 5, 7, 9, 11",
                          says="A slow planet in a good house supports that house's matters; elsewhere those matters slow down (Saturn), get less support (Jupiter) or take sudden turns (Rahu)."),
    "GOCHARA.moon": dict(kind="chart", source="Phaladeepika ch. 26 (gochara from the Moon): Saturn 12th, 1st, 2nd (Sade Sati), 4th and 8th from the Moon is adverse; Jupiter 2, 5, 7, 9, 11 from the Moon is good",
                         says="Adverse Saturn from the Moon: no big purchase and no new loan. Good Jupiter from the Moon: support."),
    "YOGINI.sankata": dict(kind="chart", source="Yogini dasha: Sankata is the period of crisis",
                           says="In a Sankata year: no big purchase and no new loan."),
    "MONEY.channels": dict(kind="chart", source="BPHS: 2nd and 11th houses = earnings and gains; 6th, 8th, 12th = debt, sudden loss, expense; Rahu enlarges",
                           says="Money comes through the houses that the 2nd and 11th lords (and planets in 2 and 11) sit in; extra spending goes through the houses that the 6th, 8th and 12th lords, planets in 8 and 12, and Rahu sit in."),
    "MONEY.wealth": dict(kind="chart", source="astro-engine/engine/wealth.py: earning (BPHS 21-22), keeping (BPHS 13), spending (Jataka Parijata 10.56, Bhavartha Ratnakara 2.5), sudden loss (Uttara Kalamrita 4.22), debts, building and keeping assets (BPHS 15, Uttara Kalamrita 4.10-14); each item names its verse",
                         says="Earning, keeping, spending, sudden loss, debts and assets are read separately, each as a band and as a place among random charts; asset value growth and how easily assets can be sold are not in the texts and stay unknown."),
    "BODY.karaka": dict(kind="chart", source="BPHS ch. 3 (body parts of the planets); Kalapurusha (body parts of the signs)",
                        says="A period lord points to its own body parts and to the body part of the sign it sits in."),
    "BPHS.lord_verse": dict(kind="chart", source="BPHS ch. 24 (the lord of each house in each of the 12 houses), read by the knowledge scout 19 Dec 2026",
                            says="What Parashara says when the lord of a house sits in a given house; parts about spouse, health or length of life are held back."),
    "BS.star_class": dict(kind="chart", source="Brihat Samhita 98.6-11; star classes from Kalaprakasika 21",
                          says="The class of the birth star and the kind of work the text says such stars suit."),
    # ---- engine: computed
    "BOOKS.schools": dict(kind="engine", source="astro-engine/engine/paths.py: each school (Parashari, Nadi, Jaimini, Lal Kitab, birth star, modern, engine wealth) read alone against 300 random charts, then weighed",
                          says="how many schools, each reading the chart on its own, reach the same lean on a part of life"),
    "TRANSIT.gochara": dict(kind="engine", source="astro-engine/engine/daily.py gochara (Phaladeepika 26, from the birth Moon, with vedha) + rules/transit_advice.py words, via connected.slow_transits",
                            says="where Saturn, Jupiter, Rahu and Ketu pass now, counted from the birth Moon, and the use / care / leave words for that part of life"),
    "LIFE.who_helps": dict(kind="engine", source="astro-engine/engine/life_story.py who_helps (11th house planet, the running sub-period lord's house)",
                           says="the kind of person the 11th house points to and the channel the running sub-period points to"),
    "AREA.practice": dict(kind="engine", source="rules/ontology_domains.py via the remedy rulebook (practice and practical step per life area)",
                          says="the classical practice and the practical step the rulebook keeps for a part of life"),
    "MUHURTA.start": dict(kind="engine", source="astro-engine/engine/muhurta.py find_muhurta via connected.muhurta_dates (Muhurta Chintamani star lists, tithi, Kharmas, the person's tarabala and chandrabala)",
                          says="good days in the next 90 days to start a job, a business or a property purchase; when none passes every check, the nearest days that miss one smaller check, with that check named"),
    "REMEDY.path": dict(kind="engine", source="astro-engine/engine/remedy_path.py (owner, 18 Dec 2026): goal -> planet in the chart -> its channel (the planet's people where they meet the house's people) -> steps",
                        says="For a goal (money, a coming period, energy), the planet that carries it, whether to build it up or settle it, the people to work through, the steps, when, what to expect, the day-30 check and the next channel to try."),
    "BOOKS.weighed": dict(kind="engine", source="astro-engine/engine/coded_eval.py + coded_weigh.py: every coded classical rule run on the chart, weighed (book tier, books agreeing, exactness), against 300 random charts",
                          says="A part of life the classical books lean on for this chart, shown only where the chart leans clearly away from most charts; the other reading is kept as a fallback."),
    "ENG.work_score": dict(kind="engine", source="life_path.py work score + area scores (dasha chain, slow transits), ranked against the person's own 50 years",
                           says="Top third of the 50 years = good, middle = mixed, bottom = hard; shown as one score out of 5."),
    "ENG.band_action": dict(kind="engine", source="Engine band for the period; classical rule to begin new work in a favourable period and not in an adverse one",
                            says="Good: start or expand. Mixed: keep going, expand later. Hard: start nothing new, no new loan, no switch."),
    "ENG.money_role": dict(kind="engine", source="Engine money/debt score of the period + the sub-period lord's link to 2/11 (gain) or 6/8/12 (loss)",
                           says="Grow (easy money, no loss link), Clear (gain link but low score: dues take the money), Guard (low score: outflow rises), Build (steady)."),
    "ENG.health": dict(kind="engine", source="Engine health area score; period lord rules 1/6/8, is debilitated, sits in 6/8/12, or is a node",
                       says="Marks the periods that need more care for health."),
    "ENG.family": dict(kind="engine", source="Engine family-peace area score of the period",
                       says="Top third = easier family time; bottom third = family matters need more time."),
    "ENG.year_plan": dict(kind="engine", source="year_plan.py: property buying months (dropped in careful years and after 75), child calendar from the intake",
                          says="Names the buying months and the child's school and college dates."),
    "ENG.balance": dict(kind="engine", source="balance.py + remedy_audit.py: each planet is built up, calmed or left; giving (daan) only when calming",
                        says="The remedy for a planet follows its decision; a planet that is not calmed never has its things given away."),
    "REM.universe": dict(kind="engine", source="rules/remedy_universe.py (BPHS mantra and navagraha lists, Navadhanya temple practice, Vyasa Navagraha Stotra, nakshatra lists), each with its source tier",
                         says="The stotra, mantra, verse, seva and giving item of a planet."),
    "VASTU.zone16": dict(kind="engine", source="rules/vastu16.py (16-zone Vastu, MahaVastu school; 8 directions from classical Vastu)",
                         says="Each planet's home zone with its compass degrees; keep and avoid lists only for a planet being built up."),
    "SAFETY.remedy": dict(kind="engine", source="Remedy safety rules (independent remedy review, 12 Dec 2026)",
                          says="No fasting when unwell, pregnant, diabetic, on medicine, elderly or a child; poisonous trees away from children and pets; remedies are not treatment."),
    # ---- owner: how a fact is shown
    "OWNER.health_test": dict(kind="owner", source="Owner's rule, 11 Dec 2026: health is shown as a body area and the test that checks it, never an illness forecast",
                              says="Each body area is paired with the test that checks it."),
    "OWNER.no_rupees": dict(kind="owner", source="Owner's rule, 11 Dec 2026: no rupee forecasts in path reports",
                            says="Money is shown as easier, steady or harder periods, never amounts."),
    # ---- explain: no advice
    "REPORT.explain": dict(kind="explain", source="How this report is read and checked",
                           says="Explains the scores and the method; gives no advice."),
}


class Trace:
    """Every printed sentence goes through say(); the list is stored in the report for the gate."""

    def __init__(self):
        self.items: list[dict] = []
        self._seen: set = set()

    def say(self, rule: str, text: str) -> str:
        if rule not in RULES:
            raise KeyError(f"unknown rule {rule!r}: add it to rules/path_rules.py with its source first")
        text = (text or "").strip()
        if text and (rule, text) not in self._seen:
            self._seen.add((rule, text))
            self.items.append({"rule": rule, "text": text})
        return text

    def used(self) -> dict:
        out = {}
        for it in self.items:
            out[it["rule"]] = out.get(it["rule"], 0) + 1
        return out
