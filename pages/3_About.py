import streamlit as st

from utils.components import page_header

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

    **Book Finder** is a digital book catalog that presents information about
    bestselling books on Amazon from **2009 to 2019**.

    This website allows users to explore and discover books through a simple
    and interactive interface. Each book is presented with information
    available in the dataset, including:

    - **Title** – The title of the book.
    - **Author** – The person who wrote the book.
    - **Year** – The year the book appeared in the dataset.
    - **Reviews** – The number of customer reviews.
    - **Rating** – The average customer rating.

    ## What You Can Do Here

    **1. Home**

    Get an overview of the book collection through summary statistics,
    visualizations, and a selection of top-rated books.

    **2. Library**

    Browse the book collection, search for specific titles or authors,
    and explore books using the available filters and sorting features.

    **3. Book Details**

    Select a book to view its information, including its title, author,
    publication year, number of reviews, and rating.

    ## Our Data

    All book information displayed on this website is based on the
    project's dataset, covering the period from **2009 to 2019**.

    Book Finder is designed as a **read-only catalog**, so users can explore
    the collection without creating an account or modifying the data.
    """
)
