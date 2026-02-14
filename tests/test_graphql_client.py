"""Tests for GraphQL client."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import json


class TestLeetCodeGraphQLClient:
    """Tests for the LeetCode GraphQL API client."""

    @pytest.fixture
    def mock_response(self):
        """Mock successful GraphQL response."""
        return {
            "data": {
                "categoryTopicList": {
                    "totalNum": 50,
                    "edges": [
                        {
                            "node": {
                                "id": "12345",
                                "title": "Google Interview Experience",
                                "post": {
                                    "id": "p1",
                                    "creationDate": "1707900000",
                                    "author": {"username": "testuser", "profile": {"userSlug": "testuser"}},
                                    "voteCount": 10,
                                    "viewCount": 500,
                                    "commentCount": 5,
                                    "contentPreview": "My Google interview experience..."
                                }
                            }
                        },
                        {
                            "node": {
                                "id": "12346",
                                "title": "Amazon OA Questions",
                                "post": {
                                    "id": "p2",
                                    "creationDate": "1707800000",
                                    "author": {"username": "user2", "profile": {"userSlug": "user2"}},
                                    "voteCount": 5,
                                    "viewCount": 200,
                                    "commentCount": 3,
                                    "contentPreview": "Amazon online assessment..."
                                }
                            }
                        }
                    ]
                }
            }
        }

    @patch('graphql_client.requests.Session')
    def test_fetch_discuss_topics_success(self, mock_session_cls, mock_response):
        """Test successful topic fetching."""
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session

        mock_resp = Mock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = mock_response
        mock_resp.raise_for_status = Mock()
        mock_session.post.return_value = mock_resp

        from graphql_client import LeetCodeGraphQLClient
        client = LeetCodeGraphQLClient()
        client.session = mock_session

        posts, total = client.fetch_discuss_topics(category_slug="interview-question", skip=0, limit=20)

        assert total == 50
        assert len(posts) == 2
        assert posts[0]['title'] == "Google Interview Experience"
        assert posts[0]['author'] == "testuser"
        assert posts[0]['votes'] == "10"
        assert posts[0]['views'] == "500"
        assert posts[1]['title'] == "Amazon OA Questions"

    @patch('graphql_client.requests.Session')
    def test_fetch_discuss_topics_empty(self, mock_session_cls):
        """Test empty response."""
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session

        mock_resp = Mock()
        mock_resp.json.return_value = {"data": {"categoryTopicList": {"totalNum": 0, "edges": []}}}
        mock_resp.raise_for_status = Mock()
        mock_session.post.return_value = mock_resp

        from graphql_client import LeetCodeGraphQLClient
        client = LeetCodeGraphQLClient()
        client.session = mock_session

        posts, total = client.fetch_discuss_topics()
        assert total == 0
        assert len(posts) == 0

    @patch('graphql_client.requests.Session')
    def test_fetch_discuss_topics_error(self, mock_session_cls):
        """Test error handling on API failure."""
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session

        import requests
        mock_session.post.side_effect = requests.exceptions.ConnectionError("Connection refused")

        from graphql_client import LeetCodeGraphQLClient
        client = LeetCodeGraphQLClient()
        client.session = mock_session
        client._rate_limit_delay = 0  # Speed up test
        client._max_retries = 1

        posts, total = client.fetch_discuss_topics()
        assert total == 0
        assert len(posts) == 0

    @patch('graphql_client.requests.Session')
    def test_node_to_post_dict_format(self, mock_session_cls):
        """Test that GraphQL output matches expected post dict shape."""
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session

        from graphql_client import LeetCodeGraphQLClient
        client = LeetCodeGraphQLClient()

        node = {
            "id": "99999",
            "title": "Test Post",
            "post": {
                "id": "p1",
                "creationDate": "1707900000",
                "author": {"username": "author1", "profile": {}},
                "voteCount": 42,
                "viewCount": 1000,
                "commentCount": 7,
                "contentPreview": "Preview text"
            }
        }

        result = client._node_to_post_dict(node, "career")

        assert 'url' in result
        assert 'title' in result
        assert 'author' in result
        assert 'votes' in result
        assert 'comments' in result
        assert 'views' in result
        assert 'preview_content' in result
        assert result['source_category'] == 'career'
        assert result['_topic_id'] == '99999'
        assert result['author'] == 'author1'

    @patch('graphql_client.requests.Session')
    def test_fetch_all_topics_pagination(self, mock_session_cls):
        """Test that fetch_all_topics paginates correctly."""
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session

        # Return 2 posts per call, total of 5
        def make_response(skip):
            edges = [
                {"node": {"id": str(skip + i), "title": f"Post {skip + i}",
                          "post": {"id": f"p{skip+i}", "creationDate": "1707900000",
                                   "author": {"username": "u", "profile": {}},
                                   "voteCount": 1, "viewCount": 1, "commentCount": 1,
                                   "contentPreview": ""}}}
                for i in range(2)
            ]
            return {"data": {"categoryTopicList": {"totalNum": 5, "edges": edges}}}

        call_count = 0
        def mock_post(*args, **kwargs):
            nonlocal call_count
            variables = kwargs.get('json', {}).get('variables', {})
            skip = variables.get('skip', 0)
            resp = Mock()
            resp.json.return_value = make_response(skip)
            resp.raise_for_status = Mock()
            call_count += 1
            return resp

        mock_session.post.side_effect = mock_post

        from graphql_client import LeetCodeGraphQLClient
        client = LeetCodeGraphQLClient()
        client.session = mock_session
        client._rate_limit_delay = 0

        posts = client.fetch_all_topics(max_posts=5)
        assert len(posts) <= 5
        assert call_count >= 2  # Should have made multiple calls
