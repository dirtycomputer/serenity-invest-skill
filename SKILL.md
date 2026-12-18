---
name: serenity-invest-skill
description: >-
  Conduct supply-chain bottleneck investment research for high-growth themes.
  Use when mapping industry value chains as DAGs, scoring upstream chokepoints,
  identifying non-obvious listed suppliers, validating company exposure with
  primary evidence, or building research watchlists with disconfirmation signals.
license: MIT
compatibility: >-
  Agent Skills compatible (Claude Code, OpenAI Codex, Antigravity). Core workflow
  and Python scoring scripts run offline with the standard library only; current
  prices, filings, holdings, and news require web or market-data tools.
metadata:
  version: "1.1.0"
  maintainer: "xiaowei"
  domain: "investment-research"
---

# Serenity Invest Skill

## Purpose

Perform **supply-chain bottleneck investment research**: start from an explosive demand trend, work backward through the supply chain to find upstream nodes with low supply elasticity, map those chokepoints to listed companies, verify real financial exposure, and produce an evidence-graded research watchlist with disconfirmation signals.

Always frame outputs as **research screens and candidates**, never personalized financial advice, price targets, or buy/sell calls.

## Language & Posture

- Write analysis outputs in the **same language as the user's request** while preserving exact company names, tickers, exchange codes, and primary-source terminology.
- Separate **verified facts**, **analytical inference**, and **open questions**.
- When current prices, valuations, filings, orders, policy, or disclosed holdings matter, verify with fresh sources first; if live data tools are unavailable, state clearly what remains unverified.

## When to Use

Activate when the user asks for:

- "Serenity" style, chokepoint, bottleneck, picks-and-shovels, or hidden upstream supply-chain investment research.
- Industries or listed companies that benefit if a demand theme (e.g., AI infrastructure, robotics, GLP-1, grid equipment, defense, space, batteries, synthetic biology) scales rapidly.
- Mapping downstream demand backward to scarce materials, equipment, testing, certification, or infrastructure constraints.
- Screening companies under market, board, liquidity, or exposure constraints, or auditing a disclosed/rumored holding list against a bottleneck thesis.

Do **not** use for:

- Day-trading signals, technical-analysis-only requests, or short-term price predictions.
- Personalized portfolio allocation, suitability, tax, or legal advice.
- Non-public / insider information requests.

## Core Thesis

Answer seven questions in order:

1. What demand shock could grow faster than consensus expects?
2. What must physically, operationally, or legally scale to meet that demand?
3. Which supply-chain nodes have the lowest supply elasticity?
4. Which nodes face long expansion lags, strict qualification, high capex, low yields, or supplier concentration?
5. Which listed companies control those nodes?
6. Is each company's exposure large enough to move consolidated revenue, margins, or valuation?
7. What concrete evidence would prove the thesis wrong?

> Rule of thumb: Do not buy the narrative alone. Find what becomes genuinely scarce if the narrative comes true.

## Workflow

### 1. Define the Demand Shock

Capture four minimum fields before mapping the chain:

- **End market / theme** and specific adoption catalyst.
- **Demand driver** (technology breakthrough, capex cycle, cost curve, policy/regulation, defense, demographics, medical/consumer adoption).
- **Time horizon** (immediate, 6–18 months, 1–3 years, 3–5+ years).
- **Starting evidence quality** (primary filings/official statistics vs. industry reports vs. market narrative).

### 2. Build the Supply-Chain DAG

Model the industry as a **directed acyclic graph (DAG)** rather than a flat list. Default layers:

1. End demand and applications
2. Systems / OEMs
3. Modules and subsystems
4. Critical components
5. Materials, specialty chemicals, substrates, and test/process equipment
6. Infrastructure, power, water, land, and regulatory/certification gates

Drill upstream until concrete physical, qualification, equipment, or single/few-source constraints appear. See [supply-chain-dag.mmd](./assets/supply-chain-dag.mmd) for the structural pattern.

### 3. Score Bottleneck Nodes

Score each candidate node from `1` to `5` across eight dimensions using the anchors in [references/framework.md](./references/framework.md):

`demand_acceleration` (0.18), `supply_inelasticity` (0.18), `expansion_lag` (0.14), `supplier_concentration` (0.14), `qualification_difficulty` (0.12), `technical_difficulty` (0.10), `pricing_power` (0.08), `capital_intensity` (0.06).

```text
Bottleneck Pressure Score (0-100) = round(100 * weighted_sum / 5, 1)
```

| Score | Rating | Action |
|---:|---|---|
| 85.0–100.0 | Severe chokepoint | Priority node for company mapping |
| 70.0–84.9 | Strong bottleneck | Map to companies and verify exposure |
| 55.0–69.9 | Moderate bottleneck | Keep only if thesis tightens |
| 40.0–54.9 | Related / elastic | Usually too competitive |
| < 40.0 | Not a bottleneck | Exclude from bottleneck thesis |

Optional deterministic calculation:

```bash
python3 scripts/score_bottlenecks.py <nodes.csv> --format markdown
```

### 4. Map Bottleneck Nodes to Companies

