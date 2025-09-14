"""
URL configuration for the analyzer app.
"""
from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'analyzer'

urlpatterns = [
    # Home page
    path('', views.HomeView.as_view(), name='home'),
    
    # Analysis
    path('analyze/', views.AnalyzeView.as_view(), name='analyze'),
    path('analysis/<uuid:pk>/', views.AnalysisDetailView.as_view(), name='analysis_detail'),
    path('analysis/<uuid:pk>/feedback/', views.FeedbackView.as_view(), name='analysis_feedback'),
    
    # Sources
    path('sources/', views.SourceListView.as_view(), name='source_list'),
    
    # Statistics
    path('statistics/', views.StatisticsView.as_view(), name='statistics'),
    
    # Information pages
    path('about/', views.AboutView.as_view(), name='about'),
    path('methodology/', views.MethodologyView.as_view(), name='methodology'),
    
    # Static pages (using simple template views)
    path('privacy/', TemplateView.as_view(template_name='analyzer/privacy.html'), name='privacy'),
    path('terms/', TemplateView.as_view(template_name='analyzer/terms.html'), name='terms'),
    
    # API endpoint for chart data (optional)
    path('api/chart-data/', views.get_chart_data, name='chart_data'),
]
