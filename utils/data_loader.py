
"""Memuat dan membersihkan dataset buku Amazon Books."""

import re
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "books.csv"

CURRENCY = "$"

COLUMNS = [
    "book_id",
    "title",
    "author",
    "genre",
    "isbn",
    "price",
    "rating",
    "year",
    "reviews"
]

ALIASES = {
    "book_id": ["id", "bookid"],
    "title": ["book_title", "judul", "name"],
    "author": ["authors", "penulis", "writer"],
    "genre": ["genres", "category", "categories", "kategori"],
    "isbn": ["isbn13", "isbn_13", "isbn10"],
    "price": ["harga"],
    "rating": ["average_rating", "avg_rating", "user_rating", "rate"],
    "year": ["publication_year", "published_year"],
    "reviews": ["review", "number_of_reviews", "num_reviews"]
}


def _clean_isbn(value):
    """Membersihkan ISBN jika tersedia."""
    if pd.isna(value):
        return None

    s = str(value).strip()

    if s.endswith(".0"):
        s = s[:-2]

    s = "".join(
        ch for ch in s
        if ch.isdigit() or ch in "xX"
    ).upper()

    return s or None


def split_genres(value):
    """Memisahkan genre, misalnya 'Romance, Fiction' menjadi list."""
    if value is None or pd.isna(value):
        return []

    return [
        genre.strip()
        for genre in re.split(r"[,|;/]", str(value))
        if genre.strip()
    ]


@st.cache_data(show_spinner=False)
def load_books() -> pd.DataFrame:
    """Membaca, menormalisasi, dan membersihkan dataset buku."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH, dtype=str)

    # Normalisasi nama kolom:
    # User Rating -> user_rating
    # Name -> name
    df.columns = [
        re.sub(
            r"[^a-z0-9]+",
            "_",
            str(col).strip().lower()
        ).strip("_")
        for col in df.columns
    ]

    # Memetakan nama kolom dataset ke nama standar
    rename = {}

    for standard_name, alternatives in ALIASES.items():
        if standard_name not in df.columns:
            for alternative in alternatives:
                if alternative in df.columns:
                    rename[alternative] = standard_name
                    break

    df = df.rename(columns=rename)

    # Judul buku wajib tersedia
    if "title" not in df.columns:
        raise ValueError(
            "Dataset harus memiliki kolom judul buku (Name/title)."
        )

    # Membuat kolom yang belum tersedia sebagai nilai kosong
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    df = df[COLUMNS].copy()

    # Membersihkan kolom teks
    for col in ("title", "author", "genre"):
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    # Membersihkan ISBN jika tersedia
    df["isbn"] = df["isbn"].map(_clean_isbn)

    # Mengubah kolom numerik
    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    df["rating"] = pd.to_numeric(
        df["rating"],
        errors="coerce"
    )

    df["year"] = pd.to_numeric(
        df["year"],
        errors="coerce"
    )
    
    df["reviews"] = pd.to_numeric(
        df["reviews"].astype("string").str.replace(",", "", regex=False),
        errors="coerce"
    )

    # Menghapus pemisah ribuan pada Reviews
    df["reviews"] = (
        df["reviews"]
        .astype("string")
        .str.replace(",", "", regex=False)
        .str.strip()
    )

    df["reviews"] = pd.to_numeric(
        df["reviews"],
        errors="coerce"
    )

    # Menghapus baris tanpa judul
    df = df.dropna(subset=["title"])

    # Menghapus buku duplikat berdasarkan judul dan penulis
    df = df.drop_duplicates(
        subset=["title", "author", "isbn"]
    ).reset_index(drop=True)

    # Membuat ID unik jika belum tersedia atau terdapat duplikasi
    if (
        df["book_id"].isna().any()
        or df["book_id"].duplicated().any()
    ):
        df["book_id"] = [
            f"B{i + 1:04d}"
            for i in range(len(df))
        ]

    df["book_id"] = df["book_id"].astype(str)

    return df


@st.cache_data(show_spinner=False)
def load_records() -> list[dict]:
    """
    Mengubah DataFrame menjadi list of dictionaries.
    Nilai kosong dikonversi menjadi None agar mudah diproses
    oleh algoritma searching dan sorting.
    """

    records = []

    for row in load_books().to_dict("records"):
        clean_row = {}

        for key, value in row.items():
            if pd.isna(value):
                clean_row[key] = None
            else:
                clean_row[key] = value

        records.append(clean_row)

    return records
