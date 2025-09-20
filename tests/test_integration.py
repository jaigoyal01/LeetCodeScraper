"""
Integration tests for LeetCode Scraper
Tests the interaction between different components
"""

import pytest
import tempfile
import shutil
import json
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_topic_url, DISCUSS_URL
from utils import save_to_json, save_to_excel
from enhanced_scraper import EnhancedLeetCodeScraper
from scraper_with_filters import filter_posts, convert_stat_to_number


class TestConfigUtilsIntegration:
    """Test integration between config and utils modules"""
    
    def test_topic_url_with_file_saving(self, tmp_path):
        """Test that topic URLs work with file saving"""
        # Generate topic URL
        topic_url = get_topic_url("interview-question")
        
        # Create test data that includes the URL
        test_data = [
            {
                "title": "Test Interview Question",
                "source_url": topic_url,
                "category": "interview-question"
            }
        ]
        
        # Save to both formats
        json_file = tmp_path / "test.json"
        excel_file = tmp_path / "test.xlsx"
        
        save_to_json(test_data, str(json_file))
        save_to_excel(test_data, str(excel_file))
        
        # Verify both files contain the correct URL
        with open(json_file, 'r', encoding='utf-8') as f:
            json_data = json.load(f)
        
        df = pd.read_excel(excel_file)
        
        assert json_data[0]["source_url"] == topic_url
        assert df.iloc[0]["source_url"] == topic_url
        assert "interview-question" in topic_url


class TestScraperFilterIntegration:
    """Test integration between scraper and filtering system"""
    
    @patch('enhanced_scraper.webdriver.Chrome')
    @patch('enhanced_scraper.ChromeDriverManager')
    def test_scraper_output_with_filters(self, mock_driver_manager, mock_chrome):
        """Test that scraper output works with filter functions"""
        # Mock scraper setup
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        mock_driver_manager.return_value.install.return_value = "/path/to/driver"
        
        # Sample data that scraper might return
        scraper_output = [
            {
                "title": "Google Interview - Arrays",
                "author": "interviewer1",
                "votes": "15",
                "comments": "8",
                "views": "1.2K",
                "content": "This is a detailed explanation of array problems."
            },
            {
                "title": "System Design Question",
                "author": "designer1", 
                "votes": "5",
                "comments": "3",
                "views": "500",
                "content": "Basic system design concepts."
            },
            {
                "title": "Beginner Arrays Question",
                "author": "newbie",
                "votes": "1",
                "comments": "0",
                "views": "50",
                "content": "Help with arrays."
            }
        ]
        
        # Test filtering scraper output
        args = Mock()
        args.keywords = "Google,System"
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 3
        args.min_views = 400
        args.min_comments = 0
        args.min_content_length = 20
        args.verbose = False
        
        filtered_result = filter_posts(scraper_output, args)
        
        # Should filter based on criteria
        assert len(filtered_result) == 2
        
        # Verify filtering logic works with scraper data format
        for post in filtered_result:
            votes = convert_stat_to_number(post['votes'])
            views = convert_stat_to_number(post['views'])
            assert votes >= 3
            assert views >= 400
            assert len(post['content']) >= 20


