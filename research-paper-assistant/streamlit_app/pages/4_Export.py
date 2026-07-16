import streamlit as st
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.api_calls import list_papers, export_word, export_excel

st.title("📥 Export Literature Review Table")

try:
    papers = list_papers()
except Exception as e:
    st.error(f"Could not reach backend API. Is it running? Error: {e}")
    papers = []

if not papers:
    st.info("Upload some papers first on the Upload page.")
else:
    options = {f"{p['paper_id']} - {p['title']}": p["paper_id"] for p in papers}
    selected = st.multiselect("Select papers to include in the export", list(options.keys()))

    if selected:
        paper_ids = [options[s] for s in selected]

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Generate Word (.docx)"):
                with st.spinner("Generating Word document..."):
                    try:
                        content = export_word(paper_ids)
                        st.download_button(
                            "⬇️ Download literature_review.docx",
                            data=content,
                            file_name="literature_review.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        )
                    except Exception as e:
                        st.error(f"Export failed: {e}")

        with col2:
            if st.button("Generate Excel (.xlsx)"):
                with st.spinner("Generating Excel file..."):
                    try:
                        content = export_excel(paper_ids)
                        st.download_button(
                            "⬇️ Download literature_review.xlsx",
                            data=content,
                            file_name="literature_review.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )
                    except Exception as e:
                        st.error(f"Export failed: {e}")
