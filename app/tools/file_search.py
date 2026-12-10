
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


def register_file_search_tool(mcp):

    @mcp.tool()
    def search_files(
        query: str,
        relative_path: str = ".",
        max_results: int = 100
    ) -> str:
        """
        Search project files by filename.

        Matching is case-insensitive.
        Searches recursively inside the selected directory.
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

        if not 1 <= max_results <= 500:
            return json.dumps({
                "error": "max_results must be between 1 and 500."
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

        results = []
        search_query = query.casefold()

        for current_root, directories, filenames in os.walk(target):

            directories[:] = sorted(
                d for d in directories
                if d not in IGNORED_DIRECTORIES
            )

            for filename in sorted(filenames):

                # Exclude environment and secret files.
                if filename.startswith(".env"):
                    continue

                if search_query in filename.casefold():

                    file_path = (
                        Path(current_root) / filename
                    ).resolve()

                    # Ensure matched files remain inside project.
                    if not file_path.is_relative_to(PROJECT_ROOT):
                        continue

                    relative_file = file_path.relative_to(
                        PROJECT_ROOT
                    )

                    results.append(str(relative_file))

                    if len(results) >= max_results:
                        break

            if len(results) >= max_results:
                break

        return json.dumps({
            "project": PROJECT_ROOT.name,
            "query": query,
            "directory": relative_path,
            "total_results": len(results),
            "files": results
        }, indent=4)
