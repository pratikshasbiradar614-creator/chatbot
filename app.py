import customtkinter as ctk
import threading
import os
from datetime import datetime
from PIL import Image

from conversations import (
    create_conversation,
    get_conversation,
    get_conversation_list,
    save_conversation_messages,
    rename_conversation,
    delete_conversation
)

from memory import (
    load_memory,
    add_message
)

from brain import remember_user
from ai import get_ai_response


# ==============================
# SETTINGS & THEMES
# ==============================

APP_NAME = "Pratiksha AI"
LOGO_PATH = os.path.join(os.path.dirname(__file__), "assets", "pratiksha_gpt.png")

COLOR_THEMES = {
    "Blue Glow": {
        "outer": "#102A56",
        "inner": "#174EA6",
        "accent": "#3B82F6",
        "user_bubble": "#2563EB",
        "hover": "#2563EB"
    },
    "Emerald": {
        "outer": "#064E3B",
        "inner": "#047857",
        "accent": "#10B981",
        "user_bubble": "#059669",
        "hover": "#059669"
    },
    "Purple": {
        "outer": "#4C1D95",
        "inner": "#6D28D9",
        "accent": "#8B5CF6",
        "user_bubble": "#7C3AED",
        "hover": "#7C3AED"
    },
    "Crimson": {
        "outer": "#7F1D1D",
        "inner": "#B91C1C",
        "accent": "#EF4444",
        "user_bubble": "#DC2626",
        "hover": "#DC2626"
    }
}

current_theme_name = "Blue Glow"
current_theme = COLOR_THEMES[current_theme_name]

messages = load_memory()
current_chat_id = None
pinned_chats = set()
sidebar_expanded = True


# ==============================
# APP INIT
# ==============================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

app = ctk.CTk()
app.title(APP_NAME)
app.geometry("1100x700")
app.minsize(800, 550)

app.grid_columnconfigure(1, weight=1)
app.grid_rowconfigure(0, weight=1)


# ==============================
# SIDEBAR
# ==============================

sidebar = ctk.CTkFrame(app, width=250, corner_radius=0)
sidebar.grid(row=0, column=0, sticky="nsew")
sidebar.grid_propagate(False)

logo = ctk.CTkLabel(
    sidebar,
    text="✨ Pratiksha AI",
    font=ctk.CTkFont(size=22, weight="bold")
)
logo.pack(padx=20, pady=(25, 15))

new_chat_button = ctk.CTkButton(
    sidebar,
    text="＋ New Chat",
    command=lambda: new_chat()
)
new_chat_button.pack(padx=20, pady=5, fill="x")

info = ctk.CTkLabel(
    sidebar,
    text="Local AI Assistant\n\nMemory ✓\nTools ✓\nKnowledge ✓",
    text_color="gray"
)
info.pack(padx=20, pady=(10, 15))

history_frame = ctk.CTkScrollableFrame(
    sidebar,
    width=220,
    fg_color="transparent"
)
history_frame.pack(fill="both", expand=True, padx=8, pady=(0, 5))

# Settings Button at sidebar bottom
settings_button = ctk.CTkButton(
    sidebar,
    text="⚙ Settings",
    fg_color="transparent",
    hover_color="#333333",
    command=lambda: open_settings_window()
)
settings_button.pack(side="bottom", fill="x", padx=10, pady=10)


# ==============================
# CHAT AREA
# ==============================

chat_area = ctk.CTkFrame(app, corner_radius=0)
chat_area.grid(row=0, column=1, sticky="nsew")
chat_area.grid_columnconfigure(0, weight=1)
chat_area.grid_rowconfigure(1, weight=1)

# Top bar with collapse toggle
top_bar = ctk.CTkFrame(chat_area, height=65, corner_radius=0)
top_bar.grid(row=0, column=0, sticky="ew")
top_bar.grid_propagate(False)

toggle_sidebar_btn = ctk.CTkButton(
    top_bar,
    text="☰",
    width=40,
    height=40,
    fg_color="transparent",
    hover_color="#333333",
    font=ctk.CTkFont(size=18),
    command=lambda: toggle_sidebar()
)
toggle_sidebar_btn.pack(side="left", padx=(15, 0))

