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
import re

from config import DISCUSS_URL, SELENIUM_SETTINGS, USER_AGENT, OUTPUT_DIR
from utils import setup_output_directory, save_to_json, save_to_excel, generate_filename

class EnhancedLeetCodeScraper:
    def __init__(self, base_url=None):
        self.base_url = base_url or DISCUSS_URL
        self.setup_driver()
        
    def setup_driver(self):
        """Setup Chrome driver with options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless" if SELENIUM_SETTINGS["headless"] else "")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument(f"--user-agent={USER_AGENT}")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, SELENIUM_SETTINGS["wait_timeout"])
    
    def extract_precise_metadata(self, container, link):
        """Extract metadata with precise HTML structure analysis"""
        metadata = {
            'url': 'https://leetcode.com' + link.get('href', ''),
            'title': '',
            'author': '',
            'timestamp': '',
            'votes': 0,
            'comments': 0,
            'views': 0,
            'preview_content': ''
        }
        
        try:
            # Method 1: Look for title in EXACT element with precise title classes
            title_element = container.find('div', class_=lambda x: x and all(
                cls in x for cls in ['text-sd-foreground', 'line-clamp-1', 'whitespace-normal', 'text-lg', 'font-semibold']
            ))
            
            if title_element:
                metadata['title'] = title_element.get_text(strip=True)
                print(f"   📰 Found exact title: '{metadata['title']}'")
            else:
                # Fallback: look for any element with font-semibold and text-lg
                title_element = container.find(['div', 'span'], class_=lambda x: x and 
                    'font-semibold' in ' '.join(x) and 'text-lg' in ' '.join(x)
                )
                if title_element:
                    metadata['title'] = title_element.get_text(strip=True)
                    print(f"   📰 Found fallback title: '{metadata['title']}'")
            
            
            # Method 2: Extract author and timestamp from container text
            container_text = container.get_text(separator=' ', strip=True)
            
            # Parse timestamp - look for both absolute dates and relative times
            timestamp_patterns = [
                r'\b([A-Za-z]{3}\s+\d{1,2},?\s+\d{4})\b',  # Aug 05, 2025 or Aug 05 2025
                r'\b(\d+\s*(?:hour|minute|day|week|month)s?\s*ago)\b',
                r'\b(just now|a moment ago|few seconds ago)\b',
                r'\b(an?\s*(?:hour|minute|day|week|month)\s*ago)\b'
            ]
            
            timestamp_match = None
            for pattern in timestamp_patterns:
                match = re.search(pattern, container_text, re.IGNORECASE)
                if match:
                    timestamp_match = match
                    metadata['timestamp'] = match.group(1)
                    break
            
            if timestamp_match:
                # Everything before timestamp = author
                before_timestamp = container_text[:timestamp_match.start()].strip()
                metadata['author'] = before_timestamp if before_timestamp else 'Unknown'
            else:
                # Fallback: assume first 1-2 words are author
                words = container_text.split()
                if len(words) >= 2 and not words[0].isdigit():
                    if words[1] == 'User':  # Handle "Anonymous User"
                        metadata['author'] = ' '.join(words[:2])
                    else:
                        metadata['author'] = words[0]
                else:
                    metadata['author'] = 'Unknown'
            
            # Method 3: Extract stats from the END of container text (most reliable)
            # Get all numbers including those with K/M suffixes
            # Process patterns in order of priority (formatted numbers first)
            formatted_numbers = re.findall(r'\b(\d+(?:\.\d+)?[KMB])\b', container_text, re.IGNORECASE)
            simple_numbers = re.findall(r'\b(\d+)\b', container_text)
            
            # Remove simple numbers that are part of formatted numbers
            filtered_simple = []
            for simple in simple_numbers:
                # Check if this simple number is part of any formatted number
                is_part_of_formatted = False
                for formatted in formatted_numbers:
                    if simple in formatted:  # e.g., "24" is in "24.8K"
                        is_part_of_formatted = True
                        break
                if not is_part_of_formatted:
                    filtered_simple.append(simple)
            
            # Combine: formatted numbers + filtered simple numbers
            all_numbers = formatted_numbers + filtered_simple
            
            if all_numbers:
                # Convert and filter numbers, keeping formatted versions
                candidate_numbers = []
                for num_str in all_numbers:
                    # Convert to actual number for filtering
                    if num_str.upper().endswith('K'):
                        actual_num = float(num_str[:-1]) * 1000
                    elif num_str.upper().endswith('M'):
                        actual_num = float(num_str[:-1]) * 1000000
                    elif num_str.upper().endswith('B'):
                        actual_num = float(num_str[:-1]) * 1000000000
                    else:
                        actual_num = int(num_str)
                    
                    # Exclude obvious non-stat numbers (years, very large numbers)
                    if actual_num != 2026 and actual_num != 2025 and actual_num < 1000000:
                        candidate_numbers.append(num_str)  # Keep original formatted string
                
                # Take stats from the stats section (more targeted approach)
                stats_section = container.find('div', class_=lambda x: x and 'flex gap-4' in ' '.join(x))
                if stats_section:
                    # Extract numbers directly from stats section
                    stats_numbers = []
                    stat_items = stats_section.find_all('div', class_=lambda x: x and 'flex items-center gap-1' in ' '.join(x))
                    
                    for item in stat_items:
                        spans = item.find_all('span')
                        for span in spans:
                            span_text = span.get_text(strip=True)
                            if span_text and span_text not in ['', ' ']:
                                stats_numbers.append(span_text)
                    
                    # Assign in order: votes, views, comments
                    if len(stats_numbers) >= 3:
                        metadata['votes'] = stats_numbers[0]   # First item = votes (upvote icon)
                        metadata['views'] = stats_numbers[1]   # Second item = views (eye icon)
                        metadata['comments'] = stats_numbers[2]  # Third item = comments (comment icon)
                    elif len(stats_numbers) >= 2:
                        metadata['votes'] = stats_numbers[0]
                        metadata['views'] = stats_numbers[1]
                    elif len(stats_numbers) >= 1:
                        metadata['votes'] = stats_numbers[0]
                else:
                    # Fallback to previous method
                    if len(candidate_numbers) >= 3:
                        # Last 3 numbers are typically: votes, views, comments
                        metadata['votes'] = candidate_numbers[-3]
                        metadata['views'] = candidate_numbers[-2] 
                        metadata['comments'] = candidate_numbers[-1]
                    elif len(candidate_numbers) == 2:
                        metadata['votes'] = candidate_numbers[-2]
                        metadata['comments'] = candidate_numbers[-1]
                    elif len(candidate_numbers) == 1:
                        metadata['votes'] = candidate_numbers[-1]
            
            # Method 4: Create preview content from container text, excluding metadata
            preview_text = container_text
            
            # Remove author from beginning
            if metadata['author'] and metadata['author'] != 'Unknown':
                preview_text = preview_text.replace(metadata['author'], '', 1).strip()
            
            # Remove timestamp
            if metadata['timestamp']:
                preview_text = preview_text.replace(metadata['timestamp'], '', 1).strip()
            
            # Remove numbers from end
            for num_str in all_numbers[-3:]:
                preview_text = preview_text.replace(num_str, '', 1).strip()
            
            # Clean up preview
            preview_text = re.sub(r'\s+', ' ', preview_text).strip()
            metadata['preview_content'] = preview_text
            
            # If title not found via structure, extract from preview
            if not metadata['title']:
                if preview_text:
                    # Take first sentence or first 100 chars as title
                    sentences = preview_text.split('.')
                    if sentences and len(sentences[0]) > 10:
                        metadata['title'] = sentences[0].strip()
                    else:
                        metadata['title'] = preview_text[:100] + '...' if len(preview_text) > 100 else preview_text
                else:
                    metadata['title'] = 'No title'
            
            return metadata
            
        except Exception as e:
            print(f"   ❌ Error extracting metadata: {str(e)}")
            # Return basic metadata
            metadata['title'] = link.get_text(strip=True)[:100] if link else 'No title'
            metadata['author'] = 'Unknown'
            metadata['preview_content'] = container.get_text(strip=True) if container else ''
            return metadata

    def parse_post_text(self, text):
        """Parse post text to extract author, timestamp, title, and stats - DEPRECATED, use extract_precise_metadata"""
        # This method is kept for backward compatibility but extract_precise_metadata is preferred
        result = {
            'author': 'Unknown',
            'timestamp': '',
            'title': '',
            'preview_content': text,
            'votes': 0,
            'comments': 0,
            'views': 0
        }
        
        # Remove extra whitespace and normalize
        text = ' '.join(text.split())
        
        # Pattern 1: Try to find timestamp patterns
        timestamp_patterns = [
            r'\b(\d+\s*(?:hour|minute|day|week|month)s?\s*ago)\b',
            r'\b(just now|a moment ago|few seconds ago)\b',
            r'\b(an?\s*(?:hour|minute|day|week|month)\s*ago)\b'
        ]
        
        timestamp_match = None
        timestamp_text = ''
        
        for pattern in timestamp_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                timestamp_match = match
                timestamp_text = match.group(1)
                result['timestamp'] = timestamp_text
                break
        
        # Split text based on timestamp
        if timestamp_match:
            # Everything before timestamp = author
            before_timestamp = text[:timestamp_match.start()].strip()
            # Everything after timestamp = content + stats
            after_timestamp = text[timestamp_match.end():].strip()
        else:
            # No timestamp found - try to identify author by common patterns
            author_patterns = [
                r'^(LeetCode|Anonymous User|[A-Z][a-zA-Z\s]+)\s+',
                r'^(\w+\s+\w+)\s+'
            ]
            
            author_match = None
            for pattern in author_patterns:
                match = re.match(pattern, text)
                if match:
                    author_match = match
                    before_timestamp = match.group(1)
                    after_timestamp = text[match.end():].strip()
                    break
            
            if not author_match:
                # Fallback: assume first 1-3 words are author
                words = text.split()
                if len(words) >= 2:
                    before_timestamp = ' '.join(words[:2])
                    after_timestamp = ' '.join(words[2:])
                else:
                    before_timestamp = text
                    after_timestamp = ''
        
        # Extract author
        result['author'] = before_timestamp.strip() if before_timestamp else 'Unknown'
        
        # Extract numbers from the end of the content (stats)
        numbers = re.findall(r'\b\d+\b', after_timestamp)
        if numbers:
            # Convert to integers and take reasonable numbers for stats
            nums = [int(n) for n in numbers if 0 <= int(n) <= 100000]
            
            # Remove stats numbers from content
            content_clean = after_timestamp
            for num_str in numbers[-3:]:  # Remove last 3 numbers
                content_clean = content_clean.replace(num_str, '', 1)
            
            # Assign stats
            if len(nums) >= 3:
                result['votes'] = nums[-3]
                result['comments'] = nums[-2]
                result['views'] = nums[-1]
            elif len(nums) == 2:
                result['votes'] = nums[-2]
                result['comments'] = nums[-1]
            elif len(nums) == 1:
                result['votes'] = nums[-1]
        else:
            content_clean = after_timestamp
        
        # Clean up content and extract title
        content_clean = re.sub(r'\s+', ' ', content_clean).strip()
        
        # Title is typically the first part of content
        if content_clean:
            # Try to extract title by finding first sentence or reasonable break
            title_candidates = [
                # First sentence
                content_clean.split('.')[0] if '.' in content_clean else '',
                # First part before common separators
                content_clean.split('|')[0] if '|' in content_clean else '',
                # First 10 words
                ' '.join(content_clean.split()[:10]) if len(content_clean.split()) > 10 else content_clean
            ]
            
            # Choose the best title candidate
            for candidate in title_candidates:
                candidate = candidate.strip()
                if candidate and len(candidate) >= 10 and len(candidate) <= 150:
                    result['title'] = candidate
                    break
            
            # If no good title found, use first part of content
            if not result['title']:
                result['title'] = content_clean[:100] + '...' if len(content_clean) > 100 else content_clean
            
            result['preview_content'] = content_clean
        
        return result

    def _scroll_and_load_more(self, target_count):
        """Scroll the page to load more posts via infinite scroll"""
        scroll_pause = SELENIUM_SETTINGS.get("scroll_pause_time", 2)
        max_attempts = SELENIUM_SETTINGS.get("max_scroll_attempts", 20)
        no_change_count = 0
        prev_count = 0

        for attempt in range(max_attempts):
            # Count current post links
            html = self.driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            current_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
            current_count = len(current_links)

            if current_count >= target_count:
                print(f"   📊 Reached target: {current_count} post links found")
                break

            if current_count == prev_count:
                no_change_count += 1
                if no_change_count >= 3:
                    print(f"   📊 No new posts after 3 scrolls, stopping at {current_count} links")
                    break
            else:
                no_change_count = 0

            prev_count = current_count
            print(f"   📜 Scroll {attempt + 1}: {current_count} links found, scrolling for more...")
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(scroll_pause)

        return BeautifulSoup(self.driver.page_source, 'html.parser')

    def extract_post_list(self, max_posts=10):
        """Extract post list from discussions page with improved metadata extraction"""
        print(f"🌐 PHASE 1: EXTRACTING POST LIST (IMPROVED)")
        print("=" * 50)

        try:
            print(f"📡 Loading LeetCode discussions page: {self.base_url}")
            self.driver.get(self.base_url)

            # Wait for posts to load
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-state="closed"]')))
            time.sleep(SELENIUM_SETTINGS["page_load_delay"])

            # Get page source and parse
            html_content = self.driver.page_source
            soup = BeautifulSoup(html_content, 'html.parser')

            # Find all post links
            post_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
            print(f"📊 Found {len(post_links)} post links on initial load")

            # Scroll to load more if we need more posts than initially visible
            if len(post_links) < max_posts:
                print(f"📜 Need {max_posts} posts, scrolling to load more...")
                soup = self._scroll_and_load_more(max_posts)
                post_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
                print(f"📊 Found {len(post_links)} post links after scrolling")
            
            # Extract individual post containers
            processed_containers = set()
            posts_data = []
            
            for i, link in enumerate(post_links[:max_posts], 1):
                print(f"🔍 Processing post {i}/{min(max_posts, len(post_links))}")
                
                # Find the individual post container (div with class 'flex-none')
                container = link.find_parent('div', class_='flex-none')
                
                if container:
                    container_id = id(container)
                    if container_id not in processed_containers:
                        processed_containers.add(container_id)
                        
                        # Extract metadata with precise method
                        metadata = self.extract_precise_metadata(container, link)
                        
                        posts_data.append(metadata)
                        
                        print(f"   ✅ Title: {metadata['title'][:50]}...")
                        print(f"   👤 Author: {metadata['author']}")
                        print(f"   🕒 Time: {metadata['timestamp']}")
                        print(f"   📊 Stats: {metadata['votes']} votes, {metadata['comments']} comments, {metadata['views']} views")
                else:
                    # Fallback to old method if container not found
                    print(f"   ⚠️ Container not found for post {i}, using fallback method")
                    
                    post_data = {}
                    post_data['url'] = 'https://leetcode.com' + link.get('href')
                    
                    # Extract title, author, timestamp from the link text
                    full_text = link.get_text().strip()
                    
                    # Use simplified parsing for fallback
                    post_data['title'] = full_text[:100] if full_text else f"Post {i}"
                    post_data['author'] = 'Unknown'
                    post_data['timestamp'] = 'Unknown'
                    post_data['votes'] = 0
                    post_data['comments'] = 0
                    post_data['views'] = 0
                    post_data['preview_content'] = full_text
                    
                    posts_data.append(post_data)
                    
                    print(f"   📝 Fallback title: {post_data['title'][:50]}...")
            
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
                time.sleep(SELENIUM_SETTINGS["request_delay"])
                
            except Exception as e:
                print(f"   ❌ Error extracting content: {e}")
                post['complete_content'] = post.get('preview_content', '')
                post['content_length'] = len(post['complete_content'])
        
        return posts_data
    
    def save_data(self, posts_data, format='both'):
        """Save scraped data to files"""
        setup_output_directory(OUTPUT_DIR)
        
        # Create DataFrame
        df = pd.DataFrame(posts_data)
        
        if format in ['json', 'both']:
            json_filename = f'{OUTPUT_DIR}/{generate_filename("complete_posts", "json")}'
            save_to_json(posts_data, json_filename)
        
        if format in ['excel', 'both']:
            excel_filename = f'{OUTPUT_DIR}/{generate_filename("complete_posts", "xlsx")}'
            save_to_excel(posts_data, excel_filename)
        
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
