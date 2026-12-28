from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pdfplumber
import yaml


@dataclass
class PageSpan:
    page: int
    start: int
    end: int


@dataclass
class Document:
    content: str
    source: str
    page_spans: list[PageSpan] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def pages_for_span(self, start: int, end: int) -> list[int]:
        return [span.page for span in self.page_spans if span.start < end and span.end > start]


def _split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---"):
        return {}, text

    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text

    meta = yaml.safe_load(parts[1]) or {}
    body = parts[2].lstrip("\r\n")
    return meta, body


def _table_to_markdown(rows: list[list[str | None]]) -> str:
    cleaned = [
        [" ".join((cell or "").split()) for cell in row]
        for row in rows
        if any(cell and cell.strip() for cell in row)
    ]
    if not cleaned:
        return ""

    header = cleaned[0]
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(["---"] * len(header)) + " |",
    ]
    for row in cleaned[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def _extract_pdf_page(page: pdfplumber.page.Page) -> str:
    tables = sorted(page.find_tables(), key=lambda t: t.bbox[1])
    if not tables:
        return (page.extract_text() or "").strip()

    sections: list[str] = []
    cursor_y = 0.0

    for table in tables:
        _, top, _, bottom = table.bbox
        if top > cursor_y:
            above = page.crop((0, cursor_y, page.width, top)).extract_text()
            if above and above.strip():
                sections.append(above.strip())

        md_table = _table_to_markdown(table.extract())
        if md_table:
            sections.append(md_table)

        cursor_y = max(cursor_y, bottom)

    if cursor_y < page.height:
        below = page.crop((0, cursor_y, page.width, page.height)).extract_text()
        if below and below.strip():
            sections.append(below.strip())

    return "\n\n".join(sections)


def load_markdown(path: Path) -> Document:
    raw = path.read_text(encoding="utf-8")
    meta, body = _split_frontmatter(raw)
    meta["file_type"] = "md"
    return Document(content=body.strip(), source=path.name, metadata=meta)


def load_text(path: Path) -> Document:
    text = path.read_text(encoding="utf-8").strip()
    return Document(content=text, source=path.name, metadata={"file_type": "txt"})


def load_pdf(path: Path) -> Document:
    parts: list[str] = []
    page_spans: list[PageSpan] = []
    offset = 0

    with pdfplumber.open(path) as pdf:
        total_pages = len(pdf.pages)
        for idx, page in enumerate(pdf.pages, start=1):
            text = _extract_pdf_page(page)
            if not text:
                continue
            if parts:
                offset += 2
            start = offset
            end = start + len(text)
            page_spans.append(PageSpan(page=idx, start=start, end=end))
            parts.append(text)
            offset = end

    return Document(
        content="\n\n".join(parts),
        source=path.name,
        page_spans=page_spans,
        metadata={"file_type": "pdf", "total_pages": total_pages},
    )


Loader = Callable[[Path], Document]

LOADERS: dict[str, Loader] = {
    ".md": load_markdown,
    ".txt": load_text,
    ".pdf": load_pdf,
}


def load_knowledge_base(directory: Path) -> list[Document]:
    docs: list[Document] = []
    for path in sorted(directory.iterdir()):
        loader = LOADERS.get(path.suffix.lower())
        if path.is_file() and loader:
            doc = loader(path)
            if doc.content:
                docs.append(doc)
    return docs
