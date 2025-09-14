# Yaqin.ma - AI-Powered News Verification Platform

## 🎯 Overview

Yaqin.ma (يقين.ما) is a Django-based web platform that uses artificial intelligence to detect and verify fake news in Arabic, French, and English. Built as a master's degree project to demonstrate advanced Django skills and ML integration.

## 🚀 Features

### Core Functionality
- **News Analysis**: Submit news article URLs for instant verification
- **Multi-language Support**: Arabic, French, and English (with RTL support)
- **AI-Powered Detection**: Multiple ML models for comprehensive analysis
- **Source Reputation Tracking**: Monitor and rate news sources
- **Detailed Reports**: Generate PDF/JSON/CSV analysis reports

### Advanced Django Features Demonstrated
- **Custom User Model** with extended fields
- **Class-Based Views (CBVs)** throughout the application
- **Custom Middleware** for analytics, rate limiting, and maintenance mode
- **Custom Context Processors** for global template variables
- **Django Signals** for automatic model updates
- **Custom Management Commands** for maintenance tasks
- **Advanced ORM Usage** with select_related, prefetch_related, annotations
- **Custom Template Tags and Filters**
- **Internationalization (i18n)** with Arabic RTL support
- **Database Caching** for performance optimization
- **Custom Admin Interface** with actions and customizations
- **Django Forms** with custom validators
- **RESTful API** using Django REST Framework

## 📁 Project Structure

```
yaqin_project/
├── yaqin/                  # Main project configuration
│   ├── settings.py        # Django settings
│   ├── urls.py           # Root URL configuration
│   ├── wsgi.py          # WSGI configuration
│   └── asgi.py          # ASGI configuration
├── apps/
│   ├── core/            # Core functionality and base models
│   ├── analyzer/        # Main news analysis application
│   ├── accounts/        # User management
│   ├── dashboard/       # Admin dashboard
│   └── api/            # REST API
├── templates/          # HTML templates
├── static/            # Static files (CSS, JS)
├── media/             # User uploaded files
├── locale/            # Translation files
└── ml_models/         # Machine learning models
```

## 🛠️ Technologies Used

### Backend
- **Django 5.0.1** - Latest Django version
- **PostgreSQL/SQLite** - Database
- **Python 3.10+** - Programming language

### Machine Learning
- **Transformers** - Hugging Face transformers for NLP
- **scikit-learn** - Traditional ML algorithms
- **PyTorch** - Deep learning framework
- **Newspaper3k** - Article extraction
- **BeautifulSoup4** - Web scraping

### Frontend
- **Bootstrap 5** - UI framework
- **Plotly.js** - Interactive charts
- **Arabic Reshaper** - Arabic text handling

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- pip and virtualenv
- PostgreSQL (optional, SQLite used by default)

### Setup Steps

1. **Clone the repository**
```bash
cd /Users/simo/Master\ IAA/S2/PythonWeb/
cd yaqin_project
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
# Create .env file in project root
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
```

5. **Run migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create cache table**
```bash
python manage.py createcachetable
```

7. **Create superuser**
```bash
python manage.py createsuperuser
```

8. **Collect static files**
```bash
python manage.py collectstatic
```

9. **Load initial data (optional)**
```bash
python manage.py loaddata initial_sources.json
```

10. **Run development server**
```bash
python manage.py runserver
```

Visit http://localhost:8000 to see the application.

## 🎮 Usage

### For Users (No Login Required)
1. Visit the homepage
2. Enter a news article URL in the search bar
3. Click "Analyze" to verify the article
4. View detailed analysis results including:
   - Credibility score
   - Verdict (Real/Fake/Unclear)
   - Linguistic analysis
   - Source reputation
   - Fact-checking results
   - Bias detection

### For Administrators
1. Login at `/admin/`
2. Access the dashboard at `/dashboard/`
3. View statistics:
   - Total analyses performed
   - Verdict distribution
   - Source reputation rankings
   - User activity metrics
4. Manage:
   - News sources (verify/blacklist)
   - User accounts
   - System settings

## 🔧 Django Features Showcase

### 1. Custom User Model
```python
# apps/accounts/models.py
class User(AbstractUser):
    timezone = models.CharField(...)
    preferred_language = models.CharField(...)
    is_researcher = models.BooleanField(...)
```

### 2. Class-Based Views
```python
# apps/analyzer/views.py
class AnalyzeView(FormView):
    template_name = 'analyzer/analyze.html'
    form_class = AnalyzeURLForm
```

