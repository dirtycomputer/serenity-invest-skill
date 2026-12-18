# Framework: Scoring Rubrics & Supply-Chain Diagnostics

This reference provides the operational scoring anchors behind [SKILL.md](../SKILL.md) so bottleneck and company evaluations stay consistent across themes and runs.

## 1. Supply-Chain DAG Layers

| Layer | Core Question | Examples |
|---|---|---|
| End demand | What use case is accelerating? | AI inference, humanoid robots, GLP-1 adoption |
| System / OEM | What final product must scale? | AI server rack, robot, injectable pen |
| Module | What integrated subsystem is mandatory? | Optical transceiver, actuator joint, auto-injector |
| Component | What functional part limits throughput? | EML/CW laser, 6-axis force sensor, sterile cartridge |
| Material | What raw or specialty input is constrained? | InP substrate, low-Dk glass cloth, peptide resin |
| Equipment / process | What manufacturing or test tool gates capacity? | Advanced packaging bonder, burn-in tester, fill-finish line |
| Infrastructure / regulation | What external constraint slows deployment? | Grid interconnection, transformers, clean water, FDA/airspace approval |

### Chokepoint Diagnostic Questions

- If end demand doubles over 18 months, which node physically cannot double?
- Which node requires multi-quarter customer qualification or regulatory certification?
- Which node combines tiny BOM cost share with catastrophic system-failure cost?
- Which node relies on 1–3 qualified global suppliers or a single specialized tool?
- Which node forces the entire downstream chain to wait when yields slip?

---

## 2. Bottleneck Node Scoring Anchors (1–5)

Formula:

```text
Bottleneck Pressure Score (0-100) = round(100 * (
  0.18*demand_acceleration +
  0.18*supply_inelasticity +
  0.14*expansion_lag +
  0.14*supplier_concentration +
  0.12*qualification_difficulty +
  0.10*technical_difficulty +
  0.08*pricing_power +
  0.06*capital_intensity
) / 5, 1)
```

Use fractional scores (e.g., `3.5`, `4.5`) only when evidence clearly sits between anchors.

| Factor (Weight) | 1 (Low) | 3 (Moderate) | 5 (Extreme) |
|---|---|---|---|
| `demand_acceleration` (0.18) | Flat or secular decline (<5% YoY) | Healthy structural growth (15–30% YoY) | Inflection / step-change demand (>50% YoY or sudden backlog surge) |
| `supply_inelasticity` (0.18) | Idle capacity available; supply responds within weeks | Tight utilization; expansion takes extra shifts or modest tooling | Hard physical/yield ceiling; near-term output cannot scale with price |
| `expansion_lag` (0.14) | < 6 months to add meaningful capacity | 12–18 months (tooling, hiring, ramp) | 24–48+ months (greenfield fab, cleanroom, permitting, long-lead tools) |
| `supplier_concentration` (0.14) | Fragmented; 15+ interchangeable vendors | Oligopoly of 5–8 credible players | Monopoly/duopoly or top 3 control >75% of qualified supply |
| `qualification_difficulty` (0.12) | Commodity drop-in replacement | 6–12 month customer sampling and reliability tests | Multi-year qualification, safety/medical/defense certification, high switching cost |
| `technical_difficulty` (0.10) | Mature, widely replicated process | Precision engineering or proprietary know-how required | Extreme yield, purity, tolerance, or physics barrier few can master |
| `pricing_power` (0.08) | Pure price-taker; margins compress fast | Modest ASP resilience or mix-up ability | Scarce critical input with sustained ASP increases and margin expansion |
| `capital_intensity` (0.06) | Low capex; asset-light scaling | Moderate specialized equipment spend | Heavy upfront capex and financing barriers deterring new entrants |

---

## 3. Node-to-Company Linkage

Map a scored bottleneck node into the company formula linearly:

```text
node_quality_scaled_1_to_5 = round(clamp(bottleneck_pressure_score / 20, 1.0, 5.0), 2)
```

Reference conversions: `100 -> 5.00`, `90 -> 4.50`, `80 -> 4.00`, `70 -> 3.50`, `60 -> 3.00`, `40 -> 2.00`, `<=20 -> 1.00`.

When using `scripts/score_companies.py --bottlenecks <nodes.csv>`, this conversion is applied automatically.

---

## 4. Company Opportunity Scoring Anchors (1–5)

Formula:

```text
Company Opportunity Score (0-100) = round(max(0, 100 * (
  0.25*node_quality_scaled_1_to_5 +
  0.20*revenue_exposure +
  0.18*evidence_quality +
  0.14*awareness_gap +
  0.10*operating_leverage +
  0.08*financial_quality +
  0.05*liquidity_fit
) / 5 - risk_penalty), 1)
```

| Factor (Weight) | 1 (Weak) | 3 (Moderate) | 5 (Strong) |
|---|---|---|---|
| `revenue_exposure` (0.20) | <5% of revenue or purely conceptual | 15–35% of revenue (or rapidly rising segment) | >50% of revenue/gross profit directly tied to the bottleneck node |
| `evidence_quality` (0.18) | Unverified narrative / rumor only | Product fit verified; financial materiality partially quantified | Audited filings, named customers/design wins, quantified backlog/margins |
| `awareness_gap` (0.14) | Consensus crowded trade; richly priced for full bull case | Known beneficiary, but bottleneck duration or margin upside debated | Under-followed Level 2/3 supplier with minimal thematic valuation premium |
| `operating_leverage` (0.10) | High variable cost; little margin expansion in shortage | Meaningful incremental margins once utilization passes threshold | High fixed-cost / high-ASP-sensitivity business where tightness drives nonlinear EPS |
| `financial_quality` (0.08) | Weak balance sheet, negative FCF, repeated dilution risk | Adequate liquidity and manageable leverage | Net cash or strong FCF, disciplined capex, clean governance |
| `liquidity_fit` (0.05) | Severe illiquidity / micro-cap gap risk for user profile | Tradeable with modest position-sizing caution | Deep daily turnover matching institutional or general research constraints |

For `risk_penalty` (`0–25`), apply the quantified deduction rubric in [risk-controls.md](./risk-controls.md).

---

## 5. Unified Company Tier Matrix

| Tier | Score Band | Mandatory Gate | Interpretation |
|---|---:|---|---|
| **Tier A** — High-conviction candidate | 75.0–100.0 | `evidence_quality >= 3` | Strong chokepoint, material exposure, verified proof, manageable risk |
| **Tier B** — Watchlist candidate | 60.0–74.9 | Or `>= 75.0` with `evidence_quality < 3` | Strong thesis, but exposure, proof, or valuation needs monitoring |
| **Tier C** — Speculative / crowded | 45.0–59.9 | None | Real thematic link, but weak materiality, thin evidence, or priced-in upside |
| **Exclude** | < 45.0 | Or disqualifying red flag | Concept-only, immaterial, contradicted, or unacceptable risk profile |
