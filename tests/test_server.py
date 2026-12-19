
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
