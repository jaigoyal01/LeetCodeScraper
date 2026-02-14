"""
LeetCode GraphQL API client for paginated discussion scraping.
Provides a faster, more reliable alternative to Selenium-based scraping.
"""

import os
import time
import requests
from datetime import datetime

from config import GRAPHQL_URL, GRAPHQL_SETTINGS, USER_AGENT


# GraphQL query for fetching discussion topic list
# Discovered by inspecting LeetCode's network requests in browser DevTools
CATEGORY_TOPIC_LIST_QUERY = """
query categoryTopicList($categories: [String!]!, $first: Int!, $skip: Int!, $orderBy: TopicSortingOption) {
    categoryTopicList(categories: $categories, first: $first, skip: $skip, orderBy: $orderBy) {
        totalNum
        edges {
            node {
                id
                title
                post {
                    id
                    creationDate
                    author {
                        username
                        profile {
                            userSlug
                        }
                    }
                    voteCount
                    viewCount
                    commentCount
                    contentPreview
                }
            }
        }
    }
}
"""

# GraphQL query for fetching a single topic's full content
TOPIC_DETAIL_QUERY = """
query discussTopic($topicId: Int!) {
    topic(id: $topicId) {
        id
        title
        post {
            id
            content
            creationDate
            author {
                username
            }
            voteCount
            viewCount
            commentCount
        }
    }
}
"""


# GraphQL query for keyword search on discussions (uses LeetCode's search API)
KEYWORD_SEARCH_QUERY = """
query discussPostItems($orderBy: ArticleOrderByEnum, $keywords: [String]!, $tagSlugs: [String!], $skip: Int, $first: Int) {
    ugcArticleDiscussionArticles(
        orderBy: $orderBy
        keywords: $keywords
        tagSlugs: $tagSlugs
        skip: $skip
        first: $first
    ) {
        totalNum
        pageInfo {
            hasNextPage
        }
        edges {
            node {
                uuid
                title
                slug
                summary
                author {
                    realName
                    userSlug
                    userName
                }
                createdAt
                topicId
                hitCount
                reactions {
                    count
                    reactionType
                }
                tags {
                    name
                    slug
                    tagType
                }
                topic {
                    id
                    topLevelCommentCount
                }
            }
        }
    }
}
"""


