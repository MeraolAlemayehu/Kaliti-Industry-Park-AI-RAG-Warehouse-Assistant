"""Text extraction for supported formats. Raises ExtractionError on unreadable input."""
import csv
import io
from pathlib import Path

from pypdf import PdfReader
from docx import Document as DocxDocument


class ExtractionError(Exception):
    pass


def extract_text(path: Path, file_type: str) -> str:
    try:
        if file_type == "txt":
            return path.read_bytes().decode("utf-8", errors="replace")
        if file_type == "csv":
            return _csv_to_text(path)
        if file_type == "pdf":
            reader = PdfReader(str(path))
            return "\n\n".join((page.extract_text() or "") for page in reader.pages)
        if file_type == "docx":
            doc = DocxDocument(str(path))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.append(" | ".join(cell.text for cell in row.cells))
            return "\n".join(parts)
    except ExtractionError:
        raise
    except Exception as exc:  # corrupt or encrypted files
        raise ExtractionError(f"Could not read {file_type.upper()} file: {exc}") from exc
    raise ExtractionError(f"Unsupported file type: {file_type}")


def _csv_to_text(path: Path) -> str:
    raw = path.read_bytes().decode("utf-8", errors="replace")
    reader = csv.reader(io.StringIO(raw))
    lines = [" | ".join(cell.strip() for cell in row) for row in reader if any(c.strip() for c in row)]
    return "\n".join(lines)
