# AI-Powered Invoice Extraction & Q&A Chatbot

An AI-powered invoice processing application built using Python, Streamlit, PyMuPDF, and Google Gemini. The application extracts structured information from PDF invoices, validates financial calculations, and allows users to interact with invoice documents through a conversational chatbot.

## 1. Project Overview

Businesses often receive invoices in different PDF formats and manually extract important information for accounting, reporting, and record management.

This project aims to automate that process using Large Language Models (LLMs).

The application allows users to:

- Upload PDF invoices through an interactive web interface.
- Extract text from PDF documents using PyMuPDF.
- Extract structured invoice information using Google Gemini.
- Identify invoice details, vendor and customer information, taxes, and line items.
- Generate structured JSON output using Pydantic schemas.
- Validate invoice calculations using Python.
- Display extracted information and validation warnings.
- Download extracted invoice data as JSON.
- Ask natural language questions about the uploaded invoice.
- Maintain conversational context during invoice Q&A.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface |
| PyMuPDF | PDF text extraction |
| Google Gemini | AI-powered invoice extraction and Q&A |
| Google Gen AI SDK | Gemini API integration |
| Pydantic | Structured output schema and data validation |
| Python JSON | Structured data representation |
| Requests | HTTP communication in supporting components |
| dotenv | Environment variable configuration |

## 3. Project Architecture

```text
                 PDF Invoice
                      |
                      v
              Streamlit Interface
                      |
                      v
               PDF Processing
                (PyMuPDF)
                      |
                      v
              Invoice Extraction
               (Google Gemini)
                      |
                      v
             Pydantic Schema
              Structured JSON
                      |
                      v
          Financial Validation
               (Python)
                      |
                      v
            Extracted Results
              /           \
             v             v
       JSON Download    Invoice Q&A
                            |
                            v
                      Google Gemini
                            |
                            v
                     Chatbot Response
```

## 4. Extracted Invoice Information

The application uses a predefined Pydantic schema to extract common invoice information.

### Invoice Details
- Invoice number
- Invoice date
- Due date

### Vendor Information
- Vendor name
- Vendor address
- Vendor tax ID
- Vendor GSTIN

### Customer Information
- Customer name
- Customer address
- Customer tax ID

### Line Items
- Product or service description
- Quantity
- Unit of measure
- Unit price
- Net amount
- Tax rate
- Gross amount

### Financial Summary
- Subtotal
- Tax amount
- Total amount
- Currency

The extraction prompt instructs the model to use null for unavailable information rather than inventing values.

## 5. Financial Validation

The application performs deterministic financial checks using Python after the LLM extracts the invoice data.

The validation logic checks:

- Whether quantity multiplied by unit price matches the extracted net amount.
- Whether the sum of line-item net amounts matches the invoice subtotal.
- Whether subtotal plus tax amount matches the invoice total.

Inconsistencies are returned as validation warnings.

These checks help identify potential extraction errors but do not guarantee that every extracted field is factually correct.

## 6. Invoice Q&A

The application includes a conversational interface for asking questions about an uploaded invoice.

Examples:

- What is the invoice number?
- Who is the vendor and customer?
- List all the products in the invoice.
- What is the total amount including tax?
- Which product has the highest value?
- Summarize the invoice.

The chatbot uses the uploaded PDF, extracted JSON data, and conversation history to generate responses.

It is instructed to answer using the invoice information and avoid inventing unavailable details.

## 7. Prerequisites

Install the following:

- Python 3.12
- Visual Studio Code
- Git
- A Google Gemini API key

Python downloads: https://www.python.org/downloads/

VS Code: https://code.visualstudio.com/

Git: https://git-scm.com/downloads

Google AI Studio: https://aistudio.google.com/

## 8. Download the Project

Clone the repository:

```bash
git clone https://github.com/soham-1018/local-invoice-extraction-chatbot.git
```

Navigate into the project directory:

```bash
cd local-invoice-extraction-chatbot
```

Alternatively, download the repository as a ZIP file and extract it.

## 9. Create a Python Virtual Environment

Create the environment:

```bash
py -3.12 -m venv myenv
```

Activate it in Windows PowerShell:

```powershell
.\myenv\Scripts\Activate.ps1
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

## 10. Install Dependencies

With the virtual environment activated:

```bash
pip install -r requirements.txt
```

## 11. Configure Gemini API

Create a `.env` file in the project root.

Add your API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your actual API key.

Never commit your `.env` file or expose your API key in a public repository.

## 12. Run the Application

From the project directory:

```bash
streamlit run app.py
```

The application should open in your browser.

If it does not open automatically, visit:

http://localhost:8501

## 13. How to Use

1. Launch the Streamlit application.
2. Upload a PDF invoice.
3. Click the invoice extraction button.
4. Wait for Gemini to process the document.
5. View the extracted invoice information.
6. Inspect the structured JSON output.
7. Review any financial validation warnings.
8. Download the extracted JSON if required.
9. Ask natural language questions through the chatbot.

## 14. Project Structure

```text
local-invoice-extraction-chatbot/
│
├── app.py              # Streamlit application and UI
├── llm_extractor.py    # Gemini extraction, schema and validation
├── pdf_extractor.py    # PDF text extraction using PyMuPDF
├── test_ollama.py      # Legacy Ollama experiment
├── requirements.txt    # Python dependencies
├── .env                # Gemini API key (not committed)
├── .gitignore          # Git exclusions
└── README.md           # Project documentation
```

## 15. Current Limitations

- Processes one invoice at a time.
- Initial PDF text extraction relies on a usable PDF text layer.
- Scanned PDFs may require a dedicated OCR pipeline.
- Extraction accuracy depends on document quality, layout, and LLM performance.
- A fixed Pydantic schema limits the output to predefined fields.
- Financial validation checks arithmetic but cannot guarantee factual correctness.
- No field-level source citations or confidence scoring.
- No persistent invoice database or historical invoice search.
- No automated extraction evaluation framework.
- No human review or approval workflow.
- Requires internet access and a valid Gemini API key.
- Invoice PDFs are sent to an external Gemini API for processing.

## 16. Future Improvements

Planned enhancements include:

- Evaluation framework using ground-truth invoice datasets.
- Accuracy and completeness metrics.
- Support for diverse invoice formats.
- Field-level evidence and confidence estimation.
- OCR support for scanned PDFs.
- Batch invoice processing.
- Persistent invoice storage and search.
- Human review and correction workflow.
- Improved validation and error handling.
- Production deployment and monitoring.

## 17. Privacy and Security

The application uses the Google Gemini API for invoice processing. Uploaded invoice documents are transmitted to Google's API.

Use only sample or authorized documents when testing the application.

Never upload confidential business documents without appropriate authorization.

Never commit API keys, credentials, or sensitive invoice information to a public repository.

---

**Project:** AI-Powered Invoice Extraction & Q&A Chatbot

**Language:** Python

**Interface:** Streamlit

**PDF Processing:** PyMuPDF

**LLM:** Google Gemini

**Structured Output:** Pydantic

**Validation:** Python-based financial checks
