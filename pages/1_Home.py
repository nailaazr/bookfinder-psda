
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from algorithms.sorting import merge_sort
from services.book_enrichment import get_many
from utils.components import (
    book_card_html, esc, fmt_rating, kpi_grid, page_header
)
from utils.data_loader import load_books, load_records, split_genres


# =========================================================
# LOAD DATA
# =========================================================

df = load_books().copy()
records = load_records()

# Kolom tambahan untuk analitik
for col in ["year", "reviews"]:
    if col not in df.columns:
        df[col] = pd.NA

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["reviews"] = pd.to_numeric(
    df["reviews"].astype("string").str.replace(",", "", regex=False),
    errors="coerce"
)

# Pastikan rating dan price numerik
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
df["price"] = pd.to_numeric(df["price"], errors="coerce")


# =========================================================
# CSS
# =========================================================

st.markdown(
    """
<style>
/* Tombol judul Top Rated Books */
[class*="st-key-top_"] button {
    justify-content: flex-start;
    text-align: left;
    padding: 0;
    min-height: 0;
    border: none;
    background: transparent;
}

[class*="st-key-top_"] button p {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.15rem;
    font-weight: 600;
    text-align: left;
    color: var(--ink);
}

[class*="st-key-top_"] button:hover p {
    color: var(--mauve);
    text-decoration: underline;
}

/* Background card untuk setiap chart */
.st-key-chart_price,
.st-key-chart_scatter,
.st-key-chart_longevity,
.st-key-chart_toprated,
.st-key-genre_summary {
    background: rgba(255, 252, 249, 0.72);
    border: 1px solid rgba(183, 159, 120, 0.32);
    border-radius: 16px;
    padding: 18px 20px 12px 20px;
}

/* Judul chart */
.chart-subtitle {
    color: #927B79;
    font-size: 0.83rem;
    margin-top: -8px;
    margin-bottom: 12px;
}

/* Interpretasi */
.chart-insight {
    border-top: 1px solid rgba(183, 159, 120, 0.3);
    margin-top: 8px;
    padding-top: 12px;
    color: #766562;
    font-size: 0.88rem;
    line-height: 1.6;
}

.chart-insight strong {
    color: #A8727B;
    font-size: 0.9rem;
}

/* Genre summary */
.genre-pill {
    background: rgba(199, 151, 155, 0.12);
    border: 1px solid rgba(199, 151, 155, 0.25);
    border-radius: 10px;
    padding: 10px 12px;
    text-align: center;
    color: #604B4D;
    margin-bottom: 6px;
}

.genre-number {
    font-size: 1.35rem;
    font-weight: 600;
    color: #A8727B;
}

.genre-name {
    font-size: 0.82rem;
}
</style>
""",
    unsafe_allow_html=True,
)


# =========================================================
# HEADER
# =========================================================

st.markdown(
    page_header(
        "Book Finder",
        "Discover, explore, and find your next favorite book"
    ),
    unsafe_allow_html=True,
)


# =========================================================
# KPI SUMMARY
# =========================================================

n_genres = len({
    g
    for value in df["genre"].dropna()
    for g in split_genres(value)
})

avg_rating = df["rating"].mean()

st.markdown(
    kpi_grid(
        [
            (f"{len(df):,}", "Total books"),
            (f"{df['author'].nunique():,}", "Total authors"),
            (f"{n_genres:,}", "Total genres"),
            (
                "—" if pd.isna(avg_rating) else f"{avg_rating:.2f}",
                "Average rating"
            ),
        ]
    ),
    unsafe_allow_html=True,
)


# =========================================================
# CHART HELPERS
# =========================================================

def style_fig(fig, height=320, showlegend=False):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=12, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Jost, sans-serif",
            color="#4B3A3D"
        ),
        showlegend=showlegend,
        dragmode=False,
    )

    grid = "rgba(183,159,120,.22)"

    fig.update_xaxes(
        gridcolor=grid,
        zeroline=False,
        fixedrange=True
    )

    fig.update_yaxes(
        gridcolor=grid,
        zeroline=False,
        fixedrange=True
    )

    return fig


