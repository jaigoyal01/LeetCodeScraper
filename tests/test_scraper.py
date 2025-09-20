"""
Unit tests for enhanced_scraper module
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from bs4 import BeautifulSoup
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from enhanced_scraper import EnhancedLeetCodeScraper


class TestEnhancedLeetCodeScraper:
    """Test the main scraper class"""
    
    @patch('enhanced_scraper.webdriver.Chrome')
    @patch('enhanced_scraper.ChromeDriverManager')
    def test_scraper_initialization(self, mock_driver_manager, mock_chrome):
        """Test scraper initialization"""
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        mock_driver_manager.return_value.install.return_value = "/path/to/driver"
        
        scraper = EnhancedLeetCodeScraper()
        
        assert scraper.driver == mock_driver
        assert scraper.base_url == "https://leetcode.com/discuss/"
    
    @patch('enhanced_scraper.webdriver.Chrome')
    @patch('enhanced_scraper.ChromeDriverManager')
    def test_scraper_initialization_with_custom_url(self, mock_driver_manager, mock_chrome):
        """Test scraper initialization with custom base URL"""
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        mock_driver_manager.return_value.install.return_value = "/path/to/driver"
        
        custom_url = "https://leetcode.com/discuss/topic/interview-question/"
        scraper = EnhancedLeetCodeScraper(base_url=custom_url)
        
        assert scraper.base_url == custom_url
    
    @patch('enhanced_scraper.webdriver.Chrome')
    @patch('enhanced_scraper.ChromeDriverManager')
    def test_scraper_close(self, mock_driver_manager, mock_chrome):
        """Test scraper cleanup"""
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        mock_driver_manager.return_value.install.return_value = "/path/to/driver"
        
        scraper = EnhancedLeetCodeScraper()
        scraper.close()
        
        mock_driver.quit.assert_called_once()


class TestPostListExtraction:
    """Test post list extraction functionality"""
    
    def setup_method(self):
        """Setup mock scraper for each test"""
        with patch('enhanced_scraper.webdriver.Chrome'), \
             patch('enhanced_scraper.ChromeDriverManager'):
            self.scraper = EnhancedLeetCodeScraper()
            self.scraper.driver = Mock()
    
    def test_extract_post_list_basic(self):
        """Test basic post list extraction"""
        # Mock HTML with post elements
        mock_html = """
        <html>
        <body>
            <div class="discuss-item">
                <div class="discuss-title">
                    <a href="/discuss/interview/test-post/">Test Post Title</a>
                </div>
                <div class="discuss-info">
                    <span class="username">testuser</span>
                    <span class="timestamp">2 hours ago</span>
                </div>
                <div class="post-stats">
                    <span>5 votes, 3 comments, 150 views</span>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Mock selenium behavior
        self.scraper.driver.page_source = mock_html
        self.scraper.driver.find_elements.return_value = [Mock()]
        
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'), \
             patch('time.sleep'):
            
            # Mock BeautifulSoup parsing
            with patch('enhanced_scraper.BeautifulSoup') as mock_bs:
                mock_soup = Mock()
                mock_bs.return_value = mock_soup
                
                # Mock post elements
                mock_post = Mock()
                mock_title_elem = Mock()
                mock_title_elem.get_text.return_value = "Test Post Title"
                mock_title_elem.get.return_value = "/discuss/interview/test-post/"
                
                mock_post.select_one.side_effect = lambda selector: {
                    'a[href*="/discuss/"]': mock_title_elem,
                    '.username': Mock(get_text=lambda: "testuser"),
                    '.timestamp': Mock(get_text=lambda: "2 hours ago")
                }.get(selector)
                
                mock_soup.select.return_value = [mock_post]
                
                result = self.scraper.extract_post_list(max_posts=1)
                
                assert len(result) == 1
                assert result[0]['title'] == "Test Post Title"
                assert result[0]['author'] == "testuser"
    
    def test_extract_post_list_empty_result(self):
        """Test handling of empty post list"""
        mock_html = "<html><body></body></html>"
        
        self.scraper.driver.page_source = mock_html
        self.scraper.driver.find_elements.return_value = []
        
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'), \
             patch('time.sleep'), \
             patch('enhanced_scraper.BeautifulSoup') as mock_bs:
            
            mock_soup = Mock()
            mock_soup.select.return_value = []
            mock_bs.return_value = mock_soup
            
            result = self.scraper.extract_post_list(max_posts=10)
            
            assert result == []
    
    def test_extract_post_list_max_posts_limit(self):
        """Test that max_posts limit is respected"""
        # Create mock HTML with multiple posts
        mock_posts = []
        for i in range(5):
            mock_post = Mock()
            mock_title_elem = Mock()
            mock_title_elem.get_text.return_value = f"Test Post {i+1}"
            mock_title_elem.get.return_value = f"/discuss/test/post-{i+1}/"
            
            mock_post.select_one.side_effect = lambda selector, idx=i: {
                'a[href*="/discuss/"]': mock_title_elem,
                '.username': Mock(get_text=lambda: f"user{idx+1}"),
                '.timestamp': Mock(get_text=lambda: "1 hour ago")
            }.get(selector)
            
            mock_posts.append(mock_post)
        
        self.scraper.driver.page_source = "<html></html>"
        self.scraper.driver.find_elements.return_value = [Mock()]
        
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'), \
             patch('time.sleep'), \
             patch('enhanced_scraper.BeautifulSoup') as mock_bs:
            
            mock_soup = Mock()
            mock_soup.select.return_value = mock_posts
            mock_bs.return_value = mock_soup
            
            # Request only 3 posts out of 5 available
            result = self.scraper.extract_post_list(max_posts=3)
            
            assert len(result) == 3


