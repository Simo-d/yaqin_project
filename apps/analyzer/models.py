"""
Models for the news analyzer application.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator, URLValidator
from django.urls import reverse
from apps.core.models import TimestampedModel, UUIDModel
import json


class NewsSource(TimestampedModel):
    """
    Model to track news sources and their reputation.
    """
    domain = models.CharField(
        _('Domain'),
        max_length=255,
        unique=True,
        db_index=True,
        help_text=_('News source domain (e.g., bbc.com)')
    )
    name = models.CharField(
        _('Source Name'),
        max_length=255,
        help_text=_('Human-readable name of the source')
    )
    country = models.CharField(
        _('Country'),
        max_length=2,
        blank=True,
        help_text=_('ISO country code')
    )
    language = models.CharField(
        _('Primary Language'),
        max_length=10,
        choices=[
            ('ar', _('Arabic')),
            ('en', _('English')),
            ('fr', _('French')),
            ('multi', _('Multilingual')),
        ],
        default='en'
    )
    
    # Reputation metrics
    trust_score = models.FloatField(
        _('Trust Score'),
        default=50.0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text=_('Overall trust score (0-100)')
    )
    total_articles_analyzed = models.IntegerField(
        _('Total Articles Analyzed'),
        default=0
    )
    fake_articles_count = models.IntegerField(
        _('Fake Articles Count'),
        default=0
    )
    verified_articles_count = models.IntegerField(
        _('Verified Articles Count'),
        default=0
    )
    
    # Metadata
    is_verified = models.BooleanField(
        _('Is Verified'),
        default=False,
        help_text=_('Manually verified trusted source')
    )
    is_blacklisted = models.BooleanField(
        _('Is Blacklisted'),
        default=False,
        help_text=_('Known fake news source')
    )
    is_video_platform = models.BooleanField(
        _('Is Video Platform'),
        default=False,
        help_text=_('Source is a video platform like YouTube')
    )
    notes = models.TextField(
        _('Notes'),
        blank=True
    )
    
    class Meta:
        verbose_name = _('News Source')
        verbose_name_plural = _('News Sources')
        ordering = ['-trust_score', 'domain']
    
    def __str__(self):
        return f"{self.name} ({self.domain})"
    
    def update_trust_score(self):
        """Recalculate trust score based on analysis history."""
        if self.total_articles_analyzed > 0:
            fake_ratio = self.fake_articles_count / self.total_articles_analyzed
            self.trust_score = max(0, min(100, (1 - fake_ratio) * 100))
            self.save(update_fields=['trust_score'])
    
    @property
    def reputation_label(self):
        """Get reputation label based on trust score."""
        if self.is_blacklisted:
            return _('Blacklisted')
        elif self.is_verified:
            return _('Verified')
        elif self.trust_score >= 80:
            return _('Highly Trusted')
        elif self.trust_score >= 60:
            return _('Trusted')
        elif self.trust_score >= 40:
            return _('Mixed')
        elif self.trust_score >= 20:
            return _('Questionable')
        else:
            return _('Unreliable')


class NewsArticle(TimestampedModel, UUIDModel):
    """
    Model to store analyzed news articles.
    """
    url = models.URLField(
        _('Article URL'),
        unique=True,
        db_index=True,
        validators=[URLValidator()]
    )
    source = models.ForeignKey(
        NewsSource,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles'
    )
    
    # Article content
    title = models.CharField(
        _('Title'),
        max_length=500,
        blank=True
    )
    content = models.TextField(
        _('Content'),
        blank=True
    )
    summary = models.TextField(
        _('Summary'),
        blank=True,
        help_text=_('Auto-generated summary')
    )
    author = models.CharField(
        _('Author'),
        max_length=255,
        blank=True
    )
    published_date = models.DateTimeField(
        _('Published Date'),
        null=True,
        blank=True
    )
    
    # Metadata
    language = models.CharField(
        _('Language'),
        max_length=10,
        blank=True
    )
    word_count = models.IntegerField(
        _('Word Count'),
        default=0
    )
    images_count = models.IntegerField(
        _('Images Count'),
        default=0
    )
    
    # Video-specific fields
    is_video = models.BooleanField(
        _('Is Video'),
        default=False,
        help_text=_('Content is a video (e.g., YouTube)')
    )
    video_id = models.CharField(
        _('Video ID'),
        max_length=50,
        blank=True,
        null=True,
        help_text=_('YouTube or other platform video ID')
    )
    thumbnail_url = models.URLField(
        _('Thumbnail URL'),
        blank=True,
        null=True,
        help_text=_('Video thumbnail image URL')
    )
    video_duration = models.IntegerField(
        _('Video Duration'),
        null=True,
        blank=True,
        help_text=_('Video duration in seconds')
    )
    has_transcript = models.BooleanField(
        _('Has Transcript'),
        default=False,
        help_text=_('Whether video transcript is available')
    )
    
    meta_data = models.JSONField(
        _('Metadata'),
        default=dict,
        blank=True
    )
    metadata = models.JSONField(
        _('Extended Metadata'),
        default=dict,
        blank=True,
        help_text=_('Additional metadata for videos or articles')
    )
    
    # Scraping info
    scraping_success = models.BooleanField(
        _('Scraping Success'),
        default=False
    )
    scraping_error = models.TextField(
        _('Scraping Error'),
        blank=True
    )
    
    class Meta:
        verbose_name = _('News Article')
        verbose_name_plural = _('News Articles')
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title or self.url[:50]
    
    def get_absolute_url(self):
        return reverse('analyzer:article_detail', kwargs={'pk': self.pk})


class Analysis(TimestampedModel, UUIDModel):
    """
    Model to store analysis results for news articles.
    """
    VERDICT_CHOICES = [
        ('REAL', _('Real News')),
        ('FAKE', _('Fake News')),
        ('MOSTLY_TRUE', _('Mostly True')),
        ('MOSTLY_FALSE', _('Mostly False')),
        ('UNCLEAR', _('Unclear')),
        ('SATIRE', _('Satire/Parody')),
    ]
    
    article = models.ForeignKey(
        NewsArticle,
        on_delete=models.CASCADE,
        related_name='analyses'
    )
    
    # User tracking (anonymous)
    user_ip = models.GenericIPAddressField(
        _('User IP'),
        null=True,
        blank=True
    )
    session_key = models.CharField(
        _('Session Key'),
        max_length=40,
        null=True,
        blank=True,
        db_index=True
    )
    user_agent = models.CharField(
        _('User Agent'),
        max_length=500,
        blank=True
    )
    
    # Analysis results
    verdict = models.CharField(
        _('Verdict'),
        max_length=20,
        choices=VERDICT_CHOICES,
        db_index=True
    )
    credibility_score = models.FloatField(
        _('Credibility Score'),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text=_('Overall credibility score (0-100)')
    )
    confidence_level = models.FloatField(
        _('Confidence Level'),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text=_('Model confidence in the verdict (0-100)')
    )
    
    # Detailed analysis components
    linguistic_score = models.FloatField(
        _('Linguistic Analysis Score'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    source_reputation_score = models.FloatField(
        _('Source Reputation Score'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    fact_check_score = models.FloatField(
        _('Fact Check Score'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    bias_score = models.FloatField(
        _('Bias Detection Score'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Detailed results (JSON)
    linguistic_analysis = models.JSONField(
        _('Linguistic Analysis'),
        default=dict,
        blank=True
    )
    fact_check_results = models.JSONField(
        _('Fact Check Results'),
        default=dict,
        blank=True
    )
    bias_detection = models.JSONField(
        _('Bias Detection'),
        default=dict,
        blank=True
    )
    claims_extracted = models.JSONField(
        _('Claims Extracted'),
        default=list,
        blank=True
    )
    
    # Model information
    models_used = models.JSONField(
        _('Models Used'),
        default=list,
        help_text=_('List of ML models used in analysis')
    )
    processing_time = models.FloatField(
        _('Processing Time'),
        help_text=_('Time taken for analysis in seconds')
    )
    
    # Feedback
    user_feedback = models.CharField(
        _('User Feedback'),
        max_length=20,
        choices=[
            ('agree', _('Agree')),
            ('disagree', _('Disagree')),
            ('unsure', _('Unsure')),
        ],
        blank=True,
        null=True
    )
    feedback_comment = models.TextField(
        _('Feedback Comment'),
        blank=True
    )
    
    class Meta:
        verbose_name = _('Analysis')
        verbose_name_plural = _('Analyses')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at', 'verdict']),
            models.Index(fields=['session_key', '-created_at']),
        ]
    
    def __str__(self):
        return f"Analysis of {self.article.title[:50]} - {self.verdict}"
    
    def get_absolute_url(self):
        return reverse('analyzer:analysis_detail', kwargs={'pk': self.pk})
    
    @property
    def verdict_color(self):
        """Get Bootstrap color class for verdict."""
        color_map = {
            'REAL': 'success',
            'FAKE': 'danger',
            'MOSTLY_TRUE': 'info',
            'MOSTLY_FALSE': 'warning',
            'UNCLEAR': 'secondary',
            'SATIRE': 'primary',
        }
        return color_map.get(self.verdict, 'secondary')
    
    @property
    def confidence_label(self):
        """Get confidence level label."""
        if self.confidence_level >= 80:
            return _('Very High')
        elif self.confidence_level >= 60:
            return _('High')
        elif self.confidence_level >= 40:
            return _('Medium')
        elif self.confidence_level >= 20:
            return _('Low')
        else:
            return _('Very Low')


class AnalysisReport(TimestampedModel):
    """
    Model to store generated analysis reports (PDF, etc.).
    """
    analysis = models.OneToOneField(
        Analysis,
        on_delete=models.CASCADE,
        related_name='report'
    )
    report_file = models.FileField(
        _('Report File'),
        upload_to='reports/%Y/%m/%d/'
    )
    format = models.CharField(
        _('Format'),
        max_length=10,
        choices=[
            ('pdf', 'PDF'),
            ('json', 'JSON'),
            ('csv', 'CSV'),
        ],
        default='pdf'
    )
    download_count = models.IntegerField(
        _('Download Count'),
        default=0
    )
    
    class Meta:
        verbose_name = _('Analysis Report')
        verbose_name_plural = _('Analysis Reports')
    
    def __str__(self):
        return f"Report for {self.analysis}"
