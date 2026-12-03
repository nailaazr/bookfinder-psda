import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="BookFinder",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 5% 10%,
        rgba(190,211,244,0.55), transparent 30%),
        radial-gradient(circle at 95% 15%,
        rgba(225,202,238,0.55), transparent 30%),
        radial-gradient(circle at 50% 100%,
        rgba(206,226,228,0.45), transparent 35%),
        #F8F9FC;
    color: #29354D;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #29354D !important;
    font-weight: 650 !important;
}

p, label {
    color: #59657A;
}

div.stButton > button {
    border-radius: 30px;
    border: 1px solid rgba(255,255,255,0.8);
    background: rgba(255,255,255,0.68);
    color: #58647B;
    font-weight: 500;
    min-height: 42px;
    transition: all 0.2s ease;
}

div.stButton > button:hover {
    background: #E9E5F3;
    border-color: #D8CDEB;
    color: #514568;
}

div.stButton > button[kind="primary"] {
    background: #E8E0F0;
    color: #514568;
    border: 1px solid #D8CDEB;
}

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(255,255,255,0.9);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 4px 18px rgba(80,95,130,0.05);
}

[data-testid="stMetricLabel"] {
    color: #7A8497 !important;
    font-size: 13px;
}

[data-testid="stMetricValue"] {
    color: #29354D !important;
    font-weight: 700;
}

.stTextInput input,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 14px !important;
}

hr {
    border-color: rgba(130,145,170,0.16);
}

#MainMenu, footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. LOAD DATASET
# ==========================================

DATA_PATH = Path("data/amazon_books.csv")


@st.cache_data
def load_data():

    data = pd.read_csv(DATA_PATH)

    data.columns = data.columns.str.strip()

    numeric_columns = [
        "User Rating", "Reviews", "Price", "Year"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    for col in ["Name", "Author", "Genre"]:
        data[col] = data[col].astype("string").str.strip()

    return data


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Dataset tidak ditemukan. Pastikan file "
        "amazon_books.csv berada di folder data."
    )
    st.stop()

except Exception as error:
    st.error(f"Gagal membaca dataset: {error}")
    st.stop()


# ==========================================
# 4. HEADER
# ==========================================

col1, col2 = st.columns([5, 1])

with col1:
    st.markdown("""
    # 📚 BookFinder

    **Discover, explore, and analyze bestselling books.**

    Explore Amazon's Top 50 bestselling books from 2009 to 2019.
    """)

with col2:
    st.markdown(
        "<div style='text-align:right;font-size:35px;'>📖</div>",
        unsafe_allow_html=True
    )


# ==========================================
# 5. NAVIGATION
# ==========================================

pages = [
    ("Overview", "⌂"),
    ("Book Explorer", "⌕"),
    ("Recommendation", "✧"),
    ("Comparison", "▦"),
    ("About", "ⓘ")
]

if "current_page" not in st.session_state:
    st.session_state.current_page = "Overview"

nav_columns = st.columns(5)

