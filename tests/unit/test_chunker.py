from pathlib import Path

import pytest

from curo.rag.chunker import chunk_document, chunk_documents
from curo.rag.loader import Document, PageSpan, load_knowledge_base

KB_DIR = Path(__file__).resolve().parents[2] / "data" / "knowledge_base"


def test_short_document_becomes_single_chunk():
    doc = Document(content="Short policy text.", source="short.md", metadata={"doc_type": "policy"})
    chunks = chunk_document(doc, chunk_size=200, overlap=50)

    assert len(chunks) == 1
    assert chunks[0].content == "Short policy text."
    assert chunks[0].chunk_index == 0
    assert chunks[0].pages == []
    assert chunks[0].metadata == {"doc_type": "policy"}


def test_long_document_respects_size_and_overlaps():
    paragraphs = [f"Paragraph {i}. " + ("medicine return policy " * 12) for i in range(6)]
    doc = Document(content="\n\n".join(paragraphs), source="long.md")

    chunks = chunk_document(doc, chunk_size=400, overlap=100)

    assert len(chunks) > 2
    assert all(len(c.content) <= 400 for c in chunks)
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))

    for prev, curr in zip(chunks, chunks[1:]):
        tail_words = prev.content.split()[-5:]
        assert " ".join(tail_words) in curr.content


def test_pdf_chunks_preserve_exact_and_cross_page_numbers():
    p1 = "Page one content. " * 25
    p2 = "Page two content. " * 25
    content = f"{p1}\n\n{p2}"
    doc = Document(
        content=content,
        source="sample.pdf",
        page_spans=[
            PageSpan(page=1, start=0, end=len(p1)),
            PageSpan(page=2, start=len(p1) + 2, end=len(content)),
        ],
    )

    chunks = chunk_document(doc, chunk_size=350, overlap=80)

    assert chunks[0].pages == [1]
    assert chunks[-1].pages == [2]
    assert any(c.pages == [1, 2] for c in chunks)


def test_invalid_params_raise():
    doc = Document(content="Hello", source="a.md")
    with pytest.raises(ValueError):
        chunk_document(doc, chunk_size=0)
    with pytest.raises(ValueError):
        chunk_document(doc, chunk_size=100, overlap=100)


def test_chunks_full_knowledge_base():
    docs = load_knowledge_base(KB_DIR)
    chunks = chunk_documents(docs, chunk_size=800, overlap=150)

    assert len(chunks) > len(docs)
    assert all(0 < len(c.content) <= 800 for c in chunks)

    pdf_chunks = [c for c in chunks if c.source.endswith(".pdf")]
    assert all(c.pages for c in pdf_chunks)
