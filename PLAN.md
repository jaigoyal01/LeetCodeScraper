# LeetcodeScrapper → Interview Preparation Tool

## Context
The project currently scrapes LeetCode discussion posts but produces raw data dumps. The goal is to transform it into an **interview preparation tool** that gathers, structures, and summarizes interview experiences by company. Key gaps: no pagination (only first page), no persistent storage, no company detection, no AI-powered insights.

## User Choices
- **Database**: Supabase (free hosted PostgreSQL)
- **LLM**: OpenAI API (GPT-4o-mini)
- **Pagination**: Both Selenium scroll + GraphQL API (with auto-fallback)

---

## Phase 1: Pagination & Improved Scraping

### 1A. Selenium Scroll Pagination
**Modify**: `enhanced_scraper.py`
- Add `_scroll_and_load_more(self, target_count)` method to `EnhancedLeetCodeScraper`
  - After initial page load, scroll to bottom in a loop
  - `driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")`
  - Wait between scrolls, break after 3 consecutive scrolls with no new posts
- Modify `extract_post_list()` to call scroll method when `max_posts > initial links found`

**Modify**: `config.py`
- Add `scroll_pause_time: 2` and `max_scroll_attempts: 20` to `SELENIUM_SETTINGS`

### 1B. GraphQL API Client
**Create**: `graphql_client.py`
- `LeetCodeGraphQLClient` class with:
  - `fetch_discuss_topics(category_slug, skip, limit, order_by)` - paginated topic list
  - `fetch_discuss_topic_detail(topic_id)` - full content for a single topic
  - `fetch_all_topics(category_slug, max_posts, page_size)` - auto-paginate
  - Rate limiting with exponential backoff
  - Output matches existing post dict shape for compatibility
- Reverse-engineer the GraphQL query from LeetCode's browser network requests first

**Modify**: `config.py`
- Add `GRAPHQL_URL` and `GRAPHQL_SETTINGS` (page_size, rate_limit_delay, max_retries)

### 1C. CLI Integration
**Modify**: `scraper_with_filters.py`
- Add `--scrape-method` arg: `selenium | graphql | auto` (default: auto)
- Auto mode: try GraphQL first, fall back to Selenium on failure

### 1D. Dependencies
- Add `requests>=2.31.0` to `requirements.txt`

### 1E. Tests
- **Create**: `tests/test_graphql_client.py` - mock `requests.Session.post`, test pagination logic
- **Modify**: `tests/test_scraper.py` - test `_scroll_and_load_more()`

---

## Phase 2: Supabase Database & Deduplication

### 2A. Database Schema
**Create**: `supabase_schema.sql`

**Table: `posts`**
- `id` UUID PK, `leetcode_post_id` TEXT UNIQUE (from URL), `url`, `title`, `author`
- `timestamp_raw` TEXT, `timestamp_parsed` TIMESTAMPTZ
- `votes_raw`/`votes_numeric`, `comments_raw`/`comments_numeric`, `views_raw`/`views_numeric`
- `preview_content`, `complete_content`, `content_length`, `source_category`
- `scrape_method`, `first_scraped_at`, `last_updated_at`, `content_hash` (SHA256)

**Table: `scrape_runs`**
- `id` UUID PK, `started_at`, `completed_at`, `scrape_method`, `categories` TEXT[]
- `total_found`, `new_posts`, `updated_posts`, `skipped_duplicates`, `filters_applied` JSONB, `status`

**Table: `post_tags`**
- `id` UUID PK, `post_id` FK→posts, `tag_type` (company/role/round_type/topic), `tag_value`
- `confidence` FLOAT, `source` (manual/ai/keyword), UNIQUE(post_id, tag_type, tag_value)

**Table: `ai_extractions`**
- `id` UUID PK, `post_id` FK→posts, `extraction_type`, `model_used`, `prompt_version`
- `raw_response` JSONB, `structured_data` JSONB, `tokens_used`, `cost_usd`

**Table: `company_summaries`**
- `id` UUID PK, `company_name` UNIQUE, `total_posts`, `summary_text`
- `interview_patterns` JSONB, `common_topics` TEXT[], `difficulty_distribution` JSONB

### 2B. Database Client
**Create**: `db.py`
- `DatabaseClient` class using `supabase-py`
- Key methods: `upsert_post()`, `batch_upsert_posts()`, `get_existing_post_ids()`, `is_post_scraped()`, `create_scrape_run()`, `complete_scrape_run()`, `get_posts_by_category()`, `get_unprocessed_posts()`, `search_posts()`
- Dedup via `leetcode_post_id` extracted from URL with regex
- Content change detection via `content_hash`

### 2C. Integration
**Modify**: `enhanced_scraper.py`
- Add optional `db_client` param to `__init__`
- In `extract_post_list()`: check existing posts for incremental scraping
- In `save_data()`: persist to DB alongside file export

**Modify**: `scraper_with_filters.py`
- Add flags: `--use-db`, `--db-only`, `--force-rescrape`, `--incremental`

**Modify**: `utils.py`
- Add `extract_post_id_from_url()` and `compute_content_hash()` helpers

### 2D. Environment Config
**Create**: `.env.example` with `SUPABASE_URL`, `SUPABASE_KEY`, `OPENAI_API_KEY`, `LEETCODE_SESSION`
**Modify**: `config.py` - add `load_dotenv()` at top
**Modify**: `.gitignore` - verify `.env` is excluded (already present)

### 2E. Dependencies
- Add `supabase>=2.0.0`, `python-dotenv>=1.0.0` to `requirements.txt`

