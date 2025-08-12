"""
Extract complete body content from a specific LeetCode post URL
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import sys

def extract_post_body(post_url):
    print(f"🌐 EXTRACTING BODY FROM LEETCODE POST")
    print(f"📍 URL: {post_url}")
    print("=" * 70)
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print("📡 Loading the post...")
        driver.get(post_url)
        
        # Wait for page to load
        wait = WebDriverWait(driver, 20)
        
        # Wait for content to load - try different selectors
        try:
            # Wait for any content to appear
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "main")))
        except:
            pass
        
        # Additional wait for all content to load
        time.sleep(5)
        
        # Get page source
        html_content = driver.page_source
        print(f"📄 Got HTML content: {len(html_content):,} characters")
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        print(f"\n🔍 SEARCHING FOR POST BODY CONTENT")
        print("=" * 50)
        
        # Try different strategies to find the post body
        
        # Strategy 1: Look for specific div classes you mentioned
        mYe_l_TAIHK_divs = soup.find_all('div', class_='mYe_l TAIHK')
        if mYe_l_TAIHK_divs:
            print(f"✅ Found {len(mYe_l_TAIHK_divs)} divs with class 'mYe_l TAIHK'")
            for i, div in enumerate(mYe_l_TAIHK_divs, 1):
                content = div.get_text().strip()
                print(f"\n🔸 DIV #{i} (mYe_l TAIHK)")
                print(f"   📏 Length: {len(content)} characters")
                print(f"   📝 Content:")
                print(f"      {content}")
                print("-" * 50)
            return
        
        # Strategy 2: Look for individual classes
        mYe_l_divs = soup.find_all('div', class_=lambda x: x and 'mYe_l' in str(x))
        TAIHK_divs = soup.find_all('div', class_=lambda x: x and 'TAIHK' in str(x))
        
        print(f"🔍 Individual class search:")
        print(f"   • Divs with 'mYe_l': {len(mYe_l_divs)}")
        print(f"   • Divs with 'TAIHK': {len(TAIHK_divs)}")
        
        if mYe_l_divs:
            print(f"\n🔸 DIVS WITH 'mYe_l':")
            for i, div in enumerate(mYe_l_divs[:3], 1):
                classes = div.get('class', [])
                content = div.get_text().strip()
                print(f"   #{i}: Classes: {classes}")
                print(f"       Content: {content[:200]}...")
        
        if TAIHK_divs:
            print(f"\n🔸 DIVS WITH 'TAIHK':")
            for i, div in enumerate(TAIHK_divs[:3], 1):
                classes = div.get('class', [])
                content = div.get_text().strip()
                print(f"   #{i}: Classes: {classes}")
                print(f"       Content: {content[:200]}...")
        
        # Strategy 3: Look for common post content patterns
        print(f"\n🔍 SEARCHING FOR COMMON POST CONTENT PATTERNS")
        print("-" * 50)
        
        content_selectors = [
            'div[class*="content"]',
            'div[class*="post"]',
            'div[class*="body"]',
            'div[class*="description"]',
            'div[class*="markdown"]',
            '.post-content',
            '.discussion-content',
            '.question-content',
            'main div',
            'article div'
        ]
        
        substantial_content = []
        
        for selector in content_selectors:
            divs = soup.select(selector)
            for div in divs:
                text = div.get_text().strip()
                if len(text) > 100 and not div.find('div'):  # Leaf nodes with substantial content
                    substantial_content.append({
                        'selector': selector,
                        'classes': div.get('class', []),
                        'text': text,
                        'length': len(text)
                    })
        
        # Remove duplicates and sort by length
        seen = set()
        unique_content = []
        for item in substantial_content:
            if item['text'] not in seen:
                seen.add(item['text'])
                unique_content.append(item)
        
        unique_content.sort(key=lambda x: x['length'], reverse=True)
        
        print(f"📊 Found {len(unique_content)} unique substantial content blocks")
        
        for i, content in enumerate(unique_content[:10], 1):
            print(f"\n🔸 CONTENT BLOCK #{i}")
            print(f"   🎯 Selector: {content['selector']}")
            print(f"   🏷️ Classes: {content['classes']}")
            print(f"   📏 Length: {content['length']} characters")
            print(f"   📝 Content:")
            print(f"      {content['text'][:500]}{'...' if len(content['text']) > 500 else ''}")
            print("-" * 50)
        
        # Strategy 4: Look specifically for main content area
        main_content = soup.find('main')
        if main_content:
            print(f"\n🎯 MAIN CONTENT AREA ANALYSIS")
            print("-" * 40)
            
            # Find all text blocks in main
            main_text_blocks = []
            for div in main_content.find_all('div'):
                text = div.get_text().strip()
                if len(text) > 50 and not div.find('div'):  # Leaf nodes
                    main_text_blocks.append({
                        'classes': div.get('class', []),
                        'text': text,
                        'length': len(text)
                    })
            
            main_text_blocks.sort(key=lambda x: x['length'], reverse=True)
            
            for i, block in enumerate(main_text_blocks[:5], 1):
                print(f"\n   Main Block #{i}:")
                print(f"   Classes: {block['classes']}")
                print(f"   Length: {block['length']} chars")
                print(f"   Text: {block['text'][:300]}...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()

def main():
    print("🎯 LEETCODE POST BODY EXTRACTOR")
    print("=" * 40)
    
    if len(sys.argv) > 1:
        post_url = sys.argv[1]
    else:
        post_url = input("📍 Enter the LeetCode post URL: ").strip()
    
    if not post_url:
        print("❌ No URL provided")
        return
    
    if not post_url.startswith('http'):
        post_url = 'https://leetcode.com' + post_url if post_url.startswith('/') else 'https://leetcode.com/discuss/' + post_url
    
    extract_post_body(post_url)

if __name__ == "__main__":
    main()
