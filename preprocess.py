import re
from typing import List, Dict


def clean_text(text: str) -> str:
    """Normalize whitespace and remove artifacts from extracted text."""
    text = text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def chunk_text(text: str, source: str, chunk_size: int = 250, overlap: int = 50) -> List[Dict[str, str]]:
    """Split a long text into smaller chunks, preserving source metadata."""
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk_words = words[start:end]
        chunk = " ".join(chunk_words).strip()
        if chunk:
            chunks.append({"text": chunk, "source": source})
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks


def build_chunks(sources: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Clean and chunk all loaded sources."""
    chunked = []
    for source in sources:
        text = clean_text(source.get("text", ""))
        source_name = source.get("source", "unknown")
        chunked.extend(chunk_text(text, source_name))
    return chunked
