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

/* Main background */
.stApp {
    background:
        radial-gradient(circle at 5% 10%,
        rgba(190, 211, 244, 0.55), transparent 30%),
        radial-gradient(circle at 95% 15%,
        rgba(225, 202, 238, 0.55), transparent 30%),
        radial-gradient(circle at 50% 100%,
        rgba(206, 226, 228, 0.45), transparent 35%),
        #F8F9FC;
    color: #29354D;
}

/* Main content */
.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* Typography */
h1, h2, h3 {
    color: #29354D !important;
    font-weight: 650 !important;
}

p, label, span {
    color: #59657A;
}

/* Navigation buttons */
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

/* Primary / active navigation */
div.stButton > button[kind="primary"] {
    background: #E8E0F0;
    color: #514568;
    border: 1px solid #D8CDEB;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(255,255,255,0.9);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 4px 18px rgba(80, 95, 130, 0.05);
}

/* Metric label */
[data-testid="stMetricLabel"] {
    color: #7A8497 !important;
    font-size: 13px;
}

/* Metric value */
[data-testid="stMetricValue"] {
    color: #29354D !important;
    font-weight: 700;
}

/* Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.68);
    border: 1px solid rgba(255,255,255,0.85);
    border-radius: 20px;
    padding: 12px;
}

/* Input fields */
.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    border-radius: 14px !important;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
}

/* Divider */
hr {
    border-color: rgba(130,145,170,0.16);
}

/* Hide Streamlit branding */
#MainMenu {
    visibility: hidden;
}

