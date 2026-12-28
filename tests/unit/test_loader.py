from pathlib import Path

from curo.rag.loader import load_knowledge_base

KB_DIR = Path(__file__).resolve().parents[2] / "data" / "knowledge_base"


def test_loads_all_14_knowledge_base_files():
    docs = load_knowledge_base(KB_DIR)
    sources = {d.source for d in docs}

    assert len(docs) == 14
    assert len(sources) == 14
    assert ".gitkeep" not in sources
    assert all(d.content for d in docs)


def test_markdown_frontmatter_extracted_and_stripped():
    docs = load_knowledge_base(KB_DIR)
    cancel_doc = next(d for d in docs if d.source == "cancellation_policy.md")

    assert cancel_doc.page_spans == []
    assert cancel_doc.metadata["doc_type"] == "policy"
    assert cancel_doc.metadata["version"] == "2.0"
    assert not cancel_doc.content.startswith("---")


def test_pdf_merged_with_page_spans_and_tables():
    docs = load_knowledge_base(KB_DIR)
    shipping = next(d for d in docs if d.source == "shipping_delivery_rate_card.pdf")

    assert len(shipping.page_spans) == 2
    p1, p2 = shipping.page_spans

    assert "| City Tier |" in shipping.content[p1.start : p1.end]
    assert "Rs. 99 flat" in shipping.content[p2.start : p2.end]

    assert shipping.pages_for_span(p1.start, p1.end) == [1]
    assert shipping.pages_for_span(p2.start, p2.end) == [2]
    assert shipping.pages_for_span(p1.end - 20, p2.start + 20) == [1, 2]
