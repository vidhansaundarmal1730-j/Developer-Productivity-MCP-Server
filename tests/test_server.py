def test_greeting():
    from app.server import greet_developer

    assert greet_developer("Vidhan") == (
        "Hello, Vidhan! Your Developer MCP Server is ready."
    )


def test_calculate_sum():
    from app.server import calculate_sum

    assert calculate_sum(10, 20) == 30.0


def test_calculate_sum_with_negative_numbers():
    from app.server import calculate_sum

    assert calculate_sum(-5, 3) == -2.0


def test_server_info_resource():
    from app.server import get_server_info

    result = get_server_info()

    assert "Developer Productivity MCP Server" in result
    assert "Version: 1.0.0" in result
    assert "Purpose: Provide useful developer tools through MCP." in result


def test_server_info_resource_returns_string():
    from app.server import get_server_info

    result = get_server_info()

    assert isinstance(result, str)


def test_explain_code_prompt():
    from app.server import explain_code

    code = "def add(a, b): return a + b"

    result = explain_code(code)

    assert code in result
    assert "Explain the following code in simple terms." in result


def test_explain_code_prompt_instructions():
    from app.server import explain_code

    result = explain_code("print('Hello')")

    assert "Describe its purpose" in result
    assert "important functions" in result
    assert "how it works" in result