from algorithms.sorting import merge_sort


# =========================================
# 1. DATA PREPARATION
# =========================================

def clean_text(value):
    if value is None:
        return ""

    text = str(value).strip().lower()

    if text == "nan" or text == "none":
        return ""

    return text


def clean_number(value):
    try:
        number = float(value)

        if number != number:
            return None

        return number

    except (ValueError, TypeError):
        return None


def remove_repeated_books(books):
    """
    Menggabungkan kemunculan buku yang sama
    berdasarkan kombinasi title dan author.
    """

    unique_books = []
    seen_keys = []

    for book in books:
        title = clean_text(book.get("title"))
        author = clean_text(book.get("author"))

        key = title + "|" + author

        already_exists = False

        for existing_key in seen_keys:
            if existing_key == key:
                already_exists = True
                break

        if not already_exists and title:
            unique_books.append(book)
            seen_keys.append(key)

    return unique_books


# =========================================
# 2. SIMILARITY CALCULATION
# =========================================

def get_numeric_range(books, field):
    values = []

    for book in books:
        value = clean_number(book.get(field))

        if value is not None:
            values.append(value)

    if len(values) == 0:
        return 0

    minimum = values[0]
    maximum = values[0]

    for value in values:
        if value < minimum:
            minimum = value

        if value > maximum:
            maximum = value

    return maximum - minimum


def numeric_similarity(value_a, value_b, value_range):
    if value_a is None or value_b is None:
        return None

    if value_range == 0:
        return 1.0

    difference = abs(value_a - value_b)
    similarity = 1 - (difference / value_range)

    if similarity < 0:
        similarity = 0

    return similarity


def calculate_similarity(book_a, book_b, rating_range, price_range):
    """
    Menghitung kemiripan dua buku berdasarkan:
    - Genre   : 20%
    - Author  : 30%
    - Rating  : 25%
    - Price   : 25%

    Atribut yang tidak tersedia tidak ikut dihitung.
    Bobot akan disesuaikan berdasarkan atribut tersedia.
    """

    total_score = 0
    total_weight = 0

    # Genre similarity
    genre_a = clean_text(book_a.get("genre"))
    genre_b = clean_text(book_b.get("genre"))

    if genre_a and genre_b:
        total_score += (0.20 if genre_a == genre_b else 0) * 1
        total_weight += 0.20

    # Author similarity
    author_a = clean_text(book_a.get("author"))
    author_b = clean_text(book_b.get("author"))

    if author_a and author_b:
        if author_a == author_b:
            total_score += 0.30

        total_weight += 0.30

    # Rating similarity
    rating_a = clean_number(book_a.get("rating"))
    rating_b = clean_number(book_b.get("rating"))

    rating_score = numeric_similarity(
        rating_a, rating_b, rating_range
    )

    if rating_score is not None:
        total_score += rating_score * 0.25
        total_weight += 0.25

    # Price similarity
    price_a = clean_number(book_a.get("price"))
    price_b = clean_number(book_b.get("price"))

    price_score = numeric_similarity(
        price_a, price_b, price_range
    )

    if price_score is not None:
        total_score += price_score * 0.25
        total_weight += 0.25

    if total_weight == 0:
        return 0

    return total_score / total_weight


# =========================================
# 3. GRAPH CONSTRUCTION
# =========================================

def build_book_graph(books, threshold=0.50):
    """
    Setiap buku menjadi node.
    Dua buku terhubung jika similarity-nya
    memenuhi threshold.
    """

    unique_books = remove_repeated_books(books)

    rating_range = get_numeric_range(unique_books, "rating")
    price_range = get_numeric_range(unique_books, "price")

    graph = []

    for i in range(len(unique_books)):
        graph.append([])

    for i in range(len(unique_books)):
        for j in range(i + 1, len(unique_books)):

            score = calculate_similarity(
                unique_books[i],
                unique_books[j],
                rating_range,
                price_range
            )

            if score >= threshold:
                graph[i].append((j, score))
                graph[j].append((i, score))

    return unique_books, graph, rating_range, price_range


# =========================================
# 4. BREADTH-FIRST SEARCH
# =========================================

def breadth_first_search(graph, start_index):
    """
    Menelusuri node menggunakan BFS.
    Queue dibuat manual menggunakan list
    dan penunjuk indeks front.
    """

    queue = [(start_index, 0)]
    front = 0

    visited = []

    for i in range(len(graph)):
        visited.append(False)

    visited[start_index] = True

    results = []

    while front < len(queue):

        current, level = queue[front]
        front += 1

        if current != start_index:
            results.append({
                "index": current,
                "level": level
            })

        for neighbor, edge_score in graph[current]:

            if not visited[neighbor]:
                visited[neighbor] = True

                queue.append((
                    neighbor,
                    level + 1
                ))

    return results


# =========================================
# 5. FIND RELATED BOOKS
# =========================================

def find_related_books(books, selected_title, selected_author,
                       limit=8, threshold=0.50):

    unique_books, graph, rating_range, price_range = (
        build_book_graph(books, threshold)
    )

    # Find selected book
    selected_index = -1

    for i in range(len(unique_books)):
        title = clean_text(unique_books[i].get("title"))
        author = clean_text(unique_books[i].get("author"))

        if (
            title == clean_text(selected_title)
            and author == clean_text(selected_author)
        ):
            selected_index = i
            break

    if selected_index == -1:
        return []

    # Explore connected books using BFS
    candidates = breadth_first_search(
        graph,
        selected_index
    )

    # Separate candidates by BFS level
    max_level = 0

    for candidate in candidates:
        if candidate["level"] > max_level:
            max_level = candidate["level"]

    results = []

    for level in range(1, max_level + 1):

        level_candidates = []

        for candidate in candidates:

            if candidate["level"] == level:

                book = unique_books[candidate["index"]]

                score = calculate_similarity(
                    unique_books[selected_index],
                    book,
                    rating_range,
                    price_range
                )

                level_candidates.append({
                    "book": book,
                    "level": level,
                    "_similarity_score": score
                })

        # Rank candidates within the same BFS level
        ranked = merge_sort(
            level_candidates,
            field="_similarity_score",
            descending=True
        )

        for item in ranked:
            results.append(item)

            if len(results) >= limit:
                return results

    return results
