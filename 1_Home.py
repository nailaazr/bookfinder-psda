import plotly.graph_objects as go
import streamlit as st

from algorithms.sorting import merge_sort
from services.book_enrichment import get_many
from utils.components import book_card_html, esc, fmt_rating, kpi_grid, page_header
from utils.data_loader import load_books, load_records, split_genres

df = load_books()
records = load_records()

st.markdown(
    page_header("My Little Library", "Discover, explore, and find your next favorite book"),
    unsafe_allow_html=True,
)

# ---------- Ringkasan ----------
n_genres = len({g for v in df["genre"].dropna() for g in split_genres(v)})
avg_rating = df["rating"].mean()
st.markdown(
    kpi_grid(
        [
            (f"{len(df):,}", "Total books"),
            (f"{df['author'].nunique():,}", "Total authors"),
            (f"{n_genres:,}", "Total genres"),
            ("—" if avg_rating != avg_rating else f"{avg_rating:.2f}", "Average rating"),
        ]
    ),
    unsafe_allow_html=True,
)


def style_fig(fig, height=320):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Jost, sans-serif", color="#4B3A3D"),
        showlegend=False,
    )
    grid = "rgba(183,159,120,.22)"
    fig.update_xaxes(gridcolor=grid, zeroline=False)
    fig.update_yaxes(gridcolor=grid, zeroline=False)
    return fig


def histogram(column, color, x_title):
    values = df[column].dropna()
    if values.empty:
        st.info(f"No {column} data in the dataset yet.")
        return
    fig = go.Figure(go.Histogram(x=values, nbinsx=10, marker_color=color))
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text="Books")
    st.plotly_chart(style_fig(fig), width="stretch")


# ---------- Analitik ----------
left, right = st.columns(2, gap="large")
with left:
    st.markdown("### Books by genre")
    counts = df["genre"].dropna().map(split_genres).explode().value_counts().head(10).iloc[::-1]
    if counts.empty:
        st.info("No genre data in the dataset yet.")
    else:
        fig = go.Figure(go.Bar(x=counts.values, y=counts.index, orientation="h", marker_color="#C7979B"))
        fig.update_xaxes(title_text="Books")
        st.plotly_chart(style_fig(fig), width="stretch")
with right:
    st.markdown("### Rating distribution")
    histogram("rating", "#B79F78", "Rating")

left, right = st.columns(2, gap="large")
with left:
    st.markdown("### Price distribution")
    histogram("price", "#A8727B", "Price")
with right:
    st.markdown("### Top rated books")
    rated = [b for b in merge_sort(records, "rating", True) if b["rating"] is not None]
    if rated:
        rows = "".join(
            f'<li><span class="t"><b>{esc(b["title"])}</b><span>{esc(b["author"] or "Unknown author")}</span></span>'
            f'<span class="r">★ {fmt_rating(b["rating"])}</span></li>'
            for b in rated[:5]
        )
        st.markdown(f'<ul class="rank-list">{rows}</ul>', unsafe_allow_html=True)
    else:
        st.info("No rating data in the dataset yet.")

# ---------- Featured: rating tertinggi, genre dibuat beragam ----------
st.markdown("### Featured books")
featured, seen = [], set()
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
            st.markdown(book_card_html(b, metas[b["book_id"]]), unsafe_allow_html=True)
            if st.button("View details", key=f"feat_{b['book_id']}", width="stretch"):
                st.session_state["open_book"] = b["book_id"]
                st.switch_page("pages/2_Library.py")
