"""Tests for database client."""

import pytest
from unittest.mock import Mock, patch, MagicMock


class TestDatabaseClient:
    """Tests for Supabase database client."""

    @pytest.fixture
    def mock_supabase(self):
        """Mock Supabase client."""
        mock_client = MagicMock()
        mock_table = MagicMock()
        mock_client.table.return_value = mock_table
        mock_table.select.return_value = mock_table
        mock_table.insert.return_value = mock_table
        mock_table.update.return_value = mock_table
        mock_table.upsert.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.in_.return_value = mock_table
        mock_table.ilike.return_value = mock_table
        mock_table.gt.return_value = mock_table
        mock_table.order.return_value = mock_table
        mock_table.range.return_value = mock_table
        mock_table.limit.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[])
        return mock_client

    @pytest.fixture
    def db_client(self, mock_supabase):
        """Create a DatabaseClient with mocked Supabase."""
        with patch('db.SUPABASE_URL', 'https://test.supabase.co'), \
             patch('db.SUPABASE_KEY', 'test-key'), \
             patch('db.create_client', return_value=mock_supabase):
            from db import DatabaseClient
            client = DatabaseClient()
            return client

    def test_init_with_config(self, db_client):
        """Test client initializes correctly."""
        assert db_client.client is not None

    def test_post_to_row_valid_url(self, db_client):
        """Test converting a post dict to a DB row."""
        post = {
            'url': 'https://leetcode.com/discuss/post/7577739/test-post/',
            'title': 'Test Post',
            'author': 'testuser',
            'timestamp': '2 hours ago',
            'votes': '24.8K',
            'comments': '5',
            'views': '1.2K',
            'preview_content': 'Preview',
            'complete_content': 'Full content here',
            'source_category': 'interview-question',
        }

        row = db_client._post_to_row(post)

        assert row is not None
        assert row['leetcode_post_id'] == '7577739'
        assert row['votes_numeric'] == 24800
        assert row['views_numeric'] == 1200
        assert row['comments_numeric'] == 5
        assert row['content_length'] == len('Full content here')
        assert row['content_hash'] != ''

    def test_post_to_row_invalid_url(self, db_client):
        """Test that invalid URLs return None."""
        row = db_client._post_to_row({'url': 'https://leetcode.com/discuss/invalid/'})
        assert row is None

    def test_upsert_post_new(self, db_client, mock_supabase):
        """Test inserting a new post."""
        mock_table = mock_supabase.table.return_value
        mock_table.execute.return_value = Mock(data=[])

        status = db_client.upsert_post({
            'url': 'https://leetcode.com/discuss/post/12345/test/',
            'complete_content': 'Content',
        })
        assert status == 'new'

    def test_upsert_post_skipped_same_hash(self, db_client, mock_supabase):
        """Test that identical content is skipped."""
        from utils import compute_content_hash
        content = 'Same content'
        content_hash = compute_content_hash(content)

        mock_table = mock_supabase.table.return_value
        mock_table.execute.return_value = Mock(data=[{'id': 'uuid-1', 'content_hash': content_hash}])

        status = db_client.upsert_post({
            'url': 'https://leetcode.com/discuss/post/12345/test/',
            'complete_content': content,
        })
        assert status == 'skipped'

    def test_batch_upsert_posts(self, db_client, mock_supabase):
        """Test batch upsert counts."""
        mock_table = mock_supabase.table.return_value
        mock_table.execute.return_value = Mock(data=[])

        posts = [
            {'url': 'https://leetcode.com/discuss/post/111/a/', 'complete_content': 'A'},
            {'url': 'https://leetcode.com/discuss/post/222/b/', 'complete_content': 'B'},
        ]
        stats = db_client.batch_upsert_posts(posts)
        assert 'new' in stats
        assert 'updated' in stats
        assert 'skipped' in stats

    def test_get_existing_post_ids(self, db_client, mock_supabase):
        """Test retrieving existing post IDs."""
        mock_table = mock_supabase.table.return_value
        mock_table.execute.return_value = Mock(data=[
            {'leetcode_post_id': '111'},
            {'leetcode_post_id': '222'},
        ])

        urls = [
            'https://leetcode.com/discuss/post/111/a/',
            'https://leetcode.com/discuss/post/222/b/',
            'https://leetcode.com/discuss/post/333/c/',
        ]
        existing = db_client.get_existing_post_ids(urls)
        assert '111' in existing
        assert '222' in existing

    def test_create_scrape_run(self, db_client, mock_supabase):
        """Test creating a scrape run."""
        mock_table = mock_supabase.table.return_value
        mock_table.execute.return_value = Mock(data=[{'id': 'run-uuid-1'}])

        run_id = db_client.create_scrape_run(
            method='selenium',
            categories='interview-question,career',
            filters={'max_posts': 10}
        )
        assert run_id == 'run-uuid-1'
