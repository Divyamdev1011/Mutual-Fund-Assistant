from pdf_reader import load_local_pdfs, load_url_sources
from preprocess import build_chunks
from search import build_search_index

DATA_FOLDER = "data"
URL_SOURCES = [
    "https://www.amfiindia.com/online-center/download-cas",
    "https://www.mutualfundssahihai.com/en/how-get-capital-gain-statement-mutual-funds",
    "https://www.amfiindia.com/investor/knowledge-center-info?zoneName=expenseRatio",
    "https://www.amfiindia.com/investor/knowledge-center-info?zoneName=MythsAndFactsAboutMutualFunds",
    "https://investor.sebi.gov.in/riskometer.html",
    "https://investor.sebi.gov.in/elss.html",
    "https://investor.sebi.gov.in/exit_load.html",
]

print('Loading local PDFs...')
local_sources = load_local_pdfs(DATA_FOLDER)
print(f'Loaded {len(local_sources)} PDF sources')

print('Loading URL sources...')
url_sources = load_url_sources(URL_SOURCES)
print(f'Loaded {len(url_sources)} URL sources')

all_sources = local_sources + url_sources
print(f'Total sources: {len(all_sources)}')

print('Building chunks...')
chunks = build_chunks(all_sources)
print(f'Total chunks: {len(chunks)}')

print('Building search index...')
index = build_search_index(chunks)
print(f'Index chunks: {len(index["chunks"])}')

# Check sources
pdf_count = sum(1 for chunk in chunks if chunk['source'].endswith('.pdf'))
url_count = sum(1 for chunk in chunks if not chunk['source'].endswith('.pdf'))
print(f'PDF chunks: {pdf_count}, URL chunks: {url_count}')

# Show sample chunks from URLs
print('\nSample URL chunks:')
url_chunks = [chunk for chunk in chunks if not chunk['source'].endswith('.pdf')]
for i, chunk in enumerate(url_chunks[:3]):
    print(f'URL {i+1}: {chunk["source"]} - {chunk["text"][:100]}...')