import os
import re
from typing import List, Dict
from PyPDF2 import PdfReader


def extract_text_from_pdf(pdf_path: str) -> str:
    """Read all text content from a PDF file with improved extraction."""
    text = []
    try:
        reader = PdfReader(pdf_path)
        for page_num, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text.append(page_text)
            except Exception:
                # Skip pages that fail to extract
                continue
    except Exception as exc:
        print(f"Warning: Failed to read PDF {pdf_path}: {exc}")
        return ""
    
    extracted = "\n".join(text)
    if extracted:
        print(f"Successfully extracted {len(extracted)} characters from {os.path.basename(pdf_path)}")
    return extracted


def load_local_pdfs(folder_path: str) -> List[Dict[str, str]]:
    """Load all PDF files from a local folder and return raw text with source metadata."""
    pdf_sources = []
    if not os.path.isdir(folder_path):
        return pdf_sources

    print(f"\nLoading PDFs from {folder_path}...")
    pdf_files = [f for f in sorted(os.listdir(folder_path)) if f.lower().endswith(".pdf")]
    print(f"Found {len(pdf_files)} PDF files")
    
    for filename in pdf_files:
        pdf_path = os.path.join(folder_path, filename)
        raw_text = extract_text_from_pdf(pdf_path)
        if raw_text.strip():
            pdf_sources.append({"text": raw_text, "source": filename})
        else:
            print(f"Warning: No text extracted from {filename}")
    
    print(f"Successfully loaded {len(pdf_sources)} PDFs\n")
    return pdf_sources


def load_url_sources(urls: List[str]) -> List[Dict[str, str]]:
    """Fetch text from URLs and return it as source chunks if requests is installed."""
    try:
        import requests
    except ImportError:
        return []

    url_sources = []
    for url in urls:
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # First, try to extract text content more intelligently
                text = response.text

                # Remove script and style elements
                text = re.sub(r'<script[^>]*>.*?</script>', ' ', text, flags=re.DOTALL | re.IGNORECASE)
                text = re.sub(r'<style[^>]*>.*?</style>', ' ', text, flags=re.DOTALL | re.IGNORECASE)

                # Remove HTML tags
                cleaned = re.sub(r"<[^>]+>", " ", text)

                # Clean up whitespace
                cleaned = re.sub(r"\s+", " ", cleaned).strip()

                # Remove common web artifacts
                cleaned = re.sub(r'&[a-zA-Z0-9#]+;', ' ', cleaned)  # HTML entities
                cleaned = re.sub(r'[^\x00-\x7F]+', ' ', cleaned)  # Non-ASCII characters

                # Try to extract meaningful content (look for content between headers)
                # This is a simple heuristic to get better content
                lines = cleaned.split('. ')
                meaningful_lines = []
                for line in lines:
                    line = line.strip()
                    if len(line) > 20 and not any(skip in line.lower() for skip in ['css', 'javascript', 'function', 'var ', 'const ', 'let ']):
                        meaningful_lines.append(line)

                final_text = '. '.join(meaningful_lines[:50])  # Limit to first 50 meaningful sentences

                if final_text and len(final_text) > 100:  # Only include if we have substantial content
                    url_sources.append({"text": final_text, "source": url})
                    print(f"Successfully loaded content from {url} ({len(final_text)} chars)")
                else:
                    print(f"Insufficient content from {url}")
        except Exception as e:
            print(f"Error loading {url}: {e}")
            continue
    return url_sources
