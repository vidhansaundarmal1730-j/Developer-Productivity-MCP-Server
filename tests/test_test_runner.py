import json
import subprocess

import pytest

from app.tools import test_runner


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
def run_tests_tool(tmp_path, monkeypatch):
    """Create a temporary project and register the test-runner tool."""

    monkeypatch.setattr(test_runner, "PROJECT_ROOT", tmp_path)

    mcp = FakeMCP()
    test_runner.register_test_runner_tool(mcp)

    return mcp.tools["run_project_tests"], tmp_path


def test_run_project_tests_success(run_tests_tool, monkeypatch):
    tool, root = run_tests_tool

    tests_folder = root / "tests"
    tests_folder.mkdir()

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args[0],
            returncode=0,
            stdout="3 passed in 0.5s",
            stderr=""
        )

    monkeypatch.setattr(test_runner.subprocess, "run", fake_run)

    result = json.loads(tool())

    assert result["success"] is True
    assert result["return_code"] == 0
    assert "3 passed" in result["stdout"]


def test_run_project_tests_invalid_timeout(run_tests_tool):
    tool, _ = run_tests_tool

    result = json.loads(tool(timeout=0))

    assert result["error"] == (
        "Timeout must be between 1 and 120 seconds."
    )


def test_run_project_tests_timeout_above_limit(run_tests_tool):
    tool, _ = run_tests_tool

    result = json.loads(tool(timeout=121))

    assert result["error"] == (
        "Timeout must be between 1 and 120 seconds."
    )


def test_run_project_tests_nonexistent_path(run_tests_tool):
    tool, _ = run_tests_tool

    result = json.loads(tool(test_path="missing_tests"))

    assert result["error"] == "Test path does not exist."
    assert result["path"] == "missing_tests"


def test_run_project_tests_rejects_outside_path(run_tests_tool):
    tool, _ = run_tests_tool

    result = json.loads(tool(test_path="../outside"))

    assert result["error"] == (
        "Test path must remain inside the project directory."
    )


def test_run_project_tests_pytest_failure(run_tests_tool, monkeypatch):
    tool, root = run_tests_tool

    tests_folder = root / "tests"
    tests_folder.mkdir()

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args[0],
            returncode=1,
            stdout="1 failed",
            stderr="AssertionError"
        )

    monkeypatch.setattr(test_runner.subprocess, "run", fake_run)

    result = json.loads(tool())

    assert result["success"] is False
    assert result["return_code"] == 1
    assert "AssertionError" in result["stderr"]


def test_run_project_tests_timeout_error(run_tests_tool, monkeypatch):
    tool, root = run_tests_tool

    tests_folder = root / "tests"
    tests_folder.mkdir()

    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd="pytest",
            timeout=10
        )

    monkeypatch.setattr(test_runner.subprocess, "run", fake_run)

    result = json.loads(tool(timeout=10))

    assert result["error"] == "Test execution timed out."
    assert result["timeout_seconds"] == 10


def test_run_project_tests_execution_error(run_tests_tool, monkeypatch):
    tool, root = run_tests_tool

    tests_folder = root / "tests"
    tests_folder.mkdir()

    def fake_run(*args, **kwargs):
        raise OSError("Execution failed")

    monkeypatch.setattr(test_runner.subprocess, "run", fake_run)

    result = json.loads(tool())

    assert result["error"] == "Unable to execute pytest."
    assert "Execution failed" in result["details"]


def test_run_project_tests_output_truncation(run_tests_tool, monkeypatch):
    tool, root = run_tests_tool

    tests_folder = root / "tests"
    tests_folder.mkdir()

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args[0],
            returncode=0,
            stdout="A" * 15000,
            stderr="B" * 5000
        )

    monkeypatch.setattr(test_runner.subprocess, "run", fake_run)

    result = json.loads(tool())

    assert len(result["stdout"]) == 12000
    assert len(result["stderr"]) == 4000


def test_run_project_tests_uses_pytest(run_tests_tool, monkeypatch):
    tool, root = run_tests_tool

    tests_folder = root / "tests"
    tests_folder.mkdir()

    captured = {}

    def fake_run(*args, **kwargs):
        captured["command"] = args[0]
        captured["kwargs"] = kwargs

        return subprocess.CompletedProcess(
            args=args[0],
            returncode=0,
            stdout="2 passed",
            stderr=""
        )

    monkeypatch.setattr(test_runner.subprocess, "run", fake_run)

    result = json.loads(tool(test_path="tests", timeout=30))

    assert result["success"] is True
    assert "-m" in captured["command"]
    assert "pytest" in captured["command"]
    assert captured["kwargs"]["timeout"] == 30
    assert captured["kwargs"]["shell"] if "shell" in captured["kwargs"] else True