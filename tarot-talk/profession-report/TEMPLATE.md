# Profession & 50-year life-path report: template

Write the pages as `content.json`; the format is in `design.py`. Every number, date, verdict and band comes from `pack.json`, never from memory or from the chat. The page kicks in **bold** are required, and `checks.py` looks for them.

The language is plain. A 14-year-old should understand every sentence. Each astro term gets its meaning in brackets the first time it appears. Hindi or English is the client's choice.

| # | Kick | What the page must hold |
|---|---|---|
| 1 | (cover) | Title, the person's name, the date. No birth details on the cover. |
| 2 | **The answer** | First the work characteristics that hold (`pack.robust.traits_supported`), then the occupations that hold at every birth time and reading (`pack.robust.stable_good`), unordered: there is no first choice (part 4). Say which rest on an optional convention layer (`pack.robust.depends_on_layer`). If nothing holds, say the chart cannot be relied on for a career choice. Never decimals. Give the job-to-own-work timing as **gates** (`pack.gates`), plus the period that makes it easier. |
| 3 | **Two ways** (or "One way") | Show equal ways as equal (2 if 2, 1 if 1). Add the "if X by year Y, switch" decision rule and the two fallbacks. |
| 4 | **Debt plan** (only if debt) | Legal deadlines first. Talk, then sign, then pay, then get letters. Use the chart's periods only to choose between otherwise equal dates. Cover the payment order, settlement terms in writing, "settled" vs "closed" on the credit report, the cooling period, scams, and the family money plan. |
| 5 | **Money plan** | Saving share by phase (from `year_plan` levels), emergency fund vs debt order, insurance, the child's education fund from `year_plan` child notes, retirement in today's rupees. Long-term diversified investing is not share trading. |
| 6 | **Family** | Spouse: no blame; ask for her own view and consent. Children: school calendar. Parents: care costs. Health: care only (sleep, activity, check-ups), never a prediction. |
| 7 | **Every kind of work** | All kinds of work in `career_fit` with their verdict and plain reason. A way of working never changes an occupation's verdict: show its cautions (stock, capital, debts) on that way only (`pack.arrangements`, `way_detail`). D10 is an optional convention layer, off by default. Add licences (RERA, GST Rule 83, CA-only work), the employer's side-work clause, and the tax route. |
| 8 | **The 50-year curve** | `chart: life_curve`, plus a table of phases. A year called "good" or "best" must name any careful transit it overlaps. |
| 9 | **All nine planets** | One row per planet: its place in the chart, what it means for work, and when it matters. Include its helpers and harmers and dispositor chain (`career_fit.profile.interactions`, shown, never scored), lunar yogas, and D10 dignity marked as convention. If a varga lagna flips within ±5 minutes, say so. |
| 10-12 | **Year by year** | One row per year from `year_plan`: action tags, flags with their notes (Sade Sati phase, which Saturn return), and property months. BUY only where `year_plan` says BUY. |
| 13 | **Scenarios** | Worst, likely and best cases, a "this week" checklist, scams to watch for, the birth-time note. |
| 14 | **Outside check** | What ChatGPT and Gemini (or another outside reviewer) said. Mark each point right or wrong, with what changed. |
| 15 | **How we checked** | Weights, re-tests (win % from `pack.bands`), coverage count, and limits: astrology timing is not proven to beat chance, so treat this as guidance. Then the CTA. |

## Words and safety
- No fate ("you will"), no fear, no gems, costly pujas or yantras.
- No predictions of death, illness, accident, divorce or pregnancy.
- Never advise borrowing because a period looks good.
- The CTA stays as printed: WhatsApp 70429 07118, guidance from ₹99.
