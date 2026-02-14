# LeetCode Interview Prep Scraper

A tool that scrapes LeetCode discussion posts, extracts structured interview data using AI, and provides a dashboard for interview preparation.

## Features

- **Two-phase scraping**: Extracts post metadata + full content from LeetCode discussions
- **Scroll pagination**: Scrapes beyond the first page using infinite scroll simulation
- **GraphQL API support**: Faster alternative scraping method via LeetCode's internal API
- **Company & topic tagging**: Auto-detects 150+ companies, interview rounds, roles, and technical topics
- **AI-powered extraction**: Uses GPT-4o to extract structured interview data (companies, role, difficulty, questions asked, tips, outcome)
- **Supabase database**: Persistent storage with deduplication and incremental scraping
- **Streamlit dashboard**: Interactive UI to browse, filter, and analyze interview data

## Quick Setup

### 1. Clone and install

```bash
git clone <repo-url>
cd LeetcodeScrapper
python -m venv .venv
.venv/Scripts/activate  # Windows
# source .venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

### 2. Configure environment

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Required:
- **SUPABASE_URL** and **SUPABASE_KEY**: Create a free project at [supabase.com](https://supabase.com)
- **AZURE_OPENAI_ENDPOINT** and **AZURE_OPENAI_KEY**: For AI extraction (Azure OpenAI)

### 3. Create database tables

Run `supabase_schema.sql` in your Supabase SQL Editor, or via psql:

```bash
psql $DATABASE_URL -f supabase_schema.sql
```

### 4. Run the dashboard

```bash
streamlit run dashboard.py
```

Open http://localhost:8501 in your browser.

## CLI Commands

### Basic scraping

```bash
# Scrape 10 posts from main discussion page
python scraper_with_filters.py --max-posts 10

# Scrape from a specific category
python scraper_with_filters.py --category interview-question --max-posts 20

# Scrape multiple categories
python scraper_with_filters.py --categories "interview-question,system-design,career" --max-posts 30
```

### With database storage

```bash
# Scrape and store in Supabase (auto-skips duplicates)
python scraper_with_filters.py --max-posts 20 --use-db

# Force re-scrape even if posts exist
python scraper_with_filters.py --max-posts 20 --use-db --force-rescrape
```

### With tagging and AI extraction

```bash
# Auto-tag companies, topics, roles, round types
python scraper_with_filters.py --max-posts 20 --use-db --tag

# AI-powered structured extraction (uses GPT-4o)
python scraper_with_filters.py --max-posts 10 --use-db --tag --ai-extract

# Filter by company
python scraper_with_filters.py --max-posts 20 --tag --company Google
```

### Filtering options

```bash
# Filter by keywords in title
python scraper_with_filters.py --keywords "Google,Amazon,System Design"

# Exclude keywords
python scraper_with_filters.py --exclude-keywords "beginner,spam"

# Filter by stats
python scraper_with_filters.py --min-votes 5 --min-views 100

# Filter by author
python scraper_with_filters.py --author "username"

# Recent posts only
python scraper_with_filters.py --max-age-days 7
```

### Scraping method

```bash
# Use Selenium (browser-based, default)
python scraper_with_filters.py --scrape-method selenium --max-posts 20

# Use GraphQL API (faster, no browser needed)
python scraper_with_filters.py --scrape-method graphql --max-posts 50

# Auto: try GraphQL first, fallback to Selenium
python scraper_with_filters.py --scrape-method auto --max-posts 50
```

### Company summaries

```bash
# Generate AI interview prep guide for a company
python scraper_with_filters.py --summarize-company Google

# Generate guides for all companies with 3+ posts
python scraper_with_filters.py --summarize-all
```

### Output formats

```bash
# JSON only
python scraper_with_filters.py --output-format json --max-posts 10

# Excel only
python scraper_with_filters.py --output-format excel --max-posts 10

# Database only (no file export)
python scraper_with_filters.py --db-only --use-db --max-posts 10
```

## Dashboard

Run with `streamlit run dashboard.py`. Features:

| Tab | Description |
|-----|-------------|
| **Overview** | Metrics, top companies, topics, difficulty & outcome charts |
| **Browse Posts** | Filterable table with expandable post details, AI analysis, and LeetCode links |
| **Company Deep Dive** | Per-company stats, topics, questions, and prep guide |
| **Scrape History** | All scrape runs with stats |
| **Scrape New Posts** | Trigger scrapes from the UI with filters and live progress |

Sidebar filters: Company, Category, Difficulty, Outcome, Min Votes, Min Views, Text Search.

## Project Structure

```
LeetcodeScrapper/
  config.py              # Configuration (URLs, settings, env vars)
  enhanced_scraper.py    # Core Selenium scraper with scroll pagination
  graphql_client.py      # GraphQL API alternative scraper
  scraper_with_filters.py # CLI entry point with all flags
  tagging.py             # Rule-based company/topic/role detection (150+ companies)
  ai_extractor.py        # Azure OpenAI structured extraction
  summarizer.py          # Company interview prep guide generator
  db.py                  # Supabase database client
  dashboard.py           # Streamlit dashboard
  utils.py               # Utility functions
  logger.py              # Logging setup
  supabase_schema.sql    # Database schema (5 tables)
  requirements.txt       # Python dependencies
  .env.example           # Environment variable template
  tests/                 # Test suite (45+ tests)
```

## Database Schema

| Table | Purpose |
|-------|---------|
| `posts` | All scraped discussion posts with metadata |
| `post_tags` | Company, role, round type, topic tags per post |
| `ai_extractions` | GPT-4o structured extraction results |
| `scrape_runs` | Scraping session tracking |
| `company_summaries` | AI-generated interview prep guides |

## Running Tests

```bash
# All tests
python -m pytest tests/ -v

# Specific module
python -m pytest tests/test_tagging.py -v
python -m pytest tests/test_db.py -v
python -m pytest tests/test_ai_extractor.py -v
```

## Requirements

- Python 3.7+
- Chrome browser (for Selenium scraping)
- Supabase account (free tier)
- Azure OpenAI API access (for AI features)
