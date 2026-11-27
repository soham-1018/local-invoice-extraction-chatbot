import os
import json
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from google.genai.errors import APIError

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.1-flash-lite"

client = genai.Client(api_key=GEMINI_API_KEY)


# 1. Pydantic Schemas for Strict Structured Output
class InvoiceItem(BaseModel):
    description: Optional[str] = Field(None, description="Product or service description")
    quantity: Optional[float] = Field(None, description="Numeric quantity ordered")
    unit: Optional[str] = Field(None, description="Unit of measure, e.g., pcs")
    unit_price: Optional[float] = Field(None, description="Net price per single unit without currency symbol")
    net_amount: Optional[float] = Field(None, description="Line item net worth (quantity * unit_price)")
    tax_rate: Optional[str] = Field(None, description="Tax or VAT percentage, e.g., 10%")
    gross_amount: Optional[float] = Field(None, description="Line item gross worth including tax")


class InvoiceSchema(BaseModel):
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    vendor_name: Optional[str] = None
    vendor_address: Optional[str] = None
    vendor_tax_id: Optional[str] = None
    vendor_gstin: Optional[str] = None
    customer_name: Optional[str] = None
    customer_address: Optional[str] = None
    customer_tax_id: Optional[str] = None
    tax_type: Optional[str] = Field(None, description="e.g., VAT, GST, CGST/SGST")
    items: list[InvoiceItem] = Field(default_factory=list)
    subtotal: Optional[float] = Field(None, description="Total net worth before tax")
    tax_amount: Optional[float] = Field(None, description="Total tax/VAT amount")
    total_amount: Optional[float] = Field(None, description="Total gross worth including tax")
    currency: Optional[str] = Field(None, description="Currency code, e.g., INR, USD")


# 2. Deterministic Python Math Verification
def validate_invoice_math(data: dict) -> list[str]:
    warnings = []
    items = data.get("items") or []
    calculated_subtotal = 0.0

    for idx, item in enumerate(items, start=1):
        qty = item.get("quantity")
        price = item.get("unit_price")
        net = item.get("net_amount")

        if qty is not None and price is not None and net is not None:
            expected_net = round(qty * price, 2)
            if abs(expected_net - round(net, 2)) > 0.05:
                warnings.append(
                    f"Item {idx} ({item.get('description', 'Unknown')}): "
                    f"Qty ({qty}) × Unit Price ({price}) = {expected_net}, "
                    f"but Net Amount is {net}."
                )

        if net is not None:
            calculated_subtotal += net

    subtotal = data.get("subtotal")
    tax_amount = data.get("tax_amount")
    total_amount = data.get("total_amount")

    if items and subtotal is not None:
        if abs(round(calculated_subtotal, 2) - round(subtotal, 2)) > 0.05:
            warnings.append(
                f"Sum of line item net amounts ({calculated_subtotal:,.2f}) "
                f"does not match Subtotal ({subtotal:,.2f})."
            )

    if subtotal is not None and tax_amount is not None and total_amount is not None:
        expected_total = round(subtotal + tax_amount, 2)
        if abs(expected_total - round(total_amount, 2)) > 0.05:
            warnings.append(
                f"Subtotal ({subtotal:,.2f}) + Tax ({tax_amount:,.2f}) = {expected_total:,.2f}, "
                f"which does not match Total Amount ({total_amount:,.2f})."
            )

    return warnings


# 3. Multimodal PDF + Text Extraction
def extract_invoice_details(pdf_bytes: bytes, invoice_text: str = ""):
    prompt = """
You are an intelligent invoice data extraction assistant.
Examine the attached invoice PDF carefully and extract all available fields and every line item into the required schema.
- Do not invent information; use null when a field is genuinely unavailable.
- Amounts and quantities must be numeric without currency symbols.
- Map equivalent labels (e.g., Seller -> vendor_name, Client -> customer_name, Net Worth -> net_amount / subtotal, Gross Worth -> gross_amount / total_amount).
"""
    if invoice_text.strip():
        prompt += f"\nREFERENCE EXTRACTED TEXT:\n{invoice_text}"

    contents = [
        types.Part.from_bytes(
            data=pdf_bytes,
            mime_type="application/pdf",
        ),
        prompt,
    ]

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=InvoiceSchema,
                temperature=0,
                thinking_config=types.ThinkingConfig(
                    thinking_level="low"
                ),
            ),
        )

        raw_response = response.text
        print("\nRAW GEMINI RESPONSE:")
        print(raw_response)

        extracted_data = json.loads(raw_response)
        extracted_data["validation_warnings"] = validate_invoice_math(extracted_data)

        return extracted_data

    except APIError as error:
        print("Gemini API error:", error)
        return None

    except (json.JSONDecodeError, KeyError, TypeError) as error:
        print("JSON parsing error:", error)
        return None


# 4. Multi-Turn Chatbot Helper
def ask_invoice_chatbot(
    pdf_bytes: bytes,
    invoice_data: dict,
    chat_history: list[dict],
    user_question: str,
) -> str:
    # Build recent conversation transcript for multi-turn memory
    history_lines = []
    for msg in chat_history[:-1]:  # Exclude the latest user question already appended
        role_label = "User" if msg["role"] == "user" else "Assistant"
        history_lines.append(f"{role_label}: {msg['content']}")
    history_text = "\n".join(history_lines) if history_lines else "No previous messages."

    prompt = f"""
You are an accurate invoice assistant.
Answer the user's question using ONLY the attached invoice PDF and the extracted JSON data below.
Use the conversation history to resolve follow-up references (such as "that item", "it", or "the second one").
Do not invent information. If the answer is unavailable in the invoice, clearly state that.

EXTRACTED JSON DATA:
{json.dumps(invoice_data, ensure_ascii=False, indent=2)}

CONVERSATION HISTORY:
{history_text}

CURRENT USER QUESTION:
{user_question}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(
                data=pdf_bytes,
                mime_type="application/pdf",
            ),
            prompt,
        ],
        config=types.GenerateContentConfig(
            temperature=0,
            thinking_config=types.ThinkingConfig(
                thinking_level="low"
            ),
        ),
    )

    return response.text


if __name__ == "__main__":
    from pathlib import Path
    from pdf_extractor import extract_text_from_pdf

    pdf_path = "sample_invoices/invoice1.pdf"
    print("Reading invoice...")

    pdf_bytes = Path(pdf_path).read_bytes()
    invoice_text = extract_text_from_pdf(pdf_path)

    print("Sending invoice to Gemini...")
    details = extract_invoice_details(pdf_bytes, invoice_text)

    if details:
        print("\nEXTRACTED INVOICE DETAILS")
        print("------------------------")
        print(json.dumps(details, indent=4))
    else:
        print("Extraction failed.")