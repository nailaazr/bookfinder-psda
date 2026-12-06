import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from algorithms.sorting import merge_sort
from services.book_enrichment import get_many
from utils.components import book_card_html, esc, fmt_rating, kpi_grid, page_header
from utils.data_loader import load_books, load_records, split_genres

try:
    from utils.data_loader import DATA_PATH
except ImportError:  # jaga-jaga kalau variabelnya tidak ada di data_loader kamu
    DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "books.csv"

FICTION_COLOR = "#C7979B"
NONFICTION_COLOR = "#B79F78"
TYPE_COLORS = {"Fiction": FICTION_COLOR, "Non-Fiction": NONFICTION_COLOR}
INK = "#4B3A3D"


# =========================================================
# DATA
# =========================================================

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


@st.cache_data(show_spinner=False)
def load_listings():
    """Data mentah: satu baris = satu buku pada satu tahun.

    load_books() membuang buku yang muncul di beberapa tahun (hanya menyisakan satu baris),
    padahal justru pengulangan itu yang menunjukkan buku mana yang bertahan lama
    dan bagaimana harga berubah dari tahun ke tahun.
    """
    try:
        raw = pd.read_csv(DATA_PATH)
    except Exception:
        return pd.DataFrame()

    raw.columns = [c.strip().lower() for c in raw.columns]
    raw = raw.rename(columns={
        "name": "title", "book_title": "title",
        "user rating": "rating", "average_rating": "rating",
    })
    wanted = ["title", "author", "genre", "year", "price", "rating", "reviews"]
    for col in wanted:
        if col not in raw.columns:
            raw[col] = pd.NA
    raw = raw[wanted].copy()

    raw["reviews"] = raw["reviews"].astype("string").str.replace(",", "", regex=False)
    for col in ("year", "price", "rating", "reviews"):
        raw[col] = pd.to_numeric(raw[col], errors="coerce")

    raw = raw.dropna(subset=["title"])
    raw["title"] = raw["title"].astype("string").str.strip()
    raw["author"] = raw["author"].astype("string").str.strip()
    raw["type"] = raw["genre"].map(classify_genre)
    # Kunci buku yang sama walau huruf besar/kecilnya beda ("...That Lasts" vs "...that Lasts")
    raw["key"] = raw["title"].str.lower() + "|" + raw["author"].fillna("").str.lower()
    return raw


df = load_books()
records = load_records()
listings = load_listings()


# =========================================================
# CSS
# =========================================================

st.markdown(
    """
<style>
/* Tombol judul di Top Rated Books */
[class*="st-key-top_"] button {
    justify-content: flex-start; text-align: left; padding: 0; min-height: 0;
    border: none; background: transparent;
}
[class*="st-key-top_"] button p {
    font-family: 'Cormorant Garamond', serif; font-size: 1.15rem; font-weight: 600;
    text-align: left; color: var(--ink);
}
[class*="st-key-top_"] button:hover p { color: var(--mauve); text-decoration: underline; }

/* Kartu untuk tiap grafik: gaya sama dengan kotak KPI */
.st-key-chart_longevity, .st-key-chart_price, .st-key-chart_value, .st-key-chart_toprated {
    background: rgba(255, 255, 255, .55);
    border: 1px solid rgba(183, 159, 120, .6);
    outline: 1px solid rgba(183, 159, 120, .3);
    outline-offset: -6px;
    border-radius: 18px 6px 18px 6px;
    padding: 22px 30px 28px 30px;
    margin-bottom: 0;
}

/* Hilangkan padding atas bawaan judul supaya jarak atas kotak tidak berlebih */
.st-key-chart_longevity h3, .st-key-chart_price h3,
.st-key-chart_value h3, .st-key-chart_toprated h3 {
    padding-top: 0 !important;
    margin-top: 0 !important;
}

/* Jarak antar kotak (kiri-kanan) disamakan dengan jarak antar kotak KPI */
[data-testid="stHorizontalBlock"] { gap: 14px !important; }

/* Jarak KPI ke kotak grafik di bawahnya = jarak antar kotak */
.kpi-grid { margin-bottom: 14px; }

.chart-subtitle { color: #927B79; font-size: 0.85rem; margin-top: -8px; margin-bottom: 10px; }
.chart-insight {
    border-top: 1px solid rgba(183, 159, 120, 0.3);
    margin-top: 6px; padding-top: 12px;
    color: #766562; font-size: 0.9rem; line-height: 1.6;
}
.chart-insight strong { color: #A8727B; }
</style>
""",
    unsafe_allow_html=True,
)