for i, (page_name, icon) in enumerate(pages):

    with nav_columns[i]:

        is_active = (
            st.session_state.current_page == page_name
        )

        if st.button(
            f"{icon}  {page_name}",
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state.current_page = page_name
            st.rerun()

st.markdown("---")


# ==========================================
# 6. OVERVIEW FILTER FUNCTION
# ==========================================

def filter_data(data):

    filtered = data.copy()

    st.markdown("### Explore Your Data")

    with st.container(border=True):

        c1, c2, c3, c4 = st.columns(4)

        years = sorted(
            filtered["Year"].dropna().unique().tolist()
        )

        genres = sorted(
            filtered["Genre"].dropna().unique().tolist()
        )

        with c1:
            selected_years = st.multiselect(
                "Year",
                years,
                default=years,
                key="overview_year"
            )

        with c2:
            selected_genres = st.multiselect(
                "Genre",
                genres,
                default=genres,
                key="overview_genre"
            )

        with c3:
            min_rating = float(
                filtered["User Rating"].min()
            )

            max_rating = float(
                filtered["User Rating"].max()
            )

            selected_rating = st.slider(
                "User Rating",
                min_rating,
                max_rating,
                (min_rating, max_rating),
                step=0.1,
                key="overview_rating"
            )

        with c4:
            min_price = int(filtered["Price"].min())
            max_price = int(filtered["Price"].max())

            selected_price = st.slider(
                "Price ($)",
                min_price,
                max_price,
                (min_price, max_price),
                key="overview_price"
            )

    filtered = filtered[
        filtered["Year"].isin(selected_years)
        & filtered["Genre"].isin(selected_genres)
        & filtered["User Rating"].between(
            selected_rating[0],
            selected_rating[1]
        )
        & filtered["Price"].between(
            selected_price[0],
            selected_price[1]
        )
    ]

    return filtered


# ==========================================
# 7. OVERVIEW PAGE
# ==========================================

def show_overview():

    st.markdown("## Dashboard Overview")

    filtered = filter_data(df)

    if filtered.empty:
        st.warning("Tidak ada data yang sesuai filter.")
        return

    st.markdown("### Key Statistics")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Records", f"{len(filtered):,}")

    k2.metric(
        "Unique Titles",
        f"{filtered['Name'].nunique():,}"
    )

    k3.metric(
        "Unique Authors",
        f"{filtered['Author'].nunique():,}"
    )

    avg_rating = filtered["User Rating"].mean()

    k4.metric(
        "Average Rating",
        f"{avg_rating:.2f}" if pd.notna(avg_rating) else "-"
    )

    st.markdown("---")

    # Bestseller trends
    st.markdown("### Bestseller Trends")

    yearly = (
        filtered.groupby("Year")
        .agg(
            Total_Books=("Name", "size"),
            Average_Rating=("User Rating", "mean")
        )
        .reset_index()
        .sort_values("Year")
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.bar(
            yearly,
            x="Year",
            y="Total_Books",
            title="Book Records by Year",
            color_discrete_sequence=["#8FA8CB"]
        )

        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        fig = px.line(
            yearly,
            x="Year",
            y="Average_Rating",
            markers=True,
            title="Average Rating by Year",
            color_discrete_sequence=["#A68BBE"]
        )

        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A"
        )

        st.plotly_chart(fig, use_container_width=True)

    # Genre and rating
    st.markdown("### Genre & Rating Analysis")

    c1, c2 = st.columns(2)

    with c1:

        genre_data = (
            filtered["Genre"]
            .value_counts()
            .reset_index()
        )

        genre_data.columns = ["Genre", "Total"]

        fig = px.pie(
            genre_data,
            names="Genre",
            values="Total",
            hole=0.58,
            title="Genre Distribution",
            color_discrete_sequence=[
                "#9EB7D8", "#C9AED8"
            ]
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        fig = px.histogram(
            filtered,
            x="User Rating",
            nbins=10,
            title="Rating Distribution",
            color_discrete_sequence=["#A5C6C3"]
        )

        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A"
        )

        st.plotly_chart(fig, use_container_width=True)

    # Highlights
    st.markdown("### Bestseller Highlights")

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("#### Top 5 Authors")

        top_authors = (
            filtered.groupby("Author")
            .size()
            .reset_index(name="Appearances")
            .sort_values("Appearances", ascending=False)
            .head(5)
        )

        st.dataframe(
            top_authors,
            use_container_width=True,
            hide_index=True
        )

    with c2:

        st.markdown("#### Top 5 Highest Rated Books")

        top_books = (
            filtered[
                ["Name", "Author", "User Rating"]
            ]
            .sort_values(
                ["User Rating"],
                ascending=False
            )
            .drop_duplicates("Name")
            .head(5)
        )

        st.dataframe(
            top_books,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# 8. BOOK RECOMMENDATION PAGE
# ==========================================

def show_recommendation():

    st.markdown("## ✨ Book Recommendation")

    st.write(
        "Find books that match your reading preferences."
    )

    st.markdown(
        "Customize your preferences and discover "
        "books that suit your taste."
    )

    # Prepare data
    books = df.dropna(
        subset=[
            "Name",
            "Author",
            "Genre",
            "User Rating",
            "Price",
            "Reviews",
            "Year"
        ]
    ).copy()

    if books.empty:
        st.warning("No valid book data available.")
        return

    # Consolidate repeated title-author records
    books = (
        books.groupby(
            ["Name", "Author"],
            as_index=False
        )
        .agg({
            "Genre": "first",
            "User Rating": "mean",
            "Price": "mean",
            "Reviews": "max",
            "Year": "max"
        })
    )

    st.markdown("---")
    st.markdown("### Your Reading Preferences")

    with st.container(border=True):

        c1, c2 = st.columns(2)

        genres = ["All"] + sorted(
            books["Genre"].unique().tolist()
        )

        years = sorted(
            books["Year"].unique().tolist()
        )

        max_price = max(
            1, int(books["Price"].max())
        )

        max_reviews = max(
            1, int(books["Reviews"].max())
        )

        with c1:

            selected_genre = st.selectbox(
                "Preferred Genre",
                genres,
                key="rec_genre"
            )

            min_rating = st.slider(
                "Minimum Rating",
                min_value=0.0,
                max_value=5.0,
                value=4.0,
                step=0.1,
                key="rec_rating"
            )

            min_reviews = st.number_input(
                "Minimum Reviews",
                min_value=0,
                max_value=max_reviews,
                value=min(1000, max_reviews),
                step=500,
                key="rec_reviews"
            )

        with c2:

            max_budget = st.slider(
                "Maximum Budget ($)",
                min_value=0,
                max_value=max_price,
                value=max_price,
                key="rec_budget"
            )

            selected_years = st.slider(
                "Publication Year Range",
                min_value=int(min(years)),
                max_value=int(max(years)),
                value=(
                    int(min(years)),
                    int(max(years))
                ),
                key="rec_year"
            )

    # Apply preferences
    recommended = books.copy()

    if selected_genre != "All":
        recommended = recommended[
            recommended["Genre"] == selected_genre
        ]

    recommended = recommended[
        (recommended["User Rating"] >= min_rating)
        & (recommended["Price"] <= max_budget)
        & (recommended["Reviews"] >= min_reviews)
        & (recommended["Year"].between(
            selected_years[0],
            selected_years[1]
        ))
    ]

    # Rank results by rating and reviews
    recommended = recommended.sort_values(
        by=["User Rating", "Reviews"],
        ascending=[False, False]
    )

    # Result summary
    st.markdown("---")
    st.markdown("### Recommended Books")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Recommended Books",
        f"{len(recommended):,}"
    )

    c2.metric(
        "Selected Genre",
        selected_genre
    )

    c3.metric(
        "Minimum Rating",
        f"{min_rating:.1f} ⭐"
    )

    st.markdown("---")

    if recommended.empty:

        st.warning(
            "No books match your preferences. "
            "Try adjusting your filters."
        )

    else:

        st.write(
            f"Found **{len(recommended)} books** "
            "that match your preferences."
        )

        # Display book cards
        for start in range(0, len(recommended), 2):

            cols = st.columns(2)

            for i, col in enumerate(cols):

                index = start + i

                if index >= len(recommended):
                    break

                book = recommended.iloc[index]

                with col:

                    with st.container(border=True):

                        st.markdown(
                            f"### {book['Name']}"
                        )

                        st.caption(
                            f"by {book['Author']}"
                        )

                        st.markdown(
                            f"**{book['Genre']}**"
                        )

                        st.markdown(
                            f"⭐ **{book['User Rating']:.1f}**"
                            f"  ·  💵 **${book['Price']:.2f}**"
                        )

                        st.caption(
                            f"📝 {int(book['Reviews']):,} reviews"
                            f"  ·  📅 {int(book['Year'])}"
                        )

        # Download results
        st.markdown("---")

        csv = recommended.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download Recommendations",
            data=csv,
            file_name="book_recommendations.csv",
            mime="text/csv"
        )

    st.caption(
        "Recommendations are based on user-selected "
        "attributes, not book descriptions or AI."
    )


