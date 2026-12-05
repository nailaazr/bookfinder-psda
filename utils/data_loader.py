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
    "reviews",
    "year"
]

# Pemetaan nama kolom
ALIASES = {
    "book_id": ["id", "bookid"],
    "title": ["name", "book_title", "judul"],
    "author": ["authors", "penulis", "writer"],
    "genre": ["genres", "category", "categories", "kategori"],
    "isbn": ["isbn13", "isbn_13", "isbn10"],
    "price": ["harga"],
    "rating": [
        "user_rating",
        "average_rating",
        "avg_rating",
        "rate"
    ],
    "reviews": [
        "review",
        "num_reviews",
        "number_of_reviews"
    ],
    "year": [
        "publication_year",
        "bestseller_year",
        "tahun"
    ]
}


def clean_isbn(value):
    if pd.isna(value):
        return None

    s = str(value).strip()

    if s.endswith(".0"):
        s = s[:-2]

    s = "".join(
        ch for ch in s
        if ch.isdigit() or ch in "xX"
    )

    return s.upper() or None


def split_genres(value):
    """Memisahkan genre menjadi list."""

    if pd.isna(value):
        return []

    return [
        g.strip()
        for g in re.split(r"[,|;/]", str(value))
        if g.strip()
    ]


@st.cache_data(show_spinner=False)
def load_books() -> pd.DataFrame:

    # Periksa keberadaan dataset
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATA_PATH}"
        )

    # Baca CSV
    df = pd.read_csv(DATA_PATH, dtype=str)

    # Standarisasi nama kolom
    df.columns = [
        re.sub(
            r"[^a-z0-9]+",
            "_",
            str(col).strip().lower()
        ).strip("_")
        for col in df.columns
    ]

    # Petakan nama kolom alternatif
    rename = {}

    for standard, alternatives in ALIASES.items():

        if standard not in df.columns:

            for name in alternatives:

                if name in df.columns:
                    rename[name] = standard
                    break

    df = df.rename(columns=rename)

    # Pastikan kolom judul tersedia
    if "title" not in df.columns:
        raise ValueError(
            "Dataset harus memiliki kolom Name atau Title."
        )

    # Tambahkan kolom yang tidak tersedia
    for col in COLUMNS:

        if col not in df.columns:
            df[col] = pd.NA

    # Pilih kolom yang digunakan
    df = df[COLUMNS].copy()

    # Bersihkan teks
    for col in ["title", "author", "genre"]:

        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    # Bersihkan ISBN
    df["isbn"] = df["isbn"].map(clean_isbn)

    # Konversi kolom numerik
    for col in ["price", "rating", "reviews", "year"]:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Hilangkan baris tanpa judul
    df = df.dropna(subset=["title"])

    # Penanganan duplikasi buku

    # Jika tahun tersedia, prioritaskan catatan terbaru
    df = df.sort_values(
        "year",
        ascending=True,
        na_position="first",
        kind="stable"
    )

    # Jika ISBN tersedia, gunakan ISBN sebagai identitas.
    # Jika tidak, gunakan kombinasi judul dan penulis.
    if df["isbn"].notna().any():

        fallback_key = (
            df["title"].str.casefold()
            + "|"
            + df["author"].fillna("").str.casefold()
        )

        df["_dedup_key"] = df["isbn"].fillna(
            fallback_key
        )

    else:

        df["_dedup_key"] = (
            df["title"].str.casefold()
            + "|"
            + df["author"].fillna("").str.casefold()
        )

    # Ambil catatan terbaru untuk setiap buku
    df = df.drop_duplicates(
        subset="_dedup_key",
        keep="last"
    )

    df = df.drop(columns=["_dedup_key"])

    # membuat id buku

    if (
        df["book_id"].isna().any()
        or df["book_id"].duplicated().any()
    ):

        df["book_id"] = [
            f"B{i + 1:04d}"
            for i in range(len(df))
        ]

    df["book_id"] = df["book_id"].astype(str)

    # Konversi tahun dan jumlah ulasan ke integer nullable
    df["year"] = df["year"].round().astype("Int64")
    df["reviews"] = df["reviews"].round().astype("Int64")

    # Reset index
    df = df.reset_index(drop=True)

    return df


# Format data untuk algoritma

@st.cache_data(show_spinner=False)
def load_records() -> list[dict]:

    records = []

    for row in load_books().to_dict("records"):

        records.append({
            key: None if pd.isna(value) else value
            for key, value in row.items()
        })

    return records
