# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

All commands run through `uv`. On Windows the venv activation path is `.venv\Scripts\activate` (the README's `source .venv/bin/activate` is the POSIX form).

```bash
uv venv                          # create the virtualenv
uv pip install -e .              # install this package in editable mode
uv run main.py                   # start the MCP server (stdio transport)
uv run pytest                    # run all tests
uv run pytest tests/test_document.py::TestBinaryDocumentToMarkdown::test_binary_document_to_markdown_with_pdf   # single test
uv run pytest -k docx            # run tests matching an expression
```

`uv run` re-syncs the environment from `uv.lock` before executing, so it can downgrade/replace packages that a bare `uv pip install` resolved to newer versions. `uv.lock` is the source of truth for what actually runs.

## Conventions

Every function argument gets an appropriate type annotation, along with the return type — not just MCP-exposed tools. This is non-negotiable in `tools/`, where FastMCP derives a tool's input schema straight from the signature, but applies equally to test helpers and internal functions.

## Architecture

A FastMCP server exposing document-processing utilities as MCP tools.

- `main.py` — the entire server wiring. It constructs `FastMCP("docs")` and registers plain Python functions as tools via `mcp.tool()(fn)`. This is the only place tools become visible to an MCP client.
- `tools/` — one module per functional area, holding ordinary functions with no MCP imports. Tools are testable in isolation and know nothing about the server.
- `tests/` — pytest suites that import functions from `tools/` directly and exercise them against binary fixtures in `tests/fixtures/`.

The key structural point: **registration is decoupled from definition**. A function existing in `tools/` does not make it an MCP tool — it must also be passed to `mcp.tool()` in `main.py`. Two tools are currently exposed: `tools.math.add` and `tools.document.document_path_to_markdown`. `tests/test_server.py` asserts the registered tool names, so a tool that is implemented but never wired up fails the suite.

`tools.document.binary_document_to_markdown` is deliberately *not* registered. Its first parameter is `bytes`, and MCP arguments cross the wire as JSON, where pydantic coerces a string by UTF-8 encoding it — which corrupts any real docx or pdf payload. It stays an internal helper that `document_path_to_markdown` delegates to. Exposing a bytes-in path would need a base64-decoding wrapper.

Tools in `tools/document.py` **return** failures as strings prefixed `Error:` rather than raising, so a caller gets one error convention to check. The extension allowlist (`SUPPORTED_EXTENSIONS`) is load-bearing, not defensive: markitdown does not reject unknown extensions, it falls back to decoding the file as plain text and returns garbage that looks like a successful conversion.

Document conversion is delegated to `markitdown` (`MarkItDown().convert()`), which takes a file-like object plus a `StreamInfo(extension=...)` hint rather than a path — so tools accept raw `bytes` and wrap them in `BytesIO`. Format support comes from the `markitdown[docx,pdf]` extras in `pyproject.toml`; adding a new format means adding the corresponding extra.

## Defining MCP Tools

From the README, plus the conventions visible in `tools/math.py`:

**Registration.** Register a function with the server in `main.py`:

```python
mcp.tool()(my_function)
```

**Parameters.** Use pydantic `Field` for parameter descriptions — these become the tool's input schema that the calling model reads:

```python
from pydantic import Field

def my_tool(
    param1: str = Field(description="Detailed description of this parameter"),
    param2: int = Field(description="Explain what this parameter does"),
) -> ReturnType:
    """Comprehensive docstring here"""
```

Annotate every parameter and the return type; FastMCP derives the schema from the signature.

**Docstrings.** The docstring is the tool description surfaced to the model, so it carries real weight. It should:

- Begin with a one-line summary
- Provide a detailed explanation of functionality
- Explain when to use (and when *not* to use) the tool
- Include usage examples with expected input and output

`tools/math.py::add` is the reference implementation of this docstring shape (summary → detail → "When to use:" bullets → doctest-style `>>>` examples).
