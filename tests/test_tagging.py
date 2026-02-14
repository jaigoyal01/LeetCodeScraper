"""Tests for the tagging engine."""

import pytest
from tagging import PostTagger


class TestPostTagger:
    """Tests for company, role, round type, and topic extraction."""

    @pytest.fixture
    def tagger(self):
        return PostTagger()

    # --- Company extraction tests ---

    def test_extract_company_from_title(self, tagger):
        """Test company detection in title."""
        companies = tagger.extract_companies("Google Interview Experience", "")
        names = [c['name'] for c in companies]
        assert "Google" in names

    def test_extract_company_from_content(self, tagger):
        """Test company detection in content."""
        companies = tagger.extract_companies("My Interview", "I interviewed at Amazon for SDE2")
        names = [c['name'] for c in companies]
        assert "Amazon" in names

    def test_extract_tcs(self, tagger):
        """Test TCS detection (India-specific company)."""
        companies = tagger.extract_companies("Tcs interview delhi digital", "")
        names = [c['name'] for c in companies]
        assert "TCS" in names

    def test_extract_visa(self, tagger):
        """Test Visa detection."""
        companies = tagger.extract_companies("Visa hackerank OA - Advamced", "")
        names = [c['name'] for c in companies]
        assert "Visa" in names

    def test_extract_multiple_companies(self, tagger):
        """Test detecting multiple companies in one post."""
        companies = tagger.extract_companies(
            "Comparison: Google vs Amazon vs Microsoft",
            "I interviewed at all three FAANG companies"
        )
        names = [c['name'] for c in companies]
        assert "Google" in names
        assert "Amazon" in names
        assert "Microsoft" in names

    def test_title_higher_confidence(self, tagger):
        """Test that title matches get higher confidence."""
        companies = tagger.extract_companies("Google Interview", "Also applied to Amazon")
        google = next(c for c in companies if c['name'] == 'Google')
        amazon = next(c for c in companies if c['name'] == 'Amazon')
        assert google['confidence'] > amazon['confidence']

    def test_no_false_positive(self, tagger):
        """Test that common words don't trigger false matches."""
        companies = tagger.extract_companies("How to prepare for coding interviews", "study arrays and trees")
        names = [c['name'] for c in companies]
        # Should not match random common words
        assert len(names) == 0

    def test_case_insensitive(self, tagger):
        """Test case-insensitive matching."""
        companies = tagger.extract_companies("GOOGLE interview", "")
        names = [c['name'] for c in companies]
        assert "Google" in names

    # --- Round type extraction tests ---

    def test_extract_oa_round(self, tagger):
        """Test online assessment detection."""
        rounds = tagger.extract_round_types("Visa hackerank OA - Advanced")
        types = [r['name'] for r in rounds]
        assert "online_assessment" in types

    def test_extract_system_design_round(self, tagger):
        """Test system design round detection."""
        rounds = tagger.extract_round_types("Had a system design round about distributed caching")
        types = [r['name'] for r in rounds]
        assert "system_design" in types

    def test_extract_behavioral_round(self, tagger):
        """Test behavioral round detection."""
        rounds = tagger.extract_round_types("The behavioral round focused on leadership principles")
        types = [r['name'] for r in rounds]
        assert "behavioral" in types

    def test_extract_multiple_rounds(self, tagger):
        """Test detecting multiple round types."""
        rounds = tagger.extract_round_types(
            "First was online assessment, then phone screen, then onsite with system design and behavioral"
        )
        types = [r['name'] for r in rounds]
        assert "online_assessment" in types
        assert "phone_screen" in types
        assert "onsite" in types

    # --- Role level extraction tests ---

    def test_extract_intern(self, tagger):
        """Test intern role detection."""
        roles = tagger.extract_roles("Summer intern position at Google")
        levels = [r['name'] for r in roles]
        assert "intern" in levels

    def test_extract_sde2(self, tagger):
        """Test SDE2 role detection."""
        roles = tagger.extract_roles("Applied for SDE2 position")
        levels = [r['name'] for r in roles]
        assert "mid" in levels

    def test_extract_senior(self, tagger):
        """Test senior role detection."""
        roles = tagger.extract_roles("Senior engineer interview experience")
        levels = [r['name'] for r in roles]
        assert "senior" in levels

    # --- Topic extraction tests ---

    def test_extract_dp_topic(self, tagger):
        """Test dynamic programming topic detection."""
        topics = tagger.extract_topics("The question was about dynamic programming and memoization")
        names = [t['name'] for t in topics]
        assert "dp" in names

    def test_extract_tree_topic(self, tagger):
        """Test tree topic detection."""
        topics = tagger.extract_topics("Asked about binary tree traversal and BST operations")
        names = [t['name'] for t in topics]
        assert "trees" in names

    def test_extract_sql_topic(self, tagger):
        """Test SQL topic detection."""
        topics = tagger.extract_topics("Then a simple SQL question about joins")
        names = [t['name'] for t in topics]
        assert "sql" in names

    def test_extract_multiple_topics(self, tagger):
        """Test detecting multiple topics."""
        topics = tagger.extract_topics(
            "Questions covered arrays, binary search, and graph algorithms like BFS"
        )
        names = [t['name'] for t in topics]
        assert "arrays" in names
        assert "binary_search" in names
        assert "graphs" in names

    # --- Full tag_post tests ---

    def test_tag_post_full(self, tagger, sample_post_with_content):
        """Test full post tagging with real-ish data."""
        result = tagger.tag_post(sample_post_with_content)

        assert 'companies' in result
        assert 'round_types' in result
        assert 'roles' in result
        assert 'topics' in result

        # TCS should be detected
        company_names = [c['name'] for c in result['companies']]
        assert "TCS" in company_names

        # SQL topic should be detected
        topic_names = [t['name'] for t in result['topics']]
        assert "sql" in topic_names

    def test_tag_post_preserves_existing_fields(self, tagger):
        """Test that tagging doesn't remove existing post fields."""
        post = {
            'url': 'https://example.com',
            'title': 'Google Interview',
            'complete_content': 'Test content',
            'votes': '10',
        }
        result = tagger.tag_post(post)
        assert result['url'] == 'https://example.com'
        assert result['votes'] == '10'
        assert 'companies' in result