# ==========================================
# 9. OTHER PAGES
# ==========================================

def show_other_page(page_name):

    if page_name == "Book Explorer":

        st.markdown("## 🔎 Book Explorer")

        st.write(
            "Search, discover, and sort bestselling books."
        )

        st.info(
            "Searching dan sorting algorithms akan "
            "diimplementasikan pada halaman ini."
        )

    elif page_name == "Comparison":

        st.markdown("## 📊 Book Comparison")

        st.write(
            "Compare your favorite bestselling books."
        )

        st.info(
            "Fitur perbandingan buku akan dikembangkan "
            "pada tahap berikutnya."
        )

    elif page_name == "About":

        st.markdown("## About BookFinder")

        st.write("""
        BookFinder is a book exploration application
        based on Amazon Top 50 Bestselling Books
        from 2009 to 2019.

        **Project Features**
        - Data exploration
        - Searching algorithms
        - Sorting algorithms
        - Book recommendation
        - Interactive visualization
        """)


# ==========================================
# 10. PAGE ROUTING
# ==========================================

current_page = st.session_state.current_page

if current_page == "Overview":

    show_overview()

elif current_page == "Recommendation":

    show_recommendation()

else:

    show_other_page(current_page)


# ==========================================
# 11. FOOTER
# ==========================================

st.markdown("---")

st.markdown("""
<div style="
    text-align:center;
    color:#8993A5;
    font-size:12px;
    padding:10px;
">
    BookFinder · Amazon Bestseller Book Explorer
    <br>
    Data Structures and Algorithms Project
</div>
""", unsafe_allow_html=True)
