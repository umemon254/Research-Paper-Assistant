"""
Splits a paper's full raw text into overlapping chunks for retrieval-
augmented generation (the "Chat with your papers" feature). Overlap ensures
a sentence split across a chunk boundary isn't lost from both sides.
"""

CHUNK_SIZE = 1200        # characters per chunk
CHUNK_OVERLAP = 200      # characters of overlap between consecutive chunks


def chunk_text(text: str) -> list:
    text = text.strip()
    if not text:
        return []

    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + CHUNK_SIZE, text_len)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == text_len:
            break
        start = end - CHUNK_OVERLAP

    return chunks
