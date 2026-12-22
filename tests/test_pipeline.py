"""End-to-end offline pipeline + CLI tests (no network anywhere)."""

import json

import pandas as pd

from src.cli import main as cli_main
from src.fetch import load_sample
from src.pipeline import run_pipeline

EXPECTED_OUTPUTS = [
    "cleaned_countries.csv",
    "cleaned_countries.json",
    "summary.json",
    "validation_report.txt",
    "top_countries_by_cases.png",
]


def test_sample_file_loads():
    records = load_sample()
    assert len(records) >= 10
    assert all("country" in r and "cases" in r for r in records)


def test_offline_pipeline_writes_all_outputs(tmp_path):
    summary = run_pipeline(offline=True, output_dir=tmp_path)

    for name in EXPECTED_OUTPUTS:
        assert (tmp_path / name).is_file(), f"missing output: {name}"
    assert (tmp_path / "top_countries_by_cases.png").stat().st_size > 0

    assert summary["countries"] == len(load_sample())
    assert summary["country_with_most_cases"] == "USA"
    assert summary["total_cases"] > 0
    assert summary["validation_issues"] == []

    saved_summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert saved_summary["countries"] == summary["countries"]

    df = pd.read_csv(tmp_path / "cleaned_countries.csv")
    assert "death_rate_percent" in df.columns
    assert df["cases"].is_monotonic_decreasing  # sorted biggest first

    records = json.loads((tmp_path / "cleaned_countries.json").read_text(encoding="utf-8"))
    assert records[0]["country"] == "USA"
    assert "No issues found" in (tmp_path / "validation_report.txt").read_text(encoding="utf-8")


def test_cli_offline_run(tmp_path, capsys):
    exit_code = cli_main(["--offline", "--output-dir", str(tmp_path), "--top-n", "5"])
    out = capsys.readouterr().out
    assert exit_code == 0
    assert "Countries processed:" in out
    assert "Validation: no issues found" in out
    assert (tmp_path / "cleaned_countries.csv").is_file()
