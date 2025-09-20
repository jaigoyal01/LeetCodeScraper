"""
Configuration file for LeetCode Discussion Scraper
"""

# Base URLs
BASE_URL = "https://leetcode.com"
DISCUSS_URL = f"{BASE_URL}/discuss/"

def get_topic_url(topic_name):
    """Generate discussion topic URL dynamically"""
    return f"{BASE_URL}/discuss/topic/{topic_name}/"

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
