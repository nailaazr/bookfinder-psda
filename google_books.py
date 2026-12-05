"""Klien Google Books API: cari berdasarkan ISBN dulu, judul+penulis sebagai cadangan."""
import os

import requests

API_URL = "https://www.googleapis.com/books/v1/volumes"


def _query(q, timeout):
    params = {"q": q, "maxResults": 1}
    key = os.environ.get("GOOGLE_BOOKS_API_KEY")  # opsional, menaikkan kuota
    if key:
        params["key"] = key
    resp = requests.get(API_URL, params=params, timeout=timeout)
    resp.raise_for_status()
    items = resp.json().get("items") or []
    return items[0].get("volumeInfo") if items else None


def _parse(info, source):
    links = info.get("imageLinks") or {}
    cover = links.get("thumbnail") or links.get("smallThumbnail")
    if cover:
        cover = cover.replace("http://", "https://").replace("&edge=curl", "")
    year = (info.get("publishedDate") or "")[:4]
    return {
        "status": "found",
        "publisher": info.get("publisher"),
        "publication_year": year if year.isdigit() else None,
        "description": info.get("description"),
        "cover_url": cover,
        "cover_status": "found" if cover else "no_cover",
        "api_source": source,
    }


def lookup_book(isbn, title, author, timeout=4):
    """Return dict dengan status: found / not_found / error."""
    try:
        info, source = None, None
        if isbn:
            info, source = _query(f"isbn:{isbn}", timeout), "google_books:isbn"
        if info is None and title:
            q = f'intitle:"{title}"' + (f' inauthor:"{author}"' if author else "")
            info, source = _query(q, timeout), "google_books:title"
        if info is None:
            return {"status": "not_found", "cover_status": "not_found"}
        return _parse(info, source)
    except (requests.RequestException, ValueError) as exc:
        return {"status": "error", "cover_status": "error", "error": str(exc)[:120]}
