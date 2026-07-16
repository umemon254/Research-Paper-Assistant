def methodology_extraction_prompt(methodology_text: str) -> str:
    return f"""You are an academic research assistant. Read the methodology section below
and extract the following fields as a short structured summary:

- Research approach (qualitative/quantitative/mixed/experimental/etc.)
- Dataset(s) used
- Sample size (if mentioned)
- Tools/frameworks used
- Evaluation metrics used

Methodology text:
\"\"\"
{methodology_text[:3000]}
\"\"\"

Respond in a clear bullet-point format.
"""