class LeetCodeGraphQLClient:
    """Client for LeetCode's internal GraphQL API with pagination support."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
            "Referer": "https://leetcode.com/discuss/",
            "Origin": "https://leetcode.com",
        })

        # Set auth cookies if available
        leetcode_session = os.getenv("LEETCODE_SESSION", "")
        csrf_token = os.getenv("LEETCODE_CSRF", "")
        if leetcode_session:
            self.session.cookies.set("LEETCODE_SESSION", leetcode_session, domain=".leetcode.com")
        if csrf_token:
            self.session.cookies.set("csrftoken", csrf_token, domain=".leetcode.com")
            self.session.headers["x-csrftoken"] = csrf_token

        self._rate_limit_delay = GRAPHQL_SETTINGS.get("rate_limit_delay", 1.5)
        self._max_retries = GRAPHQL_SETTINGS.get("max_retries", 3)
        self._last_call_time = 0

    def _rate_limit(self):
        """Enforce rate limiting between API calls."""
        elapsed = time.time() - self._last_call_time
        if elapsed < self._rate_limit_delay:
            time.sleep(self._rate_limit_delay - elapsed)
        self._last_call_time = time.time()

    def _execute_query(self, query, variables):
        """Execute a GraphQL query with retry logic."""
        for attempt in range(self._max_retries):
            self._rate_limit()
            try:
                response = self.session.post(
                    GRAPHQL_URL,
                    json={"query": query, "variables": variables},
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()

                if "errors" in data:
                    print(f"   GraphQL errors: {data['errors']}")
                    if attempt < self._max_retries - 1:
                        wait = (attempt + 1) * 2
                        print(f"   Retrying in {wait}s...")
                        time.sleep(wait)
                        continue
                    return None

                return data.get("data")

            except requests.exceptions.RequestException as e:
                print(f"   Request error (attempt {attempt + 1}/{self._max_retries}): {e}")
                if attempt < self._max_retries - 1:
                    wait = (attempt + 1) * 2
                    print(f"   Retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    return None

        return None

    def _format_timestamp(self, creation_date):
        """Convert epoch timestamp to readable format."""
        if not creation_date:
            return ""
        try:
            dt = datetime.fromtimestamp(int(creation_date))
            return dt.strftime("%b %d, %Y")
        except (ValueError, TypeError, OSError):
            return str(creation_date)

    def _node_to_post_dict(self, node, category=""):
        """Convert a GraphQL topic node to the standard post dict format."""
        post_info = node.get("post", {}) or {}
        author_info = post_info.get("author", {}) or {}
        topic_id = node.get("id", "")

        username = author_info.get("username", "Anonymous User")
        title = node.get("title", "No title")

        # Build URL from topic ID and title slug
        title_slug = title.lower().replace(" ", "-")[:50]
        url = f"https://leetcode.com/discuss/post/{topic_id}/{title_slug}/"

        return {
            "url": url,
            "title": title,
            "author": username,
            "timestamp": self._format_timestamp(post_info.get("creationDate")),
            "votes": str(post_info.get("voteCount", 0)),
            "comments": str(post_info.get("commentCount", 0)),
            "views": str(post_info.get("viewCount", 0)),
            "preview_content": post_info.get("contentPreview", ""),
            "source_category": category,
            "_topic_id": topic_id,  # Internal: used for content fetching
        }

    def fetch_discuss_topics(self, category_slug="", skip=0, limit=20, order_by="newest_to_oldest"):
        """Fetch a page of discussion topics."""
        categories = [category_slug] if category_slug else []
        variables = {
            "categories": categories,
            "first": limit,
            "skip": skip,
            "orderBy": order_by,
        }

        data = self._execute_query(CATEGORY_TOPIC_LIST_QUERY, variables)
        if not data or "categoryTopicList" not in data:
            return [], 0

        topic_list = data["categoryTopicList"]
        total = topic_list.get("totalNum", 0)
        edges = topic_list.get("edges", [])

        posts = []
        for edge in edges:
            node = edge.get("node", {})
            posts.append(self._node_to_post_dict(node, category_slug))

        return posts, total

    def fetch_topic_detail(self, topic_id):
        """Fetch complete content for a single topic."""
        variables = {"topicId": int(topic_id)}
        data = self._execute_query(TOPIC_DETAIL_QUERY, variables)

        if not data or "topic" not in data:
            return None

        topic = data["topic"]
        post_info = topic.get("post", {}) or {}
        return post_info.get("content", "")

    def fetch_all_topics(self, category_slug="", max_posts=100):
        """Paginate through topics until max_posts reached."""
        page_size = GRAPHQL_SETTINGS.get("page_size", 20)
        all_posts = []
        skip = 0

        print(f"   Fetching topics via GraphQL (category: {category_slug or 'all'})...")

        while len(all_posts) < max_posts:
            batch_size = min(page_size, max_posts - len(all_posts))
            posts, total = self.fetch_discuss_topics(
                category_slug=category_slug,
                skip=skip,
                limit=batch_size,
            )

            if not posts:
                break

            all_posts.extend(posts)
            skip += len(posts)
            print(f"   Fetched {len(all_posts)}/{min(max_posts, total)} posts...")

            if skip >= total:
                break

        return all_posts[:max_posts]

    def _search_node_to_post_dict(self, node, keyword=""):
        """Convert a search result node to the standard post dict format."""
        author_info = node.get("author", {}) or {}
        topic_id = node.get("topicId", "")
        slug = node.get("slug", "")

        username = author_info.get("realName") or author_info.get("userName") or "Anonymous User"
        title = node.get("title", "No title")

        url = f"https://leetcode.com/discuss/post/{topic_id}/{slug}/" if slug else f"https://leetcode.com/discuss/post/{topic_id}/"

        # Extract votes from reactions
        votes = 0
        for r in node.get("reactions", []):
            if r.get("reactionType") == "UPVOTE":
                votes = r.get("count", 0)

        comments = 0
        topic = node.get("topic", {}) or {}
        if topic:
            comments = topic.get("topLevelCommentCount", 0)

        # Parse ISO timestamp
        created_at = node.get("createdAt", "")
        timestamp = ""
        if created_at:
            try:
                dt = datetime.fromisoformat(created_at.replace("+00:00", "+00:00"))
                timestamp = dt.strftime("%b %d, %Y")
            except (ValueError, TypeError):
                timestamp = created_at[:10]

        # Extract category from tags (use first non-company tag)
        category = ""
        known_categories = {"interview", "career", "compensation", "system-design",
                           "general-discussion", "study-guide", "contest", "feedback"}
        for tag in node.get("tags", []):
            tag_slug = tag.get("slug", "").lower()
            if tag_slug in known_categories:
                category = tag_slug
                break

        return {
            "url": url,
            "title": title,
            "author": username,
            "timestamp": timestamp,
            "votes": str(votes),
            "comments": str(comments),
            "views": str(node.get("hitCount", 0)),
            "preview_content": node.get("summary", ""),
            "source_category": category,
            "_topic_id": str(topic_id),
        }

    def search_posts(self, keywords, max_posts=50, order_by="MOST_RELEVANT", category="", sort_newest=False):
        """Search for discussion posts by keywords using LeetCode's search API.

        Args:
            keywords: Search keywords (string or list)
            max_posts: Maximum posts to return
            order_by: MOST_RELEVANT or NEWEST
            category: Category tag slug (e.g., "interview", "career", "compensation")
            sort_newest: If True, sort by newest instead of most relevant
        """
        page_size = min(50, max_posts)
        all_posts = []
        skip = 0

        keyword_list = [k.strip() for k in keywords.split(",")] if isinstance(keywords, str) else keywords

        if sort_newest:
            order_by = "MOST_RECENT"

        # Map category names to tag slugs
        tag_slugs = []
        if category and category != "all":
            category_to_tag = {
                "interview-question": "interview",
                "system-design": "system-design",
                "career": "career",
                "compensation": "compensation",
                "general-discussion": "general-discussion",
                "study-guide": "study-guide",
            }
            tag_slug = category_to_tag.get(category, category)
            tag_slugs = [tag_slug]

        search_desc = f"keywords={keyword_list}"
        if tag_slugs:
            search_desc += f", category={tag_slugs}"
        if sort_newest:
            search_desc += ", sort=newest"
        print(f"   Searching LeetCode discussions ({search_desc})...")

        while len(all_posts) < max_posts:
            variables = {
                "orderBy": order_by,
                "keywords": keyword_list,
                "tagSlugs": tag_slugs,
                "skip": skip,
                "first": page_size,
            }

            data = self._execute_query(KEYWORD_SEARCH_QUERY, variables)
            if not data or "ugcArticleDiscussionArticles" not in data:
                break

            result = data["ugcArticleDiscussionArticles"]
            total = result.get("totalNum", 0)
            edges = result.get("edges", [])

            if not edges:
                break

            for edge in edges:
                node = edge.get("node", {})
                post = self._search_node_to_post_dict(node, keyword=",".join(keyword_list))
                all_posts.append(post)

            skip += len(edges)
            print(f"   Search: {len(all_posts)}/{min(max_posts, total)} posts...")

            if not result.get("pageInfo", {}).get("hasNextPage", False):
                break

        return all_posts[:max_posts]

    def fetch_complete_content(self, posts_data):
        """Fetch complete content for a list of posts (Phase 2 equivalent)."""
        print(f"\n   GRAPHQL PHASE 2: EXTRACTING COMPLETE CONTENT")
        print("   " + "=" * 50)

        for i, post in enumerate(posts_data, 1):
            topic_id = post.get("_topic_id")
            if not topic_id:
                post["complete_content"] = post.get("preview_content", "")
                post["content_length"] = len(post["complete_content"])
                continue

            print(f"   Fetching content {i}/{len(posts_data)}: {post['title'][:50]}...")
            content = self.fetch_topic_detail(topic_id)

            if content:
                post["complete_content"] = content
                post["content_length"] = len(content)
                print(f"   Got {len(content)} characters")
            else:
                post["complete_content"] = post.get("preview_content", "")
                post["content_length"] = len(post["complete_content"])
                print(f"   Failed, using preview content")

        return posts_data
