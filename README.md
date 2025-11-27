# AutoNews

A simple, dependency-minimal RSS collector that aggregates automotive news into automotive_news.csv and performs keyword frequency analysis across all fetched stories.

## What it does

- Fetches news from multiple RSS sources (e.g. Google News – Automotive)
- Filters articles between a given date range (`2022-01-01` to `2025-12-31`)
- Saves results to `automotive_news.csv`
- Extracts **top keywords** from titles + summaries to show main topics

## Quickstart
1) Ensure Python 3.10+ is available. Create/activate a virtualenv if you want:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
2) Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3) Run the collector:
   ```bash
   python scripts.py
   ```
   - Output: `automotive_news.csv` in the repo root plus keyword counts in the console.

## Configuration
- Edit `SOURCES` in `scripts.py` to add/remove RSS feeds.
- Adjust `DATE_START` and `DATE_END` (UTC) to control the date filter.
- Update `HEADERS` if your environment requires a different user agent.

## Troubleshooting
- No articles saved: verify network access and that sources still provide RSS.
- Empty after filtering: widen the date range in `scripts.py`.
- SSL/cert errors: try running again in the activated virtualenv so it uses your system certificates.
