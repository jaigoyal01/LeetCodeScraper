#!/usr/bin/env python3
"""
Enhanced LeetCode Scraper with Advanced Filtering Options
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
from enhanced_scraper import EnhancedLeetCodeScraper
from config import DISCUSS_URL, get_topic_url
from utils import save_to_json, save_to_excel, setup_output_directory, convert_stat_to_number

def parse_arguments():
    """Parse command line arguments for filtering options"""
    parser = argparse.ArgumentParser(
        description="LeetCode Discussion Scraper with Advanced Filters",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage - scrape 10 posts
  python scraper_with_filters.py --max-posts 10

  # Filter by single topic
  python scraper_with_filters.py --category interview-question --max-posts 20

  # Filter by multiple topics
  python scraper_with_filters.py --categories "interview-question,career,google" --max-posts 30

  # Use GraphQL API for faster scraping
  python scraper_with_filters.py --scrape-method graphql --max-posts 50

  # Scrape with database storage
  python scraper_with_filters.py --max-posts 20 --use-db

  # Auto-tag posts with company/role detection
  python scraper_with_filters.py --max-posts 20 --tag --company Google

  # AI-powered structured extraction
  python scraper_with_filters.py --max-posts 10 --ai-extract --use-db

  # Generate company interview prep guide
  python scraper_with_filters.py --summarize-company Google

  # Combine multiple filters with multiple categories
  python scraper_with_filters.py --categories "compensation,career" --min-views 50 --keywords "Amazon" --max-posts 10

Note: You can use any valid LeetCode topic name with --category or --categories
Common topics: interview-question, system-design, career, compensation, algorithms, database, google, amazon
        """
    )

    # Basic options
    parser.add_argument('--max-posts', type=int, default=10,
                       help='Maximum number of posts to scrape (default: 10)')

    # Scraping method
    parser.add_argument('--scrape-method', choices=['selenium', 'graphql', 'auto'], default='auto',
                       help='Scraping method: selenium (browser), graphql (API), auto (try graphql, fallback to selenium)')

    # Category filtering
    parser.add_argument('--category', type=str, default='all',
                       help='Discussion topic to scrape (e.g., interview-question, system-design, career, etc.) or "all" for main page')

    parser.add_argument('--categories', type=str,
                       help='Comma-separated list of topics to scrape (e.g., "interview-question,career,google")')

    # Content filtering
    parser.add_argument('--keywords', type=str,
                       help='Comma-separated keywords to filter by title (e.g., "Google,Amazon,Interview")')

    parser.add_argument('--exclude-keywords', type=str,
                       help='Comma-separated keywords to exclude from titles')

    # Author filtering
    parser.add_argument('--author', type=str,
                       help='Filter by specific author name')

    parser.add_argument('--exclude-author', type=str,
                       help='Exclude posts by specific author')

    # Stats filtering
    parser.add_argument('--min-votes', type=int, default=0,
                       help='Minimum number of votes (default: 0)')

    parser.add_argument('--min-views', type=int, default=0,
                       help='Minimum number of views (default: 0)')

    parser.add_argument('--min-comments', type=int, default=0,
                       help='Minimum number of comments (default: 0)')

    # Time filtering
    parser.add_argument('--max-age-days', type=int,
                       help='Maximum age of posts in days (e.g., 7 for posts from last week)')

    # Content length filtering
    parser.add_argument('--min-content-length', type=int, default=0,
                       help='Minimum content length in characters (default: 0)')

    # Output options
    parser.add_argument('--output-format', choices=['both', 'json', 'excel'], default='both',
                       help='Output format (default: both)')

    parser.add_argument('--output-prefix', type=str,
                       help='Custom prefix for output files')

    # Database options
    parser.add_argument('--use-db', action='store_true', default=False,
                       help='Store results in Supabase database')

    parser.add_argument('--db-only', action='store_true', default=False,
                       help='Store to database only, skip file export')

    parser.add_argument('--force-rescrape', action='store_true', default=False,
                       help='Re-scrape posts even if already in database')

    parser.add_argument('--incremental', action='store_true', default=False,
                       help='Skip posts already in database (incremental scraping)')

    # Tagging options
    parser.add_argument('--tag', action='store_true', default=False,
                       help='Auto-detect companies, roles, round types, and topics')

    parser.add_argument('--company', type=str,
                       help='Filter results by detected company name (e.g., "Google")')

    # AI extraction options
    parser.add_argument('--ai-extract', action='store_true', default=False,
                       help='Use OpenAI to extract structured interview data from posts')

    parser.add_argument('--summarize-company', type=str,
                       help='Generate interview prep guide for a specific company')

    parser.add_argument('--summarize-all', action='store_true', default=False,
                       help='Generate summaries for all companies with 3+ posts')

    parser.add_argument('--ai-model', type=str, default='gpt-4o-mini',
                       help='OpenAI model to use (default: gpt-4o-mini)')

    # Debug options
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose output')

    parser.add_argument('--headless', action='store_true', default=True,
                       help='Run browser in headless mode (default: True)')

    return parser.parse_args()


