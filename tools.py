from datetime import datetime
import ast
import operator


# ==============================
# TIME TOOL
# ==============================

def get_current_time():

    return datetime.now().strftime("%I:%M %p")


# ==============================
# CALCULATOR
# ==============================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod
}


def calculate(expression):

    try:

        expression = expression.replace("^", "**")

        tree = ast.parse(expression, mode="eval")

        def evaluate(node):

            if isinstance(node, ast.Constant):
                if isinstance(node.value, (int, float)):
                    return node.value

            if isinstance(node, ast.BinOp):

                left = evaluate(node.left)
                right = evaluate(node.right)

                operation = OPERATORS.get(type(node.op))

                if operation:
                    return operation(left, right)

            if isinstance(node, ast.UnaryOp):

                value = evaluate(node.operand)

                if isinstance(node.op, ast.USub):
                    return -value

                if isinstance(node.op, ast.UAdd):
                    return value

            raise ValueError("Invalid expression")

        result = evaluate(tree.body)

        return str(result)

    except Exception:

        return "I couldn't calculate that."


# ==============================
# TOOL DETECTOR
# ==============================

def detect_tool(user_text):

    text = user_text.lower()

    time_words = [
        "current time",
        "what time is it",
        "time now",
        "tell me the time",
        "what is the time",
        "what's the time"
    ]

    if any(word in text for word in time_words):
        return "time"

    return None


def run_tool(tool_name, user_text=""):

    if tool_name == "time":
        return get_current_time()

    if tool_name == "calculator":
        return calculate(user_text)

    return None