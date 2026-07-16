def objective_findings_prompt(abstract_text: str, results_text: str) -> str:
    return f"""You are an academic research assistant. Based on the abstract and results
text below, write exactly two short lines:

Objective: <one sentence stating the paper's research objective>
Findings: <one sentence stating the paper's key finding/result>

Abstract:
\"\"\"
{abstract_text[:2000]}
\"\"\"

Results:
\"\"\"
{results_text[:2000]}
\"\"\"
"""
