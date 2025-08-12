"""
Debug the post link extraction from the discussions page
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time

def debug_post_links():
    print("🔍 DEBUGGING POST LINK EXTRACTION")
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
        time.sleep(3)
        
        # Get page source and parse
        html_content = driver.page_source
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find post containers
        post_containers = soup.find_all('div', {'data-state': 'closed'})
        print(f"📊 Found {len(post_containers)} post containers")
        
        # Analyze the first few containers
        for i, container in enumerate(post_containers[:3], 1):
            print(f"\n🔸 CONTAINER #{i}")
            print("-" * 30)
            
            # Find all links in this container
            all_links = container.find_all('a', href=True)
            print(f"   📎 Total links: {len(all_links)}")
            
            for j, link in enumerate(all_links, 1):
                href = link.get('href')
                text = link.get_text().strip()
                print(f"      Link #{j}: {href}")
                print(f"                Text: {text[:50]}...")
                
                # Check if this looks like a post link
                if '/discuss/' in href and text and len(text) > 10:
                    print(f"      ⭐ POTENTIAL POST LINK!")
            
            # Also check for any text that might be the title
            all_text_elements = container.find_all(text=True)
            substantial_texts = [t.strip() for t in all_text_elements if t.strip() and len(t.strip()) > 20]
            
            print(f"   📝 Substantial text elements: {len(substantial_texts)}")
            for k, text in enumerate(substantial_texts[:3], 1):
                print(f"      Text #{k}: {text[:80]}...")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_post_links()