class TestEndToEndWorkflow:
    """Test complete end-to-end workflows"""
    
    def test_complete_scraping_workflow(self, tmp_path):
        """Test complete workflow from config to output files"""
        # 1. Generate topic URL
        topic_url = get_topic_url("system-design")
        
        # 2. Mock scraper data (simulating what scraper would extract)
        mock_posts = [
            {
                "title": "Chat System Design",
                "author": "architect1",
                "timestamp": "2 hours ago",
                "votes": "25",
                "comments": "12",
                "views": "3.5K",
                "url": f"{topic_url}chat-system/",
                "content": "Comprehensive guide to designing a chat system with microservices architecture."
            },
            {
                "title": "Database Scaling Strategies",
                "author": "dbexpert",
                "timestamp": "1 day ago", 
                "votes": "18",
                "comments": "8",
                "views": "2.1K",
                "url": f"{topic_url}database-scaling/",
                "content": "Various approaches to scaling databases including sharding and replication."
            }
        ]
        
        # 3. Apply filters
        args = Mock()
        args.keywords = None
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 10
        args.min_views = 1000
        args.min_comments = 5
        args.min_content_length = 50
        args.verbose = False
        
        filtered_posts = filter_posts(mock_posts, args)
        
        # 4. Save to files
        json_file = tmp_path / "system_design_posts.json"
        excel_file = tmp_path / "system_design_posts.xlsx"
        
        save_to_json(filtered_posts, str(json_file))
        save_to_excel(filtered_posts, str(excel_file))
        
        # 5. Verify complete workflow
        assert len(filtered_posts) == 2
        assert json_file.exists()
        assert excel_file.exists()
        
        # Verify content consistency across formats
        with open(json_file, 'r', encoding='utf-8') as f:
            json_data = json.load(f)
        
        df = pd.read_excel(excel_file)
        
        assert len(json_data) == len(df)
        assert json_data[0]["title"] == df.iloc[0]["title"]
        assert all(topic_url in post["url"] for post in json_data)
    
    def test_filtering_edge_cases_with_real_data(self):
        """Test filtering edge cases with realistic data"""
        # Realistic post data with edge cases
        posts_with_edge_cases = [
            {
                "title": "System Design Interview",
                "author": "Anonymous User",
                "votes": "0",
                "comments": "0", 
                "views": "1",
                "content": ""
            },
            {
                "title": "Google System Design Round",
                "author": "googler123",
                "votes": "24.8K",
                "comments": "156", 
                "views": "125.7K",
                "content": "Detailed breakdown of Google's system design interview process with real examples and preparation tips."
            },
            {
                "title": "Facebook Interview Experience",
                "author": "fbcandidate",
                "votes": "1.2M",
                "comments": "5.5K",
                "views": "2.8M", 
                "content": "My journey through Facebook's technical interview process including system design rounds and coding challenges."
            }
        ]
        
        # Test extreme filtering
        args = Mock()
        args.keywords = "Google,Facebook"
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = "Anonymous User"
        args.min_votes = 1000
        args.min_views = 10000
        args.min_comments = 100
        args.min_content_length = 80
        args.verbose = False
        
        result = filter_posts(posts_with_edge_cases, args)
        
        # Should handle K/M notation correctly
        assert len(result) == 2
        for post in result:
            assert convert_stat_to_number(post['votes']) >= 1000
            assert convert_stat_to_number(post['views']) >= 10000
            assert convert_stat_to_number(post['comments']) >= 100
    
    def test_error_recovery_workflow(self, tmp_path):
        """Test workflow error recovery and graceful degradation"""
        # Test with problematic data
        problematic_posts = [
            {
                "title": None,  # Missing title
                "author": "user1",
                "votes": "invalid",  # Invalid vote count
                "views": "",  # Empty views
                "content": "Valid content here"
            },
            {
                "title": "Valid Post",
                "author": "",  # Empty author
                "votes": "5",
                "views": "100",
                "content": None  # Missing content
            }
        ]
        
        # Filters should handle problematic data gracefully
        args = Mock()
        args.keywords = None
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 0
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = False
        
        # Should not crash on problematic data
        result = filter_posts(problematic_posts, args)
        assert isinstance(result, list)
        
        # Should be able to save even problematic data
        json_file = tmp_path / "problematic.json"
        excel_file = tmp_path / "problematic.xlsx"
        
        try:
            save_to_json(result, str(json_file))
            save_to_excel(result, str(excel_file))
            # If we get here, error handling worked
            assert True
        except Exception as e:
            # Should handle errors gracefully
            pytest.fail(f"Workflow should handle problematic data: {e}")


class TestComponentInteractions:
    """Test interactions between specific components"""
    
    def test_url_generation_with_filtering(self):
        """Test that URL generation works correctly with filtering logic"""
        # Generate different topic URLs
        topics = ["interview-question", "system-design", "career", "compensation"]
        
        for topic in topics:
            url = get_topic_url(topic)
            
            # Create mock post that would come from this URL
            mock_post = {
                "title": f"Test {topic} post",
                "url": f"{url}test-post/",
                "category": topic
            }
            
            # Test that filter logic can work with this data
            args = Mock()
            args.keywords = topic.replace("-", " ")
            args.exclude_keywords = None
            args.author = None
            args.exclude_author = None
            args.min_votes = 0
            args.min_views = 0
            args.min_comments = 0
            args.min_content_length = 0
            args.verbose = False
            
            result = filter_posts([mock_post], args)
            
            # Should find the post when filtering by topic keywords
            assert len(result) == 1
            assert topic in result[0]['url']
    
    def test_stat_conversion_with_real_formats(self):
        """Test statistic conversion with real LeetCode formats"""
        # Real format examples from LeetCode
        real_stat_examples = [
            ("5 votes, 3 comments, 150 views", {"votes": 5, "comments": 3, "views": 150}),
            ("24.8K votes, 156 comments, 125.7K views", {"votes": 24800, "comments": 156, "views": 125700}),
            ("1.2M votes, 5.5K comments, 2.8M views", {"votes": 1200000, "comments": 5500, "views": 2800000}),
        ]
        
        for stat_string, expected in real_stat_examples:
            # Parse the string (this would be done by scraper)
            parts = stat_string.split(", ")
            votes = parts[0].split()[0]
            comments = parts[1].split()[0] 
            views = parts[2].split()[0]
            
            # Convert using our function
            converted_votes = convert_stat_to_number(votes)
            converted_comments = convert_stat_to_number(comments)
            converted_views = convert_stat_to_number(views)
            
            # Verify conversion matches expected
            assert converted_votes == expected["votes"]
            assert converted_comments == expected["comments"]
            assert converted_views == expected["views"]


if __name__ == "__main__":
    pytest.main([__file__])