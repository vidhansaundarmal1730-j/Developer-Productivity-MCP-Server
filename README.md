# Developer Productivity MCP Server

A Python-based Model Context Protocol (MCP) server that provides developer productivity tools for project exploration, file operations, code searching, Git status checking, and automated test execution.

## Project Overview

The Developer Productivity MCP Server is designed to help developers interact with their projects through structured MCP tools, resources, and prompts.

It exposes useful development operations to MCP-compatible clients, allowing them to inspect project files, search source code, read files, check Git status, and run automated tests.

## Features

- Project file and directory listing
- Recursive file-name searching
- File reading with line-range support
- Source-code content searching
- Git repository status checking
- Automated pytest execution
- Developer-focused MCP resources
- Reusable developer prompts
- Automated test coverage for server tools

## Tech Stack

- Language: Python 3.12
- MCP Framework: FastMCP
- Protocol: Model Context Protocol (MCP)
- Testing: Pytest
- Version Control: Git and GitHub
- Development Tool: MCP Inspector

## Project Structure

Developer_MCP_Server/
|
|-- app/
|   |-- server.py
|   |
|   |-- prompts/
|   |   |-- developer_prompts.py
|   |   |-- __init__.py
|   |
|   |-- resources/
|   |   |-- project_info.py
|   |   |-- __init__.py
|   |
|   |-- tools/
|       |-- project_tools.py
|       |-- file_search.py
|       |-- file_reader.py
|       |-- code_search.py
|       |-- git_tools.py
|       |-- test_runner.py
|       |-- __init__.py
|
|-- tests/
|   |-- test_server.py
|   |-- test_project_tools.py
|   |-- test_file_search.py
|   |-- test_file_reader.py
|   |-- test_code_search.py
|   |-- test_git_tools.py
|   |-- test_test_runner.py
|
|-- docs/
|-- README.md
|-- .gitignore

## Available MCP Tools

The server currently provides eight tools.

| Tool | Description |
|---|---|
| greet_developer | Greets a developer by name. |
| calculate_sum | Calculates the sum of two numbers. |
| list_project_files | Lists files and directories in the project. |
| search_files | Searches for files by filename. |
| read_file | Reads file contents with optional line-range support. |
| search_code | Searches source-code files for matching text. |
| get_git_status | Retrieves the current Git repository status. |
| run_project_tests | Executes project tests using pytest. |

## MCP Resources

| Resource | Description |
|---|---|
| developer://server-info | Provides information about the MCP server. |
| developer://project-info | Provides information about the current project. |

## Developer Prompts

| Prompt | Description |
|---|---|
| explain_code | Explains code in simple terms. |
| code_review | Reviews code and identifies potential improvements. |
| debug_assistant | Helps identify and troubleshoot code errors. |
| generate_tests | Helps generate test cases for source code. |

## Installation and Setup

### 1. Clone the repository

git clone https://github.com/vidhansaundarmal1730-j/Developer-Productivity-MCP-Server.git
cd Developer-Productivity-MCP-Server

### 2. Create virtual environment

python -m venv venv
.\venv\Scripts\Activate.ps1

### 3. Install dependencies

pip install "mcp==1.30.0" pytest

### 4. Run MCP Inspector

mcp dev --with "mcp==1.30.0" app/server.py

## Automated Testing

Run all tests using:
python -m pytest tests -v

### Latest Test Results

| Metric | Result |
|---|---:|
| Total tests | 75 |
| Passed | 75 |
| Failed | 0 |

## Continuous Integration

GitHub Actions automatically runs the test suite on pushes and pull requests to main.

Workflow configuration: .github/workflows/tests.yml
