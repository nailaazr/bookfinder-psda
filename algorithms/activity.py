# =========================================
# YOUR ACTIVITY
# Sequential Search + Queue
# =========================================


# 1. SEQUENTIAL SEARCH
# Mencari aktivitas yang sudah ada di history

def find_activity(history, key, value):
    for index in range(len(history)):
        existing_value = history[index].get(key)

        # Pencarian teks tidak membedakan huruf besar/kecil
        if isinstance(existing_value, str) and isinstance(value, str):
            if existing_value.lower() == value.lower():
                return index

        elif existing_value == value:
            return index

    return -1


# 2. QUEUE MANAGEMENT
# Aktivitas terbaru berada di depan.
# Jika melebihi batas, aktivitas paling lama dikeluarkan.

def add_activity(history, activity, key, value, limit=10):

    index = find_activity(history, key, value)

    # Jika sudah ada, hapus posisi sebelumnya
    if index != -1:
        history.pop(index)

    # Tambahkan aktivitas terbaru di depan
    history.insert(0, activity)

    # Batasi jumlah history
    while len(history) > limit:
        history.pop()

    return history


# 3. RECENT SEARCHES

def add_search_history(history, query, limit=10):
    query = str(query).strip()

    if not query:
        return history

    activity = {
        "query": query
    }

    return add_activity(
        history,
        activity,
        "query",
        query,
        limit
    )


# 4. RECENTLY VIEWED

def add_view_history(history, book, limit=10):
    book_id = book.get("book_id")

    if book_id is None:
        return history

    activity = {
        "book_id": book_id,
        "title": book.get("title", ""),
        "author": book.get("author", ""),
        "genre": book.get("genre", "")
    }

    return add_activity(
        history,
        activity,
        "book_id",
        book_id,
        limit
    )


# 5. CLEAR HISTORY

def clear_activity(history):
    history.clear()
    return history
