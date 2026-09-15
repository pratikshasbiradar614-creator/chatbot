def decide_action(user_text):
    text = user_text.lower().strip()

    # Time-related requests
    time_words = [
        "time",
        "current time",
        "what time",
        "date",
        "today's date",
        "current date"
    ]

    for word in time_words:
        if word in text:
            return {
                "type": "tool",
                "tool": "time",
                "argument": None
            }

    # Calculator-related requests
    calculator_words = [
        "calculate",
        "calculator",
        "solve",
        "multiply",
        "divide",
        "plus",
        "minus",
        "how much is"
    ]

    for word in calculator_words:
        if word in text:
            return {
                "type": "tool",
                "tool": "calculator",
                "argument": extract_expression(text)
            }

    # Normal conversation
    return {
        "type": "chat",
        "tool": None,
        "argument": None
    }


def extract_expression(text):
    """
    Extract a simple mathematical expression from the user's question.
    """

    allowed = "0123456789+-*/(). "

    expression = ""

    for char in text:
        if char in allowed:
            expression += char

    expression = expression.strip()

    return expression