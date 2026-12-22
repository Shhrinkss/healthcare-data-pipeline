"""Command-line entry point.

Usage:
    python -m src.cli --offline --output-dir outputs
    python -m src.cli --output-dir outputs          # live API, sample fallback
"""

from __future__ import annotations

import argparse
import json

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="healthcare-data-pipeline",
        description=(
            "Fetch country-level healthcare (COVID-19) data, clean and "
            "validate it with pandas, and save CSV/JSON outputs plus a chart."
        ),
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="use the bundled sample data instead of calling the live API",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="folder for the CSV/JSON/chart outputs (default: outputs)",
    )
    parser.add_argument(
        "--sample",
        default=None,
        help="path to a sample JSON file (default: data/sample_countries.json)",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=10,
        help="how many countries to show in the chart (default: 10)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    summary = run_pipeline(
        offline=args.offline,
        output_dir=args.output_dir,
        sample_path=args.sample,
        top_n=args.top_n,
    )

    print(f"Source: {summary['source']}")
    print(f"Countries processed: {summary['countries']}")
    print(f"Total cases: {summary['total_cases']:,}")
    print(f"Total deaths: {summary['total_deaths']:,}")
    print(f"Total recovered: {summary['total_recovered']:,}")
    print(
        f"Most cases: {summary['country_with_most_cases']} "
        f"({summary['most_cases']:,})"
    )
    if summary["validation_issues"]:
        print(f"Validation issues: {len(summary['validation_issues'])} (see validation_report.txt)")
    else:
        print("Validation: no issues found")
    print(f"Outputs written to: {args.output_dir}/")
    print("\nSummary JSON:")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
