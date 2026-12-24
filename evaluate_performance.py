



import csv
import json
import time
from pathlib import Path

from PIL import Image
from src.ocr import extract_text_from_image
from src.pdf_processor import process_pdf
from src.llm_extractor import extract_invoice_information

BASE_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = BASE_DIR / "sample_documents"
GROUND_TRUTH_FILE = BASE_DIR / "ground_truth.json"
OUTPUT_DIR = BASE_DIR / "output"

NUMERIC_FIELDS = {"quantity", "amount", "gst", "total"}


def normalize(value, field):
    if value is None:
        return None

    if field in NUMERIC_FIELDS:
        try:
            return round(float(str(value).replace(",", "").strip()), 2)
        except (ValueError, TypeError):
            return str(value).strip().casefold()

    return str(value).strip().casefold()


def extract_document_text(file_path):
    """Extract text from an image or PDF and measure extraction time."""
    start = time.perf_counter()

    if file_path.suffix.lower() == ".pdf":
        result = process_pdf(file_path.read_bytes())
        text = result["text"]
    else:
        with Image.open(file_path) as image:
            text = extract_text_from_image(image)

    elapsed = time.perf_counter() - start
    return text, elapsed


def main():
    if not GROUND_TRUTH_FILE.exists():
        raise FileNotFoundError("Create ground_truth.json first.")

    with open(GROUND_TRUTH_FILE, "r", encoding="utf-8") as file:
        ground_truth = json.load(file)

    OUTPUT_DIR.mkdir(exist_ok=True)

    invoice_rows = []
    field_rows = []

    total_correct = 0
    total_fields = 0

    for filename, expected_fields in ground_truth.items():
        file_path = DOCUMENTS_DIR / filename

        print(f"\nTesting: {filename}")

        if not file_path.exists():
            print("SKIPPED: File not found.")
            invoice_rows.append({
                "invoice": filename,
                "status": "FILE NOT FOUND",
                "correct_fields": 0,
                "total_fields": len(expected_fields),
                "accuracy_pct": 0,
                "ocr_seconds": "",
                "ai_seconds": "",
                "total_seconds": "",
            })
            continue

        try:
            text, ocr_seconds = extract_document_text(file_path)

            if not text.strip():
                raise ValueError("No text extracted from the document.")

            start = time.perf_counter()
            actual_fields = extract_invoice_information(text)
            ai_seconds = time.perf_counter() - start

            correct = 0

            for field, expected in expected_fields.items():
                actual = actual_fields.get(field)
                passed = normalize(actual, field) == normalize(expected, field)

                if passed:
                    correct += 1

                field_rows.append({
                    "invoice": filename,
                    "field": field,
                    "expected": expected,
                    "extracted": actual,
                    "correct": passed,
                })

                print(f"  {field}: {'PASS' if passed else 'FAIL'}")

            field_count = len(expected_fields)
            accuracy = (correct / field_count * 100) if field_count else 0
            total_seconds = ocr_seconds + ai_seconds

            total_correct += correct
            total_fields += field_count

            invoice_rows.append({
                "invoice": filename,
                "status": "OK",
                "correct_fields": correct,
                "total_fields": field_count,
                "accuracy_pct": round(accuracy, 2),
                "ocr_seconds": round(ocr_seconds, 2),
                "ai_seconds": round(ai_seconds, 2),
                "total_seconds": round(total_seconds, 2),
            })

            print(f"  Accuracy: {correct}/{field_count} ({accuracy:.2f}%)")
            print(f"  OCR: {ocr_seconds:.2f}s | AI: {ai_seconds:.2f}s")
            print(f"  Total: {total_seconds:.2f}s")

        except Exception as error:
            print(f"  ERROR: {error}")
            invoice_rows.append({
                "invoice": filename,
                "status": f"ERROR: {error}",
                "correct_fields": 0,
                "total_fields": len(expected_fields),
                "accuracy_pct": 0,
                "ocr_seconds": "",
                "ai_seconds": "",
                "total_seconds": "",
            })

    with open(
        OUTPUT_DIR / "benchmark_invoices.csv",
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=invoice_rows[0].keys())
        writer.writeheader()
        writer.writerows(invoice_rows)

    with open(
        OUTPUT_DIR / "benchmark_fields.csv",
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        columns = ["invoice", "field", "expected", "extracted", "correct"]
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(field_rows)

    overall_accuracy = (
        total_correct / total_fields * 100 if total_fields else 0
    )

    successful = [row for row in invoice_rows if row["status"] == "OK"]

    print("\n========== OVERALL BENCHMARK ==========")
    print(f"Invoices processed successfully: {len(successful)}")
    print(f"Correct fields: {total_correct}/{total_fields}")
    print(f"Overall field accuracy: {overall_accuracy:.2f}%")

    if successful:
        avg_ai = sum(row["ai_seconds"] for row in successful) / len(successful)
        avg_total = sum(row["total_seconds"] for row in successful) / len(successful)
        print(f"Average AI time: {avg_ai:.2f}s per invoice")
        print(f"Average total time: {avg_total:.2f}s per invoice")

    print("\nReports saved in the output folder:")
    print("  output/benchmark_invoices.csv")
    print("  output/benchmark_fields.csv")


if __name__ == "__main__":
    main()
