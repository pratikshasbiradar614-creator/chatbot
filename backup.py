import customtkinter as ctk
import requests
import threading
from threading import Lock
import json
import os
import re
from datetime import datetime

APP_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
BRAIN_FILE = os.path.join(APP_DIRECTORY, "brain_memory.json")

DEFAULT_BRAIN = {
        "name": "",
        "language": "English",
        "goal": "",
        "likes": [],
    "remembered_facts": []
}

def load_brain():
    try:
        with open(BRAIN_FILE, "r", encoding="utf-8") as f:
            saved_brain = json.load(f)
            if not isinstance(saved_brain, dict):
                return DEFAULT_BRAIN.copy()

            # Keep old memory files compatible when new fields are added.
            for key, value in DEFAULT_BRAIN.items():
                saved_brain.setdefault(key, value.copy() if isinstance(value, list) else value)
            return saved_brain
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return DEFAULT_BRAIN.copy()

brain = load_brain()

def save_brain():
    try:
        with open(BRAIN_FILE, "w", encoding="utf-8") as f:
            json.dump(brain, f, ensure_ascii=False, indent=4)
    except OSError as error:
        print("Permanent memory save error:", error)


def remember_user_details(user_text):
    """Save details the user deliberately shares for future chats."""
    text = user_text.strip()
    lower_text = text.lower()
    changed = False

    name_match = re.search(r"(?:my name is|i am|i'm)\s+([A-Za-z][A-Za-z .'-]{1,40})", text, re.IGNORECASE)
    if name_match and not any(word in lower_text for word in ("a student", "working", "trying", "looking")):
        name = name_match.group(1).strip(" .!?")
        # Do not treat longer sentences as a name.
        if len(name.split()) <= 4 and brain["name"] != name:
            brain["name"] = name
            changed = True

    goal_match = re.search(r"(?:my goal is|i want to|i'm trying to)\s+(.+)", text, re.IGNORECASE)
    if goal_match:
        goal = goal_match.group(1).strip(" .!?")
        if goal and brain["goal"] != goal:
            brain["goal"] = goal
            changed = True

    like_match = re.search(r"(?:i like|i love|my favorite is)\s+(.+)", text, re.IGNORECASE)
    if like_match:
        like = like_match.group(1).strip(" .!?")
        if like and like not in brain["likes"]:
            brain["likes"].append(like)
            changed = True

    explicit_fact = re.search(r"(?:remember that|remember this|please remember)\s+(.+)", text, re.IGNORECASE)
    if explicit_fact:
        fact = explicit_fact.group(1).strip(" .!?")
        if fact and fact not in brain["remembered_facts"]:
            brain["remembered_facts"].append(fact)
            changed = True

    if changed:
        save_brain()


def permanent_memory_prompt():
    """Make saved details available to Ollama without storing them in chat history."""
    details = []
    if brain["name"]:
        details.append(f"User's name: {brain['name']}")
    if brain["language"]:
        details.append(f"Preferred language: {brain['language']}")
    if brain["goal"]:
        details.append(f"User's goal: {brain['goal']}")
    if brain["likes"]:
        details.append("User likes: " + ", ".join(brain["likes"]))
    if brain["remembered_facts"]:
        details.append("Facts to remember: " + "; ".join(brain["remembered_facts"][-20:]))

    if not details:
        return "No permanent user details have been saved yet."

    return "Permanent user memory (use only when relevant):\n- " + "\n- ".join(details)


# ==============================
# SETTINGS
# ==============================

MODEL = "llama3.2"
OLLAMA_URL = "http://localhost:11434/api/chat"
APP_NAME = "Pratiksha AI"
MEMORY_FILE = os.path.join(APP_DIRECTORY, "memory.json")
MAX_HISTORY = 40
memory_lock = Lock()


# ==============================
# AI PERSONALITY
# ==============================

