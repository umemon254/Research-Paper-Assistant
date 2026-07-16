def chat_answer_prompt(question: str, retrieved_chunks: list) -> str:
    """
    retrieved_chunks: list of {"content": str, "paper_title": str}
    """
    context_blocks = []
    for i, chunk in enumerate(retrieved_chunks, start=1):
        context_blocks.append(
            f"[Excerpt {i} - from \"{chunk['paper_title']}\"]\n{chunk['content']}"
        )
    context = "\n\n".join(context_blocks)

    return f"""You are an academic research assistant. Answer the question below using
ONLY the excerpts provided from the user's uploaded papers. If the excerpts
don't contain enough information to answer confidently, say so plainly
rather than guessing or using outside knowledge.

When you use information from an excerpt, mention which paper it came from
by title.

Excerpts:
\"\"\"
{context}
\"\"\"

Question: {question}

Answer:
"""
