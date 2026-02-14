"""Tests for company summarizer."""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock


class TestCompanySummarizer:
    """Tests for company interview summary generation."""

    @pytest.fixture
    def mock_db(self):
        """Mock database client."""
        db = MagicMock()
        db.get_posts_by_company.return_value = [
            {
                'id': 'uuid-1',
                'title': 'Google Interview SDE2',
                'complete_content': 'My Google interview experience...',
                'structured_data': json.dumps({
                    'company': 'Google',
                    'round_types': ['phone_screen', 'onsite'],
                    'topics_asked': ['arrays', 'trees', 'system_design'],
                    'difficulty': 'Medium',
                    'outcome': 'Offer',
                    'key_questions': ['Design a URL shortener'],
                    'tips': ['Focus on communication'],
                    'summary': 'Google SDE2 interview with system design focus.',
                }),
            },
            {
                'id': 'uuid-2',
                'title': 'Google New Grad Interview',
                'complete_content': 'Applied for new grad position...',
                'structured_data': json.dumps({
                    'company': 'Google',
                    'round_types': ['oa', 'phone_screen', 'onsite'],
                    'topics_asked': ['dp', 'graphs', 'arrays'],
                    'difficulty': 'Hard',
                    'outcome': 'Reject',
                    'key_questions': ['Shortest path in weighted graph'],
                    'tips': ['Practice graph problems'],
                    'summary': 'Google new grad interview, heavy on algorithms.',
                }),
            },
        ]
        # Mock AI extraction lookups
        db.client.table.return_value.select.return_value.eq.return_value.limit.return_value.execute.return_value = Mock(data=[])
        db.upsert_company_summary = Mock()
        db.get_all_companies = Mock(return_value=[
            {'company': 'Google', 'count': 5},
            {'company': 'Amazon', 'count': 3},
        ])
        return db

    @pytest.fixture
    def mock_ai(self):
        """Mock AI extractor."""
        ai = MagicMock()
        ai.model = 'gpt-4o-mini'

        mock_choice = Mock()
        mock_choice.message.content = "# Google Interview Prep Guide\n\nFocus on algorithms and system design."
        mock_response = Mock()
        mock_response.choices = [mock_choice]
        ai.client.chat.completions.create.return_value = mock_response

        return ai

    def test_aggregate_stats(self, mock_db, mock_ai):
        """Test statistics aggregation from posts."""
        from summarizer import CompanySummarizer
        summarizer = CompanySummarizer(mock_db, mock_ai)

        posts = mock_db.get_posts_by_company('Google')
        stats = summarizer._aggregate_stats(posts)

        assert 'top_round_types' in stats
        assert 'top_topics' in stats
        assert 'difficulty_dist' in stats
        assert 'outcomes' in stats
        assert 'success_rate' in stats

        # Check specific aggregations
        topic_names = [t[0] for t in stats['top_topics']]
        assert 'arrays' in topic_names  # Appears in both posts

        assert stats['outcomes'].get('Offer', 0) == 1
        assert stats['outcomes'].get('Reject', 0) == 1

    def test_generate_company_summary(self, mock_db, mock_ai):
        """Test full summary generation."""
        from summarizer import CompanySummarizer
        summarizer = CompanySummarizer(mock_db, mock_ai)

        result = summarizer.generate_company_summary('Google')

        assert result['company_name'] == 'Google'
        assert result['total_posts'] == 2
        assert 'summary_text' in result
        assert len(result['summary_text']) > 0
        assert 'interview_patterns' in result

        # Verify DB storage was called
        mock_db.upsert_company_summary.assert_called_once()

    def test_generate_summary_no_posts(self, mock_db, mock_ai):
        """Test summary generation with no posts found."""
        mock_db.get_posts_by_company.return_value = []

        from summarizer import CompanySummarizer
        summarizer = CompanySummarizer(mock_db, mock_ai)

        result = summarizer.generate_company_summary('Unknown Corp')

        assert result['total_posts'] == 0
        assert 'No interview data' in result['summary_text']

    def test_generate_all_summaries(self, mock_db, mock_ai):
        """Test generating summaries for all companies."""
        from summarizer import CompanySummarizer
        summarizer = CompanySummarizer(mock_db, mock_ai)

        results = summarizer.generate_all_summaries(min_posts=3)

        assert len(results) == 2  # Google and Amazon
        mock_db.get_all_companies.assert_called_once_with(min_posts=3)

    def test_format_recent_summaries(self, mock_db, mock_ai):
        """Test formatting post summaries for AI prompt."""
        from summarizer import CompanySummarizer
        summarizer = CompanySummarizer(mock_db, mock_ai)

        posts = mock_db.get_posts_by_company('Google')
        formatted = summarizer._format_recent_summaries(posts)

        assert 'Google SDE2' in formatted or 'Google Interview' in formatted
        assert len(formatted) > 0
