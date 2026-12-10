
import json
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
}


def register_project_tools(mcp):

    @mcp.tool()
    def list_project_files(
        relative_path: str = ".",
        max_files: int = 200
    ) -> str:
        """
        List files inside the project directory.

        Excludes virtual environments, Git metadata,
        caches and dependency directories.
        """

        if not 1 <= max_files <= 500:
            return json.dumps({
                "error": "max_files must be between 1 and 500."
            })

        target = (PROJECT_ROOT / relative_path).resolve()

        # Prevent directory traversal outside the project.
        if not target.is_relative_to(PROJECT_ROOT):
            return json.dumps({
                "error": "Access outside the project is not allowed."
            })

        if not target.exists() or not target.is_dir():
            return json.dumps({
                "error": "Directory does not exist."
            })

        files = []

        for current_root, directories, filenames in os.walk(target):

            directories[:] = sorted(
                d for d in directories
                if d not in IGNORED_DIRECTORIES
            )

            for filename in sorted(filenames):

                if filename.startswith(".env"):
                    continue

                file_path = Path(current_root) / filename

                relative_file = file_path.relative_to(
                    PROJECT_ROOT
                )

                files.append(str(relative_file))

                if len(files) >= max_files:
                    break

            if len(files) >= max_files:
                break

        return json.dumps({
            "project": PROJECT_ROOT.name,
            "directory": relative_path,
            "total_files": len(files),
            "files": files
        }, indent=4)
