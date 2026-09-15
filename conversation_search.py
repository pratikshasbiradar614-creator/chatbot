import re

from conversations import load_conversations


# ==========================================
# CLEAN TEXT
# ==========================================

def clean_text(text):

    text = text.lower()

    text = re.sub(r"[^a-z0-9 ]", " ", text)

    return text


# ==========================================
# SEARCH OLD CONVERSATIONS
# ==========================================

def search_conversations(query, limit=3):

    data = load_conversations()

    query_words = clean_text(query).split()

    results = []

    for chat in data["conversations"]:

        score = 0

        matched_messages = []

        for msg in chat["messages"]:

            content = clean_text(msg["content"])

            local_score = 0

            for word in query_words:

                if len(word) > 2 and word in content:
                    score += 1
                    local_score += 1

            if local_score > 0:

                matched_messages.append(
                    f"{msg['role']}: {msg['content']}"
                )

        if score > 0:

            results.append({
                "score": score,
                "title": chat["title"],
                "messages": matched_messages[:6]
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:limit]


# ==========================================
# BUILD AI CONTEXT
# ==========================================

def get_conversation_context(query):

    matches = search_conversations(query)

    if not matches:
        return ""

    context = []

    for chat in matches:

        context.append(
            f"Previous Chat: {chat['title']}"
        )

        context.extend(chat["messages"])

        context.append("")

    return "\n".join(context)