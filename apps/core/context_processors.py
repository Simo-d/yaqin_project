"""
Custom context processors for the Yaqin.ma platform.
"""
from django.conf import settings
from apps.core.models import SiteSettings


def site_settings(request):
    """
    Add site settings to context.
    """
    try:
        settings_obj = SiteSettings.load()
    except Exception:
        settings_obj = None
    
    return {
        'site_settings': settings_obj,
        'site_name': getattr(settings_obj, 'site_name', 'Yaqin.ma'),
        'is_rtl': getattr(request, 'is_rtl', False),
    }


def languages(request):
    """
    Add available languages to context.
    """
    return {
        'LANGUAGES': settings.LANGUAGES,
        'LANGUAGE_CODE': getattr(request, 'LANGUAGE_CODE', 'en'),
    }


def analytics(request):
    """
    Add analytics data to context.
    """
    from django.core.cache import cache
    from django.utils import timezone
    
    today = timezone.now().date()
    
    try:
        visitors_today = cache.get(f'visitors:{today}', 0)
    except Exception:
        visitors_today = 0
    
    return {
        'visitors_today': visitors_today,
        'current_year': timezone.now().year,
    }
