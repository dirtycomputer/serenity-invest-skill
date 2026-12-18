#!/usr/bin/env python3
"""Score company opportunity candidates from CSV.

Required columns:
company,ticker,node,node_quality_scaled_1_to_5,revenue_exposure,
evidence_quality,awareness_gap,operating_leverage,financial_quality,
liquidity_fit,risk_penalty

When --bottlenecks is provided, node_quality_scaled_1_to_5 may be omitted or left
blank and will be derived automatically from the matching node's bottleneck
pressure score using clamp(score / 20, 1.0, 5.0).

Scores are 1-5 except risk_penalty, which is 0-25.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import score_bottlenecks  # noqa: E402

WEIGHTS: Dict[str, float] = {
    "node_quality_scaled_1_to_5": 0.25,
    "revenue_exposure": 0.20,
    "evidence_quality": 0.18,
    "awareness_gap": 0.14,
    "operating_leverage": 0.10,
    "financial_quality": 0.08,
    "liquidity_fit": 0.05,
}
BASE_REQUIRED_COLUMNS: List[str] = [
    "company",
    "ticker",
    "node",
    "revenue_exposure",
    "evidence_quality",
    "awareness_gap",
    "operating_leverage",
    "financial_quality",
    "liquidity_fit",
    "risk_penalty",
]
REQUIRED_COLUMNS: List[str] = ["company", "ticker", "node", *WEIGHTS.keys(), "risk_penalty"]
OUTPUT_COLUMNS: List[str] = ["company_opportunity_score", "rating"]


def parse_score(value: str | None, column: str, row_number: int) -> float:
    if value is None or not str(value).strip():
        raise ValueError(f"Row {row_number}: {column} is missing")
    try:
        score = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Row {row_number}: {column} must be numeric, got {value!r}") from exc
    if not math.isfinite(score):
        raise ValueError(f"Row {row_number}: {column} must be a finite number")
    if column == "risk_penalty":
        if not 0.0 <= score <= 25.0:
            raise ValueError(f"Row {row_number}: risk_penalty must be 0-25, got {score}")
    elif not 1.0 <= score <= 5.0:
        raise ValueError(f"Row {row_number}: {column} must be 1-5, got {score}")
    return score


def rating(score: float, evidence_quality: float | None = None) -> str:
    if score >= 75.0:
        if evidence_quality is not None and evidence_quality < 3.0:
            return "Tier B - Watchlist candidate (capped: evidence_quality < 3)"
        return "Tier A - High-conviction candidate"
    if score >= 60.0:
        return "Tier B - Watchlist candidate"
    if score >= 45.0:
        return "Tier C - Speculative / crowded"
    return "Exclude"


def load_bottleneck_map(path: Path) -> Dict[str, float]:
    """Load node -> scaled node quality (1-5) from a raw or scored bottleneck CSV."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"Bottlenecks CSV has no header row: {path}")
        has_precomputed = "bottleneck_pressure_score" in reader.fieldnames
        raw_rows = list(reader)

    if has_precomputed:
        scored_rows: List[Dict[str, str]] = []
        for idx, row in enumerate(raw_rows, start=2):
            if None in row:
                raise ValueError(f"Bottlenecks row {idx}: extra column(s) beyond CSV header")
            node = (row.get("node") or "").strip()
            if not node:
                raise ValueError(f"Bottlenecks row {idx}: node name is missing")
            raw_val = row.get("bottleneck_pressure_score")
            if raw_val is None or not str(raw_val).strip():
                raise ValueError(f"Bottlenecks row {idx}: bottleneck_pressure_score is missing")
            try:
                val = float(raw_val)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Bottlenecks row {idx}: bottleneck_pressure_score must be numeric"
                ) from exc
            if not math.isfinite(val) or not 0.0 <= val <= 100.0:
                raise ValueError(
                    f"Bottlenecks row {idx}: bottleneck_pressure_score must be 0-100, got {val}"
                )
            scored_rows.append({"node": node, "bottleneck_pressure_score": f"{val:.1f}"})
    else:
        scored_rows = score_bottlenecks.read_rows(path)

    mapping: Dict[str, float] = {}
    for row in scored_rows:
        key = row["node"].strip().casefold()
        if key in mapping:
            raise ValueError(f"Duplicate node in bottlenecks CSV: {row['node']!r}")
        mapping[key] = score_bottlenecks.scale_to_1_5(float(row["bottleneck_pressure_score"]))
    return mapping


