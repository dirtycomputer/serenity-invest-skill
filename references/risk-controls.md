# Risk Controls, Penalty Rubric & Disconfirmation Signals

## 1. Mandatory Compliance Posture

- Frame every output as research screening, never personalized investment advice.
- Never issue buy/sell/hold directives, price targets, or guaranteed-return claims.
- Verify current prices, market caps, filings, and holdings with dated sources whenever live facts matter.
- Explicitly warn on volatility, liquidity, and evidence fragility for small-cap or thinly traded names.

---

## 2. Quantified Risk Penalty Rubric (0–25 Points)

Compute `risk_penalty` for `scripts/score_companies.py` by summing applicable deductions across five risk buckets, capped at **25 points total**:

| Risk Bucket | Max Deduction | Scoring Guide |
|---|---:|---|
| Valuation & narrative crowding | 0–7 | `0`: uncrowded valuation; `3–4`: strong run-up / elevated consensus expectations; `6–7`: priced for peak shortage perfection |
| Unverified or immaterial exposure | 0–7 | `0`: audited segment materiality; `3–4`: exposure real but unquantified; `6–7`: largely narrative / tiny share of consolidated earnings |
| Substitution or oversupply cliff | 0–6 | `0`: durable moat & slow capacity additions; `3`: credible rival ramp in 12–24m; `5–6`: architecture bypass or aggressive industry capex wave |
| Balance sheet, dilution & governance | 0–6 | `0`: strong FCF & clean governance; `3`: moderate leverage or capex funding strain; `5–6`: recurring dilution, weak cash conversion, or governance flags |
| Customer concentration & liquidity | 0–5 | `0`: diversified blue-chip base & adequate liquidity; `2–3`: single-customer >40% or thin liquidity; `4–5`: binary customer cliff or severe micro-cap illiquidity |

---

## 3. Disqualifying Red Flags (Automatic Exclude or Major Downgrade)

Reject or immediately downgrade candidates showing any of the following:

- Pure thematic mention (PR, investor Q&A, social promotion) with no verifiable product or revenue path.
- Contradicted supplier claims (customer denies relationship or filing shows immaterial revenue).
- Bottleneck node has many interchangeable suppliers able to expand within 1–2 quarters.
- Severe financial distress, accounting irregularities, or promotional stock-pumping behavior.

---

## 4. Domain Disconfirmation Examples

Every research output must specify observable signals that break the thesis:

| Bottleneck Thesis | Concrete Disconfirming Signal |
|---|---|
| Advanced packaging remains capacity-constrained | Foundry utilization softens, lead times shorten, or packaging gross margins compress |
| HBM supply stays structurally tight | Major memory makers announce faster-than-expected yield ramps and ASP growth stalls |
| Optical interconnect components stay scarce | 800G/1.6T module pricing drops sharply or copper/CPO substitution reduces unit intensity |
| Humanoid robot precision parts bottleneck volume | Leading robot OEM production targets slip materially or BOM shifts to lower-cost actuators |
| GLP-1 fill-finish capacity stays scarce | Contract fill-finish capacity normalizes or oral formulations rapidly displace injectables |
| Grid equipment backlog drives multi-year pricing power | Book-to-bill falls below 1.0x and utilities slow interconnection/capex approvals |
