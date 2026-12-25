"""Turn an uploaded resume into plain text. Nothing is written to disk."""
import io
import zipfile

from docx import Document
from pypdf import PdfReader

MAX_BYTES = 2 * 1024 * 1024
MAX_CHARS = 20_000
MAX_PAGES = 15


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    try:
        if name.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(data))
            text = "\n".join(page.extract_text() or "" for page in reader.pages[:MAX_PAGES])
        elif name.endswith(".docx"):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                if sum(item.file_size for item in archive.infolist()) > 20 * MAX_BYTES:
                    raise ValueError("The document is too large when unpacked.")
            document = Document(io.BytesIO(data))
            cells = [c.text for t in document.tables for row in t.rows for c in row.cells]
            text = "\n".join([p.text for p in document.paragraphs] + cells)
        elif name.endswith(".txt"):
            text = data.decode("utf-8", errors="replace")
        else:
            raise ValueError("Upload a PDF, DOCX or TXT file.")
    except ValueError:
        raise
    except Exception as error:  # parsers raise many types for damaged files
        raise ValueError("The file could not be read.") from error
    if not text.strip():
        raise ValueError("No text found. A scanned image needs OCR first.")
    return text.strip()[:MAX_CHARS]