title = ctk.CTkLabel(
    top_bar,
    text="Pratiksha AI",
    font=ctk.CTkFont(size=20, weight="bold")
)
title.pack(side="left", padx=15)

status = ctk.CTkLabel(
    top_bar,
    text="● Local AI",
    text_color="#55cc88"
)
status.pack(side="right", padx=25)


# ==============================
# HOME SCREEN
# ==============================

home_frame = ctk.CTkFrame(chat_area, fg_color="transparent", corner_radius=0)
home_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
home_frame.grid_columnconfigure(0, weight=1)
home_frame.grid_rowconfigure(0, weight=1)
home_frame.grid_rowconfigure(1, weight=0)
home_frame.grid_rowconfigure(2, weight=0)
home_frame.grid_rowconfigure(3, weight=0)
home_frame.grid_rowconfigure(4, weight=1)

home_content = ctk.CTkFrame(home_frame, fg_color="transparent")
home_content.grid(row=1, column=0, sticky="ew", padx=20)
home_content.grid_columnconfigure(0, weight=1)

try:
    logo_pil = Image.open(LOGO_PATH).convert("RGBA")
    pixels = []
    for r, g, b, a in logo_pil.getdata():
        brightness = max(r, g, b)
        if brightness >= 245:
            pixels.append((255, 255, 255, 0))
        else:
            alpha = 255 - brightness
            pixels.append((0, 0, 0, alpha))
    logo_pil.putdata(pixels)

    logo_image = ctk.CTkImage(
        light_image=logo_pil,
        dark_image=logo_pil,
        size=(420, 210)
    )
    logo_label = ctk.CTkLabel(home_content, text="", image=logo_image)
except Exception:
    logo_label = ctk.CTkLabel(
        home_content,
        text="☁ pratiksha’s GPT",
        text_color="#FFFFFF",
        font=ctk.CTkFont(size=28, weight="bold")
    )
logo_label.grid(row=0, column=0, pady=(0, 4))

hi_label = ctk.CTkLabel(
    home_content,
    text="Hi Pratiksha 👋",
    font=ctk.CTkFont(size=27, weight="bold")
)
hi_label.grid(row=1, column=0, pady=(0, 3))

hour = datetime.now().hour
if 5 <= hour < 12:
    greeting = "Good morning, Pratiksha ☀️"
elif 12 <= hour < 17:
    greeting = "Good afternoon, Pratiksha 🌤️"
elif 17 <= hour < 22:
    greeting = "Good evening, Pratiksha 🌆"
else:
    greeting = "Good night, Pratiksha 🌙"

greeting_label = ctk.CTkLabel(
    home_content,
    text=greeting,
    font=ctk.CTkFont(size=19),
    text_color="#B8C1D1"
)
greeting_label.grid(row=2, column=0, pady=(0, 2))

how_label = ctk.CTkLabel(
    home_content,
    text="How are you today?",
    font=ctk.CTkFont(size=16),
    text_color="#8F9AAF"
)
how_label.grid(row=3, column=0, pady=(0, 18))


# ==============================
# INPUT / SEARCH BOX
# ==============================

blue_glow_outer = ctk.CTkFrame(
    chat_area,
    fg_color=current_theme["outer"],
    corner_radius=30
)
blue_glow_outer.place(relx=0.5, rely=0.75, relwidth=0.74, relheight=0.11, anchor="center")

blue_glow_inner = ctk.CTkFrame(
    chat_area,
    fg_color=current_theme["inner"],
    corner_radius=26
)
blue_glow_inner.place(relx=0.5, rely=0.75, relwidth=0.715, relheight=0.10, anchor="center")

input_frame = ctk.CTkFrame(
    chat_area,
    corner_radius=23,
    fg_color="#1B1D24",
    border_width=1,
    border_color=current_theme["accent"]
)
input_frame.place(relx=0.5, rely=0.75, relwidth=0.70, relheight=0.09, anchor="center")
input_frame.grid_columnconfigure(0, weight=1)

entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="🔍  Ask anything...",
    height=48,
    border_width=0,
    fg_color="transparent",
    font=ctk.CTkFont(size=15)
)
entry.grid(row=0, column=0, sticky="ew", padx=(15, 5), pady=6)

