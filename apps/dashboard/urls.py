"""
URL configuration for the dashboard app.
"""
from django.urls import path
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView

app_name = 'dashboard'

# Placeholder views - would be replaced with actual views
overview_view = login_required(TemplateView.as_view(template_name='dashboard/overview.html'))
analytics_view = login_required(TemplateView.as_view(template_name='dashboard/analytics.html'))
sources_view = login_required(TemplateView.as_view(template_name='dashboard/sources.html'))
reports_view = login_required(TemplateView.as_view(template_name='dashboard/reports.html'))

urlpatterns = [
    path('', overview_view, name='overview'),
    path('analytics/', analytics_view, name='analytics'),
    path('sources/', sources_view, name='sources'),
    path('reports/', reports_view, name='reports'),
]
