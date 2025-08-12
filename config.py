"""
Configuration file for LeetCode Discussion Scraper
"""

# Base URLs
BASE_URL = "https://leetcode.com"
DISCUSS_URL = f"{BASE_URL}/discuss/"

# Discussion Categories
DISCUSSION_CATEGORIES = {
    "general": f"{DISCUSS_URL}general-discussion/",
    "interview": f"{DISCUSS_URL}interview-question/", 
    "career": f"{DISCUSS_URL}career/",
    "algorithms": f"{DISCUSS_URL}algorithms/",
    "database": f"{DISCUSS_URL}database/",
    "system_design": f"{DISCUSS_URL}system-design/",
    "concurrency": f"{DISCUSS_URL}concurrency/",
    "javascript": f"{DISCUSS_URL}javascript/",
    "python": f"{DISCUSS_URL}python/",
    "java": f"{DISCUSS_URL}java/",
    "cpp": f"{DISCUSS_URL}cpp/",
    "feedback": f"{DISCUSS_URL}feedback/"
}

# Scraping Settings
SELENIUM_SETTINGS = {
    "implicit_wait": 10,
    "page_load_timeout": 30,
    "script_timeout": 30,
    "headless": True,
    "window_size": (1920, 1080)
}

# Rate limiting
DELAY_BETWEEN_REQUESTS = 2  # seconds
MAX_RETRIES = 3

# Data export settings
OUTPUT_FORMATS = ["json", "csv"]
OUTPUT_DIR = "scraped_data"

# CSS Selectors (these may need to be updated based on current LeetCode structure)
SELECTORS = {
    "discussion_list": "div.flex-none:has(a[href*='/discuss/post/']), .flex-none",
    "title": ".text-sd-foreground.line-clamp-1.whitespace-normal.text-lg.font-semibold, .text-lg.font-semibold, h3, h4",
    "author": ".text-sd-muted-foreground.text-sm:first-child, .text-sm:contains('Anonymous User'), a[href*='/u/'] .text-sm",
    "date": ".dark\\:text-sd-gray-500.text-sd-gray-400.text-sm span, .text-sd-gray-400.text-sm span, [data-state='closed']",
    "category": ".topic-category, .tag, .label",
    "votes": "span:has(+ .svg-inline--fa.fa-up), .vote-count, .votes",
    "replies": "span:has(+ .svg-inline--fa.fa-comment), .reply-count, .comments",
    "content": ".text-sd-muted-foreground.line-clamp-2.whitespace-normal.text-base, .content, .preview",
    "pagination": ".pagination, .page-nav, .next-page"
}

# Headers to avoid detection
REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}
