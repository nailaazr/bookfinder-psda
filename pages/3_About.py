import streamlit as st

from utils.components import page_header

st.markdown(page_header("About", "A small catalog for finding your next favorite book"), unsafe_allow_html=True)

st.markdown(
    """
**My Little Library** is a read-only digital book catalog. Browse the dashboard on Home,
search and filter the collection in Library, and open any book to see its details.

**Where the information comes from**

- Title, author, genre, ISBN, price and rating come from the project dataset.
- Cover, publisher, publication year and description come from the Google Books API when available.
- When a cover can't be found, the book keeps its details and shows a *Cover Not Available* placeholder.

Books with a missing price or rating are never treated as zero: they stay visible until a price or
rating filter is switched on, and they always sort last.
"""
)
