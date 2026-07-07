from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()


class InvoiceRequest(BaseModel):
    text: str


class InvoiceResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


@app.post("/extract", response_model=InvoiceResponse)
def extract(data: InvoiceRequest):

    text = data.text

    vendor = ""

    amount = 0.0

    currency = ""

    date = ""

    # -----------------------------
    # Currency
    # -----------------------------
    m = re.search(r"\b(USD|EUR|GBP)\b", text, re.I)

    if m:
        currency = m.group(1).upper()

    # -----------------------------
    # Date
    # -----------------------------
    m = re.search(r"2026-\d{2}-\d{2}", text)

    if m:
        date = m.group()

    # -----------------------------
    # Amount
    # -----------------------------
    m = re.search(
        r"(?:total|amount|due|payable)[^\d]*([0-9]+(?:\.[0-9]+)?)",
        text,
        re.I,
    )

    if m:
        amount = float(m.group(1))
    else:
        m = re.search(r"([0-9]+(?:\.[0-9]+)?)", text)

        if m:
            amount = float(m.group(1))

    # -----------------------------
    # Vendor
    # -----------------------------
    patterns = [
        r"Vendor[:\-]?\s*(.+)",
        r"Supplier[:\-]?\s*(.+)",
        r"From[:\-]?\s*(.+)",
    ]

    for p in patterns:
        m = re.search(p, text, re.I)

        if m:
            vendor = m.group(1).split("\n")[0].strip()
            break

    if vendor == "":
        lines = [l.strip() for l in text.splitlines() if l.strip()]

        if lines:
            vendor = lines[0]

    return InvoiceResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date,
    )