footer {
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
    df = pd.read_csv(DATA_PATH)

    # Standardize column names
    df.columns = df.columns.str.strip()

    # Convert numeric columns
    numeric_columns = [
        "User Rating", "Reviews", "Price", "Year"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Clean text columns
    for col in ["Name", "Author", "Genre"]:
        df[col] = df[col].astype("string").str.strip()

    return df


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Dataset tidak ditemukan. Pastikan file "
        "amazon_books.csv berada di folder data."
    )
    st.stop()


# ==========================================
# 4. NAVIGATION
# ==========================================

if "current_page" not in st.session_state:
    st.session_state.current_page = "Overview"


pages = [
    ("Overview", "⌂"),
    ("Book Explorer", "⌕"),
    ("Recommendation", "✧"),
    ("Comparison", "▦"),
    ("About", "ⓘ")
]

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
# 5. HEADER
# ==========================================

col1, col2 = st.columns([5, 1])

with col1:
    st.markdown(
        """
        # 📚 BookFinder
        **Discover, explore, and analyze bestselling books.**

        Explore Amazon's Top 50 bestselling books
        from 2009 to 2019.
        """
    )

with col2:
    st.markdown(
        "<div style='text-align:right; font-size:35px;'>📖</div>",
        unsafe_allow_html=True
    )


# ==========================================
# 6. FILTER FUNCTION
# ==========================================

def filter_data(data):

    filtered = data.copy()

    st.markdown("### Explore your data")

    with st.container(border=True):

        c1, c2, c3, c4 = st.columns(4)

        # Year filter
        years = sorted(
            filtered["Year"].dropna().unique().tolist()
        )

        with c1:
            selected_years = st.multiselect(
                "Year",
                options=years,
                default=years,
                key="year_filter"
            )

        # Genre filter
        genres = sorted(
            filtered["Genre"].dropna().unique().tolist()
        )

        with c2:
            selected_genres = st.multiselect(
                "Genre",
                options=genres,
                default=genres,
                key="genre_filter"
            )

        # Rating filter
        min_rating = float(
            filtered["User Rating"].min()
        )

        max_rating = float(
            filtered["User Rating"].max()
        )

        with c3:
            selected_rating = st.slider(
                "User Rating",
                min_value=min_rating,
                max_value=max_rating,
                value=(min_rating, max_rating),
                step=0.1,
                key="rating_filter"
            )

        # Price filter
        min_price = int(filtered["Price"].min())
        max_price = int(filtered["Price"].max())

        with c4:
            selected_price = st.slider(
                "Price ($)",
                min_value=min_price,
                max_value=max_price,
                value=(min_price, max_price),
                key="price_filter"
            )

    # Apply filters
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

    st.markdown("### Key Statistics")

    # Calculate KPI
    total_records = len(filtered)
    unique_titles = filtered["Name"].nunique()
    unique_authors = filtered["Author"].nunique()
    avg_rating = filtered["User Rating"].mean()

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Total Records",
        f"{total_records:,}"
    )

    k2.metric(
        "Unique Titles",
        f"{unique_titles:,}"
    )

    k3.metric(
        "Unique Authors",
        f"{unique_authors:,}"
    )

    k4.metric(
        "Average Rating",
        f"{avg_rating:.2f}" if pd.notna(avg_rating) else "-"
    )

    st.markdown("---")

    if filtered.empty:
        st.warning(
            "Tidak ada buku yang sesuai dengan filter yang dipilih."
        )
        return

    # ======================================
    # TREND ANALYSIS
    # ======================================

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

    chart1, chart2 = st.columns(2)

    with chart1:

        fig_year = px.bar(
            yearly,
            x="Year",
            y="Total_Books",
            title="Book Records by Year",
            color_discrete_sequence=["#8FA8CB"]
        )

        fig_year.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A",
            margin=dict(l=10, r=10, t=50, b=10),
            xaxis_title="Year",
            yaxis_title="Number of Books"
        )

        st.plotly_chart(
            fig_year,
            use_container_width=True
        )

    with chart2:

        fig_rating = px.line(
            yearly,
            x="Year",
            y="Average_Rating",
            markers=True,
            title="Average Rating by Year",
            color_discrete_sequence=["#A68BBE"]
        )

        fig_rating.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A",
            margin=dict(l=10, r=10, t=50, b=10),
            xaxis_title="Year",
            yaxis_title="Average Rating"
        )

        st.plotly_chart(
            fig_rating,
            use_container_width=True
        )

    # ======================================
    # GENRE AND RATING ANALYSIS
    # ======================================

    st.markdown("### Genre & Rating Analysis")

    chart3, chart4 = st.columns(2)

    with chart3:

        genre_data = (
            filtered["Genre"]
            .value_counts()
            .reset_index()
        )

        genre_data.columns = ["Genre", "Total"]

        fig_genre = px.pie(
            genre_data,
            names="Genre",
            values="Total",
            hole=0.58,
            title="Genre Distribution",
            color_discrete_sequence=[
                "#9EB7D8",
                "#C9AED8"
            ]
        )

        fig_genre.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A",
            margin=dict(l=10, r=10, t=50, b=10)
        )

        st.plotly_chart(
            fig_genre,
            use_container_width=True
        )

    with chart4:

        fig_distribution = px.histogram(
            filtered,
            x="User Rating",
            nbins=10,
            title="Rating Distribution",
            color_discrete_sequence=["#A5C6C3"]
        )

        fig_distribution.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#59657A",
            margin=dict(l=10, r=10, t=50, b=10),
            xaxis_title="User Rating",
            yaxis_title="Number of Books"
        )

        st.plotly_chart(
            fig_distribution,
            use_container_width=True
        )

    # ======================================
    # TOP AUTHORS AND TOP BOOKS
    # ======================================

    st.markdown("### Bestseller Highlights")

    left, right = st.columns(2)

    with left:

        st.markdown("#### Top 5 Authors")

        top_authors = (
            filtered.groupby("Author")
            .size()
            .reset_index(name="Appearances")
            .sort_values(
                "Appearances",
                ascending=False
            )
            .head(5)
        )

        st.dataframe(
            top_authors,
            use_container_width=True,
            hide_index=True
        )

    with right:

        st.markdown("#### Top 5 Highest Rated Books")

        top_books = (
            filtered[
                ["Name", "Author", "User Rating"]
            ]
            .sort_values(
                ["User Rating", "Reviews"],
                ascending=[False, False]
            )
            .drop_duplicates(subset=["Name"])
            .head(5)
        )

        st.dataframe(
            top_books,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# 8. OTHER PAGE PLACEHOLDERS
# ==========================================

def show_other_page(page_name):

    if page_name == "Book Explorer":

        st.markdown("## 🔎 Book Explorer")
        st.write(
            "Search, discover, and sort bestselling books."
        )

        st.info(
            "Halaman ini akan diisi dengan Linear Search, "
            "Binary Search, Selection Sort, dan Merge Sort."
        )

    elif page_name == "Recommendation":

        st.markdown("## ✨ Book Recommendation")
        st.write(
            "Find books based on your reading preferences."
        )

        st.info(
            "Halaman rekomendasi akan menggunakan filter "
            "genre, rating, dan budget."
        )

    elif page_name == "Comparison":

        st.markdown("## 📊 Book Comparison")
        st.write(
            "Compare your favorite bestselling books."
        )

        st.info(
            "Halaman perbandingan buku akan dikembangkan "
            "pada tahap berikutnya."
        )

    elif page_name == "About":

        st.markdown("## About BookFinder")

        st.write(
            """
            BookFinder is a data exploration application
            based on Amazon Top 50 Bestselling Books
            from 2009 to 2019.

            **Project Focus**
            - Data exploration
            - Searching algorithms
            - Sorting algorithms
            - Interactive visualization
            """
        )


# ==========================================
# 9. PAGE ROUTING
# ==========================================

if st.session_state.current_page == "Overview":
    show_overview()

else:
    show_other_page(
        st.session_state.current_page
    )


# ==========================================
# 10. FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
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
    """,
    unsafe_allow_html=True
)
