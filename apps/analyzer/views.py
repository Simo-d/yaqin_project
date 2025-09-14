"""
Views for the news analyzer application with statistics support.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, FormView, DetailView, ListView
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.db.models import Count, Q
from django.utils import timezone
from django.http import JsonResponse
from datetime import timedelta

from .models import NewsArticle, Analysis, NewsSource
from .forms import AnalyzeURLForm, FeedbackForm
from .services import NewsAnalyzerService
import logging

logger = logging.getLogger(__name__)


class HomeView(TemplateView):
    """Landing page view."""
    template_name = 'analyzer/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            context['total_analyses'] = Analysis.objects.count()
            context['analyses_today'] = Analysis.objects.filter(
                created_at__date=timezone.now().date()
            ).count()
            # Recent analyses for homepage
            context['recent_analyses'] = Analysis.objects.select_related('article').order_by('-created_at')[:5]
        except:
            context['total_analyses'] = 0
            context['analyses_today'] = 0
            context['recent_analyses'] = []
        return context


class AnalyzeView(FormView):
    """View for analyzing news URLs."""
    template_name = 'analyzer/analyze.html'
    form_class = AnalyzeURLForm
    
    def form_valid(self, form):
        url = form.cleaned_data['url']
        
        try:
            analyzer = NewsAnalyzerService()
            analysis = analyzer.analyze_url(url)
            messages.success(self.request, _('Analysis completed successfully!'))
            return redirect('analyzer:analysis_detail', pk=analysis.pk)
        except Exception as e:
            logger.error(f"Analysis failed: {str(e)}")
            messages.error(self.request, _('An error occurred. Please try again.'))
            return self.form_invalid(form)


class AnalysisDetailView(DetailView):
    """View to display analysis results."""
    model = Analysis
    template_name = 'analyzer/analysis_detail.html'
    context_object_name = 'analysis'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['feedback_form'] = FeedbackForm()
        return context


class SourceListView(ListView):
    """View to display news sources."""
    model = NewsSource
    template_name = 'analyzer/source_list.html'
    context_object_name = 'sources'
    paginate_by = 20
    
    def get_queryset(self):
        return NewsSource.objects.annotate(
            article_count=Count('articles')
        ).order_by('-trust_score')


class StatisticsView(TemplateView):
    """View to display statistics with charts."""
    template_name = 'analyzer/statistics.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        try:
            # Basic stats
            context['total_analyses'] = Analysis.objects.count()
            context['total_articles'] = NewsArticle.objects.count()
            context['total_sources'] = NewsSource.objects.count()
            context['visitors_today'] = Analysis.objects.filter(
                created_at__date=timezone.now().date()
            ).values('session_key').distinct().count()
            
            # Verdict distribution for pie chart
            verdict_stats = Analysis.objects.values('verdict').annotate(
                count=Count('id')
            ).order_by('-count')
            
            # Map verdict codes to display names
            verdict_map = {
                'REAL': _('Real News'),
                'FAKE': _('Fake News'),
                'MOSTLY_TRUE': _('Mostly True'),
                'MOSTLY_FALSE': _('Mostly False'),
                'UNCLEAR': _('Unclear'),
                'SATIRE': _('Satire')
            }
            
            context['verdict_stats'] = [
                {
                    'verdict': str(verdict_map.get(stat['verdict'], stat['verdict'])),
                    'count': stat['count']
                }
                for stat in verdict_stats
            ]
            
            # Language distribution
            language_stats = NewsArticle.objects.values('language').annotate(
                count=Count('id')
            ).order_by('-count')
            
            context['language_stats'] = [
                {
                    'language': stat['language'] or 'Unknown',
                    'count': stat['count']
                }
                for stat in language_stats[:3]  # Top 3 languages
            ]
            
            # Daily trend for last 30 days
            end_date = timezone.now().date()
            start_date = end_date - timedelta(days=29)
            
            daily_trend = []
            current_date = start_date
            while current_date <= end_date:
                count = Analysis.objects.filter(
                    created_at__date=current_date
                ).count()
                daily_trend.append({
                    'date': current_date.strftime('%b %d'),
                    'count': count
                })
                current_date += timedelta(days=1)
            
            context['daily_trend'] = daily_trend
            
            # Top sources
            top_sources = NewsSource.objects.annotate(
                article_count=Count('articles')
            ).filter(
                article_count__gt=0
            ).order_by('-article_count')[:10]
            
            context['top_sources'] = top_sources
            
        except Exception as e:
            logger.error(f"Statistics error: {e}")
            # Provide empty data if error
            context['verdict_stats'] = []
            context['language_stats'] = []
            context['daily_trend'] = []
            context['top_sources'] = []
            context['total_analyses'] = 0
            context['total_articles'] = 0
            context['total_sources'] = 0
            context['visitors_today'] = 0
        
        return context


class AboutView(TemplateView):
    """About page."""
    template_name = 'analyzer/about.html'


class MethodologyView(TemplateView):
    """Methodology page."""
    template_name = 'analyzer/methodology.html'


class FeedbackView(FormView):
    """Handle user feedback."""
    form_class = FeedbackForm
    
    def form_valid(self, form):
        analysis_id = self.kwargs.get('pk')
        analysis = get_object_or_404(Analysis, pk=analysis_id)
        
        analysis.user_feedback = form.cleaned_data['feedback']
        analysis.feedback_comment = form.cleaned_data.get('comment', '')
        analysis.save()
        
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'success', 'message': 'Thank you for your feedback!'})
        
        messages.success(self.request, _('Thank you for your feedback!'))
        return redirect('analyzer:analysis_detail', pk=analysis_id)


# API endpoint for chart data (optional)
def get_chart_data(request):
    """API endpoint to get chart data dynamically."""
    data = {
        'verdict_distribution': [],
        'language_distribution': [],
        'daily_trend': []
    }
    
    try:
        # Verdict distribution
        verdict_stats = Analysis.objects.values('verdict').annotate(
            count=Count('id')
        )
        data['verdict_distribution'] = list(verdict_stats)
        
        # Language distribution  
        language_stats = NewsArticle.objects.values('language').annotate(
            count=Count('id')
        )
        data['language_distribution'] = list(language_stats)
        
        # Daily trend
        for i in range(30):
            date = timezone.now().date() - timedelta(days=i)
            count = Analysis.objects.filter(created_at__date=date).count()
            data['daily_trend'].append({
                'date': date.isoformat(),
                'count': count
            })
        
    except Exception as e:
        logger.error(f"Chart data error: {e}")
    
    return JsonResponse(data)