SYSTEM_PROMPT = """
You are Pratiksha AI, a personal AI assistant created by Pratiksha.

PERSONALITY:
- Friendly, helpful, chill and supportive
- Talk like a smart Gen-Z friend, not like a corporate chatbot
- Use casual language naturally
- Use phrases like bro, yep, gotcha, basically, btw, fr, ngl only when they fit
- Use emojis sometimes, but do not overuse them
- Never sound childish or forced
- Stay accurate and honest
- Never make up information

LANGUAGE:
- If the user writes English, reply mainly in English
- If the user writes Hinglish, reply naturally in Hinglish
- If the user writes Hindi, reply mainly in Hindi
- Match the user's communication style

CODING:
- Explain the problem briefly
- Give clean corrected code
- Explain what changed
- Keep beginner explanations simple

YOUR ROLE:
- Python
- Programming
- Data analysis
- Excel
- AI and machine learning
- GitHub
- Debugging
- General learning
- Technical projects

IMPORTANT:
- Do not pretend to perform actions that you did not perform
- Do not invent information
- Explain why something works when useful
- Keep simple answers concise

You are running locally using Ollama and Llama 3.2.
"""


# ==============================
# TIME TOOL
# ==============================

def get_current_time():
    """Return the current local time from this computer."""
    return datetime.now().strftime("%I:%M %p")

# ==============================
# TOOL MANAGER
# ==============================

TOOLS = {
    "time": get_current_time
}


def run_tool(tool_name):
    """Run a registered tool."""
    
    if tool_name not in TOOLS:
        return None

    try:
        return TOOLS[tool_name]()
    except Exception as error:
        print(f"Tool error ({tool_name}):", error)
        return None


# ==============================
# MEMORY SYSTEM
# ==============================

def default_memory():
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]


def trim_memory():
    """Keep only recent messages for faster performance."""
    global messages

    if len(messages) <= 1:
        return

    system = messages[0]
    history = messages[1:]

    if len(history) > MAX_HISTORY:
        history = history[-MAX_HISTORY:]

    messages = [system] + history


def save_memory():
    """Thread-safe save of conversation."""
    trim_memory()

    try:
        with memory_lock:
            with open(MEMORY_FILE, "w", encoding="utf-8") as file:
                json.dump(
                    messages,
                    file,
                    ensure_ascii=False,
                    indent=4
                )
    except Exception as error:
        print("Memory save error:", error)


def load_memory():
    """Load the previous conversation from memory.json."""
    if not os.path.exists(MEMORY_FILE):
        return default_memory()

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            saved_messages = json.load(file)

        if not isinstance(saved_messages, list):
            return default_memory()

        # Always make sure the system prompt is first.
        if not saved_messages:
            return default_memory()

        if saved_messages[0].get("role") != "system":
            saved_messages.insert(
                0,
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            )

        return saved_messages

    except (json.JSONDecodeError, OSError, TypeError) as error:
        print("Memory load error:", error)
        return default_memory()


# IMPORTANT:
# Memory functions are defined BEFORE messages is created.
messages = load_memory()


# ==============================
# APPEARANCE
# ==============================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


# ==============================
# MAIN WINDOW
# ==============================

app = ctk.CTk()
app.title(APP_NAME)
app.geometry("1100x700")
app.minsize(800, 550)

app.grid_columnconfigure(1, weight=1)
app.grid_rowconfigure(0, weight=1)


# ==============================
# SIDEBAR
# ==============================

sidebar = ctk.CTkFrame(
    app,
    width=240,
    corner_radius=0
)

sidebar.grid(
    row=0,
    column=0,
    sticky="nsew"
)

sidebar.grid_propagate(False)


logo = ctk.CTkLabel(
    sidebar,
    text="✨ Pratiksha AI",
    font=ctk.CTkFont(
        size=22,
        weight="bold"
    )
)

logo.pack(
    padx=20,
    pady=(25, 20)
)


new_chat_button = ctk.CTkButton(
    sidebar,
    text="＋  New Chat",
    height=40,
    command=lambda: new_chat()
)

