"""
Unit tests for utils module
"""

import pytest
import json
import os
import pandas as pd
import tempfile
import shutil
from unittest.mock import patch, mock_open
import sys

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import (
    setup_output_directory, save_to_json, save_to_excel, 
    generate_filename, clean_text, format_timestamp
)


class TestSetupOutputDirectory:
    """Test output directory setup function"""
    
    def test_setup_existing_directory(self, tmp_path):
        """Test setup when directory already exists"""
        test_dir = tmp_path / "existing_dir"
        test_dir.mkdir()
        
        # Should not raise an error
        setup_output_directory(str(test_dir))
        assert test_dir.exists()
        assert test_dir.is_dir()
    
    def test_setup_new_directory(self, tmp_path):
        """Test setup when directory doesn't exist"""
        test_dir = tmp_path / "new_dir"
        assert not test_dir.exists()
        
        setup_output_directory(str(test_dir))
        assert test_dir.exists()
        assert test_dir.is_dir()
    
    def test_setup_nested_directory(self, tmp_path):
        """Test setup of nested directory structure"""
        test_dir = tmp_path / "level1" / "level2" / "level3"
        assert not test_dir.exists()
        
        setup_output_directory(str(test_dir))
        assert test_dir.exists()
        assert test_dir.is_dir()


