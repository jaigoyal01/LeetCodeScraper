#!/usr/bin/env python3
"""
Enhanced LeetCode Scraper with Advanced Filtering Options
"""

import argparse
import sys
from datetime import datetime, timedelta
from enhanced_scraper import EnhancedLeetCodeScraper
from config import DISCUSS_URL, get_topic_url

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
  
  # Filter by custom topic
  python scraper_with_filters.py --category system-design --max-posts 15
  
  # Filter by author
  python scraper_with_filters.py --author "LeetCode" --max-posts 5
  
  # Filter by minimum views/votes
  python scraper_with_filters.py --min-views 100 --min-votes 5
  
  # Filter by keywords in title
  python scraper_with_filters.py --keywords "Google,Amazon,System Design"
  
  # Export to specific format
  python scraper_with_filters.py --output-format json --max-posts 15
  
  # Combine multiple filters with multiple categories
  python scraper_with_filters.py --categories "compensation,career" --min-views 50 --keywords "Amazon" --max-posts 10
  
Note: You can use any valid LeetCode topic name with --category or --categories
Common topics: interview-question, system-design, career, compensation, algorithms, database, google, amazon
        """
    )
    
    # Basic options
    parser.add_argument('--max-posts', type=int, default=10,
                       help='Maximum number of posts to scrape (default: 10)')
    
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
    
    # Debug options
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose output')
    
    parser.add_argument('--headless', action='store_true', default=True,
                       help='Run browser in headless mode (default: True)')
    
    return parser.parse_args()

def convert_stat_to_number(stat_str):
    """Convert stat string (like '24.8K') to actual number for comparison"""
    if isinstance(stat_str, (int, float)):
        return stat_str
    
    if isinstance(stat_str, str):
        stat_str = stat_str.strip().upper()
        if stat_str.endswith('K'):
            return float(stat_str[:-1]) * 1000
        elif stat_str.endswith('M'):
            return float(stat_str[:-1]) * 1000000
        elif stat_str.endswith('B'):
            return float(stat_str[:-1]) * 1000000000
        elif stat_str.isdigit():
            return int(stat_str)
    
    return 0

def filter_posts(posts_data, args):
    """Apply all filters to the posts data"""
    if not posts_data:
        return []
    
    filtered_posts = []
    
    print(f"📊 Applying filters to {len(posts_data)} posts...")
    
    for post in posts_data:
        # Keywords filtering
        if args.keywords:
            keywords = [k.strip().lower() for k in args.keywords.split(',')]
            title_lower = post.get('title', '').lower()
            if not any(keyword in title_lower for keyword in keywords):
                if args.verbose:
                    print(f"   ❌ Filtered out (keywords): {post.get('title', '')[:50]}...")
                continue
        
        # Exclude keywords filtering
        if args.exclude_keywords:
            exclude_keywords = [k.strip().lower() for k in args.exclude_keywords.split(',')]
            title_lower = post.get('title', '').lower()
            if any(keyword in title_lower for keyword in exclude_keywords):
                if args.verbose:
                    print(f"   ❌ Filtered out (exclude keywords): {post.get('title', '')[:50]}...")
                continue
        
        # Author filtering
        if args.author and post.get('author', '').lower() != args.author.lower():
            if args.verbose:
                print(f"   ❌ Filtered out (author): {post.get('title', '')[:50]}...")
            continue
        
        # Exclude author filtering
        if args.exclude_author and post.get('author', '').lower() == args.exclude_author.lower():
            if args.verbose:
                print(f"   ❌ Filtered out (exclude author): {post.get('title', '')[:50]}...")
            continue
        
        # Stats filtering
        votes = convert_stat_to_number(post.get('votes', 0))
        views = convert_stat_to_number(post.get('views', 0))
        comments = convert_stat_to_number(post.get('comments', 0))
        
        if votes < args.min_votes:
            if args.verbose:
                print(f"   ❌ Filtered out (min votes {args.min_votes}): {post.get('title', '')[:50]}...")
            continue
        
        if views < args.min_views:
            if args.verbose:
                print(f"   ❌ Filtered out (min views {args.min_views}): {post.get('title', '')[:50]}...")
            continue
        
        if comments < args.min_comments:
            if args.verbose:
                print(f"   ❌ Filtered out (min comments {args.min_comments}): {post.get('title', '')[:50]}...")
            continue
        
        # Content length filtering
        content_length = len(post.get('content', ''))
        if content_length < args.min_content_length:
            if args.verbose:
                print(f"   ❌ Filtered out (min content length {args.min_content_length}): {post.get('title', '')[:50]}...")
            continue
        
        # If we get here, the post passed all filters
        if args.verbose:
            print(f"   ✅ Passed filters: {post.get('title', '')[:50]}...")
        filtered_posts.append(post)
    
    print(f"📊 Filter results: {len(filtered_posts)}/{len(posts_data)} posts passed filters")
    return filtered_posts

def main():
    args = parse_arguments()
    
    print("🚀 LEETCODE SCRAPER WITH ADVANCED FILTERS")
    print("=" * 60)
    
    # Display active filters
    print("\n📋 ACTIVE FILTERS:")
    print(f"   Max posts: {args.max_posts}")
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
    if args.exclude_author:
        print(f"   Exclude author: {args.exclude_author}")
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
    print(f"   Output format: {args.output_format}")
    print()
    
    # Initialize scraper
    all_posts = []
    
    # Handle multiple categories
    if args.categories:
        category_list = [cat.strip() for cat in args.categories.split(',')]
        print(f"🎯 Scraping multiple topics: {', '.join(category_list)}")
        
        for category in category_list:
            scraper_url = get_topic_url(category)
            print(f"📍 Scraping: {category} ({scraper_url})")
            
            scraper = EnhancedLeetCodeScraper(base_url=scraper_url)
            try:
                # Extract fewer posts per category to respect total limit
                posts_per_category = max(1, (args.max_posts * 3) // len(category_list))
                category_posts = scraper.extract_post_list(posts_per_category)
                
                # Add category info to each post
                for post in category_posts:
                    post['source_category'] = category
                
                all_posts.extend(category_posts)
                print(f"   ✅ Found {len(category_posts)} posts from {category}")
                
            except Exception as e:
                print(f"   ❌ Error scraping {category}: {e}")
            finally:
                scraper.close()
        
        print(f"📊 Total posts from all categories: {len(all_posts)}")
        
    # Handle single category or all categories
    elif args.category != 'all':
        scraper_url = get_topic_url(args.category)
        print(f"🎯 Scraping topic: {args.category}")
        print(f"📍 URL: {scraper_url}")
        scraper = EnhancedLeetCodeScraper(base_url=scraper_url)
    else:
        print(f"🎯 Scraping all categories from main page")
        scraper = EnhancedLeetCodeScraper(base_url=DISCUSS_URL)

    try:
        # For multiple categories, we already have posts
        if args.categories:
            posts_data = all_posts
        else:
            # Extract posts for single category or all categories
            extraction_limit = min(args.max_posts * 3, 50)  # Get more posts to filter from
            print(f"📡 Extracting {extraction_limit} posts for filtering...")
            
            posts_data = scraper.extract_post_list(extraction_limit)
        
        if not posts_data:
            print("❌ No posts found!")
            return
        
        # Apply filters
        filtered_posts = filter_posts(posts_data, args)
        
        if not filtered_posts:
            print("❌ No posts passed the filters!")
            return
        
        # Limit to requested number
        final_posts = filtered_posts[:args.max_posts]
        
        print(f"\n🌐 PHASE 2: EXTRACTING COMPLETE CONTENT FOR {len(final_posts)} POSTS")
        print("=" * 60)
        
        # Extract complete content for filtered posts
        try:
            # For multi-category, create a new scraper instance for content extraction
            if args.categories:
                content_scraper = EnhancedLeetCodeScraper()
                content_scraper.extract_complete_content(final_posts)
                content_scraper.close()
            else:
                # For single category, use existing scraper
                scraper.extract_complete_content(final_posts)
            
            complete_posts = final_posts
        except Exception as e:
            print(f"   ❌ Error in batch content extraction: {e}")
            # Still use the posts but with limited content
            for post in final_posts:
                post['complete_content'] = post.get('preview_content', '')
                post['content_length'] = len(post['complete_content'])
            complete_posts = final_posts
        
        # Save results
        from utils import save_to_json, save_to_excel
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = args.output_prefix or "filtered_posts"
        
        saved_files = []
        
        if args.output_format in ['both', 'json']:
            json_file = f"exported_data/{prefix}_{timestamp}.json"
            save_to_json(complete_posts, json_file)
            saved_files.append(json_file)
            print(f"💾 Saved JSON: {json_file}")
        
        if args.output_format in ['both', 'excel']:
            excel_file = f"exported_data/{prefix}_{timestamp}.xlsx"
            save_to_excel(complete_posts, excel_file)
            saved_files.append(excel_file)
            print(f"📊 Saved Excel: {excel_file}")
        
        # Summary
        print(f"\n📊 SCRAPING SUMMARY")
        print("=" * 30)
        print(f"Total posts filtered: {len(complete_posts)}")
        print(f"Average content length: {sum(len(p.get('complete_content', '')) for p in complete_posts) // len(complete_posts) if complete_posts else 0} characters")
        print(f"Files saved: {len(saved_files)}")
        
        print(f"\n✅ Filtering and scraping completed successfully!")
        
    except KeyboardInterrupt:
        print("\n⚠️ Scraping interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during scraping: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Only close scraper if it was created for single category
        if not args.categories and 'scraper' in locals():
            scraper.close()

if __name__ == "__main__":
    main()