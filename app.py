"""My Little Library — jalankan dengan:  streamlit run app.py"""
import streamlit as st

from utils.theme import load_css

st.set_page_config(page_title="My Little Library", page_icon="🎀", layout="wide")
load_css()

navigation = st.navigation(
    [
        st.Page("pages/1_Home.py", title="Home", icon=":material/home:", default=True),
        st.Page("pages/2_Library.py", title="Library", icon=":material/menu_book:"),
        st.Page("pages/3_About.py", title="About", icon=":material/info:"),
    ],
    position="top",
)
navigation.run()
