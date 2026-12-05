"""Memuat dan membersihkan dataset buku (data/books.csv)."""
import re
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "books.csv"

# Ganti sesuai mata uang dataset kalian ("Rp", "$", dst.)
CURRENCY = "Rp"

COLUMNS = ["book_id", "title", "author", "genre", "isbn", "price", "rating"]
# Nama kolom alternatif -> dipetakan otomatis ke nama standar
ALIASES = {
    "book_id": ["id", "bookid"],
    "title": ["book_title", "judul", "name"],
    "author": ["authors", "penulis", "writer"],
    "genre": ["genres", "category", "categories", "kategori"],
    "isbn": ["isbn13", "isbn_13", "isbn10"],
    "price": ["harga"],
    "rating": ["average_rating", "avg_rating", "rate"],
}


def _clean_isbn(value):
    if pd.isna(value):
        return None
    s = str(value).strip()
    if s.endswith(".0"):
        s = s[:-2]
    s = "".join(ch for ch in s if ch.isdigit() or ch in "xX").upper()
    return s or None


def split_genres(value):
    """'Romance, Fiction' -> ['Romance', 'Fiction']"""
    if not value:
        return []
    return [g.strip() for g in re.split(r"[,|;/]", str(value)) if g.strip()]


@st.cache_data(show_spinner=False)
def load_books() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, dtype=str)
    df.columns = [c.strip().lower() for c in df.columns]

    rename = {}
    for std, names in ALIASES.items():
        if std not in df.columns:
            for n in names:
                if n in df.columns:
                    rename[n] = std
                    break
    df = df.rename(columns=rename)

    if "title" not in df.columns:
        raise ValueError("Dataset harus punya kolom judul (title).")
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA
    df = df[COLUMNS].copy()

    for col in ("title", "author", "genre"):
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    df["isbn"] = df["isbn"].map(_clean_isbn)
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

    df = df.dropna(subset=["title"])
    df = df.drop_duplicates(subset=["title", "author", "isbn"]).reset_index(drop=True)

    # ID harus unik; kalau kosong/dobel, buat ulang
    if df["book_id"].isna().any() or df["book_id"].duplicated().any():
        df["book_id"] = [f"B{i + 1:04d}" for i in range(len(df))]
    df["book_id"] = df["book_id"].astype(str)
    return df


@st.cache_data(show_spinner=False)
def load_records() -> list[dict]:
    """Versi list-of-dict (None untuk nilai kosong) untuk algoritma searching/sorting."""
    records = []
    for row in load_books().to_dict("records"):
        records.append({k: (None if pd.isna(v) else v) for k, v in row.items()})
    return records
