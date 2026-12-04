from app.rag.document_loader import load_pdf


def test_load_pdf_rejects_missing_file():
    try:
        load_pdf("nonexistent.pdf")
        assert False
    except FileNotFoundError:
        assert True


def test_load_pdf_rejects_non_pdf_file():
    try:
        load_pdf("sample.txt")
        assert False
    except ValueError:
        assert True
        