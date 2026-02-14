"""
Configuration file for LeetCode Discussion Scraper
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Base URLs
BASE_URL = "https://leetcode.com"
DISCUSS_URL = f"{BASE_URL}/discuss/"
GRAPHQL_URL = f"{BASE_URL}/graphql"

def get_topic_url(topic_name):
    """Generate discussion topic URL dynamically"""
    return f"{BASE_URL}/discuss/topic/{topic_name}/"

# Scraping Settings
SELENIUM_SETTINGS = {
    "headless": True,
    "wait_timeout": 20,
    "page_load_delay": 3,
    "request_delay": 1,
    "scroll_pause_time": 2,
    "max_scroll_attempts": 20
}

# GraphQL API Settings
GRAPHQL_SETTINGS = {
    "page_size": 20,
    "rate_limit_delay": 1.5,
    "max_retries": 3
}

# Export Settings
OUTPUT_DIR = "exported_data"

# User Agent for requests
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY", "")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2025-01-01-preview")
