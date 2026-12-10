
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

IGNORED_FILES = {
    ".env",
}

MAX_FILE_SIZE = 1_000_000


def register_code_search_tool(mcp):

    @mcp.tool()
    def search_code(
        query: str,
        relative_path: str = ".",
        max_matches: int = 100
    ) -> str:
        """
        Search for text inside project source files.

        Returns matching filenames, line numbers and code lines.
        Search is case-insensitive.
        """

        query = query.strip()

        if not query:
            return json.dumps({
                "error": "Search query cannot be empty."
            })

        if len(query) > 200:
            return json.dumps({
                "error": "Search query is too long."
            })

        if not 1 <= max_matches <= 500:
            return json.dumps({
                "error": "max_matches must be between 1 and 500."
            })

        target = (PROJECT_ROOT / relative_path).resolve()

        # Prevent directory traversal.
        if not target.is_relative_to(PROJECT_ROOT):
            return json.dumps({
                "error": "Access outside the project is not allowed."
            })

        if not target.exists() or not target.is_dir():
            return json.dumps({
                "error": "Directory does not exist."
            })

        matches = []
        search_query = query.casefold()

        for current_root, directories, filenames in os.walk(target):

            directories[:] = sorted(
                d for d in directories
                if d not in IGNORED_DIRECTORIES
            )

            for filename in sorted(filenames):

                if filename.startswith(".env"):
                    continue

                if filename in IGNORED_FILES:
                    continue

                file_path = (
                    Path(current_root) / filename
                ).resolve()

                # Ensure files remain inside project.
                if not file_path.is_relative_to(PROJECT_ROOT):
                    continue

                if not file_path.is_file():
                    continue

                try:
                    if file_path.stat().st_size > MAX_FILE_SIZE:
                        continue

                    with file_path.open(
                        "r",
                        encoding="utf-8"
                    ) as file:

                        for line_number, line in enumerate(
                            file, start=1
                        ):

                            if search_query in line.casefold():

                                matches.append({
                                    "file": str(
                                        file_path.relative_to(
                                            PROJECT_ROOT
                                        )
                                    ),
                                    "line_number": line_number,
                                    "line": line.rstrip("\r\n")[:500]
                                })

                                if len(matches) >= max_matches:
                                    break

                except (OSError, UnicodeDecodeError):
                    # Skip unreadable and non-text files.
                    continue

                if len(matches) >= max_matches:
                    break

            if len(matches) >= max_matches:
                break

        return json.dumps({
            "project": PROJECT_ROOT.name,
            "query": query,
            "directory": relative_path,
            "total_matches": len(matches),
            "matches": matches
        }, indent=4)
