"""Unit tests for extraction, cleaning, and chunking."""
from pathlib import Path

import pytest

from app.document_processing.cleaning import chunk_text, clean_text
from app.document_processing.extractors import ExtractionError, extract_text


def test_clean_text_normalises_whitespace_and_nulls():
    raw = "Line one\x00\r\n\r\n\r\n\r\nLine   two\t\tend  "
    assert clean_text(raw) == "Line one\n\nLine two end"


def test_chunks_respect_size_limit():
    text = "\n\n".join(f"Paragraph {i}. " + "word " * 80 for i in range(30))
    chunks = chunk_text(text, chunk_size=400, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 400 for c in chunks)


def test_oversized_paragraph_is_split_with_overlap():
    text = "x" * 1000
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert all(len(c) <= 300 for c in chunks)
    assert "".join(c[:250] for c in chunks).count("x") > 0
    assert len(chunks) >= 4


def test_short_text_is_single_chunk():
    assert chunk_text("Hello world.", 800, 100) == ["Hello world."]


def test_empty_text_yields_no_chunks():
    assert chunk_text("   \n\n  ", 800, 100) == []


def test_invalid_chunk_size_rejected():
    with pytest.raises(ValueError):
        chunk_text("abc", 0, 0)


def test_csv_is_flattened_to_readable_rows(tmp_path: Path):
    p = tmp_path / "stock.csv"
    p.write_text("sku,qty,location\nA-100,40,Bay 3\n,,\nB-200,12,Bay 7\n", encoding="utf-8")
    text = extract_text(p, "csv")
    assert "A-100 | 40 | Bay 3" in text
    assert "B-200 | 12 | Bay 7" in text
    assert ",," not in text  # blank rows dropped


def test_unsupported_type_raises(tmp_path: Path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"123")
    with pytest.raises(ExtractionError):
        extract_text(p, "bin")
