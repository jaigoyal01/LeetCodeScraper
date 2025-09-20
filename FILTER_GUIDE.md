# LeetCode Scraper - Filter Options Guide

This guide explains all available filtering options for the LeetCode discussions scraper.

## Quick Start

```bash
# Basic usage - scrape 10 posts
python scraper_with_filters.py --max-posts 10

# Show all available options
python scraper_with_filters.py --help
```

## All Filter Options

### Basic Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--max-posts` | integer | 10 | Maximum number of posts to scrape |
| `--verbose` | flag | False | Enable detailed output |
| `--headless` | flag | True | Run browser in headless mode |

### Category Filtering

| Option | Type | Options | Description |
|--------|------|---------|-------------|
| `--category` | choice | all, interview, general-discussion, study-guide, career, system-design, compensation | Discussion category to scrape |

### Content Filtering

| Option | Type | Description | Example |
|--------|------|-------------|---------|
| `--keywords` | string | Keywords to include in title | `--keywords "Google,Amazon,Interview"` |
| `--exclude-keywords` | string | Keywords to exclude from title | `--exclude-keywords "spam,ads"` |
| `--min-content-length` | integer | Minimum content length in characters | `--min-content-length 100` |

### Author Filtering

| Option | Type | Description | Example |
|--------|------|-------------|---------|
| `--author` | string | Filter by specific author | `--author "LeetCode"` |
| `--exclude-author` | string | Exclude posts by author | `--exclude-author "spammer"` |

### Stats Filtering

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--min-votes` | integer | 0 | Minimum number of votes |
| `--min-views` | integer | 0 | Minimum number of views |
| `--min-comments` | integer | 0 | Minimum number of comments |

**Note:** Stats support K/M notation (e.g., "24.8K" = 24,800)

### Time Filtering

| Option | Type | Description | Example |
|--------|------|-------------|---------|
| `--max-age-days` | integer | Maximum age of posts in days | `--max-age-days 7` (last week) |

### Output Options

| Option | Type | Options | Default | Description |
|--------|------|---------|---------|-------------|
| `--output-format` | choice | both, json, excel | both | Output file format |
| `--output-prefix` | string | Custom prefix for output files | `--output-prefix "interview_posts"` |

## Example Commands

### 1. Basic Category Filtering
```bash
# Get 20 interview posts
python scraper_with_filters.py --category interview --max-posts 20

# Get system design posts
python scraper_with_filters.py --category system-design --max-posts 15
```

### 2. Keyword Filtering
```bash
# Posts about FAANG companies
python scraper_with_filters.py --keywords "Google,Amazon,Facebook,Apple,Netflix" --max-posts 20

# Exclude certain topics
python scraper_with_filters.py --exclude-keywords "beginner,easy" --min-votes 5
```

### 3. Quality Filtering
```bash
# High-quality posts only
python scraper_with_filters.py --min-votes 10 --min-views 1000 --min-comments 5

# Long-form content
python scraper_with_filters.py --min-content-length 500 --max-posts 10
```

### 4. Author Filtering
```bash
# Posts by specific user
python scraper_with_filters.py --author "experienced_dev" --max-posts 10

# Exclude spam accounts
python scraper_with_filters.py --exclude-author "spam_account" --min-votes 2
```

### 5. Time-based Filtering
```bash
# Recent posts only (last 7 days)
python scraper_with_filters.py --max-age-days 7 --min-views 100

# Fresh content from last 3 days
python scraper_with_filters.py --max-age-days 3 --category interview
```

### 6. Combined Filtering
```bash
# Popular recent interview posts about FAANG
python scraper_with_filters.py \
  --category interview \
  --keywords "Google,Amazon,Meta" \
  --min-votes 5 \
  --min-views 500 \
  --max-age-days 14 \
  --max-posts 15

# High-quality system design discussions
python scraper_with_filters.py \
  --category system-design \
  --min-votes 10 \
  --min-comments 3 \
  --min-content-length 300 \
  --exclude-keywords "basic,beginner" \
  --max-posts 10
```

### 7. Output Customization
```bash
# JSON only with custom filename
python scraper_with_filters.py \
  --output-format json \
  --output-prefix "faang_interviews" \
  --keywords "Google,Amazon" \
  --max-posts 20

# Excel export for analysis
python scraper_with_filters.py \
  --output-format excel \
  --output-prefix "analysis_data" \
  --min-votes 5 \
  --verbose
```

## Filter Logic

### How Filters Work
1. **Extraction Phase**: Scraper gets more posts than requested (up to 3x) to account for filtering
2. **Filtering Phase**: Each filter is applied sequentially - posts must pass ALL filters
3. **Content Phase**: Full content is extracted only for posts that pass filters
4. **Limit Phase**: Final results are limited to `--max-posts`

### Filter Order
Filters are applied in this order:
1. Keywords (include)
2. Exclude keywords
3. Author (include)
4. Exclude author  
5. Min votes
6. Min views
7. Min comments
8. Min content length

### Stats Number Parsing
The scraper automatically converts:
- `"24.8K"` → 24,800
- `"1.2M"` → 1,200,000
- `"2.5B"` → 2,500,000,000
- `"123"` → 123

## Output Files

Files are saved to `exported_data/` with timestamp:
- JSON: `filtered_posts_20241201_143022.json`
- Excel: `filtered_posts_20241201_143022.xlsx`
- Custom: `interview_posts_20241201_143022.xlsx`

## Performance Tips

1. **Use appropriate max-posts**: Start with 10-20 for testing
2. **Combine filters wisely**: More filters = fewer results but higher quality
3. **Use verbose mode**: `--verbose` shows why posts are filtered out
4. **Category filtering**: More efficient than keyword filtering
5. **Content length**: Applied after extraction, so it doesn't improve performance

## Troubleshooting

### No results after filtering?
- Reduce filter strictness (lower min-votes, min-views)
- Remove exclude-keywords
- Use `--verbose` to see why posts are filtered out

### Too many/few results?
- Adjust `--max-posts`
- Add more restrictive filters (min-votes, keywords)
- Use different categories

### Slow performance?
- Reduce `--max-posts`
- Use `--headless` mode (default)
- Focus on specific categories instead of 'all'