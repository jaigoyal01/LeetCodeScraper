"""
Unit tests for scraper_with_filters module
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import argparse
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper_with_filters import (
    parse_arguments, convert_stat_to_number, filter_posts, main
)


class TestParseArguments:
    """Test command line argument parsing"""
    
    def test_default_arguments(self):
        """Test default argument values"""
        with patch('sys.argv', ['scraper_with_filters.py']):
            args = parse_arguments()
            
            assert args.max_posts == 10
            assert args.category == 'all'
            assert args.keywords is None
            assert args.exclude_keywords is None
            assert args.author is None
            assert args.exclude_author is None
            assert args.min_votes == 0
            assert args.min_views == 0
            assert args.min_comments == 0
            assert args.max_age_days is None
            assert args.min_content_length == 0
            assert args.output_format == 'both'
            assert args.output_prefix is None
            assert args.verbose is False
            assert args.headless is True
    
    def test_basic_arguments(self):
        """Test basic argument parsing"""
        test_args = [
            'scraper_with_filters.py',
            '--max-posts', '20',
            '--category', 'interview-question',
            '--verbose'
        ]
        
        with patch('sys.argv', test_args):
            args = parse_arguments()
            
            assert args.max_posts == 20
            assert args.category == 'interview-question'
            assert args.verbose is True
    
    def test_filter_arguments(self):
        """Test filter-specific arguments"""
        test_args = [
            'scraper_with_filters.py',
            '--keywords', 'Google,Amazon',
            '--exclude-keywords', 'spam,ads',
            '--author', 'testuser',
            '--min-votes', '5',
            '--min-views', '100',
            '--min-comments', '2'
        ]
        
        with patch('sys.argv', test_args):
            args = parse_arguments()
            
            assert args.keywords == 'Google,Amazon'
            assert args.exclude_keywords == 'spam,ads'
            assert args.author == 'testuser'
            assert args.min_votes == 5
            assert args.min_views == 100
            assert args.min_comments == 2
    
    def test_output_arguments(self):
        """Test output-related arguments"""
        test_args = [
            'scraper_with_filters.py',
            '--output-format', 'json',
            '--output-prefix', 'custom_posts'
        ]
        
        with patch('sys.argv', test_args):
            args = parse_arguments()
            
            assert args.output_format == 'json'
            assert args.output_prefix == 'custom_posts'


class TestConvertStatToNumber:
    """Test statistic string to number conversion"""
    
    def test_convert_plain_numbers(self):
        """Test converting plain number strings"""
        assert convert_stat_to_number("123") == 123
        assert convert_stat_to_number("0") == 0
        assert convert_stat_to_number("999") == 999
    
    def test_convert_k_notation(self):
        """Test converting K notation"""
        assert convert_stat_to_number("1K") == 1000
        assert convert_stat_to_number("1.5K") == 1500
        assert convert_stat_to_number("24.8K") == 24800
        assert convert_stat_to_number("100K") == 100000
    
    def test_convert_m_notation(self):
        """Test converting M notation"""
        assert convert_stat_to_number("1M") == 1000000
        assert convert_stat_to_number("1.5M") == 1500000
        assert convert_stat_to_number("2.5M") == 2500000
    
    def test_convert_b_notation(self):
        """Test converting B notation"""
        assert convert_stat_to_number("1B") == 1000000000
        assert convert_stat_to_number("1.5B") == 1500000000
    
    def test_convert_case_insensitive(self):
        """Test case insensitive conversion"""
        assert convert_stat_to_number("1k") == 1000
        assert convert_stat_to_number("1m") == 1000000
        assert convert_stat_to_number("1b") == 1000000000
    
    def test_convert_with_whitespace(self):
        """Test conversion with whitespace"""
        assert convert_stat_to_number("  1.5K  ") == 1500
        assert convert_stat_to_number(" 123 ") == 123
    
    def test_convert_invalid_input(self):
        """Test conversion with invalid input"""
        assert convert_stat_to_number("invalid") == 0
        assert convert_stat_to_number("") == 0
        assert convert_stat_to_number(None) == 0
    
    def test_convert_numeric_input(self):
        """Test conversion with already numeric input"""
        assert convert_stat_to_number(123) == 123
        assert convert_stat_to_number(1500.5) == 1500.5


class TestFilterPosts:
    """Test post filtering functionality"""
    
    def setup_method(self):
        """Setup sample data for filtering tests"""
        self.sample_posts = [
            {
                "title": "Google Interview Question - Binary Trees",
                "author": "techinterviewer",
                "timestamp": "2 hours ago",
                "votes": "15",
                "comments": "8", 
                "views": "1.2K",
                "url": "https://leetcode.com/discuss/interview/test-1/",
                "content": "This is a detailed explanation of binary tree problems."
            },
            {
                "title": "System Design - Chat Application",
                "author": "systemdesigner",
                "timestamp": "1 day ago",
                "votes": "25",
                "comments": "12",
                "views": "3.5K",
                "url": "https://leetcode.com/discuss/system-design/test-2/",
                "content": "A comprehensive guide to designing a chat application."
            },
            {
                "title": "Beginner Question - Arrays",
                "author": "newbie123", 
                "timestamp": "3 days ago",
                "votes": "2",
                "comments": "1",
                "views": "45",
                "url": "https://leetcode.com/discuss/general/test-3/",
                "content": "I'm new to programming."
            }
        ]
    
    def test_filter_no_filters(self):
        """Test filtering with no filters applied"""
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
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 3
        assert result == self.sample_posts
    
    def test_filter_by_keywords(self):
        """Test filtering by keywords"""
        args = Mock()
        args.keywords = "Google,System"
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 0
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 2
        assert "Google" in result[0]['title'] or "System" in result[0]['title']
        assert "Google" in result[1]['title'] or "System" in result[1]['title']
    
    def test_filter_exclude_keywords(self):
        """Test filtering by exclude keywords"""
        args = Mock()
        args.keywords = None
        args.exclude_keywords = "Beginner"
        args.author = None
        args.exclude_author = None
        args.min_votes = 0
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 2
        assert all("Beginner" not in post['title'] for post in result)
    
    def test_filter_by_author(self):
        """Test filtering by author"""
        args = Mock()
        args.keywords = None
        args.exclude_keywords = None
        args.author = "techinterviewer"
        args.exclude_author = None
        args.min_votes = 0
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 1
        assert result[0]['author'] == "techinterviewer"
    
    def test_filter_exclude_author(self):
        """Test filtering by exclude author"""
        args = Mock()
        args.keywords = None
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = "newbie123"
        args.min_votes = 0
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 2
        assert all(post['author'] != "newbie123" for post in result)
    
    def test_filter_min_votes(self):
        """Test filtering by minimum votes"""
        args = Mock()
        args.keywords = None
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 10
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 2
        # Posts with 15 and 25 votes should pass
        assert all(convert_stat_to_number(post['votes']) >= 10 for post in result)
    
    def test_filter_min_views(self):
        """Test filtering by minimum views"""
        args = Mock()
        args.keywords = None
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 0
        args.min_views = 1000
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 2
        # Posts with 1.2K and 3.5K views should pass
        assert all(convert_stat_to_number(post['views']) >= 1000 for post in result)
    
    def test_filter_min_content_length(self):
        """Test filtering by minimum content length"""
        args = Mock()
        args.keywords = None
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 0
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 30
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        assert len(result) == 2
        # Posts with longer content should pass
        assert all(len(post['content']) >= 30 for post in result)
    
    def test_filter_combined_filters(self):
        """Test combining multiple filters"""
        args = Mock()
        args.keywords = "Google,System"
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 10
        args.min_views = 0
        args.min_comments = 5
        args.min_content_length = 0
        args.verbose = False
        
        result = filter_posts(self.sample_posts, args)
        
        # Should find posts matching keywords AND min votes AND min comments
        assert len(result) == 2
        for post in result:
            title_matches = any(keyword.lower() in post['title'].lower() 
                              for keyword in ['google', 'system'])
            assert title_matches
            assert convert_stat_to_number(post['votes']) >= 10
            assert convert_stat_to_number(post['comments']) >= 5
    
    def test_filter_empty_input(self):
        """Test filtering with empty input"""
        args = Mock()
        args.verbose = False
        
        result = filter_posts([], args)
        assert result == []
        
        result = filter_posts(None, args)
        assert result == []
    
    def test_filter_verbose_output(self, capsys):
        """Test verbose output during filtering"""
        args = Mock()
        args.keywords = "Google"
        args.exclude_keywords = None
        args.author = None
        args.exclude_author = None
        args.min_votes = 0
        args.min_views = 0
        args.min_comments = 0
        args.min_content_length = 0
        args.verbose = True
        
        result = filter_posts(self.sample_posts, args)
        
        # Should print verbose messages
        captured = capsys.readouterr()
        assert "Applying filters" in captured.out
        assert "Passed filters" in captured.out or "Filtered out" in captured.out


class TestMainFunction:
    """Test the main function orchestration"""
    
    @patch('scraper_with_filters.EnhancedLeetCodeScraper')
    @patch('scraper_with_filters.save_to_json')
    @patch('scraper_with_filters.save_to_excel')
    def test_main_basic_execution(self, mock_save_excel, mock_save_json, mock_scraper_class):
        """Test basic main function execution"""
        # Mock arguments
        with patch('scraper_with_filters.parse_arguments') as mock_parse:
            mock_args = Mock()
            mock_args.max_posts = 5
            mock_args.category = 'all'
            mock_args.output_format = 'both'
            mock_args.output_prefix = None
            mock_args.verbose = False
            mock_parse.return_value = mock_args
            
            # Mock scraper
            mock_scraper = Mock()
            mock_scraper_class.return_value = mock_scraper
            mock_scraper.extract_post_list.return_value = [
                {"title": "Test Post", "content": "Test content"}
            ]
            
            with patch('scraper_with_filters.filter_posts') as mock_filter:
                mock_filter.return_value = [{"title": "Test Post", "content": "Test content"}]
                
                # This would test the full main() execution
                # Implementation depends on actual main() structure
                pass
    
    @patch('sys.argv', ['scraper_with_filters.py', '--help'])
    def test_main_help_output(self):
        """Test help output"""
        with pytest.raises(SystemExit):
            # Help should trigger SystemExit
            parse_arguments()


if __name__ == "__main__":
    pytest.main([__file__])