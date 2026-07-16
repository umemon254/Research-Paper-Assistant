import streamlit as st

st.set_page_config(page_title="Research Paper Comparison Assistant", page_icon="📚", layout="wide")

st.title("📚 Research Paper Comparison Assistant")

st.markdown(
    """
Welcome! This tool helps students compare multiple research papers, extract
methodology and limitations, find candidate research gaps, and export a
literature review table.

**Use the sidebar to navigate:**
1. **Upload** — add your PDF papers
2. **Compare** — compare methodology & limitations across papers
3. **Gap Finder** — get candidate research gap suggestions
4. **Export** — download a literature review table (Word/Excel)

---
**Before you start:** make sure the backend API is running.
```
cd backend
uvicorn app.main:app --reload
```
The API should be available at `http://localhost:8000`.
"""
)
