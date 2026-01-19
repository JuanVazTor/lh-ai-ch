import fitz

class PDFProcessingError(Exception):
    pass

async def extract_text_from_pdf(file_path: str) -> tuple[str, int]:
    try:
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        page_count = len(doc)
        doc.close()
        return text, page_count

    except Exception as e:
        raise PDFProcessingError(f"Failed to process PDF file {file_path}: Error: {str(e)}") from e
