"""
Check if the specific div classes appear on individual post pages
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
from datetime import datetime

def check_individual_post_for_classes():
    print("🌐 CHECKING INDIVIDUAL POST FOR 'mYe_l TAIHK' CLASSES")
    print("=" * 60)
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print("📡 Loading LeetCode discussions page...")
        driver.get("https://leetcode.com/discuss/")
        
        # Wait for page to load
        wait = WebDriverWait(driver, 20)
        
        # Wait for discussion posts to load
        print("⏳ Waiting for posts to load...")
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-state="closed"]')))
        time.sleep(3)
        
        # Find the first discussion link
        print("🔍 Looking for discussion links...")
        discussion_links = driver.find_elements(By.CSS_SELECTOR, 'a[href*="/discuss/"]')
        
        if discussion_links:
            first_link = discussion_links[0]
            post_url = first_link.get_attribute('href')
            print(f"📝 Found discussion link: {post_url}")
            
            # Click on the first discussion
            print("🖱️ Clicking on first discussion...")
            driver.get(post_url)
            
            # Wait for the post content to load
            time.sleep(5)
            
            # Get the HTML of the individual post page
            html_content = driver.page_source
            print(f"📄 Individual post HTML: {len(html_content):,} characters")
            
            # Save the individual post HTML
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"analysis/individual_post_{timestamp}.html"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"💾 Saved individual post HTML to: {filename}")
            
            # Parse and search for the specific div
            soup = BeautifulSoup(html_content, 'html.parser')
            
            print(f"\n🔍 SEARCHING FOR DIV WITH CLASS 'mYe_l TAIHK' IN INDIVIDUAL POST")
            print("=" * 60)
            
            # Search for divs with the specific classes
            full_content_divs = soup.find_all('div', class_='mYe_l TAIHK')
            
            print(f"📊 Found {len(full_content_divs)} divs with class 'mYe_l TAIHK'")
            
            if full_content_divs:
                for i, div in enumerate(full_content_divs[:3], 1):
                    content = div.get_text().strip()
                    print(f"\n🔸 FULL CONTENT DIV #{i}")
                    print(f"   📏 Length: {len(content)} characters")
                    print(f"   📝 Content:")
                    print(f"      {content[:500]}{'...' if len(content) > 500 else ''}")
            else:
                print("❌ Still no divs found with class 'mYe_l TAIHK'")
                
                # Search for individual classes
                print(f"\n🔍 Searching for individual class patterns in post...")
                
                mYe_l_divs = soup.find_all('div', class_=lambda x: x and 'mYe_l' in str(x))
                TAIHK_divs = soup.find_all('div', class_=lambda x: x and 'TAIHK' in str(x))
                
                print(f"   • Divs with 'mYe_l': {len(mYe_l_divs)}")
                print(f"   • Divs with 'TAIHK': {len(TAIHK_divs)}")
                
                # Also search for any divs that might contain post content
                print(f"\n🔍 Looking for post content divs...")
                
                # Common patterns for post content
                content_selectors = [
                    'div[class*="content"]',
                    'div[class*="post"]',
                    'div[class*="body"]',
                    'div[class*="text"]',
                    '.markdown',
                    '.post-content',
                    '.discussion-content'
                ]
                
                for selector in content_selectors:
                    divs = soup.select(selector)
                    if divs:
                        print(f"   • Found {len(divs)} divs with selector '{selector}'")
                        for i, div in enumerate(divs[:2], 1):
                            classes = div.get('class', [])
                            content = div.get_text().strip()
                            if len(content) > 100:  # Only show substantial content
                                print(f"      #{i}: {classes}")
                                print(f"          Content: {content[:150]}...")
            
            return filename
        else:
            print("❌ No discussion links found")
            return None
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
    
    finally:
        driver.quit()

if __name__ == "__main__":
    check_individual_post_for_classes()
