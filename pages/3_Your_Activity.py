import streamlit as st

from algorithms.activity import clear_activity
from services.book_enrichment import get_many
from utils.components import book_card_html, page_header
from utils.data_loader import load_records
from utils.theme import bookshelf_css

st.session_state["_active_page"] = "activity"

# =========================================
# LOAD DATA & SESSION STATE
# =========================================

records = load_records()

if "recent_searches" not in st.session_state:
    st.session_state["recent_searches"] = []

if "recently_viewed" not in st.session_state:
    st.session_state["recently_viewed"] = []


by_id = {
    str(book["book_id"]): book
    for book in records
}


# =========================================
# NAVIGATION
# =========================================

def search_again(query):
    st.session_state["f_query"] = query
    st.session_state["f_search_query"] = query
    st.session_state["f_autocomplete_selected"] = True
    st.session_state["page"] = 1

    st.switch_page("pages/2_Library.py")


def open_activity_book(book_id):
    st.session_state["detail_origin"] = "activity"
    st.query_params["book"] = str(book_id)

    st.switch_page("pages/2_Library.py")


# =========================================
# PAGE DESIGN
# =========================================

st.markdown(
    bookshelf_css(),
    unsafe_allow_html=True
)

st.markdown(
    page_header(
        "Your Activity",
        "Keep track of your recent searches and discoveries"
    ),
    unsafe_allow_html=True
)


# =========================================
# ACTIVITY SUMMARY
# =========================================

search_count = len(st.session_state["recent_searches"])
view_count = len(st.session_state["recently_viewed"])

col1, col2 = st.columns(2)

with col1:
    st.metric("Recent Searches", search_count)

with col2:
    st.metric("Recently Viewed", view_count)


st.markdown("---")


# =========================================
# RECENT SEARCHES
# =========================================

st.markdown("### Recent Searches")
st.caption("Your latest search queries.")

searches = st.session_state["recent_searches"]

if searches:

    for i, item in enumerate(searches):
        col1, col2 = st.columns([5, 1])

        with col1:
            st.write(f"🔎 {item['query']}")

        with col2:
            st.button(
                "Search",
                key=f"repeat_search_{i}",
                on_click=search_again,
                args=(item["query"],),
                width="stretch"
            )

else:
    st.info("No recent searches yet. Start exploring the Library!")


st.markdown("---")


# =========================================
# RECENTLY VIEWED
# =========================================

st.markdown("### Recently Viewed")
st.caption("Books you have opened recently.")

viewed = st.session_state["recently_viewed"]

viewed_books = [
    by_id[str(item["book_id"])]
    for item in viewed
    if str(item["book_id"]) in by_id
]

if viewed_books:

    metas = get_many(viewed_books)

    for start in range(0, len(viewed_books), 4):
        row_books = viewed_books[start:start + 4]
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
                    key=f"activity_{book['book_id']}",
                    on_click=open_activity_book,
                    args=(book["book_id"],),
                    width="stretch"
                )

else:
    st.info("No recently viewed books yet. Open a book to see it here!")


# =========================================
# CLEAR HISTORY
# =========================================

st.markdown("---")

if searches or viewed:

    if st.button(
        "Clear All History",
        width="stretch"
    ):
        clear_activity(st.session_state["recent_searches"])
        clear_activity(st.session_state["recently_viewed"])

        st.rerun()
