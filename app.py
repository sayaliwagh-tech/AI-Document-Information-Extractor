
import json

import pandas as pd
import streamlit as st
from PIL import Image

from src.pdf_processor import process_pdf
from src.ocr import extract_text_from_image
from src.llm_extractor import extract_invoice_information
from src.validators import InvoiceData, check_invoice_total


st.set_page_config(
    page_title="DocuAI Extractor",
    page_icon="📄",
    layout="wide",
)


# -------------------- CUSTOM STYLING --------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg, #0b1020 0%, #111827 55%, #17152b 100%
    );
}

.block-container {
    max-width: 1200px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

p, label {
    color: #cbd5e1;
}

[data-testid="stSidebar"] {
    background: #101629;
    border-right: 1px solid #29324a;
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid #5145a5;
    background: #6d5ce7;
    color: white;
    font-weight: 600;
    padding: 0.55rem 1rem;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #8172f2;
    color: white;
    border-color: #a78bfa;
}

[data-testid="stFileUploader"] {
    background: rgba(31, 41, 55, 0.65);
    border: 1px dashed #8172f2;
    border-radius: 14px;
    padding: 1rem;
}

[data-testid="stMetric"] {
    background: rgba(30, 41, 59, 0.8);
    border: 1px solid #374151;
    padding: 1rem;
    border-radius: 14px;
}

[data-testid="stMetricLabel"] {
    color: #a5b4fc;
}

[data-testid="stMetricValue"] {
    color: #ffffff;
}

[data-testid="stExpander"] {
    border: 1px solid #374151;
    border-radius: 12px;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: #374151;
}
</style>
""", unsafe_allow_html=True)


# -------------------- SESSION STATE --------------------

if "invoice_text" not in st.session_state:
    st.session_state["invoice_text"] = ""

if "invoice_data" not in st.session_state:
    st.session_state["invoice_data"] = None

if "validation_result" not in st.session_state:
    st.session_state["validation_result"] = None

if "current_doc_key" not in st.session_state:
    st.session_state["current_doc_key"] = None


# -------------------- SIDEBAR NAVIGATION --------------------

with st.sidebar:
    st.markdown("## 📄 DocuAI")
    st.caption("AI-Powered Document Automation")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Upload Document",
            "Extracted Results",
            "About the Project",
        ],
        key="navigation_page",
    )

    st.divider()

    st.markdown("### 🛠️ Technologies")
    st.markdown("""
    - Python
    - Streamlit
    - Tesseract OCR
    - Ollama LLM
    - Pydantic
    - Pandas
    """)

    st.divider()
    st.caption("AI portfolio project")


# -------------------- APP HEADER --------------------

st.markdown("""
<div style="
    padding: 1.8rem;
    border-radius: 18px;
    background: linear-gradient(120deg, #25204b, #172554);
    border: 1px solid #5145a5;
    margin-bottom: 1.5rem;
">
    <div style="
        color: #c4b5fd;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 2px;
    ">
        AI-POWERED DOCUMENT AUTOMATION
    </div>
    <h1 style="
        color: white;
        font-size: 2.35rem;
        margin: 0.6rem 0;
    ">
        📄 DocuAI Extractor
    </h1>
    <p style="
        color: #d1d5db;
        font-size: 1.05rem;
        margin-bottom: 0;
    ">
        Turn invoices into structured, validated data in seconds.
    </p>
</div>
""", unsafe_allow_html=True)


# -------------------- REUSABLE RESULTS DISPLAY --------------------

def show_invoice_results():
    invoice_data = st.session_state.get("invoice_data")

    if not invoice_data:
        st.info("No extracted invoice results available yet.")
        return

    validation_result = st.session_state.get("validation_result")

    st.subheader("✅ Invoice Validation")

    if validation_result:
        if validation_result["valid"]:
            st.success(validation_result["message"])
        else:
            st.warning(validation_result["message"])

    st.subheader("📊 Invoice Summary")

    col1, col2 = st.columns(2)

    col1.metric(
        "Invoice Number",
        invoice_data.get("invoice_number") or "Not found",
    )

    col2.metric(
        "Customer",
        invoice_data.get("customer_name") or "Not found",
    )

    col3, col4 = st.columns(2)

    amount = invoice_data.get("amount")
    total = invoice_data.get("total")

    col3.metric(
        "Subtotal",
        f"₹{amount:,.2f}" if amount is not None else "Not found",
    )

    col4.metric(
        "Total Amount",
        f"₹{total:,.2f}" if total is not None else "Not found",
    )

    with st.expander("View All Extracted Fields"):
        st.json(invoice_data)

    st.markdown("### 📥 Download Your Results")

    json_data = json.dumps(invoice_data, indent=2, ensure_ascii=False)
    csv_data = pd.DataFrame([invoice_data]).to_csv(index=False)

    download_col1, download_col2 = st.columns(2)

    with download_col1:
        st.download_button(
            "⬇️ Download JSON",
            data=json_data,
            file_name="invoice_data.json",
            mime="application/json",
            key="download_json",
            width="stretch",
        )

    with download_col2:
        st.download_button(
            "⬇️ Download CSV",
            data=csv_data,
            file_name="invoice_data.csv",
            mime="text/csv",
            key="download_csv",
            width="stretch",
        )


# -------------------- PAGE 1: UPLOAD DOCUMENT --------------------

if page == "Upload Document":

    st.subheader("📤 Upload Your Invoice")
    st.write("Choose a PDF or image to extract invoice information.")

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "png", "jpg", "jpeg"],
        key="invoice_uploader",
    )

    if uploaded_file is not None:

        doc_key = f"{uploaded_file.name}:{uploaded_file.size}"

        if st.session_state["current_doc_key"] != doc_key:
            st.session_state["current_doc_key"] = doc_key
            st.session_state["invoice_text"] = ""
            st.session_state["invoice_data"] = None
            st.session_state["validation_result"] = None

        file_bytes = uploaded_file.getvalue()

        st.success(f"Uploaded successfully: {uploaded_file.name}")

        st.caption(
            f"File size: {len(file_bytes) / 1024:.2f} KB"
        )

        if uploaded_file.type == "application/pdf":

            try:
                result = process_pdf(file_bytes)

                extracted_text = result["text"]
                st.session_state["invoice_text"] = extracted_text

                metric1, metric2 = st.columns(2)

                metric1.metric("Pages", result["page_count"])
                metric2.metric("OCR Pages", result["ocr_pages"])

            except Exception as error:
                st.error(f"Could not process PDF: {error}")

        else:
            image = Image.open(uploaded_file)

            st.image(
                image,
                caption="Uploaded invoice",
                width="stretch",
            )

            if st.button("🔍 Extract Text", width="stretch"):
                try:
                    with st.spinner("Reading document with OCR..."):
                        st.session_state["invoice_text"] = (
                            extract_text_from_image(image)
                        )

                    st.session_state["invoice_data"] = None
                    st.session_state["validation_result"] = None

                except Exception as error:
                    st.error(f"OCR failed: {error}")

        invoice_text = st.session_state["invoice_text"]

        if invoice_text:

            with st.expander("📝 View Extracted Text"):
                st.text(invoice_text)

            if st.button(
                "✨ Extract Invoice Information",
                type="primary",
                width="stretch",
            ):
                try:
                    with st.spinner(
                        "AI is extracting and validating invoice details..."
                    ):
                        raw_data = extract_invoice_information(invoice_text)

                        validated_invoice = InvoiceData.model_validate(
                            raw_data
                        )

                        invoice_data = validated_invoice.model_dump()

                        validation_result = check_invoice_total(
                            validated_invoice
                        )

                        st.session_state["invoice_data"] = invoice_data
                        st.session_state["validation_result"] = (
                            validation_result
                        )

                except Exception as error:
                    st.error(f"Extraction failed: {error}")

            if st.session_state["invoice_data"]:
                show_invoice_results()

        else:
            st.info("Click 'Extract Text' to read the uploaded image.")

    else:
        st.info("Upload a PDF or image to get started.")

        st.markdown("""
        **Supported formats:** PDF, PNG, JPG, JPEG

        **Workflow:** Upload → OCR → AI Extraction → Validation → Download
        """)


# -------------------- PAGE 2: EXTRACTED RESULTS --------------------

elif page == "Extracted Results":

    st.subheader("📊 Extracted Results")
    st.write("Review your latest invoice extraction and download the data.")

    show_invoice_results()


# -------------------- PAGE 3: ABOUT THE PROJECT --------------------

elif page == "About the Project":

    st.subheader("🤖 About DocuAI Extractor")

    st.write("""
    DocuAI Extractor is a document-processing application that uses
    OCR and a locally running language model to extract structured
    information from invoices.
    """)

    st.markdown("### ✨ Key Features")

    st.markdown("""
    - 📄 Upload PDF and image invoices
    - 🔍 Extract text with Tesseract OCR
    - 🧠 Extract invoice fields using Ollama
    - ✅ Validate extracted fields with Pydantic
    - 🧮 Check whether amount + GST equals the total
    - 📊 View invoice summary metrics
    - 📥 Download results as JSON or CSV
    """)

    st.markdown("### ⚙️ How It Works")

    st.markdown("""
    1. Upload an invoice.
    2. Extract its text using OCR or PDF text processing.
    3. Send the text to a local Ollama language model.
    4. Validate the structured response.
    5. Check the invoice arithmetic.
    6. Review and download the extracted information.
    """)

    st.markdown("### 🛡️ Privacy")

    st.write("""
    This project is configured to use a local Ollama endpoint for
    language-model extraction. Keep private documents and credentials
    secure, and verify your model and processing configuration before
    using sensitive business documents.
    """)

    st.markdown("### 🧰 Technology Stack")

    st.markdown("""
    `Python` · `Streamlit` · `Tesseract OCR` · `PyMuPDF` ·
    `Ollama` · `Pydantic` · `Pandas`
    """)
