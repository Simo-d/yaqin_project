"""
Utility functions for the analyzer app.
"""
from django.core.cache import cache
from django.utils import timezone
import hashlib
import json


def get_client_ip(request):
    """
    Get the client's IP address from request.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def generate_cache_key(prefix, *args):
    """
    Generate a cache key from prefix and arguments.
    """
    key_parts = [str(prefix)]
    for arg in args:
        if isinstance(arg, (dict, list)):
            arg = json.dumps(arg, sort_keys=True)
        key_parts.append(str(arg))
    
    key = ':'.join(key_parts)
    
    # Hash if too long
    if len(key) > 250:
        key = f"{prefix}:{hashlib.md5(key.encode()).hexdigest()}"
    
    return key


def cache_result(timeout=300):
    """
    Decorator to cache function results.
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            cache_key = generate_cache_key(
                f"func:{func.__name__}",
                *args,
                **kwargs
            )
            
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout)
            return result
        
        return wrapper
    return decorator


def truncate_text(text, max_length=100, suffix='...'):
    """
    Truncate text to maximum length.
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_number(number):
    """
    Format large numbers with K, M, B suffixes.
    """
    if number < 1000:
        return str(number)
    elif number < 1_000_000:
        return f"{number/1000:.1f}K"
    elif number < 1_000_000_000:
        return f"{number/1_000_000:.1f}M"
    else:
        return f"{number/1_000_000_000:.1f}B"


def calculate_reading_time(text, words_per_minute=200):
    """
    Calculate estimated reading time for text.
    """
    word_count = len(text.split())
    minutes = word_count / words_per_minute
    
    if minutes < 1:
        return "< 1 minute"
    elif minutes < 2:
        return "1 minute"
    else:
        return f"{int(minutes)} minutes"


def is_arabic(text):
    """
    Check if text contains Arabic characters.
    """
    arabic_pattern = r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]'
    import re
    return bool(re.search(arabic_pattern, text))


def get_language_direction(language_code):
    """
    Get text direction for language.
    """
    rtl_languages = ['ar', 'fa', 'he', 'ur']
    return 'rtl' if language_code in rtl_languages else 'ltr'
