import json

import pytest

from app.tools import file_reader


class FakeMCP:
    """Capture MCP tools without starting the server."""

    def __init__(self):
        self.tools = {}

    def tool(self):
        def decorator(func):
            self.tools[func.__name__] = func
            return func

        return decorator


@pytest.fixture
def read_file_tool(tmp_path, monkeypatch):
    """Create a temporary project and register the file-reader tool."""

    monkeypatch.setattr(file_reader, "PROJECT_ROOT", tmp_path)

    mcp = FakeMCP()
    file_reader.register_file_reader_tool(mcp)

    return mcp.tools["read_file"], tmp_path


def test_read_file_success(read_file_tool):
    tool, root = read_file_tool

    (root / "sample.txt").write_text("Hello\nWorld\nPython")

    result = json.loads(tool(file_path="sample.txt"))

    assert result["content"] == "Hello\nWorld\nPython"
    assert result["total_lines"] == 3
    assert result["truncated"] is False


def test_read_file_empty_path(read_file_tool):
    tool, _ = read_file_tool

    result = json.loads(tool(file_path="   "))

    assert result["error"] == "File path cannot be empty."


def test_read_file_invalid_start_line(read_file_tool):
    tool, root = read_file_tool

    (root / "sample.txt").write_text("Hello")

    result = json.loads(tool(file_path="sample.txt", start_line=0))

    assert result["error"] == "start_line must be at least 1."


def test_read_file_negative_end_line(read_file_tool):
    tool, root = read_file_tool

    (root / "sample.txt").write_text("Hello")

    result = json.loads(tool(file_path="sample.txt", end_line=-1))

    assert result["error"] == "end_line cannot be negative."


def test_read_file_nonexistent_file(read_file_tool):
    tool, _ = read_file_tool

    result = json.loads(tool(file_path="missing.txt"))

    assert result["error"] == "File does not exist."


def test_read_file_rejects_outside_directory(read_file_tool):
    tool, _ = read_file_tool

    result = json.loads(tool(file_path="../outside.txt"))

    assert "outside" in result["error"].lower()


def test_read_file_rejects_directory(read_file_tool):
    tool, root = read_file_tool

    (root / "folder").mkdir()

    result = json.loads(tool(file_path="folder"))

    assert result["error"] == "The specified path is not a file."


def test_read_file_rejects_env_file(read_file_tool):
    tool, root = read_file_tool

    (root / ".env").write_text("SECRET=value")

    result = json.loads(tool(file_path=".env"))

    assert result["error"] == (
        "Access to environment files is not allowed."
    )


def test_read_file_selected_line_range(read_file_tool):
    tool, root = read_file_tool

    (root / "sample.txt").write_text("Line 1\nLine 2\nLine 3\nLine 4")

    result = json.loads(
        tool(file_path="sample.txt", start_line=2, end_line=3)
    )

    assert result["content"] == "Line 2\nLine 3"
    assert result["start_line"] == 2
    assert result["end_line"] == 3


def test_read_file_start_line_exceeds_total_lines(read_file_tool):
    tool, root = read_file_tool

    (root / "sample.txt").write_text("Line 1\nLine 2")

    result = json.loads(
        tool(file_path="sample.txt", start_line=5)
    )

    assert result["error"] == (
        "start_line exceeds the total line count."
    )


def test_read_file_invalid_line_range(read_file_tool):
    tool, root = read_file_tool

    (root / "sample.txt").write_text("Line 1\nLine 2\nLine 3")

    result = json.loads(
        tool(file_path="sample.txt", start_line=3, end_line=2)
    )

    assert result["error"] == (
        "end_line must be greater than or equal to start_line."
    )


def test_read_file_exceeds_size_limit(read_file_tool, monkeypatch):
    tool, root = read_file_tool

    (root / "large.txt").write_text("Large file content")

    monkeypatch.setattr(file_reader, "MAX_FILE_SIZE", 5)

    result = json.loads(tool(file_path="large.txt"))

    assert result["error"] == (
        "File exceeds the 1 MB reading limit."
    )


def test_read_file_output_truncation(read_file_tool, monkeypatch):
    tool, root = read_file_tool

    (root / "sample.txt").write_text("A" * 100)

    monkeypatch.setattr(file_reader, "MAX_OUTPUT_CHARS", 20)

    result = json.loads(tool(file_path="sample.txt"))

    assert result["truncated"] is True
    assert len(result["content"]) == 20