class TestSaveToJson:
    """Test JSON saving functionality"""
    
    def test_save_simple_data(self, tmp_path):
        """Test saving simple data to JSON"""
        test_file = tmp_path / "test.json"
        test_data = [{"title": "Test Post", "author": "TestUser"}]
        
        save_to_json(test_data, str(test_file))
        
        assert test_file.exists()
        
        # Verify content
        with open(test_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data == test_data
    
    def test_save_complex_data(self, tmp_path):
        """Test saving complex data structures"""
        test_file = tmp_path / "complex.json"
        test_data = [
            {
                "title": "Complex Post",
                "stats": {"votes": 10, "views": "1.5K"},
                "tags": ["python", "algorithms"],
                "metadata": {"timestamp": "2025-01-01", "verified": True}
            }
        ]
        
        save_to_json(test_data, str(test_file))
        
        with open(test_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data == test_data
    
    def test_save_empty_data(self, tmp_path):
        """Test saving empty data"""
        test_file = tmp_path / "empty.json"
        test_data = []
        
        save_to_json(test_data, str(test_file))
        
        with open(test_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data == []
    
    def test_save_unicode_data(self, tmp_path):
        """Test saving data with unicode characters"""
        test_file = tmp_path / "unicode.json"
        test_data = [{"title": "Test with émojis 🚀 and ünïcödé"}]
        
        save_to_json(test_data, str(test_file))
        
        with open(test_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data == test_data


class TestSaveToExcel:
    """Test Excel saving functionality"""
    
    def test_save_simple_data(self, tmp_path):
        """Test saving simple data to Excel"""
        test_file = tmp_path / "test.xlsx"
        test_data = [
            {"title": "Post 1", "author": "User1", "votes": 5},
            {"title": "Post 2", "author": "User2", "votes": 10}
        ]
        
        save_to_excel(test_data, str(test_file))
        
        assert test_file.exists()
        
        # Verify content
        df = pd.read_excel(test_file)
        assert len(df) == 2
        assert list(df.columns) == ["title", "author", "votes"]
        assert df.iloc[0]["title"] == "Post 1"
    
    def test_save_empty_data(self, tmp_path):
        """Test saving empty data to Excel"""
        test_file = tmp_path / "empty.xlsx"
        test_data = []
        
        save_to_excel(test_data, str(test_file))
        
        assert test_file.exists()
        
        # Should create an empty DataFrame
        df = pd.read_excel(test_file)
        assert len(df) == 0
    
    def test_save_mixed_data_types(self, tmp_path):
        """Test saving data with mixed types"""
        test_file = tmp_path / "mixed.xlsx"
        test_data = [
            {
                "title": "Test Post",
                "votes": 15,
                "timestamp": "2025-01-01",
                "verified": True,
                "score": 95.5
            }
        ]
        
        save_to_excel(test_data, str(test_file))
        
        df = pd.read_excel(test_file)
        assert len(df) == 1
        assert df.iloc[0]["votes"] == 15
        assert df.iloc[0]["verified"] == True


class TestGenerateFilename:
    """Test filename generation"""
    
    @patch('utils.datetime')
    def test_generate_basic_filename(self, mock_datetime):
        """Test basic filename generation"""
        mock_datetime.now.return_value.strftime.return_value = "20250101_120000"
        
        result = generate_filename("posts", "json")
        expected = "posts_20250101_120000.json"
        
        assert result == expected
    
    @patch('utils.datetime')
    def test_generate_filename_with_prefix(self, mock_datetime):
        """Test filename generation with custom prefix"""
        mock_datetime.now.return_value.strftime.return_value = "20250101_120000"
        
        result = generate_filename("custom_posts", "xlsx")
        expected = "custom_posts_20250101_120000.xlsx"
        
        assert result == expected
    
    def test_generate_filename_different_extensions(self):
        """Test filename generation with different extensions"""
        extensions = ["json", "xlsx", "csv", "txt"]
        
        for ext in extensions:
            result = generate_filename("test", ext)
            assert result.endswith(f".{ext}")
            assert "test_" in result


class TestCleanText:
    """Test text cleaning functionality"""
    
    def test_clean_basic_text(self):
        """Test cleaning basic text"""
        text = "  Hello World  "
        result = clean_text(text)
        assert result == "Hello World"
    
    def test_clean_text_with_newlines(self):
        """Test cleaning text with newlines"""
        text = "Line 1\n\nLine 2\n  Line 3  "
        result = clean_text(text)
        assert result == "Line 1 Line 2 Line 3"
    
    def test_clean_text_with_tabs(self):
        """Test cleaning text with tabs"""
        text = "Text\twith\ttabs"
        result = clean_text(text)
        assert result == "Text with tabs"
    
    def test_clean_empty_text(self):
        """Test cleaning empty text"""
        assert clean_text("") == ""
        assert clean_text("   ") == ""
        assert clean_text("\n\n") == ""
    
    def test_clean_text_with_multiple_spaces(self):
        """Test cleaning text with multiple spaces"""
        text = "Word1    Word2     Word3"
        result = clean_text(text)
        assert result == "Word1 Word2 Word3"
    
    def test_clean_none_input(self):
        """Test cleaning None input"""
        result = clean_text(None)
        assert result == ""


class TestFormatTimestamp:
    """Test timestamp formatting"""
    
    def test_format_relative_timestamps(self):
        """Test formatting relative timestamps"""
        test_cases = [
            ("2 hours ago", "2 hours ago"),
            ("1 day ago", "1 day ago"), 
            ("3 days ago", "3 days ago"),
            ("1 week ago", "1 week ago")
        ]
        
        for input_ts, expected in test_cases:
            result = format_timestamp(input_ts)
            assert result == expected
    
    def test_format_absolute_timestamps(self):
        """Test formatting absolute timestamps"""
        test_cases = [
            ("Sep 20, 2025", "Sep 20, 2025"),
            ("Aug 15, 2024", "Aug 15, 2024"),
            ("Jan 01, 2025", "Jan 01, 2025")
        ]
        
        for input_ts, expected in test_cases:
            result = format_timestamp(input_ts)
            assert result == expected
    
    def test_format_empty_timestamp(self):
        """Test formatting empty timestamp"""
        assert format_timestamp("") == ""
        assert format_timestamp(None) == ""
        assert format_timestamp("   ") == ""
    
    def test_format_malformed_timestamp(self):
        """Test formatting malformed timestamp"""
        # Should return original string if can't parse
        malformed = "invalid timestamp"
        result = format_timestamp(malformed)
        assert result == malformed


class TestUtilsIntegration:
    """Test integration between utility functions"""
    
    def test_full_save_workflow(self, tmp_path):
        """Test complete save workflow"""
        # Setup directory
        output_dir = tmp_path / "output"
        setup_output_directory(str(output_dir))
        
        # Prepare data
        test_data = [
            {
                "title": clean_text("  Test Post Title  "),
                "timestamp": format_timestamp("2 hours ago"),
                "content": clean_text("Test content\nwith newlines")
            }
        ]
        
        # Generate filenames and save
        json_filename = generate_filename("test_posts", "json")
        excel_filename = generate_filename("test_posts", "xlsx")
        
        json_path = output_dir / json_filename
        excel_path = output_dir / excel_filename
        
        save_to_json(test_data, str(json_path))
        save_to_excel(test_data, str(excel_path))
        
        # Verify both files exist
        assert json_path.exists()
        assert excel_path.exists()
        
        # Verify content consistency
        with open(json_path, 'r', encoding='utf-8') as f:
            json_data = json.load(f)
        
        df = pd.read_excel(excel_path)
        
        assert json_data[0]["title"] == "Test Post Title"
        assert df.iloc[0]["title"] == "Test Post Title"


if __name__ == "__main__":
    pytest.main([__file__])