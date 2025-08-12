"""
Simple scraper test with updated selectors using saved HTML
"""

from bs4 import BeautifulSoup
import re
from datetime import datetime

def extract_post_data(post_link):
    """Extract data from a discussion post link element"""
    try:
        # Get the parent container that has all the post info
        post_container = post_link.find_parent('div', class_='flex-none')
        if not post_container:
            return None
        
        post_data = {
            'scraped_at': datetime.now().isoformat(),
            'title': '',
            'author': '',
            'date': '',
            'votes': 0,
            'views': 0,
            'replies': 0,
            'url': '',
            'content_preview': ''
        }
        
        # Extract URL
        href = post_link.get('href', '')
        if href:
            post_data['url'] = f"https://leetcode.com{href}" if href.startswith('/') else href
        
        # Extract title
        title_elem = post_container.find(class_='text-lg font-semibold') or post_container.find('div', class_='text-lg font-semibold')
        if title_elem:
            post_data['title'] = title_elem.get_text().strip()
        
        # Extract author
        author_elem = post_container.find('a', href=lambda x: x and '/u/' in x)
        if author_elem:
            author_text = author_elem.find(class_='text-sm')
            if author_text:
                post_data['author'] = author_text.get_text().strip()
        else:
            # Look for Anonymous User
            anon_elem = post_container.find(string='Anonymous User')
            if anon_elem:
                post_data['author'] = 'Anonymous User'
        
        # Extract date
        date_elem = post_container.find('span', attrs={'data-state': 'closed'})
        if date_elem:
            post_data['date'] = date_elem.get_text().strip()
        
        # Extract content preview
        content_elem = post_container.find(class_='text-base')
        if content_elem:
            post_data['content_preview'] = content_elem.get_text().strip()[:200]
        
        # Extract stats (votes, views, replies)
        stat_spans = post_container.find_all('span')
        for span in stat_spans:
            text = span.get_text().strip()
            if text.isdigit() or 'K' in text or 'k' in text:
                # Check what type of stat this is based on nearby SVG icons
                svg_parent = span.find_parent()
                if svg_parent:
                    svg_elem = svg_parent.find('svg')
                    if svg_elem:
                        icon_class = svg_elem.get('data-icon', '')
                        if icon_class == 'up':
                            post_data['votes'] = convert_number(text)
                        elif icon_class == 'eye':
                            post_data['views'] = convert_number(text)
                        elif icon_class == 'comment':
                            post_data['replies'] = convert_number(text)
        
        return post_data if post_data['title'] else None
        
    except Exception as e:
        print(f"Error extracting post data: {e}")
        return None

def convert_number(text):
    """Convert text like '1.2K' to integer"""
    try:
        text = text.strip().upper()
        if 'K' in text:
            return int(float(text.replace('K', '')) * 1000)
        return int(text)
    except:
        return 0

def test_extraction():
    print("🚀 Testing Data Extraction from Saved HTML")
    print("=" * 60)
    
    try:
        # Read the saved HTML
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find all discussion post links
        post_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
        print(f"📊 Found {len(post_links)} discussion post links")
        
        extracted_posts = []
        
        # Extract data from first 5 posts
        for i, post_link in enumerate(post_links[:5]):
            print(f"\n🔍 Extracting post {i+1}...")
            post_data = extract_post_data(post_link)
            
            if post_data:
                extracted_posts.append(post_data)
                print(f"✅ Title: {post_data['title'][:50]}...")
                print(f"   Author: {post_data['author'] or 'Unknown'}")
                print(f"   Date: {post_data['date'] or 'Unknown'}")
                print(f"   Votes: {post_data['votes']}")
                print(f"   Views: {post_data['views']}")
                print(f"   Replies: {post_data['replies']}")
                print(f"   URL: {post_data['url'][:60]}...")
                if post_data['content_preview']:
                    print(f"   Preview: {post_data['content_preview'][:60]}...")
            else:
                print(f"❌ Failed to extract data from post {i+1}")
        
        print(f"\n📈 Summary:")
        print(f"   Successfully extracted: {len(extracted_posts)} posts")
        
        if extracted_posts:
            print(f"   Average votes: {sum(p['votes'] for p in extracted_posts) / len(extracted_posts):.1f}")
            print(f"   Average views: {sum(p['views'] for p in extracted_posts) / len(extracted_posts):.1f}")
            print(f"   Average replies: {sum(p['replies'] for p in extracted_posts) / len(extracted_posts):.1f}")
            
            # Save sample data
            import json
            with open('analysis/sample_extracted_posts.json', 'w') as f:
                json.dump(extracted_posts, f, indent=2)
            print(f"💾 Sample data saved to analysis/sample_extracted_posts.json")
        
    except FileNotFoundError:
        print("❌ HTML file not found")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_extraction()
