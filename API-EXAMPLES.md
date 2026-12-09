# API examples

Start server: `uvicorn main:app --reload`

- Health: `GET http://127.0.0.1:8000/health`
- All customer summaries: `GET http://127.0.0.1:8000/reports/customers`
- Filter customers by minimum invoice count: `GET http://127.0.0.1:8000/reports/customers?min_invoices=2`
- One customer: `GET http://127.0.0.1:8000/reports/customers/Customer%20Code%201`

Example successful response shape:
```json
{
  "record_count": 160,
  "customer_count": 5,
  "summaries": [
    {
      "customer_code": "Customer Code 1",
      "invoice_count": 32,
      "subtotal": "…",
      "tax_amount": "…",
      "grand_total": "…"
    }
  ]
}
```

Error examples:
- `GET /reports/customers?min_invoices=0` -> HTTP 422
- `GET /reports/customers/UNKNOWN-CUSTOMER` -> HTTP 404
- If the CSV is missing -> HTTP 503
