# Serenity Invest Skill

A portable, zero-dependency Agent Skill for **supply-chain bottleneck investment research**.

This skill turns the "Serenity" investment style into a repeatable research workflow:

> Start with an explosive demand trend, work backward through the supply chain, identify nodes with low supply elasticity, map those nodes to listed companies, verify real exposure with primary evidence, and build an evidence-graded watchlist with explicit disconfirmation signals.

Compatible with **Claude Code**, **OpenAI Codex**, and **Antigravity** (and any Agent Skills-compatible client).

## What this skill does

- Maps high-growth industries as supply-chain DAGs across end demand, systems, modules, components, materials, process equipment, and infrastructure/regulation.
- Scores supply-chain nodes for shortage risk (`0–100` Bottleneck Pressure Score) using concrete 1–5 rubrics.
- Separates obvious Level 1 leaders from hidden Level 2/3 upstream suppliers.
- Verifies revenue exposure, customers, orders, capacity, margins, substitution risk, and financial quality.
- Chains node scores directly into deterministic company opportunity scoring (`Tier A / Tier B / Tier C / Exclude`) with a mandatory primary-evidence gate for Tier A.
- Produces research watchlists with quantified risk flags, disconfirmation signals, and follow-up monitoring indicators in the user's language.

## What this skill does not do

- It does not provide personalized financial advice, buy/sell calls, or price targets.
- It does not bundle live market-data APIs or guarantee returns; current prices, filings, and holdings require web or market-data tools from the host agent.
- It does not replace professional investment, legal, tax, or compliance review.

## Repository layout

```text
serenity-invest-skill/
├── SKILL.md                         # Required Agent Skills entry file
├── README.md                        # Repository overview & usage guide
├── LICENSE                          # MIT license
├── CHANGELOG.md                     # Version history
├── CONTRIBUTING.md                  # Contribution guidelines
├── AGENTS.md                        # Repo contributor instructions (excluded on install)
├── .gitignore                       # Git ignore rules
├── .github/
│   └── workflows/
│       └── validate.yml             # CI validation & test workflow
├── agents/
│   └── openai.yaml                  # Optional Codex display metadata
├── references/
│   ├── framework.md                 # 1-5 scoring anchors, DAG layers & tier matrix
│   ├── evidence-checklist.md        # Source hierarchy, filing guides & confidence map
│   ├── output-templates.md          # Standard report, watchlist & monitoring templates
│   └── risk-controls.md             # 0-25 risk penalty rubric & disconfirmation signals
├── scripts/
│   ├── score_bottlenecks.py         # Bottleneck pressure scorer (CSV / Markdown)
│   ├── score_companies.py           # Company opportunity scorer with --bottlenecks link
│   ├── validate_skill.py            # Frontmatter, naming & local-link validator
│   ├── install_codex.sh             # Clean installer to ~/.agents/skills
│   ├── install_claude_code.sh       # Clean installer to ~/.claude/skills
│   ├── install_all.sh               # Runs both installers
│   └── package.sh                   # Builds clean dist/*.zip and dist/*.skill bundles
├── assets/
│   ├── sample_bottleneck_nodes.csv  # Sample bottleneck node inputs
│   ├── sample_company_scores.csv    # Sample company inputs aligned with sample nodes
│   └── supply-chain-dag.mmd         # Mermaid DAG diagram
├── examples/
│   ├── ai-infrastructure-example.md # Full end-to-end worked example
│   ├── robotics-example.md          # Structured humanoid robotics walkthrough
│   └── example-prompts.md           # Reusable prompt patterns
└── tests/
    └── test_scripts.py              # Unit tests for validator, scoring & installers
```

## Installation

### Claude Code

```bash
scripts/install_claude_code.sh
# Or override target base directory:
CLAUDE_SKILLS_DIR=.claude/skills scripts/install_claude_code.sh
```

### OpenAI Codex / Shared `.agents/skills`

```bash
scripts/install_codex.sh
# Or install repo-locally:
CODEX_SKILLS_DIR=.agents/skills scripts/install_codex.sh
```

### Antigravity

Install into workspace `.agents/skills` (above) or global Antigravity skills:

```bash
CODEX_SKILLS_DIR=~/.gemini/config/skills scripts/install_codex.sh
```

All installer scripts copy only runtime skill files (excluding `.git/`, `.github/`, `tests/`, `dist/`, and `AGENTS.md`) and guard against overwriting the source repository.

## Validate & Test

```bash
python3 scripts/validate_skill.py .
python3 -m unittest discover -s tests -v
```

`validate_skill.py` verifies `SKILL.md` presence, YAML frontmatter (including multiline scalars), `name` format/length (`<= 64`) and folder-name alignment, `description` length (`<= 1024`), and that every local path linked in `SKILL.md` exists.

## Deterministic Scoring Scripts

1. **Score bottleneck nodes** (CSV or Markdown):

```bash
python3 scripts/score_bottlenecks.py assets/sample_bottleneck_nodes.csv
python3 scripts/score_bottlenecks.py assets/sample_bottleneck_nodes.csv --format markdown
python3 scripts/score_bottlenecks.py assets/sample_bottleneck_nodes.csv --output bottleneck_scores.csv
```

2. **Score companies** (standalone or chained directly from bottleneck scores):

```bash
# Standalone (uses node_quality_scaled_1_to_5 in the company CSV)
python3 scripts/score_companies.py assets/sample_company_scores.csv --format markdown

# Chained from raw or scored bottleneck CSV (auto-derives clamp(score / 20, 1, 5))
python3 scripts/score_companies.py assets/sample_company_scores.csv \
  --bottlenecks assets/sample_bottleneck_nodes.csv \
  --sync-node-quality \
  --format markdown
```

### Unified Company Tiers

| Tier | Score Band | Mandatory Gate |
|---|---:|---|
| **Tier A** — High-conviction candidate | 75.0–100.0 | `evidence_quality >= 3` (if `< 3`, capped at Tier B) |
| **Tier B** — Watchlist candidate | 60.0–74.9 | Or `>= 75.0` capped by low evidence |
| **Tier C** — Speculative / crowded | 45.0–59.9 | None |
| **Exclude** | < 45.0 | Or disqualifying red flag |

## Packaging

```bash
scripts/package.sh
# Produces clean dist/serenity-invest-skill.zip and dist/serenity-invest-skill.skill
```

## License

MIT. See [LICENSE](./LICENSE).
