import json

import pytest

from app.tools import file_search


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
def search_files_tool(tmp_path, monkeypatch):
    """Create a temporary project and register the file-search tool."""

    monkeypatch.setattr(file_search, "PROJECT_ROOT", tmp_path)

    mcp = FakeMCP()
    file_search.register_file_search_tool(mcp)

    return mcp.tools["search_files"], tmp_path


def test_search_files_success(search_files_tool):
    tool, root = search_files_tool

    (root / "main.py").write_text("print('Hello')")
    (root / "test_main.py").write_text("test")
    (root / "README.md").write_text("# Project")

    result = json.loads(tool(query="main"))

    assert result["total_results"] == 2
    assert "main.py" in result["files"]
    assert "test_main.py" in result["files"]


def test_search_files_case_insensitive(search_files_tool):
    tool, root = search_files_tool

    (root / "MainFile.py").write_text("test")

    result = json.loads(tool(query="mainfile"))

    assert result["total_results"] == 1
    assert "MainFile.py" in result["files"]


def test_search_files_empty_query(search_files_tool):
    tool, _ = search_files_tool

    result = json.loads(tool(query="   "))

    assert result["error"] == "Search query cannot be empty."


def test_search_files_query_too_long(search_files_tool):
    tool, _ = search_files_tool

    result = json.loads(tool(query="a" * 201))

    assert result["error"] == "Search query is too long."


def test_search_files_invalid_max_results(search_files_tool):
    tool, _ = search_files_tool

    result = json.loads(tool(query="main", max_results=0))

    assert "error" in result
    assert "max_results" in result["error"]


def test_search_files_max_results_limit(search_files_tool):
    tool, root = search_files_tool

    for i in range(5):
        (root / f"main_{i}.py").write_text("test")

    result = json.loads(tool(query="main", max_results=2))

    assert result["total_results"] == 2
    assert len(result["files"]) == 2


def test_search_files_nonexistent_directory(search_files_tool):
    tool, _ = search_files_tool

    result = json.loads(
        tool(query="main", relative_path="missing")
    )

    assert result["error"] == "Directory does not exist."


def test_search_files_rejects_outside_directory(search_files_tool):
    tool, _ = search_files_tool

    result = json.loads(
        tool(query="main", relative_path="../outside")
    )

    assert "error" in result
    assert "outside" in result["error"].lower()


def test_search_files_ignores_env_files(search_files_tool):
    tool, root = search_files_tool

    (root / ".env").write_text("SECRET=value")
    (root / ".env.local").write_text("SECRET=value")
    (root / "config.py").write_text("DEBUG=True")

    result = json.loads(tool(query="env"))

    assert result["total_results"] == 0


def test_search_files_ignores_directories(search_files_tool):
    tool, root = search_files_tool

    ignored = root / "venv"
    ignored.mkdir()

    (ignored / "hidden_main.py").write_text("ignored")
    (root / "main.py").write_text("visible")

    result = json.loads(tool(query="main"))

    assert result["files"] == ["main.py"]
    assert "hidden_main.py" not in result["files"]


def test_search_files_recursive_search(search_files_tool):
    tool, root = search_files_tool

    folder = root / "app" / "tools"
    folder.mkdir(parents=True)

    (folder / "file_reader.py").write_text("reader")

    result = json.loads(tool(query="file_reader"))

    assert result["total_results"] == 1
    assert result["files"] == [
        str(folder.relative_to(root) / "file_reader.py")
    ]


def test_search_files_no_matching_results(search_files_tool):
    tool, root = search_files_tool

    (root / "main.py").write_text("test")

    result = json.loads(tool(query="database"))

    assert result["total_results"] == 0
    assert result["files"] == []