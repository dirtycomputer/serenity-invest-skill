# End-to-End Worked Example: AI Infrastructure Bottlenecks

*Note: Company rows below use illustrative archetypes (`EHS`, `EOL`, `EOV`, `ECS`) synchronized with [sample_bottleneck_nodes.csv](../assets/sample_bottleneck_nodes.csv) and [sample_company_scores.csv](../assets/sample_company_scores.csv) so the example stays date-independent and reproducible. In live research, replace archetypes with dated, primary-source verified public companies.*

## 1. Thesis Summary

Hyperscaler AI training and inference capex could create a multi-year demand shock across data-center hardware and utilities over a **1–3 year** horizon. Rather than focusing solely on flagship GPU designers, the most Serenity-style research areas are **advanced packaging**, **HBM memory**, **grid power equipment**, and **800G/1.6T optical interconnect components**, because they combine low short-term supply elasticity, multi-quarter capacity lags, and strict customer qualification.

*Scope note: This is a structured research workflow demonstration, not personalized financial advice or a buy/sell recommendation.*

## 2. Supply-Chain DAG

| Layer | Node | Depends On | Bottleneck Hypothesis | Scarcity Signal to Track |
|---|---|---|---|---|
| End demand | AI training & inference workloads | Hyperscaler capex, model adoption | Demand catalyst rather than physical chokepoint | Cloud capex guidance, token volume |
| System / OEM | AI server racks | Accelerators, interconnects, cooling, power | Assembly scales faster than scarce silicon & power | Rack shipment lead times |
| Module | Optical transceivers (800G/1.6T) | Lasers, DSPs, optical engines, test gear | High-speed laser and testing bottlenecks | Module ASP, book-to-bill |
| Component | HBM memory & advanced packaging | Wafer capacity, bonders, substrates, yields | Concentrated oligopoly with yield and tool limits | Sold-out allocation, gross margin |
| Material / Equipment | Packaging substrates, specialty materials, burn-in testers | Chemical purity, specialty glass, qualification | Level 3 hidden chokepoints with tiny BOM share | Qualification wins, utilization |
| Infrastructure / Regulation | Grid power equipment & utility interconnects | Transformers, switchgear, permitting | 2–4 year transformer lead times delay cluster power-on | Utility queue backlog, backlog-to-sales |

## 3. Bottleneck Ranking

Reproduced via `python3 scripts/score_bottlenecks.py assets/sample_bottleneck_nodes.csv --format markdown`:

| Rank | Node | Bottleneck Score | Rating | Key Scarcity Driver | Expansion Lag | Evidence Needed |
|---:|---|---:|---|---|---|---|
| 1 | Advanced packaging | 98.4 | Severe chokepoint | Concentrated leading-edge capacity, substrate & bonder limits | 18–36 months | Foundry capacity expansion plans, utilization, substrate lead times |
| 2 | HBM memory | 97.6 | Severe chokepoint | 3-player oligopoly, stacking yield drag, high wafer consumption | 18–24 months | Annual supply allocation comments, HBM ASP & bit-growth guidance |
| 3 | Grid power equipment | 84.4 | Strong bottleneck | Long transformer manufacturing lead times and utility certification | 24–48 months | Multi-year backlog, book-to-bill, grain-oriented steel supply |
| 4 | Optical interconnect components | 81.6 | Strong bottleneck | High-speed laser yields (EML/CW), optical engines, test capacity | 12–18 months | Named hyperscaler design wins, 800G/1.6T shipment mix |
| 5 | AI application software | 38.0 | Not a bottleneck | Low physical elasticity constraints; rapid competitive entry | < 6 months | Excluded from physical bottleneck thesis |

## 4. Company Watchlist & Evidence Matrix (Illustrative Archetypes)

Reproduced via `python3 scripts/score_companies.py assets/sample_company_scores.csv --bottlenecks assets/sample_bottleneck_nodes.csv --sync-node-quality --format markdown`:

| Company | Ticker | Node | Level | Node Quality | Evidence | Risk Penalty | Opportunity Score | Tier | Rationale & Key Risk |
|---|---|---|---|---:|---:|---:|---:|---|---|
| Example Hidden Supplier | EHS | Advanced packaging | Level 3 | 4.92 | 4 (High) | 5 | 81.4 | **Tier A** — High-conviction candidate | Primary filings confirm >40% segment exposure to packaging materials/tools; low analyst coverage. Risk: customer concentration (`-3`) + modest liquidity (`-2`). |
| Example Obvious Leader | EOL | HBM memory | Level 1/2 | 4.88 | 4 (High) | 10 | 73.8 | **Tier B** — Watchlist candidate | Dominant HBM exposure with strong order visibility, but widely owned with elevated valuation (`-6`) and future industry capex risk (`-4`). |
| Example Early Optical Vendor | EOV | Optical interconnect components | Level 2 | 4.08 | 2 (Low) | 10 | 54.6 | **Tier C** — Speculative / crowded | Sampling 800G components, but revenue materiality is unquantified (`-5`), customer qualification incomplete (`-3`), and balance sheet tighter (`-2`). |
| Example Concept Stock | ECS | AI application software | Level 1 | 1.90 | 2 (Low) | 12 | 31.1 | **Exclude** | Narrative-driven AI exposure on a non-bottleneck node; unverified revenue (`-6`), crowded hype (`-4`), weak financials (`-2`). |

## 5. Unified Tier Summary

| Tier | Score Band & Gate | Candidates | Action |
|---|---|---|---|
| **Tier A** | 75.0–100.0 & `evidence_quality >= 3` | Example Hidden Supplier (`EHS`, 81.4) | Deep-dive primary filings, customer concentration, and capacity ramp cadence |
| **Tier B** | 60.0–74.9 (or `>= 75.0` capped by low evidence) | Example Obvious Leader (`EOL`, 73.8) | Track valuation drawdown or evidence of extended shortage duration |
| **Tier C** | 45.0–59.9 | Example Early Optical Vendor (`EOV`, 54.6) | Monitor for formal qualification announcement before upgrading |
| **Exclude** | < 45.0 | Example Concept Stock (`ECS`, 31.1) | Drop from bottleneck screen |

## 6. Disconfirmation Signals & Follow-Up Monitor

| Bottleneck / Archetype | Disconfirming Signal (Thesis Broken) | Metric / Filing to Monitor | Review Cadence |
|---|---|---|---|
| Advanced packaging / `EHS` | Packaging utilization drops, substrate lead times shorten, or rival material gets qualified | Quarterly gross margin, capex-to-sales, customer expansion commentary | Quarterly |
| HBM memory / `EOL` | Competitors ramp yields ahead of schedule and HBM ASP growth stalls | Memory bit shipment mix, contract pricing commentary, inventory days | Quarterly |
| Optical components / `EOV` | Qualification slips >2 quarters or short-reach copper/CPO reduces transceiver intensity | Design-win disclosures, 800G/1.6T shipment share, R&D commentary | Quarterly |
| Grid power equipment | Utility interconnect approvals stall or transformer book-to-bill falls below 1.0x | Order intake, backlog duration, regional utility capex filings | Semi-annual / Quarterly |
