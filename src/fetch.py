"""Getting the raw data: from the public API, or from the bundled sample.

I kept fetching separate from cleaning on purpose. When something breaks, I
want to know quickly whether the problem is "the API didn't answer" or
"the data came back in a shape I didn't expect" -- those need different fixes.
"""

from __future__ import annotations

import json
from pathlib import Path

import requests

# disease.sh is a free, public API. This endpoint returns one record per
# country with fields like cases, deaths, recovered, tests and population.
API_URL = "https://disease.sh/v3/covid-19/countries"

DEFAULT_SAMPLE_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_countries.json"


def fetch_countries(timeout: int = 15) -> list[dict]:
    """Fetch country-level COVID-19 data from the disease.sh API.

    Raises requests.RequestException if the request fails, so the caller can
    decide whether to fall back to the offline sample.
    """
    response = requests.get(API_URL, timeout=timeout)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, list):
        raise ValueError(f"Expected a list from the API, got {type(data).__name__}")
    return data


def load_sample(sample_path: str | Path | None = None) -> list[dict]:
    """Load the bundled sample data used for offline runs and tests.

    The sample has the same shape as the API response (just fewer countries),
    so the rest of the pipeline doesn't care where the data came from.
    """
    path = Path(sample_path) if sample_path else DEFAULT_SAMPLE_PATH
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Sample file {path} should contain a JSON list")
    return data
