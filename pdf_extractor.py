import pymupdf


def extract_text_from_pdf(pdf_path):
    extracted_text = ""

    try:
        document = pymupdf.open(pdf_path)

        for page_number, page in enumerate(document):
            text = page.get_text("text")
            extracted_text += f"\n--- Page {page_number + 1} ---\n"
            extracted_text += text

        document.close()
        return extracted_text.strip()

    except Exception as error:
        print("PDF extraction error:", error)
        raise


def extract_text_from_bytes(pdf_bytes):
    extracted_text = ""

    try:
        document = pymupdf.open(stream=pdf_bytes, filetype="pdf")

        for page_number, page in enumerate(document):
            text = page.get_text("text")
            extracted_text += f"\n--- Page {page_number + 1} ---\n"
            extracted_text += text

        document.close()
        return extracted_text.strip()

    except Exception as error:
        print("PDF byte extraction error:", error)
        return ""


if __name__ == "__main__":
    pdf_path = "sample_invoices/invoice1.pdf"
    text = extract_text_from_pdf(pdf_path)

    print("\nExtracted Invoice Text:")
    print("-----------------------")
    print(text)
    print("\nTotal characters:", len(text))