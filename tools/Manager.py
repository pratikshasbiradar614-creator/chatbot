from .time_tool import get_current_time
from .calculator_tool import calculate


TOOLS = {

    "time": {
        "function": get_current_time,
        "description": "Get the current date and time."
    },

    "calculator": {
        "function": calculate,
        "description": "Perform mathematical calculations."
    }

}


def run_tool(tool_name, argument=None):

    tool = TOOLS.get(tool_name)

    if not tool:
        return f"Tool '{tool_name}' not found."

    function = tool["function"]

    if argument is None:
        return function()

    return function(argument)


def list_tools():

    return {
        name: tool["description"]
        for name, tool in TOOLS.items()
    }