# =========================================================
# HELPERS
# =========================================================

def display_title(title, limit=30):
    """'12 Rules for Life: An Antidote to Chaos' -> '12 Rules for Life'"""
    t = re.sub(r"\s*[\(\[].*?[\)\]]", "", str(title))
    t = t.split(":")[0].strip() or str(title)
    return t if len(t) <= limit else t[: limit - 1].rstrip() + "…"


def style_fig(fig, height=320, legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Jost, sans-serif", color=INK),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title_text=""),
        dragmode=False,
    )
    grid = "rgba(183,159,120,.22)"
    fig.update_xaxes(gridcolor=grid, zeroline=False, fixedrange=True)
    fig.update_yaxes(gridcolor=grid, zeroline=False, fixedrange=True)
    return fig


def show_chart(fig, height=320, legend=True):
    # staticPlot: tanpa zoom/drag/toolbar, jadi scroll di HP tidak "nyangkut" ke grafik.
    # Semua angka penting ditulis langsung di grafik supaya tidak butuh tooltip.
    st.plotly_chart(style_fig(fig, height, legend), width="stretch", config={"staticPlot": True})


def show_insight(text):
    st.markdown(
        f'<div class="chart-insight"><strong>What does this tell us?</strong><br>{text}</div>',
        unsafe_allow_html=True,
    )


def open_details(book_id):
    st.session_state["open_book"] = book_id
    st.session_state["detail_origin"] = "home"
    st.switch_page("pages/2_Library.py")


# =========================================================
# HEADER & KPI
# =========================================================

st.markdown(
    page_header("Book Finder", "Discover, explore, and find your next favorite book"),
    unsafe_allow_html=True,
)

avg_rating = df["rating"].mean()
years = listings["year"].dropna() if not listings.empty else pd.Series(dtype=float)
years_text = f"{int(years.min())}–{int(years.max())}" if not years.empty else "—"

st.markdown(
    kpi_grid(
        [
            (f"{len(df):,}", "Total books"),
            (f"{df['author'].nunique():,}", "Total authors"),
            (years_text, "Years covered"),
            ("—" if pd.isna(avg_rating) else f"{avg_rating:.2f}", "Average rating"),
        ]
    ),
    unsafe_allow_html=True,
)

rated = [b for b in merge_sort(records, "rating", True) if b["rating"] is not None]


# =========================================================
# BARIS 1: BUKU PALING TAHAN LAMA + TOP RATED
# =========================================================

left, right = st.columns([3, 2], gap="large")

