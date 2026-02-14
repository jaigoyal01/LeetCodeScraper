"""
Supabase database client for persistent storage of scraped posts.
"""

import json
import os
from datetime import datetime

from config import SUPABASE_URL, SUPABASE_KEY
from utils import extract_post_id_from_url, compute_content_hash, convert_stat_to_number

try:
    from supabase import create_client
except ImportError:
    create_client = None


class DatabaseClient:
    """Client for Supabase database operations."""

    def __init__(self):
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_KEY must be set in .env file. "
                "See .env.example for reference."
            )
        if create_client is None:
            raise ImportError("supabase package not installed. Install with: pip install supabase")
        self.client = create_client(SUPABASE_URL, SUPABASE_KEY)

    def _post_to_row(self, post):
        """Convert a scraped post dict to a database row dict."""
        url = post.get('url', '')
        leetcode_id = extract_post_id_from_url(url)
        if not leetcode_id:
            return None

        complete_content = post.get('complete_content', '')
        content_hash = compute_content_hash(complete_content) if complete_content else ''

        return {
            'leetcode_post_id': leetcode_id,
            'url': url,
            'title': post.get('title', ''),
            'author': post.get('author', 'Unknown'),
            'timestamp_raw': str(post.get('timestamp', '')),
            'votes_raw': str(post.get('votes', '0')),
            'votes_numeric': convert_stat_to_number(post.get('votes', 0)),
            'comments_raw': str(post.get('comments', '0')),
            'comments_numeric': convert_stat_to_number(post.get('comments', 0)),
            'views_raw': str(post.get('views', '0')),
            'views_numeric': convert_stat_to_number(post.get('views', 0)),
            'preview_content': post.get('preview_content', ''),
            'complete_content': complete_content,
            'content_length': len(complete_content),
            'source_category': post.get('source_category', ''),
            'scrape_method': post.get('scrape_method', 'selenium'),
            'content_hash': content_hash,
            'last_updated_at': datetime.now().isoformat(),
        }

    def upsert_post(self, post):
        """Insert or update a single post. Returns status: 'new', 'updated', or 'skipped'."""
        row = self._post_to_row(post)
        if not row:
            return 'skipped'

        # Check if post exists
        existing = (
            self.client.table('posts')
            .select('id, content_hash')
            .eq('leetcode_post_id', row['leetcode_post_id'])
            .execute()
        )

        if existing.data:
            old_hash = existing.data[0].get('content_hash', '')
            if old_hash == row['content_hash']:
                return 'skipped'
            # Update existing post
            self.client.table('posts').update(row).eq(
                'leetcode_post_id', row['leetcode_post_id']
            ).execute()
            return 'updated'
        else:
            # Insert new post
            self.client.table('posts').insert(row).execute()
            return 'new'

    def batch_upsert_posts(self, posts):
        """Upsert multiple posts. Returns counts dict."""
        stats = {'new': 0, 'updated': 0, 'skipped': 0}
        for post in posts:
            try:
                status = self.upsert_post(post)
                stats[status] = stats.get(status, 0) + 1
            except Exception as e:
                print(f"   DB error for '{post.get('title', '')[:40]}': {e}")
                stats['skipped'] += 1
        return stats

    def get_existing_post_ids(self, urls):
        """Return set of leetcode_post_ids that already exist in DB."""
        post_ids = set()
        for url in urls:
            pid = extract_post_id_from_url(url)
            if pid:
                post_ids.add(pid)

        if not post_ids:
            return set()

        # Query in batches to avoid URL length limits
        existing = set()
        batch = list(post_ids)
        for i in range(0, len(batch), 50):
            chunk = batch[i:i+50]
            result = (
                self.client.table('posts')
                .select('leetcode_post_id')
                .in_('leetcode_post_id', chunk)
                .execute()
            )
            for row in result.data:
                existing.add(row['leetcode_post_id'])

        return existing

    def is_post_scraped(self, leetcode_post_id):
        """Check if a post already exists with complete_content."""
        result = (
            self.client.table('posts')
            .select('id, content_length')
            .eq('leetcode_post_id', leetcode_post_id)
            .execute()
        )
        if result.data:
            return result.data[0].get('content_length', 0) > 0
        return False

    def create_scrape_run(self, method, categories, filters):
        """Create a new scrape_run record, return run_id."""
        categories_list = []
        if isinstance(categories, str):
            categories_list = [c.strip() for c in categories.split(',') if c.strip()]

        row = {
            'scrape_method': method,
            'categories': categories_list,
            'filters_applied': json.dumps(filters, default=str),
            'status': 'running',
        }
        result = self.client.table('scrape_runs').insert(row).execute()
        if result.data:
            return result.data[0]['id']
        return None

    def complete_scrape_run(self, run_id, stats):
        """Update scrape_run with completion stats."""
        self.client.table('scrape_runs').update({
            'completed_at': datetime.now().isoformat(),
            'total_found': stats.get('new', 0) + stats.get('updated', 0) + stats.get('skipped', 0),
            'new_posts': stats.get('new', 0),
            'updated_posts': stats.get('updated', 0),
            'skipped_duplicates': stats.get('skipped', 0),
            'status': 'completed',
        }).eq('id', run_id).execute()

    def get_posts_by_category(self, category, limit=100, offset=0):
        """Retrieve posts by category."""
        result = (
            self.client.table('posts')
            .select('*')
            .eq('source_category', category)
            .order('first_scraped_at', desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return result.data

    def get_posts_by_company(self, company_name, limit=200):
        """Get posts tagged with a specific company."""
        result = (
            self.client.table('post_tags')
            .select('post_id')
            .eq('tag_type', 'company')
            .ilike('tag_value', company_name)
            .limit(limit)
            .execute()
        )
        if not result.data:
            return []

        post_ids = [r['post_id'] for r in result.data]
        posts = (
            self.client.table('posts')
            .select('*')
            .in_('id', post_ids)
            .execute()
        )
        return posts.data

    def get_unprocessed_posts(self, limit=50):
        """Get posts not yet processed by AI extraction."""
        # Left join approach: get posts without ai_extractions
        all_posts = (
            self.client.table('posts')
            .select('id, leetcode_post_id, url, title, author, complete_content, content_length, source_category')
            .gt('content_length', 50)
            .order('first_scraped_at', desc=True)
            .limit(limit * 2)
            .execute()
        )

        if not all_posts.data:
            return []

        # Check which already have extractions
        post_ids = [p['id'] for p in all_posts.data]
        extracted = (
            self.client.table('ai_extractions')
            .select('post_id')
            .in_('post_id', post_ids)
            .execute()
        )
        extracted_ids = {r['post_id'] for r in extracted.data}

        unprocessed = [p for p in all_posts.data if p['id'] not in extracted_ids]
        return unprocessed[:limit]

    def store_ai_extraction(self, post_id, extraction_type, model, structured_data, tokens_used=0, cost=0.0):
        """Store an AI extraction result."""
        self.client.table('ai_extractions').insert({
            'post_id': post_id,
            'extraction_type': extraction_type,
            'model_used': model,
            'prompt_version': 'v1',
            'structured_data': json.dumps(structured_data, default=str),
            'tokens_used': tokens_used,
            'cost_usd': cost,
        }).execute()

    def store_tags(self, post_id, tags):
        """Store tags for a post. tags is a list of {tag_type, tag_value, confidence, source}."""
        for tag in tags:
            try:
                self.client.table('post_tags').upsert({
                    'post_id': post_id,
                    'tag_type': tag['tag_type'],
                    'tag_value': tag['tag_value'],
                    'confidence': tag.get('confidence', 1.0),
                    'source': tag.get('source', 'keyword_match'),
                }, on_conflict='post_id,tag_type,tag_value').execute()
            except Exception:
                pass  # Skip duplicate tag conflicts

    def upsert_company_summary(self, summary):
        """Insert or update a company summary."""
        self.client.table('company_summaries').upsert(
            summary, on_conflict='company_name'
        ).execute()

    def get_all_companies(self, min_posts=3):
        """Get all company names with at least min_posts tagged posts."""
        result = (
            self.client.rpc('get_companies_with_count', {'min_count': min_posts})
            .execute()
        )
        if result.data:
            return result.data
        # Fallback: manual aggregation
        result = (
            self.client.table('post_tags')
            .select('tag_value')
            .eq('tag_type', 'company')
            .execute()
        )
        from collections import Counter
        counts = Counter(r['tag_value'] for r in result.data)
        return [{'company': k, 'count': v} for k, v in counts.items() if v >= min_posts]
