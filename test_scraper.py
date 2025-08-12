"""
Test script to run the LeetCode scraper and analyze the data structure.
"""

import json
from datetime import datetime
from leetcode_scraper import LeetCodeScraper
from utils import save_to_json, save_to_csv

def test_scraper():
    """Test the scraper with a small sample to understand data structure."""
    
    print("🚀 Starting LeetCode Discussion Scraper Test...")
    print("=" * 60)
    
    # Initialize scraper with limited pages for testing
    scraper = LeetCodeScraper(headless=False, output_dir="test_data")  # headless=False to see what's happening
    
    try:
        # Test with just one category first
        print("📊 Testing with 'general' category (1 page only)...")
        from config import DISCUSSION_CATEGORIES
        scraper.setup_driver()
        test_data = scraper.scrape_category('general', DISCUSSION_CATEGORIES['general'], max_pages=1)
        
        if test_data:
            print(f"✅ Successfully scraped {len(test_data)} posts!")
            print("\n📋 Sample post structure:")
            print("-" * 40)
            
            # Show first post structure
            if len(test_data) > 0:
                sample_post = test_data[0]
                for key, value in sample_post.items():
                    print(f"{key}: {str(value)[:100]}{'...' if len(str(value)) > 100 else ''}")
            
            print("\n💾 Saving test data...")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Save to JSON
            json_file = f"test_data/test_sample_{timestamp}.json"
            save_to_json(test_data, json_file)
            print(f"📄 JSON saved: {json_file}")
            
            # Save to CSV 
            csv_file = f"test_data/test_sample_{timestamp}.csv"
            save_to_csv(test_data, csv_file)
            print(f"📊 CSV saved: {csv_file}")
            
            # Print summary
            print(f"\n📈 Summary:")
            print(f"   Total posts: {len(test_data)}")
            print(f"   Categories found: {set(post.get('scraped_category', 'unknown') for post in test_data)}")
            print(f"   Authors found: {len(set(post.get('author', 'unknown') for post in test_data))}")
            
        else:
            print("❌ No data scraped. Possible issues:")
            print("   - Website structure may have changed")
            print("   - JavaScript content not loading properly")
            print("   - Need to update CSS selectors")
            print("   - Rate limiting or blocking")
            
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        
    finally:
        scraper.close_driver()
        print("🔒 Browser closed.")

def analyze_website_structure():
    """Analyze the current structure of LeetCode discussions."""
    
    print("\n🔍 Analyzing LeetCode website structure...")
    print("=" * 60)
    
    scraper = LeetCodeScraper(headless=False, output_dir="analysis")
    
    try:
        scraper.setup_driver()
        
        # Go to main discuss page
        url = "https://leetcode.com/discuss/"
        print(f"🌐 Loading: {url}")
        scraper.driver.get(url)
        scraper.wait_for_page_load()
        
        # Wait a bit more for JavaScript
        print("⏳ Waiting for JavaScript content to load...")
        time.sleep(5)
        
        # Save page source for analysis
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        html_file = f"analysis/page_source_{timestamp}.html"
        
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(scraper.driver.page_source)
        
        print(f"📄 Page source saved: {html_file}")
        print("💡 You can analyze this file to understand the current structure")
        
        # Try to find discussion elements
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
        
        # Look for potential discussion containers
        potential_selectors = [
            "[data-testid*='discussion']",
            "[data-cy*='discussion']", 
            "div[class*='discuss']",
            "div[class*='topic']",
            "article",
            ".topic",
            "a[href*='/discuss/']"
        ]
        
        print("\n🔎 Potential discussion elements found:")
        for selector in potential_selectors:
            elements = soup.select(selector)
            if elements:
                print(f"   ✅ {selector}: {len(elements)} elements")
            else:
                print(f"   ❌ {selector}: 0 elements")
        
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        
    finally:
        scraper.close_driver()

if __name__ == "__main__":
    import time
    
    # First analyze the website structure
    analyze_website_structure()
    
    time.sleep(2)
    
    # Then test the scraper
    test_scraper()
    
    print("\n🎉 Testing completed!")
    print("Check the generated files to see the scraped data structure.")
