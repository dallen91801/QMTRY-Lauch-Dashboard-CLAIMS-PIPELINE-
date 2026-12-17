# Claims Denials Dashboard

[![tests](https://github.com/dallen91801/QMTRY-Lauch-Dashboard-CLAIMS-PIPELINE-/actions/workflows/tests.yml/badge.svg)](https://github.com/dallen91801/QMTRY-Lauch-Dashboard-CLAIMS-PIPELINE-/actions/workflows/tests.yml)

A Streamlit dashboard for the revenue cycle KPIs a denial-prevention project is measured on: denial rate (overall, by month, by payer), top denial reasons by CARC code, dollars at risk, and average days to pay. It exports a prioritized outreach queue for the appeals team. Runs on 50,000 synthetic claims; no PHI.

<p align="center">
  <img src="assets/denial_rate_by_month.png" alt="Denial rate by month" width="48%"/>
  <img src="assets/denial_rate_by_payer.png" alt="Denial rate by payer" width="48%"/>
  <br/>
  <img src="assets/top_denials.png" alt="Top denial reasons" width="60%"/>
</p>

## What the demo data shows

| KPI | Value |
|---|---|
| Claims (Sep 2024 – Aug 2025) | 50,000 |
| Denial rate | 8.3% (4,175 denied) |
| Highest / lowest payer denial rate | Aetna 10.4% / Medicare 6.0% |
| Top denial reason | CO-16, missing or invalid claim information: 950 claims, $283K billed |
| Average days to pay (paid claims) | 20.5 |

The top two reasons, CO-16 (missing information) and CO-97 (bundling), are front-end, preventable denials. In a real project those would be the first targets for registration and charge-capture edits, with this dashboard tracking the before-and-after trend.

## Features

- KPI row: claims, denial rate, billed, paid, average days to pay
- Filters: payer and service-date range
- Denial rate by month and by payer
- Top denial reasons with CARC descriptions and billed dollars at risk
- Outreach queue CSV export (denied claims sorted by billed amount)

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
pytest -q                                           # KPI unit tests
```

## How it's built

```
data/sample/claims_demo.csv   synthetic claim headers (payer, dates, billed/allowed/paid, status, CARC, days to pay)
app/metrics.py                KPI calculations, kept separate from the UI so they can be unit tested
app/streamlit_app.py          dashboard
tests/test_metrics.py         unit tests plus data-contract checks (unique claim IDs, allowed <= billed)
```

## Roadmap

Not yet implemented:
- Build the canonical claims table from Synthea or from X12 835 remittance files
- Cost-to-collect (needs labor and vendor cost inputs)
- Denial trend before and after a front-end edit, with a target line

## License

MIT
