"""
Core models - Abstract base models and mixins used across the application.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class TimestampedModel(models.Model):
    """
    Abstract model that provides self-updating created and modified fields.
    """
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)
    
    class Meta:
        abstract = True
        ordering = ['-created_at']


class UUIDModel(models.Model):
    """
    Abstract model that uses UUID as primary key instead of sequential integers.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """
    Abstract model that provides soft delete functionality.
    """
    is_deleted = models.BooleanField(_('Is deleted'), default=False, db_index=True)
    deleted_at = models.DateTimeField(_('Deleted at'), null=True, blank=True)
    
    class Meta:
        abstract = True
    
    def soft_delete(self):
        """Mark the record as deleted without actually deleting it."""
        from django.utils import timezone
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_deleted', 'deleted_at'])
    
    def restore(self):
        """Restore a soft-deleted record."""
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=['is_deleted', 'deleted_at'])


class SEOModel(models.Model):
    """
    Abstract model for SEO fields.
    """
    meta_title = models.CharField(
        _('Meta Title'), 
        max_length=60, 
        blank=True,
        help_text=_('SEO title (max 60 characters)')
    )
    meta_description = models.CharField(
        _('Meta Description'), 
        max_length=160, 
        blank=True,
        help_text=_('SEO description (max 160 characters)')
    )
    meta_keywords = models.CharField(
        _('Meta Keywords'), 
        max_length=255, 
        blank=True,
        help_text=_('Comma-separated keywords')
    )
    
    class Meta:
        abstract = True


class SingletonModel(models.Model):
    """
    Abstract singleton model - ensures only one instance exists.
    Useful for site-wide settings.
    """
    class Meta:
        abstract = True
    
    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        pass
    
    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj


class SiteSettings(SingletonModel, TimestampedModel):
    """
    Site-wide settings model.
    """
    site_name = models.CharField(
        _('Site Name'), 
        max_length=100, 
        default='Yaqin.ma'
    )
    site_tagline = models.CharField(
        _('Site Tagline'), 
        max_length=255,
        default=_('Verify News Authenticity with AI')
    )
    contact_email = models.EmailField(
        _('Contact Email'),
        default='contact@yaqin.ma'
    )
    
    # Analysis settings
    max_analyses_per_hour = models.IntegerField(
        _('Max Analyses per Hour'),
        default=10,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text=_('Maximum number of analyses per IP per hour')
    )
    analysis_timeout = models.IntegerField(
        _('Analysis Timeout (seconds)'),
        default=60,
        validators=[MinValueValidator(10), MaxValueValidator(300)],
        help_text=_('Maximum time for analysis in seconds')
    )
    
    # Feature flags
    enable_api = models.BooleanField(
        _('Enable API'),
        default=True,
        help_text=_('Enable/disable API access')
    )
    enable_registration = models.BooleanField(
        _('Enable Registration'),
        default=True,
        help_text=_('Allow new user registrations')
    )
    maintenance_mode = models.BooleanField(
        _('Maintenance Mode'),
        default=False,
        help_text=_('Enable maintenance mode')
    )
    
    # Social media
    twitter_handle = models.CharField(
        _('Twitter Handle'),
        max_length=50,
        blank=True
    )
    facebook_page = models.URLField(
        _('Facebook Page'),
        blank=True
    )
    
    class Meta:
        verbose_name = _('Site Settings')
        verbose_name_plural = _('Site Settings')
    
    def __str__(self):
        return self.site_name
