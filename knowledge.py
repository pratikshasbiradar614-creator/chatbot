import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_DIR = os.path.join(BASE_DIR, "knowledge")


def load_knowledge():

    knowledge = {}

    if not os.path.exists(KNOWLEDGE_DIR):
        return knowledge

    for filename in os.listdir(KNOWLEDGE_DIR):

        if filename.endswith(".txt"):

            path = os.path.join(
                KNOWLEDGE_DIR,
                filename
            )

            try:

                with open(
                    path,
                    "r",
                    encoding="utf-8"
                ) as file:

                    knowledge[filename] = file.read()

            except OSError:
                pass

    return knowledge


def search_knowledge(query):

    knowledge = load_knowledge()

    query_words = query.lower().split()

    results = []

    for filename, content in knowledge.items():

        content_lower = content.lower()

        score = 0

        for word in query_words:

            if len(word) > 2 and word in content_lower:
                score += 1

        if score > 0:

            results.append(
                (score, filename, content)
            )

    results.sort(
        key=lambda item: item[0],
        reverse=True
    )

    if not results:
        return ""

    best_results = results[:2]

    context = []

    for _, filename, content in best_results:

        context.append(
            f"Knowledge source: {filename}\n{content[:5000]}"
        )

    return "\n\n".join(context)