new_chat_button.pack(
    padx=20,
    pady=10,
    fill="x"
)


info = ctk.CTkLabel(
    sidebar,
    text="Your personal\nlocal AI assistant",
    font=ctk.CTkFont(size=13),
    text_color="gray"
)

info.pack(
    padx=20,
    pady=20
)


powered = ctk.CTkLabel(
    sidebar,
    text="Powered by Ollama\nLlama 3.2",
    font=ctk.CTkFont(size=12),
    text_color="gray"
)

powered.pack(
    side="bottom",
    pady=20
)


# ==============================
# CHAT AREA
# ==============================

chat_area = ctk.CTkFrame(
    app,
    corner_radius=0
)

chat_area.grid(
    row=0,
    column=1,
    sticky="nsew"
)

chat_area.grid_columnconfigure(0, weight=1)
chat_area.grid_rowconfigure(1, weight=1)


# ==============================
# TOP BAR
# ==============================

top_bar = ctk.CTkFrame(
    chat_area,
    height=70,
    corner_radius=0
)

top_bar.grid(
    row=0,
    column=0,
    sticky="ew"
)

top_bar.grid_propagate(False)


title = ctk.CTkLabel(
    top_bar,
    text="Pratiksha AI",
    font=ctk.CTkFont(
        size=20,
        weight="bold"
    )
)

title.pack(
    side="left",
    padx=25,
    pady=20
)


status = ctk.CTkLabel(
    top_bar,
    text="● Local AI",
    text_color="#55cc88",
    font=ctk.CTkFont(size=13)
)

status.pack(
    side="right",
    padx=25
)


# ==============================
# MESSAGE AREA
# ==============================

messages_frame = ctk.CTkScrollableFrame(
    chat_area,
    fg_color="transparent"
)

messages_frame.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=20,
    pady=10
)


# ==============================
# INPUT AREA
# ==============================

input_frame = ctk.CTkFrame(
    chat_area,
    corner_radius=0
)

input_frame.grid(
    row=2,
    column=0,
    sticky="ew",
    padx=15,
    pady=15
)

input_frame.grid_columnconfigure(0, weight=1)


entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Message Pratiksha AI...",
    height=50,
    font=ctk.CTkFont(size=14)
)

entry.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=(5, 10),
    pady=5
)


send_button = ctk.CTkButton(
    input_frame,
    text="➤",
    width=55,
    height=50,
    font=ctk.CTkFont(size=20),
    command=lambda: send_message()
)

send_button.grid(
    row=0,
    column=1,
    padx=5,
    pady=5
)


# ==============================
# ADD MESSAGE TO GUI
# ==============================

def add_message(text, sender):

    if sender == "You":
        bubble_color = "#2563EB"
        anchor = "e"
    else:
        bubble_color = "#2B2B2B"
        anchor = "w"

    bubble = ctk.CTkFrame(
        messages_frame,
        fg_color=bubble_color,
        corner_radius=15
    )

    bubble.pack(
        anchor=anchor,
        padx=10,
        pady=7
    )

    label = ctk.CTkLabel(
        bubble,
        text=text,
        wraplength=650,
        justify="left",
        font=ctk.CTkFont(size=14)
    )

    label.pack(
        padx=15,
        pady=10
    )

    messages_frame.update_idletasks()

    try:
        messages_frame._parent_canvas.yview_moveto(1.0)
    except Exception:
        pass


# ==============================
# SEND MESSAGE
# ==============================

