# Changelog

## 1.1.0

- Unified company tier taxonomy (`Tier A`, `Tier B`, `Tier C`, `Exclude`) across `SKILL.md`, `references/`, and `scripts/score_companies.py`, with calibrated thresholds (`75 / 60 / 45`) and a Tier A evidence gate (`evidence_quality >= 3`).
- Added `--bottlenecks` and `--sync-node-quality` pipeline linkage to `scripts/score_companies.py` plus `--format markdown` output in both scoring scripts.
- Fixed rounding-vs-rating boundary drift, missing/extra CSV field handling, and non-finite input validation in scoring scripts.
- Upgraded `scripts/validate_skill.py` to support multiline YAML frontmatter, enforce the 64-character `name` limit, and verify local file references in `SKILL.md`.
- Hardened `scripts/install_*.sh` and `scripts/package.sh` against source self-deletion and excluded `.git/`, `tests/`, `.github/`, `dist/`, and `AGENTS.md` from installed/packaged bundles.
- Added concrete 1–5 scoring anchors, a 0–25 risk-penalty rubric, a complete end-to-end worked example, user-language output guidance, and expanded unit tests.
- Removed leftover `GITHUB_PUSH_COMMANDS.md` and ignored `dist/` in `.gitignore`.

## 1.0.0

- Initial release.
- Added Agent Skills-compatible `SKILL.md`.
- Added references, examples, scoring scripts, validator, and GitHub Actions smoke test.
