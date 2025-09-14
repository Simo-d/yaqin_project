"""
Simple web scraping utilities.
"""
from bs4 import BeautifulSoup
import requests
from urllib.parse import urlparse


class NewsScraper:
    """Simple scraper for news articles."""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape(self, url):
        """Scrape article content from URL."""
        result = {
            'success': False,
            'url': url,
            'title': '',
            'content': '',
            'language': 'en'
        }
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            if soup.title:
                result['title'] = soup.title.string or 'No title'
            elif soup.find('h1'):
                result['title'] = soup.find('h1').get_text()
            
            # Extract content - simple approach
            # Remove script and style elements
            for script in soup(['script', 'style']):
                script.decompose()
            
            # Get text from paragraphs
            paragraphs = soup.find_all('p')
            if paragraphs:
                result['content'] = ' '.join([p.get_text(strip=True) for p in paragraphs])
            else:
                result['content'] = soup.get_text(separator=' ', strip=True)
            
            # Simple language detection
            if any(char in result['content'] for char in 'أإآةؤئءلايىون'):
                result['language'] = 'ar'
            elif any(word in result['content'].lower() for word in ['le', 'la', 'de', 'et', 'est']):
                result['language'] = 'fr'
            else:
                result['language'] = 'en'
            
            result['success'] = True
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
