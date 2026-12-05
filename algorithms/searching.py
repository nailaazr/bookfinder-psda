"""Searching: judul, penulis, dan ISBN. Semua kata di query harus ketemu (AND)."""

def _tokens(query):
    out = []
    for tok in str(query).lower().split():
        plain = tok.replace("-", "")
        out.append(plain if plain.isdigit() else tok)  # ISBN boleh pakai tanda hubung
    return out


def search_books(books, query, fields=("title", "author", "isbn")):
    tokens = _tokens(query)
    if not tokens:
        return list(books)

    results = []
    for book in books:
        haystack = " ".join(str(book[f]).lower() for f in fields if book.get(f))
        if all(tok in haystack for tok in tokens):
            results.append(book)
    return results
