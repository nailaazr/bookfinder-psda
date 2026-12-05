"""CSS, cover placeholder, dan (opsional) background PNG lemari buku."""
import base64
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent

# Placeholder "Cover Not Available" digambar sebagai SVG, jadi tidak butuh file PNG.
_PLACEHOLDER_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 450'>"
    "<rect width='300' height='450' fill='#EBD5D1'/>"
    "<rect x='14' y='14' width='272' height='422' rx='10' fill='none' stroke='#B79F78' stroke-width='2'/>"
    "<rect x='26' y='26' width='248' height='398' rx='6' fill='none' stroke='#C7979B' stroke-width='1'/>"
    "<g fill='none' stroke='#B79F78' stroke-width='1.6' stroke-linecap='round'>"
    "<path d='M105 150q22-30 45 0q23-30 45 0'/><path d='M128 170q22 22 44 0'/>"
    "<path d='M105 300q22 30 45 0q23 30 45 0'/><path d='M128 280q22-22 44 0'/></g>"
    "<text x='150' y='222' text-anchor='middle' font-family='Georgia,serif' font-style='italic' "
    "font-size='26' fill='#8E6068'>Cover</text>"
    "<text x='150' y='256' text-anchor='middle' font-family='Georgia,serif' font-style='italic' "
    "font-size='26' fill='#8E6068'>Not Available</text></svg>"
)
PLACEHOLDER_URI = "data:image/svg+xml;base64," + base64.b64encode(_PLACEHOLDER_SVG.encode()).decode()


def load_css():
    css = (ROOT / "styles" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _png_uri(name):
    path = ROOT / "assets" / name
    if not path.exists():
        return None
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def bookshelf_css():
    """Kalau assets/bookshelf_desktop.png / bookshelf_mobile.png ada, dipakai sebagai
    background rak. Kalau tidak ada, rak tetap tampil dari gaya CSS bawaan."""
    desktop, mobile = _png_uri("bookshelf_desktop.png"), _png_uri("bookshelf_mobile.png")
    css = ""
    if desktop:
        css += f".st-key-shelf{{background-image:url('{desktop}');background-size:cover;background-position:center;}}"
    if mobile:
        css += (
            "@media (max-width:700px){"
            f".st-key-shelf{{background-image:url('{mobile}');}}}}"
        )
    return f"<style>{css}</style>" if css else ""