def show_chart(fig, height=320, showlegend=False):
    fig = style_fig(fig, height, showlegend)

    st.plotly_chart(
        fig,
        width="stretch",
        config={"staticPlot": True}
    )


def show_insight(text):
    st.markdown(
        f"""
        <div class="chart-insight">
            <strong>What does this tell us?</strong><br>
            {text}
        </div>
        """,
        unsafe_allow_html=True
    )


def open_details(book_id):
    st.session_state["open_book"] = book_id
    st.session_state["detail_origin"] = "home"
    st.switch_page("pages/2_Library.py")


def classify_genre(value):
    """Mengelompokkan genre menjadi Fiction dan Non-Fiction."""
    if pd.isna(value):
        return None

    text = str(value).lower().replace("-", " ")

    if "non fiction" in text or "nonfiction" in text:
        return "Non-Fiction"

    if "fiction" in text:
        return "Fiction"

    return None


# =========================================================
# GENRE SUMMARY
# =========================================================

genre_counts = (
    df["genre"]
    .dropna()
    .map(split_genres)
    .explode()
    .value_counts()
)

with st.container(key="genre_summary", border=True):
    st.markdown("### Collection by genre")
    st.markdown(
        '<div class="chart-subtitle">A quick overview of the collection</div>',
        unsafe_allow_html=True
    )

    if genre_counts.empty:
        st.info("No genre data available.")
    else:
        cols = st.columns(min(len(genre_counts), 4))

        for i, (genre, count) in enumerate(genre_counts.head(4).items()):
            with cols[i]:
                st.markdown(
                    f"""
                    <div class="genre-pill">
                        <div class="genre-number">{count:,}</div>
                        <div class="genre-name">{esc(genre)}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


# =========================================================
# PREPARE RATED BOOKS
# =========================================================

rated = [
    b for b in merge_sort(records, "rating", True)
    if b["rating"] is not None
]


# =========================================================
# CHART 1: AVERAGE PRICE BY YEAR
# =========================================================

left, right = st.columns(2, gap="large")

with left:
    with st.container(key="chart_price", border=True):
        st.markdown("### Average book price over time")
        st.markdown(
            '<div class="chart-subtitle">Fiction vs Non-Fiction</div>',
            unsafe_allow_html=True
        )

        price_df = df.dropna(subset=["year", "price"]).copy()
        price_df["book_type"] = price_df["genre"].map(classify_genre)

        price_df = price_df.dropna(subset=["book_type"])

        if price_df.empty:
            st.info(
                "Year or price information is not available "
                "for this visualization."
            )

        else:
            trend = (
                price_df
                .groupby(["year", "book_type"])["price"]
                .mean()
                .reset_index()
                .sort_values("year")
            )

            fig = go.Figure()

            colors = {
                "Fiction": "#C7979B",
                "Non-Fiction": "#B79F78"
            }

            for category in ["Fiction", "Non-Fiction"]:
                subset = trend[trend["book_type"] == category]

                if not subset.empty:
                    fig.add_trace(
                        go.Scatter(
                            x=subset["year"],
                            y=subset["price"],
                            mode="lines+markers",
                            name=category,
                            line=dict(
                                color=colors[category],
                                width=3
                            ),
                            marker=dict(size=7),
                            hovertemplate=(
                                "Year: %{x:.0f}<br>"
                                "Average price: $%{y:.2f}"
                                "<extra>" + category + "</extra>"
                            )
                        )
                    )

            fig.update_xaxes(
                title_text="Year",
                tickformat=".0f"
            )

            fig.update_yaxes(
                title_text="Average price ($)",
                rangemode="tozero"
            )

            show_chart(fig, height=300, showlegend=True)

            # Interpretasi dinamis
            insights = []

            for category in ["Fiction", "Non-Fiction"]:
                subset = trend[
                    trend["book_type"] == category
                ].sort_values("year")

                if len(subset) >= 2:
                    first = subset.iloc[0]
                    last = subset.iloc[-1]

                    change = last["price"] - first["price"]

                    if change < 0:
                        direction = "decreased"
                    elif change > 0:
                        direction = "increased"
                    else:
                        direction = "remained stable"

                    insights.append(
                        f"{category}: average price {direction} "
                        f"from ${first['price']:.2f} "
                        f"({first['year']:.0f}) to "
                        f"${last['price']:.2f} "
                        f"({last['year']:.0f})."
                    )

            if insights:
                show_insight("<br>".join(insights))
            else:
                show_insight(
                    "More yearly observations are needed "
                    "to identify a price trend."
                )


# =========================================================
# CHART 2: RATING VS REVIEWS
# =========================================================

with right:
    with st.container(key="chart_scatter", border=True):
        st.markdown("### Rating vs number of reviews")
        st.markdown(
            '<div class="chart-subtitle">Popularity and reader satisfaction</div>',
            unsafe_allow_html=True
        )

        scatter_df = df.dropna(
            subset=["rating", "reviews", "title"]
        ).copy()

        scatter_df = scatter_df[scatter_df["reviews"] > 0]

        if scatter_df.empty:
            st.info(
                "Rating or review information is not available "
                "for this visualization."
            )

        else:
            scatter_df["plot_genre"] = (
                scatter_df["genre"].fillna("Unknown")
            )

            # Label buku yang disebutkan jika tersedia
            special_titles = [
                "Gone Girl",
                "Girl on the Train"
            ]

            scatter_df["label"] = ""

            for title in special_titles:
                matches = scatter_df[
                    scatter_df["title"].str.contains(
                        title,
                        case=False,
                        regex=False,
                        na=False
                    )
                ]

                if not matches.empty:
                    scatter_df.loc[
                        matches.index[0], "label"
                    ] = matches.iloc[0]["title"]

            # Jika tidak ada judul khusus, beri label 3 buku
            # dengan jumlah review tertinggi
            if not (scatter_df["label"] != "").any():
                popular = scatter_df.nlargest(3, "reviews")
                scatter_df.loc[popular.index, "label"] = (
                    popular["title"]
                )

            fig = go.Figure()

            for genre in sorted(scatter_df["plot_genre"].unique()):
                subset = scatter_df[
                    scatter_df["plot_genre"] == genre
                ]

                fig.add_trace(
                    go.Scatter(
                        x=subset["reviews"],
                        y=subset["rating"],
                        mode="markers+text",
                        name=str(genre),
                        text=subset["label"],
                        textposition="top center",
                        marker=dict(
                            size=9,
                            opacity=0.72
                        ),
                        customdata=subset[
                            ["title", "author", "price"]
                        ].fillna("").values,
                        hovertemplate=(
                            "<b>%{customdata[0]}</b><br>"
                            "Author: %{customdata[1]}<br>"
                            "Reviews: %{x:,.0f}<br>"
                            "Rating: %{y:.2f}<br>"
                            "<extra></extra>"
                        )
                    )
                )

            fig.update_xaxes(
                title_text="Number of reviews (log scale)",
                type="log"
            )

            fig.update_yaxes(
                title_text="Rating",
                range=[
                    max(0, scatter_df["rating"].min() - 0.15),
                    min(5.1, scatter_df["rating"].max() + 0.2)
                ]
            )

            show_chart(fig, height=300, showlegend=True)

            # Interpretasi dinamis
            most_reviewed = scatter_df.loc[
                scatter_df["reviews"].idxmax()
            ]

            median_rating = scatter_df["rating"].median()
            median_reviews = scatter_df["reviews"].median()

            low_rating_popular = scatter_df[
                (scatter_df["reviews"] >= median_reviews)
                & (scatter_df["rating"] <= median_rating)
            ]

            insight = (
                f"The most reviewed book is "
                f"<b>{esc(most_reviewed['title'])}</b>, "
                f"with {most_reviewed['reviews']:,.0f} reviews "
                f"and a rating of {most_reviewed['rating']:.2f}."
            )

            if not low_rating_popular.empty:
                insight += (
                    f"<br>{len(low_rating_popular)} books have "
                    "above-median review counts but ratings "
                    "at or below the median."
                )

            show_insight(insight)


# =========================================================
# CHART 3: LONGEST-RUNNING BESTSELLERS
# =========================================================

left, right = st.columns(2, gap="large")

with left:
    with st.container(key="chart_longevity", border=True):
        st.markdown("### Longest-running bestsellers")
        st.markdown(
            '<div class="chart-subtitle">Number of distinct years in the dataset</div>',
            unsafe_allow_html=True
        )

        longevity_df = df.dropna(
            subset=["title", "year"]
        ).copy()

        if longevity_df.empty:
            st.info(
                "Year information is needed to calculate "
                "bestseller longevity."
            )

        else:
            longevity = (
                longevity_df
                .groupby(["title", "author"])["year"]
                .nunique()
                .reset_index(name="years_listed")
                .sort_values(
                    ["years_listed", "title"],
                    ascending=[False, True]
                )
                .head(10)
                .sort_values("years_listed")
            )

            fig = go.Figure(
                go.Bar(
                    x=longevity["years_listed"],
                    y=longevity["title"],
                    orientation="h",
                    marker_color="#C7979B",
                    customdata=longevity[["author"]],
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Author: %{customdata[0]}<br>"
                        "Years listed: %{x}"
                        "<extra></extra>"
                    )
                )
            )

            fig.update_xaxes(
                title_text="Distinct years listed",
                dtick=1
            )

            fig.update_yaxes(
                title_text=""
            )

            show_chart(
                fig,
                height=max(300, len(longevity) * 36)
            )

            best = longevity.iloc[-1]

            show_insight(
                f"<b>{esc(best['title'])}</b> has the highest "
                f"recorded presence, appearing in "
                f"{int(best['years_listed'])} distinct years "
                "in the dataset."
            )


# =========================================================
# TOP RATED BOOKS
# =========================================================

with right:
    with st.container(key="chart_toprated", border=True):
        st.markdown("### Top rated books")
        st.markdown(
            '<div class="chart-subtitle">Our highest-rated titles</div>',
            unsafe_allow_html=True
        )

        if rated:
            for b in rated[:5]:

                if st.button(
                    b["title"],
                    key=f"top_{b['book_id']}",
                    type="tertiary"
                ):
                    open_details(b["book_id"])

                st.markdown(
                    f"""
                    <div class="b-author" style="white-space:normal">
                        {esc(b["author"] or "Unknown author")}
                        &nbsp;
                        <span style="color:#B79F78">
                            ★ {fmt_rating(b["rating"])}
                        </span>
                    </div>
                    <div style="
                        border-bottom:1px dotted rgba(183,159,120,.6);
                        margin:6px 0 10px
                    "></div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.info("No rating data in the dataset yet.")


# =========================================================
# FEATURED BOOKS
# =========================================================

st.markdown("### Featured books")

featured = []
seen = set()

for b in rated:
    genre = (split_genres(b["genre"]) or ["-"])[0]

    if genre not in seen:
        seen.add(genre)
        featured.append(b)

    if len(featured) == 4:
        break

for b in rated:
    if len(featured) == 4:
        break

    if b not in featured:
        featured.append(b)

if featured:
    metas = get_many(featured)

    for col, b in zip(st.columns(4), featured):
        with col:
            st.markdown(
                book_card_html(
                    b,
                    metas[b["book_id"]]
                ),
                unsafe_allow_html=True
            )

            if st.button(
                "View details",
                key=f"feat_{b['book_id']}",
                width="stretch"
            ):
                open_details(b["book_id"])
