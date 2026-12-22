"""Cleaning tests: duplicates, bad values, derived columns."""

import pandas as pd
import pytest

from src.clean import clean_records, records_to_dataframe


def make_record(**overrides):
    record = {
        "country": "India",
        "continent": "Asia",
        "cases": 1000,
        "deaths": 10,
        "recovered": 900,
        "active": 90,
        "critical": 1,
        "tests": 5000,
        "population": 100_000,
    }
    record.update(overrides)
    return record


def test_clean_adds_derived_rates():
    df = clean_records([make_record()])
    row = df.iloc[0]
    assert row["death_rate_percent"] == pytest.approx(1.0)
    assert row["recovery_rate_percent"] == pytest.approx(90.0)
    assert row["cases_per_100k"] == pytest.approx(1000.0)


def test_clean_drops_rows_without_country_and_sorts_by_cases():
    df = clean_records(
        [
            make_record(country="Small", cases=10),
            make_record(country="", cases=99999),
            make_record(country=None, cases=88888),
            make_record(country="Big", cases=5000),
        ]
    )
    assert df["country"].tolist() == ["Big", "Small"]


def test_clean_keeps_largest_duplicate_country():
    df = clean_records(
        [make_record(cases=100), make_record(cases=2000), make_record(country="Japan", cases=50)]
    )
    india = df[df["country"] == "India"]
    assert len(india) == 1
    assert india.iloc[0]["cases"] == 2000


def test_clean_coerces_numeric_strings_and_bad_values():
    df = clean_records([make_record(cases="2500", deaths="not-a-number", active=None)])
    row = df.iloc[0]
    assert row["cases"] == 2500
    assert pd.isna(row["deaths"])  # unknown stays unknown, not a fake 0
    assert row["active"] == 0  # active is filled, by design


def test_records_to_dataframe_adds_missing_columns():
    df = records_to_dataframe([{"country": "India", "cases": 5}])
    assert "population" in df.columns
    assert pd.isna(df.iloc[0]["population"])
