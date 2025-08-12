"""
Example usage of the LeetCode Discussion Scraper

This script demonstrates different ways to use the scraper.
"""

from leetcode_scraper import LeetCodeScraper
from config import DISCUSSION_CATEGORIES
import json

def example_basic_usage():
    """Basic example - scrape a few pages from general discussions."""
    
    print("🔥 Example 1: Basic Usage")
    print("=" * 50)
    
    # Initialize scraper (headless=False to see the browser)
    scraper = LeetCodeScraper(headless=True, output_dir="examples")
    
    try:
        # Scrape from general discussions only (2 pages)
        print("📊 Scraping general discussions...")
        posts = scraper.scrape_category('general', max_pages=2)
        
        if posts:
            print(f"✅ Found {len(posts)} posts!")
            
            # Show some examples
            print("\n📋 Sample posts:")
            for i, post in enumerate(posts[:3]):  # Show first 3
                print(f"\n{i+1}. {post.get('title', 'No title')}")
                print(f"   Author: {post.get('author', 'Unknown')}")
                print(f"   Votes: {post.get('votes', 0)}")
                print(f"   Replies: {post.get('replies', 0)}")
            
            # Save data
            scraper.save_data(posts, formats=['json', 'csv'])
            print("\n💾 Data saved to examples/ folder")
            
        else:
            print("❌ No posts found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if scraper.driver:
            scraper.driver.quit()


def example_multiple_categories():
    """Example - scrape from multiple categories."""
    
    print("\n🔥 Example 2: Multiple Categories")
    print("=" * 50)
    
    # Categories to scrape
    target_categories = ['general', 'interview', 'algorithms']
    
    scraper = LeetCodeScraper(headless=True, output_dir="examples_multi")
    
    try:
        print(f"📊 Scraping categories: {target_categories}")
        all_posts = scraper.scrape_all_categories(target_categories, max_pages=1)
        
        if all_posts:
            print(f"✅ Total posts found: {len(all_posts)}")
            
            # Analyze by category
            from collections import Counter
            categories = [post.get('scraped_category', 'unknown') for post in all_posts]
            category_counts = Counter(categories)
            
            print("\n📈 Posts per category:")
            for category, count in category_counts.items():
                print(f"   {category}: {count} posts")
            
            # Save combined data
            scraper.save_data(all_posts, formats=['json', 'csv'])
            print("\n💾 Combined data saved!")
            
        else:
            print("❌ No posts found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if scraper.driver:
            scraper.driver.quit()


def example_data_analysis():
    """Example - analyze scraped data."""
    
    print("\n🔥 Example 3: Data Analysis")
    print("=" * 50)
    
    # First, let's scrape some data
    scraper = LeetCodeScraper(headless=True, output_dir="examples_analysis")
    
    try:
        posts = scraper.scrape_category('general', max_pages=1)
        
        if posts:
            print(f"📊 Analyzing {len(posts)} posts...")
            
            # Basic statistics
            total_votes = sum(post.get('votes', 0) for post in posts)
            total_replies = sum(post.get('replies', 0) for post in posts)
            
            print(f"📈 Statistics:")
            print(f"   Total votes: {total_votes}")
            print(f"   Total replies: {total_replies}")
            print(f"   Average votes per post: {total_votes / len(posts):.1f}")
            print(f"   Average replies per post: {total_replies / len(posts):.1f}")
            
            # Most popular posts
            popular_posts = sorted(posts, key=lambda x: x.get('votes', 0), reverse=True)
            
            print(f"\n🏆 Top 3 most voted posts:")
            for i, post in enumerate(popular_posts[:3]):
                print(f"   {i+1}. {post.get('title', 'No title')[:60]}...")
                print(f"      Votes: {post.get('votes', 0)}, Replies: {post.get('replies', 0)}")
            
            # Authors
            authors = [post.get('author', 'Unknown') for post in posts if post.get('author')]
            unique_authors = set(authors)
            print(f"\n👥 Found {len(unique_authors)} unique authors")
            
            # Save analysis
            analysis = {
                'total_posts': len(posts),
                'total_votes': total_votes,
                'total_replies': total_replies,
                'avg_votes': total_votes / len(posts),
                'avg_replies': total_replies / len(posts),
                'unique_authors': len(unique_authors),
                'top_posts': popular_posts[:5]
            }
            
            with open('examples_analysis/analysis_results.json', 'w') as f:
                json.dump(analysis, f, indent=2, default=str)
            
            print("💾 Analysis saved to analysis_results.json")
            
        else:
            print("❌ No posts to analyze")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if scraper.driver:
            scraper.driver.quit()


def show_available_categories():
    """Show all available categories."""
    
    print("\n📚 Available Categories:")
    print("=" * 50)
    
    for key, url in DISCUSSION_CATEGORIES.items():
        print(f"   {key}: {url}")


if __name__ == "__main__":
    print("🚀 LeetCode Scraper Examples")
    print("=" * 60)
    
    # Show available categories first
    show_available_categories()
    
    # Run examples
    try:
        example_basic_usage()
        example_multiple_categories() 
        example_data_analysis()
        
        print("\n🎉 All examples completed!")
        print("Check the examples/ folders for output files.")
        
    except Exception as e:
        print(f"❌ Examples failed: {e}")
