from pathlib import Path

import pytest

from app.rag.ingest import ingest_pdf


def test_ingest_pdf_rejects_missing_file():
    with pytest.raises(FileNotFoundError):
        ingest_pdf("nonexistent.pdf")


def test_ingest_pdf_rejects_non_pdf_file(tmp_path):
    text_file = tmp_path / "sample.txt"
    text_file.write_text("This is not a PDF.")

    with pytest.raises(ValueError):
        ingest_pdf(str(text_file))

        