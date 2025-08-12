"""
Get the actual structure of post containers to understand the layout
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time

def analyze_actual_structure():
    print("🔍 ANALYZING ACTUAL CONTAINER STRUCTURE")
    print("=" * 50)
    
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
        
        # Wait for posts to load
        wait = WebDriverWait(driver, 20)
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-state="closed"]')))
        time.sleep(5)  # Longer wait for content to fully load
        
        # Try to trigger any lazy loading
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(2)
        
        # Get page source and parse
        html_content = driver.page_source
        soup = BeautifulSoup(html_content, 'html.parser')
        
        print(f"📄 HTML content size: {len(html_content):,} characters")
        
        # Try different approaches to find post content
        
        # Approach 1: Look for any links with /discuss/ in them
        all_discuss_links = soup.find_all('a', href=lambda x: x and '/discuss/' in x)
        print(f"\n📎 Total /discuss/ links found: {len(all_discuss_links)}")
        
        for i, link in enumerate(all_discuss_links[:5], 1):
            href = link.get('href')
            text = link.get_text().strip()
            parent_classes = link.find_parent().get('class', []) if link.find_parent() else []
            print(f"   Link #{i}: {href}")
            print(f"            Text: {text[:80]}...")
            print(f"            Parent classes: {parent_classes}")
        
        # Approach 2: Look for containers with actual content
        print(f"\n🔍 Looking for containers with substantial content...")
        
        all_divs = soup.find_all('div')
        content_divs = []
        
        for div in all_divs:
            text = div.get_text().strip()
            if len(text) > 50 and len(text) < 500:  # Reasonable size for post previews
                # Check if it contains links
                links = div.find_all('a', href=True)
                if links:
                    content_divs.append({
                        'div': div,
                        'text': text,
                        'links': links,
                        'classes': div.get('class', [])
                    })
        
        print(f"📊 Found {len(content_divs)} divs with substantial content and links")
        
        for i, content_div in enumerate(content_divs[:3], 1):
            print(f"\n🔸 CONTENT DIV #{i}")
            print(f"   Classes: {content_div['classes']}")
            print(f"   Text: {content_div['text'][:100]}...")
            print(f"   Links:")
            for j, link in enumerate(content_div['links'][:3], 1):
                href = link.get('href')
                link_text = link.get_text().strip()
                print(f"      {j}. {href} - {link_text[:50]}...")
        
        # Approach 3: Look specifically for the post layout we know works
        print(f"\n🎯 Looking for known working selectors...")
        
        # From our working Excel extraction
        title_divs = soup.find_all('div', class_='text-label-1 dark:text-dark-label-1 break-words text-base font-medium')
        print(f"   Title divs: {len(title_divs)}")
        
        if title_divs:
            for i, title_div in enumerate(title_divs[:3], 1):
                text = title_div.get_text().strip()
                print(f"      Title #{i}: {text}")
                
                # Look for parent container
                parent = title_div.find_parent()
                if parent:
                    # Look for links in the parent
                    parent_links = parent.find_all('a', href=True)
                    for link in parent_links:
                        href = link.get('href')
                        if '/discuss/' in href:
                            print(f"         Post URL: https://leetcode.com{href}")
                            break
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()

if __name__ == "__main__":
    analyze_actual_structure()
