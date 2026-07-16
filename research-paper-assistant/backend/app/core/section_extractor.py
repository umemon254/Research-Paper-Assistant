"""
Splits raw paper text into labeled sections using heading-pattern matching.
This is a heuristic, rule-based approach (no LLM call needed) so it works
even in offline/demo mode. Common academic section headings are matched
case-insensitively.
"""

import re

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
    """
    Returns a dict of {section_type: content}.
    Falls back to putting everything under 'full_text' if no headings are found.
    """
    lines = raw_text.split("\n")
    matches = []  # (line_index, section_type)

    for i, line in enumerate(lines):
        clean = line.strip().lower().strip(":.# ")
        if not clean or len(clean) > 40:
            continue
        for section_type, keywords in SECTION_HEADINGS.items():
            if clean in keywords or any(clean == kw for kw in keywords):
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
            # if this section type appears more than once, append
            if section_type in sections:
                sections[section_type] += "\n" + content
            else:
                sections[section_type] = content

    return sections
