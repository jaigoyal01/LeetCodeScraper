"""
Enhanced LeetCode scraper that extracts complete post content from individual post pages
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import pandas as pd
from datetime import datetime
import json

class EnhancedLeetCodeScraper:
    def __init__(self):
        self.setup_driver()
        
    def setup_driver(self):
        """Setup Chrome driver with options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 20)
    
    def extract_post_list(self, max_posts=10):
        """Extract post list from discussions page"""
        print(f"🌐 PHASE 1: EXTRACTING POST LIST")
        print("=" * 50)
        
        try:
            print("📡 Loading LeetCode discussions page...")
            self.driver.get("https://leetcode.com/discuss/")
            
            # Wait for posts to load
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-state="closed"]')))
            time.sleep(3)
            
            # Get page source and parse
            html_content = self.driver.page_source
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find post containers - use a different approach
            # Look directly for post links instead of containers
            post_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
            print(f"📊 Found {len(post_links)} post links")
            
            posts_data = []
            
            for i, title_link in enumerate(post_links[:max_posts], 1):
                print(f"🔍 Processing post {i}/{min(max_posts, len(post_links))}")
                
                post_data = {}
                
                # Extract URL
                post_data['url'] = 'https://leetcode.com' + title_link.get('href')
                
                # Extract title, author, timestamp from the link text
                full_text = title_link.get_text().strip()
                
                # The text format is usually: "AuthorTimestampTitlePreview..."
                # Split by timestamp indicator
                import re
                
                # Extract timestamp first
                time_match = re.search(r'(\d+\s*(?:second|minute|hour|day|week|month|year)s?\s*ago)', full_text)
                if time_match:
                    post_data['timestamp'] = time_match.group(1)
                    # Split text at timestamp to separate author and title
                    parts = full_text.split(time_match.group(1), 1)
                    author_part = parts[0].strip()
                    title_part = parts[1].strip() if len(parts) > 1 else ''
                else:
                    # Look for just "ago" pattern
                    if 'ago' in full_text:
                        words = full_text.split()
                        ago_index = -1
                        for j, word in enumerate(words):
                            if 'ago' in word:
                                ago_index = j
                                break
                        
                        if ago_index >= 0:
                            post_data['timestamp'] = ' '.join(words[max(0, ago_index-2):ago_index+1])
                            author_part = ' '.join(words[:max(0, ago_index-2)])
                            title_part = ' '.join(words[ago_index+1:])
                        else:
                            author_part = ''
                            title_part = full_text
                            post_data['timestamp'] = 'Unknown'
                    else:
                        author_part = ''
                        title_part = full_text
                        post_data['timestamp'] = 'Unknown'
                
                # Clean up author
                if 'User' in author_part:
                    author_part = author_part.replace('User', '').strip()
                post_data['author'] = author_part if author_part else 'Anonymous'
                
                # Clean up title (remove preview text if it's truncated)
                if '...' in title_part:
                    title_part = title_part.split('...')[0].strip()
                post_data['title'] = title_part[:100] if title_part else f"Post {i}"
                
                # Extract stats (votes, comments, views) - try to find from surrounding elements
                # Since we only have the link, we'll set defaults and try to find stats later
                post_data['votes'] = 0
                post_data['comments'] = 0
                post_data['views'] = 0
                
                # Try to find stats in parent container if available
                parent = title_link.find_parent()
                if parent:
                    stats_text = parent.get_text()
                    
                    # Extract votes (look for numbers followed by vote-related text)
                    vote_match = re.search(r'(\d+)\s*(?:vote|like)', stats_text, re.IGNORECASE)
                    post_data['votes'] = int(vote_match.group(1)) if vote_match else 0
                    
                    # Extract comments
                    comment_match = re.search(r'(\d+)\s*(?:comment|reply|replies)', stats_text, re.IGNORECASE)
                    post_data['comments'] = int(comment_match.group(1)) if comment_match else 0
                    
                    # Extract views
                    view_match = re.search(r'(\d+)\s*(?:view)', stats_text, re.IGNORECASE)
                    post_data['views'] = int(view_match.group(1)) if view_match else 0
                
                # Add preview content - try to find from parent container
                post_data['preview_content'] = ''
                if parent:
                    preview_div = parent.find('div', class_='text-sd-muted-foreground line-clamp-2 text-base')
                    if preview_div:
                        post_data['preview_content'] = preview_div.get_text().strip()
                
                posts_data.append(post_data)
                
                print(f"   ✅ Title: {post_data['title'][:50]}...")
                print(f"   👤 Author: {post_data['author']}")
                print(f"   🕒 Time: {post_data['timestamp']}")
                print(f"   📊 Stats: {post_data['votes']} votes, {post_data['comments']} comments, {post_data['views']} views")
            
            return posts_data
            
        except Exception as e:
            print(f"❌ Error in phase 1: {e}")
            return []
    
    def extract_complete_content(self, posts_data):
        """Extract complete content from individual post pages"""
        print(f"\n🌐 PHASE 2: EXTRACTING COMPLETE CONTENT")
        print("=" * 50)
        
        for i, post in enumerate(posts_data, 1):
            print(f"\n🔍 Processing post {i}/{len(posts_data)}: {post['title'][:50]}...")
            
            try:
                # Load individual post page
                self.driver.get(post['url'])
                time.sleep(3)  # Wait for content to load
                
                # Parse the page
                html_content = self.driver.page_source
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Look for the complete content div
                complete_content_div = soup.find('div', class_='mYe_l TAIHK')
                
                if complete_content_div:
                    complete_content = complete_content_div.get_text().strip()
                    post['complete_content'] = complete_content
                    post['content_length'] = len(complete_content)
                    print(f"   ✅ Extracted complete content: {len(complete_content)} characters")
                    print(f"   📝 Preview: {complete_content[:100]}...")
                else:
                    print(f"   ❌ No complete content found for this post")
                    post['complete_content'] = post.get('preview_content', '')
                    post['content_length'] = len(post['complete_content'])
                
                # Add small delay between requests
                time.sleep(1)
                
            except Exception as e:
                print(f"   ❌ Error extracting content: {e}")
                post['complete_content'] = post.get('preview_content', '')
                post['content_length'] = len(post['complete_content'])
        
        return posts_data
    
    def save_data(self, posts_data, format='both'):
        """Save scraped data to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create DataFrame
        df = pd.DataFrame(posts_data)
        
        if format in ['json', 'both']:
            json_filename = f'exported_data/complete_posts_{timestamp}.json'
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(posts_data, f, indent=2, ensure_ascii=False)
            print(f"💾 Saved JSON: {json_filename}")
        
        if format in ['excel', 'both']:
            excel_filename = f'exported_data/complete_posts_{timestamp}.xlsx'
            df.to_excel(excel_filename, index=False, engine='openpyxl')
            print(f"📊 Saved Excel: {excel_filename}")
        
        return df
    
    def run_complete_scrape(self, max_posts=10):
        """Run the complete two-phase scraping process"""
        print("🚀 STARTING ENHANCED LEETCODE SCRAPER")
        print("=" * 60)
        
        try:
            # Phase 1: Extract post list
            posts_data = self.extract_post_list(max_posts)
            
            if not posts_data:
                print("❌ No posts found in phase 1")
                return None
            
            # Phase 2: Extract complete content
            posts_data = self.extract_complete_content(posts_data)
            
            # Save data
            df = self.save_data(posts_data)
            
            # Print summary
            print(f"\n📊 SCRAPING SUMMARY")
            print("=" * 30)
            print(f"Total posts processed: {len(posts_data)}")
            print(f"Average content length: {df['content_length'].mean():.0f} characters")
            print(f"Max content length: {df['content_length'].max()} characters")
            print(f"Posts with substantial content (>100 chars): {len(df[df['content_length'] > 100])}")
            
            return df
            
        except Exception as e:
            print(f"❌ Error in complete scrape: {e}")
            return None
    
    def close(self):
        """Close the driver"""
        if hasattr(self, 'driver'):
            self.driver.quit()

def main():
    scraper = EnhancedLeetCodeScraper()
    
    try:
        # Run the complete scraping process
        df = scraper.run_complete_scrape(max_posts=5)  # Start with 5 posts for testing
        
        if df is not None:
            print("\n✅ Scraping completed successfully!")
            print("\nFirst few rows:")
            print(df[['title', 'author', 'content_length']].head())
        
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
