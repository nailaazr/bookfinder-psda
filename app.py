"""Book Finder — jalankan dengan:  streamlit run app.py"""
import streamlit as st

from utils.theme import load_css

st.set_page_config(page_title="Book Finder", page_icon="🎀", layout="wide")
load_css()

navigation = st.navigation([
    st.Page("pages/1_Home.py", title="Home"),
    st.Page("pages/2_Library.py", title="Library"),
    st.Page("pages/3_About.py", title="About"),
    st.Page("pages/4_Your_Activity.py", title="Your Activity"),
])
navigation.run()
