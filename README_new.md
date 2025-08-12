# LeetCode Discussions Scraper

A Python-based web scraper for extracting discussion posts from LeetCode's discussion forum with complete post content.

## Features

- **Complete Content Extraction**: Gets full post content (not just previews) by visiting individual post pages
- **Two-Phase Scraping**: First extracts post list, then gets complete content from individual posts
- **Data Export**: Saves data to both JSON and Excel formats
- **Robust Extraction**: Handles dynamic content loading with Selenium
- **Clean Output**: Organized data with titles, authors, timestamps, votes, comments, and complete content

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Scraper**:
   ```python
   from enhanced_scraper import EnhancedLeetCodeScraper
   
   scraper = EnhancedLeetCodeScraper()
   df = scraper.run_complete_scrape(max_posts=10)
   scraper.close()
   ```

3. **Extract Single Post**:
   ```bash
   python extract_post_body.py
   # Enter post URL when prompted
   ```

## Project Structure

```
LeetcodeScrapper/
├── enhanced_scraper.py    # Main scraper class
├── extract_post_body.py   # Single post extraction tool
├── config.py              # Configuration settings
├── utils.py               # Utility functions
├── quick_test.py          # Testing script
├── requirements.txt       # Dependencies
├── exported_data/         # Output directory for scraped data
└── README.md             # This file
```

## Output Data

Each scraped post contains:
- **url**: Full URL to the discussion post
- **title**: Post title (cleaned)
- **author**: Post author
- **timestamp**: When the post was created
- **votes**: Number of votes/likes
- **comments**: Number of comments
- **views**: Number of views
- **preview_content**: Preview from list page
- **complete_content**: Full post content from individual page
- **content_length**: Length of complete content

## Configuration

Edit `config.py` to customize:
- Discussion categories to scrape
- Selenium settings (headless mode, timeouts)
- Output directory
- User agent string

## Requirements

- Python 3.7+
- Chrome browser (for Selenium)
- Dependencies listed in `requirements.txt`

## Example Usage

```python
# Quick test with 5 posts
python quick_test.py

# Extract specific post content
python extract_post_body.py

# Custom scraping
from enhanced_scraper import EnhancedLeetCodeScraper

scraper = EnhancedLeetCodeScraper()
try:
    df = scraper.run_complete_scrape(max_posts=20)
    print(f"Scraped {len(df)} posts")
    print(f"Average content length: {df['content_length'].mean():.0f} chars")
finally:
    scraper.close()
```

## Notes

- The scraper respects LeetCode's structure and includes delays to avoid overwhelming their servers
- Complete content is extracted from the `'mYe_l TAIHK'` div on individual post pages
- Data is automatically saved to `exported_data/` directory with timestamps
