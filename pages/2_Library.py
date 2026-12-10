import math
import streamlit as st

from algorithms.searching import search_books
from algorithms.sorting import multi_level_sort
from algorithms.related_books import find_related_books
from algorithms.autocomplete import (
    build_autocomplete_trie,
    get_autocomplete_suggestions,
)
from algorithms.activity import (
    add_search_history,
    add_view_history,
)
from services.book_enrichment import get_many, get_metadata
from utils.components import (
    NA,
    book_card_html,
    cover_div,
    esc,
    fmt_price,
    fmt_rating,
    page_header,
)
from utils.data_loader import load_records, split_genres
from utils.filters import apply_filters
from utils.theme import bookshelf_css


PAGE_SIZE = 12

SORT_FIELDS = {
    "Rating": "rating",
    "Price": "price",
    "Title": "title",
    "Author": "author",
}

RATING_STEPS = {
    "All ratings": None,
    "3.0 stars and above": 3.0,
    "4.0 stars and above": 4.0,
    "4.5 stars and above": 4.5,
}


# =========================================
# PAGE ENTRY & SEARCH RESET
# =========================================

previous_page = st.session_state.get("_active_page")

# Reset pencarian jika masuk Library dari halaman lain
if previous_page not in (None, "library"):
    st.session_state["f_query"] = ""
    st.session_state["f_search_query"] = ""
    st.session_state["f_autocomplete_selected"] = False
    st.session_state["page"] = 1

st.session_state["_active_page"] = "library"


# =====================================================
# SESSION STATE & NAVIGATION
# =====================================================

# Mempertahankan filter saat pengguna kembali dari halaman detail
for _key in [k for k in st.session_state if k.startswith("f_")]:
    st.session_state[_key] = st.session_state[_key]


# Membuka buku dari halaman Home
if "open_book" in st.session_state:
    st.query_params["book"] = st.session_state.pop("open_book")


def open_book(book_id):
    st.session_state["detail_origin"] = "library"  # dibuka dari daftar Library
    st.query_params["book"] = book_id


def close_book():
    if "book" in st.query_params:
        del st.query_params["book"]

    st.session_state["_activity_last_viewed_id"] = None


def reset_filters():
    for key in [k for k in st.session_state if k.startswith("f_")]:
        del st.session_state[key]

    st.session_state["page"] = 1


def add_level():
    st.session_state["f_levels"] = min(
        4,
        st.session_state.get("f_levels", 1) + 1
    )


def remove_level():
    n = st.session_state.get("f_levels", 1)

    if n > 1:
        for prefix in ("f_sf", "f_sd"):
            st.session_state.pop(f"{prefix}{n - 1}", None)

        st.session_state["f_levels"] = n - 1


def select_autocomplete(value):
    st.session_state["f_query"] = value
    st.session_state["f_search_query"] = value
    st.session_state["f_autocomplete_selected"] = True
    st.session_state["page"] = 1

    add_search_history(
        st.session_state["recent_searches"],
        value
    )


def clear_autocomplete_selection():
    st.session_state["f_autocomplete_selected"] = False


def submit_search():
    query = st.session_state.get("f_query", "").strip()

    st.session_state["f_search_query"] = query
    st.session_state["f_autocomplete_selected"] = True
    st.session_state["page"] = 1

    add_search_history(
        st.session_state["recent_searches"],
        query
    )


# =====================================================
# BOOK DETAILS
# =====================================================


def show_details(book):
    """Menampilkan detail buku dan rekomendasi buku terkait."""

    # Tombol Back
    came_from_home = st.session_state.get("detail_origin") == "home"
    came_from_activity = st.session_state.get("detail_origin") == "activity"
    
    if came_from_home:
        back_label = "← Back to Home"
    elif came_from_activity:
        back_label = "← Back to Your Activity"
    else:
        back_label = "← Back to Library"

    if st.button(back_label):
        close_book()

        if came_from_home:
            st.session_state["detail_origin"] = "library"
            st.switch_page("pages/1_Home.py")

        elif came_from_activity:
            st.switch_page("pages/3_Your_Activity.py")

        else:
            st.rerun()

    # Google Books API hanya digunakan untuk mengambil cover
    meta = get_metadata(book)

    left, right = st.columns([1, 2], gap="large")

    with left:
        st.markdown(
            cover_div(
                meta.get("cover_url"),
                book["title"],
                "cover cover-lg"
            ),
            unsafe_allow_html=True
        )

    with right:
        # Informasi dari dataset
        facts = [
            ("Genre", book.get("genre")),
            ("Year", book.get("year")),
            ("Reviews", book.get("reviews")),
            ("Price", fmt_price(book.get("price"))),
        ]

        details_html = ""

        for label, value in facts:
            if value is None:
                display_value = NA

            elif label == "Year":
                display_value = str(int(value))

            elif label == "Reviews":
                display_value = f"{int(value):,}"

            else:
                display_value = str(value)

            details_html += (
                f"<dt>{esc(label)}</dt>"
                f"<dd>{esc(display_value)}</dd>"
            )

        author = book.get("author") or NA

        if book.get("rating") is None:
            rating = "Not Available"
        else:
            rating = "★ " + fmt_rating(book["rating"])

        st.markdown(
            f'<h1 class="d-title">{esc(book["title"])}</h1>'
            f'<div class="d-by">by {esc(author)}</div>'
            f'<div class="rating-badge">{esc(rating)}</div>'
            f'<dl class="facts">{details_html}</dl>',
            unsafe_allow_html=True,
        )

    # =========================================
    # RELATED BOOKS
    # =========================================

    st.markdown("---")
    st.markdown("### You Might Also Like")
    st.caption(
        "Discover books with similar characteristics "
        "based on genre, author, rating, and price."
    )

    related_results = find_related_books(
        books=records,
        selected_title=book["title"],
        selected_author=book["author"],
        limit=8,
        threshold=0.50
    )

    if related_results:

        related_records = [
            item["book"]
            for item in related_results
        ]

        related_metas = get_many(related_records)

        for start in range(0, len(related_results), 4):
            row_results = related_results[start:start + 4]
            columns = st.columns(4)

            for col, item in zip(columns, row_results):
                related_book = item["book"]

                with col:
                    st.markdown(
                        book_card_html(
                            related_book,
                            related_metas[related_book["book_id"]]
                        ),
                        unsafe_allow_html=True
                    )

                    st.button(
                        "Details",
                        key=f"related_{book['book_id']}_{related_book['book_id']}",
                        on_click=open_book,
                        args=(related_book["book_id"],),
                        width="stretch"
                    )

    else:
        st.info(
            "No related books found. "
            "Try exploring other books in the Library."
        )

