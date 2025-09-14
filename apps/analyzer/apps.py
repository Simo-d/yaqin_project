from django.apps import AppConfig


class AnalyzerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.analyzer'
    verbose_name = 'News Analyzer'
    
    def ready(self):
        """Import signal handlers when Django starts."""
        try:
            import apps.analyzer.signals
        except ImportError:
            pass
