import json
import subprocess

import pytest

from app.tools import git_tools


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
def git_status_tool(monkeypatch):
    """Register Git tool and replace the project root."""

    monkeypatch.setattr(
        git_tools,
        "PROJECT_ROOT",
        git_tools.Path("C:/fake_project")
    )

    mcp = FakeMCP()
    git_tools.register_git_tools(mcp)

    return mcp.tools["get_git_status"]


def mock_git_success(monkeypatch, stdout):
    """Mock a successful Git command."""

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args[0],
            returncode=0,
            stdout=stdout,
            stderr=""
        )

    monkeypatch.setattr(git_tools.subprocess, "run", fake_run)


def test_git_status_clean_repository(git_status_tool, monkeypatch):
    mock_git_success(
        monkeypatch,
        "## main\n"
    )

    result = json.loads(git_status_tool())

    assert result["branch"] == "main"
    assert result["is_clean"] is True
    assert result["summary"]["staged"] == 0
    assert result["summary"]["modified"] == 0
    assert result["summary"]["untracked"] == 0


def test_git_status_modified_file(git_status_tool, monkeypatch):
    mock_git_success(
        monkeypatch,
        "## main\n"
        " M app/server.py\n"
    )

    result = json.loads(git_status_tool())

    assert result["is_clean"] is False
    assert result["summary"]["modified"] == 1
    assert result["files"]["modified"][0]["file"] == "app/server.py"


def test_git_status_staged_file(git_status_tool, monkeypatch):
    mock_git_success(
        monkeypatch,
        "## main\n"
        "M  app/server.py\n"
    )

    result = json.loads(git_status_tool())

    assert result["summary"]["staged"] == 1
    assert result["files"]["staged"][0]["file"] == "app/server.py"


def test_git_status_untracked_file(git_status_tool, monkeypatch):
    mock_git_success(
        monkeypatch,
        "## main\n"
        "?? README.md\n"
    )

    result = json.loads(git_status_tool())

    assert result["summary"]["untracked"] == 1
    assert result["files"]["untracked"][0]["file"] == "README.md"


def test_git_status_deleted_file(git_status_tool, monkeypatch):
    mock_git_success(
        monkeypatch,
        "## main\n"
        " D old_file.py\n"
    )

    result = json.loads(git_status_tool())

    assert result["summary"]["deleted"] == 1
    assert result["summary"]["modified"] == 1


def test_git_status_renamed_file(git_status_tool, monkeypatch):
    mock_git_success(
        monkeypatch,
        "## main\n"
        "R  old.py -> new.py\n"
    )

    result = json.loads(git_status_tool())

    assert result["summary"]["renamed"] == 1
    assert result["summary"]["staged"] == 1


def test_git_status_conflicted_file(git_status_tool, monkeypatch):
    mock_git_success(
        monkeypatch,
        "## main\n"
        "UU app/server.py\n"
    )

    result = json.loads(git_status_tool())

    assert result["summary"]["conflicted"] == 1
    assert result["files"]["conflicted"][0]["file"] == "app/server.py"


def test_git_status_git_not_installed(git_status_tool, monkeypatch):
    def fake_run(*args, **kwargs):
        raise FileNotFoundError()

    monkeypatch.setattr(git_tools.subprocess, "run", fake_run)

    result = json.loads(git_status_tool())

    assert result["error"] == (
        "Git is not installed or unavailable in PATH."
    )


def test_git_status_timeout(git_status_tool, monkeypatch):
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd="git status",
            timeout=8
        )

    monkeypatch.setattr(git_tools.subprocess, "run", fake_run)

    result = json.loads(git_status_tool())

    assert result["error"] == "Git status timed out after 8 seconds."


def test_git_status_command_failure(git_status_tool, monkeypatch):
    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args[0],
            returncode=128,
            stdout="",
            stderr="fatal: not a git repository"
        )

    monkeypatch.setattr(git_tools.subprocess, "run", fake_run)

    result = json.loads(git_status_tool())

    assert result["error"] == "Git status failed."
    assert result["return_code"] == 128
    assert "not a git repository" in result["details"]