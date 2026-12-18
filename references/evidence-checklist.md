# Evidence Checklist

Use this checklist to separate verifiable bottleneck suppliers from narrative-only concept stocks.

## 1. Source Hierarchy

Prefer the highest available tier and cite dates for time-sensitive claims:

1. **Statutory filings & exchange disclosures** — annual/interim reports, prospectuses, material-event announcements.
2. **Audited segment data & earnings transcripts** — management prepared remarks, Q&A, investor-day decks.
3. **Contractual & qualification records** — named customer/supplier disclosures, design wins, supply agreements, regulatory approvals.
4. **Technical documentation** — product datasheets, spec sheets, industry standards, certification registries.
5. **Official statistics & policy** — customs/trade data, utility queues, procurement notices, government filings.
6. **Reputable industry research & financial press** — specialist trade publications and established news outlets.
7. **Social media / forums** — **idea discovery only**, never standalone proof.

### Cross-Market Primary Filing Equivalents

| Market | Primary Disclosure Sources to Prioritize |
|---|---|
| US (NYSE / Nasdaq) | SEC Form 10-K, 10-Q, 8-K, 20-F, S-1, earnings call transcripts |
| China A-Shares (SSE / SZSE / BSE) | Annual/semi-annual reports, exchange announcements, IPO prospectuses, verified institutional survey records (treat informal Q&A platforms cautiously) |
| Hong Kong (HKEX) | HKEX annual/interim filings, listing prospectuses, discloseable transaction notices |
| Japan / Europe / Taiwan / Korea | Statutory annual securities reports (Yukashoken Hokokusho, DART, MOPS, regulated RNS/ESMA filings) and investor presentations |

---

## 2. Eight-Point Company Verification

| Dimension | Questions to Verify |
|---|---|
| Revenue exposure | What % of revenue or gross profit comes from the bottleneck node today, and what is the realistic 2-year path? |
| Customer evidence | Are major customers named, or is there verifiable qualification / design-win / certification evidence? |
| Order & demand proof | Are backlog, book-to-bill, lead times, utilization, or multi-year supply agreements improving? |
| Capacity & ramp | What is current capacity, capex plan, ramp timeline, and yield bottleneck? |
| Margin & pricing | Are ASPs rising, mix improving, or gross margins expanding? |
| Competitive moat | How many equally qualified rivals exist, and can customers easily dual-source? |
| Substitution risk | Could a next-generation architecture, material, or software optimization bypass this node? |
| Valuation & crowding | Has consensus already repriced the stock for peak shortage earnings? |

---

## 3. Evidence Confidence Mapping

Confidence ratings map directly to the `evidence_quality` (`1–5`) input in `scripts/score_companies.py`:

| `evidence_quality` | Confidence Label | Definition | Tier Cap Impact |
|---:|---|---|---|
| `5` | **High (Primary Quantified)** | Primary filings quantify material segment exposure plus improving orders, capacity, or margins | Eligible for Tier A |
| `4` | **High (Primary Confirmed)** | Primary disclosures confirm product, customers/qualification, and meaningful business link | Eligible for Tier A |
| `3` | **Medium** | Product fit is verified from primary/technical sources, but financial materiality is only partially quantified | Eligible for Tier A (minimum gate) |
| `2` | **Low** | Thematic linkage exists via secondary sources or broad management remarks; revenue/orders unquantified | **Capped at Tier B** (cannot enter Tier A) |
| `1` | **Unverified** | Social narrative, rumor, or contradicted claims with no primary-source confirmation | **Capped at Tier B**; usually **Exclude** after risk penalty |