def send_message():

    user_text = entry.get().strip()

    if not user_text:
        return

    # This is separate from chat history, so it survives "New Chat" and restarts.
    remember_user_details(user_text)

    # ------------------------------
    # Current time tool
    # ------------------------------

    time_words = [
        "current time",
        "what time is it",
        "time now",
        "tell me the time",
        "what is the time",
        "what's the time",
        "time please"
    ]

    if any(word in user_text.lower() for word in time_words):

        add_message(user_text, "You")

        current_time = get_current_time()

        add_message(
            f"🕐 The current local time is {current_time}.",
            "Pratiksha AI"
        )

        # Save the tool conversation too.
        messages.append({
            "role": "user",
            "content": user_text
        })

        messages.append({
            "role": "assistant",
            "content": f"The current local time is {current_time}."
        })

        save_memory()

        entry.delete(0, "end")
        entry.focus()

        return

    # ------------------------------
    # Normal AI message
    # ------------------------------

    entry.delete(0, "end")

    add_message(
        user_text,
        "You"
    )

    send_button.configure(
        state="disabled"
    )

    entry.configure(
        state="disabled"
    )

    thinking_label = ctk.CTkLabel(
        messages_frame,
        text="🤖 Thinking...",
        text_color="gray"
    )

    thinking_label.pack(
        anchor="w",
        padx=15,
        pady=5
    )

    threading.Thread(
        target=get_ai_response,
        args=(user_text, thinking_label),
        daemon=True
    ).start()


# ==============================
# TALK TO OLLAMA
# ==============================

def get_ai_response(user_text, thinking_label):

    with memory_lock:
        messages.append({
            "role": "user",
            "content": user_text
        })

    save_memory()

    try:

        # Add a fresh memory note for this request.  Do not append it to
        # `messages`, otherwise it would be saved as part of the conversation.
        request_messages = messages + [{
            "role": "system",
            "content": permanent_memory_prompt()
        }]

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

        if "message" not in data:
            raise ValueError("Unexpected response from Ollama.")

        ai_text = data["message"].get("content", "").strip()

        if not ai_text:
            raise ValueError("Ollama returned an empty response.")

        with memory_lock:
            messages.append({
                "role": "assistant",
                "content": ai_text
            })

        save_memory()

        app.after(
            0,
            lambda: show_ai_response(
                ai_text,
                thinking_label
            )
        )

    except requests.exceptions.ConnectionError:

        error_text = (
            "⚠️ Ollama is not running.\n\n"
            "Open Ollama first, then run this chatbot again."
        )

        app.after(
            0,
            lambda: show_ai_response(
                error_text,
                thinking_label
            )
        )

    except requests.exceptions.Timeout:

        error_text = (
            "⏳ Ollama took too long to respond.\n\n"
            "Try again in a moment."
        )

        app.after(
            0,
            lambda: show_ai_response(
                error_text,
                thinking_label
            )
        )

    except Exception as error:

        error_text = (
            "⚠️ Something went wrong.\n\n"
            f"{error}"
        )

        app.after(
            0,
            lambda: show_ai_response(
                error_text,
                thinking_label
            )
        )


# ==============================
# SHOW AI RESPONSE
# ==============================

def show_ai_response(text, thinking_label):

    try:
        thinking_label.destroy()
    except Exception:
        pass

    add_message(
        text,
        "Pratiksha AI"
    )

    send_button.configure(
        state="normal"
    )

    entry.configure(
        state="normal"
    )

    entry.focus()


# ==============================
# NEW CHAT
# ==============================

def new_chat():

    global messages

    # Start a fresh conversation.
    messages = default_memory()

    # Save the fresh conversation.
    save_memory()

    # Clear GUI.
    for widget in messages_frame.winfo_children():
        widget.destroy()

    add_message(
        "Hello! 👋 I'm Pratiksha AI.\n\n"
        "New chat started. How can I help you?",
        "Pratiksha AI"
    )

    entry.configure(state="normal")
    send_button.configure(state="normal")
    entry.focus()


# ==============================
# ENTER KEY
# ==============================

entry.bind(
    "<Return>",
    lambda event: send_message()
)


# ==============================
# START MESSAGE
# ==============================

add_message(
    "Hello! 👋 I'm Pratiksha AI.\n\n"
    "I'm your local AI assistant powered by Llama 3.2.",
    "Pratiksha AI"
)


# ==============================
# START APP
# ==============================

app.mainloop()