### 2F. Tests
- **Create**: `tests/test_db.py` - mock Supabase client, test upsert/dedup/hash logic
- **Modify**: `tests/conftest.py` - add `mock_db_client` fixture

---

## Phase 3: Company Extraction & Keyword Tagging

### 3A. Tag Detection Engine
**Create**: `tagging.py`
- `PostTagger` class with pre-compiled regex patterns
- Dictionaries: `KNOWN_COMPANIES` (200+ with aliases), `ROUND_TYPES`, `ROLE_LEVELS`, `TOPICS`
- Methods: `extract_companies()`, `extract_round_types()`, `extract_roles()`, `extract_topics()`, `tag_post()`
- Searches both title (higher confidence) and content
- Returns structured tags with confidence scores

### 3B. CLI Integration
**Modify**: `scraper_with_filters.py`
- Add `--tag` flag to enable auto-tagging
- Add `--company` flag to filter results by company name
- Persist tags to `post_tags` table when `--use-db` is active

### 3C. Tests
- **Create**: `tests/test_tagging.py` - test with real post data ("Tcs interview" → company=tcs, "Visa hackerank OA" → company=visa + round=oa)

---

## Phase 4: AI-Powered Structured Extraction & Summarization

### 4A. OpenAI Extractor
**Create**: `ai_extractor.py`
- `InterviewExperience` Pydantic model: company, role, level, location, interview_date, round_types, topics_asked, difficulty, outcome, key_questions, tips, summary, is_interview_experience
- `AIExtractor` class with rate limiting
  - `extract_structured_data(post)` - uses OpenAI structured outputs (`response_format`)
  - `batch_extract(posts, db_client)` - process multiple posts
- System prompt template for extraction
- Default model: `gpt-4o-mini` (cost-efficient: ~$0.30 per 1000 posts)

### 4B. Company Summarizer
**Create**: `summarizer.py`
- `CompanySummarizer` class
  - `generate_company_summary(company_name)` - fetch posts → aggregate stats → generate guide
  - Outputs: interview process overview, common topics, tips, round expectations
  - Stores results in `company_summaries` table

### 4C. CLI Integration
**Modify**: `scraper_with_filters.py`
- Add `--ai-extract` flag to run OpenAI extraction on scraped posts
- Add `--summarize-company <name>` to generate prep guide for a company
- Add `--summarize-all` to generate guides for all companies with 3+ posts
- Add `--ai-model` to override default model

### 4D. Dependencies
- Add `openai>=1.0.0`, `pydantic>=2.0.0` to `requirements.txt`

### 4E. Tests
- **Create**: `tests/test_ai_extractor.py` - mock OpenAI client, test structured output parsing
- **Create**: `tests/test_summarizer.py` - mock DB + AI, test aggregation and summary generation

---

## Phase 5: Polish & Logging

### 5A. Logging
**Create**: `logger.py` - centralized logging setup (console + optional file)
**Modify**: All modules - replace `print()` with `logger.info()`/`logger.error()`/`logger.debug()`
- Add `--log-file` and `--debug` CLI flags

### 5B. Pipeline Refactor
**Modify**: `scraper_with_filters.py` - refactor `main()` into clean pipeline:
1. Init services → 2. Handle summary-only commands → 3. Scrape → 4. Filter → 5. Tag → 6. AI extract → 7. Save

### 5C. Backward Compatibility
All new flags are opt-in (default False/None). Existing commands work unchanged:
```bash
python scraper_with_filters.py --max-posts 10
python scraper_with_filters.py --category interview-question --keywords "Google"
```

---

## New Files Summary
| File | Phase | Purpose |
|------|-------|---------|
| `graphql_client.py` | 1 | GraphQL pagination client |
| `db.py` | 2 | Supabase database client |
| `supabase_schema.sql` | 2 | SQL DDL for all tables |
| `.env.example` | 2 | Environment variable template |
| `tagging.py` | 3 | Company/role/topic detection |
| `ai_extractor.py` | 4 | OpenAI structured extraction |
| `summarizer.py` | 4 | Company summary generation |
| `logger.py` | 5 | Centralized logging |
| `tests/test_graphql_client.py` | 1 | GraphQL tests |
| `tests/test_db.py` | 2 | Database tests |
| `tests/test_tagging.py` | 3 | Tagging tests |
| `tests/test_ai_extractor.py` | 4 | AI extraction tests |
| `tests/test_summarizer.py` | 4 | Summarizer tests |

## Modified Files Summary
| File | Phases | Key Changes |
|------|--------|-------------|
| `enhanced_scraper.py` | 1, 2 | Scroll pagination, optional DB client |
| `scraper_with_filters.py` | 1-5 | New CLI flags, pipeline refactor |
| `config.py` | 1, 2 | GraphQL settings, dotenv, scroll settings |
| `utils.py` | 2 | URL ID extraction, content hashing |
| `requirements.txt` | 1, 2, 4 | New dependencies |
| `tests/conftest.py` | 2, 3 | New fixtures |

---

## Verification Plan
1. **Phase 1**: Run `python scraper_with_filters.py --max-posts 50 --scrape-method selenium` and verify 50 posts are scraped (vs ~20 before). Try `--scrape-method graphql`.
2. **Phase 2**: Run with `--use-db --incremental`, verify posts appear in Supabase dashboard. Run again and verify duplicates are skipped.
3. **Phase 3**: Run with `--tag --company Google`, verify company detection in output JSON.
4. **Phase 4**: Run with `--ai-extract --use-db`, verify structured data in `ai_extractions` table. Run `--summarize-company Google`.
5. **Phase 5**: Run existing commands (no new flags) and verify identical behavior to current version.
6. **Tests**: `python -m pytest tests/ -v` passes for all phases.
