from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base

# many-to-many association: papers <-> authors
paper_authors = Table(
    "paper_authors",
    Base.metadata,
    Column("paper_id", Integer, ForeignKey("papers.paper_id")),
    Column("author_id", Integer, ForeignKey("authors.author_id")),
)


class Paper(Base):
    __tablename__ = "papers"

    paper_id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="Untitled")
    year = Column(Integer, nullable=True)
    file_path = Column(String)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    authors = relationship("Author", secondary=paper_authors, back_populates="papers")
    sections = relationship("Section", back_populates="paper")
    summaries = relationship("Summary", back_populates="paper")
    citations = relationship("Citation", back_populates="paper")


class Author(Base):
    __tablename__ = "authors"

    author_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)

    papers = relationship("Paper", secondary=paper_authors, back_populates="authors")


class Section(Base):
    __tablename__ = "sections"

    section_id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.paper_id"))
    section_type = Column(String)  # abstract, methodology, limitations, results, etc.
    content = Column(Text)

    paper = relationship("Paper", back_populates="sections")


class Summary(Base):
    __tablename__ = "summaries"

    summary_id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.paper_id"))
    summary_type = Column(String)  # methodology_summary, limitation_summary, etc.
    content = Column(Text)

    paper = relationship("Paper", back_populates="summaries")


class Citation(Base):
    __tablename__ = "citations"

    citation_id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.paper_id"))
    cited_title = Column(String)
    cited_author = Column(String)
    cited_year = Column(Integer, nullable=True)

    paper = relationship("Paper", back_populates="citations")
