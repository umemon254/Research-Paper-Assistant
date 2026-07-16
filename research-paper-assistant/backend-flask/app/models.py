from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Paper(Base):
    __tablename__ = "papers"

    paper_id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="Untitled")
    authors = Column(String, nullable=True)          # comma-separated, best-effort extraction
    year = Column(Integer, nullable=True)
    citation_count = Column(Integer, nullable=True)  # from Semantic Scholar, best-effort
    source_type = Column(String, default="upload")   # "upload" or "link"
    source_url = Column(String, nullable=True)
    file_path = Column(String)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    sections = relationship("Section", back_populates="paper", cascade="all, delete-orphan")
    summaries = relationship("Summary", back_populates="paper", cascade="all, delete-orphan")
    limitations = relationship("Limitation", back_populates="paper", cascade="all, delete-orphan")
    chunks = relationship("PaperChunk", back_populates="paper", cascade="all, delete-orphan")


class Section(Base):
    __tablename__ = "sections"

    section_id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.paper_id"))
    section_type = Column(String)   # abstract, methodology, limitations, results, etc.
    content = Column(Text)

    paper = relationship("Paper", back_populates="sections")


class Summary(Base):
    __tablename__ = "summaries"

    summary_id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.paper_id"))
    summary_type = Column(String)   # methodology_summary, limitation_summary, objective, findings
    content = Column(Text)

    paper = relationship("Paper", back_populates="summaries")


class Limitation(Base):
    """
    Individual limitation statements extracted per paper, stored separately
    (not just as one blob) so they can each be embedded and clustered across
    papers in the vector store.
    """
    __tablename__ = "limitations"

    limitation_id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.paper_id"))
    statement = Column(Text)

    paper = relationship("Paper", back_populates="limitations")


class PaperChunk(Base):
    """
    A paper's full text split into overlapping chunks, each embedded and
    stored in the vector database. Used by the "Chat with your papers"
    feature to retrieve the most relevant passages for a user's question
    (retrieval-augmented generation) instead of feeding the entire paper
    into every LLM call.
    """
    __tablename__ = "paper_chunks"

    chunk_id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.paper_id"))
    chunk_index = Column(Integer)
    content = Column(Text)

    paper = relationship("Paper", back_populates="chunks")
