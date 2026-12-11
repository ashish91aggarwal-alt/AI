"""Money map pages for the 50-year path reports (owner's ask, 11 Dec 2026).

Where money comes in, where it leaks, when it grows, when to guard it, and how to build it up.
No rupee amounts. Every line is cause, then effect, then what to do. Every date comes from the engine
(the sub-periods passed in). A session can override any period line with readings.json key "money".
"""

# what a house brings in when a money planet works through it
IN_VIA = {1: "your own name and the work you do with your own hands",
          2: "salary, savings and family money",
          3: "selling, writing, short trips and your own push",
          4: "home, land, vehicles and your mother's side",
          5: "your ideas, teaching, advice and smart long-term investing",
          6: "service work, fixing problems for others, and loans you give with paper",
          7: "clients, partners and contracts",
          8: "insurance, inheritance, research and other people's money",
          9: "bosses, mentors, father's side and long-distance work",
          10: "your post, your rank and your public work",
          11: "your network, elder siblings, bonuses and repeat clients",
          12: "foreign clients, far places, hospitals, ashrams and back-office work"}
# where money leaks when a loss planet works through it, and how to shut that tap
LEAK_VIA = {1: ("spending on yourself: looks, gadgets, sudden plans", "Wait 7 days before any personal buy above your monthly limit."),
            2: ("family spending that grows a little at a time, and money promised casually", "Fix the family budget at the start of each month; promise no money by phone or in a hurry."),
            3: ("travel, phones, siblings and small daily outflows", "Check daily spends once a week; cancel subscriptions you did not use in 30 days."),
            4: ("house repairs, vehicles, EMIs and comfort upgrades", "Repair, do not upgrade; buy a vehicle or house only in the buying months of this report."),
            5: ("speculation, trading tips, children's wants and hobbies", "No trading or tips at all; children's costs come from a separate saving fixed each year."),
            6: ("loans, interest, court matters and illness bills", "Pay the highest-interest loan first; keep health insurance active; settle disputes on paper early."),
            7: ("partners, joint deals and clients who do not pay", "Write every deal down; take an advance; never sign as guarantor."),
            8: ("sudden events, hidden charges, tax and penalties", "Keep 6 months of costs aside; file tax on time; read every fee before you sign."),
            9: ("long travel, religious giving and helping elders", "Set the yearly giving amount in January and stop there."),
            10: ("work costs, show and keeping up a position", "Spend on work only what brings work back within a year."),
            11: ("friends' schemes, network asks and group investments", "Lend to nobody, friends included; join no group scheme."),
            12: ("foreign trips, medical bills, losses you do not see, and lending", "Move savings out of your spending account on the day money arrives; give no loans.")}
GROW_HOW = {1: "Raise your own rate first: one new skill each year that you can charge for.",
            2: "Send a fixed share to savings the day money arrives, before any spend.",
            3: "Make one selling routine (calls, posts, follow-ups) and keep it weekly.",
            4: "Buy only in the buying months, with savings, and let the asset pay rent.",
            5: "Put the long-term share in an index fund or PPF every month and do not touch it.",
            6: "Take paid service work and charge per problem solved.",
            7: "Look for repeat clients and written yearly contracts.",
            8: "Keep insurance and paperwork clean so other people's money reaches you on time.",
            9: "Stay close to one senior who can give you bigger work.",
            10: "Ask for the bigger post or role in your good periods, not the bad ones.",
            11: "Keep your old clients and contacts warm; most repeat money comes from them.",
            12: "Open one channel that earns from far away (export, online clients) and keep it small and steady."}


SAY = {"Grow": "Money can grow", "Clear": "Money in, dues out", "Build": "Steady saving", "Guard": "Outflow rises"}


def _lords(rules, h): return [p for p, hs in rules.items() if h in hs and p not in ("Rahu", "Ketu")]


