"""Money map pages for the 50-year path reports.

Where money comes in, where extra spending goes, and what each period does to money. No rupee amounts.
Owner, 14 Dec 2026: only what a rule says. Every sentence goes through S(rule_id, text) (rules/path_rules.py):
  MONEY.channels   2nd/11th lords and planets in 2/11 = inflow; 6th/8th/12th lords, planets in 8/12 and Rahu = outflow
  ENG.money_role   the period's money score + the sub-period lord's link to gain (2/11) or loss (6/8/12)
The old "how to grow / how to block / build-up steps" lines (PPF, insurance, 7-day wait) came from no chart rule and were removed.
"""

# what a house brings money through (BPHS house significations)
IN_VIA = {1: "your own name and the work you do with your own hands",
          2: "salary, savings and family money",
          3: "selling, writing, short trips and your own push",
          4: "home, land, vehicles and your mother's side",
          5: "your ideas, teaching, advice and long-term investing",
          6: "service work and fixing problems for others",
          7: "clients, partners and contracts",
          8: "insurance, inheritance, research and other people's money",
          9: "bosses, mentors, father's side and long-distance work",
          10: "your post, your rank and your public work",
          11: "your network, elder siblings, bonuses and repeat clients",
          12: "foreign clients, far places and back-office work"}
# where extra spending goes when a loss planet works through a house (BPHS house significations)
LEAK_VIA = {1: "spending on yourself: looks, gadgets, sudden plans",
            2: "family spending and money promised casually",
            3: "travel, phones, siblings and small daily outflows",
            4: "house repairs, vehicles and comfort upgrades",
            5: "speculation, children's wants and hobbies",
            6: "loans, interest, disputes and illness bills",
            7: "partners, joint deals and clients who do not pay",
            8: "sudden events, hidden charges, tax and penalties",
            9: "long travel, religious giving and helping elders",
            10: "work costs and keeping up a position",
            11: "friends' schemes and group investments",
            12: "foreign trips, medical bills, losses you do not see, and lending"}
SAY = {"Grow": "Money can grow", "Clear": "Money in, dues out", "Build": "Steady", "Guard": "Outflow rises"}


def _lords(rules, h): return [p for p, hs in rules.items() if h in hs and p not in ("Rahu", "Ketu")]


WEALTH_NAMES = {"earning": "Earning", "surplus": "What stays after normal spending", "protection": "Protection from sudden losses",
                "debt_creation": "Tendency to take on debt", "debt_recovery": "Clearing debts", "retention": "Keeping and building savings",
                "asset_creation": "Building home, land and vehicles", "asset_preservation": "Keeping those assets",
                "asset_appreciation": "Assets rising in value", "asset_access": "How easily assets can be sold or used"}


def wealth_rows(S, w):
    """One row per wealth reading (engine/wealth.py), each with its band, its place among random charts and its first reason."""
    rows = []
    rel = w.get("relative") or {}
    for d, name in WEALTH_NAMES.items():
        band = w["ratings"].get(d, "Unknown")
        if band == "Unknown":
            why = w.get("unknown_dims", {}).get(d, "not in the texts")
            rows.append([f"<b>{S('MONEY.wealth', name)}</b>", S("MONEY.wealth", "Unknown"), S("MONEY.wealth", "The texts we hold do not speak to this, so the chart is not read for it.")])
            continue
        place = (rel.get(d) or ["", None])[0]
        items = w["evidence"].get(d, [])
        first = items[0]["text"] if items else "no rule applies to this chart"
        rows.append([f"<b>{S('MONEY.wealth', name)}</b>", S("MONEY.wealth", f"{band}" + (f", {place}" if place and place != "no indication" else "")),
                     S("MONEY.wealth", first[0].upper() + first[1:] + ".")])
    return rows


