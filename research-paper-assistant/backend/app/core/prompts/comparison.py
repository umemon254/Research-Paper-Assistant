def comparison_prompt(papers_data: list) -> str:
    """
    papers_data: list of dicts like
      {"title": ..., "methodology_summary": ..., "limitation_summary": ...}
    """
    blocks = []
    for i, p in enumerate(papers_data, start=1):
        blocks.append(
            f"Paper {i}: {p.get('title', 'Untitled')}\n"
            f"Methodology: {p.get('methodology_summary', 'N/A')}\n"
            f"Limitations: {p.get('limitation_summary', 'N/A')}\n"
        )
    joined = "\n".join(blocks)

    return f"""You are an academic research assistant. Compare the methodology and
limitations of the following papers. Highlight:
1. Key similarities in approach
2. Key differences in approach
3. Common limitations shared across multiple papers

Papers:
{joined}

Respond in clear sections with headings: Similarities, Differences, Common Limitations.
"""
