"""Enrichment metadata buku + cache ke data/book_metadata.json.

Dataset asli (books.csv) tidak pernah diubah. Hasil API disimpan terpisah, lengkap
dengan status (found / not_found / error) supaya tidak request ulang setiap halaman dibuka.

Prefetch semua buku sekali jalan:  python -m services.book_enrichment
"""
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from services.google_books import lookup_book

CACHE_PATH = Path(__file__).resolve().parent.parent / "data" / "book_metadata.json"
RETRY_ERROR_AFTER = 6 * 3600  # error dicoba lagi setelah 6 jam; found/not_found tidak

_lock = threading.Lock()
_cache = None


def _load():
    global _cache
    if _cache is None:
        try:
            _cache = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _cache = {}
    return _cache


def _save():
    try:
        CACHE_PATH.write_text(json.dumps(_cache, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass  # filesystem read-only: cache tetap hidup di memori


def _needs_fetch(rec, retry_errors=False):
    if rec is None:
        return True
    if rec.get("status") != "error":
        return False
    return retry_errors or time.time() - rec.get("fetched_at", 0) > RETRY_ERROR_AFTER


def _fetch(book):
    rec = lookup_book(book.get("isbn"), book.get("title"), book.get("author"))
    rec["fetched_at"] = time.time()
    return rec


def get_many(books, max_workers=12, retry_errors=False):
    cache = _load()
    todo = [b for b in books if _needs_fetch(cache.get(b["book_id"]), retry_errors)]
    if todo:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            results = list(pool.map(_fetch, todo))
        with _lock:
            for book, rec in zip(todo, results):
                cache[book["book_id"]] = rec
            _save()
    empty = {"status": "not_found", "cover_status": "not_found"}
    return {b["book_id"]: cache.get(b["book_id"]) or empty for b in books}


def get_metadata(book):
    return get_many([book])[book["book_id"]]


if __name__ == "__main__":
    from services import google_books
    from utils.data_loader import load_records

    google_books.REQUEST_DELAY = 1.0  # sekitar 1 request per detik, di bawah batas Google
    records = load_records()
    for start in range(0, len(records), 20):
        get_many(records[start:start + 20], max_workers=1, retry_errors=True)
        print(f"{min(start + 20, len(records))}/{len(records)} buku diproses")
