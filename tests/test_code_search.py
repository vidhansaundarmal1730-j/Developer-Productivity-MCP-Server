import json

import pytest

from app.tools import code_search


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
def search_code_tool(tmp_path, monkeypatch):
    """Create a temporary project and register the code-search tool."""

    monkeypatch.setattr(code_search, "PROJECT_ROOT", tmp_path)

    mcp = FakeMCP()
    code_search.register_code_search_tool(mcp)

    return mcp.tools["search_code"], tmp_path


def test_search_code_success(search_code_tool):
    tool, root = search_code_tool

    (root / "main.py").write_text(
        "def hello():\n"
        "    print('Hello World')\n"
    )

    result = json.loads(tool(query="Hello World"))

    assert result["total_matches"] == 1
    assert result["matches"][0]["file"] == "main.py"
    assert result["matches"][0]["line_number"] == 2
    assert "Hello World" in result["matches"][0]["line"]


def test_search_code_case_insensitive(search_code_tool):
    tool, root = search_code_tool

    (root / "main.py").write_text("DATABASE = 'PostgreSQL'\n")

    result = json.loads(tool(query="postgresql"))

    assert result["total_matches"] == 1


def test_search_code_empty_query(search_code_tool):
    tool, _ = search_code_tool

    result = json.loads(tool(query="   "))

    assert result["error"] == "Search query cannot be empty."


def test_search_code_query_too_long(search_code_tool):
    tool, _ = search_code_tool

    result = json.loads(tool(query="a" * 201))

    assert result["error"] == "Search query is too long."


def test_search_code_invalid_max_matches(search_code_tool):
    tool, _ = search_code_tool

    result = json.loads(tool(query="hello", max_matches=0))

    assert "error" in result
    assert "max_matches" in result["error"]


def test_search_code_max_matches_limit(search_code_tool):
    tool, root = search_code_tool

    (root / "main.py").write_text(
        "hello\n"
        "hello\n"
        "hello\n"
        "hello\n"
    )

    result = json.loads(tool(query="hello", max_matches=2))

    assert result["total_matches"] == 2
    assert len(result["matches"]) == 2


def test_search_code_nonexistent_directory(search_code_tool):
    tool, _ = search_code_tool

    result = json.loads(
        tool(query="hello", relative_path="missing")
    )

    assert result["error"] == "Directory does not exist."


def test_search_code_rejects_outside_directory(search_code_tool):
    tool, _ = search_code_tool

    result = json.loads(
        tool(query="hello", relative_path="../outside")
    )

    assert "outside" in result["error"].lower()


def test_search_code_ignores_env_files(search_code_tool):
    tool, root = search_code_tool

    (root / ".env").write_text("SECRET=hello\n")
    (root / ".env.local").write_text("SECRET=hello\n")
    (root / "config.py").write_text("DEBUG = True\n")

    result = json.loads(tool(query="hello"))

    assert result["total_matches"] == 0


def test_search_code_ignores_directories(search_code_tool):
    tool, root = search_code_tool

    ignored = root / "venv"
    ignored.mkdir()

    (ignored / "hidden.py").write_text("hello\n")
    (root / "main.py").write_text("visible\n")

    result = json.loads(tool(query="hello"))

    assert result["total_matches"] == 0


def test_search_code_recursive_search(search_code_tool):
    tool, root = search_code_tool

    folder = root / "app" / "tools"
    folder.mkdir(parents=True)

    (folder / "example.py").write_text("target_keyword\n")

    result = json.loads(tool(query="target_keyword"))

    assert result["total_matches"] == 1
    assert result["matches"][0]["file"] == (
        str(folder.relative_to(root) / "example.py")
    )


def test_search_code_returns_correct_line_numbers(search_code_tool):
    tool, root = search_code_tool

    (root / "main.py").write_text(
        "first line\n"
        "second line\n"
        "target keyword\n"
        "fourth line\n"
    )

    result = json.loads(tool(query="target keyword"))

    assert result["matches"][0]["line_number"] == 3


def test_search_code_skips_large_files(search_code_tool, monkeypatch):
    tool, root = search_code_tool

    (root / "large.py").write_text("hello\n")

    monkeypatch.setattr(code_search, "MAX_FILE_SIZE", 3)

    result = json.loads(tool(query="hello"))

    assert result["total_matches"] == 0


def test_search_code_no_matching_results(search_code_tool):
    tool, root = search_code_tool

    (root / "main.py").write_text("print('Hello')\n")

    result = json.loads(tool(query="database"))

    assert result["total_matches"] == 0
    assert result["matches"] == []


def test_search_code_truncates_long_matching_line(search_code_tool):
    tool, root = search_code_tool

    long_line = "target " + ("A" * 600)
    (root / "main.py").write_text(long_line)

    result = json.loads(tool(query="target"))

    assert result["total_matches"] == 1
    assert len(result["matches"][0]["line"]) == 500