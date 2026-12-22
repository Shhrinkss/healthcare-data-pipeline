"""Validation tests: good data passes, suspicious data gets reported."""

import pandas as pd

from src.clean import clean_records
from src.validate import validate_dataframe
from tests.test_clean import make_record


def test_valid_data_has_no_issues():
    df = clean_records(
        [make_record(), make_record(country="Japan", cases=500, deaths=5, recovered=450)]
    )
    assert validate_dataframe(df) == []


def test_empty_dataframe_is_reported():
    assert validate_dataframe(pd.DataFrame()) == [
        "DataFrame is empty -- no country records to work with."
    ]


def test_missing_required_column_is_reported():
    df = pd.DataFrame({"country": ["India"], "cases": [10]})
    issues = validate_dataframe(df)
    assert len(issues) == 1
    assert "Missing required column" in issues[0]


def test_negative_and_out_of_range_values_are_reported():
    df = clean_records(
        [
            make_record(country="Negland", cases=-5, deaths=0, recovered=0),
            make_record(country="Impossible", cases=100, deaths=150, recovered=50),
            make_record(country="Alsowrong", cases=100, deaths=1, recovered=101),
        ]
    )
    issues = "\n".join(validate_dataframe(df))
    assert "Negative cases for: Negland" in issues
    assert "deaths greater than cases for: Impossible" in issues
    assert "recovered greater than cases for: Alsowrong" in issues


def test_missing_population_is_reported():
    df = clean_records([make_record(population=None)])
    issues = validate_dataframe(df)
    assert any("population" in issue for issue in issues)
