"""
Find and extract content from div with class "mYe_l TAIHK"
"""

from bs4 import BeautifulSoup

def find_full_content_div():
    print("🔍 SEARCHING FOR DIV WITH CLASS 'mYe_l TAIHK'")
    print("=" * 60)
    
    with open('analysis/page_source_20250812_231803.html', 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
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
            
            # Check parent structure to understand context
            parent = div.find_parent()
            if parent:
                print(f"   🏗️ Parent classes: {parent.get('class', [])}")
    else:
        print("❌ No divs found with class 'mYe_l TAIHK'")
        
        # Try alternative class patterns
        print("\n🔍 Searching for alternative class patterns...")
        
        # Search for individual classes
        mYe_l_divs = soup.find_all('div', class_=lambda x: x and 'mYe_l' in str(x))
        TAIHK_divs = soup.find_all('div', class_=lambda x: x and 'TAIHK' in str(x))
        
        print(f"   • Divs with 'mYe_l': {len(mYe_l_divs)}")
        print(f"   • Divs with 'TAIHK': {len(TAIHK_divs)}")
        
        if mYe_l_divs:
            for i, div in enumerate(mYe_l_divs[:3], 1):
                classes = div.get('class', [])
                content = div.get_text().strip()
                print(f"\n   mYe_l div #{i}: {classes}")
                print(f"   Content: {content[:100]}...")
        
        if TAIHK_divs:
            for i, div in enumerate(TAIHK_divs[:3], 1):
                classes = div.get('class', [])
                content = div.get_text().strip()
                print(f"\n   TAIHK div #{i}: {classes}")
                print(f"   Content: {content[:100]}...")
        
        # Search for any divs with both classes (space or other separators)
        print(f"\n🔍 Searching with different class combinations...")
        
        # Try different ways the classes might be combined
        combinations = [
            soup.find_all('div', class_='mYe_l TAIHK'),
            soup.find_all('div', class_='TAIHK mYe_l'),
            soup.find_all('div', class_=lambda x: x and 'mYe_l' in str(x) and 'TAIHK' in str(x))
        ]
        
        for i, divs in enumerate(combinations, 1):
            print(f"   Combination #{i}: {len(divs)} divs found")
            if divs:
                for j, div in enumerate(divs[:2], 1):
                    classes = div.get('class', [])
                    content = div.get_text().strip()
                    print(f"      Div {j}: {classes}")
                    print(f"      Content: {content[:100]}...")

if __name__ == "__main__":
    find_full_content_div()