def filter_posts(posts_data, args):
    """Apply all filters to the posts data"""
    if not posts_data:
        return []

    filtered_posts = []

    print(f"   Applying filters to {len(posts_data)} posts...")

    for post in posts_data:
        # Keywords filtering
        if args.keywords:
            keywords = [k.strip().lower() for k in args.keywords.split(',')]
            title_lower = post.get('title', '').lower()
            if not any(keyword in title_lower for keyword in keywords):
                if args.verbose:
                    print(f"   Filtered out (keywords): {post.get('title', '')[:50]}...")
                continue

        # Exclude keywords filtering
        if args.exclude_keywords:
            exclude_keywords = [k.strip().lower() for k in args.exclude_keywords.split(',')]
            title_lower = post.get('title', '').lower()
            if any(keyword in title_lower for keyword in exclude_keywords):
                if args.verbose:
                    print(f"   Filtered out (exclude keywords): {post.get('title', '')[:50]}...")
                continue

        # Author filtering
        if args.author and post.get('author', '').lower() != args.author.lower():
            if args.verbose:
                print(f"   Filtered out (author): {post.get('title', '')[:50]}...")
            continue

        # Exclude author filtering
        if args.exclude_author and post.get('author', '').lower() == args.exclude_author.lower():
            if args.verbose:
                print(f"   Filtered out (exclude author): {post.get('title', '')[:50]}...")
            continue

        # Stats filtering
        votes = convert_stat_to_number(post.get('votes', 0))
        views = convert_stat_to_number(post.get('views', 0))
        comments = convert_stat_to_number(post.get('comments', 0))

        if votes < args.min_votes:
            if args.verbose:
                print(f"   Filtered out (min votes {args.min_votes}): {post.get('title', '')[:50]}...")
            continue

        if views < args.min_views:
            if args.verbose:
                print(f"   Filtered out (min views {args.min_views}): {post.get('title', '')[:50]}...")
            continue

        if comments < args.min_comments:
            if args.verbose:
                print(f"   Filtered out (min comments {args.min_comments}): {post.get('title', '')[:50]}...")
            continue

        # Content length filtering
        content_length = len(post.get('content', ''))
        if content_length < args.min_content_length:
            if args.verbose:
                print(f"   Filtered out (min content length {args.min_content_length}): {post.get('title', '')[:50]}...")
            continue

        # If we get here, the post passed all filters
        if args.verbose:
            print(f"   Passed filters: {post.get('title', '')[:50]}...")
        filtered_posts.append(post)

    print(f"   Filter results: {len(filtered_posts)}/{len(posts_data)} posts passed filters")
    return filtered_posts


def scrape_with_graphql(args, category_slug=""):
    """Scrape posts using GraphQL API."""
    from graphql_client import LeetCodeGraphQLClient
    client = LeetCodeGraphQLClient()
    posts = client.fetch_all_topics(category_slug=category_slug, max_posts=args.max_posts * 3)
    return posts, client


def scrape_with_selenium(args, base_url, extraction_limit):
    """Scrape posts using Selenium browser."""
    scraper = EnhancedLeetCodeScraper(base_url=base_url)
    posts = scraper.extract_post_list(extraction_limit)
    return posts, scraper


