import json
import os
import uuid
from datetime import datetime


# ==========================================
# FILE LOCATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONVERSATIONS_FILE = os.path.join(
    BASE_DIR,
    "conversations.json"
)


# ==========================================
# DEFAULT DATA
# ==========================================

DEFAULT_DATA = {
    "conversations": []
}


# ==========================================
# LOAD ALL CONVERSATIONS
# ==========================================

def load_conversations():

    if not os.path.exists(CONVERSATIONS_FILE):
        save_conversations(DEFAULT_DATA)
        return DEFAULT_DATA.copy()

    try:

        with open(
            CONVERSATIONS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if not isinstance(data, dict):
            return DEFAULT_DATA.copy()

        if "conversations" not in data:
            data["conversations"] = []

        return data

    except (json.JSONDecodeError, OSError):

        return DEFAULT_DATA.copy()


# ==========================================
# SAVE ALL CONVERSATIONS
# ==========================================

def save_conversations(data):

    try:

        with open(
            CONVERSATIONS_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    except OSError as error:

        print(
            "Conversation save error:",
            error
        )


# ==========================================
# CREATE NEW CONVERSATION
# ==========================================

def create_conversation():

    data = load_conversations()

    conversation = {
        "id": str(uuid.uuid4()),
        "title": "New Chat",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "messages": []
    }

    data["conversations"].insert(
        0,
        conversation
    )

    save_conversations(data)

    return conversation


# ==========================================
# GET ONE CONVERSATION
# ==========================================

def get_conversation(conversation_id):

    data = load_conversations()

    for conversation in data["conversations"]:

        if conversation["id"] == conversation_id:
            return conversation

    return None


# ==========================================
# SAVE MESSAGES TO CONVERSATION
# ==========================================

def save_conversation_messages(
    conversation_id,
    messages
):

    data = load_conversations()

    for conversation in data["conversations"]:

        if conversation["id"] == conversation_id:

            conversation["messages"] = messages

            conversation["updated_at"] = (
                datetime.now().isoformat()
            )

            save_conversations(data)

            return True

    return False


# ==========================================
# CHANGE CONVERSATION TITLE
# ==========================================

def rename_conversation(
    conversation_id,
    title
):

    data = load_conversations()

    for conversation in data["conversations"]:

        if conversation["id"] == conversation_id:

            conversation["title"] = title.strip()

            conversation["updated_at"] = (
                datetime.now().isoformat()
            )

            save_conversations(data)

            return True

    return False


# ==========================================
# DELETE CONVERSATION
# ==========================================

def delete_conversation(
    conversation_id
):

    data = load_conversations()

    original_count = len(
        data["conversations"]
    )

    data["conversations"] = [
        conversation
        for conversation in data["conversations"]
        if conversation["id"] != conversation_id
    ]

    if len(data["conversations"]) == original_count:
        return False

    save_conversations(data)

    return True


# ==========================================
# GET CONVERSATION LIST
# ==========================================

def get_conversation_list():

    data = load_conversations()

    conversations = data["conversations"]

    return [
        {
            "id": conversation["id"],
            "title": conversation["title"],
            "created_at": conversation["created_at"],
            "updated_at": conversation["updated_at"]
        }
        for conversation in conversations
    ]