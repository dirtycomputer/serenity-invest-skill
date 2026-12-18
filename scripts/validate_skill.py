#!/usr/bin/env python3
"""Validator for an Agent Skills folder (standard-library only)."""
from __future__ import annotations

import argparse
import pathlib
import re
import sys
from typing import Any, Dict, List, Set

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
RECOMMENDED_MAX_LINES = 500

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
LOCAL_CODE_PATH_RE = re.compile(
    r"`((?:\./)?(?:references|examples|scripts|assets)/[A-Za-z0-9._/-]+)`"
)


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def parse_frontmatter(text: str) -> tuple[Dict[str, Any], str]:
    """Parse minimal YAML frontmatter (supports quotes, multiline >/| scalars, nested maps)."""
    normalized = text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter ('---')")
    end_match = re.search(r"\n---(?:\n|$)", normalized[4:])
    if not end_match:
        raise ValueError("SKILL.md frontmatter must end with '---'")

    fm_end = 4 + end_match.start()
    body_start = 4 + end_match.end()
    lines = normalized[4:fm_end].splitlines()
    body = normalized[body_start:]

    meta: Dict[str, Any] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if line.startswith(" ") or line.startswith("\t"):
            raise ValueError(f"Unexpected indentation in frontmatter: {line!r}")
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {line!r}")

        key, raw_value = line.split(":", 1)
        key = key.strip()
        raw_value = raw_value.strip()

        if raw_value in (">", ">-", "|", "|-"):
            block_style = raw_value[0]
            block_lines: List[str] = []
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if next_line.startswith((" ", "\t")) or not next_line.strip():
                    block_lines.append(next_line.strip())
                    i += 1
                else:
                    break
            while block_lines and not block_lines[-1]:
                block_lines.pop()
            if block_style == ">":
                meta[key] = " ".join(part for part in block_lines if part)
            else:
                meta[key] = "\n".join(block_lines)
            continue

        if raw_value == "":
            nested: Dict[str, str] = {}
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if not next_line.strip() or next_line.strip().startswith("#"):
                    i += 1
                    continue
                if next_line.startswith((" ", "\t")):
                    if ":" in next_line:
                        nk, nv = next_line.strip().split(":", 1)
                        nested[nk.strip()] = _strip_quotes(nv)
                    i += 1
                else:
                    break
            meta[key] = nested
            continue

        meta[key] = _strip_quotes(raw_value)
        i += 1

    return meta, body


def extract_local_references(body: str) -> Set[str]:
    """Find local file paths linked or referenced in SKILL.md."""
    refs: Set[str] = set()

    for match in MD_LINK_RE.finditer(body):
        target = match.group(1).strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        target = target.split("#", 1)[0].split("?", 1)[0].strip()
        if target:
            refs.add(target)

    for match in LOCAL_CODE_PATH_RE.finditer(body):
        refs.add(match.group(1).strip())

    return refs


def validate_skill_dir(
    skill_dir: pathlib.Path,
    allow_dir_mismatch: bool = False,
) -> tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    resolved = skill_dir.resolve()
    skill_file = resolved / "SKILL.md"

    if not skill_file.exists():
        return ["Missing SKILL.md"], warnings

    text = skill_file.read_text(encoding="utf-8")
    line_count = len(text.splitlines())
    if line_count > RECOMMENDED_MAX_LINES:
        warnings.append(
            f"SKILL.md has {line_count} lines (recommended <= {RECOMMENDED_MAX_LINES} for progressive disclosure)"
        )

    try:
        meta, body = parse_frontmatter(text)
    except Exception as exc:
        return [str(exc)], warnings

    name = meta.get("name", "")
    desc = meta.get("description", "")

    if not isinstance(name, str) or not name:
        errors.append("Missing name")
    else:
        if len(name) > MAX_NAME_LEN:
            errors.append(f"Name exceeds {MAX_NAME_LEN} characters ({len(name)})")
        if not NAME_RE.match(name):
            errors.append("Invalid name format (must be lowercase alphanumeric and hyphens)")
        elif not allow_dir_mismatch and name != resolved.name:
            errors.append(f"Directory name ({resolved.name}) must match skill name ({name})")

    if not isinstance(desc, str) or not desc:
        errors.append("Missing description")
    elif len(desc) > MAX_DESC_LEN:
        errors.append(f"Description exceeds {MAX_DESC_LEN} characters ({len(desc)})")

    for ref in sorted(extract_local_references(body)):
        ref_path = (resolved / ref).resolve()
        try:
            ref_path.relative_to(resolved)
        except ValueError:
            errors.append(f"Referenced path escapes skill directory: {ref}")
            continue
        if not ref_path.exists():
            errors.append(f"Broken local reference in SKILL.md: {ref}")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an Agent Skills directory.")
    parser.add_argument("skill_dir", type=pathlib.Path, help="Path to skill root directory")
    parser.add_argument(
        "--allow-dir-mismatch",
        action="store_true",
        help="Do not fail if parent folder name differs from frontmatter name",
    )
    args = parser.parse_args()

    errors, warnings = validate_skill_dir(
        args.skill_dir,
        allow_dir_mismatch=args.allow_dir_mismatch,
    )
    for w in warnings:
        print(f"Warning: {w}", file=sys.stderr)
    if errors:
        print("Validation failed:", file=sys.stderr)
        for e in errors:
            print(f"- {e}", file=sys.stderr)
        return 1
    print("Validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
