"""
Services for news and media analysis with ML integration.
"""
from django.utils import timezone
from .models import NewsArticle, Analysis, NewsSource
from .scrapers import NewsScraper
from .ml_models import get_detector
from urllib.parse import urlparse
import time
import logging

logger = logging.getLogger(__name__)

# Try to import YouTube scraper if available
try:
    from .youtube_scraper import MediaAnalyzer
    YOUTUBE_SUPPORT = True
except ImportError:
    YOUTUBE_SUPPORT = False
    logger.info("YouTube scraper not available")


class NewsAnalyzerService:
    """Service for analyzing news articles and YouTube videos with ML."""
    
    def __init__(self):
        self.scraper = NewsScraper()
        if YOUTUBE_SUPPORT:
            self.media_analyzer = MediaAnalyzer()
        self.detector = get_detector()
    
    def analyze_url(self, url):
        """Analyze a news article or YouTube video from URL using ML."""
        start_time = time.time()
        
        # Determine if it's a YouTube video or article
        is_youtube = self.is_youtube_url(url)
        
        # Get or create article/video entry
        article = self.get_or_create_article(url, is_youtube)
        
        # Perform ML-based analysis
        logger.info(f"Starting ML analysis for: {url}")
        analysis_results = self.detector.analyze(article)
        
        # Add platform-specific analysis
        if is_youtube:
            analysis_results['media_type'] = 'video'
            analysis_results['platform'] = 'youtube'
        else:
            analysis_results['media_type'] = 'article'
            analysis_results['platform'] = 'web'
        
        # Create analysis record
        analysis = Analysis.objects.create(
            article=article,
            verdict=analysis_results['verdict'],
            credibility_score=analysis_results['credibility_score'],
            confidence_level=analysis_results['confidence_level'],
            linguistic_score=analysis_results.get('linguistic_score', 50),
            processing_time=time.time() - start_time,
            linguistic_analysis=analysis_results.get('analysis_details', {}),
            models_used=[analysis_results.get('ml_model_used', 'unknown')]
        )
        
        logger.info(f"Analysis complete: {analysis.verdict} (confidence: {analysis.confidence_level:.1f}%)")
        
        # Update source reputation
        self.update_source_reputation(article.source, analysis.verdict)
        
        return analysis
    
    def is_youtube_url(self, url):
        """Check if URL is a YouTube video."""
        youtube_domains = ['youtube.com', 'youtu.be', 'www.youtube.com', 'm.youtube.com']
        parsed = urlparse(url)
        return any(domain in parsed.netloc for domain in youtube_domains)
    
    def get_or_create_article(self, url, is_youtube=False):
        """Get existing article/video or create new one."""
        try:
            return NewsArticle.objects.get(url=url)
        except NewsArticle.DoesNotExist:
            pass
        
        # Use appropriate scraper
        if is_youtube and YOUTUBE_SUPPORT:
            logger.info(f"Scraping YouTube video: {url}")
            scraped_data = self.media_analyzer.analyze_url(url)
        else:
            logger.info(f"Scraping article: {url}")
            scraped_data = self.scraper.scrape(url)
        
        # Get or create source
        domain = urlparse(url).netloc
        
        # Special handling for YouTube
        if is_youtube:
            source_name = scraped_data.get('channel', 'YouTube Channel')
            if not source_name:
                source_name = 'YouTube'
        else:
            source_name = domain.replace('www.', '').title()
        
        source, _ = NewsSource.objects.get_or_create(
            domain=domain,
            defaults={
                'name': source_name,
                'trust_score': 50.0
            }
        )
        
        # Prepare content
        content = scraped_data.get('content', '')
        if is_youtube and scraped_data.get('description') and not content:
            content = scraped_data.get('description', '')
        
        # Store video info in meta_data for now (until migration)
        meta_data = {}
        if is_youtube:
            meta_data = {
                'platform': 'youtube',
                'video_id': scraped_data.get('video_id', ''),
                'thumbnail': scraped_data.get('thumbnail', ''),
                'has_transcript': scraped_data.get('has_transcript', False),
                'channel': scraped_data.get('channel', ''),
                'description': scraped_data.get('description', '')
            }
        
        # Create article/video entry
        article = NewsArticle.objects.create(
            url=url,
            source=source,
            title=scraped_data.get('title', 'No title'),
            content=content,
            language=scraped_data.get('language', 'en'),
            word_count=len(content.split()) if content else 0,
            scraping_success=scraped_data.get('success', False),
            scraping_error=scraped_data.get('error', ''),
            meta_data=meta_data  # Store video info here for now
        )
        
        return article
    
    def update_source_reputation(self, source, verdict):
        """Update source reputation based on verdict."""
        if not source:
            return
        
        source.total_articles_analyzed += 1
        
        if verdict == 'FAKE':
            source.fake_articles_count += 1
            source.trust_score = max(0, source.trust_score - 5)
        elif verdict in ['REAL', 'MOSTLY_TRUE']:
            source.verified_articles_count += 1
            source.trust_score = min(100, source.trust_score + 2)
        
        source.save()
