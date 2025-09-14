"""
Forms for the analyzer application.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
from .models import Analysis
import re


class AnalyzeURLForm(forms.Form):
    """
    Form for submitting a news URL or YouTube video for analysis.
    """
    url = forms.URLField(
        label=_('News Article or YouTube Video URL'),
        max_length=2048,
        widget=forms.URLInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': _('Enter news article or YouTube video URL here...'),
            'autofocus': True,
            'dir': 'ltr',  # Always LTR for URLs
        }),
        help_text=_('Paste the URL of a news article or YouTube video you want to verify')
    )
    
    def clean_url(self):
        """
        Validate and clean the URL.
        """
        url = self.cleaned_data['url']
        
        # Basic URL validation is already done by URLField
        # Additional custom validation
        
        # Check if URL is too short
        if len(url) < 10:
            raise ValidationError(_('Please enter a valid URL'))
        
        # Check for common non-news URL patterns (but allow YouTube)
        blocked_domains = [
            'facebook.com', 'twitter.com', 'instagram.com', 
            'tiktok.com', 'linkedin.com'
        ]
        for domain in blocked_domains:
            if domain in url.lower():
                raise ValidationError(
                    _('Please provide a direct link to a news article or YouTube video, not a social media post.')
                )
        
        # Check for file extensions that aren't articles
        invalid_extensions = ['.pdf', '.jpg', '.png', '.gif', '.zip', '.exe']
        for ext in invalid_extensions:
            if url.lower().endswith(ext):
                raise ValidationError(
                    _('Please provide a link to a news article, not a file.')
                )
        
        return url


class FeedbackForm(forms.Form):
    """
    Form for user feedback on analysis results.
    """
    FEEDBACK_CHOICES = [
        ('agree', _('I agree with the analysis')),
        ('disagree', _('I disagree with the analysis')),
        ('unsure', _('I am unsure about the analysis')),
    ]
    
    feedback = forms.ChoiceField(
        choices=FEEDBACK_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        }),
        required=True
    )
    
    comment = forms.CharField(
        label=_('Additional Comments'),
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': _('Share your thoughts about this analysis (optional)')
        }),
        required=False,
        max_length=1000
    )


class AdvancedAnalysisForm(forms.Form):
    """
    Advanced form with additional analysis options.
    """
    url = forms.URLField(
        label=_('News Article URL'),
        max_length=2048,
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'placeholder': _('Enter news article URL'),
        })
    )
    
    check_images = forms.BooleanField(
        label=_('Check images for manipulation'),
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    deep_fact_check = forms.BooleanField(
        label=_('Perform deep fact checking'),
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    check_sources = forms.BooleanField(
        label=_('Verify cited sources'),
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    language = forms.ChoiceField(
        label=_('Article Language'),
        choices=[
            ('auto', _('Auto-detect')),
            ('ar', _('Arabic')),
            ('en', _('English')),
            ('fr', _('French')),
        ],
        initial='auto',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )


class ReportGenerationForm(forms.Form):
    """
    Form for generating analysis reports.
    """
    FORMAT_CHOICES = [
        ('pdf', _('PDF Document')),
        ('json', _('JSON Data')),
        ('csv', _('CSV Spreadsheet')),
    ]
    
    format = forms.ChoiceField(
        label=_('Report Format'),
        choices=FORMAT_CHOICES,
        initial='pdf',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    include_technical = forms.BooleanField(
        label=_('Include technical details'),
        required=False,
        initial=False,
        help_text=_('Include ML model scores and technical analysis data')
    )
    
    include_sources = forms.BooleanField(
        label=_('Include source verification'),
        required=False,
        initial=True,
        help_text=_('Include information about cited sources')
    )
