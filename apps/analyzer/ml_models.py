"""
Enhanced Machine Learning models for better fake news detection.
"""
import logging
from typing import Dict, Any
import re
import numpy as np

logger = logging.getLogger(__name__)

# Try to import ML libraries
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    import torch
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    logger.warning("ML libraries not available. Install transformers and torch for better accuracy.")


class FakeNewsDetector:
    """
    Enhanced ML-based fake news detection with better accuracy.
    """
    
    def __init__(self):
        self.model = None
        self.backup_model = None
        
        if ML_AVAILABLE:
            try:
                # Try multiple models for better accuracy
                logger.info("Loading fake news detection models...")
                
                # Primary model - specifically trained for fake news
                try:
                    self.model = pipeline(
                        "text-classification",
                        model="hamzab/roberta-fake-news-classification",
                        device=-1
                    )
                    logger.info("Primary fake news model loaded!")
                except:
                    # Alternative fake news models
                    try:
                        self.model = pipeline(
                            "text-classification", 
                            model="mrm8488/bert-mini-finetuned-age_news-classification",
                            device=-1
                        )
                        logger.info("Alternative model loaded!")
                    except:
                        logger.warning("Could not load specific fake news models")
                
                # Backup: sentiment/credibility analysis
                if not self.model:
                    self.backup_model = pipeline(
                        "sentiment-analysis",
                        model="distilbert-base-uncased-finetuned-sst-2-english",
                        device=-1
                    )
                    logger.info("Backup sentiment model loaded")
                    
            except Exception as e:
                logger.error(f"Model loading failed: {e}")
    
    def analyze(self, article) -> Dict[str, Any]:
        """
        Enhanced analysis with multiple factors.
        """
        if not article.content or len(article.content.strip()) < 50:
            return self._insufficient_content_analysis()
        
        # Combine multiple analysis methods for better accuracy
        ml_score = 0
        rule_score = 0
        source_score = 0
        
        # 1. ML Analysis (if available)
        if ML_AVAILABLE and (self.model or self.backup_model):
            ml_result = self._ml_analysis(article)
            ml_score = ml_result.get('credibility_score', 50)
        
        # 2. Enhanced Rule-based Analysis
        rule_result = self._enhanced_rule_analysis(article)
        rule_score = rule_result.get('credibility_score', 50)
        
        # 3. Source Reputation Analysis
        source_result = self._source_reputation_analysis(article)
        source_score = source_result.get('credibility_score', 50)
        
        # Weighted combination for final score
        if ML_AVAILABLE and (self.model or self.backup_model):
            # ML available: 50% ML, 30% rules, 20% source
            final_score = (ml_score * 0.5) + (rule_score * 0.3) + (source_score * 0.2)
        else:
            # No ML: 70% rules, 30% source
            final_score = (rule_score * 0.7) + (source_score * 0.3)
        
        # Determine verdict based on final score
        if final_score >= 75:
            verdict = 'REAL'
        elif final_score >= 60:
            verdict = 'MOSTLY_TRUE'
        elif final_score >= 40:
            verdict = 'UNCLEAR'
        elif final_score >= 25:
            verdict = 'MOSTLY_FALSE'
        else:
            verdict = 'FAKE'
        
        # Calculate confidence based on score extremity
        confidence = min(95, abs(final_score - 50) * 2 + 40)
        
        return {
            'verdict': verdict,
            'credibility_score': final_score,
            'confidence_level': confidence,
            'ml_model_used': 'ensemble' if ML_AVAILABLE else 'rule-based',
            'linguistic_score': self._analyze_linguistic_features(article.content),
            'analysis_details': {
                'ml_score': ml_score if ML_AVAILABLE else None,
                'rule_score': rule_score,
                'source_score': source_score,
                'text_length': len(article.content),
                'language': article.language,
                'factors_analyzed': self._get_analysis_factors(article)
            }
        }
    
    def _ml_analysis(self, article) -> Dict[str, Any]:
        """
        ML-based analysis with better handling.
        """
        text = article.content[:512]  # BERT limit
        
        try:
            if self.model:
                results = self.model(text)
                
                # Handle different model outputs
                if isinstance(results, list) and len(results) > 0:
                    result = results[0]
                    label = result['label'].upper()
                    score = result['score']
                    
                    # Map labels to credibility
                    if 'FAKE' in label or 'FALSE' in label:
                        credibility = (1 - score) * 100
                    elif 'REAL' in label or 'TRUE' in label:
                        credibility = score * 100
                    else:
                        credibility = 50
                else:
                    credibility = 50
                    
            elif self.backup_model:
                # Use sentiment as proxy
                result = self.backup_model(text)[0]
                
                # Negative sentiment often correlates with sensationalism
                if result['label'] == 'NEGATIVE':
                    credibility = 35
                elif result['label'] == 'POSITIVE':
                    credibility = 65
                else:
                    credibility = 50
            else:
                credibility = 50
                
            return {'credibility_score': credibility}
            
        except Exception as e:
            logger.error(f"ML analysis error: {e}")
            return {'credibility_score': 50}
    
    def _enhanced_rule_analysis(self, article) -> Dict[str, Any]:
        """
        Enhanced rule-based analysis with more patterns.
        """
        content = article.content.lower()
        title = article.title.lower() if article.title else ""
        
        score = 70  # Start with neutral-positive
        
        # Strong fake indicators (-points)
        strong_fake_patterns = [
            'breaking:', 'shocking:', 'you won\'t believe', 'this will blow your mind',
            'doctors hate', 'one weird trick', 'click here now', 'act now',
            'limited time', 'conspiracy', 'cover-up', 'deep state', 'mainstream media lies',
            'wake up', 'share before deleted', 'banned video', 'they don\'t want you to know'
        ]
        
        # Mild fake indicators (-points)
        mild_fake_patterns = [
            'unbelievable', 'amazing', 'miracle', 'secret', 'exposed',
            'viral', 'trending', 'must see', 'urgent', 'alert'
        ]
        
        # Credibility indicators (+points)
        credibility_patterns = [
            'according to', 'research shows', 'study finds', 'data shows',
            'reported', 'confirmed', 'official statement', 'peer-reviewed',
            'published in', 'journal', 'university', 'professor', 'expert',
            'statistics', 'survey', 'analysis reveals', 'evidence suggests'
        ]
        
        # Check patterns
        for pattern in strong_fake_patterns:
            if pattern in content or pattern in title:
                score -= 15
        
        for pattern in mild_fake_patterns:
            if pattern in content:
                score -= 5
        
        for pattern in credibility_patterns:
            if pattern in content:
                score += 5
        
        # Check for ALL CAPS abuse
        caps_words = re.findall(r'\b[A-Z]{3,}\b', article.content)
        if len(caps_words) > 5:
            score -= 10
        
        # Check for excessive punctuation
        if article.content.count('!') > 5:
            score -= 10
        if article.content.count('?') > 5:
            score -= 5
        
        # Check for citations/quotes (credible)
        if '"' in content and content.count('"') >= 2:
            score += 10  # Has quotes
        
        # Check for numbers/statistics (credible)
        numbers = re.findall(r'\b\d+(?:\.\d+)?%?\b', content)
        if len(numbers) > 3:
            score += 10  # Has statistics
        
        # Check for balanced language
        if len(content) > 500 and len(content.split()) > 100:
            score += 10  # Substantial content
        
        # Ensure score is in valid range
        score = max(0, min(100, score))
        
        return {'credibility_score': score}
    
    def _source_reputation_analysis(self, article) -> Dict[str, Any]:
        """
        Analyze source reputation.
        """
        if not article.source:
            return {'credibility_score': 50}
        
        domain = article.source.domain.lower()
        
        # Known credible sources
        credible_sources = [
            'bbc.com', 'reuters.com', 'apnews.com', 'npr.org',
            'nytimes.com', 'washingtonpost.com', 'guardian.com',
            'cnn.com', 'bloomberg.com', 'wsj.com', 'ft.com',
            'aljazeera.net', 'france24.com', 'dw.com'
        ]
        
        # Known questionable sources
        questionable_sources = [
            'beforeitsnews.com', 'infowars.com', 'naturalnews.com',
            'worldtruth.tv', 'yournewswire.com', 'disclose.tv'
        ]
        
        # Check source
        for source in credible_sources:
            if source in domain:
                return {'credibility_score': 85}
        
        for source in questionable_sources:
            if source in domain:
                return {'credibility_score': 15}
        
        # Check if it's a major platform
        if 'youtube.com' in domain or 'youtu.be' in domain:
            # YouTube varies - neutral score
            return {'credibility_score': 50}
        
        # Unknown source - use trust score if available
        if hasattr(article.source, 'trust_score'):
            return {'credibility_score': article.source.trust_score}
        
        return {'credibility_score': 50}
    
    def _analyze_linguistic_features(self, text: str) -> float:
        """
        Detailed linguistic analysis.
        """
        if not text:
            return 50.0
        
        score = 70
        
        # Sentence structure analysis
        sentences = text.split('.')
        if sentences:
            avg_length = sum(len(s.split()) for s in sentences) / len(sentences)
            if 10 <= avg_length <= 25:
                score += 10  # Good sentence length
            elif avg_length < 5 or avg_length > 40:
                score -= 10  # Too short or too long
        
        # Vocabulary diversity
        words = text.lower().split()
        if len(words) > 0:
            unique_words = len(set(words))
            diversity = unique_words / len(words)
            if diversity > 0.5:
                score += 10  # Good vocabulary diversity
            elif diversity < 0.3:
                score -= 10  # Repetitive
        
        return max(0, min(100, score))
    
    def _get_analysis_factors(self, article) -> dict:
        """
        Get factors that influenced the analysis.
        """
        factors = {
            'has_quotes': '"' in article.content,
            'has_statistics': bool(re.findall(r'\b\d+(?:\.\d+)?%?\b', article.content)),
            'has_citations': any(phrase in article.content.lower() for phrase in ['according to', 'reported', 'study']),
            'content_length': len(article.content),
            'source_type': 'video' if hasattr(article, 'is_video') and article.is_video else 'article'
        }
        return factors
    
    def _insufficient_content_analysis(self) -> Dict[str, Any]:
        """
        Handle cases with insufficient content.
        """
        return {
            'verdict': 'UNCLEAR',
            'credibility_score': 50,
            'confidence_level': 20,
            'ml_model_used': 'none',
            'linguistic_score': 0,
            'analysis_details': {
                'error': 'Insufficient content for analysis'
            }
        }


# Singleton instance
detector = None

def get_detector():
    """Get or create the detector instance."""
    global detector
    if detector is None:
        detector = FakeNewsDetector()
    return detector
