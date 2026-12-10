
# =========================================
# YOUR ACTIVITY
# Sequential Search + Queue
# =========================================


# 1. SEQUENTIAL SEARCH
# Mengecek apakah item sudah ada di dalam history

def find_activity(history, key, value):
    for index in range(len(history)):
        if history[index].get(key) == value:
            return index

    return -1


# 2. QUEUE MANAGEMENT
# Menambahkan aktivitas terbaru dan membatasi jumlah history

def add_activity(history, activity, key, value, limit=10):

    # Cek apakah aktivitas sudah pernah dilakukan
    index = find_activity(history, key, value)

    # Jika sudah ada, keluarkan dari posisi sebelumnya
    if index != -1:
        history.pop(index)

    # Masukkan aktivitas terbaru ke posisi paling depan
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
        history=history,
        activity=activity,
        key="query",
        value=query.lower(),
        limit=limit
    )


# 4. RECENTLY VIEWED

def add_view_history(history, book, limit=10):

    # Gunakan book_id sebagai identitas buku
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
        history=history,
        activity=activity,
        key="book_id",
        value=book_id,
        limit=limit
    )


# 5. CLEAR HISTORY

def clear_activity(history):
    history.clear()
    return history
    
