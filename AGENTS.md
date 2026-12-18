# Agent Instructions for serenity-invest-skill

This repository contains a single portable Agent Skill. Keep the repository root directly validatable and installable as a skill folder.

## Hard requirements

- `SKILL.md` must remain at the repository root.
- The parent directory name must remain `serenity-invest-skill` unless the frontmatter `name` field is changed to match.
- `SKILL.md` frontmatter must include `name` and `description`.
- Keep `name` lowercase, hyphen-separated, and at most 64 characters.
- Keep `description` at most 1024 characters and clear enough for implicit activation.
- Keep all local paths referenced in `SKILL.md` valid and verified by `scripts/validate_skill.py`.
- Do not add third-party dependencies required for skill activation or scripts; keep scripts standard-library-only.

## Financial research guardrails

- Never turn this skill into a buy/sell recommender or price-target generator.
- Always require current sources for live market prices, holdings, filings, earnings, policy, or company claims.
- Keep the unified Tier A / B / C / Exclude thresholds and Tier A `evidence_quality >= 3` gate consistent across `SKILL.md`, `references/`, and `scripts/score_companies.py`.
- Require evidence before mapping a company to a customer or bottleneck node.
- Keep disconfirmation signals in every investment research output.
- Treat small-cap/illiquid stocks as high risk unless evidence and liquidity are explicitly verified.

## Contributor style

- Write repository documentation and instructions in English (runtime skill outputs should match the user's language, as specified in `SKILL.md`).
- Keep `SKILL.md` concise and operational; place detailed rubrics, templates, and worked examples in `references/` and `examples/`.
- Run `python3 scripts/validate_skill.py .` and `python3 -m unittest discover -s tests -v` before committing.
