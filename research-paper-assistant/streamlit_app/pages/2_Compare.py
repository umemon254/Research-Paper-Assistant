import streamlit as st
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.api_calls import list_papers, compare_papers

st.title("🔍 Compare Papers")

try:
    papers = list_papers()
except Exception as e:
    st.error(f"Could not reach backend API. Is it running? Error: {e}")
    papers = []

if not papers:
    st.info("Upload some papers first on the Upload page.")
else:
    options = {f"{p['paper_id']} - {p['title']}": p["paper_id"] for p in papers}
    selected = st.multiselect("Select 2 or more papers to compare", list(options.keys()))

    if st.button("Compare") and len(selected) >= 2:
        paper_ids = [options[s] for s in selected]
        with st.spinner("Comparing papers..."):
            try:
                result = compare_papers(paper_ids)

                st.subheader("📊 Side-by-Side Summary")
                for p in result["papers"]:
                    with st.expander(p["title"]):
                        st.markdown("**Methodology Summary:**")
                        st.write(p["methodology_summary"])
                        st.markdown("**Limitations Summary:**")
                        st.write(p["limitation_summary"])

                st.subheader("🧩 Comparison Analysis")
                st.write(result["comparison"])
            except Exception as e:
                st.error(f"Comparison failed: {e}")
    elif len(selected) == 1:
        st.warning("Please select at least 2 papers to compare.")
