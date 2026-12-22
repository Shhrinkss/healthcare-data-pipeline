# Healthcare Data Pipeline

A small ETL pipeline I built to practise the full flow of working with real-world
data: fetch it from a public API, clean it with pandas, check it for problems,
and save outputs I can actually use.

It works with country-level COVID-19 data from the free
[disease.sh API](https://disease.sh/) — cases, deaths, recovered, tests and
population per country. I'm a student, so this is a learning project, not a
production system or a medical tool. The data is public statistics, and the
point of the project is the pipeline around it.

## Features

- **Fetch** — pulls live data from the disease.sh API, with a bundled sample
  file (`data/sample_countries.json`) as an offline fallback. If the API can't
  be reached, the pipeline uses the sample and says so, instead of crashing.
- **Clean** — keeps only the columns I need, fixes number types, drops rows
  without a country, removes duplicate countries, and adds derived columns:
  death rate %, recovery rate %, and cases per 100k people (so countries of
  very different sizes can be compared fairly).
- **Validate** — schema and range checks (missing columns, negative values,
  deaths/recovered larger than cases, missing population) reported in plain
  language in `validation_report.txt`. It reports problems; it doesn't
  silently "fix" suspicious numbers.
- **Save** — cleaned data as CSV and JSON, a `summary.json` with totals and
  the country with the most cases, and the validation report.
- **Chart** — a Matplotlib bar chart of the top countries by total cases,
  in a pink-rose palette (my theme across projects).
- **CLI** — run the whole thing from the terminal with a few simple flags.
- **Tests** — pytest tests for cleaning, validation and the full offline
  pipeline. Tests never touch the network.

## Tech stack

- Python 3.10+
- pandas — cleaning and analysis
- Matplotlib — chart
- requests — calling the public API
- pytest — tests

## Setup

```bash
git clone https://github.com/Shhrinkss/healthcare-data-pipeline.git
cd healthcare-data-pipeline

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Offline run using the bundled sample data (no internet needed):

```bash
python -m src.cli --offline --output-dir outputs
```

Live run using the disease.sh API (falls back to the sample if the API is
unreachable):

```bash
python -m src.cli --output-dir outputs
```

Useful flags:

| Flag | What it does |
|---|---|
| `--offline` | Use `data/sample_countries.json` instead of the live API |
| `--output-dir` | Folder for outputs (default: `outputs`) |
| `--sample` | Path to a different sample JSON file |
| `--top-n` | How many countries to show in the chart (default: 10) |

After a run, the output folder contains:

```
outputs/
├── cleaned_countries.csv        # tidy data, sorted by cases
├── cleaned_countries.json       # same data as JSON records
├── summary.json                 # totals, top country, validation issues
├── validation_report.txt        # plain-language data quality report
└── top_countries_by_cases.png   # chart of the top countries
```

Run the tests:

```bash
python -m pytest
```

## Project structure

```
healthcare-data-pipeline/
├── data/
│   └── sample_countries.json   # offline sample (same shape as the API)
├── src/
│   ├── __init__.py
│   ├── fetch.py                # API fetch + sample loader
│   ├── clean.py                # pandas cleaning + derived columns
│   ├── validate.py             # schema/range checks, plain-language issues
│   ├── chart.py                # Matplotlib chart (pink-rose palette)
│   ├── pipeline.py             # wires fetch -> clean -> validate -> save
│   └── cli.py                  # argparse command-line interface
├── tests/
│   ├── test_clean.py
│   ├── test_validate.py
│   └── test_pipeline.py
├── requirements.txt
├── LICENSE
└── README.md
```

I split fetch / clean / validate / chart into separate modules on purpose:
when something breaks, it's much easier to tell whether the API, the data
shape, or my own code is the problem, and each piece can be tested alone.

## What I learned

- Real API data is messier than textbook datasets — types go missing,
  rows repeat, and "just load it into pandas" is only step one.
- Validation is worth writing even for a small project. Reporting an issue
  clearly is better than quietly producing a wrong chart.
- An offline sample makes a project runnable anywhere (and testable),
  even when the API or the internet is unavailable.

## Author

**Rinku Kumawat** — second-year BCA student at Avantika University, Ujjain,
learning Python, Big Data Analytics and data analytics.

- GitHub: [@Shhrinkss](https://github.com/Shhrinkss)
- Instagram: [@flamesbyher__](https://instagram.com/flamesbyher__)

## License

MIT — see [LICENSE](LICENSE).
