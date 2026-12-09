from __future__ import annotations
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "practice-data.csv"
CENT = Decimal("0.01")

app = FastAPI(
    title="SWYNEX Invoice Reporting API",
    description="Customer-wise reporting for a fictional invoice-processing practice dataset.",
    version="1.0.0",
)

def money(value: Decimal) -> str:
    return str(value.quantize(CENT, rounding=ROUND_HALF_UP))

def load_invoices(path: Optional[Path] = None) -> list[dict]:
    path = path or DATA_FILE
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path.name}")
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"invoice_id", "date", "customer_code", "quantity", "unit_price", "tax_rate"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError("Input CSV is missing one or more required columns.")
        rows = []
        for line_no, row in enumerate(reader, start=2):
            try:
                invoice_id = (row.get("invoice_id") or "").strip()
                date = (row.get("date") or "").strip()
                customer = (row.get("customer_code") or "").strip()
                quantity = Decimal((row.get("quantity") or "").strip())
                unit_price = Decimal((row.get("unit_price") or "").strip())
                tax_rate = Decimal((row.get("tax_rate") or "").strip())
                if not invoice_id or not date or not customer:
                    raise ValueError("invoice_id, date and customer_code are required.")
                if quantity <= 0:
                    raise ValueError("quantity must be greater than 0.")
                if unit_price < 0:
                    raise ValueError("unit_price cannot be negative.")
                if tax_rate < 0 or tax_rate > 100:
                    raise ValueError("tax_rate must be between 0 and 100.")
                subtotal = quantity * unit_price
                tax = subtotal * tax_rate / Decimal("100")
                total = subtotal + tax
                rows.append({
                    "invoice_id": invoice_id,
                    "date": date,
                    "customer_code": customer,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "tax_rate": tax_rate,
                    "subtotal": subtotal,
                    "tax_amount": tax,
                    "grand_total": total,
                })
            except (InvalidOperation, ValueError) as exc:
                raise ValueError(f"Invalid row at line {line_no}: {exc}") from exc
    return rows

def customer_summary(rows: list[dict]) -> list[dict]:
    grouped = {}
    for row in rows:
        customer = row["customer_code"]
        item = grouped.setdefault(customer, {
            "customer_code": customer, "invoice_count": 0,
            "subtotal": Decimal("0"), "tax_amount": Decimal("0"),
            "grand_total": Decimal("0")
        })
        item["invoice_count"] += 1
        item["subtotal"] += row["subtotal"]
        item["tax_amount"] += row["tax_amount"]
        item["grand_total"] += row["grand_total"]
    result = []
    for customer in sorted(grouped):
        item = grouped[customer]
        result.append({
            "customer_code": item["customer_code"],
            "invoice_count": item["invoice_count"],
            "subtotal": money(item["subtotal"]),
            "tax_amount": money(item["tax_amount"]),
            "grand_total": money(item["grand_total"]),
        })
    return result

@app.get("/health")
def health():
    return {"status": "ok", "service": "invoice-reporting-api"}

@app.get("/reports/customers")
def get_customer_reports(min_invoices: int = Query(default=1, ge=1, description="Minimum invoices per customer")):
    try:
        rows = load_invoices()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    if not rows:
        raise HTTPException(status_code=404, detail="No invoice records are available.")
    summaries = [item for item in customer_summary(rows) if item["invoice_count"] >= min_invoices]
    return {"record_count": len(rows), "customer_count": len(summaries), "summaries": summaries}

@app.get("/reports/customers/{customer_code}")
def get_one_customer_report(customer_code: str):
    if not customer_code.strip():
        raise HTTPException(status_code=400, detail="customer_code must not be empty.")
    try:
        rows = load_invoices()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    match = [item for item in customer_summary(rows) if item["customer_code"].casefold() == customer_code.casefold()]
    if not match:
        raise HTTPException(status_code=404, detail=f"No invoices found for customer_code '{customer_code}'.")
    return match[0]
