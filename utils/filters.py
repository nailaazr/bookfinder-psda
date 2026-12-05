"""Multi-filter: OR di dalam satu kategori (genre), AND antar kategori."""
from utils.data_loader import split_genres


def apply_filters(books, genres=None, authors=None, min_rating=None, price_range=None):
    genre_set = set(genres) if genres else None
    author_set = set(authors) if authors else None

    results = []
    for b in books:
        if genre_set and not (set(split_genres(b.get("genre"))) & genre_set):
            continue
        if author_set and b.get("author") not in author_set:
            continue
        if min_rating is not None:
            r = b.get("rating")
            if r is None or r < min_rating:  # missing value bukan 0: dikeluarkan saat filter aktif
                continue
        if price_range is not None:
            p = b.get("price")
            if p is None or not (price_range[0] <= p <= price_range[1]):
                continue
        results.append(b)
    return results