For high-scoring nodes (`>= 70.0`), map listed companies across three levels:

| Level | Profile | Typical Trade-off |
|---|---|---|
| Level 1 | Obvious leaders / end-market winners | High certainty, lower awareness gap |
| Level 2 | Critical component / module suppliers | Strong leverage if segment exposure is material |
| Level 3 | Materials, equipment, testing, infrastructure, qualification gatekeepers | Most Serenity-like when under-researched and scarce |

Reject companies that merely mention the theme in marketing or investor Q&A without a credible revenue path.

### 5. Verify Company Exposure

Validate each candidate against [references/evidence-checklist.md](./references/evidence-checklist.md) covering: revenue materiality, named customers/design wins, orders/backlog/utilization, capacity ramp, gross margin/ASP leverage, substitution risk, financial quality, and market awareness/valuation.

Map verification strength directly to `evidence_quality` (`5–4 = High`, `3 = Medium`, `2 = Low`, `1 = Unverified`). Never assert a customer-supplier link unless backed by a cited source; otherwise label it explicitly as unverified inference.

### 6. Score Company Opportunity

Convert the matched node score linearly to `node_quality_scaled_1_to_5 = clamp(bottleneck_pressure_score / 20, 1.0, 5.0)`, then score each company (`1–5` per factor, `0–25` for `risk_penalty` per [references/risk-controls.md](./references/risk-controls.md)):

`node_quality_scaled_1_to_5` (0.25), `revenue_exposure` (0.20), `evidence_quality` (0.18), `awareness_gap` (0.14), `operating_leverage` (0.10), `financial_quality` (0.08), `liquidity_fit` (0.05).

```text
Company Opportunity Score (0-100) = round(max(0, 100 * weighted_sum / 5 - risk_penalty), 1)
```

Unified candidate tiers (used identically across reports and scripts):

| Score | Tier | Requirement & Meaning |
|---:|---|---|
| 75.0–100.0 | **Tier A** — High-conviction candidate | Requires `evidence_quality >= 3` (if `< 3`, cap at Tier B) |
| 60.0–74.9 | **Tier B** — Watchlist candidate | Strong node; company evidence, exposure, or valuation needs work |
| 45.0–59.9 | **Tier C** — Speculative / crowded | Real link, but weak materiality, thin proof, or fully priced |
| < 45.0 | **Exclude** | Concept-only, immaterial exposure, or unmitigated red flags |

Optional deterministic calculation chained directly from bottleneck scores:

```bash
python3 scripts/score_companies.py <companies.csv> --bottlenecks <nodes.csv> --format markdown
```

### 7. Produce the Output

Structure the final report using [references/output-templates.md](./references/output-templates.md):

1. Demand shock thesis (with explicit non-advice framing)
2. Supply-chain DAG (table or Mermaid)
3. Ranked bottleneck nodes with scores and scarcity drivers
4. Company mapping and evidence table (with source quality tags)
5. Unified Tier A / B / C / Exclude summary
6. Key risks, red flags, and **disconfirmation signals**
7. Concrete follow-up indicators to monitor

## Pre-Delivery Self-Check

Before finalizing an investment research output, verify every item:

- [ ] Current market/company claims are backed by fresh cited sources (or explicitly flagged as unverified/date-sensitive).
- [ ] Facts are cleanly separated from analytical inference.
- [ ] No buy/sell/hold recommendations or guaranteed return language appear.
- [ ] Candidate tiers follow the unified Tier A / B / C / Exclude rubric and respect the `evidence_quality >= 3` gate for Tier A.
- [ ] Small-cap or illiquid candidates include explicit volatility, liquidity, and evidence-fragility warnings.
- [ ] Concrete disconfirmation signals and monitoring indicators are included.

## File References

Load only what is needed for the current task:

- [references/framework.md](./references/framework.md) — 1–5 scoring anchors for bottleneck and company factors, DAG layers, and chokepoint diagnostic questions.
- [references/evidence-checklist.md](./references/evidence-checklist.md) — Source hierarchy, cross-market filing equivalents, verification table, and confidence mapping.
- [references/output-templates.md](./references/output-templates.md) — Standard Markdown report, watchlist, tiering, and monitoring templates.
- [references/risk-controls.md](./references/risk-controls.md) — Quantified 0–25 risk-penalty rubric, disqualifying red flags, and disconfirmation examples.
- [examples/ai-infrastructure-example.md](./examples/ai-infrastructure-example.md) — Complete end-to-end worked example (illustrative archetypes).
- [examples/robotics-example.md](./examples/robotics-example.md) — Structured humanoid robotics bottleneck walkthrough.
- [examples/example-prompts.md](./examples/example-prompts.md) — Reusable prompt patterns.
- [scripts/score_bottlenecks.py](./scripts/score_bottlenecks.py) — Deterministic CSV/Markdown bottleneck scorer.
- [scripts/score_companies.py](./scripts/score_companies.py) — Deterministic CSV/Markdown company scorer with `--bottlenecks` linkage.
- [scripts/validate_skill.py](./scripts/validate_skill.py) — Skill folder and reference integrity validator.
