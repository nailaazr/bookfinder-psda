"""Klien Google Books API: cari cover & metadata dari judul + penulis (ISBN dipakai kalau ada)."""
import os
import re
import time

import requests

API_URL = "https://www.googleapis.com/books/v1/volumes"
REQUEST_DELAY = 0.0  # jeda antar request (detik); diatur lebih besar saat prefetch

API_URL = "https://www.googleapis.com/books/v1/volumes"


# ---------- Pembersihan judul ----------
def _clean_title(title):
    """'1984 (Signet Classics)' -> '1984'"""
    t = re.sub(r"\s*[\(\[].*?[\)\]]", "", title)
    return re.sub(r"\s+", " ", t).strip()


def _short_title(title):
    """'12 Rules for Life: An Antidote to Chaos' -> '12 Rules for Life'"""
    return _clean_title(title).split(":")[0].strip()


def _words(text):
    return set(re.findall(r"[a-z0-9]+", (text or "").lower()))


# ---------- Cek hasil API cocok dengan buku yang dicari ----------
def _matches(info, title, author):
    want = _words(_short_title(title))
    got = _words(info.get("title")) | _words(info.get("subtitle"))
    if want and len(want & got) / len(want) < 0.6:
        return False

    got_authors = _words(" ".join(info.get("authors") or []))
    if author and got_authors:
        want_authors = {w for w in _words(author) if len(w) >= 3}
        if want_authors and not (want_authors & got_authors):
            return False
    return True


def _queries(isbn, title, author):
    """Urutan percobaan: dari yang paling spesifik ke yang paling longgar."""
    full, clean, short = title, _clean_title(title), _short_title(title)
    out = []
    if isbn:
        out.append(("google_books:isbn", f"isbn:{isbn}"))
    for t in (full, clean, short):
        q = f'intitle:"{t}"' + (f' inauthor:"{author}"' if author else "")
        out.append(("google_books:title", q))
    out.append(("google_books:text", f"{short} {author or ''}".strip()))

    seen, unique = set(), []
    for source, q in out:
        if q not in seen:
            seen.add(q)
            unique.append((source, q))
    return unique


def _search(q, timeout):
    if REQUEST_DELAY:
        time.sleep(REQUEST_DELAY)
    params = {"q": q, "maxResults": 5, "printType": "books"}
    key = os.environ.get("GOOGLE_BOOKS_API_KEY")  # opsional, menaikkan kuota
    if key:
        params["key"] = key
    resp = requests.get(API_URL, params=params, timeout=timeout)
    resp.raise_for_status()
    return [item.get("volumeInfo") or {} for item in resp.json().get("items") or []]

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
        fallback = None  # buku cocok tapi tanpa cover
        for source, q in _queries(isbn, title, author):
            for info in _search(q, timeout):
                if source != "google_books:isbn" and not _matches(info, title, author):
                    continue
                parsed = _parse(info, source)
                if parsed["cover_url"]:
                    return parsed
                fallback = fallback or parsed
        return fallback or {"status": "not_found", "cover_status": "not_found"}
    except (requests.RequestException, ValueError) as exc:
        return {"status": "error", "cover_status": "error", "error": str(exc)[:120]}
