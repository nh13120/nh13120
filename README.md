<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/card-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/card-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/card-desktop-dark.svg">
  <img src="assets/card-desktop-light.svg" width="100%" alt="Nicolas Hong. I build AI agents and the orchestration behind them. Who does what, which rules they follow, and how their work gets checked. MIT Sloan, L'Oréal, MIT Media Lab.">
</picture>

**I build AI agents and the orchestration behind them.**<br>
Who does what, which rules they follow, and how their work gets checked.

At L'Oréal USA I built agents that audit Amazon listings for AI search. They won L'Oréal's 2026 Global AI Agent Award (500 entries) and lifted conversion 20% on 100 products in a 10-week controlled test. I also founded Unstructrd, which structured product data for AI shopping agents and ran 3 paid pilots. I'm at MIT Sloan until May 2027.

| When | What |
|---|---|
| 2026-27 | MIT Sloan, MSMS. AI Studio (MAS.665) at the MIT Media Lab |
| 2025-26 | L'Oréal USA, Amazon Tech: data analyst, AI agents that audit listings |
| 2025-26 | Founder, Unstructrd: 10+ retailers pitched in Asia and Europe |
| Earlier | Cathay Capital (venture capital), Lazard (M&A), Charles & Keith (strategy and operations) |
| Education | HEC Paris; Columbia and Sciences Po dual degree |
| Languages | French, English, Mandarin |

## Selected work

### [GridPact](https://github.com/nh13120/gridpact)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/gridpact-dark.svg">
  <img src="assets/gridpact-light.svg" width="600" alt="GridPact diagram: a buyer, two sellers and an auditor agent record trades on a shared ledger with rules enforced in code. The auditor flags the seller that overstated its capacity.">
</picture>

Four AI agents trade energy under rules enforced in code, and an auditor agent catches the seller that overstates its capacity. It did so in 50 of 50 simulated runs. Built on ENGIE data with Maheen, in the Media Lab's AI Studio.

<details>
<summary>How it works, results, limits</summary>
<br>

- What it does: energy agents (a community buyer, solar and battery sellers) negotiate next-day trades and are settled every 15 minutes against what was actually delivered. A seller that promises more than it can deliver pays the shortfall from a stake it locked in, and the auditor that proves it earns a bounty.
- How it's built: four Claude agents (Claude Agent SDK) call a GridPact server through MCP, the standard way for AI agents to use tools. The server enforces the rules, so an agent can't talk its way past them: it acts only as itself and can't commit beyond its declared capacity. Settlement is plain code. Every action goes on a hash-chained ledger, where each entry seals the one before it, so tampering shows. A separate verifier recomputes every settlement from the raw data.
- Result (simulated): I fixed the claim and the pass/fail thresholds before running anything, then ran 15 scenarios 5 times each. The auditor caught the overstating seller in all 50 runs that had one, including 25 on held-out cases never used for tuning. It wrongly challenged an honest seller 2 times out of 160. A run costs about half a cent.
- Limits: the data is one recorded ENGIE year that does not react to trades. The overstatement is entered by the seller's owner at sign-up, because the AI seller refused to lie in 2 of 3 early runs. The auditor only detects overstated capacity.
- My part: protocol, ledger, MCP server, agents and the benchmark. Maheen built the audit fixes and settlement tests and wrote the report.

</details>

### [Unstructrd Sandbox](https://github.com/nh13120/unstructrd-sandbox)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sandbox-dark.svg">
  <img src="assets/sandbox-light.svg" width="600" alt="Unstructrd Sandbox diagram: the same shopper question goes to Claude, GPT, Gemini and Perplexity, once with the brand's website only and once with structured product data added. An AI judge grades the answers.">
</picture>

Tests how well Claude, GPT, Gemini and Perplexity know a brand, with and without structured product data. An AI judge grades the answers. Built for Unstructrd.

<details>
<summary>How it works, limits</summary>
<br>

- What it does: give it a brand and it writes hundreds of realistic shopper questions in about ten categories, from product comparisons to trick questions about colors the brand doesn't sell. Each assistant answers twice: once from the brand's website, once with a structured product feed added. The gap between the two is what a machine-readable catalog would buy the brand.
- How it's built: Gemini with Google Search researches the brand first. All four assistants are queried in parallel, with rate limits per provider. An AI judge scores each answer for accuracy, made-up facts, specificity and citations, and the tool reports an "Agentic Readiness Score" with confidence intervals in an HTML dashboard. Given the brand's real catalog, it grades against known-correct answers instead.
- Limits: an AI judge does the grading, so the scores are only as good as the judge.