def money_pages(*, work=None, P, house, rules, SHORT, ad_info, P_money, score5, fmt, stages, RD, plan, join):
    """Returns a list of report pages. P_money: monthly money/debt percentile (0-100, own 50 years)."""
    inflow, leaks, seen_in, seen_out = [], [], set(), set()
    def add_in(planet, why):
        h = house[planet]
        if h in seen_in: return
        seen_in.add(h)
        inflow.append([f"<b>{IN_VIA[h][0].upper() + IN_VIA[h][1:]}</b>", why + f" So money comes through {IN_VIA[h]}.", GROW_HOW[h]])
    for p in _lords(rules, 2): add_in(p, f"{p} looks after your earnings and sits with {SHORT[house[p]]}.")
    for p in _lords(rules, 11): add_in(p, f"{p} looks after your gains and sits with {SHORT[house[p]]}.")
    for p, h in house.items():
        if h in (2, 11) and p in P and p not in ("Rahu", "Ketu"): add_in(p, f"{p} sits with {SHORT[h]}, which keeps that house busy with money.")
    if "Jupiter" in house: add_in("Jupiter", f"Jupiter, the natural planet of wealth, sits with {SHORT[house['Jupiter']]}.")

    def add_out(planet, why):
        h = house[planet]
        if h in seen_out: return
        seen_out.add(h)
        where, stop = LEAK_VIA[h]
        leaks.append([f"<b>{where[0].upper() + where[1:]}</b>", why + f" This does not mean costs will beat income: it names the one place where extra spending usually goes, so you can watch that spot first.", stop])
    for p in _lords(rules, 12): add_out(p, f"{p} looks after your spending and sits with {SHORT[house[p]]}.")
    for p in _lords(rules, 8): add_out(p, f"{p} looks after sudden events and sits with {SHORT[house[p]]}.")
    for p in _lords(rules, 6): add_out(p, f"{p} looks after loans and disputes and sits with {SHORT[house[p]]}.")
    for p in ("Rahu",):
        if p in house: add_out(p, f"Rahu, which makes things look bigger than they are, sits with {SHORT[house[p]]}.")
    for p, h in house.items():
        if h in (8, 12) and p in P: add_out(p, f"{p} sits with {SHORT[h]}, which pulls money towards it.")

    # sub-periods: role by what the sub-lord does in this chart, score by the engine's money/debt month scores
    rows, push, guard = [], [], []
    for md, ad, a, z, ii, *_ in ad_info:
        s = score5(sum((P_money[i] + (work[i] if work else P_money[i])) / 2 for i in ii) / len(ii)) if ii else 3   # money and work together, so the two scores never point opposite ways
        r = set(rules.get(ad, [])) | {house.get(ad, 0)}
        gain, loss = bool(r & {2, 11}), bool(r & {6, 8, 12})
        if s >= 4 and not loss: role = "Grow"
        elif gain and s <= 2: role = "Clear"
        elif s <= 2: role = "Guard"
        else: role = "Build"
        h = house.get(ad, 0)
        nm = ("The " + ad) if ad in ("Sun", "Moon") else ad
        inside = f"Inside {md}'s years, " if md != ad else f"With {md} on both levels, "
        own = [SHORT[x] for x in rules.get(ad, []) if x in SHORT and x != h]
        also = f" (it also looks after {join(own)})" if own else ""
        ad = nm.replace("The ", "the ")
        if role == "Clear":
            t = f"{ad} works through {SHORT.get(h, 'your chart')}{also}: money comes in, but old dues and costs take most of it. Use every extra to close loans, highest interest first."
        elif role == "Grow":
            t = f"{ad} works through {SHORT.get(h, 'your chart')}{also}, and money is easier than usual. Push income through {IN_VIA.get(h, 'your main work')}; save the extra, do not raise your monthly spend."
            push.append(f"{fmt(a)} to {fmt(z)}")
        elif role == "Guard":
            where = LEAK_VIA.get(h, LEAK_VIA[12])[0]
            t = f"{ad} works through {SHORT.get(h, 'your chart')}{also}, and outflow rises, mostly through {where}. Freeze new loans and big buys; pay down dues from the reserve."
            guard.append(f"{fmt(a)} to {fmt(z)}")
        else:
            t = f"{ad} works through {SHORT.get(h, 'your chart')}{also}: money is steady, neither easy nor hard. Keep the monthly saving and add to long-term assets" + (f", and watch outflow through {LEAK_VIA[h][0]}; any big buy only in a buying month, with savings." if loss and h in LEAK_VIA else ".")
        t = inside + t
        t = (RD.get(f"{md}/{nm.replace('The ', '')}") or {}).get("money") or t
        du = plan.get("debt_until")
        if du and a.year < du: t += f" Keep paying the debt; target fully clear by {du}."
        elif du and role == "Clear": t = t.replace("Use every extra to close loans, highest interest first.", "The old debt should be closed by now: keep it at zero and put the extra into savings.")
        rows.append([f"{fmt(a)} to {fmt(z)}", f"{md} / {nm.replace('The ', '')}", f"<b>{SAY[role]}</b>: {s} out of 5", t])

    build = []
    for k, s_ in enumerate(stages):
        step = ["First: term life and family health insurance, a cash reserve of 3 months of costs, then close the costliest loan.",
                "Next: clear all loans, grow the reserve to 6 months, and start a fixed monthly long-term saving.",
                "Then buy one asset that earns (land, shop, rent) in a buying month, paid with savings.",
                "Then protect what is built: a will, nominees on every account, and higher insurance cover.",
                "Live on the income of the assets, not on the assets.",
                "Hand over the running of money to people you trust, on paper, and keep enough in your own name for your needs."][min(k, 5)]
        build.append([f"{s_['from']} to {s_['to']}", f"<b>{s_['title']}</b>", step])

    pages = [{"kick": "Money map", "title": "Where your money comes from, and where it leaks",
              "lead": "Read from the houses that look after earnings and gains (2nd, 11th) and those that look after spending, sudden events and loans (12th, 8th, 6th). No rupee amounts: a chart shows the channels and the timing, not the size.",
              "blocks": [{"type": "table", "head": ["Inflow channel", "Why, in your chart", "How to grow it"], "widths": [120, None, 170], "font": 8.8, "rows": inflow},
                         {"type": "table", "head": ["Where it leaks", "Why, in your chart", "How to block it"], "widths": [120, None, 170], "font": 8.8, "rows": leaks}]}]
    for k in range(0, len(rows), 8):
        pages.append({"kick": "Money over 50 years", "title": "When money grows, when to guard it" + (" (cont.)" if k else ""),
                      "lead": "" if k else "The money column says what each period does to your money. One money score out of 5 per period, against your own 50 years.",
                      "blocks": [{"type": "table", "head": ["Dates", "Period", "Money", "Why, and what to do"], "widths": [110, 75, 80, None], "font": 8.6, "rows": rows[k:k + 8]}]})
    pages.append({"kick": "Build-up", "title": "How to build money, stage by stage",
                  "blocks": [{"type": "table", "head": ["Stage dates", "Stage", "Money step"], "widths": [110, 150, None], "rows": build},
                             {"type": "list", "items": [
                                 "Growth periods: " + (", ".join(push[:6]) or "none marked"),
                                 "Guard periods: " + (", ".join(guard[:6]) or "none marked"),
                                 "Order for every rupee saved: insurance first, then a 3-month reserve, then the costliest loan, then the monthly long-term saving, and only then an asset.",
                                 "Every month: savings leave the spending account on the day money arrives, before any spend.",
                                 "Never: guarantor signatures, lending without paper, trading tips, group schemes."]}]})
    return pages