send_button = ctk.CTkButton(
    input_frame,
    text="➤",
    width=48,
    height=46,
    corner_radius=20,
    fg_color=current_theme["accent"],
    hover_color=current_theme["hover"],
    command=lambda: send_message()
)
send_button.grid(row=0, column=1, padx=(3, 7), pady=7)


# ==============================
# QUICK GREETINGS / SUGGESTIONS
# ==============================

suggestions_frame = ctk.CTkFrame(chat_area, fg_color="transparent")
suggestions_frame.place(relx=0.5, rely=0.86, anchor="center")


def use_suggestion(text):
    entry.delete(0, "end")
    entry.insert(0, text)
    send_message()


for text in ["How are you?", "Help me code", "Tell me something"]:
    ctk.CTkButton(
        suggestions_frame,
        text=text,
        width=125,
        height=34,
        corner_radius=17,
        fg_color="#20242D",
        hover_color="#303747",
        border_width=1,
        border_color="#343B4A",
        command=lambda value=text: use_suggestion(value)
    ).pack(side="left", padx=5)


# ==============================
# CHAT MESSAGES FRAME
# ==============================

messages_frame = ctk.CTkScrollableFrame(
    chat_area,
    fg_color="transparent"
)


# ==============================
# SIDEBAR TOGGLE & SETTINGS
# ==============================

def toggle_sidebar():
    global sidebar_expanded
    if sidebar_expanded:
        sidebar.grid_remove()
        sidebar_expanded = False
    else:
        sidebar.grid()
        sidebar_expanded = True


def apply_theme(theme_name):
    global current_theme, current_theme_name
    current_theme_name = theme_name
    current_theme = COLOR_THEMES[theme_name]

    blue_glow_outer.configure(fg_color=current_theme["outer"])
    blue_glow_inner.configure(fg_color=current_theme["inner"])
    input_frame.configure(border_color=current_theme["accent"])
    send_button.configure(
        fg_color=current_theme["accent"],
        hover_color=current_theme["hover"]
    )
    new_chat_button.configure(
        fg_color=current_theme["accent"],
        hover_color=current_theme["hover"]
    )


def open_settings_window():
    settings_win = ctk.CTkToplevel(app)
    settings_win.title("Settings")
    settings_win.geometry("320x200")
    settings_win.resizable(False, False)
    settings_win.transient(app)

    ctk.CTkLabel(
        settings_win,
        text="🎨 Theme Color",
        font=ctk.CTkFont(size=16, weight="bold")
    ).pack(pady=(20, 10))

    theme_option = ctk.CTkOptionMenu(
        settings_win,
        values=list(COLOR_THEMES.keys()),
        command=apply_theme
    )
    theme_option.pack(pady=10)
    theme_option.set(current_theme_name)


# ==============================
# HOME / CHAT MODE
# ==============================

def show_home_screen():
    for widget in messages_frame.winfo_children():
        widget.destroy()

    messages_frame.grid_remove()

    home_frame.grid()
    suggestions_frame.place(relx=0.5, rely=0.86, anchor="center")

    blue_glow_outer.place(
        relx=0.5, rely=0.75, relwidth=0.74, relheight=0.11, anchor="center"
    )
    blue_glow_inner.place(
        relx=0.5, rely=0.75, relwidth=0.715, relheight=0.10, anchor="center"
    )
    input_frame.place(
        relx=0.5, rely=0.75, relwidth=0.70, relheight=0.09, anchor="center"
    )
    suggestions_frame.place(relx=0.5, rely=0.86, anchor="center")

    entry.configure(state="normal")
    send_button.configure(state="normal")
    entry.focus()


def show_chat_screen():
    home_frame.grid_remove()

    blue_glow_outer.place_forget()
    blue_glow_inner.place_forget()
    input_frame.place_forget()

    messages_frame.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=20,
        pady=10
    )

    input_frame.grid(
        row=2,
        column=0,
        sticky="ew",
        padx=15,
        pady=15
    )
    input_frame.grid_columnconfigure(0, weight=1)
    suggestions_frame.place_forget()


