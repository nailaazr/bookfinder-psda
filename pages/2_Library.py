import math

import streamlit as st

from algorithms.searching import search_books
from algorithms.sorting import multi_level_sort
from services.book_enrichment import get_many, get_metadata
from utils.components import (NA, book_card_html, clean_description, cover_div, esc,
                              fmt_price, fmt_rating, page_header)
from utils.data_loader import load_records, split_genres
from utils.filters import apply_filters
from utils.theme import bookshelf_css

PAGE_SIZE = 12
SORT_FIELDS = {"Rating": "rating", "Price": "price", "Title": "title", "Author": "author"}
RATING_STEPS = {"All ratings": None, "3.0 stars and above": 3.0, "4.0 stars and above": 4.0, "4.5 stars and above": 4.5}

# Widget yang tidak ditampilkan (mis. saat di halaman detail) biasanya kehilangan nilainya.
# Menyalin ulang nilainya menjaga filter tetap utuh waktu user kembali ke Library.
for _key in [k for k in st.session_state if k.startswith("f_")]:
    st.session_state[_key] = st.session_state[_key]

# Dari tombol "View details" di Home
if "open_book" in st.session_state:
    st.query_params["book"] = st.session_state.pop("open_book")


def open_book(book_id):
    st.query_params["book"] = book_id


def close_book():
    if "book" in st.query_params:
        del st.query_params["book"]


def reset_filters():
    for k in [k for k in st.session_state if k.startswith("f_")]:
        del st.session_state[k]
    st.session_state["page"] = 1


def add_level():
    st.session_state["f_levels"] = min(4, st.session_state.get("f_levels", 1) + 1)


def remove_level():
    n = st.session_state.get("f_levels", 1)
    if n > 1:
        for prefix in ("f_sf", "f_sd"):
            st.session_state.pop(f"{prefix}{n - 1}", None)
        st.session_state["f_levels"] = n - 1


def show_details(book):
    st.button("← Back to Library", on_click=close_book)
    meta = get_metadata(book)

    left, right = st.columns([1, 2], gap="large")
    with left:
        st.markdown(cover_div(meta.get("cover_url"), book["title"], "cover cover-lg"), unsafe_allow_html=True)
    with right:
        facts = [
            ("Genre", book.get("genre") or NA),
            ("Publisher", meta.get("publisher") or NA),
            ("Year", meta.get("publication_year") or NA),
            ("ISBN", book.get("isbn") or NA),
            ("Price", fmt_price(book.get("price"))),
        ]
        dl = "".join(f"<dt>{k}</dt><dd>{esc(v)}</dd>" for k, v in facts)
        about = clean_description(meta.get("description")) or NA
        rating = "No rating" if book.get("rating") is None else "★ " + fmt_rating(book["rating"])
        st.markdown(
            f'<h1 class="d-title">{esc(book["title"])}</h1>'
            f'<div class="d-by">by {esc(book.get("author") or "Unknown author")}</div>'
            f'<div class="rating-badge">{rating}</div>'
            f'<dl class="facts">{dl}</dl>'
            f'<h3>About this book</h3><p class="d-about">{about}</p>',
            unsafe_allow_html=True,
        )
        if meta.get("status") == "error":
            st.caption("Extra details couldn't be loaded right now. Showing dataset information only.")


records = load_records()
by_id = {b["book_id"]: b for b in records}

selected = st.query_params.get("book")
if selected:
    if selected in by_id:
        show_details(by_id[selected])
        st.stop()
    close_book()

# ---------- Sidebar: Filter & Sort ----------
genre_options = sorted({g for b in records for g in split_genres(b["genre"])})
author_options = sorted({b["author"] for b in records if b["author"]})
prices = [b["price"] for b in records if b["price"] is not None]

