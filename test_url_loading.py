from pdf_reader import load_url_sources

URL_SOURCES = [
    'https://investor.sebi.gov.in/elss.html',
    'https://investor.sebi.gov.in/exit_load.html',
    'https://investor.sebi.gov.in/riskometer.html',
    'https://www.amfiindia.com/investor-corner/knowledge-center/expense-ratio',
    'https://www.amfiindia.com/investor-corner/knowledge-center/myths-and-facts',
    'https://www.mutualfundssahihai.com/en/what-is-expense-ratio',
    'https://www.mutualfundssahihai.com/en/what-is-exit-load',
    'https://www.mutualfundssahihai.com/en/elss-tax-saver-mutual-funds',
]

print('Loading URL sources...')
url_sources = load_url_sources(URL_SOURCES)
print(f'Loaded {len(url_sources)} URL sources')

for source in url_sources:
    print(f'URL: {source["source"]}')
    print(f'Content length: {len(source["text"])}')
    print(f'Preview: {source["text"][:150]}...')
    print('-' * 50)