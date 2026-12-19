
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def register_project_info_resource(mcp):

    @mcp.resource("developer://project-info")
    def get_project_info() -> str:
        """
        Return useful metadata about the Developer Productivity MCP project.
        """

        excluded = {
            ".git",
            "venv",
            ".venv",
            "__pycache__",
            ".pytest_cache"
        }

        folders = sorted(
            item.name
            for item in PROJECT_ROOT.iterdir()
            if item.is_dir() and item.name not in excluded
        )

        files = sorted(
            item.name
            for item in PROJECT_ROOT.iterdir()
            if item.is_file()
        )

        tests_dir = PROJECT_ROOT / "tests"

        test_files = (
            sorted(
                item.name
                for item in tests_dir.glob("test_*.py")
                if item.is_file()
            )
            if tests_dir.is_dir()
            else []
        )

        project_info = {
            "project_name": PROJECT_ROOT.name,
            "project_root": str(PROJECT_ROOT),
            "python_version": sys.version.split()[0],
            "folders": folders,
            "root_files": files,
            "test_directory": {
                "exists": tests_dir.is_dir(),
                "test_files": test_files,
                "test_file_count": len(test_files)
            }
        }

        return json.dumps(project_info, indent=4)
