#!/usr/bin/env python3
"""
Refined scraper with precise metadata extraction based on HTML structure analysis.
"""

import re
import time
import json
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd

class PreciseLeetCodeScraper:
    def __init__(self):
        self.driver = None
        self.extracted_posts = []
    
    def setup_driver(self):
        """Set up Chrome WebDriver with options"""
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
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
            
            # Parse author and timestamp using improved pattern
            # Pattern: "Author [timestamp] title content numbers"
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
                print(f"   👤 Found author: '{metadata['author']}'")
                print(f"   ⏰ Found timestamp: '{metadata['timestamp']}'")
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
                print(f"   👤 Fallback author: '{metadata['author']}'")
            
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
                    
                    # Exclude obvious non-stat numbers (years, dates, very large numbers)
                    if (actual_num < 32 or actual_num > 2020) and actual_num < 1000000:  # Skip day numbers (1-31) and years
                        candidate_numbers.append(num_str)  # Keep original formatted string
                
                print(f"   📊 Candidate stat numbers: {candidate_numbers}")
                
                # Find the stats section specifically (more targeted approach)
                stats_section = container.find('div', class_=lambda x: x and 'flex gap-4' in ' '.join(x) if x else False)
                direct_stats_found = False
                
                if stats_section:
                    # Extract numbers directly from stats section spans
                    stats_numbers = []
                    spans = stats_section.find_all('span')
                    
                    for span in spans:
                        span_text = span.get_text(strip=True)
                        # Check if this span contains a number (with or without K/M)
                        if span_text and re.match(r'^\d+(?:\.\d+)?[KMB]?$', span_text, re.IGNORECASE):
                            stats_numbers.append(span_text)
                    
                    print(f"   📊 Direct stats extraction: {stats_numbers}")
                    
                    # Assign in order: votes, views, comments
                    if len(stats_numbers) >= 3:
                        metadata['votes'] = stats_numbers[0]   # First item = votes (upvote icon)
                        metadata['views'] = stats_numbers[1]   # Second item = views (eye icon)
                        metadata['comments'] = stats_numbers[2]  # Third item = comments (comment icon)
                        direct_stats_found = True
                    elif len(stats_numbers) >= 2:
                        metadata['votes'] = stats_numbers[0]
                        metadata['views'] = stats_numbers[1]
                        direct_stats_found = True
                    elif len(stats_numbers) >= 1:
                        metadata['votes'] = stats_numbers[0]
                        direct_stats_found = True
                
                if not direct_stats_found:
                    # Fallback: Extract stats from END of text (42 24.8K 87 pattern)
                    # Look for the pattern of 3 numbers at the end, preserving order
                    end_text = container_text[-50:]  # Last 50 characters
                    
                    # Find all numbers (with K/M) in order of appearance
                    end_numbers = []
                    # Use a single pattern that captures both formatted and simple numbers
                    for match in re.finditer(r'\b(\d+(?:\.\d+)?[KMB]?)\b', end_text, re.IGNORECASE):
                        number = match.group(1)
                        # Only add if it's a reasonable stat number (not dates/years)
                        if number.upper().endswith(('K', 'M', 'B')) or (number.isdigit() and int(number) < 100000):
                            end_numbers.append(number)
                    
                    print(f"   📊 End text: '{end_text}'")
                    print(f"   📊 End numbers (in order): {end_numbers}")
                    
                    # Take the last 3 numbers as stats
                    if len(end_numbers) >= 3:
                        metadata['votes'] = end_numbers[-3]     # votes (first in sequence)
                        metadata['views'] = end_numbers[-2]     # views (second in sequence)  
                        metadata['comments'] = end_numbers[-1]  # comments (third in sequence)
                    elif len(candidate_numbers) >= 3:
                        # Last resort: use last 3 from all candidates, but skip years
                        filtered_candidates = [num for num in candidate_numbers 
                                             if not (num.isdigit() and 2020 <= int(num) <= 2030)]
                        if len(filtered_candidates) >= 3:
                            metadata['votes'] = filtered_candidates[-3]
                            metadata['views'] = filtered_candidates[-2] 
                            metadata['comments'] = filtered_candidates[-1]
                
                print(f"   📊 Extracted stats: {metadata['votes']} votes, {metadata['views']} views, {metadata['comments']} comments")
            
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
    
    def scrape_discussion_list(self, url="https://leetcode.com/discuss/", max_posts=5):
        """Scrape discussions with precise metadata extraction"""
        print(f"🔍 PRECISE SCRAPING: {url}")
        print("=" * 50)
        
        try:
            self.setup_driver()
            self.driver.get(url)
            
            # Wait for page to load
            wait = WebDriverWait(self.driver, 20)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(3)
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find all post links
            post_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
            print(f"📊 Found {len(post_links)} post links")
            
            # Extract individual post containers
            processed_containers = set()
            posts_data = []
            
            for i, link in enumerate(post_links[:max_posts], 1):
                print(f"\n🔍 Processing post {i}/{min(max_posts, len(post_links))}")
                
                # Find the individual post container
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
                        print(f"   ⏰ Timestamp: {metadata['timestamp']}")
                        print(f"   📊 Stats: {metadata['votes']} votes, {metadata['views']} views, {metadata['comments']} comments")
            
            self.extracted_posts = posts_data
            print(f"\n🎉 Successfully extracted {len(posts_data)} posts with precise metadata")
            return posts_data
            
        except Exception as e:
            print(f"❌ Error during scraping: {str(e)}")
            return []
        finally:
            if self.driver:
                self.driver.quit()
    
    def save_to_json(self, filename=None):
        """Save extracted posts to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"exported_data/precise_posts_{timestamp}.json"
        
        import os
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.extracted_posts, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved {len(self.extracted_posts)} posts to {filename}")
        return filename
    
    def save_to_excel(self, filename=None):
        """Save extracted posts to Excel file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"exported_data/precise_posts_{timestamp}.xlsx"
        
        import os
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        df = pd.DataFrame(self.extracted_posts)
        df.to_excel(filename, index=False, engine='openpyxl')
        
        print(f"📊 Saved {len(self.extracted_posts)} posts to {filename}")
        return filename

def main():
    """Test the precise scraper"""
    print("🚀 TESTING PRECISE LEETCODE SCRAPER")
    print("=" * 50)
    
    scraper = PreciseLeetCodeScraper()
    
    # Scrape posts
    posts = scraper.scrape_discussion_list(max_posts=5)
    
    if posts:
        print("\n📋 PRECISE EXTRACTED POSTS:")
        print("-" * 50)
        
        for i, post in enumerate(posts, 1):
            print(f"\n🔸 Post {i}:")
            print(f"   🔗 URL: {post['url']}")
            print(f"   📰 Title: {post['title']}")
            print(f"   👤 Author: {post['author']}")
            print(f"   ⏰ Timestamp: {post['timestamp']}")
            print(f"   👍 Votes: {post['votes']}")
            print(f"   👁️ Views: {post['views']}")
            print(f"   💬 Comments: {post['comments']}")
            print(f"   📝 Preview: {post['preview_content'][:100]}...")
        
        # Save to files
        json_file = scraper.save_to_json()
        excel_file = scraper.save_to_excel()
        
        print(f"\n🎉 Files saved:")
        print(f"   📄 JSON: {json_file}")
        print(f"   📊 Excel: {excel_file}")
    else:
        print("❌ No posts extracted")

if __name__ == "__main__":
    main()