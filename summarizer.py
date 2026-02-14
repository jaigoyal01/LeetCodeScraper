"""
Company interview summarizer - generates prep guides from aggregated interview data.
"""

import json
from collections import Counter

SUMMARY_SYSTEM_PROMPT = """You are an expert interview coach generating preparation guides from aggregated interview data.
Be specific, actionable, and reference patterns from the actual data provided.
Format with clear headers and bullet points.
Keep the guide concise but comprehensive."""


class CompanySummarizer:
    """Generates interview preparation summaries per company."""

    def __init__(self, db_client, ai_extractor):
        self.db = db_client
        self.ai = ai_extractor

    def _aggregate_stats(self, posts):
        """Aggregate extraction data across posts."""
        round_types = Counter()
        topics = Counter()
        difficulties = Counter()
        outcomes = Counter()
        questions = []
        tips = []

        for post in posts:
            extraction = post.get('structured_data', {})
            if isinstance(extraction, str):
                try:
                    extraction = json.loads(extraction)
                except (json.JSONDecodeError, TypeError):
                    continue

            for rt in extraction.get('round_types', []):
                round_types[rt] += 1
            for t in extraction.get('topics_asked', []):
                topics[t] += 1
            if extraction.get('difficulty'):
                difficulties[extraction['difficulty']] += 1
            if extraction.get('outcome'):
                outcomes[extraction['outcome']] += 1
            questions.extend(extraction.get('key_questions', []))
            tips.extend(extraction.get('tips', []))

        total_outcomes = sum(outcomes.values())
        success_rate = "N/A"
        if total_outcomes > 0:
            offers = outcomes.get('Offer', 0)
            success_rate = f"{offers}/{total_outcomes} ({offers/total_outcomes*100:.0f}%)"

        return {
            'top_round_types': round_types.most_common(10),
            'top_topics': topics.most_common(15),
            'difficulty_dist': dict(difficulties),
            'outcomes': dict(outcomes),
            'success_rate': success_rate,
            'sample_questions': questions[:20],
            'sample_tips': tips[:15],
        }

    def _format_recent_summaries(self, posts, max_posts=15):
        """Format recent post summaries for the AI prompt."""
        summaries = []
        for post in posts[:max_posts]:
            extraction = post.get('structured_data', {})
            if isinstance(extraction, str):
                try:
                    extraction = json.loads(extraction)
                except (json.JSONDecodeError, TypeError):
                    extraction = {}

            summary = extraction.get('summary', '')
            title = post.get('title', '')
            if summary:
                summaries.append(f"- {title}: {summary}")
            elif title:
                summaries.append(f"- {title}")

        return "\n".join(summaries) if summaries else "No summaries available."

    def generate_company_summary(self, company_name):
        """Generate a comprehensive interview prep guide for a company."""
        print(f"   Generating summary for {company_name}...")

        # Fetch posts tagged with this company
        posts = self.db.get_posts_by_company(company_name)
        if not posts:
            return {
                'company_name': company_name,
                'total_posts': 0,
                'summary_text': f"No interview data found for {company_name}.",
                'interview_patterns': {},
            }

        # Get AI extractions for these posts
        post_ids = [p['id'] for p in posts]
        extractions = {}
        for pid in post_ids:
            result = (
                self.db.client.table('ai_extractions')
                .select('structured_data')
                .eq('post_id', pid)
                .limit(1)
                .execute()
            )
            if result.data:
                extractions[pid] = result.data[0].get('structured_data', {})

        # Merge extractions into posts
        for post in posts:
            post['structured_data'] = extractions.get(post['id'], {})

        stats = self._aggregate_stats(posts)

        # Generate AI summary
        summary_prompt = f"""Based on {len(posts)} interview experience posts about {company_name}, generate a comprehensive interview preparation guide.

Statistics:
- Most common round types: {stats.get('top_round_types', [])}
- Most common topics: {stats.get('top_topics', [])}
- Difficulty distribution: {stats.get('difficulty_dist', {})}
- Success rate: {stats.get('success_rate', 'N/A')}
- Outcomes: {stats.get('outcomes', {})}

Sample questions asked:
{json.dumps(stats.get('sample_questions', [])[:10], indent=2)}

Tips from candidates:
{json.dumps(stats.get('sample_tips', [])[:10], indent=2)}

Recent posts summaries:
{self._format_recent_summaries(posts)}

Generate a guide that includes:
1. Overview of the interview process at {company_name}
2. Common technical topics to prepare
3. Tips from successful candidates
4. What to expect in each round
5. Recommended preparation strategy"""

        try:
            response = self.ai.client.chat.completions.create(
                model=self.ai.model,
                messages=[
                    {"role": "system", "content": SUMMARY_SYSTEM_PROMPT},
                    {"role": "user", "content": summary_prompt},
                ],
                temperature=0.3,
                max_tokens=2000,
            )
            summary_text = response.choices[0].message.content
        except Exception as e:
            print(f"   AI summary generation failed: {e}")
            summary_text = f"Failed to generate AI summary: {e}"

        result = {
            'company_name': company_name,
            'total_posts': len(posts),
            'summary_text': summary_text,
            'interview_patterns': stats,
            'common_topics': [t[0] for t in stats.get('top_topics', [])],
            'difficulty_distribution': stats.get('difficulty_dist', {}),
            'last_updated_at': None,  # Will be set by DB
        }

        # Store in database
        try:
            self.db.upsert_company_summary(result)
        except Exception as e:
            print(f"   Failed to store company summary: {e}")

        return result

    def generate_all_summaries(self, min_posts=3):
        """Generate summaries for all companies with sufficient data."""
        companies = self.db.get_all_companies(min_posts=min_posts)
        results = []

        for company_info in companies:
            company_name = company_info.get('company', company_info.get('tag_value', ''))
            if company_name:
                result = self.generate_company_summary(company_name)
                results.append(result)

        return results
