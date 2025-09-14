"""
Custom user model for the Yaqin.ma platform.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Extended user model with additional fields.
    """
    # Additional fields
    timezone = models.CharField(
        _('Timezone'),
        max_length=50,
        default='Africa/Casablanca',
        help_text=_('User timezone for display purposes')
    )
    
    preferred_language = models.CharField(
        _('Preferred Language'),
        max_length=10,
        choices=[
            ('ar', _('Arabic')),
            ('en', _('English')),
            ('fr', _('French')),
        ],
        default='ar'
    )
    
    is_researcher = models.BooleanField(
        _('Is Researcher'),
        default=False,
        help_text=_('Has access to advanced research features')
    )
    
    organization = models.CharField(
        _('Organization'),
        max_length=255,
        blank=True
    )
    
    bio = models.TextField(
        _('Bio'),
        blank=True,
        max_length=500
    )
    
    # Analytics preferences
    receive_reports = models.BooleanField(
        _('Receive Reports'),
        default=False,
        help_text=_('Receive weekly analysis reports via email')
    )
    
    # Tracking
    last_activity = models.DateTimeField(
        _('Last Activity'),
        null=True,
        blank=True
    )
    
    total_analyses = models.IntegerField(
        _('Total Analyses'),
        default=0
    )
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
    
    def __str__(self):
        return self.get_full_name() or self.username
