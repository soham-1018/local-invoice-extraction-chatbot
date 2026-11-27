import streamlit as st
import json

from pdf_extractor import extract_text_from_bytes
from llm_extractor import extract_invoice_details, ask_invoice_chatbot


# Page configuration
st.set_page_config(
    page_title="Invoice AI Assistant",
    page_icon="📄",
    layout="wide"
)

# Title
st.title("📄 Invoice AI Assistant")
st.write(
    "Upload a PDF invoice to extract validated structured data, "
    "verify invoice math, and chat with the document."
)
st.caption("Powered by Google Gemini Multimodal API + Pydantic")


# Initialize session state
if "invoice_data" not in st.session_state:
    st.session_state.invoice_data = None

if "invoice_text" not in st.session_state:
    st.session_state.invoice_text = None

if "pdf_bytes" not in st.session_state:
    st.session_state.pdf_bytes = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# PDF upload
uploaded_file = st.file_uploader(
    "Upload your invoice PDF",
    type=["pdf"]
)

if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")

    if st.button("Extract Invoice Details"):
        try:
            pdf_bytes = uploaded_file.getvalue()

            with st.spinner("Reading PDF..."):
                invoice_text = extract_text_from_bytes(pdf_bytes)

            if not invoice_text.strip():
                st.info(
                    "No selectable text layer found. "
                    "Using Gemini Vision directly on the PDF."
                )

            with st.spinner("Gemini is extracting and validating invoice details..."):
                invoice_data = extract_invoice_details(
                    pdf_bytes=pdf_bytes,
                    invoice_text=invoice_text
                )

            if invoice_data:
                st.session_state.invoice_data = invoice_data
                st.session_state.invoice_text = invoice_text
                st.session_state.pdf_bytes = pdf_bytes
                st.session_state.chat_history = []
                st.success("Invoice extraction completed!")
            else:
                st.error("Invoice extraction failed. Check terminal logs for details.")

        except Exception as error:
            st.error(f"An error occurred: {error}")


# Display extracted information
if st.session_state.invoice_data:
    st.divider()
    st.subheader("Extracted Invoice Details")

    invoice_data = st.session_state.invoice_data

    # 1. Display Math Verification Status
    warnings = invoice_data.get("validation_warnings", [])
    if not warnings:
        st.success("✅ Math Verified: All line items, subtotals, and tax amounts match.")
    else:
        for warning in warnings:
            st.warning(f"⚠️ Math Discrepancy: {warning}")

    # 2. Display Top-Level Summary Fields (Excluding items & warnings)
    excluded_keys = {"items", "validation_warnings"}
    summary_fields = [
        (k, v) for k, v in invoice_data.items() if k not in excluded_keys
    ]

    col1, col2, col3 = st.columns(3)
    columns = [col1, col2, col3]

    for index, (key, value) in enumerate(summary_fields):
        with columns[index % 3]:
            st.metric(
                label=key.replace("_", " ").title(),
                value=str(value) if value is not None else "Not found"
            )

    # 3. Display Line Items in a Clean Table
    st.subheader("📦 Line Items")
    items = invoice_data.get("items", [])
    if items:
        st.dataframe(items, use_container_width=True, hide_index=True)
    else:
        st.info("No line items found on this invoice.")

    # 4. JSON Output & Download
    with st.expander("View extracted JSON"):
        st.json(invoice_data)

    json_data = json.dumps(
        invoice_data,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download JSON",
        data=json_data,
        file_name="invoice_extracted.json",
        mime="application/json"
    )

    st.divider()

    # 5. Multi-Turn Chatbot Section
    st.subheader("💬 Chat with your Invoice")

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_question = st.chat_input("Ask something about this invoice...")

    if user_question:
        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": user_question
            }
        )

        with st.chat_message("user"):
            st.write(user_question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    answer = ask_invoice_chatbot(
                        pdf_bytes=st.session_state.pdf_bytes,
                        invoice_data=st.session_state.invoice_data,
                        chat_history=st.session_state.chat_history,
                        user_question=user_question
                    )

                    st.write(answer)

                    st.session_state.chat_history.append(
                        {
                            "role": "assistant",
                            "content": answer
                        }
                    )

                except Exception as error:
                    st.error(f"Chat error: {error}")

else:
    st.info(
        "Upload an invoice PDF and click "
        "'Extract Invoice Details' to get started."
    )