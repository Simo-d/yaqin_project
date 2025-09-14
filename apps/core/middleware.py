"""
Custom middleware for the Yaqin.ma platform.
"""
from django.utils import timezone
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import render
from django.core.cache import cache
import logging
import time

logger = logging.getLogger(__name__)


class TimezoneMiddleware(MiddlewareMixin):
    """
    Middleware to handle user timezone preferences.
    """
    def process_request(self, request):
        tzname = request.session.get('django_timezone')
        if not tzname:
            # Try to get from user profile if authenticated
            if request.user.is_authenticated and hasattr(request.user, 'timezone'):
                tzname = request.user.timezone
        
        if tzname:
            timezone.activate(tzname)
        else:
            timezone.deactivate()


class AnalyticsMiddleware(MiddlewareMixin):
    """
    Middleware to track basic analytics data.
    """
    def process_request(self, request):
        request.analytics_start_time = time.time()
        
        # Track unique visitors
        try:
            if not request.session.get('has_visited'):
                request.session['has_visited'] = True
                # Increment daily visitor counter
                today = timezone.now().date()
                cache_key = f'visitors:{today}'
                try:
                    cache.incr(cache_key)
                except ValueError:
                    cache.set(cache_key, 1, 86400)  # Expire after 1 day
        except Exception as e:
            # Cache not available, skip analytics
            logger.debug(f"Cache not available for analytics: {e}")
    
    def process_response(self, request, response):
        if hasattr(request, 'analytics_start_time'):
            # Calculate request processing time
            processing_time = time.time() - request.analytics_start_time
            
            # Log slow requests
            if processing_time > 3:  # More than 3 seconds
                logger.warning(
                    f'Slow request: {request.path} took {processing_time:.2f}s'
                )
        
        return response


class MaintenanceModeMiddleware(MiddlewareMixin):
    """
    Middleware to handle maintenance mode.
    """
    def process_request(self, request):
        # Skip for admin and staff
        if request.path.startswith('/admin/') or \
           (request.user.is_authenticated and request.user.is_staff):
            return None
        
        # Check maintenance mode from settings
        try:
            from apps.core.models import SiteSettings
            settings_obj = SiteSettings.load()
            if settings_obj.maintenance_mode:
                return render(request, 'maintenance.html', status=503)
        except Exception:
            pass
        
        return None


class RateLimitMiddleware(MiddlewareMixin):
    """
    Simple rate limiting middleware based on IP address.
    """
    def process_request(self, request):
        if not getattr(settings, 'RATELIMIT_ENABLE', True):
            return None
        
        # Skip for authenticated users
        if request.user.is_authenticated:
            return None
        
        # Get client IP
        ip = self.get_client_ip(request)
        
        # Check rate limit for analysis endpoints
        if request.path.startswith('/analyze/'):
            try:
                cache_key = f'ratelimit:{ip}:analyze'
                requests_count = cache.get(cache_key, 0)
                
                if requests_count >= 10:  # 10 requests per minute
                    logger.warning(f'Rate limit exceeded for IP: {ip}')
                    return render(request, 'errors/rate_limit.html', status=429)
                
                # Increment counter
                cache.set(cache_key, requests_count + 1, 60)  # Expire after 1 minute
            except Exception as e:
                # Cache not available, skip rate limiting
                logger.debug(f"Cache not available for rate limiting: {e}")
        
        return None
    
    def get_client_ip(self, request):
        """Get the client's IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class LocaleMiddleware(MiddlewareMixin):
    """
    Enhanced locale middleware for RTL language support.
    """
    def process_request(self, request):
        # Add RTL flag for Arabic
        current_language = request.LANGUAGE_CODE if hasattr(request, 'LANGUAGE_CODE') else 'en'
        request.is_rtl = current_language in ['ar', 'fa', 'he', 'ur']
