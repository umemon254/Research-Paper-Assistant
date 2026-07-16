"""
Generates (or reuses cached) methodology, limitation, objective, and findings
summaries for a single paper. Summaries are cached in the `summaries` table
so re-running Compare/Gaps/Export on the same papers doesn't re-call the LLM
unnecessarily.
"""

from app import crud
from app.core.llm_client import call_llm
from app.core.prompts.methodology_extract import methodology_extraction_prompt
from app.core.prompts.objective_findings import objective_findings_prompt

# Reuse the limitation extraction prompt's wording inline here to avoid an
# extra prompts file for a single short template.
def _limitation_prompt(limitations_text: str) -> str:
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


def get_paper_summary_bundle(db, paper_id: int) -> dict:
    paper = crud.get_paper(db, paper_id)
    if not paper:
        raise ValueError(f"Paper {paper_id} not found")

    existing = {s.summary_type: s.content for s in crud.get_summaries(db, paper_id)}

    if "methodology_summary" not in existing:
        method_sections = crud.get_sections_by_type(db, paper_id, "methodology")
        text = method_sections[0].content if method_sections else "No methodology section found."
        summary = call_llm(methodology_extraction_prompt(text))
        crud.add_summary(db, paper_id, "methodology_summary", summary)
        existing["methodology_summary"] = summary

    if "limitation_summary" not in existing:
        limit_sections = crud.get_sections_by_type(db, paper_id, "limitations")
        text = limit_sections[0].content if limit_sections else "No limitations section found."
        summary = call_llm(_limitation_prompt(text))
        crud.add_summary(db, paper_id, "limitation_summary", summary)
        existing["limitation_summary"] = summary

    if "objective_findings" not in existing:
        abstract_sections = crud.get_sections_by_type(db, paper_id, "abstract")
        results_sections = crud.get_sections_by_type(db, paper_id, "results")
        abstract_text = abstract_sections[0].content if abstract_sections else ""
        results_text = results_sections[0].content if results_sections else ""
        raw = call_llm(objective_findings_prompt(abstract_text, results_text))
        crud.add_summary(db, paper_id, "objective_findings", raw)
        existing["objective_findings"] = raw

    objective, findings = _split_objective_findings(existing.get("objective_findings", ""))

    return {
        "paper_id": paper.paper_id,
        "title": paper.title,
        "authors": paper.authors,
        "year": paper.year,
        "citation_count": paper.citation_count,
        "methodology_summary": existing["methodology_summary"],
        "limitation_summary": existing["limitation_summary"],
        "objective": objective,
        "findings": findings,
    }


def _split_objective_findings(raw: str) -> tuple:
    objective, findings = "", ""
    for line in raw.split("\n"):
        line = line.strip()
        if line.lower().startswith("objective:"):
            objective = line.split(":", 1)[1].strip()
        elif line.lower().startswith("findings:"):
            findings = line.split(":", 1)[1].strip()
    if not objective and not findings:
        # offline mode / unparsed output - just show the raw text in objective
        objective = raw
    return objective, findings
