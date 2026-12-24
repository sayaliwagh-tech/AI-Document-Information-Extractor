


from pprint import pprint

from src.llm_extractor import extract_invoice_information


sample_text = """
ABC TECHNOLOGIES
Invoice Number: INV-1001
Invoice Date: 17/10/2026
Customer: XYZ Solutions
Product: Laptop
Quantity: 1
Amount: 50000
GST: 9000
Total: 59000
"""

result = extract_invoice_information(sample_text)
pprint(result)
