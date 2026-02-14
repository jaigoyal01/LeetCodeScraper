"""
Azure OpenAI-powered structured extraction of interview data from posts.
"""

import os
import json
import time

from config import (
    AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY,
    AZURE_OPENAI_DEPLOYMENT, AZURE_OPENAI_API_VERSION
)

try:
    from openai import AzureOpenAI
except ImportError:
    AzureOpenAI = None

EXTRACTION_SYSTEM_PROMPT = """You are an expert at analyzing LeetCode discussion posts about technical interviews.
Your task is to extract structured information from interview experience posts.

Guidelines:
- Only extract information that is explicitly stated in the post
- For company names, use the canonical name (e.g., "Google" not "GOOG")
- For round types, classify into: oa, phone_screen, technical, system_design, behavioral, onsite, hiring_manager, hr
- For topics, use standard CS categories: arrays, strings, trees, graphs, dp, sorting, linked_lists, sql, system_design, etc.
- For difficulty, infer from context: Easy/Medium/Hard
- For outcome: Offer/Reject/Pending/Unknown
- If the post is NOT an interview experience (e.g., general question, career advice), set is_interview_experience=false
- Provide a concise 2-3 sentence summary regardless of post type
- Return valid JSON only"""

EXTRACTION_USER_TEMPLATE = """Analyze this LeetCode discussion post and extract structured interview information.

Title: {title}
Author: {author}
Category: {category}

Content:
{content}

Return a JSON object with these fields:
{{
  "companies": ["list of ALL company names mentioned in the post, empty list if none"],
  "role": "role/position or null",
  "level": "intern/new_grad/mid/senior/lead or null",
  "location": "location or null",
  "interview_date": "when interview happened or null",
  "round_types": ["list of round types"],
  "topics_asked": ["list of technical topics"],
  "difficulty": "Easy/Medium/Hard or null",
  "outcome": "Offer/Reject/Pending/Unknown",
  "key_questions": ["specific questions asked"],
  "tips": ["advice shared by author"],
  "summary": "2-3 sentence summary",
  "is_interview_experience": true/false,
  "post_category": "one of: interview-experience, system-design, career-advice, compensation, study-guide, resource-sharing, general-discussion"
}}"""


class AIExtractor:
    """Extracts structured interview data from posts using Azure OpenAI API."""

    def __init__(self, model=None):
        endpoint = AZURE_OPENAI_ENDPOINT or os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = AZURE_OPENAI_KEY or os.getenv("AZURE_OPENAI_KEY")
        if not endpoint or not api_key:
            raise ValueError(
                "AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY must be set in .env file"
            )
        if AzureOpenAI is None:
            raise ImportError("openai package not installed. Install with: pip install openai")

        api_version = AZURE_OPENAI_API_VERSION or os.getenv("AZURE_OPENAI_API_VERSION", "2025-01-01-preview")
        self.client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version,
        )
        self.model = model or AZURE_OPENAI_DEPLOYMENT or "gpt-4o"
        self._rate_limit_delay = 1.0
        self._last_call_time = 0

    def _rate_limit(self):
        """Enforce rate limiting between API calls."""
        elapsed = time.time() - self._last_call_time
        if elapsed < self._rate_limit_delay:
            time.sleep(self._rate_limit_delay - elapsed)
        self._last_call_time = time.time()

    def extract_structured_data(self, post):
        """Extract structured interview data from a single post."""
        self._rate_limit()

        content = post.get('complete_content', post.get('preview_content', ''))
        # Truncate very long content to save tokens
        if len(content) > 8000:
            content = content[:8000] + "\n...[truncated]"

        user_prompt = EXTRACTION_USER_TEMPLATE.format(
            title=post.get('title', ''),
            author=post.get('author', ''),
            category=post.get('source_category', 'unknown'),
            content=content,
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=1000,
            )

            result_text = response.choices[0].message.content
            result = json.loads(result_text)

            tokens_used = response.usage.total_tokens if response.usage else 0

            return {
                'structured_data': result,
                'tokens_used': tokens_used,
                'model': self.model,
            }

        except json.JSONDecodeError as e:
            print(f"   Failed to parse AI response as JSON: {e}")
            return {'structured_data': {}, 'tokens_used': 0, 'model': self.model, 'error': str(e)}
        except Exception as e:
            print(f"   AI extraction error: {e}")
            return {'structured_data': {}, 'tokens_used': 0, 'model': self.model, 'error': str(e)}

    def batch_extract(self, posts, db_client=None):
        """Process multiple posts with AI extraction."""
        for i, post in enumerate(posts, 1):
            title = post.get('title', '')[:50]
            print(f"   AI extracting {i}/{len(posts)}: {title}...")

            result = self.extract_structured_data(post)
            post['ai_extraction'] = result.get('structured_data', {})

            if db_client and post.get('ai_extraction'):
                try:
                    from utils import extract_post_id_from_url
                    pid = extract_post_id_from_url(post.get('url', ''))
                    if pid:
                        existing = (
                            db_client.client.table('posts')
                            .select('id')
                            .eq('leetcode_post_id', pid)
                            .execute()
                        )
                        if existing.data:
                            db_client.store_ai_extraction(
                                post_id=existing.data[0]['id'],
                                extraction_type='structured_data',
                                model=result.get('model', self.model),
                                structured_data=result.get('structured_data', {}),
                                tokens_used=result.get('tokens_used', 0),
                            )
                except Exception as e:
                    print(f"   Failed to store AI extraction in DB: {e}")

        return posts