@st.cache_resource
def get_autocomplete_index(records):
    return build_autocomplete_trie(records)

# =====================================================
# LOAD DATA
# =====================================================

records = load_records()

if "recent_searches" not in st.session_state:
    st.session_state["recent_searches"] = []

if "recently_viewed" not in st.session_state:
    st.session_state["recently_viewed"] = []

if "_activity_last_viewed_id" not in st.session_state:
    st.session_state["_activity_last_viewed_id"] = None

by_id = {
    book["book_id"]: book
    for book in records
}

autocomplete_trie = get_autocomplete_index(records)

if "f_search_query" not in st.session_state:
    st.session_state["f_search_query"] = ""

if "f_autocomplete_selected" not in st.session_state:
    st.session_state["f_autocomplete_selected"] = False


# =====================================================
# CHECK SELECTED BOOK
# =====================================================

selected = st.query_params.get("book")

if selected:
    if selected in by_id:

        # Catat hanya saat membuka buku yang berbeda
        if st.session_state["_activity_last_viewed_id"] != selected:
            add_view_history(
                st.session_state["recently_viewed"],
                by_id[selected]
            )

            st.session_state["_activity_last_viewed_id"] = selected

        show_details(by_id[selected])
        st.stop()

    close_book()


# =====================================================
# SIDEBAR: FILTER & SORT
# =====================================================

genre_options = sorted({
    genre
    for book in records
    for genre in split_genres(book["genre"])
})

author_options = sorted({
    book["author"]
    for book in records
    if book["author"]
})

prices = [
    book["price"]
    for book in records
    if book["price"] is not None
]


with st.sidebar:
    st.markdown("## Filter & Sort")

    # Genre filter
    genres = st.multiselect(
        "Genre",
        genre_options,
        key="f_genres",
        placeholder="All genres"
    )

    # Rating filter
    rating_label = st.selectbox(
        "Minimum rating",
        list(RATING_STEPS),
        key="f_rating"
    )

    min_rating = RATING_STEPS[rating_label]

    # Price filter
    price_range = None

    if prices and max(prices) > min(prices):

        lo = float(min(prices))
        hi = float(max(prices))

        step = 10 ** (
            math.floor(math.log10(hi - lo)) - 1
        )

        chosen = st.slider(
            "Price",
            lo,
            hi,
            (lo, hi),
            step=step,
            key="f_price",
            format="%.0f" if hi >= 1000 else "%.2f"
        )

        if chosen != (lo, hi):
            price_range = chosen

    # Author filter
    authors = st.multiselect(
        "Author",
        author_options,
        key="f_authors",
        placeholder="All authors"
    )

    # Multi-level sorting
    st.markdown("#### Sort")

    n_levels = st.session_state.setdefault(
        "f_levels",
        1
    )

    levels = []

    for i in range(n_levels):
        c1, c2 = st.columns(2)

        field = c1.selectbox(
            "Sort by" if i == 0 else "Then by",
            list(SORT_FIELDS),
            index=min(i, len(SORT_FIELDS) - 1),
            key=f"f_sf{i}"
        )

        order = c2.selectbox(
            "Order",
            ["Descending", "Ascending"],
            index=0 if i == 0 else 1,
            key=f"f_sd{i}"
        )

        levels.append(
            (
                SORT_FIELDS[field],
                order == "Descending"
            )
        )

    b1, b2 = st.columns(2)

    b1.button(
        "+ Add level",
        on_click=add_level,
        disabled=n_levels >= 4,
        width="stretch"
    )

    b2.button(
        "Remove level",
        on_click=remove_level,
        disabled=n_levels <= 1,
        width="stretch"
    )

    st.button(
        "Reset filters",
        on_click=reset_filters,
        width="stretch"
    )


