"""
Get fresh HTML and search for div with class "mYe_l TAIHK"
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
from datetime import datetime

def get_fresh_html_and_find_content():
    print("🌐 GETTING FRESH HTML FROM LEETCODE")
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
        
        # Additional wait for all content to load
        time.sleep(5)
        
        # Scroll down to trigger any lazy loading
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        
        # Get page source
        html_content = driver.page_source
        print(f"📄 Got HTML content: {len(html_content):,} characters")
        
        # Save fresh HTML
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"analysis/fresh_page_source_{timestamp}.html"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"💾 Saved fresh HTML to: {filename}")
        
        # Parse and search for the specific div
        soup = BeautifulSoup(html_content, 'html.parser')
        
        print(f"\n🔍 SEARCHING FOR DIV WITH CLASS 'mYe_l TAIHK'")
        print("=" * 50)
        
        # Search for divs with the specific classes
        full_content_divs = soup.find_all('div', class_='mYe_l TAIHK')
        
        print(f"📊 Found {len(full_content_divs)} divs with class 'mYe_l TAIHK'")
        
        if full_content_divs:
            for i, div in enumerate(full_content_divs[:5], 1):  # Show first 5
                content = div.get_text().strip()
                print(f"\n🔸 FULL CONTENT DIV #{i}")
                print(f"   📏 Length: {len(content)} characters")
                print(f"   📝 Content:")
                print(f"      {content[:300]}{'...' if len(content) > 300 else ''}")
        else:
            print("❌ Still no divs found with class 'mYe_l TAIHK'")
            
            # Search for individual classes
            print(f"\n🔍 Searching for individual class patterns...")
            
            mYe_l_divs = soup.find_all('div', class_=lambda x: x and 'mYe_l' in str(x))
            TAIHK_divs = soup.find_all('div', class_=lambda x: x and 'TAIHK' in str(x))
            
            print(f"   • Divs with 'mYe_l': {len(mYe_l_divs)}")
            print(f"   • Divs with 'TAIHK': {len(TAIHK_divs)}")
            
            if mYe_l_divs:
                print(f"\n   🔹 First few divs with 'mYe_l':")
                for i, div in enumerate(mYe_l_divs[:3], 1):
                    classes = div.get('class', [])
                    content = div.get_text().strip()
                    print(f"      #{i}: {classes}")
                    print(f"          Content: {content[:100]}...")
            
            if TAIHK_divs:
                print(f"\n   🔹 First few divs with 'TAIHK':")
                for i, div in enumerate(TAIHK_divs[:3], 1):
                    classes = div.get('class', [])
                    content = div.get_text().strip()
                    print(f"      #{i}: {classes}")
                    print(f"          Content: {content[:100]}...")
        
        return filename
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
    
    finally:
        driver.quit()

if __name__ == "__main__":
    get_fresh_html_and_find_content()
