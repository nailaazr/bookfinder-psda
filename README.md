# My Little Library

Katalog buku digital (Python + Streamlit). Tema pink rococo yang kalem.

## Menjalankan
```
pip install -r requirements.txt
streamlit run app.py
```

## Memakai dataset sendiri
1. Ganti `data/books.csv`. Kolom yang dipakai: `book_id, title, author, genre, isbn, price, rating`
   (nama alternatif seperti `authors`, `categories`, `average_rating` otomatis dikenali; kolom yang tidak ada dibiarkan kosong).
2. Sesuaikan `CURRENCY` di `utils/data_loader.py` kalau harga bukan rupiah.
3. File `books.csv` bawaan hanya contoh: rating dan harganya angka karangan.

## Cover & metadata (Google Books)
- Hasil pencarian disimpan di `data/book_metadata.json` (status found / not_found / error).
- Ambil semua sekaligus sebelum deploy: `python -m services.book_enrichment`, lalu commit file JSON-nya.
- Opsional: set env `GOOGLE_BOOKS_API_KEY` (atau secrets di Streamlit Cloud) untuk kuota lebih besar.

## Background lemari buku (opsional)
Taruh `assets/bookshelf_desktop.png` dan/atau `assets/bookshelf_mobile.png`. Kalau tidak ada,
rak digambar dengan CSS.