def scrape_posts(args):
    """Scrape posts using the selected method. Returns (posts_data, content_fetcher)."""
    method = args.scrape_method
    all_posts = []
    content_fetcher = None  # Will hold either scraper or graphql client

    # Determine categories to scrape
    if args.categories:
        category_list = [cat.strip() for cat in args.categories.split(',')]
    elif args.category != 'all':
        category_list = [args.category]
    else:
        category_list = [""]  # Empty string = main page

    print(f"   Scraping method: {method}")
    if category_list != [""]:
        print(f"   Categories: {', '.join(category_list)}")

    for category in category_list:
        category_slug = category
        posts_per_cat = max(1, (args.max_posts * 3) // len(category_list))

        if method in ('graphql', 'auto'):
            try:
                print(f"   Trying GraphQL for '{category or 'all'}'...")
                from graphql_client import LeetCodeGraphQLClient
                client = LeetCodeGraphQLClient()
                posts = client.fetch_all_topics(category_slug=category_slug, max_posts=posts_per_cat)
                if posts:
                    for p in posts:
                        p['source_category'] = category
                    all_posts.extend(posts)
                    content_fetcher = ('graphql', client)
                    print(f"   GraphQL: got {len(posts)} posts from '{category or 'all'}'")
                    continue
                elif method == 'graphql':
                    print(f"   GraphQL returned no posts for '{category or 'all'}'")
                    continue
                else:
                    print(f"   GraphQL failed, falling back to Selenium...")
            except Exception as e:
                if method == 'graphql':
                    print(f"   GraphQL error: {e}")
                    continue
                print(f"   GraphQL failed ({e}), falling back to Selenium...")

        # Selenium path
        if category:
            base_url = get_topic_url(category)
        else:
            base_url = DISCUSS_URL

        print(f"   Selenium scraping '{category or 'all'}' ({base_url})...")
        scraper = EnhancedLeetCodeScraper(base_url=base_url)
        try:
            posts = scraper.extract_post_list(posts_per_cat)
            for p in posts:
                p['source_category'] = category
            all_posts.extend(posts)
            content_fetcher = ('selenium', scraper)
            print(f"   Selenium: got {len(posts)} posts from '{category or 'all'}'")
        except Exception as e:
            print(f"   Error scraping '{category}': {e}")
        finally:
            if len(category_list) > 1:
                scraper.close()

    return all_posts, content_fetcher


def extract_content(posts, content_fetcher, args):
    """Extract complete content for posts using the appropriate method."""
    if not posts:
        return posts

    print(f"\n   PHASE 2: EXTRACTING COMPLETE CONTENT FOR {len(posts)} POSTS")
    print("   " + "=" * 60)

    fetcher_type, fetcher = content_fetcher if content_fetcher else (None, None)

    if fetcher_type == 'graphql':
        # GraphQL content fetch is unreliable, use Selenium for full content
        print(f"   Using Selenium for content extraction...")
        scraper = EnhancedLeetCodeScraper()
        try:
            scraper.extract_complete_content(posts)
        finally:
            scraper.close()
        return posts
    elif fetcher_type == 'selenium':
        fetcher.extract_complete_content(posts)
        return posts
    else:
        # Create a new Selenium scraper for content extraction
        scraper = EnhancedLeetCodeScraper()
        try:
            scraper.extract_complete_content(posts)
        finally:
            scraper.close()
        return posts


def main():
    args = parse_arguments()

    print("LEETCODE SCRAPER WITH ADVANCED FILTERS")
    print("=" * 60)

    # --- Handle summary-only commands (no scraping needed) ---
    if args.summarize_company:
        try:
            from db import DatabaseClient
            from ai_extractor import AIExtractor
            from summarizer import CompanySummarizer
            db_client = DatabaseClient()
            ai = AIExtractor()
            summarizer = CompanySummarizer(db_client, ai)
            result = summarizer.generate_company_summary(args.summarize_company)
            print(json.dumps(result, indent=2, default=str))
        except ImportError as e:
            print(f"   Missing dependency for summarization: {e}")
            print("   Install with: pip install supabase openai pydantic")
        except Exception as e:
            print(f"   Error generating summary: {e}")
        return

    if args.summarize_all:
        try:
            from db import DatabaseClient
            from ai_extractor import AIExtractor
            from summarizer import CompanySummarizer
            db_client = DatabaseClient()
            ai = AIExtractor()
            summarizer = CompanySummarizer(db_client, ai)
            summaries = summarizer.generate_all_summaries(min_posts=3)
            for s in summaries:
                print(f"\n{'=' * 40}")
                print(json.dumps(s, indent=2, default=str))
        except ImportError as e:
            print(f"   Missing dependency: {e}")
        except Exception as e:
            print(f"   Error: {e}")
        return

    # --- Initialize optional services ---
    # Auto-enable incremental when using DB (skip already-scraped posts)
    if args.use_db and not args.force_rescrape:
        args.incremental = True

    db_client = None
    if args.use_db or args.db_only or args.incremental:
        try:
            from db import DatabaseClient
            db_client = DatabaseClient()
            run_id = db_client.create_scrape_run(
                method=args.scrape_method,
                categories=args.categories or args.category,
                filters=vars(args)
            )
            print(f"   Database connected. Scrape run: {run_id}")
        except ImportError:
            print("   supabase package not installed. Install with: pip install supabase python-dotenv")
            print("   Continuing without database...")
        except Exception as e:
            print(f"   Database connection failed: {e}")
            print("   Continuing without database...")

    # --- Display active filters ---
    print(f"\n   ACTIVE FILTERS:")
    print(f"   Max posts: {args.max_posts}")
    print(f"   Scrape method: {args.scrape_method}")
    if args.categories:
        print(f"   Categories: {args.categories}")
    else:
        print(f"   Category: {args.category}")
    if args.keywords:
        print(f"   Keywords: {args.keywords}")
    if args.exclude_keywords:
        print(f"   Exclude keywords: {args.exclude_keywords}")
    if args.author:
        print(f"   Author: {args.author}")
    if args.min_votes > 0:
        print(f"   Min votes: {args.min_votes}")
    if args.min_views > 0:
        print(f"   Min views: {args.min_views}")
    if args.min_comments > 0:
        print(f"   Min comments: {args.min_comments}")
    if args.min_content_length > 0:
        print(f"   Min content length: {args.min_content_length}")
    if args.max_age_days:
        print(f"   Max age: {args.max_age_days} days")
    if args.tag or args.company:
        print(f"   Tagging: enabled")
    if args.company:
        print(f"   Company filter: {args.company}")
    if args.ai_extract:
        print(f"   AI extraction: enabled (model: {args.ai_model})")
    print(f"   Output format: {args.output_format}")
    print()

    content_fetcher = None
    try:
        # --- Step 1: Scrape posts (use keyword search when keywords provided) ---
        if args.keywords and args.scrape_method in ('graphql', 'auto'):
            try:
                from graphql_client import LeetCodeGraphQLClient
                client = LeetCodeGraphQLClient()
                posts_data = client.search_posts(
                    args.keywords,
                    max_posts=args.max_posts * 3,
                    category=args.category if args.category != 'all' else '',
                    sort_newest=True,
                )
                content_fetcher = ('graphql', client)
                print(f"   Keyword search via GraphQL: {len(posts_data)} posts found")
            except Exception as e:
                print(f"   GraphQL keyword search failed ({e}), falling back to scrape+filter...")
                posts_data, content_fetcher = scrape_posts(args)
        else:
            posts_data, content_fetcher = scrape_posts(args)

        if not posts_data:
            print("   No posts found!")
            return

        # --- Step 2: Filter ---
        filtered_posts = filter_posts(posts_data, args)

        if not filtered_posts:
            print("   No posts passed the filters!")
            return

        # Limit to requested number
        final_posts = filtered_posts[:args.max_posts]

        # --- Step 3: Incremental dedup ---
        if args.incremental and db_client:
            from utils import extract_post_id_from_url
            existing_ids = db_client.get_existing_post_ids([p['url'] for p in final_posts])
            before_count = len(final_posts)
            final_posts = [p for p in final_posts if extract_post_id_from_url(p['url']) not in existing_ids]
            skipped = before_count - len(final_posts)
            if skipped:
                print(f"   Incremental: skipped {skipped} already-scraped posts")
            if not final_posts:
                print("   All posts already in database. Nothing new to scrape.")
                return

        # --- Step 4: Extract complete content ---
        complete_posts = extract_content(final_posts, content_fetcher, args)

        # --- Step 4.5: Save posts to DB early (so tags/AI can reference them) ---
        if db_client:
            try:
                early_stats = db_client.batch_upsert_posts(complete_posts)
                print(f"   Database (early save): {early_stats.get('new', 0)} new, {early_stats.get('updated', 0)} updated")
            except Exception as e:
                print(f"   Database early save error: {e}")

        # --- Step 5: Tag ---
        if args.tag or args.company:
            try:
                from tagging import PostTagger
                tagger = PostTagger()
                for post in complete_posts:
                    tagger.tag_post(post)
                print(f"   Tagged {len(complete_posts)} posts")

                # Persist tags to DB
                if db_client:
                    from utils import extract_post_id_from_url
                    for post in complete_posts:
                        pid = extract_post_id_from_url(post.get('url', ''))
                        if not pid:
                            continue
                        existing = db_client.client.table('posts').select('id').eq('leetcode_post_id', pid).execute()
                        if not existing.data:
                            continue
                        post_uuid = existing.data[0]['id']
                        all_tags = []
                        for tag_list_key in ('companies', 'round_types', 'roles', 'topics'):
                            for tag in post.get(tag_list_key, []):
                                all_tags.append({
                                    'tag_type': tag['tag_type'],
                                    'tag_value': tag['tag_value'],
                                    'confidence': tag.get('confidence', 1.0),
                                    'source': 'keyword_match',
                                })
                        if all_tags:
                            db_client.store_tags(post_uuid, all_tags)
                    print(f"   Persisted tags to database")

                # Filter by company if specified
                if args.company:
                    company_lower = args.company.lower()
                    complete_posts = [
                        p for p in complete_posts
                        if any(c['name'].lower() == company_lower for c in p.get('companies', []))
                    ]
                    print(f"   Company filter '{args.company}': {len(complete_posts)} posts matched")
                    if not complete_posts:
                        print(f"   No posts found for company '{args.company}'")
                        return
            except ImportError:
                print("   tagging module not available, skipping...")

        # --- Step 6: AI extraction ---
        if args.ai_extract:
            try:
                from ai_extractor import AIExtractor
                ai = AIExtractor()
                complete_posts = ai.batch_extract(complete_posts, db_client)
                print(f"   AI extraction complete for {len(complete_posts)} posts")
            except ImportError:
                print("   openai/pydantic not installed. Install with: pip install openai pydantic")
            except Exception as e:
                print(f"   AI extraction error: {e}")

        # --- Step 7: Save results ---
        setup_output_directory("exported_data")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = args.output_prefix or "filtered_posts"
        saved_files = []

        if not args.db_only:
            if args.output_format in ['both', 'json']:
                json_file = f"exported_data/{prefix}_{timestamp}.json"
                save_to_json(complete_posts, json_file)
                saved_files.append(json_file)

            if args.output_format in ['both', 'excel']:
                excel_file = f"exported_data/{prefix}_{timestamp}.xlsx"
                save_to_excel(complete_posts, excel_file)
                saved_files.append(excel_file)

        # Save to database
        if db_client:
            try:
                stats = db_client.batch_upsert_posts(complete_posts)
                print(f"   Database: {stats.get('new', 0)} new, {stats.get('updated', 0)} updated, {stats.get('skipped', 0)} skipped")
                if 'run_id' in locals():
                    db_client.complete_scrape_run(run_id, stats)
            except Exception as e:
                print(f"   Database save error: {e}")

        # --- Summary ---
        print(f"\n   SCRAPING SUMMARY")
        print("   " + "=" * 30)
        print(f"   Total posts: {len(complete_posts)}")
        if complete_posts:
            avg_len = sum(len(p.get('complete_content', '')) for p in complete_posts) // len(complete_posts)
            print(f"   Average content length: {avg_len} characters")
        if saved_files:
            print(f"   Files saved: {', '.join(saved_files)}")
        if db_client:
            print(f"   Saved to database: yes")

        print(f"\n   Completed successfully!")

    except KeyboardInterrupt:
        print("\n   Scraping interrupted by user")
    except Exception as e:
        print(f"\n   Error during scraping: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up content fetcher
        if content_fetcher:
            fetcher_type, fetcher = content_fetcher
            if fetcher_type == 'selenium' and hasattr(fetcher, 'close'):
                fetcher.close()

if __name__ == "__main__":
    main()
