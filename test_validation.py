


from src.validators import InvoiceData

sample_data = {
    "company_name": "ABC TECHNOLOGIES",
    "invoice_number": "INV-1001",
    "invoice_date": "17/10/2026",
    "customer_name": "XYZ Solutions",
    "product": "Laptop",
    "quantity": "1",
    "amount": "50000",
    "gst": "9000",
    "total": "59000",
}

invoice = InvoiceData.model_validate(sample_data)

print(invoice.model_dump())
print("\nValidation successful!")
