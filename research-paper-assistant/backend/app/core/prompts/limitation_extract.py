def limitation_extraction_prompt(limitations_text: str) -> str:
    return f"""You are an academic research assistant. Read the text below (which may come
from a Limitations, Discussion, or Conclusion/Future Work section) and extract
the specific limitations the authors acknowledge about their own study.

Text:
\"\"\"
{limitations_text[:3000]}
\"\"\"

Respond as a concise bullet-point list of limitations only. If no limitations
are explicitly stated, say "No explicit limitations stated."
"""
