# Task 03 Report — Expose Reporting API

## Objective
Expose customer-wise invoice summaries and return clear errors for invalid requests.

## Implementation
A FastAPI application exposes `/health`, `/reports/customers`, and `/reports/customers/{customer_code}`. The API reads the supplied CSV and groups invoice rows by `customer_code`. For each customer it reports invoice count, subtotal, tax amount and grand total. Decimal arithmetic is used to avoid binary floating-point issues.

## Processing rules and assumptions
- Supplied input: `data/practice-data.csv` (160 fictional records; fields are listed in `data/data-dictionary.csv`).
- `quantity` must be greater than zero; `unit_price` must be non-negative; `tax_rate` must be in the inclusive range 0–100.
- Missing required fields and malformed numeric values are errors; no missing values are silently filled.
- Monetary report values are rounded to two decimal places using ROUND_HALF_UP.
- API is intended for local/sandbox use only.

## Validation evidence
See `validation-template-completed.csv` and `test-results.txt`. Tests cover a successful summary request, missing input file, invalid `min_invoices` constraint, and unknown customer code. Expected and observed HTTP status codes are recorded.

## Limitations
- No authentication, authorization, database, pagination or production deployment is included.
- The API loads the CSV for each request; this is appropriate for the small practice dataset, not a high-volume production service.
- The dataset is synthetic and does not represent a real client.
