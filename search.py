import re
import string
from typing import List, Dict, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


REFUSAL_KEYWORDS = [
    "should i invest",
    "best fund",
    "recommend",
    "good or bad",
    "buy or sell",
    "which fund",
    "advice",
    "suggest",
]

KEYWORD_MAPPINGS = {
    "expense ratio": ["expense ratio", "expense", "ratio", "ter", "total expense ratio"],
    "exit load": ["exit load", "exit", "load", "redemption", "withdrawal"],
    "sip": ["sip", "systematic investment plan", "minimum sip", "auto debit"],
    "elss": ["elss", "tax saver", "lock-in", "lock in", "tax saving"],
    "riskometer": ["riskometer", "risk", "volatility", "risk level"],
    "nav": ["nav", "net asset value"],
    "aum": ["aum", "assets under management"],
}


def normalize_query(query: str) -> str:
    """Normalize user query: lowercase, strip spaces, remove punctuation."""
    query = query.lower().strip()
    query = query.translate(str.maketrans('', '', string.punctuation))
    return query


def is_refusal_query(query: str) -> bool:
    """Detect whether the query asks for advice or recommendations."""
    text = normalize_query(query)
    return any(phrase in text for phrase in REFUSAL_KEYWORDS)


def extract_keywords(query: str) -> List[str]:
    """Extract relevant keywords from the query."""
    normalized = normalize_query(query)
    keywords = []

    for category, terms in KEYWORD_MAPPINGS.items():
        if any(term in normalized for term in terms):
            keywords.extend(terms)

    # Add individual words from query
    words = normalized.split()
    keywords.extend(words)

    return list(set(keywords))  # Remove duplicates


def keyword_match(query: str, chunks: List[Dict[str, str]]) -> Optional[Dict[str, str]]:
    """Try keyword-based matching as fallback."""
    keywords = extract_keywords(query)
    normalized_query = normalize_query(query)

    print(f"DEBUG: User query: '{query}'")
    print(f"DEBUG: Normalized query: '{normalized_query}'")
    print(f"DEBUG: Extracted keywords: {keywords}")

    best_match = None
    best_score = 0

    for chunk in chunks:
        chunk_text = chunk["text"].lower()
        score = 0

        # Exact phrase match gets highest score
        if normalized_query in chunk_text:
            score += 10

        # Keyword matches
        for keyword in keywords:
            if keyword in chunk_text:
                score += 1

        if score > best_score:
            best_score = score
            best_match = chunk

    print(f"DEBUG: Best keyword match score: {best_score}")
    if best_match:
        print(f"DEBUG: Matched chunk preview: {best_match['text'][:100]}...")

    return best_match if best_score > 0 else None


def build_search_index(chunks: List[Dict[str, str]]) -> Dict[str, object]:
    """Build a TF-IDF index for the provided text chunks."""
    texts = [chunk["text"] for chunk in chunks]
    vectorizer = TfidfVectorizer(stop_words="english")
    if texts:
        matrix = vectorizer.fit_transform(texts)
    else:
        matrix = None
    return {"vectorizer": vectorizer, "matrix": matrix, "chunks": chunks}


def top_match(query: str, index: Dict[str, object], top_n: int = 1) -> Optional[Dict[str, object]]:
    """Return the most relevant chunk for a query using multiple strategies."""
    chunks = index.get("chunks", [])
    matrix = index.get("matrix")
    vectorizer = index.get("vectorizer")

    if not chunks:
        return None

    normalized_query = normalize_query(query)

    # Strategy 1: TF-IDF similarity (original logic)
    if matrix is not None and vectorizer is not None:
        query_vec = vectorizer.transform([normalized_query])
        similarities = cosine_similarity(query_vec, matrix).flatten()
        best_index = similarities.argmax()
        best_score = similarities[best_index]

        if best_score > 0.1:  # Lower threshold for better matching
            chunk = chunks[best_index]
            print(f"DEBUG: TF-IDF match found with score {best_score:.3f}")
            return {"chunk": chunk, "score": float(best_score)}

    # Strategy 2: Keyword-based matching (fallback)
    keyword_match_chunk = keyword_match(query, chunks)
    if keyword_match_chunk:
        print("DEBUG: Using keyword-based match")
        return {"chunk": keyword_match_chunk, "score": 0.5}

    # Strategy 3: Partial text search (last resort)
    for chunk in chunks:
        if normalized_query in chunk["text"].lower():
            print("DEBUG: Using partial text match")
            return {"chunk": chunk, "score": 0.3}

    print("DEBUG: No match found")
    return None


def summarize_chunk_text(text: str, max_sentences: int = 3) -> str:
    """Trim text to a short factual answer of up to three sentences."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    selected = sentences[:max_sentences]
    return " ".join([s.strip() for s in selected if s.strip()])


def format_answer(chunk: Dict[str, str]) -> str:
    """Generate a concise factual answer directly from the retrieved chunk."""
    snippet = chunk["text"]
    answer = summarize_chunk_text(snippet, max_sentences=3)
    if not answer:
        answer = snippet[:300].strip()

    # Ensure the response is factual and grounded in the retrieved source
    return answer