class TestStatsParsing:
    """Test statistics parsing functionality"""
    
    def setup_method(self):
        """Setup for stats parsing tests"""
        with patch('enhanced_scraper.webdriver.Chrome'), \
             patch('enhanced_scraper.ChromeDriverManager'):
            self.scraper = EnhancedLeetCodeScraper()
    
    def test_parse_stats_basic_format(self):
        """Test parsing basic stats format"""
        # This would test the internal stats parsing logic
        # We need to access the method that parses "5 votes, 3 comments, 150 views"
        pass  # Implementation depends on actual method structure
    
    def test_parse_stats_k_format(self):
        """Test parsing stats with K notation"""
        # Test parsing "5 votes, 3 comments, 1.2K views"
        pass
    
    def test_parse_stats_m_format(self):
        """Test parsing stats with M notation"""
        # Test parsing "5 votes, 3 comments, 2.5M views"
        pass


class TestErrorHandling:
    """Test error handling in scraper"""
    
    def setup_method(self):
        """Setup for error handling tests"""
        with patch('enhanced_scraper.webdriver.Chrome'), \
             patch('enhanced_scraper.ChromeDriverManager'):
            self.scraper = EnhancedLeetCodeScraper()
            self.scraper.driver = Mock()
    
    def test_handle_selenium_timeout(self):
        """Test handling of Selenium timeouts"""
        from selenium.common.exceptions import TimeoutException
        
        self.scraper.driver.get.side_effect = TimeoutException("Timeout")
        
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'):
            
            result = self.scraper.extract_post_list(max_posts=1)
            
            # Should handle gracefully and return empty list
            assert result == []
    
    def test_handle_element_not_found(self):
        """Test handling when elements are not found"""
        self.scraper.driver.page_source = "<html><body></body></html>"
        self.scraper.driver.find_elements.return_value = []
        
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'), \
             patch('time.sleep'), \
             patch('enhanced_scraper.BeautifulSoup') as mock_bs:
            
            mock_soup = Mock()
            mock_soup.select.return_value = []
            mock_bs.return_value = mock_soup
            
            result = self.scraper.extract_post_list(max_posts=1)
            
            assert result == []
    
    def test_handle_malformed_html(self):
        """Test handling of malformed HTML"""
        malformed_html = "<html><body><div><span>unclosed tags"
        
        self.scraper.driver.page_source = malformed_html
        self.scraper.driver.find_elements.return_value = [Mock()]
        
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'), \
             patch('time.sleep'):
            
            # BeautifulSoup should handle malformed HTML gracefully
            result = self.scraper.extract_post_list(max_posts=1)
            
            # Should not crash, might return empty list
            assert isinstance(result, list)


class TestUrlHandling:
    """Test URL handling and navigation"""
    
    def setup_method(self):
        """Setup for URL handling tests"""
        with patch('enhanced_scraper.webdriver.Chrome'), \
             patch('enhanced_scraper.ChromeDriverManager'):
            self.scraper = EnhancedLeetCodeScraper()
            self.scraper.driver = Mock()
    
    def test_navigate_to_base_url(self):
        """Test navigation to base URL"""
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'), \
             patch('time.sleep'), \
             patch('enhanced_scraper.BeautifulSoup'):
            
            self.scraper.extract_post_list(max_posts=1)
            
            # Should navigate to the base URL
            self.scraper.driver.get.assert_called_with(self.scraper.base_url)
    
    def test_handle_relative_urls(self):
        """Test handling of relative URLs in post links"""
        mock_html = """
        <html>
        <body>
            <div class="discuss-item">
                <div class="discuss-title">
                    <a href="/discuss/interview/test-post/">Test Post</a>
                </div>
            </div>
        </body>
        </html>
        """
        
        self.scraper.driver.page_source = mock_html
        self.scraper.driver.find_elements.return_value = [Mock()]
        
        with patch('enhanced_scraper.WebDriverWait'), \
             patch('enhanced_scraper.EC'), \
             patch('time.sleep'), \
             patch('enhanced_scraper.BeautifulSoup') as mock_bs:
            
            mock_soup = Mock()
            mock_post = Mock()
            mock_title_elem = Mock()
            mock_title_elem.get_text.return_value = "Test Post"
            mock_title_elem.get.return_value = "/discuss/interview/test-post/"
            
            mock_post.select_one.side_effect = lambda selector: {
                'a[href*="/discuss/"]': mock_title_elem,
                '.username': Mock(get_text=lambda: "testuser"),
                '.timestamp': Mock(get_text=lambda: "1 hour ago")
            }.get(selector)
            
            mock_soup.select.return_value = [mock_post]
            mock_bs.return_value = mock_soup
            
            result = self.scraper.extract_post_list(max_posts=1)
            
            # Should convert relative URL to absolute
            assert result[0]['url'].startswith('https://leetcode.com')


if __name__ == "__main__":
    pytest.main([__file__])