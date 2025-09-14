"""
URL configuration for the API app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from django.views.generic import TemplateView

app_name = 'api'

# Router for ViewSets (when implemented)
router = DefaultRouter()

urlpatterns = [
    # API v1
    path('v1/', include(router.urls)),
    
    # API documentation
    path('docs/', TemplateView.as_view(
        template_name='api/docs.html'
    ), name='docs'),
]
