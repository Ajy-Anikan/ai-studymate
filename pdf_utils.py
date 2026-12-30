from typing import Any
import fitz  # PyMuPDF


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping character chunks."""
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    step = max(1, chunk_size - overlap)
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += step
    return chunks


def extract_and_chunk_pdf(
    pdf_bytes: bytes,
    filename: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> tuple[list[dict[str, Any]], str]:
    """Extract text page-by-page (1-based) and split into overlapping chunks with metadata."""
    chunks: list[dict[str, Any]] = []
    pages_text: list[str] = []

    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for idx, page in enumerate(doc):
            page_num = idx + 1
            text = page.get_text("text") or ""
            cleaned = text.strip()
            if not cleaned:
                continue
            pages_text.append(f"[Page {page_num}]\n{cleaned}")
            for chunk in chunk_text(cleaned, chunk_size=chunk_size, overlap=overlap):
                chunks.append(
                    {
                        "text": chunk,
                        "metadata": {
                            "page": page_num,
                            "source": filename,
                        },
                    }
                )

    full_text = "\n\n".join(pages_text)
    return chunks, full_text
