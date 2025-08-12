# LeetCode Discussion Scraper

A Python web scraper for extracting discussion data from LeetCode's discussion forums. This tool handles JavaScript-rendered content using Selenium WebDriver and can scrape various discussion categories.

## Features

- **JavaScript Handling**: Uses Selenium WebDriver to handle dynamically loaded content
- **Multiple Categories**: Supports scraping from various discussion categories (General, Interview, Career, etc.)
- **Data Export**: Exports data to both JSON and CSV formats
- **Rate Limiting**: Implements delays to avoid being blocked
- **Error Handling**: Robust error handling and retry mechanisms
- **Logging**: Comprehensive logging for monitoring scraping progress
- **Flexible Configuration**: Easy to customize selectors and settings

## Supported Categories

- General Discussion
- Interview Questions
- Career Advice
- Algorithms
- Database
- System Design
- Concurrency
- Language-specific (JavaScript, Python, Java, C++)
- Feedback

## Installation

1. Clone or download this project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from leetcode_scraper import LeetCodeScraper

# Create scraper instance
scraper = LeetCodeScraper(headless=True, output_dir="scraped_data")

# Scrape all categories (1 page each)
scraper.run_scraper()

# Scrape specific categories
scraper.run_scraper(categories=["general", "interview"], max_pages_per_category=2)
```

### Command Line Usage

```bash
# Scrape all categories
python leetcode_scraper.py

# Scrape specific categories
python leetcode_scraper.py --categories general interview --max-pages 2

# Run in non-headless mode (show browser)
python leetcode_scraper.py --categories general --max-pages 1

# Custom output directory
python leetcode_scraper.py --output-dir my_data --categories interview
```

### Command Line Arguments

- `--categories`: Specify which categories to scrape
- `--max-pages`: Maximum pages to scrape per category (default: 1)
- `--headless`: Run browser in headless mode (default: True)
- `--output-dir`: Output directory for scraped data (default: "scraped_data")

## Data Structure

Each scraped discussion contains:

```json
{
    "title": "Discussion title",
    "url": "Full URL to discussion",
    "author": "Username of author",
    "date": "Posted date/time",
    "category": "Discussion category/tags",
    "votes": 5,
    "replies": 12,
    "scraped_category": "general"
}
```

## Output Files

The scraper generates several output files:

- `leetcode_discussions_[category]_[timestamp].json`: Individual category data in JSON
- `leetcode_discussions_[category]_[timestamp].csv`: Individual category data in CSV
- `leetcode_discussions_all_categories_[timestamp].json`: Combined data from all categories
- `leetcode_discussions_all_categories_[timestamp].csv`: Combined data in CSV format
- `scraping_summary_[date].json`: Summary report with statistics

## Configuration

### Customizing Selectors

The CSS selectors used to extract data can be modified in `config.py`:

```python
SELECTORS = {
    "discussion_list": "[data-cy='discussion-item'], .discuss-item",
    "title": ".discuss-title, h3 a",
    "author": ".discuss-author, .username",
    # ... other selectors
}
```

### Rate Limiting

Adjust scraping speed in `config.py`:

```python
DELAY_BETWEEN_REQUESTS = 2  # seconds between requests
MAX_RETRIES = 3  # retry attempts for failed requests
```

### Selenium Settings

Browser and WebDriver settings:

```python
SELENIUM_SETTINGS = {
    "implicit_wait": 10,
    "page_load_timeout": 30,
    "headless": True,
    "window_size": (1920, 1080)
}
```

## Dependencies

- `selenium`: WebDriver for browser automation
- `beautifulsoup4`: HTML parsing
- `requests`: HTTP requests
- `pandas`: Data manipulation and CSV export
- `webdriver-manager`: Automatic ChromeDriver management
- `loguru`: Enhanced logging
- `lxml`: XML/HTML parser (faster than default)

## Important Notes

### Legal and Ethical Considerations

- **Respect robots.txt**: Check LeetCode's robots.txt file
- **Rate Limiting**: The scraper includes delays to avoid overwhelming servers
- **Terms of Service**: Ensure compliance with LeetCode's Terms of Service
- **Personal Use**: Use scraped data responsibly and for personal/research purposes

### Technical Considerations

- **Dynamic Content**: LeetCode uses JavaScript rendering, so traditional HTTP requests won't work
- **Selector Updates**: CSS selectors may change; update `config.py` if scraping fails
- **Rate Limits**: Too aggressive scraping may result in IP blocking
- **Browser Requirements**: Chrome browser must be installed for Selenium

## Troubleshooting

### Common Issues

1. **ChromeDriver Issues**:
   - Ensure Chrome browser is installed
   - webdriver-manager should automatically handle ChromeDriver

2. **No Data Scraped**:
   - Check if CSS selectors in `config.py` are current
   - Verify target URLs are accessible
   - Check logs for specific error messages

3. **Access Blocked**:
   - Reduce scraping speed (increase `DELAY_BETWEEN_REQUESTS`)
   - Use different IP or VPN
   - Check if login is required

4. **JavaScript Errors**:
   - Increase page load timeouts
   - Add more explicit waits
   - Check browser console for errors

### Logging

Logs are saved to `logs/scraper.log` and also displayed in the console. Check logs for detailed error information.

## Contributing

Feel free to submit issues and pull requests. Areas for improvement:

- Better selector auto-detection
- Support for additional forums
- Enhanced data validation
- Parallel scraping capabilities
- GUI interface

## License

This project is for educational and research purposes. Please respect LeetCode's terms of service and use responsibly.
