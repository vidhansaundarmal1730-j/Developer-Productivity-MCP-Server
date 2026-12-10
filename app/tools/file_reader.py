
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MAX_FILE_SIZE = 1_000_000
MAX_OUTPUT_CHARS = 20_000


def register_file_reader_tool(mcp):

    @mcp.tool()
    def read_file(
        file_path: str,
        start_line: int = 1,
        end_line: int = 0
    ) -> str:
        """
        Read a project file with optional line range.

        Prevents access outside the project directory.
        Limits file size and output length.
        """

        if not file_path.strip():
            return json.dumps({
                "error": "File path cannot be empty."
            })

        if start_line < 1:
            return json.dumps({
                "error": "start_line must be at least 1."
            })

        if end_line < 0:
            return json.dumps({
                "error": "end_line cannot be negative."
            })

        target = (PROJECT_ROOT / file_path).resolve()

        # Prevent directory traversal outside the project.
        if not target.is_relative_to(PROJECT_ROOT):
            return json.dumps({
                "error": "Access outside the project is not allowed."
            })

        if not target.exists():
            return json.dumps({
                "error": "File does not exist."
            })

        if not target.is_file():
            return json.dumps({
                "error": "The specified path is not a file."
            })

        if target.name.startswith(".env"):
            return json.dumps({
                "error": "Access to environment files is not allowed."
            })

        if target.stat().st_size > MAX_FILE_SIZE:
            return json.dumps({
                "error": "File exceeds the 1 MB reading limit."
            })

        try:
            content = target.read_text(encoding="utf-8")

        except UnicodeDecodeError:
            return json.dumps({
                "error": "File is not valid UTF-8 text."
            })

        except OSError:
            return json.dumps({
                "error": "Unable to read the file."
            })

        lines = content.splitlines()

        total_lines = len(lines)

        # end_line = 0 means read until the last line.
        actual_end = end_line if end_line > 0 else total_lines

        if start_line > total_lines and total_lines > 0:
            return json.dumps({
                "error": "start_line exceeds the total line count."
            })

        if actual_end < start_line:
            return json.dumps({
                "error": "end_line must be greater than or equal to start_line."
            })

        selected_lines = lines[start_line - 1:actual_end]

        output = "\n".join(selected_lines)

        truncated = len(output) > MAX_OUTPUT_CHARS

        if truncated:
            output = output[:MAX_OUTPUT_CHARS]

        return json.dumps({
            "file": str(target.relative_to(PROJECT_ROOT)),
            "start_line": start_line,
            "end_line": min(actual_end, total_lines),
            "total_lines": total_lines,
            "truncated": truncated,
            "content": output
        }, indent=4)
