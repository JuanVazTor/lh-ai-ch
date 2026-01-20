import fitz


async def extract_text_from_pdf(file_path: str) -> tuple[str, int]:
    try:
        doc = fitz.open(file_path)
    except Exception as e:
        raise ValueError("Invalid or corrupted PDF file") from e
    try:
        chunks: list[str] = []
        for page in doc:
            chunks.append(page.get_text())
        return "".join(chunks), len(doc)
    finally:
        doc.close()