def score_row(
    row: Dict[str | None, str | None],
    row_number: int,
    bottleneck_map: Dict[str, float] | None = None,
    sync_node_quality: bool = False,
) -> Dict[str, str]:
    if None in row:
        raise ValueError(f"Row {row_number}: extra column(s) beyond CSV header")

    company = (row.get("company") or "").strip()
    ticker = (row.get("ticker") or "").strip()
    node = (row.get("node") or "").strip()
    if not company:
        raise ValueError(f"Row {row_number}: company is missing")
    if not ticker:
        raise ValueError(f"Row {row_number}: ticker is missing")
    if not node:
        raise ValueError(f"Row {row_number}: node is missing")

    result: Dict[str, str] = {
        str(k): ("" if v is None else str(v).strip())
        for k, v in row.items()
        if k is not None
    }
    result["company"] = company
    result["ticker"] = ticker
    result["node"] = node

    raw_nq = result.get("node_quality_scaled_1_to_5", "")
    if bottleneck_map is not None and (sync_node_quality or not raw_nq):
        key = node.casefold()
        if key not in bottleneck_map:
            raise ValueError(
                f"Row {row_number}: node {node!r} not found in bottlenecks CSV"
            )
        result["node_quality_scaled_1_to_5"] = f"{bottleneck_map[key]:.2f}"

    parsed = {
        col: parse_score(result.get(col), col, row_number)
        for col in WEIGHTS
    }
    weighted_sum = sum(parsed[col] * weight for col, weight in WEIGHTS.items())
    risk_penalty = parse_score(result.get("risk_penalty"), "risk_penalty", row_number)
    score = round(max(0.0, 100.0 * weighted_sum / 5.0 - risk_penalty), 1)

    result["company_opportunity_score"] = f"{score:.1f}"
    result["rating"] = rating(score, evidence_quality=parsed["evidence_quality"])
    return result


def read_rows(
    path: Path,
    bottlenecks_path: Path | None = None,
    sync_node_quality: bool = False,
) -> List[Dict[str, str]]:
    bottleneck_map = load_bottleneck_map(bottlenecks_path) if bottlenecks_path else None
    required = BASE_REQUIRED_COLUMNS if bottleneck_map is not None else REQUIRED_COLUMNS

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Input CSV has no header row")
        missing = [col for col in required if col not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        rows = [
            score_row(
                row,
                i + 2,
                bottleneck_map=bottleneck_map,
                sync_node_quality=sync_node_quality,
            )
            for i, row in enumerate(reader)
        ]
    rows.sort(key=lambda row: float(row["company_opportunity_score"]), reverse=True)
    return rows


def _escape_md(value: str) -> str:
    return value.replace("\r\n", " ").replace("\n", " ").replace("|", "\\|")


def format_markdown(rows: Sequence[Dict[str, str]]) -> str:
    columns = [
        "Rank",
        "Company",
        "Ticker",
        "Node",
        "Node Quality",
        "Evidence",
        "Risk Penalty",
        "Opportunity Score",
        "Tier",
    ]
    lines = [
        "| " + " | ".join(columns) + " |",
        "|---:|---|---|---|---:|---:|---:|---:|---|",
    ]
    for idx, row in enumerate(rows, start=1):
        lines.append(
            "| "
            + " | ".join(
                [
                    str(idx),
                    _escape_md(row["company"]),
                    _escape_md(row["ticker"]),
                    _escape_md(row["node"]),
                    row["node_quality_scaled_1_to_5"],
                    row["evidence_quality"],
                    row["risk_penalty"],
                    row["company_opportunity_score"],
                    _escape_md(row["rating"]),
                ]
            )
            + " |"
        )
    return "\n".join(lines) + "\n"


def write_rows(
    rows: Iterable[Dict[str, str]],
    output: Path | None,
    output_format: str = "csv",
) -> None:
    row_list = list(rows)
    if not row_list:
        print("No rows found", file=sys.stderr)
        return

    if output_format == "markdown":
        rendered = format_markdown(row_list)
        if output:
            output.write_text(rendered, encoding="utf-8")
            print(f"Wrote {len(row_list)} rows to {output}")
        else:
            sys.stdout.write(rendered)
        return

    fieldnames = list(row_list[0].keys())
    for col in ["node_quality_scaled_1_to_5", *OUTPUT_COLUMNS]:
        if col not in fieldnames:
            fieldnames.append(col)

    if output:
        with output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(row_list)
        print(f"Wrote {len(row_list)} rows to {output}")
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(row_list)


def main() -> int:
    parser = argparse.ArgumentParser(description="Score company opportunity candidates.")
    parser.add_argument("csv_path", type=Path, help="Path to company scores CSV")
    parser.add_argument("--output", "-o", type=Path, help="Optional output file path")
    parser.add_argument(
        "--bottlenecks",
        "-b",
        type=Path,
        help="Optional bottleneck nodes CSV (raw or scored) to auto-fill node quality",
    )
    parser.add_argument(
        "--sync-node-quality",
        action="store_true",
        help="Overwrite existing node_quality_scaled_1_to_5 values from --bottlenecks",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=["csv", "markdown"],
        default="csv",
        help="Output format (default: csv)",
    )
    args = parser.parse_args()
    try:
        rows = read_rows(
            args.csv_path,
            bottlenecks_path=args.bottlenecks,
            sync_node_quality=args.sync_node_quality,
        )
        write_rows(rows, args.output, output_format=args.format)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
