import os
import pytest
from tools.document import binary_document_to_markdown, document_path_to_markdown

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")
DOCX_FIXTURE = os.path.join(FIXTURES_DIR, "mcp_docs.docx")
PDF_FIXTURE = os.path.join(FIXTURES_DIR, "mcp_docs.pdf")


class TestBinaryDocumentToMarkdown:
    def test_fixture_files_exist(self):
        """Verify test fixtures exist."""
        assert os.path.exists(DOCX_FIXTURE), (
            f"DOCX fixture not found at {DOCX_FIXTURE}"
        )
        assert os.path.exists(PDF_FIXTURE), (
            f"PDF fixture not found at {PDF_FIXTURE}"
        )

    def test_binary_document_to_markdown_with_docx(self):
        """Test converting a DOCX document to markdown."""
        # Read binary content from the fixture
        with open(DOCX_FIXTURE, "rb") as f:
            docx_data = f.read()

        # Call function
        result = binary_document_to_markdown(docx_data, "docx")

        # Basic assertions to check the conversion was successful
        assert isinstance(result, str)
        assert len(result) > 0
        # Check for typical markdown formatting - this will depend on your actual test file
        assert "#" in result or "-" in result or "*" in result

    def test_binary_document_to_markdown_with_pdf(self):
        """Test converting a PDF document to markdown."""
        # Read binary content from the fixture
        with open(PDF_FIXTURE, "rb") as f:
            pdf_data = f.read()

        # Call function
        result = binary_document_to_markdown(pdf_data, "pdf")

        # Basic assertions to check the conversion was successful
        assert isinstance(result, str)
        assert len(result) > 0
        # Check for typical markdown formatting - this will depend on your actual test file
        assert "#" in result or "-" in result or "*" in result


class TestDocumentPathToMarkdown:
    def test_converts_docx_file_at_path(self):
        """Reading a DOCX by path matches converting its bytes directly."""
        with open(DOCX_FIXTURE, "rb") as f:
            expected = binary_document_to_markdown(f.read(), "docx")

        assert document_path_to_markdown(DOCX_FIXTURE) == expected

    def test_converts_pdf_file_at_path(self):
        """Reading a PDF by path matches converting its bytes directly."""
        with open(PDF_FIXTURE, "rb") as f:
            expected = binary_document_to_markdown(f.read(), "pdf")

        assert document_path_to_markdown(PDF_FIXTURE) == expected

    def test_missing_file_returns_error_message(self):
        """A path that does not exist yields an error string, not an exception."""
        missing = os.path.join(FIXTURES_DIR, "no_such_document.pdf")

        result = document_path_to_markdown(missing)

        assert result.startswith("Error:")
        assert missing in result

    def test_directory_path_returns_error_message(self):
        """A path pointing at a directory yields an error string, not an exception."""
        result = document_path_to_markdown(FIXTURES_DIR)

        assert result.startswith("Error:")

    def test_unsupported_extension_returns_error_message(self, tmp_path):
        """An extension outside the supported set is rejected before conversion."""
        unsupported = tmp_path / "spreadsheet.xlsx"
        unsupported.write_bytes(b"not really a spreadsheet")

        result = document_path_to_markdown(str(unsupported))

        assert result.startswith("Error:")
        assert "xlsx" in result

    def test_uppercase_extension_is_accepted(self, tmp_path):
        """Extension matching is case-insensitive, so .PDF is not rejected."""
        with open(PDF_FIXTURE, "rb") as f:
            pdf_bytes = f.read()
        upper = tmp_path / "mcp_docs.PDF"
        upper.write_bytes(pdf_bytes)

        result = document_path_to_markdown(str(upper))

        assert result == binary_document_to_markdown(pdf_bytes, "pdf")