### 3. Custom Middleware
```python
# apps/core/middleware.py
class RateLimitMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Rate limiting logic
```

### 4. Django Signals
```python
# apps/analyzer/signals.py
@receiver(post_save, sender=Analysis)
def update_source_reputation(sender, instance, **kwargs):
    # Auto-update source reputation
```

### 5. Custom Management Commands
```bash
python manage.py train_models
python manage.py update_reputations
python manage.py cleanup_old_analyses
```

### 6. Advanced ORM Queries
```python
# Using annotations and aggregations
Analysis.objects.filter(
    created_at__date=today
).values('verdict').annotate(
    count=Count('verdict'),
    avg_confidence=Avg('confidence_level')
)
```

### 7. Custom Template Tags
```python
# templatetags/analyzer_tags.py
@register.filter
def credibility_badge(score):
    return get_badge_html(score)

@register.inclusion_tag('includes/chart.html')
def render_analysis_chart(analysis):
    return {'data': prepare_chart_data(analysis)}
```

## 📊 API Documentation

### Endpoints

#### Get Analysis Result
```
GET /api/v1/analysis/{uuid}/
```

#### Submit URL for Analysis
```
POST /api/v1/analyze/
{
    "url": "https://example.com/article"
}
```

#### Get Source Reputation
```
GET /api/v1/sources/{domain}/
```

## 🌍 Internationalization

The platform supports three languages with full RTL support for Arabic:

```python
LANGUAGES = [
    ('ar', 'العربية'),
    ('en', 'English'),
    ('fr', 'Français'),
]
```

### Translation Commands
```bash
# Create/update translation files
python manage.py makemessages -l ar
python manage.py makemessages -l fr

# Compile translations
python manage.py compilemessages
```

## 🔒 Security Features

- CSRF protection enabled
- XSS protection via Django's template system
- SQL injection protection via ORM
- Rate limiting for anonymous users
- Session security configured
- Password validation rules
- Secure cookie settings (production)

## 📈 Performance Optimizations

- Database query optimization with select_related/prefetch_related
- Database-level caching
- Template fragment caching
- Static file compression
- Lazy loading of heavy components
- Pagination for list views

## 🧪 Testing

Run the test suite:
```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.analyzer

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## 📝 Custom Management Commands

### Update Source Reputations
```bash
python manage.py update_reputations
```

### Clean Old Analyses
```bash
python manage.py cleanup_old_analyses --days 30
```

### Generate Sample Data
```bash
python manage.py generate_sample_data
```

## 🚀 Deployment

### Production Settings
1. Set `DEBUG = False`
2. Configure allowed hosts
3. Use PostgreSQL database
4. Configure static files with WhiteNoise
5. Set up proper SECRET_KEY
6. Enable HTTPS/SSL
7. Configure email backend

### Docker Deployment
```bash
docker-compose up -d
```

### Gunicorn + Nginx
```bash
gunicorn yaqin.wsgi:application --bind 0.0.0.0:8000
```

## 📊 Database Schema

Key models and their relationships:
- **User** (Custom user model)
- **NewsSource** (News outlets)
- **NewsArticle** (Scraped articles)
- **Analysis** (Analysis results)
- **AnalysisReport** (Generated reports)

## 🎨 UI/UX Features

- Responsive design (mobile-first)
- RTL support for Arabic
- Dark/Light mode (planned)
- Interactive charts with Plotly
- Real-time form validation
- Loading animations
- Toast notifications

## 🔄 Future Enhancements

- [ ] Real-time analysis with WebSockets
- [ ] Browser extension for quick verification
- [ ] WhatsApp bot integration
- [ ] Social media post verification
- [ ] Image manipulation detection
- [ ] Video deepfake detection
- [ ] Collaborative fact-checking
- [ ] API rate limiting with tokens
- [ ] Machine learning model fine-tuning interface
- [ ] Advanced analytics dashboard

## 👥 Contributing

This is an educational project for a master's degree program. However, suggestions and feedback are welcome!

## 📄 License

This project is developed for educational purposes as part of a Master's degree in IAA.

## 🙏 Acknowledgments

- Anthropic for Claude AI assistance
- Hugging Face for transformer models
- Django Software Foundation
- Open source community

## 📧 Contact

For questions or feedback about this educational project, please contact through the university program.

---

**Note**: This is a demonstration project showcasing Django capabilities and ML integration for educational purposes. The fake news detection models are simplified versions for demonstration and should not be used as the sole source for news verification in production environments.
