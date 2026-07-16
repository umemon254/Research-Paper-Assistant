"""
Splits raw paper text into labeled sections using heading-pattern matching.
Rule-based (no LLM call needed) so it works offline and is fast/deterministic.
"""

SECTION_HEADINGS = {
    "abstract": ["abstract"],
    "introduction": ["introduction"],
    "methodology": ["methodology", "methods", "materials and methods", "approach"],
    "results": ["results", "findings", "experiments", "evaluation"],
    "discussion": ["discussion"],
    "limitations": ["limitations", "limitation", "threats to validity"],
    "conclusion": ["conclusion", "conclusions", "future work"],
    "references": ["references", "bibliography"],
}


def extract_sections(raw_text: str) -> dict:
    lines = raw_text.split("\n")
    matches = []

    for i, line in enumerate(lines):
        clean = line.strip().lower().strip(":.# ")
        if not clean or len(clean) > 40:
            continue
        for section_type, keywords in SECTION_HEADINGS.items():
            if clean in keywords:
                matches.append((i, section_type))
                break

    if not matches:
        return {"full_text": raw_text}

    sections = {}
    for idx, (line_no, section_type) in enumerate(matches):
        start = line_no + 1
        end = matches[idx + 1][0] if idx + 1 < len(matches) else len(lines)
        content = "\n".join(lines[start:end]).strip()
        if content:
            if section_type in sections:
                sections[section_type] += "\n" + content
            else:
                sections[section_type] = content

    return sections


def split_into_statements(section_text: str) -> list:
    """
    Splits a limitations/future-work section into individual candidate
    statements (roughly sentence- or bullet-level), used so each limitation
    can be embedded and clustered separately rather than as one big blob.
    """
    import re

    # Split on bullet markers or sentence boundaries
    raw_parts = re.split(r"(?:\n[-•*]\s*)|(?<=[.!?])\s+(?=[A-Z])", section_text)
    statements = [p.strip(" -•*\n") for p in raw_parts if p and len(p.strip()) > 15]
    return statements
