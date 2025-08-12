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
    "system_design": f"{DISCUSS_URL}system-design/"
}

# Scraping Settings
SELENIUM_SETTINGS = {
    "headless": True,
    "wait_timeout": 20,
    "page_load_delay": 3,
    "request_delay": 1
}

# Export Settings
OUTPUT_DIR = "exported_data"

# User Agent for requests
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
