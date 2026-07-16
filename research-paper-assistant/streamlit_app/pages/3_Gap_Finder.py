import streamlit as st
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.api_calls import list_papers, find_gaps

st.title("🧭 Research Gap Finder")

st.caption(
    "Suggestions below are candidate directions worth investigating further, "
    "based only on the papers you've uploaded — not a guarantee of true novelty. "
    "Always cross-check with a full literature search."
)

try:
    papers = list_papers()
except Exception as e:
    st.error(f"Could not reach backend API. Is it running? Error: {e}")
    papers = []

if not papers:
    st.info("Upload some papers first on the Upload page.")
else:
    options = {f"{p['paper_id']} - {p['title']}": p["paper_id"] for p in papers}
    selected = st.multiselect("Select papers to analyze for research gaps", list(options.keys()))

    if st.button("Find Research Gaps") and selected:
        paper_ids = [options[s] for s in selected]
        with st.spinner("Analyzing papers for candidate research gaps..."):
            try:
                result = find_gaps(paper_ids)
                st.subheader("💡 Candidate Research Directions")
                st.write(result["research_gaps"])
            except Exception as e:
                st.error(f"Gap analysis failed: {e}")
