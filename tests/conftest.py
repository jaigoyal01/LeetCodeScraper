"""
Test configuration and fixtures for LeetCode Scraper tests
"""

import pytest
import json
from datetime import datetime
from unittest.mock import Mock, MagicMock
from bs4 import BeautifulSoup

# Mock HTML content for testing
MOCK_POST_LIST_HTML = """
<html>
<body>
    <div class="discussion-container">
        <div class="discuss-item">
            <div class="discuss-title">
                <a href="/discuss/interview/test-post-1/">Test Interview Question 1</a>
            </div>
            <div class="discuss-info">
                <span class="username">testuser1</span>
                <span class="timestamp">2 hours ago</span>
                <span class="stats">5 votes, 3 comments, 150 views</span>
            </div>
        </div>
        <div class="discuss-item">
            <div class="discuss-title">
                <a href="/discuss/system-design/test-post-2/">System Design Question</a>
            </div>
            <div class="discuss-info">
                <span class="username">testuser2</span>
                <span class="timestamp">1 day ago</span>
                <span class="stats">12 votes, 8 comments, 2.5K views</span>
            </div>
        </div>
    </div>
</body>
</html>
"""

MOCK_INDIVIDUAL_POST_HTML = """
<html>
<body>
    <div class="content-area">
        <h1>Test Interview Question 1</h1>
        <div class="author-info">
            <span class="username">testuser1</span>
            <span class="timestamp">Aug 15, 2025</span>
        </div>
        <div class="post-stats">
            <span class="votes">5</span>
            <span class="comments">3</span>
            <span class="views">150</span>
        </div>
        <div class="post-content">
            <p>This is a test interview question about algorithms.</p>
            <p>Can someone help me understand the approach?</p>
        </div>
    </div>
</body>
</html>
"""

# Sample data for testing filters
SAMPLE_POSTS_DATA = [
    {
        "title": "Google Interview Question - Binary Trees",
        "author": "techinterviewer",
        "timestamp": "2 hours ago",
        "votes": "15",
        "comments": "8",
        "views": "1.2K",
        "url": "https://leetcode.com/discuss/interview/test-1/",
        "content": "This is a detailed explanation of binary tree problems commonly asked at Google interviews. The approach involves understanding tree traversal algorithms and their time complexities."
    },
    {
        "title": "System Design - Chat Application",
        "author": "systemdesigner",
        "timestamp": "1 day ago", 
        "votes": "25",
        "comments": "12",
        "views": "3.5K",
        "url": "https://leetcode.com/discuss/system-design/test-2/",
        "content": "A comprehensive guide to designing a chat application like WhatsApp. We'll cover database design, real-time messaging, scalability considerations, and microservices architecture."
    },
    {
        "title": "Beginner Question - Arrays",
        "author": "newbie123",
        "timestamp": "3 days ago",
        "votes": "2",
        "comments": "1", 
        "views": "45",
        "url": "https://leetcode.com/discuss/general/test-3/",
        "content": "I'm new to programming and confused about array manipulation. Can someone explain the basics?"
    },
    {
        "title": "Amazon Compensation Discussion",
        "author": "amazonian",
        "timestamp": "1 week ago",
        "votes": "50",
        "comments": "25",
        "views": "8.2K", 
        "url": "https://leetcode.com/discuss/compensation/test-4/",
        "content": "Let's discuss Amazon's total compensation packages for different levels. This includes base salary, stock options, signing bonuses, and yearly reviews."
    },
    {
        "title": "Low Quality Post",
        "author": "spammer",
        "timestamp": "5 hours ago",
        "votes": "0",
        "comments": "0",
        "views": "5",
        "url": "https://leetcode.com/discuss/general/test-5/",
        "content": "spam"
    }
]

@pytest.fixture
def mock_selenium_driver():
    """Mock Selenium WebDriver for testing"""
    driver = Mock()
    driver.get = Mock()
    driver.find_elements = Mock()
    driver.page_source = MOCK_POST_LIST_HTML
    driver.quit = Mock()
    return driver

@pytest.fixture
def mock_post_list_html():
    """Mock HTML content for post list"""
    return MOCK_POST_LIST_HTML

@pytest.fixture
def mock_individual_post_html():
    """Mock HTML content for individual post"""
    return MOCK_INDIVIDUAL_POST_HTML

@pytest.fixture
def sample_posts_data():
    """Sample posts data for filter testing"""
    return SAMPLE_POSTS_DATA.copy()

@pytest.fixture
def mock_beautiful_soup():
    """Mock BeautifulSoup parser"""
    return BeautifulSoup(MOCK_POST_LIST_HTML, 'html.parser')

@pytest.fixture
def temp_output_dir(tmp_path):
    """Temporary directory for output files"""
    output_dir = tmp_path / "test_output"
    output_dir.mkdir()
    return str(output_dir)

@pytest.fixture
def mock_scraper_args():
    """Mock command line arguments for scraper"""
    args = Mock()
    args.max_posts = 10
    args.category = 'all'
    args.categories = None
    args.keywords = None
    args.exclude_keywords = None
    args.author = None
    args.exclude_author = None
    args.min_votes = 0
    args.min_views = 0
    args.min_comments = 0
    args.max_age_days = None
    args.min_content_length = 0
    args.output_format = 'both'
    args.output_prefix = None
    args.verbose = False
    args.headless = True
    args.scrape_method = 'auto'
    args.use_db = False
    args.db_only = False
    args.force_rescrape = False
    args.incremental = False
    args.tag = False
    args.company = None
    args.ai_extract = False
    args.summarize_company = None
    args.summarize_all = False
    args.ai_model = 'gpt-4o-mini'
    return args


@pytest.fixture
def mock_db_client():
    """Mock database client for testing"""
    client = Mock()
    client.upsert_post = Mock(return_value='new')
    client.batch_upsert_posts = Mock(return_value={'new': 2, 'updated': 0, 'skipped': 1})
    client.get_existing_post_ids = Mock(return_value=set())
    client.is_post_scraped = Mock(return_value=False)
    client.create_scrape_run = Mock(return_value='test-run-id')
    client.complete_scrape_run = Mock()
    client.store_tags = Mock()
    client.store_ai_extraction = Mock()
    return client


@pytest.fixture
def sample_post_with_content():
    """A single post with complete content for AI/tagging tests."""
    return {
        "url": "https://leetcode.com/discuss/post/7577739/tcs-interview-delhi-digital/",
        "title": "Tcs interview delhi digital",
        "author": "Anonymous User",
        "timestamp": "an hour ago",
        "votes": "4",
        "comments": "1",
        "views": "94",
        "preview_content": "TCS interview experience",
        "complete_content": (
            "My interview was on 13 Feb 2026. This opportunity came from CodeVita. "
            "Q1 - Tell me about yourself. "
            "Q2 - Given a string, convert all uppercase to lowercase. "
            "Q3 - Given a string, return all characters with freq > 1. "
            "Then a simple SQL question. Overall easy difficulty."
        ),
        "content_length": 250,
        "source_category": "interview-question",
    }