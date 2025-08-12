"""
Display all data extracted from the main LeetCode discussions page
"""

from bs4 import BeautifulSoup
import re
from datetime import datetime

def show_all_fetched_data():
    print("📊 LEETCODE DISCUSSIONS - FETCHED DATA SUMMARY")
    print("=" * 70)
    
    try:
        # Load the saved HTML
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        print(f"📄 HTML Size: {len(html_content):,} characters")
        print(f"⏰ Fetched: August 4, 2025 at 12:54:56")
        print(f"🌐 Source: https://leetcode.com/discuss/")
        
        # Find all discussion posts
        post_containers = soup.find_all('div', class_='flex-none')
        discussion_containers = []
        
        for container in post_containers:
            # Look for discussion post links
            post_link = container.find('a', href=lambda x: x and '/discuss/post/' in x)
            if post_link:
                discussion_containers.append(container)
        
        print(f"\n🎯 TOTAL DISCUSSIONS FOUND: {len(discussion_containers)}")
        
        # Extract data from each post
        posts_data = []
        
        for i, container in enumerate(discussion_containers[:10]):  # Show first 10 posts
            post_data = {}
            
            # Extract title and URL
            post_link = container.find('a', href=lambda x: x and '/discuss/post/' in x)
            if post_link:
                post_data['title'] = post_link.get_text().strip()
                post_data['url'] = post_link.get('href', '')
            
            # Extract author
            author_spans = container.find_all('span')
            for span in author_spans:
                text = span.get_text().strip()
                if text and not text.isdigit() and 'ago' not in text and len(text) > 2:
                    # Skip common non-author text
                    if text not in ['LeetCode', 'Explore', 'Problems', 'Contest', 'Discuss']:
                        post_data['author'] = text
                        break
            
            # Extract date/time
            time_spans = container.find_all('span')
            for span in time_spans:
                text = span.get_text().strip()
                if 'ago' in text or 'hour' in text or 'minute' in text or 'day' in text:
                    post_data['time'] = text
                    break
                # Check for specific date format
                if re.match(r'[A-Z][a-z]{2} \d{2}, \d{4}', text):
                    post_data['time'] = text
                    break
            
            # Extract stats (votes, comments, views)
            stats_spans = container.find_all('span')
            stats = {'votes': 0, 'comments': 0, 'views': 0}
            
            for span in stats_spans:
                text = span.get_text().strip()
                if text.isdigit() or 'K' in text or 'k' in text:
                    # Find parent to get context from nearby SVG
                    parent = span.find_parent()
                    if parent:
                        svg = parent.find('svg')
                        if svg:
                            icon_type = svg.get('data-icon', '')
                            if 'arrow' in icon_type or 'vote' in icon_type:
                                stats['votes'] = text
                            elif 'comment' in icon_type or 'chat' in icon_type:
                                stats['comments'] = text
                            elif 'eye' in icon_type or 'view' in icon_type:
                                stats['views'] = text
            
            post_data.update(stats)
            posts_data.append(post_data)
        
        # Display the data
        print("\n📋 SAMPLE POSTS DATA:")
        print("-" * 70)
        
        for i, post in enumerate(posts_data, 1):
            print(f"\n📌 POST #{i}")
            print(f"   Title: {post.get('title', 'N/A')[:60]}...")
            print(f"   Author: {post.get('author', 'N/A')}")
            print(f"   Time: {post.get('time', 'N/A')}")
            print(f"   Votes: {post.get('votes', 'N/A')}")
            print(f"   Comments: {post.get('comments', 'N/A')}")
            print(f"   Views: {post.get('views', 'N/A')}")
            print(f"   URL: {post.get('url', 'N/A')}")
        
        # Show categories found
        print(f"\n📂 CATEGORIES DETECTED:")
        categories = set()
        for container in discussion_containers:
            # Look for category indicators
            links = container.find_all('a')
            for link in links:
                href = link.get('href', '')
                if '/discuss/' in href and '/post/' not in href:
                    category = href.split('/discuss/')[-1].split('/')[0]
                    if category:
                        categories.add(category)
        
        for cat in sorted(categories):
            print(f"   - {cat}")
        
        # Summary statistics
        print(f"\n📈 SUMMARY STATISTICS:")
        print(f"   Total Posts Scraped: {len(discussion_containers)}")
        print(f"   Posts with Titles: {sum(1 for p in posts_data if p.get('title'))}")
        print(f"   Posts with Authors: {sum(1 for p in posts_data if p.get('author'))}")
        print(f"   Posts with Timestamps: {sum(1 for p in posts_data if p.get('time'))}")
        print(f"   Categories Found: {len(categories)}")
        
        print(f"\n✅ Data extraction completed successfully!")
        print(f"💾 Raw HTML saved in: analysis/page_source_20250804_125456.html")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    show_all_fetched_data()
