
import json
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def register_git_tools(mcp):

    @mcp.tool()
    def get_git_status() -> str:
        """
        Get Git repository status.

        Returns current branch, staged files, modified files,
        untracked files, deleted files and repository status.
        This tool does not modify the repository.
        """

        try:
            result = subprocess.run(
                [
                    "git",
                    "-C",
                    str(PROJECT_ROOT),
                    "status",
                    "--porcelain=v1",
                    "--branch",
                    "--untracked-files=all"
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
                check=False
            )

        except FileNotFoundError:
            return json.dumps({
                "error": "Git is not installed or not available in PATH."
            })

        except subprocess.TimeoutExpired:
            return json.dumps({
                "error": "Git status command timed out."
            })

        except OSError:
            return json.dumps({
                "error": "Unable to execute Git."
            })

        if result.returncode != 0:
            return json.dumps({
                "error": "Git status failed.",
                "details": result.stderr.strip()
            })

        lines = result.stdout.splitlines()

        branch = "unknown"
        staged = []
        modified = []
        untracked = []
        deleted = []
        renamed = []
        conflicted = []

        for line in lines:

            if line.startswith("## "):
                branch = line[3:]
                continue

            if len(line) < 4:
                continue

            status = line[:2]
            filename = line[3:]

            entry = {
                "file": filename,
                "status": status
            }

            if status == "??":
                untracked.append(entry)
                continue

            if "U" in status or status in {
                "AA", "DD"
            }:
                conflicted.append(entry)
                continue

            if "R" in status:
                renamed.append(entry)

            if "D" in status:
                deleted.append(entry)

            if status[0] != " " and status[0] != "?":
                staged.append(entry)

            if status[1] not in {" ", "?"}:
                modified.append(entry)

        is_clean = len(lines) == 1

        return json.dumps({
            "project": PROJECT_ROOT.name,
            "branch": branch,
            "is_clean": is_clean,
            "summary": {
                "staged": len(staged),
                "modified": len(modified),
                "untracked": len(untracked),
                "deleted": len(deleted),
                "renamed": len(renamed),
                "conflicted": len(conflicted)
            },
            "files": {
                "staged": staged,
                "modified": modified,
                "untracked": untracked,
                "deleted": deleted,
                "renamed": renamed,
                "conflicted": conflicted
            }
        }, indent=4)
