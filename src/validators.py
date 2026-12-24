

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class InvoiceData(BaseModel):
    model_config = ConfigDict(extra="ignore")

    company_name: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    customer_name: Optional[str] = None
    product: Optional[str] = None
    quantity: Optional[float] = Field(default=None, ge=0)
    amount: Optional[float] = Field(default=None, ge=0)
    gst: Optional[float] = Field(default=None, ge=0)
    total: Optional[float] = Field(default=None, ge=0)



def check_invoice_total(invoice: InvoiceData) -> dict:
    """Check whether amount + GST equals the invoice total."""

    if (
        invoice.amount is None
        or invoice.gst is None
        or invoice.total is None
    ):
        return {
            "valid": False,
            "message": "Cannot verify: amount, GST, or total is missing."
        }

    expected_total = round(invoice.amount + invoice.gst, 2)
    actual_total = round(invoice.total, 2)

    if abs(expected_total - actual_total) < 0.01:
        return {
            "valid": True,
            "message": "Invoice total matches amount + GST."
        }

    return {
        "valid": False,
        "message": (
            f"Total mismatch. Expected {expected_total:.2f}, "
            f"but extracted {actual_total:.2f}."
        )
    }
