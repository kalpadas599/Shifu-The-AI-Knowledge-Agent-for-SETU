# backend/web_crawler.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List

def is_same_domain(url: str, root: str) -> bool:
    return urlparse(url).netloc == urlparse(root).netloc

def extract_text_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return " ".join(soup.stripped_strings)

def crawl_setuschool(root_url: str = "https://setuschool.com", max_pages: int = 30) -> List[dict]:
    """
    Crawl setuschool.com and ai.setuschool.com to extract real content.
    Since setuschool.com is a React app, we'll focus on ai.setuschool.com
    which has server-rendered content.
    """
    visited = set()
    to_visit = [root_url]
    docs = []
    
    # Add ai.setuschool.com if starting from main domain
    if "setuschool.com" in root_url and "ai." not in root_url:
        to_visit.append("https://ai.setuschool.com")
    
    print(f"Starting crawl from {root_url}...")
    
    while to_visit and len(visited) < max_pages:
        url = to_visit.pop(0)
        
        if url in visited:
            continue
            
        try:
            print(f"Crawling: {url}")
            response = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            if response.status_code != 200:
                print(f"  Skipped (status {response.status_code})")
                continue
                
            visited.add(url)
            
            # Extract text content
            text = extract_text_from_html(response.text)
            
            # Only keep pages with substantial content
            if len(text.strip()) > 100:
                docs.append({
                    "url": url,
                    "text": text[:5000]  # Limit to first 5000 chars per page
                })
                print(f"  ✓ Extracted {len(text)} characters")
            
            # Find more links (only from ai.setuschool.com)
            if "ai.setuschool.com" in url and len(visited) < max_pages:
                soup = BeautifulSoup(response.text, "html.parser")
                for link in soup.find_all("a", href=True):
                    next_url = urljoin(url, link["href"])
                    
                    # Only follow ai.setuschool.com links
                    if is_same_domain(next_url, "https://ai.setuschool.com"):
                        # Filter out unwanted paths
                        if not any(x in next_url for x in ['#', 'javascript:', 'mailto:', '.pdf', '.jpg', '.png']):
                            if next_url not in visited and next_url not in to_visit:
                                to_visit.append(next_url)
                                
        except Exception as e:
            print(f"  Error crawling {url}: {str(e)}")
            continue
    
    print(f"\nCrawling complete! Visited {len(visited)} pages, extracted {len(docs)} documents.")
    
    # If no pages were crawled successfully, return fallback data
    if not docs:
        print("Warning: No pages crawled successfully. Using fallback data.")
        return [
            {
                "url": "https://setuschool.com",
                "text": (
                    "SetuSchool is an AI and data upskilling platform focused on "
                    "practical, industry-ready programs. It offers live workshops, "
                    "hands-on projects, and mentorship for data, AI and GenAI roles."
                )
            },
            {
                "url": "https://ai.setuschool.com",
                "text": (
                    "Vibe Code GenAI is a workshop on GenAI application development. "
                    "Learners build end-to-end GenAI apps, learn prompt engineering, "
                    "API integration, and deployment of real-world GenAI projects."
                )
            }
        ]
    
    return docs

if __name__ == "__main__":
    # Test the crawler
    docs = crawl_setuschool("https://setuschool.com", max_pages=10)
    print(f"\n\nExtracted {len(docs)} documents:")
    for i, doc in enumerate(docs[:3]):
        print(f"\n{i+1}. {doc['url']}")
        print(f"   Text preview: {doc['text'][:200]}...")
