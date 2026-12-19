
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def register_test_runner_tool(mcp):

    @mcp.tool()
    def run_project_tests(
        test_path: str = "tests",
        timeout: int = 60
    ) -> str:
        """
        Run pytest tests safely inside the project directory.

        Only pytest is executed. Test paths must remain
        inside the project directory.
        """

        try:
            # Validate timeout
            if not 1 <= timeout <= 120:
                return json.dumps({
                    "error": "Timeout must be between 1 and 120 seconds."
                })

            # Resolve and validate test path
            target_path = (PROJECT_ROOT / test_path).resolve()

            if not target_path.is_relative_to(PROJECT_ROOT):
                return json.dumps({
                    "error": "Test path must remain inside the project directory."
                })

            if not target_path.exists():
                return json.dumps({
                    "error": "Test path does not exist.",
                    "path": test_path
                })

            # Run pytest without invoking a shell
            command = [
                sys.executable,
                "-m",
                "pytest",
                str(target_path),
                "-v",
                "--tb=short"
            ]

            result = subprocess.run(
                command,
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
                stdin=subprocess.DEVNULL
            )

            return json.dumps({
                "project": PROJECT_ROOT.name,
                "test_path": test_path,
                "return_code": result.returncode,
                "success": result.returncode == 0,
                "stdout": result.stdout[-12000:],
                "stderr": result.stderr[-4000:]
            }, indent=4)

        except subprocess.TimeoutExpired:
            return json.dumps({
                "error": "Test execution timed out.",
                "timeout_seconds": timeout
            })

        except OSError as error:
            return json.dumps({
                "error": "Unable to execute pytest.",
                "details": str(error)
            })
