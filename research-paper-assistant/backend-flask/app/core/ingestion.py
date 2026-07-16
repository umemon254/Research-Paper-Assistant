"""
The full pipeline for turning a saved PDF file into a stored Paper record:
  1. Extract raw text (PyMuPDF)
  2. Extract metadata: title, authors, year (heuristic) + citation count
     (optional Semantic Scholar lookup)
  3. Split into sections (Abstract, Methodology, Limitations, etc.)
  4. Store the Paper + Section rows in the relational DB
  5. Split the limitations/future-work text into individual statements,
     embed each one, and store them in both the relational DB (for display)
     and the vector database (for later cross-paper clustering)
  6. Split the FULL text into overlapping chunks, embed each one, and store
     them for later retrieval by the "Chat with your papers" feature

Shared by both the direct file-upload route and the fetch-by-link route so
both entry points get identical processing.
"""

from app import crud
from app.core.pdf_parser import extract_text_from_pdf, get_first_page_text
from app.core.section_extractor import extract_sections, split_into_statements
from app.core.metadata_extractor import extract_title, extract_year, extract_authors, lookup_citation_count
from app.core.embeddings import embed_text
from app.core.vector_store import add_limitation_vector, add_chunk_vector
from app.core.chunking import chunk_text


def ingest_pdf(db, file_path: str, source_type: str = "upload", source_url: str = None) -> dict:
    raw_text = extract_text_from_pdf(file_path)
    first_page = get_first_page_text(file_path)

    title = extract_title(first_page)
    year = extract_year(first_page)
    authors = extract_authors(first_page, title)

    sections = extract_sections(raw_text)

    paper = crud.create_paper(
        db,
        title=title,
        file_path=file_path,
        authors=authors,
        year=year,
        source_type=source_type,
        source_url=source_url,
    )

    for section_type, content in sections.items():
        crud.add_section(db, paper.paper_id, section_type, content)

    # Best-effort citation count lookup - never blocks ingestion on failure
    citation_info = lookup_citation_count(title)
    if citation_info:
        crud.set_citation_count(db, paper.paper_id, citation_info.get("citation_count"))
        if not year and citation_info.get("year"):
            paper.year = citation_info["year"]
            db.commit()

    # Extract, embed, and store individual limitation statements
    limitations_text = sections.get("limitations") or sections.get("conclusion", "")
    statements = split_into_statements(limitations_text) if limitations_text else []
    for statement in statements:
        lim = crud.add_limitation(db, paper.paper_id, statement)
        embedding = embed_text(statement)
        add_limitation_vector(lim.limitation_id, paper.paper_id, statement, embedding)

    # Chunk the full text, embed each chunk, store for the chat/RAG feature
    chunks = chunk_text(raw_text)
    for i, chunk_content in enumerate(chunks):
        chunk = crud.add_chunk(db, paper.paper_id, i, chunk_content)
        embedding = embed_text(chunk_content)
        add_chunk_vector(chunk.chunk_id, paper.paper_id, chunk_content, embedding)

    return {
        "paper_id": paper.paper_id,
        "title": paper.title,
        "authors": paper.authors,
        "year": paper.year,
        "citation_count": paper.citation_count,
        "sections_found": list(sections.keys()),
        "limitations_extracted": len(statements),
        "chunks_indexed": len(chunks),
    }
