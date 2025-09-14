"""
YouTube video scraper for extracting video transcripts and metadata.
"""
import re
import logging
from typing import Dict, Any
from urllib.parse import urlparse, parse_qs

logger = logging.getLogger(__name__)

# Try to import YouTube libraries
try:
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
    YOUTUBE_TRANSCRIPT_AVAILABLE = True
except ImportError:
    YOUTUBE_TRANSCRIPT_AVAILABLE = False
    logger.warning("youtube-transcript-api not installed. Install it for YouTube support.")

import requests
from bs4 import BeautifulSoup


class YouTubeScraper:
    """Scraper for YouTube videos."""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def is_youtube_url(self, url: str) -> bool:
        """Check if URL is a YouTube video."""
        youtube_domains = ['youtube.com', 'youtu.be', 'www.youtube.com', 'm.youtube.com']
        parsed = urlparse(url)
        return any(domain in parsed.netloc for domain in youtube_domains)
    
    def extract_video_id(self, url: str) -> str:
        """Extract video ID from YouTube URL."""
        # Handle different YouTube URL formats
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/)([0-9A-Za-z_-]{11})',
            r'(?:watch\?v=)([0-9A-Za-z_-]{11})',
            r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        # Try parsing query parameters
        parsed = urlparse(url)
        if parsed.query:
            params = parse_qs(parsed.query)
            if 'v' in params:
                return params['v'][0]
        
        return None
    
    def scrape(self, url: str) -> Dict[str, Any]:
        """Scrape YouTube video content and metadata."""
        result = {
            'success': False,
            'url': url,
            'title': '',
            'content': '',
            'description': '',
            'channel': '',
            'duration': '',
            'views': '',
            'published_date': '',
            'language': 'en',
            'video_id': '',
            'thumbnail': '',
            'is_video': True,
            'platform': 'youtube'
        }
        
        try:
            # Extract video ID
            video_id = self.extract_video_id(url)
            if not video_id:
                result['error'] = 'Invalid YouTube URL'
                return result
            
            result['video_id'] = video_id
            result['thumbnail'] = f'https://img.youtube.com/vi/{video_id}/maxresdefault.jpg'
            
            # Get video page to extract metadata
            response = requests.get(f'https://www.youtube.com/watch?v={video_id}', 
                                  headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title_meta = soup.find('meta', {'name': 'title'})
            if title_meta:
                result['title'] = title_meta.get('content', '')
            else:
                title_tag = soup.find('title')
                if title_tag:
                    result['title'] = title_tag.text.replace(' - YouTube', '').strip()
            
            # Extract description
            desc_meta = soup.find('meta', {'name': 'description'})
            if desc_meta:
                result['description'] = desc_meta.get('content', '')
            
            # Extract channel name
            channel_link = soup.find('link', {'itemprop': 'name'})
            if channel_link:
                result['channel'] = channel_link.get('content', '')
            
            # Get transcript if available
            if YOUTUBE_TRANSCRIPT_AVAILABLE:
                transcript_text = self.get_transcript(video_id)
                if transcript_text:
                    result['content'] = transcript_text
                    result['has_transcript'] = True
                else:
                    # Use description as fallback content
                    result['content'] = result['description']
                    result['has_transcript'] = False
            else:
                # Use description as content if transcript API not available
                result['content'] = result['description']
                result['has_transcript'] = False
                result['warning'] = 'Transcript extraction not available. Using description only.'
            
            # Detect language from content
            if result['content']:
                result['language'] = self.detect_language(result['content'])
            
            result['success'] = True
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"YouTube scraping failed: {e}")
        
        return result
    
    def get_transcript(self, video_id: str) -> str:
        """Get video transcript using youtube-transcript-api."""
        if not YOUTUBE_TRANSCRIPT_AVAILABLE:
            return None
        
        try:
            # Try to get transcript in multiple languages
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            
            # Try to get manual transcript first (more accurate)
            try:
                transcript = transcript_list.find_manually_created_transcript(
                    ['en', 'ar', 'fr', 'es', 'de']
                )
            except:
                # Fallback to auto-generated
                try:
                    transcript = transcript_list.find_generated_transcript(
                        ['en', 'ar', 'fr', 'es', 'de']
                    )
                except:
                    # Get any available transcript
                    transcript = transcript_list.find_transcript(
                        ['en', 'ar', 'fr']
                    )
            
            # Fetch and combine transcript text
            transcript_data = transcript.fetch()
            text_parts = [entry['text'] for entry in transcript_data]
            full_text = ' '.join(text_parts)
            
            # Clean up the text
            full_text = re.sub(r'\[.*?\]', '', full_text)  # Remove [Music] etc.
            full_text = re.sub(r'\s+', ' ', full_text)  # Normalize whitespace
            
            return full_text.strip()
            
        except TranscriptsDisabled:
            logger.info(f"Transcripts disabled for video {video_id}")
            return None
        except NoTranscriptFound:
            logger.info(f"No transcript found for video {video_id}")
            return None
        except Exception as e:
            logger.error(f"Error getting transcript: {e}")
            return None
    
    def detect_language(self, text: str) -> str:
        """Simple language detection based on character analysis."""
        # Check for Arabic characters
        if any(char in text for char in 'أإآةؤئءلايىون'):
            return 'ar'
        # Check for French words
        elif any(word in text.lower() for word in ['le', 'la', 'de', 'et', 'est', 'une', 'pour']):
            return 'fr'
        else:
            return 'en'
    
    def get_video_comments(self, video_id: str, max_comments: int = 50) -> list:
        """Get video comments for additional analysis (optional)."""
        # This would require YouTube Data API
        # For now, return empty list
        return []


class MediaAnalyzer:
    """Unified analyzer for both articles and videos."""
    
    def __init__(self):
        self.youtube_scraper = YouTubeScraper()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def analyze_url(self, url: str) -> Dict[str, Any]:
        """Determine URL type and scrape accordingly."""
        if self.youtube_scraper.is_youtube_url(url):
            return self.youtube_scraper.scrape(url)
        else:
            # Regular article scraping
            return self.scrape_article(url)
    
    def scrape_article(self, url: str) -> Dict[str, Any]:
        """Scrape regular news article."""
        result = {
            'success': False,
            'url': url,
            'title': '',
            'content': '',
            'language': 'en',
            'is_video': False,
            'platform': 'article'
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
