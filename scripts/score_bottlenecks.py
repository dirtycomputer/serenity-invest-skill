#!/usr/bin/env python3
"""Score supply-chain bottleneck nodes from CSV.

Required columns:
node,demand_acceleration,supply_inelasticity,expansion_lag,
supplier_concentration,qualification_difficulty,technical_difficulty,
pricing_power,capital_intensity

Scores are 1-5. Output is CSV (default) or Markdown to stdout or --output.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

WEIGHTS: Dict[str, float] = {
    "demand_acceleration": 0.18,
    "supply_inelasticity": 0.18,
    "expansion_lag": 0.14,
    "supplier_concentration": 0.14,
    "qualification_difficulty": 0.12,
    "technical_difficulty": 0.10,
    "pricing_power": 0.08,
    "capital_intensity": 0.06,
}
REQUIRED_COLUMNS: List[str] = ["node", *WEIGHTS.keys()]
OUTPUT_COLUMNS: List[str] = ["bottleneck_pressure_score", "rating"]


def parse_score(value: str | None, column: str, row_number: int) -> float:
    if value is None or not str(value).strip():
        raise ValueError(f"Row {row_number}: {column} is missing")
    try:
        score = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Row {row_number}: {column} must be numeric, got {value!r}") from exc
    if not math.isfinite(score):
        raise ValueError(f"Row {row_number}: {column} must be a finite number")
    if not 1.0 <= score <= 5.0:
        raise ValueError(f"Row {row_number}: {column} must be 1-5, got {score}")
    return score


def rating(score: float) -> str:
    if score >= 85.0:
        return "Severe chokepoint"
    if score >= 70.0:
        return "Strong bottleneck"
    if score >= 55.0:
        return "Moderate bottleneck"
    if score >= 40.0:
        return "Related / elastic"
    return "Not a bottleneck"


def scale_to_1_5(bottleneck_pressure_score: float) -> float:
    """Convert a 0-100 bottleneck pressure score to the 1-5 node quality scale."""
    return round(max(1.0, min(5.0, bottleneck_pressure_score / 20.0)), 2)


def score_row(row: Dict[str | None, str | None], row_number: int) -> Dict[str, str]:
    if None in row:
        raise ValueError(f"Row {row_number}: extra column(s) beyond CSV header")
    node_name = (row.get("node") or "").strip()
    if not node_name:
        raise ValueError(f"Row {row_number}: node name is missing")

    weighted_sum = sum(
        parse_score(row.get(col), col, row_number) * weight
        for col, weight in WEIGHTS.items()
    )
    score = round(100.0 * weighted_sum / 5.0, 1)

    result: Dict[str, str] = {
        str(k): ("" if v is None else str(v).strip())
        for k, v in row.items()
        if k is not None
    }
    result["node"] = node_name
    result["bottleneck_pressure_score"] = f"{score:.1f}"
    result["rating"] = rating(score)
    return result


def read_rows(path: Path) -> List[Dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Input CSV has no header row")
        missing = [col for col in REQUIRED_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        rows = [score_row(row, i + 2) for i, row in enumerate(reader)]
    rows.sort(key=lambda row: float(row["bottleneck_pressure_score"]), reverse=True)
    return rows


def _escape_md(value: str) -> str:
    return value.replace("\r\n", " ").replace("\n", " ").replace("|", "\\|")


def format_markdown(rows: Sequence[Dict[str, str]]) -> str:
    columns = ["Rank", "Node", "Bottleneck Score", "Rating", "Notes"]
    lines = [
        "| " + " | ".join(columns) + " |",
        "|---:|---|---:|---|---|",
    ]
    for idx, row in enumerate(rows, start=1):
        lines.append(
            "| "
            + " | ".join(
                [
                    str(idx),
                    _escape_md(row["node"]),
                    row["bottleneck_pressure_score"],
                    _escape_md(row["rating"]),
                    _escape_md(row.get("notes", "")),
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
    for col in OUTPUT_COLUMNS:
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
    parser = argparse.ArgumentParser(description="Score supply-chain bottleneck nodes.")
    parser.add_argument("csv_path", type=Path, help="Path to bottleneck nodes CSV")
    parser.add_argument("--output", "-o", type=Path, help="Optional output file path")
    parser.add_argument(
        "--format",
        "-f",
        choices=["csv", "markdown"],
        default="csv",
        help="Output format (default: csv)",
    )
    args = parser.parse_args()
    try:
        write_rows(read_rows(args.csv_path), args.output, output_format=args.format)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
