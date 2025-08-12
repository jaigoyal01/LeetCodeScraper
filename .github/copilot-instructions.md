# Copilot Instructions

<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

This is a Python web scraping project for LeetCode discussions. The project uses:

- **Selenium WebDriver** for handling JavaScript-rendered content
- **BeautifulSoup** for HTML parsing
- **Requests** for HTTP requests
- **Pandas** for data manipulation and export

## Key Components:
- `leetcode_scraper.py`: Main scraper class with methods for different discussion categories
- `config.py`: Configuration settings and URL mappings
- `utils.py`: Utility functions for data processing and export
- `requirements.txt`: Project dependencies

## Scraping Strategy:
- Use Selenium to load JavaScript-rendered pages
- Wait for dynamic content to load before parsing
- Extract discussion titles, authors, dates, categories, and content
- Handle pagination and rate limiting
- Export data to JSON/CSV formats

## Best Practices:
- Respect robots.txt and rate limits
- Use proper error handling and logging
- Implement retry mechanisms for failed requests
- Add delays between requests to avoid being blocked