with st.sidebar:
    st.markdown("## Filter & Sort")
    genres = st.multiselect("Genre", genre_options, key="f_genres", placeholder="All genres")
    rating_label = st.selectbox("Minimum rating", list(RATING_STEPS), key="f_rating")
    min_rating = RATING_STEPS[rating_label]

    price_range = None
    if prices and max(prices) > min(prices):
        lo, hi = float(min(prices)), float(max(prices))
        step = 10 ** (math.floor(math.log10(hi - lo)) - 1)
        chosen = st.slider("Price", lo, hi, (lo, hi), step=step, key="f_price",
                           format="%.0f" if hi >= 1000 else "%.2f")
        if chosen != (lo, hi):
            price_range = chosen

    authors = st.multiselect("Author", author_options, key="f_authors", placeholder="All authors")

    st.markdown("#### Sort")
    n_levels = st.session_state.setdefault("f_levels", 1)
    levels = []
    for i in range(n_levels):
        c1, c2 = st.columns(2)
        field = c1.selectbox("Sort by" if i == 0 else "Then by", list(SORT_FIELDS),
                             index=min(i, len(SORT_FIELDS) - 1), key=f"f_sf{i}")
        order = c2.selectbox("Order", ["Descending", "Ascending"], index=0 if i == 0 else 1, key=f"f_sd{i}")
        levels.append((SORT_FIELDS[field], order == "Descending"))
    b1, b2 = st.columns(2)
    b1.button("+ Add level", on_click=add_level, disabled=n_levels >= 4, width="stretch")
    b2.button("Remove level", on_click=remove_level, disabled=n_levels <= 1, width="stretch")
    st.button("Reset filters", on_click=reset_filters, width="stretch")

# ---------- Halaman utama ----------
st.markdown(bookshelf_css(), unsafe_allow_html=True)
st.markdown(page_header("The Library", "Explore our collection of books"), unsafe_allow_html=True)

query = st.text_input("Search", key="f_query", placeholder="Search title, author, ISBN...",
                      label_visibility="collapsed")

results = search_books(records, query)
results = apply_filters(results, genres, authors, min_rating, price_range)
results = multi_level_sort(results, levels)

# Kembali ke halaman 1 kalau filter/sort/search berubah
signature = repr((query, genres, authors, min_rating, price_range, levels))
if st.session_state.get("_sig") != signature:
    st.session_state["_sig"] = signature
    st.session_state["page"] = 1

total = len(results)
pages = max(1, math.ceil(total / PAGE_SIZE))
page = min(st.session_state.get("page", 1), pages)
st.session_state["page"] = page

st.markdown(f'<div class="result-count">{total:,} books found</div>', unsafe_allow_html=True)

chips = [f'<span class="chip">{esc(g)}</span>' for g in genres]
chips += [f'<span class="chip">{esc(a)}</span>' for a in authors]
if min_rating:
    chips.append(f'<span class="chip">{min_rating:.1f}+ stars</span>')
if price_range:
    chips.append(f'<span class="chip">{fmt_price(price_range[0])} to {fmt_price(price_range[1])}</span>')
if chips:
    st.markdown("".join(chips), unsafe_allow_html=True)

if total == 0:
    st.markdown("No books match your search and filters. Remove a filter or use **Reset filters** to see the full collection.")
    st.stop()

visible = results[(page - 1) * PAGE_SIZE: page * PAGE_SIZE]
with st.spinner("Fetching covers..."):
    metas = get_many(visible)

with st.container(key="shelf"):
    for start in range(0, len(visible), 4):
        for col, book in zip(st.columns(4), visible[start:start + 4]):
            with col:
                st.markdown(book_card_html(book, metas[book["book_id"]]), unsafe_allow_html=True)
                st.button("Details", key=f"open_{book['book_id']}", on_click=open_book,
                          args=(book["book_id"],), width="stretch")
        st.markdown('<div class="plank"></div>', unsafe_allow_html=True)

if pages > 1:
    prev_col, mid_col, next_col = st.columns([1, 2, 1])
    if prev_col.button("← Previous", disabled=page <= 1, width="stretch"):
        st.session_state["page"] = page - 1
        st.rerun()
    mid_col.markdown(f"<div style='text-align:center;padding-top:.4rem'>Page {page} of {pages}</div>",
                     unsafe_allow_html=True)
    if next_col.button("Next →", disabled=page >= pages, width="stretch"):
        st.session_state["page"] = page + 1
        st.rerun()