# ==============================
# DISPLAY MESSAGE
# ==============================

def add_chat_message(text, sender):
    if sender == "You":
        bubble_color = current_theme["user_bubble"]
        anchor = "e"
    else:
        bubble_color = "#2B2B2B"
        anchor = "w"

    bubble = ctk.CTkFrame(
        messages_frame,
        fg_color=bubble_color,
        corner_radius=15
    )

    bubble.pack(anchor=anchor, padx=10, pady=7)

    label = ctk.CTkLabel(
        bubble,
        text=text,
        wraplength=650,
        justify="left"
    )

    label.pack(padx=15, pady=10)

    messages_frame.update_idletasks()

    try:
        messages_frame._parent_canvas.yview_moveto(1.0)
    except Exception:
        pass


# ==============================
# PIN & SHARE ACTIONS
# ==============================

def toggle_pin_chat(chat_id):
    if chat_id in pinned_chats:
        pinned_chats.remove(chat_id)
    else:
        pinned_chats.add(chat_id)
    refresh_sidebar()


def share_chat(chat_id):
    chat = get_conversation(chat_id)
    if not chat:
        return

    formatted_text = f"--- {chat['title']} ---\n\n"
    for msg in chat["messages"]:
        if msg["role"] == "system":
            continue
        sender = "You" if msg["role"] == "user" else "Pratiksha AI"
        formatted_text += f"{sender}: {msg['content']}\n\n"

    app.clipboard_clear()
    app.clipboard_append(formatted_text.strip())
    app.update()


# ==============================
# RENAME & DELETE CHAT
# ==============================

def rename_chat(chat_id):
    chat = get_conversation(chat_id)

    if chat is None:
        return

    dialog = ctk.CTkInputDialog(
        text="Enter new chat name:",
        title="Rename Chat"
    )

    new_title = dialog.get_input()

    if new_title:
        rename_conversation(chat_id, new_title.strip())
        refresh_sidebar()


def delete_chat(chat_id):
    global current_chat_id
    global messages

    if chat_id in pinned_chats:
        pinned_chats.remove(chat_id)

    if not delete_conversation(chat_id):
        return

    if current_chat_id == chat_id:
        current_chat_id = None
        messages = [{
            "role": "system",
            "content": "You are a helpful local AI assistant."
        }]
        show_home_screen()

    refresh_sidebar()


# ==============================
# CHAT MENU (THREE DOTS)
# ==============================

def show_chat_menu(chat_id, button):
    menu = ctk.CTkToplevel(app)
    menu.title("Chat Options")
    menu.geometry("180x165")
    menu.resizable(False, False)
    menu.transient(app)

    is_pinned = chat_id in pinned_chats
    pin_label = "📌 Unpin Chat" if is_pinned else "📌 Pin Chat"

    ctk.CTkButton(
        menu,
        text=pin_label,
        command=lambda: [menu.destroy(), toggle_pin_chat(chat_id)]
    ).pack(fill="x", padx=10, pady=(10, 3))

    ctk.CTkButton(
        menu,
        text="🔗 Share Chat",
        command=lambda: [menu.destroy(), share_chat(chat_id)]
    ).pack(fill="x", padx=10, pady=3)

    ctk.CTkButton(
        menu,
        text="✏ Rename",
        command=lambda: [menu.destroy(), rename_chat(chat_id)]
    ).pack(fill="x", padx=10, pady=3)

    ctk.CTkButton(
        menu,
        text="🗑 Delete",
        fg_color="#8B2E2E",
        hover_color="#A33A3A",
        command=lambda: [menu.destroy(), delete_chat(chat_id)]
    ).pack(fill="x", padx=10, pady=3)


# ==============================
# REFRESH SIDEBAR
# ==============================

