"""
Admin configuration for the analyzer app.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.db.models import Count, Avg
from .models import NewsSource, NewsArticle, Analysis, AnalysisReport


@admin.register(NewsSource)
class NewsSourceAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'domain', 'trust_score_badge', 'language', 
        'total_articles_analyzed', 'is_verified', 'is_blacklisted',
        'created_at'
    ]
    list_filter = [
        'is_verified', 'is_blacklisted', 'language', 'country',
        'created_at'
    ]
    search_fields = ['name', 'domain']
    readonly_fields = ['created_at', 'updated_at', 'reputation_label']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('domain', 'name', 'country', 'language')
        }),
        (_('Reputation'), {
            'fields': (
                'trust_score', 'is_verified', 'is_blacklisted',
                'reputation_label'
            )
        }),
        (_('Statistics'), {
            'fields': (
                'total_articles_analyzed', 'fake_articles_count',
                'verified_articles_count'
            )
        }),
        (_('Notes'), {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_verified', 'mark_blacklisted', 'recalculate_trust_score']
    
    def trust_score_badge(self, obj):
        """Display trust score as colored badge."""
        color = 'green' if obj.trust_score >= 70 else 'orange' if obj.trust_score >= 40 else 'red'
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{:.1f}</span>',
            color, obj.trust_score
        )
    trust_score_badge.short_description = _('Trust Score')
    trust_score_badge.admin_order_field = 'trust_score'
    
    def mark_verified(self, request, queryset):
        """Mark selected sources as verified."""
        updated = queryset.update(is_verified=True, is_blacklisted=False)
        self.message_user(request, f'{updated} sources marked as verified.')
    mark_verified.short_description = _('Mark as verified')
    
    def mark_blacklisted(self, request, queryset):
        """Mark selected sources as blacklisted."""
        updated = queryset.update(is_blacklisted=True, is_verified=False)
        self.message_user(request, f'{updated} sources marked as blacklisted.')
    mark_blacklisted.short_description = _('Mark as blacklisted')
    
    def recalculate_trust_score(self, request, queryset):
        """Recalculate trust scores for selected sources."""
        for source in queryset:
            source.update_trust_score()
        self.message_user(request, f'Trust scores recalculated for {queryset.count()} sources.')
    recalculate_trust_score.short_description = _('Recalculate trust scores')


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = [
        'title_truncated', 'source', 'language', 'word_count',
        'scraping_success', 'created_at'
    ]
    list_filter = [
        'scraping_success', 'language', 'source',
        'created_at', 'published_date'
    ]
    search_fields = ['title', 'url', 'content', 'author']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'word_count',
        'images_count', 'scraping_success'
    ]
    
    fieldsets = (
        (_('Identification'), {
            'fields': ('id', 'url', 'source')
        }),
        (_('Content'), {
            'fields': ('title', 'author', 'published_date', 'content', 'summary')
        }),
        (_('Metadata'), {
            'fields': (
                'language', 'word_count', 'images_count',
                'meta_data'
            )
        }),
        (_('Scraping Info'), {
            'fields': ('scraping_success', 'scraping_error'),
            'classes': ('collapse',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def title_truncated(self, obj):
        """Display truncated title."""
        return obj.title[:50] + '...' if len(obj.title) > 50 else obj.title
    title_truncated.short_description = _('Title')
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('source')


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'article_title', 'verdict_badge', 'credibility_score',
        'confidence_level', 'processing_time', 'created_at'
    ]
    list_filter = [
        'verdict', 'user_feedback',
        ('created_at', admin.DateFieldListFilter),
    ]
    search_fields = ['article__title', 'article__url', 'session_key']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'processing_time',
        'models_used', 'user_ip', 'session_key', 'user_agent'
    ]
    
    fieldsets = (
        (_('Article'), {
            'fields': ('article',)
        }),
        (_('Results'), {
            'fields': (
                'verdict', 'credibility_score', 'confidence_level'
            )
        }),
        (_('Component Scores'), {
            'fields': (
                'linguistic_score', 'source_reputation_score',
                'fact_check_score', 'bias_score'
            )
        }),
        (_('Detailed Analysis'), {
            'fields': (
                'linguistic_analysis', 'fact_check_results',
                'bias_detection', 'claims_extracted'
            ),
            'classes': ('collapse',)
        }),
        (_('User Info'), {
            'fields': (
                'user_ip', 'session_key', 'user_agent',
                'user_feedback', 'feedback_comment'
            ),
            'classes': ('collapse',)
        }),
        (_('Technical'), {
            'fields': (
                'models_used', 'processing_time',
                'created_at', 'updated_at'
            ),
            'classes': ('collapse',)
        }),
    )
    
    def article_title(self, obj):
        """Display article title."""
        return obj.article.title[:50] + '...' if len(obj.article.title) > 50 else obj.article.title
    article_title.short_description = _('Article')
    
    def verdict_badge(self, obj):
        """Display verdict as colored badge."""
        colors = {
            'REAL': 'green',
            'FAKE': 'red',
            'MOSTLY_TRUE': 'lightgreen',
            'MOSTLY_FALSE': 'orange',
            'UNCLEAR': 'gray',
            'SATIRE': 'blue',
        }
        color = colors.get(obj.verdict, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            color, obj.get_verdict_display()
        )
    verdict_badge.short_description = _('Verdict')
    verdict_badge.admin_order_field = 'verdict'
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('article', 'article__source')
    
    class Media:
        css = {
            'all': ('admin/css/analysis_admin.css',)
        }


@admin.register(AnalysisReport)
class AnalysisReportAdmin(admin.ModelAdmin):
    list_display = [
        'analysis', 'format', 'download_count', 'created_at'
    ]
    list_filter = ['format', 'created_at']
    readonly_fields = ['download_count', 'created_at', 'updated_at']
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related(
            'analysis', 'analysis__article'
        )
