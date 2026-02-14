"""Tests for AI extractor."""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock


class TestAIExtractor:
    """Tests for Azure OpenAI-powered structured extraction."""

    @pytest.fixture
    def mock_openai_response(self):
        """Mock successful OpenAI response."""
        structured = {
            "company": "TCS",
            "role": "Software Engineer",
            "level": "new_grad",
            "location": "Delhi",
            "interview_date": "Feb 13, 2026",
            "round_types": ["technical"],
            "topics_asked": ["strings", "sql"],
            "difficulty": "Easy",
            "outcome": "Pending",
            "key_questions": [
                "Convert uppercase to lowercase in a string",
                "Return characters with frequency > 1",
                "Simple SQL query"
            ],
            "tips": ["Emphasize DSA in self-introduction"],
            "summary": "TCS interview in Delhi with basic coding and SQL questions. Easy difficulty.",
            "is_interview_experience": True
        }

        mock_choice = Mock()
        mock_choice.message.content = json.dumps(structured)
        mock_usage = Mock()
        mock_usage.total_tokens = 500

        mock_response = Mock()
        mock_response.choices = [mock_choice]
        mock_response.usage = mock_usage

        return mock_response

    @patch('ai_extractor.AZURE_OPENAI_ENDPOINT', 'https://test.openai.azure.com/')
    @patch('ai_extractor.AZURE_OPENAI_KEY', 'test-key')
    @patch('ai_extractor.AzureOpenAI')
    def test_extract_structured_data(self, mock_openai_cls, mock_openai_response, sample_post_with_content):
        """Test successful structured extraction."""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = mock_openai_response

        from ai_extractor import AIExtractor
        extractor = AIExtractor()
        extractor._rate_limit_delay = 0

        result = extractor.extract_structured_data(sample_post_with_content)

        assert 'structured_data' in result
        data = result['structured_data']
        assert data['company'] == 'TCS'
        assert data['is_interview_experience'] is True
        assert 'strings' in data['topics_asked']
        assert result['tokens_used'] == 500

    @patch('ai_extractor.AZURE_OPENAI_ENDPOINT', 'https://test.openai.azure.com/')
    @patch('ai_extractor.AZURE_OPENAI_KEY', 'test-key')
    @patch('ai_extractor.AzureOpenAI')
    def test_extract_handles_json_error(self, mock_openai_cls):
        """Test handling of malformed JSON response."""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        mock_choice = Mock()
        mock_choice.message.content = "not valid json {{"
        mock_response = Mock()
        mock_response.choices = [mock_choice]
        mock_response.usage = Mock(total_tokens=100)
        mock_client.chat.completions.create.return_value = mock_response

        from ai_extractor import AIExtractor
        extractor = AIExtractor()
        extractor._rate_limit_delay = 0

        result = extractor.extract_structured_data({'title': 'Test', 'complete_content': 'Content'})
        assert 'error' in result

    @patch('ai_extractor.AZURE_OPENAI_ENDPOINT', 'https://test.openai.azure.com/')
    @patch('ai_extractor.AZURE_OPENAI_KEY', 'test-key')
    @patch('ai_extractor.AzureOpenAI')
    def test_extract_handles_api_error(self, mock_openai_cls):
        """Test handling of API errors."""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.side_effect = Exception("API rate limit exceeded")

        from ai_extractor import AIExtractor
        extractor = AIExtractor()
        extractor._rate_limit_delay = 0

        result = extractor.extract_structured_data({'title': 'Test', 'complete_content': 'Content'})
        assert 'error' in result

    @patch('ai_extractor.AZURE_OPENAI_ENDPOINT', 'https://test.openai.azure.com/')
    @patch('ai_extractor.AZURE_OPENAI_KEY', 'test-key')
    @patch('ai_extractor.AzureOpenAI')
    def test_batch_extract(self, mock_openai_cls, mock_openai_response):
        """Test batch extraction of multiple posts."""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = mock_openai_response

        from ai_extractor import AIExtractor
        extractor = AIExtractor()
        extractor._rate_limit_delay = 0

        posts = [
            {'title': 'Post 1', 'complete_content': 'Content 1', 'url': 'https://leetcode.com/discuss/post/111/a/'},
            {'title': 'Post 2', 'complete_content': 'Content 2', 'url': 'https://leetcode.com/discuss/post/222/b/'},
        ]

        results = extractor.batch_extract(posts)
        assert len(results) == 2
        assert 'ai_extraction' in results[0]
        assert 'ai_extraction' in results[1]

    @patch('ai_extractor.AZURE_OPENAI_ENDPOINT', 'https://test.openai.azure.com/')
    @patch('ai_extractor.AZURE_OPENAI_KEY', 'test-key')
    @patch('ai_extractor.AzureOpenAI')
    def test_content_truncation(self, mock_openai_cls, mock_openai_response):
        """Test that very long content is truncated."""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = mock_openai_response

        from ai_extractor import AIExtractor
        extractor = AIExtractor()
        extractor._rate_limit_delay = 0

        long_post = {'title': 'Long Post', 'complete_content': 'x' * 20000}
        result = extractor.extract_structured_data(long_post)
        assert 'structured_data' in result

    def test_missing_credentials(self):
        """Test that missing credentials raises error."""
        with patch('ai_extractor.AZURE_OPENAI_ENDPOINT', ''), \
             patch('ai_extractor.AZURE_OPENAI_KEY', ''):
            with pytest.raises(ValueError, match="AZURE_OPENAI"):
                from ai_extractor import AIExtractor
                AIExtractor()
