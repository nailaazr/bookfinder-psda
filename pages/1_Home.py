import plotly.graph_objects as go
import streamlit as st

from algorithms.sorting import merge_sort
from services.book_enrichment import get_many
from utils.components import book_card_html, esc, fmt_rating, kpi_grid, page_header
from utils.data_loader import load_books, load_records, split_genres

df = load_books()
records = load_records()

# Gaya tombol judul di "Top rated books": tampil seperti teks judul, rata kiri
st.markdown(
    """
<style>
[class*="st-key-top_"] button {
  justify-content: flex-start; text-align: left; padding: 0; min-height: 0;
  border: none; background: transparent;
}
[class*="st-key-top_"] button p {
  font-family: 'Cormorant Garamond', serif; font-size: 1.15rem; font-weight: 600;
  text-align: left; color: var(--ink);
}
[class*="st-key-top_"] button:hover p { color: var(--mauve); text-decoration: underline; }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    page_header("Book Finder", "Discover, explore, and find your next favorite book"),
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
        dragmode=False,
    )
    grid = "rgba(183,159,120,.22)"
    fig.update_xaxes(gridcolor=grid, zeroline=False, fixedrange=True)
    fig.update_yaxes(gridcolor=grid, zeroline=False, fixedrange=True)
    return fig


def show_chart(fig):
    # staticPlot=True: grafik jadi gambar statis (tanpa zoom, drag, toolbar, atau tangkapan sentuhan),
    # jadi scroll di HP tidak lagi "nyangkut" ke grafik.
    st.plotly_chart(style_fig(fig), width="stretch", config={"staticPlot": True})


def histogram(column, color, x_title):
    values = df[column].dropna()
    if values.empty:
        st.info(f"No {column} data in the dataset yet.")
        return
    fig = go.Figure(go.Histogram(x=values, nbinsx=10, marker_color=color))
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text="Books")
    show_chart(fig)


def open_details(book_id):
    st.session_state["open_book"] = book_id
    st.session_state["detail_origin"] = "home"   # catat: dibuka dari Home
    st.switch_page("pages/2_Library.py")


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
        show_chart(fig)
with right:
    st.markdown("### Rating distribution")
    histogram("rating", "#B79F78", "Rating")

left, right = st.columns(2, gap="large")
rated = [b for b in merge_sort(records, "rating", True) if b["rating"] is not None]
with left:
    st.markdown("### Price distribution")
    histogram("price", "#A8727B", "Price")
with right:
    st.markdown("### Top rated books")
    if rated:
        for b in rated[:5]:
            # Judul = tombol; klik -> langsung ke halaman detail buku di Library
            if st.button(b["title"], key=f"top_{b['book_id']}", type="tertiary"):
                open_details(b["book_id"])
            st.markdown(
                f'<div class="b-author" style="white-space:normal">{esc(b["author"] or "Unknown author")}'
                f' &nbsp;<span style="color:#B79F78">★ {fmt_rating(b["rating"])}</span></div>'
                '<div style="border-bottom:1px dotted rgba(183,159,120,.6);margin:6px 0 10px"></div>',
                unsafe_allow_html=True,
            )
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
                open_details(b["book_id"])
