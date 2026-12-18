# Output Templates

Adapt headings and prose to the user's language while preserving the structure and unified tier rubric.

## 1. Thesis Summary

```markdown
## Thesis Summary

[Theme] could create a demand shock in [end market] over [time horizon], driven by [primary catalyst].
The highest-leverage Serenity-style research areas are [top bottleneck nodes], because they combine
[low supply elasticity], [multi-quarter expansion lag], and [under-appreciated supplier constraints].

*Scope note: This is a structured research screen, not personalized financial advice or a buy/sell recommendation. Market-sensitive figures require live verification as of the analysis date.*
```

## 2. Supply-Chain DAG Table

```markdown
| Layer | Node | Depends On | Bottleneck Hypothesis | Scarcity Signal to Track |
|---|---|---|---|---|
| End demand | | | | |
| System / OEM | | | | |
| Module | | | | |
| Component | | | | |
| Material | | | | |
| Equipment / process | | | | |
| Infrastructure / regulation | | | | |
```

## 3. Bottleneck Ranking

Matches `python3 scripts/score_bottlenecks.py <nodes.csv> --format markdown`:

```markdown
| Rank | Node | Bottleneck Score | Rating | Key Scarcity Driver | Expansion Lag | Evidence Needed |
|---:|---|---:|---|---|---|---|
```

## 4. Company Watchlist & Evidence Matrix

```markdown
| Company | Ticker (Market) | Node | Level (1/2/3) | Opportunity Score | Tier | Evidence Confidence | Materiality & Thesis | Key Risk |
|---|---|---|---|---:|---|---|---|---|
```

## 5. Unified Tier Summary

Aligned with `SKILL.md`, `references/framework.md`, and `scripts/score_companies.py`:

```markdown
| Tier | Score Band & Gate | Meaning | Companies |
|---|---|---|---|
| **Tier A** | 75.0–100.0 & `evidence_quality >= 3` | High-conviction research candidate | |
| **Tier B** | 60.0–74.9 (or `>= 75.0` capped by low evidence) | Watchlist candidate pending stronger proof or entry valuation | |
| **Tier C** | 45.0–59.9 | Speculative, thin materiality, or crowded valuation | |
| **Exclude** | < 45.0 (or disqualifying red flag) | Concept-only, unsupported, or contradicted | |
```

## 6. Disconfirmation Signals & Follow-Up Monitor

```markdown
| Bottleneck / Company | Disconfirming Signal (Thesis Broken) | Metric / Filing to Monitor | Review Cadence |
|---|---|---|---|
```
