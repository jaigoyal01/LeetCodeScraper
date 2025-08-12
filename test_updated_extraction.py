"""
Updated extraction test with correct structure understanding
"""

from bs4 import BeautifulSoup
import re
from datetime import datetime
import json

def extract_post_data(post_container):
    """Extract data from a discussion post container"""
    try:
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
        
        # Find the main post link
        main_link = post_container.find('a', href=lambda x: x and '/discuss/post/' in x)
        if main_link:
            href = main_link.get('href', '')
            post_data['url'] = f"https://leetcode.com{href}" if href.startswith('/') else href
        
        # Extract title - look for the semibold text
        title_elem = post_container.find('div', class_=lambda x: x and 'font-semibold' in ' '.join(x))
        if title_elem:
            post_data['title'] = title_elem.get_text().strip()
        
        # Extract author - look for username link or Anonymous User
        author_link = post_container.find('a', href=lambda x: x and '/u/' in x)
        if author_link:
            author_elem = author_link.find('div', class_='text-sm')
            if author_elem:
                post_data['author'] = author_elem.get_text().strip()
        else:
            # Look for Anonymous User
            anon_text = post_container.find('div', string='Anonymous User')
            if anon_text:
                post_data['author'] = 'Anonymous User'
        
        # Extract date - look for time spans
        date_spans = post_container.find_all('span', attrs={'data-state': 'closed'})
        if date_spans:
            # Usually the last one is the date
            post_data['date'] = date_spans[-1].get_text().strip()
        
        # Extract content preview - look for base text class
        content_elems = post_container.find_all('div', class_=lambda x: x and 'text-base' in ' '.join(x))
        for elem in content_elems:
            text = elem.get_text().strip()
            if len(text) > 20:  # Skip short text
                post_data['content_preview'] = text[:200]
                break
        
        # Extract stats (votes, views, replies) by looking for spans with numbers near SVG icons
        all_spans = post_container.find_all('span')
        for span in all_spans:
            text = span.get_text().strip()
            if text.replace('.', '').replace('K', '').replace('k', '').isdigit() or ('.' in text and 'K' in text.upper()):
                # Look for nearby SVG to determine what stat this is
                parent = span.parent
                if parent:
                    svg = parent.find('svg')
                    if svg:
                        icon_type = svg.get('data-icon', '')
                        num_value = convert_number(text)
                        if icon_type == 'up':
                            post_data['votes'] = num_value
                        elif icon_type == 'eye':
                            post_data['views'] = num_value  
                        elif icon_type == 'comment':
                            post_data['replies'] = num_value
        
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

def test_updated_extraction():
    print("🚀 Testing Updated Data Extraction")
    print("=" * 60)
    
    try:
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find all flex-none containers that contain discussion posts
        post_containers = soup.find_all('div', class_='flex-none')
        
        # Filter to only those that contain discussion post links
        discussion_containers = []
        for container in post_containers:
            if container.find('a', href=lambda x: x and '/discuss/post/' in x):
                discussion_containers.append(container)
        
        print(f"📊 Found {len(discussion_containers)} discussion post containers")
        
        extracted_posts = []
        
        # Extract data from first 10 posts
        for i, container in enumerate(discussion_containers[:10]):
            print(f"\n🔍 Extracting post {i+1}...")
            post_data = extract_post_data(container)
            
            if post_data:
                extracted_posts.append(post_data)
                print(f"✅ Title: {post_data['title'][:60]}...")
                print(f"   Author: {post_data['author'] or 'Unknown'}")
                print(f"   Date: {post_data['date'] or 'Unknown'}")
                print(f"   Votes: {post_data['votes']}")
                print(f"   Views: {post_data['views']}")
                print(f"   Replies: {post_data['replies']}")
                if post_data['content_preview']:
                    print(f"   Preview: {post_data['content_preview'][:80]}...")
            else:
                print(f"❌ Failed to extract data from post {i+1}")
        
        print(f"\n📈 Summary:")
        print(f"   Successfully extracted: {len(extracted_posts)} posts")
        
        if extracted_posts:
            print(f"   Average votes: {sum(p['votes'] for p in extracted_posts) / len(extracted_posts):.1f}")
            print(f"   Average views: {sum(p['views'] for p in extracted_posts) / len(extracted_posts):.1f}")
            print(f"   Average replies: {sum(p['replies'] for p in extracted_posts) / len(extracted_posts):.1f}")
            
            # Save sample data
            with open('analysis/extracted_posts_updated.json', 'w') as f:
                json.dump(extracted_posts, f, indent=2)
            print(f"💾 Sample data saved to analysis/extracted_posts_updated.json")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_updated_extraction()
