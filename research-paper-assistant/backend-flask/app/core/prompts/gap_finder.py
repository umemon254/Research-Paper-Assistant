def gap_finder_prompt(papers_data: list, common_limitations: list = None) -> str:
    blocks = []
    for i, p in enumerate(papers_data, start=1):
        blocks.append(
            f"Paper {i}: {p.get('title', 'Untitled')}\n"
            f"Methodology: {p.get('methodology_summary', 'N/A')}\n"
            f"Limitations: {p.get('limitation_summary', 'N/A')}\n"
        )
    joined = "\n".join(blocks)

    common_block = ""
    if common_limitations:
        lines = [f"- {c['representative']} (shared by {c['count']} statement(s))" for c in common_limitations[:5]]
        common_block = "\nMost common limitations across these papers (from clustering analysis):\n" + "\n".join(lines) + "\n"

    return f"""You are an academic research advisor helping a student find a research gap.
Based on the methodologies and limitations of the following papers, suggest 3-5
candidate research directions that are NOT already well-covered by these papers.

IMPORTANT: Frame these as "candidate directions worth investigating further" rather
than guaranteed novel contributions, since a full literature search is needed to
confirm true novelty.

Papers:
{joined}
{common_block}
Respond as a numbered list of candidate research directions, each with a one-line
justification based on the gaps observed above.
"""
