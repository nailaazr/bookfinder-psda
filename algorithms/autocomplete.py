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

    # Avoid duplicate entries at the same terminal node
    entry_key = entry["key"]
    already_exists = False

    for existing in node["entries"]:
        if existing["key"] == entry_key:
            already_exists = True
            break

    if not already_exists:
        node["entries"].append(entry)


# 4. BUILD AUTOCOMPLETE TRIE

def build_autocomplete_trie(books):
    root = create_node()

    for book in books:
        book_id = book.get("book_id")

        title = str(book.get("title") or "").strip()
        author = str(book.get("author") or "").strip()

        # Index title words
        for word in title.split():
            normalized = normalize_word(word)

            if normalized:
                entry = {
                    "key": str(book_id) + "|title",
                    "book_id": book_id,
                    "title": title,
                    "author": author,
                    "field": "Title",
                    "value": title
                }

                insert_word(root, normalized, entry)

        # Index author words
        for word in author.split():
            normalized = normalize_word(word)

            if normalized:
                entry = {
                    "key": str(book_id) + "|author",
                    "book_id": book_id,
                    "title": title,
                    "author": author,
                    "field": "Author",
                    "value": author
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


# 6. COLLECT SUGGESTIONS

def collect_suggestions(start_node, limit=6):
    suggestions = []
    seen = []

    # Manual stack for tree traversal
    stack = [start_node]

    while len(stack) > 0 and len(suggestions) < limit:
        node = stack.pop()

        # Collect entries at the current node
        for entry in node["entries"]:
            if entry["book_id"] not in seen:
                suggestions.append(entry)
                seen.append(entry["book_id"])

                if len(suggestions) >= limit:
                    break

        # Explore child nodes
        for child in node["children"].values():
            stack.append(child)

    return suggestions


# 7. MAIN AUTOCOMPLETE FUNCTION

def get_autocomplete_suggestions(root, query, limit=6):
    words = str(query).strip().split()

    if len(words) == 0:
        return []

    # Use the last word being typed as the prefix
    prefix = normalize_word(words[-1])

    if not prefix:
        return []

    start_node = find_prefix_node(root, prefix)

    if start_node is None:
        return []

    return collect_suggestions(start_node, limit)
