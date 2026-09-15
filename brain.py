import json
import os
import re
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BRAIN_FILE = os.path.join(BASE_DIR, "brain_memory.json")


DEFAULT_BRAIN = {
    "profile": {
        "name": "",
        "language": "English",
        "occupation": "",
        "goal": "",
        "location": ""
    },
    "preferences": {
        "coding": "Python",
        "reply_style": "friendly"
    },
    "facts": []
}


def load_brain():

    if not os.path.exists(BRAIN_FILE):
        return DEFAULT_BRAIN.copy()

    try:
        with open(BRAIN_FILE, "r", encoding="utf-8") as file:
            brain = json.load(file)

        if not isinstance(brain, dict):
            return DEFAULT_BRAIN.copy()

        return brain

    except (json.JSONDecodeError, OSError):
        return DEFAULT_BRAIN.copy()


brain = load_brain()


def save_brain():

    try:
        with open(BRAIN_FILE, "w", encoding="utf-8") as file:
            json.dump(
                brain,
                file,
                ensure_ascii=False,
                indent=4
            )

    except OSError as error:
        print("Brain memory error:", error)


def remember_user(user_text):

    text = user_text.strip()

    # Name
    match = re.search(
        r"(?:my name is|i'm|i am)\s+([A-Za-z][A-Za-z .'-]{1,40})",
        text,
        re.IGNORECASE
    )

    if match:
        name = match.group(1).strip(" .!?")

        if len(name.split()) <= 4:
            brain["profile"]["name"] = name

    # Goal
    match = re.search(
        r"(?:my goal is|i want to|my dream is)\s+(.+)",
        text,
        re.IGNORECASE
    )

    if match:
        goal = match.group(1).strip(" .!?")

        if goal:
            brain["profile"]["goal"] = goal

    # Explicit memory
    match = re.search(
        r"(?:remember that|remember this|please remember)\s+(.+)",
        text,
        re.IGNORECASE
    )

    if match:

        fact = match.group(1).strip(" .!?")

        if fact:

            new_fact = {
                "text": fact,
                "importance": 5,
                "date": datetime.now().strftime("%Y-%m-%d")
            }

            brain["facts"].append(new_fact)

            brain["facts"] = brain["facts"][-50:]

    save_brain()


def get_memory_context():

    information = []

    profile = brain.get("profile", {})

    if profile.get("name"):
        information.append(
            f"User name: {profile['name']}"
        )

    if profile.get("goal"):
        information.append(
            f"User goal: {profile['goal']}"
        )

    if profile.get("location"):
        information.append(
            f"User location: {profile['location']}"
        )

    facts = brain.get("facts", [])

    for fact in facts[-10:]:
        information.append(
            f"Remembered fact: {fact['text']}"
        )

    if not information:
        return "No permanent user information is available."

    return "\n".join(information)