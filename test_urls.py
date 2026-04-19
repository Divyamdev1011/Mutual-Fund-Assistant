import requests
import re

def test_url_content(url):
    """Test what content we get from a URL"""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            print(f"URL: {url}")
            print(f"Content length: {len(response.text)}")
            print(f"First 500 chars: {response.text[:500]}")
            print("-" * 50)

            # Test cleaning
            cleaned = re.sub(r"<[^>]+>", " ", response.text)
            cleaned = re.sub(r"\s+", " ", cleaned).strip()
            print(f"Cleaned length: {len(cleaned)}")
            print(f"Cleaned first 200 chars: {cleaned[:200]}")
            print("=" * 50)
        else:
            print(f"Failed to fetch {url}: {response.status_code}")
    except Exception as e:
        print(f"Error fetching {url}: {e}")

# Test a few URLs
test_urls = [
    "https://investor.sebi.gov.in/elss.html",
    "https://investor.sebi.gov.in/exit_load.html",
    "https://www.amfiindia.com/investor/knowledge-center-info?zoneName=expenseRatio"
]

for url in test_urls:
    test_url_content(url)