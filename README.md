# Developer Productivity MCP Server

A Python-based Model Context Protocol (MCP) server that provides developer productivity tools for exploring projects, searching files and source code, reading files, checking Git status, and running automated tests.

The server also provides reusable developer prompts and project information resources through MCP.

## Features

- **Project Exploration:** List files and directories in the project.
- **File Search:** Search for files using names and patterns.
- **File Reading:** Read project files.
- **Code Search:** Search source code for specific keywords or text.
- **Git Integration:** Retrieve Git repository status.
- **Test Execution:** Run pytest test suites with configurable timeouts.
- **Developer Prompts:** Reusable prompts for code review, debugging, and test generation.
- **Project Resources:** Access server and project information through MCP resources.

## Tech Stack

- Python 3.12
- Model Context Protocol (MCP)
- FastMCP
- pytest
- Git
- MCP Inspector

## Project Structure

```text
Developer_MCP_Server/
│
├── app/
│   ├── server.py
│   │
│   ├── prompts/
│   │   ├── developer_prompts.py
│   │   └── __init__.py
│   │
│   ├── resources/
│   │   ├── project_info.py
│   │   └── __init__.py
│   │
│   └── tools/
│       ├── project_tools.py
│       ├── file_search.py
│       ├── file_reader.py
│       ├── code_search.py
│       ├── git_tools.py
│       ├── test_runner.py
│       └── __init__.py
│
├── tests/
│   └── test_server.py
│
├── docs/
├── .vscode/
├── .gitignore
└── README.md
```

## MCP Tools

The server currently provides eight tools:

| Tool | Description |
|---|---|
| `greet_developer` | Returns a greeting for a developer. |
| `calculate_sum` | Calculates the sum of two numbers. |
| `list_project_files` | Lists project files and directories. |
| `search_files` | Searches for files in the project. |
| `read_file` | Reads the contents of a project file. |
| `search_code` | Searches source code for matching text. |
| `get_git_status` | Retrieves the current Git repository status. |
| `run_project_tests` | Executes pytest tests with a configurable timeout. |

## MCP Resources

The server exposes two resources:

| Resource | Description |
|---|---|
| `developer://server-info` | Provides server name, version, and purpose. |
| `developer://project-info` | Provides information about the project structure and environment. |

## Developer Prompts

Four reusable prompts are available:

| Prompt | Description |
|---|---|
| `explain_code` | Explains supplied code in simple terms. |
| `code_review` | Reviews code for bugs, quality, performance, security, and improvements. |
| `debug_assistant` | Analyzes errors and suggests debugging solutions. |
| `generate_tests` | Generates automated test cases, including pytest tests for Python. |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/vidhansaundarmal1730-j/Developer-Productivity-MCP-Server.git
cd Developer-Productivity-MCP-Server
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install "mcp==1.30.0" pytest
```

## Running the MCP Server

Start the server using MCP Inspector:

```bash
mcp dev --with "mcp==1.30.0" app/server.py
```

MCP Inspector provides an interface to explore and test the server's tools, resources, and prompts.

## Running Tests

Execute the automated test suite:

```bash
python -m pytest tests -v
```

The current test suite includes tests for:

- Developer greeting functionality.
- Sum calculation.
- Sum calculation with negative numbers.

**Latest verification:** 3 tests passed.

## Test Runner Safety

The `run_project_tests` tool includes:

- Project-directory path validation.
- Timeout validation (1–120 seconds).
- Subprocess execution without a shell.
- Captured standard output and error output.
- Handling for execution timeouts and operating-system errors.

Note: Pytest executes test code with the permissions of the user running the MCP server. The path validation and timeout do not provide operating-system-level sandboxing.

## Project Status

Implemented and verified:

- Eight MCP tools.
- Two MCP resources.
- Four developer prompts.
- Automated test execution.
- Basic automated test coverage.
- MCP Inspector integration and testing.

## Future Improvements

- Expand automated test coverage for individual MCP tools.
- Add additional developer productivity tools.
- Improve error handling and security controls.
- Integrate with additional MCP-compatible clients.
- Add more project documentation and usage examples.

## Repository

GitHub: https://github.com/vidhansaundarmal1730-j/Developer-Productivity-MCP-Server