# =====================================================
# MAIN LIBRARY PAGE
# =====================================================

st.markdown(
    bookshelf_css(),
    unsafe_allow_html=True
)

st.markdown(
    page_header(
        "The Library",
        "Explore our collection of books"
    ),
    unsafe_allow_html=True
)


# =====================================================
# SEARCH WITH LIVE AUTOCOMPLETE
# =====================================================

search_col, button_col = st.columns([5, 1])

with search_col:
    query = st.text_input(
        "Search",
        key="f_query",
        placeholder="Search title, author...",
        label_visibility="collapsed",
        live="250ms",
        on_change=clear_autocomplete_selection
    )

with button_col:
    st.button(
        "Search",
        on_click=submit_search,
        width="stretch"
    )


# AUTOCOMPLETE DROPDOWN

if query.strip() and not st.session_state["f_autocomplete_selected"]:

    suggestions = get_autocomplete_suggestions(
        autocomplete_trie,
        query,
        limit=6
    )

    if suggestions:
        with st.container(border=True):

            st.caption("SUGGESTED BOOKS")

            for i, suggestion in enumerate(suggestions):

                if suggestion["field"] == "Title":
                    label = (
                        f"📖 {suggestion['title']} "
                        f"— by {suggestion['author']}"
                    )
                else:
                    label = f"✍️ {suggestion['author']}"

                st.button(
                    label,
                    key=f"autocomplete_{i}_{suggestion['key']}",
                    on_click=select_autocomplete,
                    args=(suggestion["value"],),
                    width="stretch"
                )


# =====================================================
# SEARCH, FILTER & SORT
# =====================================================

results = search_books(
    records,
    st.session_state["f_search_query"]
)

results = apply_filters(
    results,
    genres,
    authors,
    min_rating,
    price_range
)

results = multi_level_sort(
    results,
    levels
)


# =====================================================
# PAGINATION
# =====================================================

signature = repr((
    query,
    genres,
    authors,
    min_rating,
    price_range,
    levels
))

if st.session_state.get("_sig") != signature:

    st.session_state["_sig"] = signature
    st.session_state["page"] = 1


total = len(results)

pages = max(
    1,
    math.ceil(total / PAGE_SIZE)
)

page = min(
    st.session_state.get("page", 1),
    pages
)

st.session_state["page"] = page


# Result count
st.markdown(
    f'<div class="result-count">{total:,} books found</div>',
    unsafe_allow_html=True
)


# Active filter chips
chips = [
    f'<span class="chip">{esc(genre)}</span>'
    for genre in genres
]

chips += [
    f'<span class="chip">{esc(author)}</span>'
    for author in authors
]

if min_rating:
    chips.append(
        f'<span class="chip">{min_rating:.1f}+ stars</span>'
    )

if price_range:
    chips.append(
        f'<span class="chip">'
        f'{fmt_price(price_range[0])} to '
        f'{fmt_price(price_range[1])}'
        f'</span>'
    )

if chips:
    st.markdown(
        "".join(chips),
        unsafe_allow_html=True
    )


# No results
if total == 0:

    st.markdown(
        "No books match your search and filters. "
        "Remove a filter or use **Reset filters** "
        "to see the full collection."
    )

    st.stop()


# =====================================================
# DISPLAY BOOKS
# =====================================================

visible = results[
    (page - 1) * PAGE_SIZE:
    page * PAGE_SIZE
]


with st.spinner("Fetching covers..."):

    metas = get_many(visible)


with st.container(key="shelf"):
    for start in range(0, len(visible), 4):
        row_books = visible[start:start + 4]
        columns = st.columns(4)

        for col, book in zip(columns, row_books):
            with col:
                st.markdown(
                    book_card_html(
                        book,
                        metas[book["book_id"]]
                    ),
                    unsafe_allow_html=True
                )

                st.button(
                    "Details",
                    key=f"open_{book['book_id']}",
                    on_click=open_book,
                    args=(book["book_id"],),
                    width="stretch"
                )

        st.markdown(
            '<div class="plank"></div>',
            unsafe_allow_html=True
        )


# =====================================================
# PAGE NAVIGATION
# =====================================================

if pages > 1:
    prev_col, mid_col, next_col = st.columns(
        [1, 2, 1]
    )

    if prev_col.button(
        "← Previous",
        disabled=page <= 1,
        width="stretch"
    ):

        st.session_state["page"] = page - 1
        st.rerun()

    mid_col.markdown(
        f"<div style='text-align:center;padding-top:.4rem'>"
        f"Page {page} of {pages}"
        f"</div>",
        unsafe_allow_html=True
    )

    if next_col.button(
        "Next →",
        disabled=page >= pages,
        width="stretch"
    ):

        st.session_state["page"] = page + 1
        st.rerun()