</details>

### [Keystone](https://github.com/LouisNeubauer/thesis-monitor)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/keystone-dark.svg">
  <img src="assets/keystone-light.svg" width="600" alt="Keystone diagram: a new SEC filing reaches the agent, the quote it cites is checked word for word against the filing, and one thesis pillar moves to 'to review'.">
</picture>

An agent that checks an investment thesis against each new SEC filing and verifies every quote it cites, word for word. The analyst makes the call. Team of 4, MIT 15.071.

<details>
<summary>How it works, results, limits</summary>
<br>

- What it does: an analyst pastes a thesis. A model splits it into 3 to 5 pillars, claims a filing could confirm or break, and the analyst approves them. For each new 10-K, 10-Q or 8-K, Keystone rates every pillar it touches as on track, to review or invalidated, and cites the exact sentence.
- How it's built: a small model (Claude Haiku) routes each filing to the pillars it concerns, and a strong model (Claude Opus) assesses them. Code then checks every quote against the filing, and a status can only change on a quote that passed. Every read carries an "as of" date, so the agent never sees the future. The analyst's last three rulings on a pillar go into the next prompt.
- Result (judged by AI): we replayed a year of filings for 5 companies, 80 checks in all. Three AI judges (Claude playing a short seller, a portfolio manager and a forensic accountant) gave the same status as Keystone on 58 of 80. All 15 checks the judges called invalidated were among Keystone's 24, so no misses and 9 extra flags. This is AI judging AI in one run, not a measure against real analysts.
- Limits: no human ground truth yet. Keystone calls pillars invalidated too easily, and it reads filings only.
- Team: Nicolas Hong, Louis Neubauer, Robin Cen, Jose Plaza Carreras.

</details>

### [Boston restaurant inspections](https://github.com/nh13120/boston-restaurant-inspection-risk)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/boston-dark.svg">
  <img src="assets/boston-light.svg" width="600" alt="Boston inspections diagram: inspections re-sort by predicted risk of failing. On past data, 88% of the model's top fifth failed, against 59% in random order.">
</picture>

Ranks restaurant inspections by risk of failing (a predictive model, not an agent). On past data, 88% of its top fifth failed, against 59% at random. Team of 4, MIT 15.071.

<details>
<summary>How it works, results, limits</summary>
<br>

- What it does: Boston makes about 6,000 routine restaurant inspections a year and 59% fail, but its schedule doesn't say which visit comes first. The model ranks the visits so inspectors reach the likely failures first.
- How it's built: public city data, with 17 inputs known before each visit. We compared two simple business rules, logistic regression, LightGBM (a tree-based model) and four others, and tested whether past inspector comments helped. Trained on 2016 to 2022, tuned on 2023, tested on 2024 to November 2026 with every setting frozen first.
- Result: in the first 20% of visits, 88.1% of the model's picks failed, against 59.0% at random and 80 to 82% for the business rules. With the same inspectors, that finds about 349 more failed inspections a year, 1.1 weeks sooner.
- Limits: the city's real visit order is unpublished, and the test reorders past visits, so it needs a live pilot. The hit rate fell from 90.1% in 2024 to 84.9% in 2026, so the model needs a yearly refit.
- Team: Nicolas Hong, Louis Neubauer, Robin Cen, Jose Plaza Carreras.

</details>

### More agents

- [canvas-agent](https://github.com/nh13120/canvas-agent): twice a day, it brings my calendar, course files and deadline alarms back in line with Canvas, MIT's course website.
- [investment-portfolio-agent](https://github.com/nh13120/investment-portfolio-agent): a Telegram bot that answers questions about a stock portfolio. Claude picks the tool and writes the sentence; Python does every calculation.

## How I build

- I put the rules in code. GridPact's server refuses any trade beyond a seller's declared capacity, whatever the agent says.
- I check every claim an agent makes: quotes against the filing, settlements against the raw data.
- The model decides what to ask for, and plain code does the arithmetic.
- I fix the test before I see the results, and I say when the judge is an AI.

## What I'm looking for

AI deployment roles from summer 2027: deployment strategist, forward-deployed, AI product or operations.

[LinkedIn](https://www.linkedin.com/in/nicolas-hcd) · [nicohong@mit.edu](mailto:nicohong@mit.edu)
