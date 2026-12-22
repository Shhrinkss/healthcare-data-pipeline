"""Checking the cleaned data before I trust it.

Validation doesn't fix anything -- it just reports what looks wrong, in plain
sentences. I learned the hard way (in coursework) that silently "fixing"
suspicious numbers hides real problems, so this module only complains.
"""

from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = ["country", "cases", "deaths", "recovered", "population"]
NON_NEGATIVE_COLUMNS = ["cases", "deaths", "recovered", "active", "critical", "tests", "population"]


def validate_dataframe(df: pd.DataFrame) -> list[str]:
    """Return a list of issue descriptions; an empty list means "looks fine"."""
    issues: list[str] = []

    if df.empty:
        return ["DataFrame is empty -- no country records to work with."]

    # Schema check first: if a column is missing, the checks below would
    # crash instead of telling me something useful.
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        issues.append(f"Missing required column(s): {', '.join(missing)}")
        return issues

    duplicated = df.loc[df["country"].duplicated(), "country"].tolist()
    if duplicated:
        issues.append(f"Duplicate country rows: {', '.join(map(str, duplicated))}")

    for column in NON_NEGATIVE_COLUMNS:
        if column in df.columns:
            bad = df.loc[df[column] < 0, "country"].tolist()
            if bad:
                issues.append(f"Negative {column} for: {', '.join(map(str, bad))}")

    # Range checks: deaths/recovered are subsets of cases, so they can never
    # be larger. If they are, the source data (or my cleaning) has a bug.
    for column in ["deaths", "recovered"]:
        bad = df.loc[df[column] > df["cases"], "country"].tolist()
        if bad:
            issues.append(f"{column} greater than cases for: {', '.join(map(str, bad))}")

    missing_cases = df.loc[df["cases"].isna(), "country"].tolist()
    if missing_cases:
        issues.append(f"Missing cases value for: {', '.join(map(str, missing_cases))}")

    missing_population = df.loc[df["population"].isna() | (df["population"] <= 0), "country"].tolist()
    if missing_population:
        issues.append(
            "Missing or zero population (cases_per_100k will be empty) for: "
            + ", ".join(map(str, missing_population))
        )

    return issues
