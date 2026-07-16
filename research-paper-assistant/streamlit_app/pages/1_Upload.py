import streamlit as st
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.api_calls import upload_paper, list_papers

st.title("📤 Upload Papers")

uploaded_files = st.file_uploader("Upload one or more PDF papers", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    if st.button("Process Uploaded Papers"):
        for f in uploaded_files:
            with st.spinner(f"Processing {f.name}..."):
                try:
                    result = upload_paper(f.getvalue(), f.name)
                    st.success(f"✅ {f.name} → Paper ID {result['paper_id']} | Title: {result['title']}")
                    st.caption(f"Sections detected: {', '.join(result['sections_found'])}")
                except Exception as e:
                    st.error(f"Failed to process {f.name}: {e}")

st.divider()
st.subheader("📄 Existing Papers")

try:
    papers = list_papers()
    if papers:
        for p in papers:
            st.write(f"**ID {p['paper_id']}**: {p['title']}")
    else:
        st.info("No papers uploaded yet.")
except Exception as e:
    st.error(f"Could not reach backend API. Is it running? Error: {e}")
