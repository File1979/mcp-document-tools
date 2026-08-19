from markitdown import MarkItDown, StreamInfo
from pydantic import Field
from io import BytesIO
from pathlib import Path

SUPPORTED_EXTENSIONS = ("docx", "pdf")


def binary_document_to_markdown(binary_data: bytes, file_type: str) -> str:
    """Converts binary document data to markdown-formatted text."""
    md = MarkItDown()
    file_obj = BytesIO(binary_data)
    stream_info = StreamInfo(extension=file_type)
    result = md.convert(file_obj, stream_info=stream_info)
    return result.text_content


def document_path_to_markdown(
    file_path: str = Field(
        description="Path to the document to convert, absolute or relative to the server's working directory"
    ),
) -> str:
    """Convert a document stored on disk to markdown-formatted text.

    Reads the file at the given path, infers the document type from the
    file extension, and returns the converted markdown. Extension matching
    is case-insensitive, so "report.PDF" and "report.pdf" behave the same.

    When to use:
    - When you have a path to a document and need its contents as text
    - When the document is on the machine running this server

    When not to use:
    - For file types outside the supported set. These are rejected rather
      than converted, because markitdown would otherwise decode them as
      plain text and return unusable output that looks like a success.

    Failures are returned as a string starting with "Error:" instead of
    raising, so check for that prefix before treating the result as
    document content.

    Examples:
    >>> document_path_to_markdown("tests/fixtures/mcp_docs.pdf")
    'Overview

The Model Context Protocol allows applications to...'
    >>> document_path_to_markdown("missing.pdf")
    "Error: no readable file found at 'missing.pdf'"
    >>> document_path_to_markdown("pyproject.toml")
    "Error: unsupported file type '.toml'. Supported types: docx, pdf"
    """
    path = Path(file_path)
    if not path.is_file():
        return f"Error: no readable file found at '{file_path}'"
    extension = path.suffix.lstrip(".").lower()
    if extension not in SUPPORTED_EXTENSIONS:
        return (
            f"Error: unsupported file type '.{extension}'. "
            f"Supported types: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
    return binary_document_to_markdown(path.read_bytes(), extension)
