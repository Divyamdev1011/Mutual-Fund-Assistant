import re
from typing import List, Dict


def clean_text(text: str) -> str:
    """Normalize whitespace and remove artifacts from extracted text."""
    text = text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def chunk_text(text: str, source: str, chunk_size: int = 100, overlap: int = 20) -> List[Dict[str, str]]:
    """Split a long text into smaller chunks, preserving source metadata."""
    # Split by sentences first for better semantic units
    sentences = re.split(r'(?<=[.!?])\s+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        # Fallback to word-based chunking
        words = text.split()
        if not words:
            return []
        chunks = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_words = words[start:end]
            chunk = " ".join(chunk_words).strip()
            if chunk and len(chunk) > 20:
                chunks.append({"text": chunk, "source": source})
            if end == len(words):
                break
            start += chunk_size - overlap
        return chunks
    
    # Sentence-based chunking for better semantic grouping
    chunks = []
    current_chunk = []
    current_word_count = 0
    
    for sentence in sentences:
        sentence_words = len(sentence.split())
        
        if current_word_count + sentence_words > chunk_size and current_chunk:
            # Save current chunk and start new one
            chunk_text = " ".join(current_chunk).strip()
            if len(chunk_text) > 20:
                chunks.append({"text": chunk_text, "source": source})
            # Keep some overlap
            current_chunk = current_chunk[-2:] if len(current_chunk) > 2 else current_chunk
            current_word_count = sum(len(s.split()) for s in current_chunk)
        
        current_chunk.append(sentence)
        current_word_count += sentence_words
    
    # Add final chunk
    if current_chunk:
        chunk_text = " ".join(current_chunk).strip()
        if len(chunk_text) > 20:
            chunks.append({"text": chunk_text, "source": source})
    
    return chunks


def build_chunks(sources: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Clean and chunk all loaded sources."""
    chunked = []
    for source in sources:
        text = clean_text(source.get("text", ""))
        source_name = source.get("source", "unknown")
        chunked.extend(chunk_text(text, source_name))
    return chunked
