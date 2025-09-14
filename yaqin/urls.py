"""
Simplified URL configuration for yaqin project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.views.i18n import set_language

# Admin customization
admin.site.site_header = "Yaqin.ma Administration"
admin.site.site_title = "Yaqin.ma Admin"

urlpatterns = [
    # Language switching
    path('i18n/setlang/', set_language, name='set_language'),
]

# Main URL patterns
urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('apps.analyzer.urls', namespace='analyzer')),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('dashboard/', include('apps.dashboard.urls', namespace='dashboard')),
    path('api/', include('apps.api.urls', namespace='api')),
)

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
