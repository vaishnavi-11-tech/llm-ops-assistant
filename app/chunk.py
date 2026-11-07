"""Split markdown runbooks into overlapping chunks for retrieval."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    text: str


def load_runbooks(folder: Path) -> list[tuple[str, str, str]]:
    """Return (doc_id, title, body) for every markdown file in folder."""
    docs = []
    for path in sorted(folder.glob("*.md")):
        raw = path.read_text(encoding="utf-8").strip()
        lines = raw.splitlines()
        title = lines[0].lstrip("# ").strip() if lines else path.stem
        body = "\n".join(lines[1:]).strip()
        docs.append((path.stem, title, body))
    return docs


def chunk_text(text: str, size: int = 500, overlap: int = 80) -> list[str]:
    """Split on paragraph boundaries, then pack paragraphs up to size characters."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return []

    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if len(candidate) <= size:
            current = candidate
            continue
        if current:
            chunks.append(current)
        if len(paragraph) <= size:
            current = paragraph
            continue
        start = 0
        while start < len(paragraph):
            end = min(start + size, len(paragraph))
            chunks.append(paragraph[start:end].strip())
            if end == len(paragraph):
                break
            start = max(end - overlap, start + 1)
        current = ""
    if current:
        chunks.append(current)
    return chunks


def build_chunks(folder: Path, size: int = 500, overlap: int = 80) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc_id, title, body in load_runbooks(folder):
        for index, text in enumerate(chunk_text(f"{title}\n\n{body}", size, overlap)):
            chunks.append(
                Chunk(
                    chunk_id=f"{doc_id}-{index}",
                    doc_id=doc_id,
                    title=title,
                    text=text,
                )
            )
    return chunks
