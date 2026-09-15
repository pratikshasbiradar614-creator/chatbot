import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEMORY_FILE = os.path.join(BASE_DIR, "memory.json")

MAX_MESSAGES = 40


def default_memory():
    return [
        {
            "role": "system",
            "content": "You are a helpful local AI assistant."
        }
    ]


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return default_memory()

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            return default_memory()

        if not data:
            return default_memory()

        if data[0].get("role") != "system":
            data.insert(
                0,
                {
                    "role": "system",
                    "content": "You are a helpful local AI assistant."
                }
            )

        return data

    except (json.JSONDecodeError, OSError):
        return default_memory()


def save_memory(messages):
    try:
        system_message = messages[0]
        history = messages[1:]

        if len(history) > MAX_MESSAGES:
            history = history[-MAX_MESSAGES:]

        messages = [system_message] + history

        with open(MEMORY_FILE, "w", encoding="utf-8") as file:
            json.dump(
                messages,
                file,
                ensure_ascii=False,
                indent=4
            )

    except OSError as error:
        print("Memory save error:", error)


def add_message(messages, role, content):
    messages.append({
        "role": role,
        "content": content
    })

    save_memory(messages)