import json
from pathlib import Path

import pytest

from app.tools import project_tools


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
def list_files_tool(tmp_path, monkeypatch):
    """Create a temporary project and register the file-listing tool."""

    monkeypatch.setattr(project_tools, "PROJECT_ROOT", tmp_path)

    mcp = FakeMCP()
    project_tools.register_project_tools(mcp)

    return mcp.tools["list_project_files"], tmp_path


def test_list_project_files_success(list_files_tool):
    tool, root = list_files_tool

    (root / "main.py").write_text("print('Hello')")
    (root / "README.md").write_text("# Project")

    result = json.loads(tool())

    assert result["total_files"] == 2
    assert "main.py" in result["files"]
    assert "README.md" in result["files"]


def test_list_project_files_invalid_max_files(list_files_tool):
    tool, _ = list_files_tool

    result = json.loads(tool(max_files=0))

    assert "error" in result
    assert "max_files" in result["error"]


def test_list_project_files_max_files_limit(list_files_tool):
    tool, root = list_files_tool

    for i in range(5):
        (root / f"file_{i}.txt").write_text("test")

    result = json.loads(tool(max_files=2))

    assert result["total_files"] == 2
    assert len(result["files"]) == 2


def test_list_project_files_nonexistent_directory(list_files_tool):
    tool, _ = list_files_tool

    result = json.loads(tool(relative_path="missing"))

    assert "error" in result
    assert result["error"] == "Directory does not exist."


def test_list_project_files_rejects_outside_directory(list_files_tool):
    tool, _ = list_files_tool

    result = json.loads(tool(relative_path="../outside"))

    assert "error" in result
    assert "outside" in result["error"].lower()


def test_list_project_files_ignores_env_files(list_files_tool):
    tool, root = list_files_tool

    (root / ".env").write_text("SECRET=value")
    (root / ".env.local").write_text("SECRET=value")
    (root / "config.py").write_text("DEBUG=True")

    result = json.loads(tool())

    assert result["total_files"] == 1
    assert result["files"] == ["config.py"]


def test_list_project_files_ignores_directories(list_files_tool):
    tool, root = list_files_tool

    ignored = root / "venv"
    ignored.mkdir()
    (ignored / "hidden.py").write_text("ignored")

    (root / "main.py").write_text("visible")

    result = json.loads(tool())

    assert result["files"] == ["main.py"]
    assert "venv/hidden.py" not in result["files"]


def test_list_project_files_specific_directory(list_files_tool):
    tool, root = list_files_tool

    folder = root / "app"
    folder.mkdir()
    (folder / "server.py").write_text("server")

    result = json.loads(tool(relative_path="app"))

    assert result["directory"] == "app"
    assert result["files"] == [
        str(Path("app") / "server.py")
    ]


def test_list_project_files_empty_directory(list_files_tool):
    """Verify that an empty directory returns an empty file list."""

    tool, _ = list_files_tool

    result = json.loads(tool())

    assert result["total_files"] == 0
    assert result["files"] == []