with left:
    with st.container(key="chart_longevity"):
        st.markdown("### Books readers keep coming back to")
        st.markdown(
            '<div class="chart-subtitle">Longest-running bestsellers, by number of years on the list</div>',
            unsafe_allow_html=True,
        )

        dated = listings.dropna(subset=["year"]) if not listings.empty else listings
        table = (
            dated.groupby("key")
            .agg(title=("title", "first"), author=("author", "first"),
                 type=("type", "first"), years=("year", "nunique"))
            .sort_values(["years", "title"], ascending=[False, True])
            if not dated.empty else pd.DataFrame()
        )

        if table.empty or table["years"].max() < 2:
            st.info("This chart needs a dataset where the same book can appear in more than one year.")
        else:
            top = table.head(10).iloc[::-1]  # urutan dibalik supaya yang terpanjang ada di atas
            labels, used = [], set()
            for _, row in top.iterrows():
                label = display_title(row["title"])
                if label in used:
                    label = f"{label} ({str(row['author']).split()[-1]})"
                used.add(label)
                labels.append(label)
            top = top.assign(label=labels)

            fig = go.Figure()
            for type_name in top["type"].fillna("Other").unique():
                subset = top[top["type"].fillna("Other") == type_name]
                fig.add_trace(go.Bar(
                    x=subset["years"], y=subset["label"], orientation="h", name=type_name,
                    marker_color=TYPE_COLORS.get(type_name, "#9C8A7C"),
                    text=[f"{n} yrs" for n in subset["years"]],
                    textposition="outside", cliponaxis=False,
                ))
            fig.update_layout(barmode="overlay")
            fig.update_yaxes(categoryorder="array", categoryarray=list(top["label"]), automargin=True)
            fig.update_xaxes(title_text="Years on the bestseller list", dtick=1,
                             range=[0, top["years"].max() + 1.6])
            show_chart(fig, height=max(320, 36 * len(top) + 70))

            best = table.iloc[0]
            n_books = len(table)
            once = int((table["years"] == 1).sum())
            long_runners = int((table["years"] >= 5).sum())
            type_counts = top["type"].value_counts()
            lead_type = type_counts.idxmax()
            show_insight(
                f"<b>{esc(display_title(best['title'], 90))}</b> by {esc(best['author'])} stayed on the list "
                f"for {int(best['years'])} of {int(years.nunique())} years. "
                f"Most bestsellers are short-lived: {once / n_books:.0%} of the {n_books} books appeared in only one year, "
                f"and just {long_runners} lasted 5 years or more. "
                f"{lead_type} makes up {int(type_counts.max())} of the top {len(top)}. "
                "Books that keep returning are a safe pick."
            )

