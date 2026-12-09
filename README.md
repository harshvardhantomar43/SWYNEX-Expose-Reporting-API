# SWYNEX Technologies — Task 03: Expose Reporting API

## Project
A REST API for customer-wise invoice reporting using the supplied fictional practice dataset.

## Requirements
- Python 3.10+
- FastAPI
- Uvicorn
- HTTPX (for FastAPI test client)

## Setup
```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API
From this folder:
```bash
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000/docs` for interactive API documentation.

## Endpoints
- `GET /health` — service health.
- `GET /reports/customers` — summaries for all customers.
- `GET /reports/customers/{customer_code}` — summary for one customer.
- Optional query: `min_invoices` (integer >= 1) on the all-customers endpoint.

Each summary includes invoice count, subtotal, tax amount and grand total. Monetary calculations use `Decimal`; values are rounded to two decimal places for reporting.

## Error handling
- `400` — empty customer code.
- `404` — no records or unknown customer.
- `422` — invalid query constraint or malformed input CSV.
- `503` — missing input file.

## Input and assumptions
- `data/practice-data.csv` is the supplied synthetic input (160 records, 6 fields).
- `data/data-dictionary.csv` documents the supplied fields.
- `data/mock-input.json` is retained as a supplied example input.
- `quantity` must be greater than zero.
- `unit_price` must be zero or greater.
- `tax_rate` must be between 0 and 100 inclusive.
- No missing values are silently substituted. A malformed row stops report generation with a clear validation error.
- This is a local practice API only; it does not connect to production systems or real customer accounts.

## Tests
Run:
```bash
python -m unittest discover -s tests -v
```
The test suite covers a normal request, missing input, invalid constraint, and unknown customer.

## Deliverables
- `main.py`: Reporting API
- `data/`: supplied practice input and reference files
- `outputs/customer-summary.csv` and `.json`: generated customer summary
- `validation-template-completed.csv`: expected/observed test evidence
- `tests/test_api.py`: automated API tests
- `REPORT.md`: decisions, evidence and limitations
