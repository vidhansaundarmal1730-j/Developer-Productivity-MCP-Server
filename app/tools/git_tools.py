
import json
import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def register_git_tools(mcp):

    @mcp.tool()
    def get_git_status() -> str:
        """
        Get Git repository status.

        Returns current branch, staged files, modified files,
        untracked files, deleted files, renamed files and conflicts.

        This tool does not modify the repository.
        """

        print(
            f"[DEBUG] Git status started: {PROJECT_ROOT}",
            file=sys.stderr,
            flush=True
        )

        try:
            # Prevent optional Git index locking and disable
            # potentially problematic filesystem monitoring.
            env = os.environ.copy()
            env["GIT_OPTIONAL_LOCKS"] = "0"
            env["GIT_TERMINAL_PROMPT"] = "0"

            command = [
                "git",
                "--no-optional-locks",
                "-C",
                str(PROJECT_ROOT),
                "-c",
                "core.fsmonitor=false",
                "-c",
                "core.untrackedCache=false",
                "status",
                "--porcelain=v1",
                "--branch",
                "--untracked-files=all"
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8,
                check=False,
                stdin=subprocess.DEVNULL,
                env=env
            )

        except FileNotFoundError:
            return json.dumps({
                "error": "Git is not installed or unavailable in PATH."
            })

        except subprocess.TimeoutExpired:
            print(
                "[ERROR] Git status exceeded 8 seconds.",
                file=sys.stderr,
                flush=True
            )

            return json.dumps({
                "error": "Git status timed out after 8 seconds.",
                "project": PROJECT_ROOT.name
            })

        except OSError as error:
            return json.dumps({
                "error": "Unable to execute Git.",
                "details": str(error)
            })

        if result.returncode != 0:
            return json.dumps({
                "error": "Git status failed.",
                "details": result.stderr.strip(),
                "return_code": result.returncode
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

            if "U" in status or status in {"AA", "DD"}:
                conflicted.append(entry)
                continue

            if "R" in status:
                renamed.append(entry)

            if "D" in status:
                deleted.append(entry)

            if status[0] not in {" ", "?"}:
                staged.append(entry)

            if status[1] not in {" ", "?"}:
                modified.append(entry)

        is_clean = not any(
            line and not line.startswith("## ")
            for line in lines
        )

        response = {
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
        }

        print(
            "[DEBUG] Git status completed successfully.",
            file=sys.stderr,
            flush=True
        )

        return json.dumps(response, indent=4)