def refresh_sidebar():
    for widget in history_frame.winfo_children():
        widget.destroy()

    chats = get_conversation_list()

    pinned_list = [c for c in chats if c["id"] in pinned_chats]
    unpinned_list = [c for c in chats if c["id"] not in pinned_chats]

    def render_item(chat, is_pinned=False):
        row = ctk.CTkFrame(history_frame, fg_color="transparent")
        row.pack(fill="x", pady=2)
        row.grid_columnconfigure(0, weight=1)

        display_title = f"📌 {chat['title']}" if is_pinned else chat['title']

        ctk.CTkButton(
            row,
            text=display_title,
            anchor="w",
            fg_color="transparent",
            hover_color="#333333",
            command=lambda cid=chat["id"]: open_chat(cid)
        ).grid(row=0, column=0, sticky="ew")

        ctk.CTkButton(
            row,
            text="⋮",
            width=35,
            fg_color="transparent",
            hover_color="#333333",
            command=lambda cid=chat["id"], btn=row: show_chat_menu(cid, btn)
        ).grid(row=0, column=1)

    for chat in pinned_list:
        render_item(chat, is_pinned=True)

    if pinned_list and unpinned_list:
        sep = ctk.CTkFrame(history_frame, height=1, fg_color="#343B4A")
        sep.pack(fill="x", pady=5)

    for chat in unpinned_list:
        render_item(chat, is_pinned=False)


# ==============================
# OPEN CHAT
# ==============================

def open_chat(chat_id):
    global current_chat_id
    global messages

    chat = get_conversation(chat_id)

    if chat is None:
        return

    current_chat_id = chat_id
    messages = chat["messages"]

    show_chat_screen()

    for widget in messages_frame.winfo_children():
        widget.destroy()

    for msg in messages:
        if msg["role"] == "system":
            continue

        sender = "You" if msg["role"] == "user" else "Pratiksha AI"
        add_chat_message(msg["content"], sender)


# ==============================
# SEND MESSAGE
# ==============================

def send_message():
    global current_chat_id

    user_text = entry.get().strip()

    if not user_text:
        return

    show_chat_screen()

    if current_chat_id is None:
        chat = create_conversation()
        current_chat_id = chat["id"]

        messages.clear()
        messages.extend([{
            "role": "system",
            "content": "You are a helpful local AI assistant."
        }])

    entry.delete(0, "end")

    add_chat_message(user_text, "You")
    remember_user(user_text)

    current_chat = get_conversation(current_chat_id)

    if current_chat and current_chat["title"] == "New Chat":
        title_text = user_text.strip()

        if len(title_text) > 35:
            title_text = title_text[:35].rstrip() + "..."

        rename_conversation(current_chat_id, title_text)
        refresh_sidebar()

    add_message(messages, "user", user_text)
    save_conversation_messages(current_chat_id, messages)

    send_button.configure(state="disabled")
    entry.configure(state="disabled")

    thinking = ctk.CTkLabel(
        messages_frame,
        text="🤖 Thinking...",
        text_color="gray"
    )
    thinking.pack(anchor="w", padx=15, pady=5)

    threading.Thread(
        target=ask_ai,
        args=(thinking,),
        daemon=True
    ).start()


# ==============================
# AI THREAD & RESPONSE
# ==============================

def ask_ai(thinking):
    try:
        answer = get_ai_response(
            messages,
            messages[-1]["content"]
        )

        add_message(messages, "assistant", answer)
        save_conversation_messages(current_chat_id, messages)

        app.after(
            0,
            lambda: show_response(answer, thinking)
        )

    except Exception as error:
        app.after(
            0,
            lambda: show_response(
                f"⚠️ Something went wrong.\n\n{error}",
                thinking
            )
        )


def show_response(answer, thinking):
    try:
        thinking.destroy()
    except Exception:
        pass

    add_chat_message(answer, "Pratiksha AI")

    send_button.configure(state="normal")
    entry.configure(state="normal")
    entry.focus()


# ==============================
# NEW CHAT
# ==============================

def new_chat():
    global current_chat_id
    global messages

    chat = create_conversation()
    current_chat_id = chat["id"]

    messages = [{
        "role": "system",
        "content": "You are a helpful local AI assistant."
    }]

    save_conversation_messages(current_chat_id, messages)

    show_home_screen()
    refresh_sidebar()


# ==============================
# START APP
# ==============================

entry.bind("<Return>", lambda event: send_message())

apply_theme("Blue Glow")
refresh_sidebar()
show_home_screen()

app.mainloop()