"""
Unit tests for config module
"""

import pytest
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import BASE_URL, DISCUSS_URL, get_topic_url, SELENIUM_SETTINGS, OUTPUT_DIR, USER_AGENT


class TestConfigConstants:
    """Test configuration constants"""
    
    def test_base_url_format(self):
        """Test that BASE_URL has correct format"""
        assert BASE_URL == "https://leetcode.com"
        assert BASE_URL.startswith("https://")
        assert "leetcode.com" in BASE_URL
    
    def test_discuss_url_format(self):
        """Test that DISCUSS_URL is correctly derived from BASE_URL"""
        assert DISCUSS_URL == f"{BASE_URL}/discuss/"
        assert DISCUSS_URL.endswith("/discuss/")
        assert DISCUSS_URL.startswith("https://")
    
    def test_selenium_settings_structure(self):
        """Test that SELENIUM_SETTINGS has required keys"""
        required_keys = ["headless", "wait_timeout", "page_load_delay", "request_delay"]
        
        for key in required_keys:
            assert key in SELENIUM_SETTINGS, f"Missing required key: {key}"
        
        # Test data types
        assert isinstance(SELENIUM_SETTINGS["headless"], bool)
        assert isinstance(SELENIUM_SETTINGS["wait_timeout"], (int, float))
        assert isinstance(SELENIUM_SETTINGS["page_load_delay"], (int, float))
        assert isinstance(SELENIUM_SETTINGS["request_delay"], (int, float))
        
        # Test reasonable values
        assert SELENIUM_SETTINGS["wait_timeout"] > 0
        assert SELENIUM_SETTINGS["page_load_delay"] >= 0
        assert SELENIUM_SETTINGS["request_delay"] >= 0
    
    def test_output_dir_format(self):
        """Test output directory setting"""
        assert isinstance(OUTPUT_DIR, str)
        assert len(OUTPUT_DIR) > 0
        assert OUTPUT_DIR == "exported_data"
    
    def test_user_agent_format(self):
        """Test user agent string"""
        assert isinstance(USER_AGENT, str)
        assert len(USER_AGENT) > 0
        assert "Mozilla" in USER_AGENT
        assert "Chrome" in USER_AGENT


class TestGetTopicUrl:
    """Test the get_topic_url function"""
    
    def test_basic_topic_url_generation(self):
        """Test basic topic URL generation"""
        topic = "interview-question"
        expected = f"{BASE_URL}/discuss/topic/{topic}/"
        result = get_topic_url(topic)
        
        assert result == expected
        assert result == "https://leetcode.com/discuss/topic/interview-question/"
    
    def test_various_topic_names(self):
        """Test URL generation with various topic names"""
        test_cases = [
            ("system-design", "https://leetcode.com/discuss/topic/system-design/"),
            ("career", "https://leetcode.com/discuss/topic/career/"),
            ("compensation", "https://leetcode.com/discuss/topic/compensation/"),
            ("algorithms", "https://leetcode.com/discuss/topic/algorithms/"),
            ("database", "https://leetcode.com/discuss/topic/database/"),
            ("general-discussion", "https://leetcode.com/discuss/topic/general-discussion/"),
        ]
        
        for topic, expected_url in test_cases:
            result = get_topic_url(topic)
            assert result == expected_url, f"Failed for topic: {topic}"
    
    def test_topic_with_special_characters(self):
        """Test topic names with special characters"""
        # Test with underscores, numbers, etc.
        test_cases = [
            ("test_topic", "https://leetcode.com/discuss/topic/test_topic/"),
            ("topic123", "https://leetcode.com/discuss/topic/topic123/"),
            ("my-custom-topic", "https://leetcode.com/discuss/topic/my-custom-topic/"),
        ]
        
        for topic, expected_url in test_cases:
            result = get_topic_url(topic)
            assert result == expected_url, f"Failed for topic: {topic}"
    
    def test_empty_topic_name(self):
        """Test behavior with empty topic name"""
        result = get_topic_url("")
        expected = f"{BASE_URL}/discuss/topic//"
        assert result == expected
    
    def test_topic_url_format_consistency(self):
        """Test that all generated URLs follow consistent format"""
        topics = ["test1", "test2", "test3"]
        
        for topic in topics:
            url = get_topic_url(topic)
            
            # All URLs should start with BASE_URL
            assert url.startswith(BASE_URL)
            
            # All URLs should contain /discuss/topic/
            assert "/discuss/topic/" in url
            
            # All URLs should end with /
            assert url.endswith("/")
            
            # Topic should be in the URL
            assert topic in url
    
    def test_topic_url_structure(self):
        """Test the exact structure of generated URLs"""
        topic = "test-topic"
        url = get_topic_url(topic)
        
        # Parse the URL structure
        expected_parts = [
            "https://leetcode.com",
            "/discuss",
            "/topic",
            f"/{topic}",
            "/"
        ]
        
        for part in expected_parts:
            assert part in url, f"Missing URL part: {part}"


class TestConfigIntegration:
    """Test integration between config components"""
    
    def test_discuss_url_and_topic_url_consistency(self):
        """Test that DISCUSS_URL and get_topic_url are consistent"""
        # DISCUSS_URL should be the base for topic URLs
        topic = "test"
        topic_url = get_topic_url(topic)
        
        # Topic URL should start with the same base as DISCUSS_URL
        base_part = DISCUSS_URL.replace("/discuss/", "")
        assert topic_url.startswith(base_part)
    
    def test_all_urls_use_https(self):
        """Test that all generated URLs use HTTPS"""
        assert BASE_URL.startswith("https://")
        assert DISCUSS_URL.startswith("https://")
        
        # Test some topic URLs
        topics = ["test1", "test2", "test3"]
        for topic in topics:
            url = get_topic_url(topic)
            assert url.startswith("https://"), f"URL not HTTPS: {url}"
    
    def test_configuration_completeness(self):
        """Test that all required configuration is present"""
        # Test that we have all the basic configuration
        configs_to_check = [
            BASE_URL, DISCUSS_URL, SELENIUM_SETTINGS, 
            OUTPUT_DIR, USER_AGENT
        ]
        
        for config in configs_to_check:
            assert config is not None, "Configuration value is None"
            
        # Test that get_topic_url function exists and is callable
        assert callable(get_topic_url), "get_topic_url should be callable"


if __name__ == "__main__":
    pytest.main([__file__])