"""
Quick test of the enhanced scraper with just 2 posts
"""

from enhanced_scraper import EnhancedLeetCodeScraper

def quick_test():
    print("🧪 QUICK TEST OF ENHANCED SCRAPER")
    print("=" * 40)
    
    scraper = EnhancedLeetCodeScraper()
    
    try:
        # Test with just 2 posts
        df = scraper.run_complete_scrape(max_posts=2)
        
        if df is not None and len(df) > 0:
            print("\n✅ SUCCESS! Here's what we extracted:")
            print("=" * 50)
            
            for i, row in df.iterrows():
                print(f"\n🔸 POST #{i+1}")
                print(f"   📍 URL: {row['url']}")
                print(f"   📝 Title: {row['title']}")
                print(f"   👤 Author: {row['author']}")
                print(f"   🕒 Time: {row['timestamp']}")
                print(f"   📏 Content Length: {row['content_length']} characters")
                print(f"   📊 Stats: {row['votes']} votes, {row['comments']} comments, {row['views']} views")
                print(f"   📖 Complete Content:")
                print(f"      {row['complete_content'][:200]}...")
            
            print(f"\n📊 SUMMARY:")
            print(f"   • Total posts: {len(df)}")
            print(f"   • Average content length: {df['content_length'].mean():.0f} chars")
            print(f"   • Posts with substantial content: {len(df[df['content_length'] > 100])}")
            
        else:
            print("❌ No data extracted")
    
    except Exception as e:
        print(f"❌ Error during test: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    quick_test()
