import requests

from brain import get_memory_context
from knowledge import search_knowledge
from conversation_search import get_conversation_context

from decision import decide_action
from tools.Manager import run_tool


MODEL = "llama3.2"
OLLAMA_URL = "http://localhost:11434/api/chat"


SYSTEM_PROMPT = """
You are Pratiksha AI, a personal local AI assistant.

Rules:
- Use previous conversations when they are relevant.
- Use brain memory for user information.
- Use local knowledge files if available.
- Use tool results when a tool was required.
- Never invent memories.
- Never invent tool results.
- Reply naturally in the user's language.
"""


def get_ai_response(messages, user_text):

    # ==========================================
    # STEP 1 — DECIDE WHAT THE USER NEEDS
    # ==========================================

    decision = decide_action(user_text)

    tool_result = None

    # ==========================================
    # STEP 2 — RUN TOOL IF NEEDED
    # ==========================================

    if decision["type"] == "tool":

        tool_name = decision["tool"]
        argument = decision["argument"]

        tool_result = run_tool(
            tool_name,
            argument
        )

    # ==========================================
    # STEP 3 — GET MEMORY
    # ==========================================

    memory_context = get_memory_context()

    # ==========================================
    # STEP 4 — SEARCH LOCAL KNOWLEDGE
    # ==========================================

    knowledge_context = search_knowledge(user_text)

    # ==========================================
    # STEP 5 — SEARCH PREVIOUS CONVERSATIONS
    # ==========================================

    conversation_context = get_conversation_context(user_text)

    # ==========================================
    # STEP 6 — BUILD CONTEXT
    # ==========================================

    context_prompt = f"""
========== USER MEMORY ==========

{memory_context}


========== PREVIOUS CONVERSATIONS ==========

{conversation_context if conversation_context else "No relevant previous conversation."}


========== LOCAL KNOWLEDGE ==========

{knowledge_context if knowledge_context else "No relevant knowledge."}


========== TOOL RESULT ==========

{tool_result if tool_result else "No tool was used."}
"""

    # ==========================================
    # STEP 7 — SEND EVERYTHING TO OLLAMA
    # ==========================================

    request_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "system",
            "content": context_prompt
        }
    ]

    request_messages.extend(messages)

    # ==========================================
    # STEP 8 — ASK OLLAMA FOR FINAL RESPONSE
    # ==========================================

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": request_messages,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["message"]["content"].strip()