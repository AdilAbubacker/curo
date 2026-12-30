from dataclasses import dataclass, field
from typing import Any

from curo.rag.loader import Document

SEPARATORS = ("\n\n", "\n", ". ", " ")


@dataclass
class Chunk:
    content: str
    source: str
    pages: list[int] = field(default_factory=list)
    chunk_index: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


def _trim_span(text: str, start: int, end: int) -> tuple[int, int] | None:
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    return (start, end) if start < end else None


def _split_spans(
    text: str,
    start: int,
    end: int,
    chunk_size: int,
    separators: tuple[str, ...],
) -> list[tuple[int, int]]:
    trimmed = _trim_span(text, start, end)
    if trimmed is None:
        return []
    start, end = trimmed

    if end - start <= chunk_size:
        return [(start, end)]

    if not separators:
        return [
            span
            for pos in range(start, end, chunk_size)
            if (span := _trim_span(text, pos, min(pos + chunk_size, end))) is not None
        ]

    sep, rest = separators[0], separators[1:]
    if sep not in text[start:end]:
        return _split_spans(text, start, end, chunk_size, rest)

    keep_period = sep == ". "
    spans: list[tuple[int, int]] = []
    pos = start

    while pos < end:
        idx = text.find(sep, pos, end)
        if idx == -1:
            seg_end = end
            next_pos = end
        else:
            seg_end = idx + 1 if keep_period else idx
            next_pos = idx + len(sep)

        spans.extend(_split_spans(text, pos, seg_end, chunk_size, rest))
        pos = next_pos

    return spans


def _snap_to_word_start(text: str, pos: int, limit: int) -> int:
    if pos > 0 and not text[pos - 1].isspace():
        while pos < limit and not text[pos].isspace():
            pos += 1
    while pos < limit and text[pos].isspace():
        pos += 1
    return pos


def _merge_spans(
    text: str,
    spans: list[tuple[int, int]],
    chunk_size: int,
    overlap: int,
) -> list[tuple[int, int]]:
    if not spans:
        return []

    chunks: list[tuple[int, int]] = []
    i = 0
    chunk_start = spans[0][0]

    while i < len(spans):
        chunk_end = spans[i][1]
        j = i + 1
        while j < len(spans) and spans[j][1] - chunk_start <= chunk_size:
            chunk_end = spans[j][1]
            j += 1

        chunks.append((chunk_start, chunk_end))
        if j >= len(spans):
            break

        next_start, next_end = spans[j]
        min_start = max(chunk_start + 1, chunk_end - overlap, next_end - chunk_size)
        if min_start < chunk_end:
            chunk_start = _snap_to_word_start(text, min_start, next_start)
        else:
            chunk_start = next_start
        i = j

    return chunks


def chunk_document(doc: Document, chunk_size: int = 800, overlap: int = 150) -> list[Chunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and < chunk_size")

    spans = _split_spans(doc.content, 0, len(doc.content), chunk_size, SEPARATORS)
    merged = _merge_spans(doc.content, spans, chunk_size, overlap)

    return [
        Chunk(
            content=doc.content[start:end],
            source=doc.source,
            pages=doc.pages_for_span(start, end),
            chunk_index=idx,
            metadata=dict(doc.metadata),
        )
        for idx, (start, end) in enumerate(merged)
    ]


def chunk_documents(
    docs: list[Document],
    chunk_size: int = 800,
    overlap: int = 150,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in docs:
        chunks.extend(chunk_document(doc, chunk_size=chunk_size, overlap=overlap))
    return chunks
