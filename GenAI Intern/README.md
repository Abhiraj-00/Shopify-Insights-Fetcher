# Shopify Store Insights-Fetcher Application

A comprehensive FastAPI-based application that extracts insights from Shopify stores without using official APIs. The application provides detailed brand analysis, competitor insights, and a modern web interface.

## Features

### Mandatory Features ✅

- **Product Catalog Extraction**: Complete list of products from Shopify stores
- **Hero Products Analysis**: Products featured on homepage
- **Policy Extraction**: Privacy policy, return/refund policies
- **FAQ Extraction**: Brand FAQs with intelligent parsing
- **Social Media Links**: Instagram, Facebook, TikTok handles
- **Contact Information**: Email addresses, phone numbers
- **Brand Context**: About section and brand description
- **Important Links**: Order tracking, contact pages, blogs

### Bonus Features ✅

- **Competitor Analysis**: Automatic competitor discovery and analysis
- **Database Persistence**: MySQL database for data storage
- **Modern UI**: Glass-morphism design with translucent effects
- **LLM Integration**: Groq API for data structuring

## Tech Stack

- **Backend**: FastAPI (Python 3.8+)
- **Database**: MySQL with SQLAlchemy ORM
- **Web Scraping**: BeautifulSoup4, Selenium, Requests
- **LLM**: Groq API (openai/gpt-oss-20b)
- **Frontend**: HTML/CSS/JavaScript with modern glass-morphism design
- **Testing**: Pytest

## Installation

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables (see `.env.example`)
5. Run database migrations:
   ```bash
   alembic upgrade head
   ```
6. Start the application:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Endpoints

### Main Endpoints

- `POST /api/v1/analyze-store`: Analyze a Shopify store
- `GET /api/v1/store/{store_id}`: Get stored analysis
- `POST /api/v1/competitor-analysis`: Get competitor analysis
- `GET /api/v1/health`: Health check

### Example Usage

```bash
curl -X POST "http://localhost:8000/api/v1/analyze-store" \
     -H "Content-Type: application/json" \
     -d '{"website_url": "https://memy.co.in"}'
```

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database connection and setup
│   ├── models/                 # SQLAlchemy models
│   ├── schemas/                # Pydantic schemas
│   ├── api/                    # API routes
│   ├── services/               # Business logic
│   ├── scrapers/               # Web scraping modules
│   └── utils/                  # Utility functions
├── static/                     # Static files (CSS, JS, images)
├── templates/                  # HTML templates
├── tests/                      # Test files
├── alembic/                    # Database migrations
├── requirements.txt
└── README.md
```

## Environment Variables

Create a `.env` file with:

```
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=mysql://user:password@localhost/shopify_insights
SECRET_KEY=your_secret_key
DEBUG=True
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License
