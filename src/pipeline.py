"""The pipeline itself: fetch -> clean -> validate -> save -> summarise.

This module just wires the smaller pieces together. Keeping the steps in
their own modules (fetch/clean/validate/chart) made each one easy to test
on its own, which mattered more to me than clever structure.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import requests

from .chart import make_top_countries_chart
from .clean import clean_records
from .fetch import fetch_countries, load_sample
from .validate import validate_dataframe


def summarise(df: pd.DataFrame, source: str, issues: list[str]) -> dict:
    """Build a small summary dict -- the numbers I'd look at first."""
    top = df.iloc[0] if not df.empty else None
    return {
        "source": source,
        "countries": int(len(df)),
        "total_cases": int(df["cases"].sum(skipna=True)),
        "total_deaths": int(df["deaths"].sum(skipna=True)),
        "total_recovered": int(df["recovered"].sum(skipna=True)),
        "overall_death_rate_percent": round(
            float(df["deaths"].sum(skipna=True) / df["cases"].sum(skipna=True) * 100), 3
        )
        if df["cases"].sum(skipna=True)
        else None,
        "country_with_most_cases": str(top["country"]) if top is not None else None,
        "most_cases": int(top["cases"]) if top is not None and pd.notna(top["cases"]) else None,
        "continents": sorted(df["continent"].dropna().unique().tolist()),
        "validation_issues": issues,
    }


def run_pipeline(
    offline: bool = False,
    output_dir: str | Path = "outputs",
    sample_path: str | Path | None = None,
    top_n: int = 10,
) -> dict:
    """Run the full pipeline and write outputs. Returns the summary dict.

    If `offline` is False we try the live API first; if that fails (no
    internet, API down), we fall back to the bundled sample and say so in
    the summary's "source" field instead of crashing.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if offline:
        records, source = load_sample(sample_path), "offline sample (data/sample_countries.json)"
    else:
        try:
            records, source = fetch_countries(), "disease.sh API"
        except (requests.RequestException, ValueError) as exc:
            print(f"Live fetch failed ({exc}); falling back to the offline sample.")
            records = load_sample(sample_path)
            source = "offline sample (fallback after API error)"

    df = clean_records(records)
    issues = validate_dataframe(df)
    summary = summarise(df, source, issues)

    # CSV for spreadsheets/notebooks, JSON for anything programmatic.
    df.to_csv(output_dir / "cleaned_countries.csv", index=False)
    df.to_json(output_dir / "cleaned_countries.json", orient="records", indent=2)

    with (output_dir / "summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # Plain-text validation report: readable without opening JSON.
    report_lines = [f"Validation report ({source})", f"Countries checked: {len(df)}", ""]
    if issues:
        report_lines.append(f"{len(issues)} issue(s) found:")
        report_lines.extend(f"- {issue}" for issue in issues)
    else:
        report_lines.append("No issues found. Data passed all checks.")
    (output_dir / "validation_report.txt").write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    make_top_countries_chart(df, output_dir / "top_countries_by_cases.png", top_n=top_n)

    return summary
