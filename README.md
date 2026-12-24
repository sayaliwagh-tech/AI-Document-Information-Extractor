# DocuAI Extractor

An AI-powered invoice information extraction application built with Python, Streamlit, Tesseract OCR, and Ollama. It extracts structured information from PDF and image invoices, validates extracted data, and checks invoice calculations.

## Features

- Upload invoice documents in PDF and image formats.
- Extract text using Tesseract OCR.
- Process PDF documents using PyMuPDF.
- Extract structured invoice information using Ollama (Llama 3.2:3B).
- Generate structured JSON responses.
- Validate extracted information using Pydantic.
- Verify invoice calculations (Amount + GST = Total).
- View invoice summary metrics.
- Review and download extracted information.
- Evaluate extraction performance using benchmark data.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| Streamlit | Interactive web application |
| Tesseract OCR | Optical character recognition |
| PyMuPDF | PDF processing |
| Ollama | Local LLM inference |
| Llama 3.2:3B | Invoice information extraction |
| Pydantic | Data validation |
| Pandas | Data processing |
| Pillow | Image processing |

## Project Structure

```text
AI-Document-Information-Extractor/
│
├── app.py
├── evaluate_performance.py
├── requirements.txt
├── ground_truth.json
│
├── src/
│   ├── llm_extractor.py
│   ├── ocr.py
│   ├── pdf_processor.py
│   ├── prompts.py
│   ├── validators.py
│   └── text_cleaner.py
│
├── prompts/
│   ├── invoice_prompt.txt
│   └── resume_prompt.txt
│
├── tests/
│
├── sample_documents/
│   └── test_invoice.png
│
└── .gitignore
```

## Application Architecture

1. Upload an invoice in PDF or image format.
2. Extract document text using OCR or PDF text processing.
3. Send extracted text to the locally running Ollama model.
4. Generate structured JSON containing invoice information.
5. Validate the extracted information using Pydantic.
6. Verify invoice calculations.
7. Review and download the extracted results.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Document-Information-Extractor.git
cd AI-Document-Information-Extractor
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

Install Tesseract OCR on your system.

Download:
https://github.com/UB-Mannheim/tesseract/wiki

Ensure Tesseract is accessible through your system PATH.

### 5. Install Ollama

Download Ollama:

https://ollama.com/download

Pull the required model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running locally at:

```text
http://localhost:11434
```

### 6. Run the application

```bash
streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## Performance Evaluation

The project includes a benchmark evaluation using a manually prepared sample invoice.

| Metric | Result |
|---|---:|
| Test invoices | 1 |
| Total fields evaluated | 9 |
| Correctly extracted fields | 9 |
| Field-level accuracy | 100% |
| OCR processing time | 0.50 seconds |
| AI processing time | 18.64 seconds |
| Total processing time | 19.14 seconds |

**Note:** These results represent one sample invoice and should not be interpreted as a guarantee of accuracy across all invoice formats.

## Sample Invoice

The repository includes a sample invoice for demonstrating document extraction.

The sample contains fictional company and customer information.

## Security and Privacy

- The application uses a locally running Ollama model.
- Do not commit API keys, passwords, or `.env` files.
- Do not upload confidential invoices or customer documents.
- Review extracted information before using it for business purposes.

## Future Improvements

- Support additional document types.
- Improve OCR accuracy for low-quality scans.
- Add batch invoice processing.
- Expand automated testing.
- Add support for multiple LLM providers.
- Improve extraction accuracy through larger benchmark datasets.

## Author

**Sayali Wagh**

B.Tech Graduate | AI & ML | Python | Data Analytics | GenAI

- GitHub: https://github.com/sayaliwagh-tech
- LinkedIn: https://linkedin.com/in/waghsayali

---

If you find this project useful, consider giving the repository a star!
