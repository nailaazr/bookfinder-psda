import streamlit as st

from utils.components import page_header

st.session_state["_active_page"] = "about"

st.markdown(
    page_header(
        "About Book Finder",
        "Your little space to explore bestselling books"
    ),
    unsafe_allow_html=True,
)

st.markdown(
    """
    ## Welcome to Book Finder!

    **Book Finder** is a digital book catalog featuring bestselling books
    on Amazon from **2009 to 2019**.

    This website provides an interactive way to explore the collection
    and discover books based on the information available in the dataset.

    Each book contains the following information:

    - **Title** – The title of the book.
    - **Author** – The person who wrote the book.
    - **Genre** – The category or type of the book.
    - **Year** – The year the book appeared in the dataset.
    - **Reviews** – The number of customer reviews.
    - **Rating** – The average customer rating.
    - **Price** – The listed price of the book.

    ## Explore the Features

    **1. Home**

    Get an overview of the book collection through summary statistics,
    data visualizations, and a selection of top-rated books.

    **2. Library**

    Explore the complete book collection, search for specific titles
    or authors, apply filters, and sort books based on available criteria.

    **3. Book Details**

    Select a book to see its detailed information, including its title,
    author, genre, year, number of reviews, rating, and price.

    ## About the Dataset

    The catalog is based on an Amazon bestselling books dataset covering
    the period from **2009 to 2019**.

    Book Finder is designed as a **read-only digital catalog**.
    Users can browse, search, filter, and explore the collection
    without modifying the original dataset.


    **Author:**
    1. Hilmiya Nailatul Izzah - 5052251007
    2. Jovani Ramadhania Kanedi - 5052251009
    3. Hanun Naila Zahra - 5052251021
    4. Nabilah Nurusshoffa Maryam - 5052251022

    Data Science
    
    Institut Teknologi Sepuluh Nopember
    """
)