def money_pages(*, S, work, P, house, rules, SHORT, ad_info, P_money, score5, fmt, join, wealth=None):
    """Returns report pages. P_money: monthly money/debt percentile (0-100, own 50 years)."""
    inflow, leaks, seen_in, seen_out = [], [], set(), set()
    def periods_of(pl):
        return ", ".join(f"{fmt(a)} to {fmt(z)}" for md, ad, a, z, *_ in ad_info if ad == pl)[:200] or "-"
    def add_in(planet, why):
        h = house[planet]
        if h in seen_in: return
        seen_in.add(h)
        inflow.append([f"<b>{S('MONEY.channels', IN_VIA[h][0].upper() + IN_VIA[h][1:])}</b>", S("MONEY.channels", why + f" So money comes through {IN_VIA[h]}."), periods_of(planet)])
    for p in _lords(rules, 2): add_in(p, f"{p} looks after your earnings and sits with {SHORT[house[p]]}.")
    for p in _lords(rules, 11): add_in(p, f"{p} looks after your gains and sits with {SHORT[house[p]]}.")
    for p, h in house.items():
        if h in (2, 11) and p in P and p not in ("Rahu", "Ketu"): add_in(p, f"{p} sits with {SHORT[h]}, which keeps that house busy with money.")

    def add_out(planet, why):
        h = house[planet]
        if h in seen_out: return
        seen_out.add(h)
        leaks.append([f"<b>{S('MONEY.channels', LEAK_VIA[h][0].upper() + LEAK_VIA[h][1:])}</b>", S("MONEY.channels", why + f" Extra spending usually goes to {LEAK_VIA[h]}."), periods_of(planet)])
    for p in _lords(rules, 12): add_out(p, f"{p} looks after your spending and sits with {SHORT[house[p]]}.")
    for p in _lords(rules, 8): add_out(p, f"{p} looks after sudden events and sits with {SHORT[house[p]]}.")
    for p in _lords(rules, 6): add_out(p, f"{p} looks after loans and disputes and sits with {SHORT[house[p]]}.")
    if "Rahu" in house: add_out("Rahu", f"Rahu, which makes things look bigger than they are, sits with {SHORT[house['Rahu']]}.")
    for p, h in house.items():
        if h in (8, 12) and p in P: add_out(p, f"{p} sits with {SHORT[h]}, which pulls money towards it.")

    rows = []
    for md, ad, a, z, ii, *_ in ad_info:
        s = score5(sum((P_money[i] + work[i]) / 2 for i in ii) / len(ii)) if ii else 3
        r = set(rules.get(ad, [])) | {house.get(ad, 0)}
        gain, loss = bool(r & {2, 11}), bool(r & {6, 8, 12})
        role = "Grow" if s >= 4 and not loss else "Clear" if gain and s <= 2 else "Guard" if s <= 2 else "Build"
        h = house.get(ad, 0)
        if role == "Clear":
            t = f"{ad} is linked to gains, but the money score is low: money comes in and dues and costs take most of it. Use the extra to close dues."
        elif role == "Grow":
            t = f"{ad} has no link to a house of loss and the money score is high: money is easier than usual. Save the extra."
        elif role == "Guard":
            t = f"The money score is low: outflow rises, mostly through {LEAK_VIA.get(h, LEAK_VIA[12])}. No new loan and no big purchase."
        else:
            t = "Money is steady, neither easy nor hard." + (f" {ad} is linked to a house of loss: watch {LEAK_VIA[h]}." if loss and h in LEAK_VIA else "")
        rows.append([f"{fmt(a)} to {fmt(z)}", f"{md} / {ad}", f"<b>{SAY[role]}</b>: {s} out of 5", S("ENG.money_role", t)])

    pages = [{"kick": "Money map", "title": "Where your money comes from, and where extra spending goes",
              "lead": S("MONEY.channels", "Read from the houses that look after earnings and gains (2nd, 11th) and those that look after loans, sudden events and spending (6th, 8th, 12th).") + " " + S("OWNER.no_rupees", "No rupee amounts: a chart shows the channels and the timing, not the size."),
              "blocks": [{"type": "table", "head": ["Inflow channel", "Why, in your chart", "Periods of that planet"], "widths": [120, None, 170], "font": 8.6, "rows": inflow},
                         {"type": "table", "head": ["Where extra spending goes", "Why, in your chart", "Periods of that planet"], "widths": [120, None, 170], "font": 8.6, "rows": leaks}]}]
    if wealth:
        pages.append({"kick": "Money map", "title": "Earning, keeping and building, read separately",
                      "lead": S("MONEY.wealth", "Each part has its own reading; they are never added into one number. 'Above most charts' and 'below most charts' compare with 3,000 random charts."),
                      "blocks": [{"type": "table", "head": ["Part", "Reading", "Main reason in your chart"], "widths": [150, 150, None], "font": 8.6,
                                  "rows": wealth_rows(S, wealth)}]})
    for k in range(0, len(rows), 7):
        pages.append({"kick": "Money over 50 years", "title": "What each period does to money" + (" (cont.)" if k else ""),
                      "lead": "" if k else S("REPORT.explain", "One money score out of 5 per period, against your own 50 years."),
                      "blocks": [{"type": "table", "head": ["Dates", "Period", "Money", "Why, and what to do"], "widths": [110, 75, 90, None], "font": 8.6, "rows": rows[k:k + 7]}]})
    return pages
