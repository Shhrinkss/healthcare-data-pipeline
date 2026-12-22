"""Turning raw API records into a tidy DataFrame.

The API gives back a lot of fields I don't need for this project, and numbers
sometimes arrive as strings or go missing. Cleaning here means: keep the
columns I actually use, make sure numbers are really numbers, drop rows I
can't identify, and add a few derived columns that make comparisons fairer
(a raw case count means something different for India vs. Canada).
"""

from __future__ import annotations

import pandas as pd

# Columns I keep from the raw records, in the order I want them in outputs.
KEEP_COLUMNS = [
    "country",
    "continent",
    "cases",
    "deaths",
    "recovered",
    "active",
    "critical",
    "tests",
    "population",
]

NUMERIC_COLUMNS = ["cases", "deaths", "recovered", "active", "critical", "tests", "population"]


def records_to_dataframe(records: list[dict]) -> pd.DataFrame:
    """Build a DataFrame from raw records, keeping only known columns.

    Missing columns are added as empty so later steps can rely on the schema
    instead of checking "does this column exist?" everywhere.
    """
    df = pd.DataFrame.from_records(records)
    for column in KEEP_COLUMNS:
        if column not in df.columns:
            df[column] = pd.NA
    return df[KEEP_COLUMNS]


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean a raw DataFrame and add derived rate columns.

    Steps, in order:
    1. Trim country/continent text and drop rows with no country name
       (a row I can't label is useless in every output).
    2. Coerce numeric columns to numbers; anything unparseable becomes NaN.
    3. Drop duplicate countries, keeping the row with the most cases --
       if the source repeats a country, the bigger record is usually the
       more complete one.
    4. Fill missing counts with 0 for active/critical/tests, but leave
       cases/deaths/recovered/population as NaN if unknown, because
       inventing a 0 there would quietly corrupt the rates below.
    5. Add death/recovery rates and cases per 100k people.
    6. Sort by cases, biggest first -- that's how I read this data anyway.
    """
    df = df.copy()

    df["country"] = df["country"].astype("string").str.strip()
    df["continent"] = df["continent"].astype("string").str.strip()
    df = df[df["country"].notna() & (df["country"] != "")]

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.sort_values("cases", ascending=False, na_position="last")
    df = df.drop_duplicates(subset="country", keep="first")

    for column in ["active", "critical", "tests"]:
        df[column] = df[column].fillna(0)

    # Rates as percentages. Dividing by cases/population that are 0 or NaN
    # gives NaN, which is the honest answer -- validation reports it later.
    df["death_rate_percent"] = (df["deaths"] / df["cases"] * 100).round(3)
    df["recovery_rate_percent"] = (df["recovered"] / df["cases"] * 100).round(3)
    df["cases_per_100k"] = (df["cases"] / df["population"] * 100_000).round(1)

    df = df.sort_values("cases", ascending=False, na_position="last")
    return df.reset_index(drop=True)


def clean_records(records: list[dict]) -> pd.DataFrame:
    """Convenience wrapper: raw records in, cleaned DataFrame out."""
    return clean_dataframe(records_to_dataframe(records))
