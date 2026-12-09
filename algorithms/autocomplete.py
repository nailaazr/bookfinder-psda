
# =========================================
# AUTOCOMPLETE USING TRIE
# =========================================


# 1. CREATE TRIE NODE

def create_node():
    return {
        "children": {},
        "entries": []
    }


# 2. NORMALIZE TEXT

def normalize_word(word):
    result = ""

    for char in str(word).lower():
        if char.isalnum():
            result += char

    return result


# 3. INSERT WORD INTO TRIE

def insert_word(root, word, entry):
    node = root

    for char in word:
        if char not in node["children"]:
            node["children"][char] = create_node()

        node = node["children"][char]

    already_exists = False

    for existing in node["entries"]:
        if existing["key"] == entry["key"]:
            already_exists = True
            break

    if not already_exists:
        node["entries"].append(entry)


# 4. BUILD TRIE

def build_autocomplete_trie(books):
    root = create_node()

    for book in books:
        title = str(book.get("title") or "").strip()
        author = str(book.get("author") or "").strip()

        # Index title
        for word in title.split():
            normalized = normalize_word(word)

            if normalized:
                entry = {
                    "key": "title|" + normalized + "|" + author.lower(),
                    "field": "Title",
                    "value": title,
                    "title": title,
                    "author": author
                }

                insert_word(root, normalized, entry)

        # Index author
        for word in author.split():
            normalized = normalize_word(word)

            if normalized:
                entry = {
                    "key": "author|" + author.lower(),
                    "field": "Author",
                    "value": author,
                    "title": title,
                    "author": author
                }

                insert_word(root, normalized, entry)

    return root


# 5. FIND PREFIX NODE

def find_prefix_node(root, prefix):
    node = root

    for char in prefix:
        if char not in node["children"]:
            return None

        node = node["children"][char]

    return node


# 6. COLLECT SUGGESTIONS USING DFS

def collect_suggestions(start_node, limit=6):
    suggestions = []
    seen = []

    stack = [start_node]

    while len(stack) > 0 and len(suggestions) < limit:
        node = stack.pop()

        for entry in node["entries"]:

            already_seen = False

            for key in seen:
                if key == entry["key"]:
                    already_seen = True
                    break

            if not already_seen:
                suggestions.append(entry)
                seen.append(entry["key"])

                if len(suggestions) >= limit:
                    break

        # Explore child nodes manually
        for child in node["children"].values():
            stack.append(child)

    return suggestions


# 7. MAIN AUTOCOMPLETE FUNCTION

def get_autocomplete_suggestions(root, query, limit=6):
    words = str(query).strip().split()

    if len(words) == 0:
        return []

    # Use the last typed word as prefix
    prefix = normalize_word(words[-1])

    if not prefix:
        return []

    start_node = find_prefix_node(root, prefix)

    if start_node is None:
        return []

    return collect_suggestions(start_node, limit)