with right:
    with st.container(key="chart_toprated"):
        st.markdown("### Top rated books")
        st.markdown(
            '<div class="chart-subtitle">Our highest-rated titles. Tap a title to see its details.</div>',
            unsafe_allow_html=True,
        )

        if rated:
            for b in rated[:5]:
                if st.button(b["title"], key=f"top_{b['book_id']}", type="tertiary"):
                    open_details(b["book_id"])

                reviews = b.get("reviews")
                reviews_text = f" &nbsp;{int(reviews):,} reviews" if reviews is not None else ""
                st.markdown(
                    f"""
                    <div class="b-author" style="white-space:normal">
                        {esc(b["author"] or "Unknown author")}
                        &nbsp;<span style="color:#B79F78">★ {fmt_rating(b["rating"])}</span>{reviews_text}
                    </div>
                    <div style="border-bottom:1px dotted rgba(183,159,120,.6); margin:6px 0 10px"></div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No rating data in the dataset yet.")


# =========================================================
# BARIS 2: TREN HARGA + HARGA VS RATING
# =========================================================

left, right = st.columns(2, gap="large")

with left:
    with st.container(key="chart_price"):
        st.markdown("### Are bestsellers getting cheaper?")
        st.markdown(
            '<div class="chart-subtitle">Average price per year, Fiction vs Non-Fiction</div>',
            unsafe_allow_html=True,
        )

        price_rows = (
            listings.dropna(subset=["year", "price", "type"]) if not listings.empty else listings
        )
        trend = (
            price_rows.groupby(["year", "type"])["price"].mean().reset_index().sort_values("year")
            if not price_rows.empty else pd.DataFrame()
        )

        if trend.empty or trend["year"].nunique() < 2:
            st.info("This chart needs price and year data for at least two years.")
        else:
            fig = go.Figure()
            for type_name in ("Fiction", "Non-Fiction"):
                s = trend[trend["type"] == type_name]
                if s.empty:
                    continue
                last = len(s) - 1
                fig.add_trace(go.Scatter(
                    x=s["year"], y=s["price"], mode="lines+markers+text", name=type_name,
                    line=dict(color=TYPE_COLORS[type_name], width=3), marker=dict(size=7),
                    text=[f"${v:.0f}" if i in (0, last) else "" for i, v in enumerate(s["price"])],
                    textposition="top center",
                ))
            fig.update_xaxes(title_text="Year", dtick=2, tickformat="d")
            fig.update_yaxes(title_text="Average price", tickprefix="$", rangemode="tozero")
            show_chart(fig, height=320)

            lines = []
            for type_name in ("Fiction", "Non-Fiction"):
                s = trend[trend["type"] == type_name].sort_values("year")
                if len(s) < 2:
                    continue
                first, latest = s.iloc[0], s.iloc[-1]
                peak = s.loc[s["price"].idxmax()]
                change = (latest["price"] / first["price"] - 1) * 100
                lines.append(
                    f"<b>{type_name}</b>: ${first['price']:.2f} in {first['year']:.0f} to "
                    f"${latest['price']:.2f} in {latest['year']:.0f} ({change:+.0f}%). "
                    f"Priciest year: {peak['year']:.0f} (${peak['price']:.2f})."
                )
            overall = price_rows.groupby("year")["price"].mean().sort_index()
            lines.append(
                f"Across all books, the average price went from ${overall.iloc[0]:.2f} "
                f"to ${overall.iloc[-1]:.2f}."
            )
            show_insight("<br>".join(lines))

with right:
    with st.container(key="chart_value"):
        st.markdown("### Does a higher price mean a better book?")
        st.markdown(
            '<div class="chart-subtitle">Reader ratings across four price ranges</div>',
            unsafe_allow_html=True,
        )

        if listings.empty:
            st.info("Price and rating data is not available.")
        else:
            # Harga & rating terbaru tiap buku (listing paling akhir)
            latest = (
                listings.dropna(subset=["rating", "price"])
                .sort_values("year").drop_duplicates("key", keep="last").copy()
            )
            edges = sorted({int(round(v)) for v in latest["price"].quantile([0.25, 0.5, 0.75])}) if not latest.empty else []

            if len(edges) < 2:
                st.info("Not enough price variety to compare price ranges.")
            else:
                tier_labels = (
                    [f"${edges[0]} or less"]
                    + [f"${edges[i - 1] + 1}–{edges[i]}" for i in range(1, len(edges))]
                    + [f"${edges[-1] + 1}+"]
                )
                latest["tier"] = pd.cut(latest["price"], bins=[-float("inf")] + edges + [float("inf")],
                                        labels=tier_labels)
                stats = latest.groupby("tier", observed=True)["rating"].agg(["mean", "count"]).reindex(tier_labels).dropna()
                tick = {t: f"{t}<br>avg {r['mean']:.2f}<br>{int(r['count'])} books" for t, r in stats.iterrows()}
                latest["tick"] = latest["tier"].astype(str).map(tick)

                fig = go.Figure(go.Box(
                    x=latest["tick"], y=latest["rating"], boxmean=True, boxpoints=False,
                    marker_color="#A8727B", line=dict(color="#A8727B", width=2),
                    fillcolor="rgba(199,151,155,.35)",
                ))
                fig.update_xaxes(categoryorder="array", categoryarray=list(tick.values()))
                fig.update_yaxes(title_text="Rating",
                                 range=[max(0, latest["rating"].min() - 0.1), min(5.05, latest["rating"].max() + 0.1)])
                show_chart(fig, height=320, legend=False)

                best_tier = stats["mean"].idxmax()
                worst_tier = stats["mean"].idxmin()
                corr = latest["price"].corr(latest["rating"])
                if abs(corr) < 0.2:
                    verdict = "Price is a weak signal of quality: paying more does not mean a better-rated book."
                else:
                    verdict = ("Higher-priced books tend to be rated higher." if corr > 0
                               else "Higher-priced books tend to be rated lower.")
                show_insight(
                    f"Books priced <b>{esc(best_tier)}</b> have the highest average rating "
                    f"({stats.loc[best_tier, 'mean']:.2f}), while <b>{esc(worst_tier)}</b> sits lowest "
                    f"({stats.loc[worst_tier, 'mean']:.2f}). {verdict} "
                    "The line inside each box is the median and the dashed line is the average."
                )


# =========================================================
# FEATURED BOOKS
# =========================================================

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
