
def register_developer_prompts(mcp):

    @mcp.prompt()
    def code_review(code: str, language: str = "Python") -> str:
        """
        Review code for bugs, quality, security and improvements.
        """
        return f"""
Act as an experienced {language} software engineer.

Review the following code.

CODE:
{code}

Analyze:
1. Bugs and logical errors.
2. Code quality and readability.
3. Performance issues.
4. Security vulnerabilities.
5. Best practices.

Provide:
- Findings with severity.
- Explanation of each issue.
- Suggested improvements.
- Corrected code where necessary.

Do not invent issues that are not present.
"""

    @mcp.prompt()
    def debug_assistant(
        code: str,
        error_message: str,
        language: str = "Python"
    ) -> str:
        """
        Analyze an error and suggest a debugging solution.
        """
        return f"""
Act as an expert {language} debugging assistant.

CODE:
{code}

ERROR MESSAGE:
{error_message}

Perform the following:
1. Identify the likely root cause.
2. Explain why the error occurs.
3. Identify the affected code.
4. Provide a step-by-step solution.
5. Show corrected code where possible.
6. Suggest how to prevent this error in future.

Base your diagnosis on the supplied code and error.
"""

    @mcp.prompt()
    def generate_tests(
        code: str,
        language: str = "Python"
    ) -> str:
        """
        Generate automated test cases for supplied code.
        """
        return f"""
Act as a software testing engineer.

Programming language: {language}

CODE:
{code}

Generate suitable automated test cases.

Include:
1. Normal test cases.
2. Boundary test cases.
3. Invalid input test cases.
4. Edge cases.
5. Expected outputs.

For Python, use pytest.

Provide complete, executable test code.
Explain briefly what each test verifies.
"""
