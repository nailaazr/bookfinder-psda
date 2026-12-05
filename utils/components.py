"""Potongan HTML yang dipakai ulang di beberapa halaman."""
import html
import re

from utils.data_loader import CURRENCY
from utils.theme import PLACEHOLDER_URI

NA = "Not Available"


def esc(value):
    return html.escape(str(value), quote=True)


def fmt_price(price):
    if price is None:
        return NA
    if CURRENCY == "Rp":
        return "Rp" + f"{price:,.0f}".replace(",", ".")
    return f"{CURRENCY}{price:,.2f}"


def fmt_rating(rating):
    return NA if rating is None else f"{rating:.1f}"


def clean_description(text):
    """Deskripsi Google Books kadang berisi tag HTML; buang lalu escape."""
    plain = re.sub(r"<[^>]+>", " ", text or "")
    return esc(re.sub(r"\s+", " ", plain).strip())


def cover_div(url, title, css_class="cover"):
    """Cover dipasang sebagai background berlapis: gambar asli di atas, placeholder di bawah.
    Kalau gambar gagal dimuat, placeholder otomatis terlihat (tanpa JavaScript)."""
    layers = ""
    if url:
        safe = url.replace("'", "%27").replace('"', "%22")
        layers = "url('" + esc(safe) + "'), "
    style = "background-image:" + layers + "url('" + PLACEHOLDER_URI + "');"
    return (
        f'<div class="{css_class}" role="img" aria-label="Cover of {esc(title)}" style="{style}"></div>'
    )


def page_header(title, subtitle):
    return (
        '<div class="page-head"><div class="flourish">❦</div>'
        f"<h1>{esc(title)}</h1><p class=\"sub\">{esc(subtitle)}</p></div>"
    )


def kpi_grid(items):
    cells = "".join(
        f'<div class="kpi"><div class="v">{esc(v)}</div><div class="l">{esc(l)}</div></div>'
        for v, l in items
    )
    return f'<div class="kpi-grid">{cells}</div>'


def book_card_html(book, meta):
    rating = "No rating" if book.get("rating") is None else "★ " + fmt_rating(book["rating"])
    author = book.get("author") or "Unknown author"
    return (
        '<div class="book-card">'
        + cover_div(meta.get("cover_url"), book["title"])
        + '<div class="plaque">'
        f'<div class="b-title">{esc(book["title"])}</div>'
        f'<div class="b-author">{esc(author)}</div>'
        f'<div class="b-rating">{rating}</div>'
        "</div></div>"
    )
